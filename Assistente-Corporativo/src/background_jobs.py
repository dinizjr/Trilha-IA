"""Execução desacoplada do RAG para não depender do ciclo de renderização do Streamlit.

O worker não acessa st.session_state nem executa comandos de interface. Ele recebe
os identificadores já validados pela aplicação, executa o mesmo LangGraph nos
três ambientes e persiste a resposta no backend correspondente:

- local_demo: SQLite local (src.local_history);
- local_supabase/cloud: Supabase.

O executor é mantido em memória do processo. Ele protege contra reruns e navegação,
mas não substitui uma fila externa durável para recuperação após crash/reinício.
"""
from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from datetime import datetime, timezone
import threading
import time
import uuid
from typing import Any

# Um único worker evita inferências simultâneas concorrentes no CrossEncoder/CUDA.
_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="rag-worker")
_JOBS: dict[str, Future] = {}
_JOBS_LOCK = threading.Lock()


def _utc_now() -> str:
    """Retorna a data/hora atual em UTC no formato ISO 8601."""
    return datetime.now(timezone.utc).isoformat()


def _save_stage_metrics(
    client: Any | None,
    execution_id: str,
    stage_metrics: list[dict],
) -> None:
    """Persiste métricas por etapa no Supabase; no local_demo elas vão ao SQLite."""
    if client is None:
        return

    allowed = {
        "input_items", "output_items", "best_score", "input_tokens",
        "output_tokens", "model_name", "status", "error_code",
    }
    details_allowed = {"retrieved_details", "reranked_details", "details"}

    for metric in stage_metrics or []:
        try:
            payload = {
                "execution_id": str(execution_id),
                "stage_name": metric["stage_name"],
                "duration_ms": max(0, int(round(float(metric.get("duration_ms") or 0)))),
                "status": metric.get("status", "success"),
            }
            payload.update({
                key: value for key, value in metric.items()
                if key in allowed and value is not None
            })
            details = {
                key: value for key, value in metric.items()
                if key in details_allowed
            }
            if details:
                payload["details"] = details

            client.table("rag_stage_metrics").insert(payload).execute()

        except Exception as exc:
            # Telemetria é auxiliar: falha nela não deve descartar a resposta.
            print(
                "[METRICS][AVISO] Falha ao persistir etapa no Supabase "
                f"({type(exc).__name__}): {exc}"
            )


def _persist_answer_supabase(
    client: Any,
    user_id: str,
    conversation_id: str,
    answer: str,
    sources: list,
    execution_id: str,
) -> dict:
    """Valida a propriedade da conversa e grava a resposta no Supabase."""
    conversation_response = (
        client.table("conversations")
        .select("id,user_id")
        .eq("id", str(conversation_id))
        .maybe_single()
        .execute()
    )
    conversation = conversation_response.data

    if not conversation or str(conversation.get("user_id")) != str(user_id):
        raise PermissionError(
            "A conversa não pertence ao usuário que iniciou a execução."
        )

    response = client.table("messages").insert({
        "conversation_id": str(conversation_id),
        "role": "assistant",
        "content": answer,
        "sources": sources or [],
        "execution_id": str(execution_id),
    }).execute()

    if not response.data:
        raise RuntimeError(
            "O Supabase não retornou a mensagem do assistente gravada."
        )

    client.table("conversations").update(
        {"updated_at": _utc_now()}
    ).eq("id", str(conversation_id)).execute()

    return response.data[0]


def _persist_answer_local(
    conversation_id: str,
    answer: str,
    sources: list,
    execution_id: str,
    stage_metrics: list[dict],
    total_time_ms: float,
) -> dict:
    """Grava resposta, fontes e métricas no SQLite do local_demo."""
    # Importação tardia: ambientes Supabase não precisam carregar este módulo.
    from src import local_history

    return local_history.save_message(
        conversation_id=str(conversation_id),
        role="assistant",
        content=answer,
        sources=sources or [],
        execution_id=str(execution_id),
        metrics=stage_metrics or [],
        total_time_ms=total_time_ms,
    )


