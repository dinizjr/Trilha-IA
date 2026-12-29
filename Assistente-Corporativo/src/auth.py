
"""
===============================================================================
MÓDULO: AUTH.PY
PROJETO: ASSISTENTE CORPORATIVO
===============================================================================

FINALIDADE
----------
Centralizar a autenticação dos usuários da aplicação utilizando o Supabase
Auth, permitindo login, manutenção da sessão, renovação dos tokens e logout.

RESPONSABILIDADES
-----------------
1. Autenticar usuários por e-mail e senha.
2. Criar um cliente Supabase utilizando a chave pública do projeto.
3. Armazenar os tokens da sessão no estado do Streamlit.
4. Restaurar e renovar sessões existentes.
5. Consultar o perfil do usuário na tabela public.profiles.
6. Verificar se a conta está ativa e possui um papel autorizado.
7. Encerrar a sessão e limpar os dados de autenticação.

ARQUITETURA DE SEGURANÇA
------------------------
Este módulo NÃO utiliza a chave SUPABASE_SERVICE_ROLE_KEY.

O cliente criado aqui utiliza SUPABASE_PUBLISHABLE_KEY e os tokens
individuais do usuário autenticado.

Dessa forma, as consultas ao PostgreSQL são realizadas respeitando as
políticas Row Level Security (RLS) configuradas no Supabase.

A chave administrativa permanece restrita aos módulos internos do backend,
como operações técnicas e métricas que realmente necessitem dela.

PAPÉIS DA APLICAÇÃO
-------------------
admin:
    Administrador do Assistente Corporativo.

support:
    Consulta indicadores e métricas técnicas autorizadas.

collaborator:
    Utiliza o assistente e acessa seus próprios dados.

IMPORTANTE
----------
A autorização não depende apenas da interface. As políticas RLS do PostgreSQL
continuam sendo responsáveis por proteger os registros no banco.

===============================================================================
"""
# permite adiar a avaliação das anotações de tipos.
from __future__ import annotations

# ---------------------------------------------------------------------------
# 1. IMPORTAÇÕES
# ---------------------------------------------------------------------------
# os:
#    Permite consultar variáveis de ambiente.
#
# typing:
#    Fornece tipos auxiliares para documentar os retornos das funções.
#
# streamlit:
#    Utilizado para armazenar os dados da sessão individual da aplicação.
#
# dotenv:
#    Carrega as configurações do arquivo .env durante o desenvolvimento local.
#
# supabase:
#    Fornece o cliente Python para comunicação com Supabase Auth e PostgreSQL.

import os
import time
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client

from src.activity_logger import mask_email, record_activity



# Carrega as variáveis definidas no arquivo .env.
#
# O parâmetro padrão não sobrescreve variáveis que já estejam configuradas
# diretamente no ambiente do sistema operacional.
load_dotenv()


# ---------------------------------------------------------------------------
# 2. IDENTIFICADORES DA SESSÃO STREAMLIT
# ---------------------------------------------------------------------------
# O Streamlit disponibiliza st.session_state para manter informações entre
# as reexecuções do script durante uma sessão do navegador.
#
# Utilizamos identificadores centralizados para evitar nomes repetidos
# espalhados pelo código e facilitar futuras alterações.
#
# ATENÇÃO:
# Os tokens são dados sensíveis. Não devem ser exibidos na interface,
# impressos nos logs ou enviados ao navegador por componentes externos.

SESSION_CLIENT = "auth_supabase_client"

SESSION_ACCESS_TOKEN = "auth_access_token"

SESSION_REFRESH_TOKEN = "auth_refresh_token"

SESSION_USER = "auth_user"

SESSION_PROFILE = "auth_profile"

# ---------------------------------------------------------------------------
# 2.1. CONTROLE DE DURAÇÃO DA SESSÃO
# ---------------------------------------------------------------------------
# A sessão terá duração máxima de 30 minutos a partir do login.
#
# Esse prazo é fixo: interações, consultas ou movimentações na aplicação
# NÃO renovam o tempo de duração.
#
# Foi Utilizado time.monotonic() para medir o tempo decorrido, pois esse relógio
# não depende de ajustes no horário do sistema operacional.
#
# O app.py utiliza st.fragment para verificar periodicamente o timeout
# local, sem executar consultas remotas a cada ciclo.

