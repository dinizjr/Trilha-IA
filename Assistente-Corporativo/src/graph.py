"""Orquestração ponta a ponta do fluxo de recuperação e geração aumentada (RAG).

Este módulo define o estado compartilhado do LangGraph, implementa os nós que
compõem o processamento de uma pergunta e conecta esses nós ao fluxo de
execução do Assistente Corporativo. Sua responsabilidade abrange:

- recuperar conteúdo da base vetorial a partir da pergunta do usuário;
- ampliar a recuperação por meio de reformulações semânticas (MultiQuery),
  mantendo a pergunta original como referência e alternativa de segurança;
- consolidar documentos repetidos e preservar os metadados e as distâncias
  produzidas pelo mecanismo de busca;
- reordenar os candidatos com o CrossEncoder Reranker e aplicar o limiar de
  relevância definido na configuração do projeto;
- decidir, de forma condicional, se há contexto suficiente para gerar uma
  resposta ou se deve ser apresentada uma mensagem de ausência de documentos;
- gerar a resposta com o modelo de linguagem, identificar as fontes utilizadas
  e reunir as métricas técnicas produzidas pelas etapas;
- encapsular falhas de execução com informações que permitam registrar a etapa
  responsável, sua duração e o tipo de erro;
- compilar o grafo e disponibilizar um ponto de entrada para execução e teste.

O fluxo lógico é Retrieve -> Rerank -> decisão condicional -> Generate ou
No Documents. A etapa de recuperação combina a pergunta original com as
alternativas geradas pelo MultiQuery; o Reranker usa a pergunta reformulada pelo 
multiquery quando disponível, para comparar com os documentos, e a geração continua
orientados pela pergunta original, preservando a intenção expressa pelo usuário.

As métricas são acumuladas no estado do grafo para que a camada responsável
pela persistência possa registrá-las sem acoplar a lógica de recuperação,
ordenação e geração diretamente ao banco de dados.
"""
# Importa bibliotecas padrão para manipulação de tempo e tipagem de dados.
import time
# Importa TypedDict para definir o formato do estado compartilhado do grafo.
from typing import TypedDict

# Importa a biblioteca LangGraph para definir o grafo de estados e os nós do fluxo.
from langgraph.graph import StateGraph, START, END

# Importa as configurações do projeto, incluindo o número de consultas
# a serem geradas pelo MultiQuery, o top_k do Retriever e do Reranker
from src.config import (MULTI_QUERY_COUNT, RETRIEVER_TOP_K, RERANKER_TOP_K, RERANKER_THRESHOLD)
# Importa as funções que implementam cada etapa do fluxo RAG. Cada função
from src.generator import generate_multi_queries, generate_answer
# é responsável por executar a lógica de uma etapa específica, como recuperação,
from src.retriever import search_documents
# reordenação e geração de respostas. Essas funções são chamadas pelos nós
from src.reranker import rerank_documents


# ============================================================
# 1. ESTADO COMPARTILHADO DO LANGGRAPH
# ============================================================
#
# O estado é o contrato de dados que circula entre os nós do grafo. Cada nó
# recebe o estado produzido pelas etapas anteriores e devolve somente os
# campos que precisa criar ou atualizar. O LangGraph combina esses retornos
# para formar o estado utilizado nas etapas seguintes.
#
# A separação entre retrieved_documents e documents é intencional:
# - retrieved_documents guarda os candidatos encontrados na busca vetorial;
# - documents guarda os documentos já reordenados pelo Reranker.
#
# stage_metrics acumula os indicadores de cada etapa durante a execução. A
# persistência é feita fora deste módulo, evitando que os nós dependam do
# cliente Supabase e permitindo que o pipeline também rode sem telemetria.
#
# TypedDict documenta o formato esperado pelo fluxo, mas não realiza validação
# automática dos valores em tempo de execução.

class GraphState(TypedDict):
    query: str
    retrieved_documents: list
    documents: list
    answer: str
    used_documents: list
    execution_id: str
    stage_metrics: list


# ============================================================
# 2. CONSOLIDAÇÃO DOS RESULTADOS MULTIQUERY
# ============================================================
#
# A recuperação pode executar várias buscas para a mesma pergunta: uma com o
# texto original e as demais com reformulações semânticas. Um mesmo chunk pode
# aparecer em mais de uma busca. As funções desta seção identificam essas
# repetições e mantêm uma única ocorrência por documento, evitando que o
# Reranker receba candidatos duplicados e desperdice posições do top_k.
#
# A distância vetorial é mantida como informação de diagnóstico e comparação;
# ela não substitui o score produzido posteriormente pelo CrossEncoder.

