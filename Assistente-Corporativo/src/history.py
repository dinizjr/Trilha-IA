"""Persistência e autorização do histórico de conversas do Assistente Corporativo.

As operações usam o cliente administrativo somente no backend. Operações normais
revalidam a sessão por auth.restore_session(). No bootstrap inicial, app.py valida
a sessão uma vez e reutiliza um contexto interno apenas durante a leitura do histórico.
A identidade e o papel vêm do estado autenticado do servidor, nunca da UI.
Como service_role ignora RLS, este módulo aplica explicitamente as regras:
- todos os perfis: somente conversas cujo user_id é o próprio UUID autenticado.
As permissões de métricas e administração são tratadas em módulos separados.

Estrutura utilizada (conforme public.conversations e public.messages):
conversations(id, user_id, title, created_at, updated_at)
messages(id, conversation_id, role, content, sources, execution_id, created_at)
"""
# annotations: permite usar tipos de dados do futuro (Python 3.10+) para anotações de tipo, como list[str] e dict[str, Any].
from __future__ import annotations

# Any: tipo genérico que pode representar qualquer valor, usado para tipagem flexível.
from typing import Any

# dataclass: fornece um decorador e funções para criar classes de dados imutáveis ou mutáveis com menos código boilerplate.
from dataclasses import dataclass

# datetime, timezone: fornece classes para manipulação de datas e fusos horários, usado para registrar timestamps UTC.
from datetime import datetime, timezone

# time: fornece funções para medir o tempo de execução, usado para logging de desempenho.
import time

# get_supabase_client: fornece acesso ao Supabase com service_role, usado apenas no backend para operações administrativas.
from src.database import get_supabase_client

# zoneinfo: fornece suporte a fusos horários, utilizado para converter timestamps UTC para o horário de Brasília (UTC-3).
from zoneinfo import ZoneInfo

_ALLOWED_ROLES = {"admin", "support", "collaborator"}


class HistoryAuthorizationError(PermissionError):
    """Indica tentativa de acessar histórico sem identidade/permissão válida."""


@dataclass(frozen=True)
class _HistoryContext:
    """Contexto autenticado reutilizável durante um único bootstrap do histórico."""

    client: Any
    user_id: str
    role: str
    access_token: str


def _authorized_context(
    context: _HistoryContext | None = None,
    *,
    session_already_validated: bool = False,
) -> tuple[Any, str, str]:
    """Retorna contexto confiável; revalida a sessão salvo no bootstrap controlado."""
    import streamlit as st
    from src.auth import (
        restore_session,
        SESSION_USER,
        SESSION_PROFILE,
        SESSION_ACCESS_TOKEN,
    )

    if context is None and not session_already_validated:
        started = time.perf_counter()
        if not restore_session():
            print(
                f"[INIT][HISTORY] restore_session_in_authorized_context | {(time.perf_counter() - started) * 1000:.2f} ms | invalid",
                flush=True,
            )
            raise HistoryAuthorizationError("A sessão expirou. Entre novamente.")
        print(
            f"[INIT][HISTORY] restore_session_in_authorized_context | {(time.perf_counter() - started) * 1000:.2f} ms | success",
            flush=True,
        )

    user = st.session_state.get(SESSION_USER) or {}
    profile = st.session_state.get(SESSION_PROFILE) or {}
    user_id = str(user.get("id") or "").strip()
    role = str(profile.get("role") or "").strip().lower()
    access_token = str(st.session_state.get(SESSION_ACCESS_TOKEN) or "")

    if not user_id or role not in _ALLOWED_ROLES or not access_token:
        raise HistoryAuthorizationError("Identidade ou papel sem autorização para o histórico.")

    if context is not None:
        # O contexto só pode ser reutilizado enquanto identidade, papel e token
        # continuarem iguais aos validados no início deste bootstrap.
        if (
            not isinstance(context, _HistoryContext)
            or context.user_id != user_id
            or context.role != role
            or context.access_token != access_token
        ):
            raise HistoryAuthorizationError("O contexto de autenticação foi alterado ou expirou.")
        return context.client, context.user_id, context.role

    started = time.perf_counter()
    try:
        client = get_supabase_client(required=True)
        print(
            f"[INIT][HISTORY] get_backend_client | {(time.perf_counter() - started) * 1000:.2f} ms | success",
            flush=True,
        )
    except Exception as error:
        print(
            f"[INIT][HISTORY] get_backend_client | {(time.perf_counter() - started) * 1000:.2f} ms | error={type(error).__name__}",
            flush=True,
        )
        raise

    return client, user_id, role


