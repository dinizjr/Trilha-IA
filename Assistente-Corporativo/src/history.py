"""Persistência e autorização do histórico de conversas do Assistente Corporativo.

As operações usam o cliente administrativo somente no backend. Antes de cada
operação, a sessão Supabase é revalidada por auth.restore_session(); a identidade
e o papel são obtidos do estado autenticado do servidor, nunca de parâmetros da UI.
Como service_role ignora RLS, este módulo aplica explicitamente as regras:
- todos os perfis: somente conversas cujo user_id é o próprio UUID autenticado.
As permissões de métricas e administração são tratadas em módulos separados.

Estrutura utilizada (conforme public.conversations e public.messages):
conversations(id, user_id, title, created_at, updated_at)
messages(id, conversation_id, role, content, sources, execution_id, created_at)
"""

from __future__ import annotations

from typing import Any
from datetime import datetime, timezone
from src.database import get_supabase_client

_ALLOWED_ROLES = {"admin", "support", "collaborator"}


class HistoryAuthorizationError(PermissionError):
    """Indica tentativa de acessar histórico sem identidade/permissão válida."""


def _authorized_context() -> tuple[Any, str, str]:
    """Revalida a sessão e retorna cliente backend, UUID e papel confiáveis."""
    # Importação local evita dependência circular durante o carregamento dos módulos.
    import streamlit as st
    from src.auth import restore_session, SESSION_USER, SESSION_PROFILE

    if not restore_session():
        raise HistoryAuthorizationError("A sessão expirou. Entre novamente.")

    user = st.session_state.get(SESSION_USER) or {}
    profile = st.session_state.get(SESSION_PROFILE) or {}
    user_id = str(user.get("id") or "").strip()
    role = str(profile.get("role") or "").strip().lower()

    if not user_id or role not in _ALLOWED_ROLES:
        raise HistoryAuthorizationError("Identidade ou papel sem autorização para o histórico.")

    client = get_supabase_client(required=True)
    return client, user_id, role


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


def list_conversations() -> list[dict[str, Any]]:
    """Lista conversas visíveis ao usuário, da mais recente para a mais antiga."""
    client, user_id, role = _authorized_context()
    query = client.table("conversations").select("id,user_id,title,created_at,updated_at")
    query = query.eq("user_id", user_id)

    try:
        response = query.order("updated_at", desc=True).execute()
        return response.data or []

    except Exception as erro:
        print("[HISTORY][ERRO DETALHADO] Falha ao listar conversas.")
        print(f"Tipo: {type(erro).__name__}")
        print(f"Mensagem: {erro}")
        print(f"Detalhes: {getattr(erro, 'details', None)}")
        print(f"Código: {getattr(erro, 'code', None)}")
        print(f"Hint: {getattr(erro, 'hint', None)}")
        raise

def create_conversation(title: str = "Nova conversa") -> dict[str, Any]:
    """Cria uma conversa vinculada obrigatoriamente ao usuário autenticado."""
    client, user_id, _role = _authorized_context()
    response = client.table("conversations").insert({
        "user_id": user_id,
        "title": (title or "Nova conversa").strip()[:200] or "Nova conversa",
    }).execute()
    if not response.data:
        raise RuntimeError("O Supabase não retornou a conversa criada.")
    return response.data[0]


def load_messages(conversation_id: str) -> list[dict[str, Any]]:
    """Carrega mensagens e métricas da execução associada a cada resposta."""
    client, user_id, role = _authorized_context()
    _ensure_conversation_access(client, conversation_id, user_id, role)
    response = (
        client.table("messages")
        .select("id,conversation_id,role,content,sources,execution_id,created_at")
        .eq("conversation_id", str(conversation_id))
        .order("created_at")
        .order("id")
        .execute()
    )
    rows = response.data or []
    execution_ids = list(dict.fromkeys(
        str(row["execution_id"]) for row in rows
        if row.get("role") == "assistant" and row.get("execution_id")
    ))
    metrics_by_execution = {}
    total_by_execution = {}

    if execution_ids:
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
        except Exception as erro:
            # Telemetria indisponível não pode impedir a leitura das mensagens.
            print(f"[HISTORY][METRICS][AVISO] Falha ao recuperar métricas ({type(erro).__name__}): {erro}", flush=True)

    return [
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
