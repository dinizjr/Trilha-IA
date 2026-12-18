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
import time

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
    """Insere auditoria e mede separadamente aquisição do cliente e INSERT."""
    total_started = time.perf_counter()

    def log_step(name: str, started: float, status: str) -> None:
        print(
            f"[INIT][AUDIT] {name} | {(time.perf_counter() - started) * 1000:.2f} ms | {status}",
            flush=True,
        )

    if action not in ALLOWED_ACTIVITY_ACTIONS:
        print(
            "[ACTIVITY_LOGGER][AVISO] Evento não permitido; "
            f"action={action!r}.",
            flush=True,
        )
        return False

    try:
        started = time.perf_counter()
        try:
            client = get_supabase_client(required=False)
            log_step("get_supabase_client", started, "success" if client is not None else "unavailable")
        except Exception as error:
            log_step("get_supabase_client", started, f"error={type(error).__name__}")
            raise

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

        started = time.perf_counter()
        try:
            client.table("activity_logs").insert(payload).execute()
            log_step(f"insert_{action}", started, "success")
        except Exception as error:
            log_step(f"insert_{action}", started, f"error={type(error).__name__}")
            raise

        print(
            f"[ACTIVITY_LOGGER] Evento registrado: {action}.",
            flush=True,
        )
        return True

    except Exception as error:
        error_code = getattr(error, "code", None)
        print(
            "[ACTIVITY_LOGGER][ERRO] Falha ao registrar evento "
            f"{action}; tipo={type(error).__name__}; code={error_code}.",
            flush=True,
        )
        return False

    finally:
        log_step(f"record_activity_total_{action}", total_started, "finished")

