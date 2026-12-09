"""Persistência opcional das métricas técnicas do Assistente Corporativo.

Este módulo não participa do fluxo de decisão do RAG. Se o Supabase não
estiver configurado ou ficar indisponível, as funções registram um aviso e
retornam sem interromper a execução da aplicação.

Variáveis de ambiente necessárias:
    SUPABASE_URL
    SUPABASE_SERVICE_ROLE_KEY

A chave service_role deve existir somente no ambiente do servidor
(.env local não versionado ou Secrets do Streamlit Cloud).
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from typing import Any

from src.database import get_supabase_client, has_supabase_config


# ---------------------------------------------------------------------------
# NOMES DAS TABELAS E VALORES ACEITOS
# ---------------------------------------------------------------------------
# Manter os nomes centralizados evita espalhar strings de tabelas pelo código.
# Os conjuntos abaixo funcionam como uma validação simples antes da gravação.
_EXECUTIONS_TABLE = "rag_executions"
_STAGE_METRICS_TABLE = "rag_stage_metrics"
_EXECUTION_OWNERS_TABLE = "rag_execution_owners"
_VALID_STAGES = {"retriever", "reranker", "gemini"}
_VALID_EXECUTION_STATUSES = {"running", "success", "error", "no_documents"}
_VALID_STAGE_STATUSES = {"success", "error", "skipped"}


# ---------------------------------------------------------------------------
# FUNÇÕES AUXILIARES
# ---------------------------------------------------------------------------
# Os horários são gravados em UTC para manter uma referência consistente,
# independentemente do fuso horário do computador ou do servidor.
def _utc_now() -> str:
    """Retorna timestamp UTC em ISO 8601."""
    return datetime.now(timezone.utc).isoformat()


# Obtém o cliente compartilhado. required=False é intencional: a falha
# de métricas não deve impedir o usuário de receber uma resposta do RAG.
def _get_client():
    """Obtém o cliente compartilhado definido em src.database."""
    return get_supabase_client(required=False)


# Informa se as credenciais estão configuradas. Isso não equivale a
# testar a disponibilidade real da API do Supabase.
def is_metrics_enabled() -> bool:
    """Indica se as credenciais do Supabase estão configuradas."""
    return has_supabase_config()


# ---------------------------------------------------------------------------
# CICLO DE VIDA DE UMA EXECUÇÃO
# ---------------------------------------------------------------------------
# Uma execução representa o processamento de uma pergunta pelo RAG.
# O UUID retornado será usado como chave de ligação entre o registro geral
# (rag_executions) e os registros individuais das etapas (rag_stage_metrics).
# INÍCIO DA EXECUÇÃO E REGISTRO NO POSTGRESQL
# Cria o registro principal de uma pergunta no RAG. O execution_id conecta
# o registro geral às métricas individuais de cada etapa.
def start_execution(execution_id: str | None = None) -> str:
    """Cria o registro inicial de uma execução e devolve seu UUID.

    A função sempre devolve um identificador, mesmo quando o Supabase
    estiver indisponível, para não interromper o fluxo do RAG.
    """
    # Aceita um UUID fornecido pelo chamador ou gera um novo identificador.
    # O identificador é devolvido mesmo se o Supabase estiver indisponível.
    execution_id = str(execution_id or uuid.uuid4())
    client = _get_client()
    if client is None:
        return execution_id

    # Registro inicial: a execução começa com status "running".
    # O horário é UTC para facilitar análises e comparações posteriores.
    payload = {
        "execution_id": execution_id,
        "started_at": _utc_now(),
        "status": "running",
    }

    try:
        client.table(_EXECUTIONS_TABLE).insert(payload).execute()
    except Exception as erro:
        print(
            "[METRICS][AVISO] Falha ao iniciar registro da execução "
            f"({type(erro).__name__})."
        )

    return execution_id


# ---------------------------------------------------------------------------
# REGISTRO DAS MÉTRICAS DE CADA ETAPA
# ---------------------------------------------------------------------------
# Uma linha é gravada para cada etapa executada: retriever, reranker ou gemini.
# Os campos opcionais permitem que cada etapa informe somente o que faz sentido
# para ela. Por exemplo, best_score é relevante para o reranker, enquanto os
# tokens e o nome do modelo são relevantes para a chamada ao Gemini.
# GRAVAÇÃO DAS MÉTRICAS POR ETAPA
# Persiste os dados específicos de Retriever, Reranker ou Gemini, incluindo
# detalhes estruturados em JSON quando disponíveis.
def save_stage_metric(
    execution_id: str,
    stage_name: str,
    duration_ms: int | float,
    *,
    input_items: int | None = None,
    output_items: int | None = None,
    best_score: float | None = None,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    model_name: str | None = None,
    status: str = "success",
    error_code: str | None = None,
    details: dict[str, Any] | None = None,
) -> bool:
    """Grava uma métrica de etapa. Não armazena pergunta, resposta ou chunks."""
    # Valida os valores antes de enviar dados ao banco. Isso ajuda a detectar
    # erros de integração cedo, em vez de gravar categorias inconsistentes.
    if stage_name not in _VALID_STAGES:
        raise ValueError(f"Etapa de métrica inválida: {stage_name}")
    if status not in _VALID_STAGE_STATUSES:
        raise ValueError(f"Status de etapa inválido: {status}")

    client = _get_client()
    if client is None:
        return False

    # Campos comuns a qualquer etapa. A duração é arredondada e limitada
    # a zero como valor mínimo para evitar duração negativa no banco.
    # O tempo total inclui o intervalo medido pelo chamador, que pode abranger
    # carregamento dos modelos, execução do grafo e persistência das métricas.
    payload: dict[str, Any] = {
        "execution_id": str(execution_id),
        "stage_name": stage_name,
        "duration_ms": max(0, int(round(duration_ms))),
        "status": status,
    }

    optional_values = {
        "input_items": input_items,
        "output_items": output_items,
        "best_score": best_score,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "model_name": model_name,
        "error_code": error_code,
    }
    # Não enviamos campos opcionais sem valor. Assim, uma etapa não precisa
    # preencher artificialmente métricas que não se aplicam a ela.
    payload.update({key: value for key, value in optional_values.items() if value is not None})

    # Detalhes técnicos estruturados são opcionais e ficam no campo JSONB.
    # Não enviar pergunta, resposta ou conteúdo dos documentos nesse campo.
    if details is not None:
        payload["details"] = details

    try:
        client.table(_STAGE_METRICS_TABLE).insert(payload).execute()
        return True
    except Exception as erro:
        print(
            f"[METRICS][AVISO] Falha ao salvar etapa {stage_name} "
            f"({type(erro).__name__})."
        )
        return False


# Finaliza o registro geral criado por start_execution().
# started_perf_counter é o valor retornado por time.perf_counter() no início.
# Usamos esse contador para medir duração; ele é mais apropriado para intervalos
# do que subtrair timestamps de relógio, que podem sofrer ajustes do sistema.
def finish_execution(
    execution_id: str,
    started_perf_counter: float,
    status: str,
    *,
    error_stage: str | None = None,
) -> bool:
    """Finaliza o registro geral com duração, status e etapa de erro opcional."""
    if status not in _VALID_EXECUTION_STATUSES - {"running"}:
        raise ValueError(f"Status final de execução inválido: {status}")

    client = _get_client()
    if client is None:
        return False

    # Atualização final do registro geral da execução.
    payload: dict[str, Any] = {
        "finished_at": _utc_now(),
        "total_time_ms": max(
            0, int(round((time.perf_counter() - started_perf_counter) * 1000))
        ),
        "status": status,
    }
    if error_stage:
        payload["error_stage"] = error_stage

    try:
        (
            client.table(_EXECUTIONS_TABLE)
            .update(payload)
            .eq("execution_id", str(execution_id))
            .execute()
        )
        return True
    except Exception as erro:
        print(
            "[METRICS][AVISO] Falha ao finalizar registro da execução "
            f"({type(erro).__name__})."
        )
        return False



# ---------------------------------------------------------------------------
# CONSULTA DE MÉTRICAS PARA O PAINEL ADMINISTRATIVO
# ---------------------------------------------------------------------------
# Estas consultas retornam exclusivamente dados técnicos das execuções e das
# etapas do RAG. Não consultam profiles, auth.users nem rag_execution_owners.
# Assim, o painel de suporte pode exibir indicadores operacionais sem receber
# identificadores ou dados pessoais dos usuários.
#
# A autorização de acesso ao painel deve ser validada na camada da aplicação
# (app.py), antes de chamar estas funções. Como o cliente utiliza service_role,
# as políticas RLS do Supabase não substituem essa validação no backend.


# CONSULTA PARA O PAINEL ESTATÍSTICO
# Consolida execuções e métricas técnicas para gráficos e tabelas. A função
# não deve ser confundida com o expander de métricas de uma resposta: este
# painel apresenta uma visão agregada da operação.
def get_dashboard_data(
    *,
    start_at: str | None = None,
    end_at: str | None = None,
    limit: int = 500,
) -> dict[str, list[dict[str, Any]]]:
    """Retorna execuções e etapas para compor o painel de métricas.

    Args:
        start_at: Limite inferior ISO 8601 aplicado a started_at (inclusivo).
        end_at: Limite superior ISO 8601 aplicado a started_at (exclusivo).
        limit: Quantidade máxima de execuções retornadas (1 a 2000).

    Returns:
        Dicionário com as listas ``executions`` e ``stage_metrics``.
        Em caso de indisponibilidade, retorna listas vazias para que a
        falha do painel não interrompa o restante da aplicação.

    Observação:
        A consulta de etapas é limitada aos execution_id retornados pela
        primeira consulta. Nenhum dado de usuário ou conversa é selecionado.
    """
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("O limite do painel deve ser um número inteiro.")
    if not 1 <= limit <= 2000:
        raise ValueError("O limite do painel deve estar entre 1 e 2000.")

    client = _get_client()
    if client is None:
        return {"executions": [], "stage_metrics": []}

    try:
        # A consulta principal traz somente colunas técnicas necessárias
        # para indicadores, filtros e histórico de execuções.
        executions_query = (
            client.table(_EXECUTIONS_TABLE)
            .select(
                "execution_id,started_at,finished_at,total_time_ms,status,error_stage"
            )
            .order("started_at", desc=True)
            .limit(limit)
        )
        if start_at:
            executions_query = executions_query.gte("started_at", start_at)
        if end_at:
            executions_query = executions_query.lt("started_at", end_at)

        executions_response = executions_query.execute()
        executions = executions_response.data or []

        # Sem execuções no período, não há necessidade de consultar as etapas.
        execution_ids = [
            str(item["execution_id"])
            for item in executions
            if item.get("execution_id") is not None
        ]
        if not execution_ids:
            return {"executions": executions, "stage_metrics": []}

        # A tabela de etapas é consultada separadamente e vinculada apenas
        # às execuções do período. Campos details permanecem disponíveis
        # para análises técnicas, sem incluir pergunta ou resposta do usuário.
        stages_response = (
            client.table(_STAGE_METRICS_TABLE)
            .select(
                "execution_id,stage_name,duration_ms,input_items,output_items,"
                "best_score,input_tokens,output_tokens,model_name,status,"
                "error_code,created_at,details"
            )
            .in_("execution_id", execution_ids)
            .order("created_at", desc=True)
            .limit(min(limit * 10, 10000))
            .execute()
        )
        stage_metrics = stages_response.data or []

        return {
            "executions": executions,
            "stage_metrics": stage_metrics,
        }

    except Exception as erro:
        print(
            "[METRICS][AVISO] Falha ao consultar dados do painel "
            f"({type(erro).__name__})."
        )
        return {"executions": [], "stage_metrics": []}

# ---------------------------------------------------------------------------
# ASSOCIAÇÃO FUTURA ENTRE EXECUÇÃO, USUÁRIO E CONVERSA
# ---------------------------------------------------------------------------
# Esta função foi preparada para a etapa de autenticação. A associação fica
# em uma tabela separada das métricas técnicas, permitindo restringir sua
# leitura ao perfil admin sem expor a identidade do usuário ao suporte técnico.
def save_execution_owner(
    execution_id: str,
    user_id: str,
    conversation_id: str | None = None,
) -> bool:
    """Associa execução a usuário/conversa (para uso após implementar login).

    Esta tabela é separada das métricas técnicas e tem leitura restrita ao
    perfil admin pelas políticas RLS já configuradas no banco.
    """
    client = _get_client()
    if client is None:
        return False

    payload: dict[str, Any] = {
        "execution_id": str(execution_id),
        "user_id": str(user_id),
    }
    if conversation_id is not None:
        payload["conversation_id"] = str(conversation_id)

    try:
        client.table(_EXECUTION_OWNERS_TABLE).insert(payload).execute()
        return True
    except Exception as erro:
        print(
            "[METRICS][AVISO] Falha ao salvar associação da execução "
            f"({type(erro).__name__})."
        )
        return False