def _document_identity(document: str, metadata: dict) -> tuple:
    """Cria uma chave estável para eliminar duplicatas entre consultas.

    A origem é incluída para não fundir trechos iguais provenientes de fontes
    documentais distintas. O texto também participa da chave porque um mesmo
    arquivo pode originar mais de um chunk.
    """
    source = str((metadata or {}).get("source", ""))
    normalized_document = " ".join(str(document).split())
    return source, normalized_document


def _retrieve_with_multi_query(query: str, top_k: int = RETRIEVER_TOP_K) -> dict:
    """Executa expansão, buscas no ChromaDB e consolidação dos candidatos.

    O ChromaDB recebe cada consulta separadamente para manter o comportamento
    já validado no teste isolado. A consolidação guarda a menor distância
    encontrada para cada documento, isto é, sua melhor posição vetorial entre
    as consultas executadas.

    A consulta original sempre é executada, mesmo quando o Gemini falha.
    """
    expansion_started = time.perf_counter()
    expansion = generate_multi_queries(query=query, num_queries=MULTI_QUERY_COUNT)
    expansion_metric = dict(expansion.get("metrics", {}))

    # Não permitir que uma resposta inesperada do gerador elimine a consulta
    # original. A lista final sempre começa com a pergunta do usuário.
    alternative_queries = expansion.get("queries", []) or []
    queries = [query]
    seen_queries = {" ".join(query.casefold().split())}

    for alternative in alternative_queries:
        if not isinstance(alternative, str):
            continue
        cleaned = " ".join(alternative.strip().split())
        normalized = cleaned.casefold()
        if cleaned and normalized not in seen_queries:
            seen_queries.add(normalized)
            queries.append(cleaned)

    # A métrica da etapa é independente do tempo de busca vetorial.
    # Em fallback, ela permanece registrada para deixar explícito que houve
    # tentativa de expansão, mas a recuperação prosseguiu pela consulta original.
    expansion_metric.setdefault("stage_name", "multi_query")
    expansion_metric.setdefault(
        "duration_ms",
        (time.perf_counter() - expansion_started) * 1000
    )
    expansion_metric["input_items"] = 1
    expansion_metric["output_items"] = len(queries) - 1
    # Usa apenas status já adotados pelo banco (success/skipped). O fallback
    # fica explícito nos detalhes, sem exigir alteração de constraint SQL.
    expansion_metric["status"] = "success" if len(queries) > 1 else "skipped"
    expansion_metric["details"] = {
        "fallback_to_original_query": len(queries) == 1,
        "generated_query_count": len(queries) - 1,
    }

    retrieval_started = time.perf_counter()
    consolidated = {}

    # Executa a pergunta original e cada reformulação. A busca continua usando
    # search_documents(), que mantém o prefixo E5 e a conexão com ChromaDB.
    for query_index, current_query in enumerate(queries):
        results = search_documents(query=current_query, top_k=top_k)

        documents = (results.get("documents") or [[]])[0]
        metadatas = (results.get("metadatas") or [[]])[0]
        distances = (results.get("distances") or [[]])[0]

        for document, metadata, distance in zip(documents, metadatas, distances):
            metadata = metadata or {}
            identity = _document_identity(document, metadata)

            candidate = {
                "document": document,
                "metadata": metadata,
                "retriever_distance": float(distance),
                "matched_query_index": query_index,
                # Guarda o texto exato que encontrou o documento. Isso permite
                # diagnosticar se a recuperação veio da pergunta original ou
                # de uma das reformulações produzidas pelo MultiQuery.
                "matched_query": current_query,
                # Guarda o texto exato que encontrou o documento. Isso permite
                # diagnosticar se a recuperação veio da pergunta original ou
                # de uma das reformulações produzidas pelo MultiQuery.
                "matched_query": current_query,
            }

            # Mantém somente a ocorrência com menor distância. A posição da
            # primeira consulta que encontrou o documento é preservada apenas
            # quando as distâncias forem iguais.
            previous = consolidated.get(identity)
            if previous is None or candidate["retriever_distance"] < previous["retriever_distance"]:
                consolidated[identity] = candidate

    retrieved = sorted(
        consolidated.values(),
        key=lambda item: item["retriever_distance"]
    )

    retrieval_duration_ms = (time.perf_counter() - retrieval_started) * 1000
    retrieval_metric = {
        "stage_name": "retriever",
        "duration_ms": retrieval_duration_ms,
        "input_items": len(queries),
        "output_items": len(retrieved),
        "status": "success" if retrieved else "skipped",
        "details": {
            "query_count": len(queries),
            "search_count": len(queries),
            "top_k_per_query": top_k,
            "unique_documents": len(retrieved),
        },
        "retrieved_details": [
            {
                "position": index,
                "source": item["metadata"].get("source", "Fonte não identificada"),
                "distance": item["retriever_distance"],
                "matched_query_index": item["matched_query_index"],
                "matched_query": item["matched_query"],
                "matched_query": item["matched_query"],
            }
            for index, item in enumerate(retrieved, start=1)
        ],
    }

    print(
        "[MULTI-QUERY] "
        f"consultas={len(queries)} | alternativas={len(queries) - 1} | "
        f"documentos_unicos={len(retrieved)} | "
        f"tempo_buscas={retrieval_duration_ms / 1000:.2f}s",
        flush=True,
    )

    return {
        "documents": retrieved,
        "queries": queries,
        "metrics": [expansion_metric, retrieval_metric],
    }