def _run_rag_job(
    *,
    job_id: str,
    client: Any | None,
    user_id: str,
    conversation_id: str,
    question: str,
) -> dict:
    """Executa o grafo comum e persiste a resposta no backend selecionado."""
    started = time.perf_counter()
    execution_id = str(uuid.uuid4())
    status = "error"
    error_stage = None
    stage_metrics: list[dict] = []
    answer = "Não foi possível processar sua pergunta. Tente novamente."
    used_documents: list = []

    # Só existe telemetria relacional remota quando há cliente Supabase.
    if client is not None:
        try:
            client.table("rag_executions").insert({
                "execution_id": execution_id,
                "started_at": _utc_now(),
                "status": "running",
            }).execute()
            client.table("rag_execution_owners").insert({
                "execution_id": execution_id,
                "user_id": str(user_id),
                "conversation_id": str(conversation_id),
            }).execute()
        except Exception as exc:
            print(
                "[METRICS][AVISO] Não foi possível iniciar telemetria "
                f"({type(exc).__name__}): {exc}"
            )

    try:
        # O pipeline é idêntico em local_demo, local_supabase e cloud.
        # A diferença entre ambientes está somente na persistência.
        from src.graph import app as rag_graph

        result = rag_graph.invoke({
            "query": question,
            "stage_metrics": [],
            "execution_id": execution_id,
        })

        answer = result["answer"]
        used_documents = result.get("used_documents", []) or []
        stage_metrics = result.get("stage_metrics", []) or []
        status = (
            "success"
            if any(
                item.get("stage_name") == "gemini"
                for item in stage_metrics
            )
            else "no_documents"
        )

    except Exception as exc:
        stage_metrics = getattr(exc, "stage_metrics", []) or []
        error_stage = getattr(exc, "stage_name", None)
        print(
            f"[RAG][ERRO] Falha no worker ({type(exc).__name__}): {exc}"
        )
        status = "error"

    # Congela o tempo do processamento antes da gravação no banco.
    # Esse valor é salvo junto da resposta e facilita comparar execuções.
    elapsed_ms = max(0.0, (time.perf_counter() - started) * 1000)

    # No Supabase, grava cada etapa em sua tabela própria.
    # No local_demo, as mesmas métricas são armazenadas no JSON da mensagem.
    _save_stage_metrics(client, execution_id, stage_metrics)

    if client is not None:
        try:
            client.table("rag_executions").update({
                "finished_at": _utc_now(),
                "total_time_ms": max(0, int(round(elapsed_ms))),
                "status": status,
                **({"error_stage": error_stage} if error_stage else {}),
            }).eq("execution_id", execution_id).execute()
        except Exception as exc:
            print(
                "[METRICS][AVISO] Falha ao finalizar telemetria "
                f"({type(exc).__name__}): {exc}"
            )

        # A conclusão só ocorre depois de a resposta ser persistida.
        saved_message = _persist_answer_supabase(
            client=client,
            user_id=user_id,
            conversation_id=conversation_id,
            answer=answer,
            sources=used_documents,
            execution_id=execution_id,
        )
    else:
        saved_message = _persist_answer_local(
            conversation_id=conversation_id,
            answer=answer,
            sources=used_documents,
            execution_id=execution_id,
            stage_metrics=stage_metrics,
            total_time_ms=elapsed_ms,
        )

    print(
        f"[RAG][BACKGROUND] Persistência concluída | backend="
        f"{'supabase' if client is not None else 'sqlite'} "
        f"| status={status} | elapsed_ms={elapsed_ms:.2f} "
        f"| execution_id={execution_id}"
    )

    return {
        "job_id": job_id,
        "execution_id": execution_id,
        "message_id": saved_message.get("id"),
        "status": status,
        "total_time_ms": elapsed_ms,
    }


def submit_rag_job(
    *,
    client: Any | None = None,
    user_id: str,
    conversation_id: str,
    question: str,
) -> str:
    """Agenda o trabalho; client=None seleciona a persistência SQLite local."""
    job_id = str(uuid.uuid4())

    future = _EXECUTOR.submit(
        _run_rag_job,
        job_id=job_id,
        client=client,
        user_id=str(user_id),
        conversation_id=str(conversation_id),
        question=question,
    )

    with _JOBS_LOCK:
        _JOBS[job_id] = future

    return job_id


def get_job_status(job_id: str) -> dict:
    """Retorna o estado resumido do trabalho para a interface."""
    with _JOBS_LOCK:
        future = _JOBS.get(str(job_id))

    if future is None:
        return {"state": "unknown"}

    if not future.done():
        return {"state": "running"}

    try:
        return {"state": "completed", "result": future.result()}
    except Exception as exc:
        return {
            "state": "failed",
            "error": f"{type(exc).__name__}: {exc}",
        }


def forget_job(job_id: str) -> None:
    """Remove da memória o Future concluído, sem afetar o registro persistido."""
    with _JOBS_LOCK:
        future = _JOBS.get(str(job_id))
        if future is not None and future.done():
            _JOBS.pop(str(job_id), None)
