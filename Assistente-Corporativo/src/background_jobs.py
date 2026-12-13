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


def _trace(job_id: str, event: str, **details: Any) -> None:
    """Emite diagnóstico com timestamp UTC e flush imediato, sem dados sensíveis."""
    extra = " ".join(f"{key}={value}" for key, value in details.items())
    suffix = f" | {extra}" if extra else ""
    print(
        f"[RAG][TRACE][WORKER] utc={_utc_now()} | job={job_id} | event={event}{suffix}",
        flush=True,
    )


def _save_stage_metrics(client: Any | None, execution_id: str, stage_metrics: list[dict], *, job_id: str = "unknown") -> None:
    """Persiste métricas por etapa no Supabase; no local_demo elas vão ao SQLite."""
    if client is None:
        _trace(job_id, "metrics_remote_skipped", reason="client_none")
        return

    allowed = {
        "input_items", "output_items", "best_score", "input_tokens",
        "output_tokens", "model_name", "status", "error_code",
    }
    details_allowed = {"retrieved_details", "reranked_details", "details"}

    _trace(job_id, "metrics_remote_start", count=len(stage_metrics or []))
    for index, metric in enumerate(stage_metrics or [], start=1):
        try:
            payload = {
                "execution_id": str(execution_id),
                "stage_name": metric["stage_name"],
                "duration_ms": max(0, int(round(float(metric.get("duration_ms") or 0)))),
                "status": metric.get("status", "success"),
            }
            payload.update({key: value for key, value in metric.items() if key in allowed and value is not None})
            details = {key: value for key, value in metric.items() if key in details_allowed}
            if details:
                payload["details"] = details

            _trace(job_id, "metric_insert_start", index=index, stage=payload["stage_name"])
            client.table("rag_stage_metrics").insert(payload).execute()
            _trace(job_id, "metric_insert_done", index=index, stage=payload["stage_name"])
        except Exception as exc:
            # Telemetria é auxiliar: falha nela não deve descartar a resposta.
            print(
                "[METRICS][AVISO] Falha ao persistir etapa no Supabase "
                f"({type(exc).__name__}): {exc}", flush=True,
            )
    _trace(job_id, "metrics_remote_done")


def _persist_answer_supabase(client: Any, user_id: str, conversation_id: str, answer: str, sources: list, execution_id: str, *, job_id: str = "unknown") -> dict:
    """Valida a propriedade da conversa e grava a resposta no Supabase."""
    _trace(job_id, "conversation_owner_check_start")
    conversation_response = (
        client.table("conversations").select("id,user_id")
        .eq("id", str(conversation_id)).maybe_single().execute()
    )
    conversation = conversation_response.data
    _trace(job_id, "conversation_owner_check_done", found=bool(conversation), owner_matches=bool(conversation and str(conversation.get("user_id")) == str(user_id)))

    if not conversation or str(conversation.get("user_id")) != str(user_id):
        raise PermissionError("A conversa não pertence ao usuário que iniciou a execução.")

    _trace(job_id, "assistant_message_insert_start")
    response = client.table("messages").insert({
        "conversation_id": str(conversation_id), "role": "assistant", "content": answer,
        "sources": sources or [], "execution_id": str(execution_id),
    }).execute()
    if not response.data:
        raise RuntimeError("O Supabase não retornou a mensagem do assistente gravada.")
    _trace(job_id, "assistant_message_insert_done")

    _trace(job_id, "conversation_timestamp_update_start")
    client.table("conversations").update({"updated_at": _utc_now()}).eq("id", str(conversation_id)).execute()
    _trace(job_id, "conversation_timestamp_update_done")
    return response.data[0]


def _persist_answer_local(conversation_id: str, answer: str, sources: list, execution_id: str, stage_metrics: list[dict], total_time_ms: float) -> dict:
    """Grava resposta, fontes e métricas no SQLite do local_demo."""
    # Importação tardia: ambientes Supabase não precisam carregar este módulo.
    from src import local_history
    return local_history.save_message(
        conversation_id=str(conversation_id), role="assistant", content=answer,
        sources=sources or [], execution_id=str(execution_id),
        metrics=stage_metrics or [], total_time_ms=total_time_ms,
    )


