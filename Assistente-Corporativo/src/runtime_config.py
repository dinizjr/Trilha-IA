
"""
Configurações do ambiente de execução do Assistente Corporativo.

Este módulo identifica em qual ambiente a aplicação está sendo executada:

1. local_demo:
   - Execução local sem Supabase.
   - Não exige autenticação.
   - Histórico e métricas serão armazenados localmente.

2. local_supabase:
   - Execução local integrada ao Supabase.
   - Utiliza autenticação, histórico e métricas do banco remoto.

3. cloud:
   - Execução no Streamlit Community Cloud.
   - Utiliza autenticação, histórico e métricas do Supabase.

IMPORTANTE:
Este módulo não altera nenhuma configuração do RAG.
Modelos, embeddings, ChromaDB e parâmetros do Reranker
continuam centralizados em src/config.py.
"""
# permite adiar a avaliação das anotações de tipos.
import os
# Trabalhar com caminhos e diretórios.
from pathlib import Path
# Carrega variáveis de ambiente de um arquivo .env.
from dotenv import load_dotenv


# ============================================================
# 1. CARREGAMENTO DAS CONFIGURAÇÕES LOCAIS
# ============================================================

# Identifica a raiz do projeto.
BASE_DIR = Path(__file__).resolve().parent.parent

# Carrega o arquivo .env, quando existir.
# Não sobrescreve variáveis já definidas no sistema operacional.
load_dotenv(BASE_DIR / ".env")


# ============================================================
# 2. LEITURA CENTRALIZADA DAS CONFIGURAÇÕES
# ============================================================

def read_setting(name: str) -> str | None:
    """
    Recupera uma configuração nesta ordem:

    1. Variáveis de ambiente do sistema operacional.
    2. Arquivo .env (carregado pelo python-dotenv).
    3. Secrets do Streamlit.

    Retorna None quando a configuração não existe.
    """

    value = os.getenv(name)

    if value:
        return value.strip()

    # A consulta aos Secrets é opcional.
    # Em execuções fora do Streamlit, essa leitura pode falhar.
    try:
        import streamlit as st

        value = st.secrets.get(name)

        if value:
            return str(value).strip()

    except Exception:
        pass

    return None


# ============================================================
# 3. IDENTIFICAÇÃO DO AMBIENTE
# ============================================================

# Valores aceitos para APP_RUNTIME:
#
# cloud          -> Streamlit Community Cloud
# local_supabase -> Execução local integrada ao Supabase
# local_demo     -> Execução local independente do Supabase
#
# A configuração APP_RUNTIME será utilizada explicitamente
# no Streamlit Cloud, pois não existe uma variável pública
# e estável documentada para identificar esse ambiente.

VALID_RUNTIME_MODES = (
    "cloud",
    "local_supabase",
    "local_demo",
)


def detect_runtime_mode() -> str:
    """
    Identifica o ambiente de execução.

    A variável APP_RUNTIME tem prioridade quando configurada.

    Sem essa variável:
    - Com credenciais Supabase: local_supabase.
    - Sem credenciais Supabase: local_demo.

    A detecção de cloud será feita por APP_RUNTIME=cloud
    nos Secrets da aplicação hospedada.
    """

    configured_mode = read_setting("APP_RUNTIME")

    if configured_mode:
        configured_mode = configured_mode.lower()

        if configured_mode not in VALID_RUNTIME_MODES:
            raise ValueError(
                "APP_RUNTIME inválido. "
                f"Valores aceitos: {', '.join(VALID_RUNTIME_MODES)}."
            )

        return configured_mode

    # Para considerar o Supabase disponível, verificamos a presença
    # do conjunto completo de credenciais exigido pelo backend.
    supabase_settings = {
        "SUPABASE_URL": read_setting("SUPABASE_URL"),
        "SUPABASE_PUBLISHABLE_KEY": read_setting("SUPABASE_PUBLISHABLE_KEY"),
        "SUPABASE_SERVICE_ROLE_KEY": read_setting("SUPABASE_SERVICE_ROLE_KEY"),
    }

    configuracoes_presentes = [
        nome for nome, valor in supabase_settings.items() if valor
    ]

    if len(configuracoes_presentes) == len(supabase_settings):
        return "local_supabase"

    if configuracoes_presentes:
        faltantes = [
            nome for nome, valor in supabase_settings.items() if not valor
        ]
        raise RuntimeError(
            "Configuração Supabase incompleta. Defina todas as variáveis "
            "necessárias (SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY e "
            "SUPABASE_SERVICE_ROLE_KEY) ou remova as configurações parciais "
            "para utilizar local_demo. Variáveis ausentes: "
            f"{', '.join(faltantes)}."
        )

    # O modo demonstrativo só é selecionado quando não existe nenhuma
    # credencial Supabase configurada. Uma seleção explícita por APP_RUNTIME
    # continua tendo prioridade no início desta função.
    return "local_demo"


# ============================================================
# 4. CONFIGURAÇÃO FINAL DO AMBIENTE
# ============================================================

RUNTIME_MODE = detect_runtime_mode()

IS_CLOUD = RUNTIME_MODE == "cloud"

IS_LOCAL_SUPABASE = RUNTIME_MODE == "local_supabase"

IS_LOCAL_DEMO = RUNTIME_MODE == "local_demo"

# A autenticação será necessária somente nos ambientes integrados.
AUTH_ENABLED = not IS_LOCAL_DEMO

# O Supabase será utilizado somente nos ambientes integrados.
SUPABASE_ENABLED = not IS_LOCAL_DEMO


# ============================================================
# 5. INFORMAÇÕES DE DIAGNÓSTICO
# ============================================================

# Registra somente o nome do ambiente.
# Nenhuma chave ou credencial é exibida nos logs.

print(f"[RUNTIME] Ambiente identificado: {RUNTIME_MODE}")