# ============================================================
# 3. NODE: RETRIEVE
# ============================================================
#
# O nó Retrieve coordena a expansão da pergunta e a busca vetorial. Ele não
# decide quais documentos são relevantes para a resposta final: sua função é
# ampliar a cobertura da recuperação e entregar candidatos consolidados ao
# próximo nó. A avaliação e a ordenação semântica ficam a cargo do Reranker.

def retrieve_node(state: GraphState):
    """Executa MultiQuery e devolve candidatos consolidados ao Reranker."""
    result = _retrieve_with_multi_query(query=state["query"], top_k=RETRIEVER_TOP_K)

    stage_metrics = list(state.get("stage_metrics", []))
    stage_metrics.extend(result["metrics"])

    return {
        "retrieved_documents": result["documents"],
        "stage_metrics": stage_metrics,
    }


# ============================================================
# 4. ROTEAMENTO CONDICIONAL APÓS O RERANKER
# ============================================================
#
# A decisão de gerar uma resposta ocorre somente depois da reordenação. A
# existência de documentos recuperados, por si só, não garante relevância:
# o melhor score do Reranker precisa atingir o limiar configurado no projeto.
# Assim, o fluxo evita encaminhar contexto fraco ao modelo gerador.

def route_after_rerank(state: GraphState):
    documents = state["documents"]
    if not documents:
        return "no_documents"

    best_score = max(doc["rerank_score"] for doc in documents)
    return "generate" if best_score >= RERANKER_THRESHOLD else "no_documents"


def no_documents_node(state: GraphState):
    # Mantém uma saída controlada quando a recuperação não encontra candidatos
    # ou quando nenhum deles supera o limiar de relevância. Essa resposta
    # encerra o fluxo sem chamar o modelo gerador com contexto insuficiente.
    answer = (
        "Não encontrei documentos relevantes na base de conhecimento "
        "para responder à sua pergunta."
    )
    return {"answer": answer}


# ============================================================
# 5. NODE: RERANK
# ============================================================
#
# O CrossEncoder compara a pergunta original com cada candidato recuperado e
# atribui um score de relevância. O MultiQuery atua somente na ampliação da
# recuperação; a ordenação continua usando a intenção original do usuário.
# Além do top 5, o nó preserva a distância vetorial e os metadados de origem,
# permitindo analisar conjuntamente a recuperação e a reordenação no painel.