def _run_rag_job(*, job_id: str, client: Any | None, user_id: str, conversation_id: str, question: str) -> dict:
    """Executa o grafo comum e persiste a resposta no backend selecionado."""
    started = time.perf_counter()
    execution_id = str(uuid.uuid4())
    status = "error"
    error_stage = None
    stage_metrics: list[dict] = []
    answer = "Não foi possível processar sua pergunta. Tente novamente."
    used_documents: list = []

    _trace(job_id, "worker_started", backend="supabase" if client is not None else "sqlite", execution_id=execution_id)

    # Só existe telemetria relacional remota quando há cliente Supabase.
    if client is not None:
        try:
            _trace(job_id, "execution_insert_start", execution_id=execution_id)
            client.table("rag_executions").insert({
                "execution_id": execution_id, "started_at": _utc_now(), "status": "running",
            }).execute()
            _trace(job_id, "execution_insert_done", execution_id=execution_id)

            _trace(job_id, "execution_owner_insert_start")
            client.table("rag_execution_owners").insert({
                "execution_id": execution_id, "user_id": str(user_id),
                "conversation_id": str(conversation_id),
            }).execute()
            _trace(job_id, "execution_owner_insert_done")
        except Exception as exc:
            print(
                "[METRICS][AVISO] Não foi possível iniciar telemetria "
                f"({type(exc).__name__}): {exc}", flush=True,
            )

    try:
        # O pipeline é idêntico em local_demo, local_supabase e cloud.
        # A diferença entre ambientes está somente na persistência.
        _trace(job_id, "graph_import_start")
        from src.graph import app as rag_graph
        _trace(job_id, "graph_import_done")

        _trace(job_id, "graph_invoke_start")
        result = rag_graph.invoke({"query": question, "stage_metrics": [], "execution_id": execution_id})
        _trace(job_id, "graph_invoke_done")

        answer = result["answer"]
        used_documents = result.get("used_documents", []) or []
        stage_metrics = result.get("stage_metrics", []) or []
        status = "success" if any(item.get("stage_name") == "gemini" for item in stage_metrics) else "no_documents"
        _trace(job_id, "graph_result_processed", status=status, documents=len(used_documents), metrics=len(stage_metrics))

    except Exception as exc:
        stage_metrics = getattr(exc, "stage_metrics", []) or []
        error_stage = getattr(exc, "stage_name", None)
        print(f"[RAG][ERRO] Falha no worker ({type(exc).__name__}): {exc}", flush=True)
        _trace(job_id, "graph_exception", exception=type(exc).__name__, stage=error_stage or "unknown")
        status = "error"

    # Congela o tempo do processamento antes da gravação no banco.
    elapsed_ms = max(0.0, (time.perf_counter() - started) * 1000)
    _trace(job_id, "rag_processing_finished", status=status, elapsed_ms=f"{elapsed_ms:.2f}")

    # No Supabase, grava cada etapa em sua tabela própria.
    # No local_demo, as mesmas métricas são armazenadas no JSON da mensagem.
    _trace(job_id, "stage_metrics_persistence_start")
    _save_stage_metrics(client, execution_id, stage_metrics, job_id=job_id)
    _trace(job_id, "stage_metrics_persistence_done")

    if client is not None:
        try:
            _trace(job_id, "execution_update_start", status=status)
            client.table("rag_executions").update({
                "finished_at": _utc_now(), "total_time_ms": max(0, int(round(elapsed_ms))),
                "status": status, **({"error_stage": error_stage} if error_stage else {}),
            }).eq("execution_id", execution_id).execute()
            _trace(job_id, "execution_update_done", status=status)
        except Exception as exc:
            print(
                "[METRICS][AVISO] Falha ao finalizar telemetria "
                f"({type(exc).__name__}): {exc}", flush=True,
            )
            _trace(job_id, "execution_update_exception", exception=type(exc).__name__)

        # A conclusão só ocorre depois de a resposta ser persistida.
        _trace(job_id, "answer_persistence_start", backend="supabase")
        saved_message = _persist_answer_supabase(
            client=client, user_id=user_id, conversation_id=conversation_id,
            answer=answer, sources=used_documents, execution_id=execution_id, job_id=job_id,
        )
        _trace(job_id, "answer_persistence_done", backend="supabase")
    else:
        _trace(job_id, "answer_persistence_start", backend="sqlite")
        saved_message = _persist_answer_local(
            conversation_id=conversation_id, answer=answer, sources=used_documents,
            execution_id=execution_id, stage_metrics=stage_metrics, total_time_ms=elapsed_ms,
        )
        _trace(job_id, "answer_persistence_done", backend="sqlite")

    print(
        f"[RAG][BACKGROUND] Persistência concluída | backend="
        f"{'supabase' if client is not None else 'sqlite'} | status={status} "
        f"| elapsed_ms={elapsed_ms:.2f} | execution_id={execution_id}", flush=True,
    )
    _trace(job_id, "worker_finished", status=status, execution_id=execution_id)
    return {
        "job_id": job_id, "execution_id": execution_id,
        "message_id": saved_message.get("id"), "status": status,
        "total_time_ms": elapsed_ms,
    }


def submit_rag_job(*, client: Any | None = None, user_id: str, conversation_id: str, question: str) -> str:
    """Agenda o trabalho; client=None seleciona a persistência SQLite local."""
    job_id = str(uuid.uuid4())
    print(f"[RAG][TRACE][SUBMIT] utc={_utc_now()} | job={job_id} | event=submit_start", flush=True)
    future = _EXECUTOR.submit(
        _run_rag_job, job_id=job_id, client=client, user_id=str(user_id),
        conversation_id=str(conversation_id), question=question,
    )
    with _JOBS_LOCK:
        _JOBS[job_id] = future
    print(f"[RAG][TRACE][SUBMIT] utc={_utc_now()} | job={job_id} | event=submit_done", flush=True)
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
        return {"state": "failed", "error": f"{type(exc).__name__}: {exc}"}


def forget_job(job_id: str) -> None:
    """Remove da memória o Future concluído, sem afetar o registro persistido."""
    with _JOBS_LOCK:
        future = _JOBS.get(str(job_id))
        if future is not None and future.done():
            _JOBS.pop(str(job_id), None)
