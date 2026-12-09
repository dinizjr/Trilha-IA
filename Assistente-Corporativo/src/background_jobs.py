"""Execução desacoplada do RAG para não depender do ciclo de renderização do Streamlit.

O worker não acessa st.session_state nem executa comandos de interface. Ele recebe
os identificadores já validados pela aplicação, executa o LangGraph e persiste
resposta e métricas antes de marcar o trabalho como concluído.

Observação: o executor é mantido em memória do processo. Ele protege contra
reruns/navegação dentro do mesmo processo Streamlit, mas não substitui uma fila
externa durável para recuperação após reinicialização/crash do servidor.
"""
from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from datetime import datetime, timezone
import threading
import time
import uuid
from typing import Any

# Um worker por processo evita inferências simultâneas concorrentes no modelo
# CrossEncoder/CUDA e mantém o consumo de memória previsível nesta aplicação.
_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="rag-worker")
_JOBS: dict[str, Future] = {}
_JOBS_LOCK = threading.Lock()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _save_stage_metrics(client: Any, execution_id: str, stage_metrics: list[dict]) -> None:
    """Persiste métricas das etapas sem depender de src.metrics ou Streamlit."""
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
            payload.update({key: value for key, value in metric.items() if key in allowed and value is not None})
            details = {key: value for key, value in metric.items() if key in details_allowed}
            if details:
                payload["details"] = details
            client.table("rag_stage_metrics").insert(payload).execute()
        except Exception as exc:
            # Uma falha de telemetria não deve descartar a resposta do usuário.
            print(f"[METRICS][AVISO] Falha ao persistir etapa no worker ({type(exc).__name__}).")


def _persist_answer(
    client: Any, user_id: str, conversation_id: str,
    answer: str, sources: list, execution_id: str,
) -> dict:
    """Confirma a propriedade da conversa e grava a resposta no Supabase."""
    conversation_response = (
        client.table("conversations")
        .select("id,user_id")
        .eq("id", str(conversation_id))
        .maybe_single()
        .execute()
    )
    conversation = conversation_response.data
    if not conversation or str(conversation.get("user_id")) != str(user_id):
        raise PermissionError("A conversa não pertence ao usuário que iniciou a execução.")

    response = client.table("messages").insert({
        "conversation_id": str(conversation_id),
        "role": "assistant",
        "content": answer,
        "sources": sources or [],
        "execution_id": str(execution_id),
    }).execute()
    if not response.data:
        raise RuntimeError("O Supabase não retornou a mensagem do assistente gravada.")

    client.table("conversations").update({"updated_at": _utc_now()}).eq("id", str(conversation_id)).execute()
    return response.data[0]


def _run_rag_job(
    *, job_id: str, client: Any, user_id: str, conversation_id: str, question: str,
) -> dict:
    """Executa o RAG e grava a resposta sem acessar o contexto do Streamlit."""
    started = time.perf_counter()
    execution_id = str(uuid.uuid4())
    status = "error"
    error_stage = None
    stage_metrics: list[dict] = []
    answer = "Não foi possível processar sua pergunta. Tente novamente."
    used_documents: list = []

    # Registra a execução antes do grafo. A telemetria é auxiliar e não impede o RAG.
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
        print(f"[METRICS][AVISO] Não foi possível iniciar telemetria ({type(exc).__name__}).")

    try:
        # Importação tardia preserva o carregamento sob demanda dos modelos.
        from src.graph import app as rag_graph

        result = rag_graph.invoke({"query": question, "stage_metrics": [], "execution_id": execution_id})
        answer = result["answer"]
        used_documents = result.get("used_documents", []) or []
        stage_metrics = result.get("stage_metrics", []) or []
        status = "success" if any(item.get("stage_name") == "gemini" for item in stage_metrics) else "no_documents"
    except Exception as exc:
        stage_metrics = getattr(exc, "stage_metrics", []) or []
        error_stage = getattr(exc, "stage_name", None)
        print(f"[RAG][ERRO] Falha no worker ({type(exc).__name__}): {exc}")
        status = "error"

    # Métricas são gravadas antes da resposta, mas nunca podem bloquear a gravação.
    _save_stage_metrics(client, execution_id, stage_metrics)
    try:
        client.table("rag_executions").update({
            "finished_at": _utc_now(),
            "total_time_ms": max(0, int(round((time.perf_counter() - started) * 1000))),
            "status": status,
            **({"error_stage": error_stage} if error_stage else {}),
        }).eq("execution_id", execution_id).execute()
    except Exception as exc:
        print(f"[METRICS][AVISO] Falha ao finalizar telemetria ({type(exc).__name__}).")

    # A conclusão do job só ocorre depois desta gravação.
    saved_message = _persist_answer(client, user_id, conversation_id, answer, used_documents, execution_id)
    return {
        "job_id": job_id,
        "execution_id": execution_id,
        "message_id": saved_message.get("id"),
        "status": status,
        "total_time_ms": (time.perf_counter() - started) * 1000,
    }


def submit_rag_job(*, client: Any, user_id: str, conversation_id: str, question: str) -> str:
    """Agenda um trabalho independente do rerun atual do Streamlit."""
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
    """Retorna estado resumido do trabalho para a interface."""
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
    """Remove da memória o Future já concluído, sem afetar o registro no banco."""
    with _JOBS_LOCK:
        future = _JOBS.get(str(job_id))
        if future is not None and future.done():
            _JOBS.pop(str(job_id), None)