SESSION_LOGIN_TIMESTAMP = "auth_login_timestamp"

# Instante da última validação remota bem-sucedida de usuário e perfil.
SESSION_LAST_REMOTE_VALIDATION = "auth_last_remote_validation"

# Evita repetir get_user() e consulta a profiles em reruns próximos.
SESSION_REMOTE_VALIDATION_INTERVAL_SECONDS = 120

SESSION_TIMEOUT_SECONDS = 1800

# ---------------------------------------------------------------------------
# 3. EXCEÇÃO PERSONALIZADA
# ---------------------------------------------------------------------------
# AuthenticationError representa falhas controladas relacionadas ao
# processo de autenticação e autorização.
#
# A utilização de uma exceção própria permite diferenciar erros esperados,
# como conta bloqueada ou perfil inexistente, de falhas inesperadas do SDK.
#
# Assim, o app.py poderá tratar erros de autenticação sem precisar conhecer
# os detalhes internos da comunicação com o Supabase.


class AuthenticationError(RuntimeError):
    """Representa erros controlados de autenticação e autorização."""


def _record_auth_activity(
    action: str,
    *,
    actor_user_id: str | None = None,
    email: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    """Registra auditoria sem permitir que falhas afetem o fluxo de autenticação.

    O activity_logger já captura erros do Supabase. Este invólucro adicional
    protege o módulo caso ocorra uma falha inesperada na própria integração.
    E-mails são mascarados antes de serem enviados aos detalhes do evento.
    """
    safe_details = dict(details or {})

    if email:
        safe_details["email_masked"] = mask_email(email)

    try:
        record_activity(
            action,
            actor_user_id=actor_user_id,
            details=safe_details,
        )
    except Exception as error:
        # A auditoria nunca deve impedir login, logout ou validação da sessão.
        print(
            "[AUTH][AUDITORIA][ERRO] Falha inesperada ao registrar "
            f"{action}; tipo={type(error).__name__}.",
            flush=True,
        )


# ---------------------------------------------------------------------------
# 4. LEITURA DAS CONFIGURAÇÕES DO SUPABASE
# ---------------------------------------------------------------------------
# A aplicação pode ser executada em dois ambientes:
#
# DESENVOLVIMENTO LOCAL:
#    As configurações são obtidas do arquivo .env ou do ambiente do sistema.
#
# HOSPEDAGEM:
#    As configurações podem ser disponibilizadas por st.secrets.
#
# Essa função centraliza a leitura para que os demais métodos não precisem
# conhecer a origem das credenciais.
#
# A função não registra nem exibe o conteúdo das configurações.

def _read_setting(name: str) -> str | None:
    """
    Obtém uma configuração do ambiente ou dos Secrets do Streamlit.

    Args:
        name:
            Nome da variável de configuração.

    Returns:
        Valor encontrado ou None quando a configuração não estiver disponível.
    """

    # Primeiro verifica as variáveis de ambiente.
    value = os.getenv(name)

    if value:
        return value

    # Caso não encontre, tenta consultar os Secrets do Streamlit.
    #
    # O bloco try permite utilizar o módulo em ambientes nos quais o Streamlit
    # não esteja inicializado ou não possua Secrets configurados.
    try:
        value = st.secrets.get(name)

        if value:
            return str(value)

    except Exception:
        # Não exibimos detalhes internos das configurações.
        # A ausência será tratada pela função que solicitar a credencial.
        pass

    return None


# ---------------------------------------------------------------------------
# 5. CRIAÇÃO DO CLIENTE DE AUTENTICAÇÃO
# ---------------------------------------------------------------------------
# Diferentemente do cliente administrativo implementado em database.py,
# este cliente utiliza a chave pública do Supabase.
#
# A autenticação será realizada individualmente para cada usuário.
#
# Após o login, o SDK utilizará os tokens da sessão para identificar o usuário
# nas operações protegidas pelo PostgreSQL.
#
# NÃO utilizar SUPABASE_SERVICE_ROLE_KEY neste módulo.
#
# Isso é fundamental para preservar o funcionamento das políticas RLS.

def _create_auth_client() -> Client:
    """
    Cria um cliente Supabase destinado à autenticação dos usuários.

    Returns:
        Cliente Supabase inicializado com a chave pública.

    Raises:
        AuthenticationError:
            Quando URL ou chave pública não estiverem configuradas.
    """

    # Endereço do projeto Supabase.
    url = _read_setting("SUPABASE_URL")

    # Chave pública do projeto.
    #
    # Pode utilizar a chave Publishable atual ou, futuramente,
    # uma chave anon legada, caso seja necessário adaptar a configuração.
    publishable_key = _read_setting("SUPABASE_PUBLISHABLE_KEY")

    # Verifica se as duas configurações obrigatórias estão disponíveis.
    if not url or not publishable_key:
        raise AuthenticationError(
            "Configuração pública do Supabase não encontrada. "
            "Verifique SUPABASE_URL e SUPABASE_PUBLISHABLE_KEY."
        )

    # Inicializa o cliente.
    #
    # Neste momento ainda não existe uma identidade autenticada.
    # Ela será estabelecida posteriormente pelo método sign_in_with_password.
    started = time.perf_counter()
    try:
        client = create_client(url, publishable_key)
        print(f"[INIT][AUTH] create_client | {(time.perf_counter() - started) * 1000:.2f} ms | success", flush=True)
        return client
    except Exception as error:
        print(f"[INIT][AUTH] create_client | {(time.perf_counter() - started) * 1000:.2f} ms | error={type(error).__name__}", flush=True)
        raise


# ---------------------------------------------------------------------------
# 6. LIMPEZA DOS DADOS DE AUTENTICAÇÃO
# ---------------------------------------------------------------------------
# Remove os dados associados à identidade autenticada do estado do Streamlit.
#
# Essa função é utilizada:
#    - Durante o logout.
#    - Quando a sessão não puder ser restaurada.
#    - Quando a validação do usuário falhar.
#
# A limpeza evita que dados de uma sessão anterior permaneçam disponíveis
# depois de uma falha de autenticação ou troca de usuário.

def _clear_auth_state() -> None:
    """Remove os dados de autenticação armazenados no session_state."""

    auth_keys = (
        SESSION_CLIENT,
        SESSION_ACCESS_TOKEN,
        SESSION_REFRESH_TOKEN,
        SESSION_USER,
        SESSION_PROFILE,
        SESSION_LOGIN_TIMESTAMP,
        SESSION_LAST_REMOTE_VALIDATION,
    )

    for key in auth_keys:
        st.session_state.pop(key, None)


# ---------------------------------------------------------------------------
# 7. ARMAZENAMENTO DOS TOKENS
# ---------------------------------------------------------------------------
# Após um login bem-sucedido, o Supabase retorna uma sessão contendo:
#
# access_token:
#    Token utilizado para identificar o usuário nas requisições.
#
# refresh_token:
#    Token utilizado para renovar a sessão quando necessário.
#
# O SDK também mantém informações internas da sessão no cliente.
#
# Centralizamos o armazenamento para garantir que os tokens sejam tratados
# da mesma maneira durante o login e a renovação da sessão.

def _save_session(client: Client, session: Any) -> None:
    """
    Armazena o cliente e os tokens da sessão autenticada.

    Args:
        client:
            Cliente Supabase utilizado pelo usuário.

        session:
            Objeto de sessão retornado pelo SDK.
    """

    # Mantém o cliente autenticado disponível durante a sessão Streamlit.
    st.session_state[SESSION_CLIENT] = client

    # Armazena o token de acesso.
    st.session_state[SESSION_ACCESS_TOKEN] = session.access_token

    # Armazena o token de renovação.
    st.session_state[SESSION_REFRESH_TOKEN] = session.refresh_token


# ---------------------------------------------------------------------------
# 8. CONSULTA E VALIDAÇÃO DO PERFIL
# ---------------------------------------------------------------------------
# O Supabase Auth identifica a pessoa e valida suas credenciais.
#
# Entretanto, os papéis e o estado de acesso da aplicação ficam armazenados
# na tabela public.profiles.
#
# Por isso, após autenticar, precisamos consultar o perfil correspondente
# ao UUID retornado pelo Supabase Auth.
#
# A consulta utiliza o cliente autenticado, respeitando as políticas RLS.
#
# Não utilizamos o cliente administrativo para consultar o perfil do usuário.
#
# A tabela profiles deverá possuir, no mínimo:
#    id
#    role
#    status

def _load_profile(client: Client, user_id: str) -> dict:
    """
    Consulta e valida o perfil do usuário autenticado.

    Args:
        client:
            Cliente Supabase com a sessão do usuário.

        user_id:
            UUID retornado pelo Supabase Auth.

    Returns:
        Dicionário contendo os dados autorizados do perfil.

    Raises:
        AuthenticationError:
            Quando o perfil não existir, estiver bloqueado ou possuir
            um papel não autorizado.
    """

    # Consulta somente os campos necessários para a autorização.
    #
    # O filtro pelo UUID restringe a consulta ao próprio usuário.
    # A proteção definitiva também depende da política RLS existente.
    started = time.perf_counter()
    try:
        response = (
            client.table("profiles")
        .select("id, role, status")
        .eq("id", user_id)
            .maybe_single()
            .execute()
        )
        print(f"[INIT][AUTH] profile_query | {(time.perf_counter() - started) * 1000:.2f} ms | success", flush=True)
    except Exception as error:
        print(f"[INIT][AUTH] profile_query | {(time.perf_counter() - started) * 1000:.2f} ms | error={type(error).__name__}", flush=True)
        raise

    profile = response.data

    # Um usuário autenticado sem perfil correspondente não deve acessar
    # a aplicação. Isso evita liberar acesso sem uma autorização definida.
    if not profile:
        raise AuthenticationError(
            "Perfil do usuário não encontrado."
        )

    # Verifica o estado da conta.
    #
    # Somente contas com status active poderão utilizar o assistente.
    # Contas bloqueadas ou inativas terão o acesso negado.
    if profile.get("status") != "active":
        raise AuthenticationError(
            "Esta conta está inativa ou bloqueada."
        )

    # Verifica se o papel está entre os três papéis definidos no projeto.
    #
    # Essa validação impede que valores inesperados na tabela profiles
    # sejam tratados como permissões válidas pela aplicação.
    allowed_roles = (
        "admin",
        "support",
        "collaborator",
    )

    if profile.get("role") not in allowed_roles:
        raise AuthenticationError(
            "O perfil não possui um papel autorizado."
        )

    return profile


# ---------------------------------------------------------------------------
# 9. LOGIN
# ---------------------------------------------------------------------------
# Esta é a função principal de entrada na aplicação.
#
# O fluxo executado é:
#
# 1. Validar se e-mail e senha foram informados.
# 2. Criar o cliente público do Supabase.
# 3. Enviar as credenciais ao Supabase Auth.
# 4. Receber a identidade e a sessão autenticada.
# 5. Consultar o perfil na tabela profiles.
# 6. Verificar se a conta está ativa e possui papel autorizado.
# 7. Armazenar a sessão no estado do Streamlit.
#
# Se alguma etapa de autorização falhar, os dados de autenticação não serão
# mantidos como uma sessão válida da aplicação.


def sign_in(email: str, password: str) -> dict:
    """Autentica o usuário e registra a duração de cada etapa, sem expor credenciais."""
    total_started = time.perf_counter()
    etapa = "validacao_credenciais"
    timings = {}

    def log_step(name: str, started: float, status: str = "success") -> None:
        elapsed = (time.perf_counter() - started) * 1000
        timings[name] = elapsed
        print(f"[INIT][AUTH] {name} | {elapsed:.2f} ms | {status}", flush=True)

    # Normaliza o e-mail antes da validação para impedir que uma string
    # composta somente por espaços avance até a chamada remota.
    email = email.strip() if isinstance(email, str) else ""

    if not email or not password:
        _record_auth_activity(
            "login_failure",
            email=email,
            details={"stage": "validacao_credenciais", "reason": "credenciais_ausentes"},
        )
        raise AuthenticationError("Informe o e-mail e a senha.")

    try:
        etapa = "criacao_cliente"
        started = time.perf_counter()
        try:
            client = _create_auth_client()
            log_step("create_auth_client", started)
        except Exception as error:
            log_step("create_auth_client", started, f"error={type(error).__name__}")
            raise

        etapa = "supabase_auth_sign_in"
        started = time.perf_counter()
        try:
            response = client.auth.sign_in_with_password(
                {"email": email, "password": password}
            )
            session = response.session
            user = response.user
            if not session or not user:
                raise AuthenticationError("O Supabase não retornou uma sessão válida.")
            log_step("supabase_auth_sign_in", started)
        except Exception as error:
            log_step("supabase_auth_sign_in", started, f"error={type(error).__name__}")
            raise

        etapa = "consulta_perfil_profiles"
        started = time.perf_counter()
        try:
            profile = _load_profile(client, str(user.id))
            log_step("profile_validation_total", started)
        except Exception as error:
            log_step("profile_validation_total", started, f"error={type(error).__name__}")
            raise

        etapa = "armazenamento_sessao"
        started = time.perf_counter()
        _save_session(client, session)
        st.session_state[SESSION_USER] = {"id": str(user.id), "email": user.email}
        st.session_state[SESSION_PROFILE] = profile
        st.session_state[SESSION_LOGIN_TIMESTAMP] = time.monotonic()
        # O login acabou de validar usuário e perfil remotamente.
        st.session_state[SESSION_LAST_REMOTE_VALIDATION] = time.monotonic()
        log_step("save_session_state", started)

        etapa = "auditoria_login_success"
        started = time.perf_counter()
        _record_auth_activity(
            "login_success",
            actor_user_id=str(user.id),
            email=user.email or email,
            details={"stage": "login_concluido", "role": profile.get("role")},
        )
        log_step("audit_login_success", started)

        log_step("sign_in_total", total_started)
        return profile

    except AuthenticationError as error:
        authenticated_user = locals().get("user")
        started = time.perf_counter()
        _record_auth_activity(
            "login_failure",
            actor_user_id=str(authenticated_user.id) if authenticated_user else None,
            email=(getattr(authenticated_user, "email", None) or email),
            details={"stage": etapa, "reason": type(error).__name__},
        )
        log_step("audit_login_failure", started)
        print(
            f"[AUTH][ERRO] etapa={etapa} tipo={type(error).__name__} mensagem={str(error)}",
            flush=True,
        )
        try:
            if "client" in locals():
                client.auth.sign_out()
        except Exception as erro_logout:
            print(f"[AUTH][AVISO] Falha ao encerrar sessão após erro tipo={type(erro_logout).__name__}.", flush=True)
        _clear_auth_state()
        log_step("sign_in_total", total_started, f"error={type(error).__name__}")
        raise

    except Exception as error:
        authenticated_user = locals().get("user")
        started = time.perf_counter()
        _record_auth_activity(
            "login_failure",
            actor_user_id=str(authenticated_user.id) if authenticated_user else None,
            email=(getattr(authenticated_user, "email", None) or email),
            details={"stage": etapa, "reason": type(error).__name__},
        )
        log_step("audit_login_failure", started)
        print(
            f"[AUTH][ERRO] etapa={etapa} tipo={type(error).__name__} mensagem={str(error)}",
            flush=True,
        )
        try:
            if "client" in locals():
                client.auth.sign_out()
        except Exception as erro_logout:
            print(f"[AUTH][AVISO] Falha ao encerrar sessão após erro tipo={type(erro_logout).__name__}.", flush=True)
        _clear_auth_state()
        log_step("sign_in_total", total_started, f"error={type(error).__name__}")
        raise AuthenticationError(
            "Não foi possível autenticar. Verifique as credenciais, "
            "a conexão e a confirmação do endereço de e-mail."
        ) from error

def enforce_session_timeout() -> bool:
    """
    Verifica se a sessão permanece dentro do limite máximo de duração.

    Returns:
        True quando existe uma sessão dentro do prazo.
        False quando não existe horário de login ou quando a sessão expirou.
    """

    # Recupera o instante em que o usuário realizou o login.
    login_timestamp = st.session_state.get(SESSION_LOGIN_TIMESTAMP)

    # Sem horário de login, não existe uma sessão válida para este controle.
    # Isso também impede aproveitar sessões antigas sem prazo definido.
    if login_timestamp is None:

        # Se houver um cliente, tenta encerrar a sessão no Supabase.
        if st.session_state.get(SESSION_CLIENT) is not None:
            sign_out(activity_action="session_invalid")
        else:
            # Se restaram tokens sem cliente/horário de login, existe material
            # de sessão inconsistente que deve ser auditado antes da limpeza.
            has_orphaned_tokens = any(
                st.session_state.get(key)
                for key in (SESSION_ACCESS_TOKEN, SESSION_REFRESH_TOKEN)
            )

            if has_orphaned_tokens:
                previous_user = st.session_state.get(SESSION_USER) or {}
                _record_auth_activity(
                    "session_invalid",
                    actor_user_id=previous_user.get("id"),
                    email=previous_user.get("email"),
                    details={
                        "stage": "controle_timeout",
                        "reason": "login_timestamp_ausente",
                    },
                )

            # Mesmo sem cliente, remove tokens e demais dados eventualmente
            # deixados no estado da aplicação.
            _clear_auth_state()

        return False

    # Calcula o tempo transcorrido desde o login.
    elapsed_seconds = time.monotonic() - login_timestamp

    # Ao atingir 1800 segundos, encerra a sessão.
    if elapsed_seconds >= SESSION_TIMEOUT_SECONDS:
        sign_out(activity_action="session_expired")
        return False

    return True

# ---------------------------------------------------------------------------
# 10. RESTAURAÇÃO E RENOVAÇÃO DA SESSÃO
# ---------------------------------------------------------------------------
# O Streamlit executa novamente o script durante diversas interações.
#
# Por isso, precisamos recuperar a sessão existente e verificar se ela
# continua válida antes de permitir o acesso às funcionalidades protegidas.
#
# O refresh_token permite ao SDK renovar uma sessão expirada, desde que
# o token de renovação ainda seja válido.
#
# O método set_session recebe os dois tokens e permite reconstruir o cliente
# autenticado após uma reexecução na qual o objeto do cliente não esteja mais
# disponível no estado da aplicação.

def _restore_session_impl() -> bool:
    """
    Restaura e valida a sessão existente.

    Returns:
        True quando a sessão e o perfil forem válidos.
        False quando não houver uma sessão válida.
    """

    # Guarda a identidade antes de qualquer limpeza para permitir auditoria.
    previous_user = st.session_state.get(SESSION_USER) or {}
    previous_user_id = previous_user.get("id")
    previous_email = previous_user.get("email")
    had_session_material = any(
        st.session_state.get(key)
        for key in (SESSION_CLIENT, SESSION_ACCESS_TOKEN, SESSION_REFRESH_TOKEN)
    )

    # Verifica o limite máximo de duração antes de tentar restaurar
    # ou renovar os tokens do Supabase.
    if not enforce_session_timeout():
        return False

    # Primeiro verifica se o cliente já está armazenado na sessão Streamlit.
    client = st.session_state.get(SESSION_CLIENT)

    # Se não existir cliente, tenta reconstruí-lo utilizando os tokens.
    if client is None:
        access_token = st.session_state.get(SESSION_ACCESS_TOKEN)
        refresh_token = st.session_state.get(SESSION_REFRESH_TOKEN)

        # Sem os dois tokens, uma sessão parcialmente armazenada é inválida.
        if not access_token or not refresh_token:
            if had_session_material:
                _record_auth_activity(
                    "session_invalid",
                    actor_user_id=previous_user_id,
                    email=previous_email,
                    details={"stage": "restauracao", "reason": "tokens_ausentes"},
                )
                _clear_auth_state()
            return False

        try:
            # Cria um novo cliente utilizando a chave pública.
            client = _create_auth_client()

            # Solicita ao SDK a restauração da sessão.
            remote_started = time.perf_counter()
            response = client.auth.set_session(access_token, refresh_token)
            print(f"[INIT][AUTH] set_session | {(time.perf_counter() - remote_started) * 1000:.2f} ms | success", flush=True)

            if not response.session:
                _record_auth_activity(
                    "session_invalid",
                    actor_user_id=previous_user_id,
                    email=previous_email,
                    details={"stage": "restauracao", "reason": "sessao_nao_retornada"},
                )
                _clear_auth_state()
                return False

            # Atualiza os tokens armazenados caso tenham sido renovados.
            _save_session(client, response.session)

        except Exception as error:
            _record_auth_activity(
                "session_invalid",
                actor_user_id=previous_user_id,
                email=previous_email,
                details={
                    "stage": "restauracao",
                    "reason": type(error).__name__,
                },
            )
            _clear_auth_state()
            return False

    try:
        # Obtém a sessão atualmente mantida pelo SDK.
        session = client.auth.get_session()

        if not session:
            _record_auth_activity(
                "session_invalid",
                actor_user_id=previous_user_id,
                email=previous_email,
                details={"stage": "validacao", "reason": "sessao_ausente"},
            )
            _clear_auth_state()
            return False

        # Atualiza os tokens armazenados no Streamlit.
        _save_session(client, session)

        # Confirma que o token ainda representa uma identidade válida.
        remote_started = time.perf_counter()
        user_response = client.auth.get_user(session.access_token)
        user = user_response.user
        print(f"[INIT][AUTH] get_user | {(time.perf_counter() - remote_started) * 1000:.2f} ms | success", flush=True)

        if not user:
            _record_auth_activity(
                "session_invalid",
                actor_user_id=previous_user_id,
                email=previous_email,
                details={"stage": "validacao", "reason": "usuario_nao_retornado"},
            )
            _clear_auth_state()
            return False

        # Revalida o perfil a cada restauração.
        profile = _load_profile(client, str(user.id))

        # Atualiza os dados básicos da identidade autenticada.
        st.session_state[SESSION_USER] = {
            "id": str(user.id),
            "email": user.email,
        }

        # Atualiza o perfil e o papel autorizado.
        st.session_state[SESSION_PROFILE] = profile
        st.session_state[SESSION_LAST_REMOTE_VALIDATION] = time.monotonic()

        return True

    except Exception as error:
        current_user = locals().get("user")
        _record_auth_activity(
            "session_invalid",
            actor_user_id=(
                str(current_user.id) if current_user
                else previous_user_id
            ),
            email=(
                getattr(current_user, "email", None)
                if current_user else previous_email
            ),
            details={
                "stage": "validacao",
                "reason": type(error).__name__,
            },
        )
        _clear_auth_state()
        return False


def restore_session(*, force_remote_validation: bool = False) -> bool:
    """
    Restaura a sessão e evita validações remotas repetidas em reruns próximos.

    O limite absoluto da sessão é sempre verificado localmente. Usuário e perfil
    são revalidados no Supabase, no máximo, a cada
    SESSION_REMOTE_VALIDATION_INTERVAL_SECONDS, salvo quando force_remote_validation=True.
    """
    started = time.perf_counter()
    status = "success"

    try:
        # O timeout nunca depende do intervalo de cache.
        if not enforce_session_timeout():
            status = "invalid_or_absent"
            return False

        last_validation = st.session_state.get(SESSION_LAST_REMOTE_VALIDATION)
        client = st.session_state.get(SESSION_CLIENT)
        access_token = st.session_state.get(SESSION_ACCESS_TOKEN)
        refresh_token = st.session_state.get(SESSION_REFRESH_TOKEN)
        user = st.session_state.get(SESSION_USER)
        profile = st.session_state.get(SESSION_PROFILE)

        # Além da presença dos dados, confirma que usuário e perfil pertencem
        # à mesma identidade. Em caso de estado inconsistente, força a
        # restauração remota em vez de aceitar o cache.
        user_id = str(user.get("id") or "") if isinstance(user, dict) else ""
        profile_user_id = (
            str(profile.get("id") or "") if isinstance(profile, dict) else ""
        )
        identity_is_consistent = bool(user_id and profile_user_id == user_id)

        session_complete = all((
            client is not None,
            access_token,
            refresh_token,
            user,
            profile,
            identity_is_consistent,
        ))

        cache_is_fresh = (
            last_validation is not None
            and time.monotonic() - last_validation
            < SESSION_REMOTE_VALIDATION_INTERVAL_SECONDS
        )

        if (
            not force_remote_validation
            and session_complete
            and cache_is_fresh
        ):
            status = "cached"
            return True

        valid = _restore_session_impl()
        status = "success" if valid else "invalid_or_absent"
        return valid

    except Exception as error:
        status = f"error={type(error).__name__}"
        raise

    finally:
        elapsed = (time.perf_counter() - started) * 1000
        print(
            f"[INIT][AUTH] restore_session_total | {elapsed:.2f} ms | {status}",
            flush=True,
        )


# ---------------------------------------------------------------------------
# 11. OBTENÇÃO DO CLIENTE AUTENTICADO
# ---------------------------------------------------------------------------
# Os módulos responsáveis por histórico e operações dos usuários poderão
# solicitar o cliente autenticado por esta função.
#
# Antes de devolver o cliente, a sessão é restaurada e validada.
#
# Se a sessão estiver ausente, expirada ou inválida, retorna None.
#
# Isso evita que outros módulos utilizem diretamente um cliente sem
# verificar a identidade e o estado da conta.

def get_authenticated_client() -> Client | None:
    """
    Retorna o cliente autenticado após validar a sessão.

    Returns:
        Cliente Supabase autenticado ou None quando não houver sessão válida.
    """

    if not restore_session():
        return None

    return st.session_state.get(SESSION_CLIENT)


# ---------------------------------------------------------------------------
# 12. LOGOUT
# ---------------------------------------------------------------------------
# Encerra a sessão no Supabase e remove os dados locais de autenticação.
#
# A limpeza local é executada mesmo quando a chamada ao serviço falha.
#
# Dessa forma, a aplicação não mantém uma identidade autenticada no
# session_state depois que o usuário solicita sair.

def sign_out(*, activity_action: str | None = "logout") -> None:
    """Encerra a sessão e registra o evento apropriado antes da limpeza.

    activity_action pode ser "logout", "session_expired",
    "session_invalid" ou None para encerramentos internos sem novo evento.
    """

    client = st.session_state.get(SESSION_CLIENT)
    user = st.session_state.get(SESSION_USER) or {}

    # Captura os dados antes de limpar o estado da sessão.
    if activity_action:
        _record_auth_activity(
            activity_action,
            actor_user_id=user.get("id"),
            email=user.get("email"),
            details={"source": "auth.sign_out"},
        )

    if client is not None:

        try:
            # Solicita ao Supabase o encerramento da sessão.
            client.auth.sign_out()

        except Exception:
            # Mesmo que a comunicação com o serviço falhe, os dados locais
            # serão removidos para impedir a continuidade do acesso na UI.
            pass

    # Limpa cliente, tokens, identidade e perfil.
    _clear_auth_state()


# ---------------------------------------------------------------------------
# FIM DO MÓDULO
# ---------------------------------------------------------------------------
# Este arquivo ainda não controla a interface de login.
#
# A integração com app.py será realizada em uma etapa posterior, depois de:
#
# 1. Revisar este módulo no ambiente local.
# 2. Validar a compatibilidade dos métodos com o SDK instalado.
# 3. Testar login com uma conta real.
# 4. Testar conta bloqueada e perfil inexistente.
# 5. Testar restauração e renovação da sessão.
# 6. Testar logout.
#
# Somente depois desses testes o módulo será integrado à interface Streamlit.
# ---------------------------------------------------------------------------