def get_bootstrap_context() -> _HistoryContext:
    """Cria contexto para o bootstrap após app.py validar restore_session().

    Não realiza uma segunda chamada remota de autenticação. Deve ser chamado
    somente imediatamente após restore_session() retornar True no app.py.
    """
    client, user_id, role = _authorized_context(session_already_validated=True)
    import streamlit as st
    from src.auth import SESSION_ACCESS_TOKEN

    access_token = str(st.session_state.get(SESSION_ACCESS_TOKEN) or "")
    if not access_token:
        raise HistoryAuthorizationError("Token de sessão ausente durante o bootstrap.")

    return _HistoryContext(
        client=client,
        user_id=user_id,
        role=role,
        access_token=access_token,
    )

def _ensure_conversation_access(client: Any, conversation_id: str, user_id: str, role: str) -> dict:
    """Confirma existência e autorização da conversa antes de ler/alterar mensagens."""
    query = client.table("conversations").select("id,user_id,title") .eq("id", str(conversation_id))
    query = query.eq("user_id", user_id)
    response = query.maybe_single().execute()
    conversation = response.data
    if not conversation:
        # Não diferencia inexistência de falta de permissão para evitar enumeração.
        raise HistoryAuthorizationError("Conversa não encontrada ou sem permissão de acesso.")
    return conversation


def list_conversations(*, _context: _HistoryContext | None = None) -> list[dict[str, Any]]:
    """Lista conversas; aceita contexto validado apenas no bootstrap inicial."""
    total_started = time.perf_counter()
    client, user_id, role = _authorized_context(_context)
    query = client.table("conversations").select("id,user_id,title,created_at,updated_at")
    query = query.eq("user_id", user_id)

    started = time.perf_counter()
    try:
        response = query.order("updated_at", desc=True).execute()
        rows = response.data or []
        print(
            f"[INIT][HISTORY] list_conversations_query | {(time.perf_counter() - started) * 1000:.2f} ms | rows={len(rows)}",
            flush=True,
        )
        return rows
    except Exception as error:
        print(
            f"[INIT][HISTORY] list_conversations_query | {(time.perf_counter() - started) * 1000:.2f} ms | error={type(error).__name__}",
            flush=True,
        )
        print("[HISTORY][ERRO DETALHADO] Falha ao listar conversas.")
        print(f"Tipo: {type(error).__name__}")
        print(f"Mensagem: {error}")
        print(f"Detalhes: {getattr(error, 'details', None)}")
        print(f"Código: {getattr(error, 'code', None)}")
        print(f"Hint: {getattr(error, 'hint', None)}")
        raise
    finally:
        print(
            f"[INIT][HISTORY] list_conversations_total | {(time.perf_counter() - total_started) * 1000:.2f} ms | finished",
            flush=True,
        )

def create_conversation(title: str | None = None) -> dict[str, Any]:
    # Cria uma conversa com título personalizado ou data e hora de criação.
    client, user_id, _role = _authorized_context()

    clean_title = (title or "").strip()
    if not clean_title:
        clean_title = datetime.now(
            ZoneInfo("America/Sao_Paulo")
        ).strftime("Conversa %d/%m/%Y – %H:%M")

    response = client.table("conversations").insert({
        "user_id": user_id,
        "title": clean_title[:200],
    }).execute()
    if not response.data:
        raise RuntimeError("O Supabase não retornou a conversa criada.")
    return response.data[0]


