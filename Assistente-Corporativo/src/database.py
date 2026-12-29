"""Conexão centralizada com o Supabase do Assistente Corporativo.

Este módulo disponibiliza um único cliente Supabase para os demais módulos
do backend (métricas, conversas, autenticação e administração de usuários).

Configuração esperada no ambiente do servidor:
    SUPABASE_URL
    SUPABASE_SERVICE_ROLE_KEY

As credenciais podem ser fornecidas por variáveis de ambiente ou, quando o
Streamlit estiver disponível, pelos Secrets da aplicação. A chave de serviço
nunca deve ser enviada ao navegador ou versionada no Git.

A pasta database/chroma_db da raiz do projeto é independente deste módulo e
continua sendo utilizada exclusivamente pelo ChromaDB.
"""

from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv

# Carrega o .env local sem sobrescrever variáveis já definidas no ambiente.
load_dotenv()

# ---------------------------------------------------------------------------
# CACHE DO CLIENTE
# ---------------------------------------------------------------------------
# O cliente Supabase é reutilizado pelos módulos do backend. Isso evita criar
# uma nova instância a cada operação de banco de dados.
#
# _client_credentials guarda as credenciais usadas na inicialização. Assim,
# se as credenciais mudarem durante testes ou desenvolvimento, a função pode
# detectar a diferença e criar um cliente novo.

_client: Any | None = None
_client_credentials: tuple[str, str] | None = None


class SupabaseConfigurationError(RuntimeError):
    """Indica ausência ou falha na configuração do cliente Supabase."""


# ---------------------------------------------------------------------------
# LEITURA DAS CONFIGURAÇÕES
# ---------------------------------------------------------------------------
# A leitura das credenciais foi centralizada para que o restante do projeto não
# precise saber se está rodando localmente ou no Streamlit Cloud.
def _read_setting(name: str) -> str | None:
    """Lê uma configuração do ambiente ou dos Secrets do Streamlit."""
    value = os.getenv(name)
    if value:
        return value

    # Streamlit Cloud disponibiliza secrets via st.secrets, não necessariamente
    # como variáveis de ambiente. A importação é opcional para uso fora do app.
    try:
        import streamlit as st

        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        # Streamlit pode não estar instalado ou não haver secrets configurados.
        pass

    return None


# ---------------------------------------------------------------------------
# VERIFICAÇÃO DA CONFIGURAÇÃO
# ---------------------------------------------------------------------------
# Esta função verifica apenas se os valores necessários estão disponíveis.
# Ela não realiza uma chamada de rede e, portanto, não comprova que o Supabase
# esteja acessível naquele momento.
def has_supabase_config() -> bool:
    """Retorna True quando URL e chave de serviço estão disponíveis."""
    return bool(
        _read_setting("SUPABASE_URL")
        and _read_setting("SUPABASE_SERVICE_ROLE_KEY")
    )


# ---------------------------------------------------------------------------
# OBTENÇÃO DO CLIENTE SUPABASE
# ---------------------------------------------------------------------------
# É a principal função deste módulo. Todos os módulos que precisarem acessar
# o Supabase devem obter o cliente por aqui, em vez de criar conexões próprias.
#
# required=False permite que funcionalidades auxiliares, como métricas,
# continuem sem banco quando o Supabase não estiver configurado.
# required=True deve ser usado quando a operação realmente depender do banco.
#
# refresh=True força uma nova inicialização, útil quando as credenciais foram
# alteradas ou quando um teste precisa validar uma nova configuração.
# PONTO ÚNICO DE ACESSO AO SUPABASE
# Os módulos de backend devem obter o cliente por esta função, em vez de
# inicializar clientes independentes. A chave service_role é restrita ao
# servidor e ignora RLS; por isso, cada operação protegida precisa validar
# autorização explicitamente antes de consultar ou alterar dados.
def get_supabase_client(*, required: bool = False, refresh: bool = False) -> Any | None:
    """Retorna o cliente Supabase compartilhado, inicializando-o sob demanda.

    Args:
        required: se True, lança SupabaseConfigurationError quando a conexão
            não puder ser configurada. Se False, retorna None.
        refresh: força a criação de um novo cliente (útil em testes ou após
            alteração das credenciais durante a execução).

    A função nunca imprime URL, chave ou conteúdo de credenciais nos logs.
    """
    global _client, _client_credentials

    url = _read_setting("SUPABASE_URL")
    service_role_key = _read_setting("SUPABASE_SERVICE_ROLE_KEY")

    if not url or not service_role_key:
        message = (
            "Supabase não configurado. Defina SUPABASE_URL e "
            "SUPABASE_SERVICE_ROLE_KEY no .env local ou nos Secrets do servidor."
        )
        if required:
            raise SupabaseConfigurationError(message)
        return None

    # A comparação evita recriar o cliente quando as credenciais não mudaram.
    credentials = (url, service_role_key)
    if not refresh and _client is not None and _client_credentials == credentials:
        return _client

    try:
        # Importação local: o módulo só precisa carregar o SDK quando uma
        # conexão for realmente solicitada.
        from supabase import create_client

        _client = create_client(url, service_role_key)
        _client_credentials = credentials
        print("[DATABASE] Cliente Supabase inicializado.")
        return _client
    except Exception as erro:
        _client = None
        _client_credentials = None
        message = (
            "Não foi possível inicializar o cliente Supabase "
            f"({type(erro).__name__}). Verifique a configuração e a dependência."
        )
        if required:
            raise SupabaseConfigurationError(message) from erro
        print(f"[DATABASE][AVISO] {message}")
        return None