def rerank_node(state: GraphState):
    inicio = time.perf_counter()
    query = state["query"]
    retrieved_documents = state.get("retrieved_documents", [])
    documents = [item["document"] for item in retrieved_documents]

    # O Reranker recebe a pergunta original e os documentos consolidados. A
    # lista de consultas que recuperou cada documento é usada apenas para
    # diagnóstico e não altera a intenção da ordenação.
    # item.get("matched_query") or query garante que, 
    # se algum documento não tiver uma consulta associada, 
    # ele será comparado com a pergunta original.
    queries = [
        item.get("matched_query") or query
        for item in retrieved_documents
    ]

    ranked = rerank_documents(query=query, documents=documents, queries=queries, top_k=RERANKER_TOP_K)
    final_documents = []

    for item in ranked:
        original = retrieved_documents[item["index"]]
        final_documents.append({
            "document": item["document"],
            "metadata": original["metadata"],
            "retriever_distance": original["retriever_distance"],
            "matched_query_index": original["matched_query_index"],
            "matched_query": original["matched_query"],
            "rerank_score": item["score"],
        })

    print("\nSCORES DO RERANKER:\n", flush=True)
    for item in final_documents:
        print(
            f"Documento: {item['metadata'].get('source', 'Fonte não identificada')}\n"
            f"Distância Retriever: {item['retriever_distance']:.6f}\n"
            f"Consulta que recuperou: {item['matched_query']}\n"
            f"Score Reranker: {item['rerank_score']:.4f}\n" + "-" * 50,
            flush=True,
        )

    duration_ms = (time.perf_counter() - inicio) * 1000
    best_score = max(
        (item["rerank_score"] for item in final_documents),
        default=None,
    )
    print(f"[TEMPO] Nó Rerank: {duration_ms / 1000:.2f} s", flush=True)

    stage_metrics = list(state.get("stage_metrics", []))
    stage_metrics.append({
        "stage_name": "reranker",
        "duration_ms": duration_ms,
        "input_items": len(documents),
        "output_items": len(final_documents),
        "best_score": best_score,
        "reranked_details": [
            {
                "position": index,
                "source": item["metadata"].get("source", "Fonte não identificada"),
                "score": item["rerank_score"],
                "distance": item["retriever_distance"],
                "matched_query_index": item["matched_query_index"],
                "matched_query": item["matched_query"],
                "distance": item["retriever_distance"],
                "matched_query_index": item["matched_query_index"],
                "matched_query": item["matched_query"],
                "matched_query": item["matched_query"],
            }
            for index, item in enumerate(final_documents, start=1)
        ],
        "status": "success",
    })

    return {
        "documents": final_documents,
        "stage_metrics": stage_metrics,
    }


# ============================================================
# 6. NODE: GENERATE
# ============================================================
#
# A geração recebe os documentos aprovados pelo Reranker e a pergunta original.
# O retorno do gerador contém a resposta, as fontes identificadas e, quando
# disponíveis, os dados de uso do modelo. O nó cruza as fontes retornadas com
# os documentos do contexto para separar os candidatos recuperados daqueles
# efetivamente utilizados na elaboração da resposta.

def generate_node(state: GraphState):
    inicio = time.perf_counter()
    resultado_geracao = generate_answer(
        query=state["query"],
        documents=state["documents"],
    )

    answer = resultado_geracao["answer"]
    fontes_utilizadas = set(resultado_geracao.get("sources", []))
    used_documents = [
        documento for documento in state["documents"]
        if documento.get("metadata", {}).get("source") in fontes_utilizadas
    ]

    generation_metrics = dict(resultado_geracao.get("metrics", {}))
    generation_metrics.update({
        "stage_name": "gemini",
        "input_items": len(state["documents"]),
        "output_items": len(used_documents),
        "status": generation_metrics.get("status", "success"),
    })

    duration_ms = (time.perf_counter() - inicio) * 1000
    print(f"[TEMPO] Nó Generate: {duration_ms / 1000:.2f} s", flush=True)
    print(
        "[INFO] Fontes efetivamente utilizadas pelo Gemini: "
        f"{len(used_documents)}",
        flush=True,
    )

    stage_metrics = list(state.get("stage_metrics", []))
    stage_metrics.append(generation_metrics)

    return {
        "answer": answer,
        "used_documents": used_documents,
        "stage_metrics": stage_metrics,
    }


# ============================================================
# 7. CAPTURA DE FALHAS DAS ETAPAS
# ============================================================
#
# Os wrappers abaixo padronizam o tratamento de exceções nos nós principais.
# Em vez de deixar a exceção perder o contexto da execução, StageExecutionError
# transporta a etapa, a duração, as métricas acumuladas e o tipo do erro para a
# camada externa que controla a execução e a persistência.
#
# A expansão MultiQuery possui tratamento de falha próprio no gerador: quando
# não consegue produzir alternativas, a recuperação ainda pode prosseguir
# com a pergunta original. Uma falha efetiva no nó Retrieve, por exemplo uma
# indisponibilidade do ChromaDB, continua sendo registrada como erro.

