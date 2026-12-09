"""Orquestração do pipeline RAG, roteamento condicional e métricas por etapa."""

# Importa o recurso de medição de tempo da biblioteca padrão.
import time
from typing import TypedDict

# Importa os elementos necessários para construir o fluxo do LangGraph.
from langgraph.graph import StateGraph, START, END

# Importa o threshold que controla se a resposta pode seguir para geração.
from src.config import RERANKER_THRESHOLD


# ============================================================
# 1. DEFINIÇÃO DO ESTADO DO GRAFO
# ============================================================

# ESTADO COMPARTILHADO DO LANGGRAPH
# Define os campos que circulam entre os nós. Ao adicionar uma informação
# necessária em mais de uma etapa, avalie incluí-la aqui e atualizar os nós
# que produzem ou consomem esse campo.
class GraphState(TypedDict):
    # Estado compartilhado entre todos os nós do LangGraph.
    # Cada nó pode consultar os dados e atualizar os campos necessários
    # para as próximas etapas do fluxo.
    query: str                  # Pergunta original do usuário.
    retrieved_documents: list   # Documentos encontrados pelo Retriever.
    documents: list             # Documentos selecionados pelo Reranker.
    answer: str                 # Resposta final gerada pelo Gemini.
    used_documents: list        # Documentos efetivamente enviados ao Gemini.
    execution_id: str           # Identificador da execução, fornecido pelo app.py.
    stage_metrics: list         # Métricas técnicas coletadas pelos nós e persistidas pelo app.py.


# ============================================================
# 2. NODE: RETRIEVE
# ============================================================

from src.retriever import search_documents

def retrieve_node(state: GraphState):
    # Inicia a medição do nó Retrieve, incluindo busca vetorial e embeddings.
    inicio = time.perf_counter()

    # Recupera a pergunta armazenada no estado compartilhado.
    # O Retriever busca os 10 documentos mais próximos no ChromaDB.
    results = search_documents(query=state["query"], top_k=10)

    # Extrai os documentos, metadados e distâncias retornados pelo ChromaDB.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # Combina cada documento com seus metadados e sua distância vetorial.
    # A distância é mantida individualmente para permitir analisar
    # a proximidade de cada resultado em relação à pergunta original.
    retrieved = [
        {
            "document": doc,
            "metadata": meta,
            "retriever_distance": distance,
        }
        for doc, meta, distance in zip(documents, metadatas, distances)
    ]


    # Calcula a duração em milissegundos para registro posterior no Supabase.
    duration_ms = (time.perf_counter() - inicio) * 1000
    print(f"[TEMPO] Nó Retrieve: {duration_ms / 1000:.2f} s")


    # Apenas coleta os dados; a persistência será feita pelo app.py.
    # Além das métricas gerais, preserva os detalhes individuais dos
    # documentos para apresentação posterior no painel técnico.
    stage_metrics = list(state.get("stage_metrics", []))
    stage_metrics.append({
        "stage_name": "retriever",
        "duration_ms": duration_ms,
        "input_items": 1,
        "output_items": len(retrieved),
        "retrieved_details": [
            {
                "position": index,
                "source": item["metadata"].get("source", "Fonte não identificada"),
                "distance": item["retriever_distance"],
            }
            for index, item in enumerate(retrieved, start=1)
        ],
        "status": "success",
    })

    # Devolve os documentos recuperados e as métricas ao estado compartilhado.
    # Sem esse retorno, o próximo nó (Reranker) não consegue acessar
    # retrieved_documents, e as métricas do Retriever também são perdidas.
    return {
        "retrieved_documents": retrieved,
        "stage_metrics": stage_metrics
    }


# ============================================================
# 2.1. ROTEAMENTO CONDICIONAL APÓS O RERANKER
# ============================================================

# ROTEAMENTO CONDICIONAL APÓS O RERANKER
# Decide se a relevância encontrada permite chamar o Gemini ou se o fluxo
# deve responder que não há documentos suficientes. O threshold é
# experimental e está centralizado em config.py.
def route_after_rerank(state: GraphState):
    # Recupera os documentos selecionados pelo Reranker.
    documents = state["documents"]

    # Se não houver documentos, evita chamar o Gemini sem contexto.
    if not documents:
        return "no_documents"

    # Obtém o maior score entre os documentos selecionados.
    best_score = max(doc["rerank_score"] for doc in documents)

    # Mantém a regra atual: o melhor score precisa atingir RERANKER_THRESHOLD.
    # O threshold não é alterado pela instrumentação.
    return "generate" if best_score >= RERANKER_THRESHOLD else "no_documents"


