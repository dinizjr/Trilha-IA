"""
===============================================================================
MÓDULO: ACTIVITY_LOGGER.PY
PROJETO: ASSISTENTE CORPORATIVO
===============================================================================

FINALIDADE
----------
Centralizar a gravação de eventos de auditoria na tabela public.activity_logs.

SEGURANÇA
---------
- Utiliza o cliente administrativo do backend (src.database).
- Nunca utiliza a chave pública do usuário para gravar eventos.
- Nunca recebe nem armazena senha, access_token ou refresh_token.
- A chave service_role permanece no servidor.
- Falhas na auditoria não devem interromper login, logout ou validação
  de sessão. O erro é registrado apenas no log técnico do servidor.

EVENTOS PREVISTOS
-----------------
login_success
login_failure
logout
session_expired
session_invalid

IMPORTANTE
----------
O backend precisa possuir privilégio SQL INSERT em public.activity_logs.
A tabela utiliza id IDENTITY ALWAYS, portanto o identificador é gerado
automaticamente pelo PostgreSQL.
===============================================================================
"""

from __future__ import annotations

from typing import Any, Mapping

from src.database import get_supabase_client


# Lista de eventos aceitos. Evita que chamadas acidentais gravem ações
# arbitrárias na tabela de auditoria.
ALLOWED_ACTIVITY_ACTIONS = {
    "login_success",
    "login_failure",
    "logout",
    "session_expired",
    "session_invalid",
}


def mask_email(email: str | None) -> str | None:
    """
    Mascara um e-mail para permitir correlação operacional sem armazená-lo
    integralmente nos detalhes do evento.

    Exemplo:
        diniz@example.com -> d***z@example.com
    """
    if not email:
        return None

    normalized = email.strip()

    if "@" not in normalized:
        return "***"

    local_part, domain = normalized.split("@", 1)

    if not local_part:
        return f"***@{domain}"

    if len(local_part) == 1:
        masked_local = "*"
    elif len(local_part) == 2:
        masked_local = f"{local_part[0]}*"
    else:
        masked_local = f"{local_part[0]}{'*' * (len(local_part) - 2)}{local_part[-1]}"

    return f"{masked_local}@{domain}"


def record_activity(
    action: str,
    *,
    actor_user_id: str | None = None,
    target_user_id: str | None = None,
    details: Mapping[str, Any] | None = None,
) -> bool:
    """
    Insere um evento na tabela public.activity_logs.

    Args:
        action:
            Um dos eventos definidos em ALLOWED_ACTIVITY_ACTIONS.

        actor_user_id:
            UUID do usuário que realizou a ação. Pode ser None, por exemplo,
            quando a tentativa de login falha antes de identificar o usuário.

        target_user_id:
            UUID do usuário afetado, quando aplicável.

        details:
            Metadados não sensíveis em formato compatível com JSON.

    Returns:
        True quando o Supabase confirma a operação.
        False quando a gravação não é realizada ou falha.

    Observação:
        A falha de auditoria não é propagada para o fluxo principal da aplicação.
        Isso evita que uma indisponibilidade da tabela impeça o usuário de
        autenticar ou encerrar sua sessão.
    """

    if action not in ALLOWED_ACTIVITY_ACTIONS:
        print(
            "[ACTIVITY_LOGGER][AVISO] Evento não permitido; "
            f"action={action!r}.",
            flush=True,
        )
        return False

    # Obtém o cliente administrativo centralizado. A chave service_role
    # não é duplicada nem lida diretamente neste módulo.
    try:
        client = get_supabase_client(required=False)

        if client is None:
            print(
                "[ACTIVITY_LOGGER][AVISO] Cliente Supabase indisponível; "
                f"evento não registrado: {action}.",
                flush=True,
            )
            return False

        payload: dict[str, Any] = {
            "action": action,
            "actor_user_id": actor_user_id,
            "target_user_id": target_user_id,
            "details": dict(details or {}),
        }

        # Não informamos id nem created_at:
        # - id é IDENTITY ALWAYS e será gerado pelo PostgreSQL.
        # - created_at possui DEFAULT now().
        client.table("activity_logs").insert(payload).execute()

        print(
            f"[ACTIVITY_LOGGER] Evento registrado: {action}.",
            flush=True,
        )
        return True

    except Exception as error:
        # Mantém o diagnóstico técnico sem imprimir detalhes retornados pela API,
        # que podem expor informações internas do projeto ou da infraestrutura.
        error_code = getattr(error, "code", None)

        print(
            "[ACTIVITY_LOGGER][ERRO] Falha ao registrar evento "
            f"{action}; tipo={type(error).__name__}; code={error_code}.",
            flush=True,
        )

        return False