class StageExecutionError(RuntimeError):
    """Erro de uma etapa do RAG com métricas preservadas para persistência."""

    def __init__(
        self,
        stage_name: str,
        duration_ms: float,
        stage_metrics: list,
        error_code: str,
    ):
        super().__init__(f"Falha na etapa {stage_name}.")
        self.stage_name = stage_name
        self.duration_ms = duration_ms
        self.stage_metrics = stage_metrics
        self.error_code = error_code


def _execute_stage(stage_name: str, node_function, state: GraphState):
    inicio = time.perf_counter()
    try:
        return node_function(state)
    except Exception as erro:
        duration_ms = (time.perf_counter() - inicio) * 1000
        metricas = list(state.get("stage_metrics", []))

        # Se o erro ocorreu dentro do Retrieve, registramos a falha como
        # Retriever. A função de expansão já trata falhas Gemini como fallback,
        # portanto uma falha aqui representa problema real na recuperação.
        metricas.append({
            "stage_name": stage_name,
            "duration_ms": duration_ms,
            "input_items": (
                len(state.get("retrieved_documents", []))
                if stage_name == "reranker"
                else len(state.get("documents", []))
                if stage_name == "gemini"
                else 1
            ),
            "output_items": 0,
            "status": "error",
            "error_code": type(erro).__name__,
            "details": {"exception_type": type(erro).__name__},
        })
        raise StageExecutionError(
            stage_name=stage_name,
            duration_ms=duration_ms,
            stage_metrics=metricas,
            error_code=type(erro).__name__,
        ) from erro


def retrieve_node_with_metrics(state: GraphState):
    return _execute_stage("retriever", retrieve_node, state)


def rerank_node_with_metrics(state: GraphState):
    return _execute_stage("reranker", rerank_node, state)


def generate_node_with_metrics(state: GraphState):
    return _execute_stage("gemini", generate_node, state)


# ============================================================
# 8. CONSTRUÇÃO E COMPILAÇÃO DO GRAFO
# ============================================================
#
# A definição abaixo materializa a sequência do pipeline. Retrieve e Rerank
# são obrigatórios; após o Reranker, o roteador escolhe entre Generate e
# No Documents. Ambos os caminhos terminam no END, garantindo uma única
# conclusão para cada execução do grafo.

workflow = StateGraph(GraphState)
workflow.add_node("retrieve", retrieve_node_with_metrics)
workflow.add_node("rerank", rerank_node_with_metrics)
workflow.add_node("generate", generate_node_with_metrics)
workflow.add_node("no_documents", no_documents_node)

workflow.add_edge(START, "retrieve")
workflow.add_edge("retrieve", "rerank")
workflow.add_conditional_edges(
    "rerank",
    route_after_rerank,
    {
        "generate": "generate",
        "no_documents": "no_documents",
    },
)
workflow.add_edge("generate", END)
workflow.add_edge("no_documents", END)

app = workflow.compile()


# ============================================================
# 9. EXECUÇÃO DIRETA PARA VERIFICAÇÃO
# ============================================================
#
# Este bloco permite executar o grafo diretamente pelo módulo, sem iniciar a
# interface Streamlit. É útil para verificações locais do encadeamento entre
# recuperação, Reranker e geração. A execução depende das configurações e dos
# serviços necessários ao pipeline (modelos, ChromaDB e variáveis de ambiente).

if __name__ == "__main__":
    pergunta = "Quais regras devo observar antes de viajar?"
    print("\nExecutando o Assistente Corporativo...\n", flush=True)

    inicio = time.perf_counter()
    resultado = app.invoke({"query": pergunta})
    print(
        f"\n[TEMPO] Execução total do LangGraph: "
        f"{time.perf_counter() - inicio:.2f} s",
        flush=True,
    )

    print("PERGUNTA:\n", pergunta)
    print("\nDOCUMENTOS RECUPERADOS:")
    for index, documento in enumerate(resultado.get("retrieved_documents", []), start=1):
        print(
            f"\nDocumento {index}\n"
            f"Fonte: {documento['metadata'].get('source', 'Fonte não identificada')}"
        )
    print("\nRESPOSTA:\n", resultado.get("answer", ""))