# ============================================================
# 2.2. NÓ DE TRATAMENTO PARA AUSÊNCIA DE DOCUMENTOS
# ============================================================

def no_documents_node(state: GraphState):
    # Retorna uma mensagem quando não há documentos relevantes suficientes.
    answer = ("Não encontrei documentos relevantes na base de conhecimento "
              "para responder à sua pergunta.")
    return {"answer": answer}


# ============================================================
# 3. NODE: RERANK
# ============================================================

from src.reranker import rerank_documents

def rerank_node(state: GraphState):
    # Mede o tempo total do nó Rerank, incluindo inferência e montagem dos resultados.
    inicio = time.perf_counter()
    query = state["query"]

    # Obtém os textos produzidos pelo nó Retrieve.
    documents = [item["document"] for item in state["retrieved_documents"]]

    # Executa o Cross-Encoder sobre os documentos recuperados.
    # Mantém a configuração atual: recebe até 10 documentos e seleciona os 5 melhores.
    ranked = rerank_documents(query=query, documents=documents, top_k=5)
    final_documents = []

    # Recupera os documentos completos, preservando os metadados originais.
    for item in ranked:
        original = state["retrieved_documents"][item["index"]]
        final_documents.append({
            "document": item["document"],
            "metadata": original["metadata"],
            "rerank_score": item["score"]
        })

    # Exibe os scores calculados para facilitar a análise de relevância.
    print("\nSCORES DO RERANKER:\n")
    for item in final_documents:
        print(f"Documento: {item['metadata']['source']}")
        print(f"Score: {item['rerank_score']:.4f}")
        print("-" * 50)

    # Calcula a duração e o melhor score para registro posterior.
    duration_ms = (time.perf_counter() - inicio) * 1000
    best_score = max(
        (item["rerank_score"] for item in final_documents),
        default=None,
    )
    print(f"[TEMPO] Nó Rerank: {duration_ms / 1000:.2f} s")

   
    # Apenas coleta os dados; a persistência será feita pelo app.py.
    # Preserva os scores individuais dos documentos selecionados,
    # além das métricas gerais da execução do Reranker.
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
            }
            for index, item in enumerate(final_documents, start=1)
        ],
        "status": "success",
    })

    # Devolve os documentos selecionados e as métricas ao estado compartilhado.
    # O campo documents será utilizado pelo roteamento condicional e pelo Gemini.
    # As métricas acumuladas preservam também os detalhes coletados pelo Retriever.
    return {
        "documents": final_documents,
        "stage_metrics": stage_metrics,
    }


# ============================================================
# 4. NODE: GENERATE
# ============================================================

from src.generator import generate_answer

def generate_node(state: GraphState):
    # Mede o tempo total do nó Generate, incluindo a chamada ao Gemini.
    inicio = time.perf_counter()

    # Recupera a pergunta e os documentos selecionados pelo nó Rerank.
    resultado_geracao = generate_answer(
        query=state["query"],
        documents=state["documents"]
    )

    # Separa o texto da resposta dos nomes das fontes identificadas pelo Gemini.
    answer = resultado_geracao["answer"]
    fontes_utilizadas = set(resultado_geracao.get("sources", []))

    # Mantém somente os documentos cujas fontes foram indicadas pelo Gemini.
    # Os objetos originais preservam o conteúdo e os metadados para a interface.
    # A lista resultante representa as fontes efetivamente declaradas pelo modelo,
    # depois da validação feita em generator.py contra os documentos enviados.
    used_documents = [
        documento for documento in state["documents"]
        if documento.get("metadata", {}).get("source") in fontes_utilizadas
    ]

    # O generator.py já mede a chamada à API e devolve tokens, modelo e status.
    # Reaproveitamos esse dicionário para não descartar dados que já foram
    # capturados no ponto em que a resposta do Gemini é recebida.
    generation_metrics = dict(resultado_geracao.get("metrics", {}))

    # Completa a métrica com quantidades conhecidas pelo LangGraph:
    # input_items = documentos disponibilizados ao Gemini;
    # output_items = documentos que o Gemini declarou como fontes utilizadas.
    # Importante: output_items NÃO é a quantidade de respostas geradas.
    generation_metrics.update({
        "stage_name": "gemini",
        "input_items": len(state["documents"]),
        "output_items": len(used_documents),
        "status": generation_metrics.get("status", "success"),
    })

    # Mede o tempo total do nó Generate para manter o diagnóstico no terminal.
    # A métrica persistida duration_ms vem do generator.py e mede especificamente
    # a chamada à API Gemini, evitando misturar processamento local com API.
    duration_ms = (time.perf_counter() - inicio) * 1000
    print(f"[TEMPO] Nó Generate: {duration_ms / 1000:.2f} s")
    print(
        "[INFO] Fontes efetivamente utilizadas pelo Gemini: "
        f"{len(used_documents)}"
    )

    # Apenas coleta os dados; a persistência será feita pelo app.py.
    # O app.py recebe a lista stage_metrics e grava cada etapa no Supabase.
    stage_metrics = list(state.get("stage_metrics", []))
    stage_metrics.append(generation_metrics)

    # Devolve a resposta, os documentos-fonte e as métricas completas.
    return {
        "answer": answer,
        "used_documents": used_documents,
        "stage_metrics": stage_metrics,
    }