def load_messages(
    conversation_id: str,
    *,
    _context: _HistoryContext | None = None,
) -> list[dict[str, Any]]:
    """Carrega mensagens e métricas, preservando a autorização por conversa."""
    total_started = time.perf_counter()
    client, user_id, role = _authorized_context(_context)

    started = time.perf_counter()
    _ensure_conversation_access(client, conversation_id, user_id, role)
    print(
        f"[INIT][HISTORY] verify_conversation_access | {(time.perf_counter() - started) * 1000:.2f} ms | success",
        flush=True,
    )

    started = time.perf_counter()
    response = (
        client.table("messages")
        .select("id,conversation_id,role,content,sources,execution_id,created_at")
        .eq("conversation_id", str(conversation_id))
        .order("created_at")
        .order("id")
        .execute()
    )
    rows = response.data or []
    print(
        f"[INIT][HISTORY] load_messages_query | {(time.perf_counter() - started) * 1000:.2f} ms | rows={len(rows)}",
        flush=True,
    )

    execution_ids = list(dict.fromkeys(
        str(row["execution_id"]) for row in rows
        if row.get("role") == "assistant" and row.get("execution_id")
    ))
    metrics_by_execution = {}
    total_by_execution = {}

    if execution_ids:
        started = time.perf_counter()
        try:
            stages = (
                client.table("rag_stage_metrics")
                .select("execution_id,stage_name,duration_ms,input_items,output_items,best_score,input_tokens,output_tokens,model_name,status,error_code,details")
                .in_("execution_id", execution_ids)
                .order("created_at")
                .execute()
            )
            for metric in stages.data or []:
                execution_id = str(metric.get("execution_id"))
                details = metric.get("details") or {}
                normalized = {k: v for k, v in metric.items() if k not in {"execution_id", "details"}}
                if isinstance(details, dict):
                    normalized.update(details)
                metrics_by_execution.setdefault(execution_id, []).append(normalized)
            print(
                f"[INIT][HISTORY] load_stage_metrics | {(time.perf_counter() - started) * 1000:.2f} ms | rows={len(stages.data or [])}",
                flush=True,
            )

            started = time.perf_counter()
            executions = (
                client.table("rag_executions")
                .select("execution_id,total_time_ms")
                .in_("execution_id", execution_ids)
                .execute()
            )
            total_by_execution = {
                str(item.get("execution_id")): item.get("total_time_ms")
                for item in (executions.data or [])
            }
            print(
                f"[INIT][HISTORY] load_execution_totals | {(time.perf_counter() - started) * 1000:.2f} ms | rows={len(executions.data or [])}",
                flush=True,
            )
        except Exception as error:
            print(
                f"[INIT][HISTORY] load_metrics_queries | {(time.perf_counter() - started) * 1000:.2f} ms | error={type(error).__name__}",
                flush=True,
            )
            print(
                f"[HISTORY][METRICS][AVISO] Falha ao recuperar métricas ({type(error).__name__}): {error}",
                flush=True,
            )

    result = [
        {
            "role": row.get("role"),
            "content": row.get("content", ""),
            "sources": row.get("sources") or [],
            "metrics": metrics_by_execution.get(str(row.get("execution_id") or ""), []),
            "total_time_ms": total_by_execution.get(str(row.get("execution_id") or "")),
            "message_id": row.get("id"),
            "execution_id": row.get("execution_id"),
        }
        for row in rows
    ]
    print(
        f"[INIT][HISTORY] load_messages_total | {(time.perf_counter() - total_started) * 1000:.2f} ms | messages={len(result)}",
        flush=True,
    )
    return result

def save_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: list | None = None,
    execution_id: str | None = None,
) -> dict[str, Any]:
    """Grava pergunta/resposta após validar sessão, papel e acesso à conversa."""
    if role not in {"user", "assistant"}:
        raise ValueError("Papel de mensagem inválido.")
    if not isinstance(content, str):
        raise TypeError("O conteúdo da mensagem deve ser texto.")

    client, user_id, app_role = _authorized_context()
    _ensure_conversation_access(client, conversation_id, user_id, app_role)
    response = client.table("messages").insert({
        "conversation_id": str(conversation_id),
        "role": role,
        "content": content,
        "sources": sources or [],
        **({"execution_id": str(execution_id)} if execution_id else {}),
    }).execute()
    if not response.data:
        raise RuntimeError("O Supabase não retornou a mensagem gravada.")

    # Atualiza updated_at para ordenar a conversa pela atividade mais recente.
    client.table("conversations").update({
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", str(conversation_id)).execute()
    return response.data[0]


def rename_conversation(conversation_id: str, title: str) -> bool:
    """Renomeia uma conversa visível; colaborador só pode renomear a própria."""
    clean_title = (title or "").strip()
    if not clean_title:
        raise ValueError("O título da conversa não pode ficar vazio.")
    client, user_id, role = _authorized_context()
    _ensure_conversation_access(client, conversation_id, user_id, role)
    query = client.table("conversations").update({
        "title": clean_title[:200],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", str(conversation_id))
    query = query.eq("user_id", user_id)
    query.execute()
    return True
