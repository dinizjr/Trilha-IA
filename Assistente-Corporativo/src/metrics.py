"""Registro, persistência e consulta das métricas técnicas do pipeline RAG.

Este módulo centraliza o ciclo de vida dos registros de execução e das métricas
produzidas pelas etapas do Assistente Corporativo. Sua responsabilidade inclui:

- iniciar uma execução e atribuir a ela um identificador único;
- registrar duração, quantidade de itens, scores, tokens, modelo, status,
  códigos de erro e detalhes técnicos de cada etapa;
- reconhecer as etapas MultiQuery, Retriever, Reranker e Gemini;
- finalizar a execução com duração total, situação final e etapa responsável
  quando houver falha;
- consultar execuções e métricas associadas para alimentar o Painel Estatístico;
- associar uma execução ao usuário e, opcionalmente, à conversa correspondente.

A persistência utiliza as tabelas rag_executions, rag_stage_metrics e
rag_execution_owners no Supabase. A telemetria é complementar ao processamento:
a ausência de configuração ou uma falha ao gravar/consultar métricas deve ser
tratada sem interromper a recuperação ou a geração da resposta.

O módulo registra indicadores e metadados técnicos, não o conteúdo integral
das perguntas, respostas ou trechos documentais. Os campos adicionais em
details devem seguir esse mesmo princípio e conter somente informações
necessárias à análise operacional do RAG.
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from typing import Any

from src.database import get_supabase_client, has_supabase_config


# Nomes centralizados para evitar divergência entre as operações de leitura e
# escrita e o esquema do banco de dados. Cada tabela possui uma finalidade:
# - rag_executions: um registro por execução completa do pipeline;
# - rag_stage_metrics: um ou mais registros técnicos vinculados à execução;
# - rag_execution_owners: associação da execução ao usuário/conversa, mantida
#   separadamente das métricas para permitir controle de acesso próprio.
_EXECUTIONS_TABLE = "rag_executions"
_STAGE_METRICS_TABLE = "rag_stage_metrics"
_EXECUTION_OWNERS_TABLE = "rag_execution_owners"

# O nome das etapas deve corresponder ao contrato utilizado pelo pipeline e
# pelo painel. MultiQuery mede a expansão da pergunta; Retriever mede as
# consultas vetoriais; Reranker mede a reordenação; Gemini mede a geração.
_VALID_STAGES = {"multi_query", "retriever", "reranker", "gemini"}

# "running" é um estado intermediário da execução geral. Não é aceito como
# status final, pois finish_execution deve sempre encerrar esse estado.
_VALID_EXECUTION_STATUSES = {"running", "success", "error", "no_documents"}

# "skipped" representa uma etapa não executada ou sem saída aplicável, sem
# classificá-la como falha. Por exemplo, uma expansão sem alternativas pode
# ser registrada como skipped enquanto a busca original continua normalmente.
_VALID_STAGE_STATUSES = {"success", "error", "skipped"}


def _utc_now() -> str:
    """Gera timestamps consistentes em UTC para auditoria e ordenação.

    O uso explícito de UTC evita misturar horários locais de ambientes
    diferentes (máquina de desenvolvimento e Streamlit Cloud) nos relatórios.
    """
    return datetime.now(timezone.utc).isoformat()


def _get_client():
    """Obtém o cliente Supabase sem tornar a telemetria obrigatória.

    O cliente é obtido pela camada de banco já utilizada pela aplicação, para
    manter centralizadas a configuração e a reutilização da conexão. O modo
    required=False permite que o pipeline continue funcionando em ambientes
    sem credenciais ou sem persistência habilitada.
    """
    return get_supabase_client(required=False)


def is_metrics_enabled() -> bool:
    """Informa se a configuração necessária para persistir métricas existe.

    A verificação indica disponibilidade de configuração, não garante que o
    banco esteja acessível nem que uma operação específica será bem-sucedida.
    """
    return has_supabase_config()


def start_execution(execution_id: str | None = None) -> str:
    """Abre o registro geral de uma execução do pipeline RAG.

    Quando o chamador já possui um identificador, ele é preservado para manter
    a correlação com logs e demais componentes. Caso contrário, um UUID é
    criado. O identificador é devolvido mesmo quando o Supabase não está
    configurado ou a gravação falha, pois o fluxo da aplicação não deve
    depender do sucesso da telemetria.
    """
    execution_id = str(execution_id or uuid.uuid4())
    client = _get_client()
    if client is None:
        return execution_id

    # O registro começa em "running". A camada que coordena a execução deverá
    # chamar finish_execution ao concluir o fluxo, atualizando horário final,
    # duração total e status definitivo.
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
            f"({type(erro).__name__}).",
            flush=True,
        )
    return execution_id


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
    """Persiste uma métrica individual de uma etapa do pipeline.

    Os campos comuns permitem comparar duração, volume processado, scores e
    consumo de tokens entre execuções. O dicionário details acomoda atributos
    específicos de cada etapa, desde que sejam indicadores técnicos e não
    conteúdo sensível da interação ou cópias de documentos recuperados.

    Retorna False quando a persistência não está disponível ou falha. Erros de
    contrato (etapa/status inválidos) são levantados antes da chamada ao banco,
    pois indicam inconsistência de programação que não deve ser ocultada.
    """
    if stage_name not in _VALID_STAGES:
        raise ValueError(f"Etapa de métrica inválida: {stage_name}")
    if status not in _VALID_STAGE_STATUSES:
        raise ValueError(f"Status de etapa inválido: {status}")

    client = _get_client()
    if client is None:
        return False

    # Campos obrigatórios e comuns a todas as etapas. A duração é normalizada
    # para milissegundos inteiros e nunca pode ser negativa.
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
    # Campos opcionais são omitidos quando não há valor. Isso evita gravar
    # nulls artificiais e permite que cada etapa informe somente as métricas
    # que fazem sentido para sua operação.
    payload.update({
        key: value for key, value in optional_values.items()
        if value is not None
    })

    # details é armazenado como JSONB no Supabase. O conteúdo deve permanecer
    # compacto e técnico para não transformar a tabela de métricas em um
    # repositório paralelo de perguntas, respostas ou documentos.
    if details is not None:
        payload["details"] = details

    try:
        client.table(_STAGE_METRICS_TABLE).insert(payload).execute()
        return True
    except Exception as erro:
        print(
            f"[METRICS][AVISO] Falha ao salvar etapa {stage_name} "
            f"({type(erro).__name__}).",
            flush=True,
        )
        return False


def finish_execution(
    execution_id: str,
    started_perf_counter: float,
    status: str,
    *,
    error_stage: str | None = None,
) -> bool:
    """Encerra uma execução e registra seu resultado consolidado.

    A duração total é calculada com perf_counter, adequado para medir intervalos
    dentro do mesmo processo sem depender de ajustes no relógio do sistema.
    started_perf_counter deve ser o valor capturado pelo coordenador no início
    da execução. O status final precisa representar o resultado do fluxo:
    success, error ou no_documents.
    """
    if status not in _VALID_EXECUTION_STATUSES - {"running"}:
        raise ValueError(f"Status final de execução inválido: {status}")

    client = _get_client()
    if client is None:
        return False

    # O horário UTC permite relacionar a execução aos eventos registrados em
    # outros componentes; perf_counter fornece a medida de duração mais
    # confiável para o intervalo transcorrido dentro do processo.
    payload: dict[str, Any] = {
        "finished_at": _utc_now(),
        "total_time_ms": max(
            0,
            int(round((time.perf_counter() - started_perf_counter) * 1000)),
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
            f"({type(erro).__name__}).",
            flush=True,
        )
        return False


def get_dashboard_data(
    *,
    start_at: str | None = None,
    end_at: str | None = None,
    limit: int = 500,
) -> dict[str, list[dict[str, Any]]]:
    """Consulta os registros usados na composição do Painel Estatístico.

    Primeiro são recuperadas as execuções mais recentes dentro do período
    solicitado. Em seguida, as métricas das etapas são buscadas pelos IDs
    dessas execuções, evitando carregar registros sem relação com o conjunto
    apresentado no painel.

    O limite controla a quantidade de execuções retornadas e é validado para
    proteger a consulta de valores inválidos ou excessivamente grandes. Quando
    não há configuração/conexão ou ocorre falha de consulta, a função devolve
    coleções vazias no mesmo formato esperado pela interface.
    """
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("O limite do painel deve ser um número inteiro.")
    if not 1 <= limit <= 2000:
        raise ValueError("O limite do painel deve estar entre 1 e 2000.")

    client = _get_client()
    if client is None:
        return {"executions": [], "stage_metrics": []}

    try:
        # A consulta principal define o universo de execuções exibido. A
        # ordenação decrescente prioriza as atividades mais recentes.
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

        executions = executions_query.execute().data or []
        execution_ids = [
            str(item["execution_id"])
            for item in executions
            if item.get("execution_id") is not None
        ]
        # Sem IDs não há motivo para consultar a tabela de etapas. Retornar
        # imediatamente também mantém o formato da resposta estável para o
        # código que monta gráficos e tabelas.
        if not execution_ids:
            return {"executions": executions, "stage_metrics": []}

        # As métricas são carregadas somente para as execuções selecionadas.
        # O limite adicional considera que uma execução normalmente possui
        # várias etapas e evita uma consulta sem teto operacional.
        stage_metrics = (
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
            .data
            or []
        )
        return {
            "executions": executions,
            "stage_metrics": stage_metrics,
        }
    except Exception as erro:
        print(
            "[METRICS][AVISO] Falha ao consultar dados do painel "
            f"({type(erro).__name__}).",
            flush=True,
        )
        return {"executions": [], "stage_metrics": []}


def save_execution_owner(
    execution_id: str,
    user_id: str,
    conversation_id: str | None = None,
) -> bool:
    """Registra a propriedade contextual de uma execução.

    A associação fica em rag_execution_owners, separada dos indicadores
    técnicos. Isso permite relacionar a execução ao usuário e, quando houver,
    à conversa sem inserir identificadores pessoais em cada métrica de etapa.
    A função não cria usuário nem conversa: recebe identificadores já
    estabelecidos pela camada de autenticação/persistência da aplicação.
    """
    client = _get_client()
    if client is None:
        return False

    # O vínculo mínimo é execução-usuário. conversation_id é opcional porque
    # nem todo caminho de execução precisa estar associado a uma conversa
    # persistida.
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
            f"({type(erro).__name__}).",
            flush=True,
        )
        return False