# ============================================================
# 5. CAPTURA DE FALHAS DAS ETAPAS
# ============================================================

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


# EXECUÇÃO INSTRUMENTADA DE UMA ETAPA
# Mede duração, registra sucesso/falha e mantém detalhes técnicos para que
# a interface possa exibir as métricas associadas à resposta correta.
def _execute_stage(stage_name: str, node_function, state: GraphState):
    # O LangGraph não devolve o estado parcial quando um nó lança exceção.
    # Por isso, anexamos ao erro as métricas anteriores e a métrica da falha.
    inicio = time.perf_counter()
    try:
        return node_function(state)
    except Exception as erro:
        duration_ms = (time.perf_counter() - inicio) * 1000
        metricas = list(state.get("stage_metrics", []))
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
            # Somente o tipo da exceção é armazenado; a mensagem pode conter
            # dados da pergunta, documentos ou credenciais e não deve ir ao banco.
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
# 6. CONSTRUÇÃO DO GRAFO
# ============================================================

# Inicializa o grafo utilizando a estrutura GraphState.
workflow = StateGraph(GraphState)

# Registra os nós responsáveis por cada etapa do RAG.
workflow.add_node("retrieve", retrieve_node_with_metrics)
workflow.add_node("rerank", rerank_node_with_metrics)
workflow.add_node("generate", generate_node_with_metrics)
workflow.add_node("no_documents", no_documents_node)


# ============================================================
# 7. CONEXÃO DOS NÓS E ROTEAMENTO CONDICIONAL
# ============================================================

# Define o início do fluxo no nó Retrieve.
workflow.add_edge(START, "retrieve")

# Após recuperar os documentos, encaminha diretamente para o Reranker.
workflow.add_edge("retrieve", "rerank")

# O roteamento decide se o score permite gerar resposta ou se deve informar
# que não foram encontrados documentos relevantes o suficiente.
workflow.add_conditional_edges("rerank", route_after_rerank, {
    "generate": "generate",
    "no_documents": "no_documents"
})

# Ambos os caminhos encerram o fluxo após produzir sua saída.
workflow.add_edge("generate", END)
workflow.add_edge("no_documents", END)


# ============================================================
# 7. COMPILAÇÃO DO GRAFO
# ============================================================

# Compila o workflow e prepara o grafo para execução.
app = workflow.compile()


# ============================================================
# 8. TESTE DIRETO DO GRAFO
# ============================================================

if __name__ == "__main__":
    # Pergunta de exemplo para executar o fluxo completo sem a interface Streamlit.
    pergunta = "Quais regras devo observar antes de viajar?"
    print("\nExecutando o Assistente Corporativo...\n")

    # Mede o tempo total de execução do LangGraph.
    inicio = time.perf_counter()
    resultado = app.invoke({"query": pergunta})
    print(f"\n[TEMPO] Execução total do LangGraph: {time.perf_counter() - inicio:.2f} s")

    # Exibe a pergunta, as fontes recuperadas e a resposta final.
    print("PERGUNTA:")
    print(pergunta)
    print("\nDOCUMENTOS RECUPERADOS:")
    for i, documento in enumerate(resultado["retrieved_documents"], start=1):
        print(f"\nDocumento {i}")
        print(f"Fonte: {documento['metadata']['source']}")
    print("\nRESPOSTA:")
    print(resultado["answer"])
