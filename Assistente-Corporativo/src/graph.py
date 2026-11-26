
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from src.config import RERANKER_THRESHOLD

# ============================================================
# 1. DEFINIÇÃO DO ESTADO DO GRAFO
# ============================================================

class GraphState(TypedDict):

    # Estado compartilhado entre todos os nós do LangGraph.
    # Cada nó pode consultar os dados e atualizar os campos
    # necessários para as próximas etapas.

    query: str                  # Pergunta original do usuário.
    retrieved_documents: list   # Documentos encontrados pelo Retriever.
    documents: list             # Documentos selecionados pelo Reranker.
    answer: str                 # Resposta final gerada pelo Gemini.


# ============================================================
# 2. NODE: RETRIEVE
# ============================================================

from src.retriever import search_documents


def retrieve_node(state: GraphState):

    # Recupera a pergunta armazenada no estado compartilhado.
    query = state["query"]

    # Busca os 10 documentos mais relevantes no ChromaDB.
    results = search_documents(
        query=query,
        top_k=10
    )

    # Extrai os documentos e seus respectivos metadados.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # Combina textos e metadados em uma lista de dicionários.
    retrieved_documents = []

    for document, metadata in zip(documents, metadatas):

        retrieved_documents.append({
            "document": document,
            "metadata": metadata
        })

    # Atualiza o State com os documentos recuperados.
    # O LangGraph disponibiliza essa atualização para os próximos nós.
    return {
        "retrieved_documents": retrieved_documents
    }


# ============================================================
# 2.1. ROTEAMENTO CONDICIONAL APÓS O RERANKER
# ============================================================

def route_after_rerank(state: GraphState):

    # Recupera os documentos selecionados pelo Reranker.
    documents = state["documents"]

    # Verifica se existem documentos após o reranking.
    if not documents:
        return "no_documents"

    # Obtém o maior score entre os documentos selecionados.
    best_score = max(
        document["rerank_score"]
        for document in documents
    )

    # Verifica se o documento mais relevante atingiu
    # o score mínimo definido nas configurações.
    if best_score >= RERANKER_THRESHOLD:

        # Permite continuar para a geração da resposta.
        return "generate"

    # Caso contrário, direciona para o tratamento
    # de ausência de documentos relevantes.
    return "no_documents"

# ============================================================
# 2.2. NÓ DE TRATAMENTO PARA AUSÊNCIA DE DOCUMENTOS
# ============================================================

def no_documents_node(state: GraphState):

    # Retorna uma mensagem informando que não foram encontrados
    # documentos relevantes para responder à pergunta do usuário.
    answer = (
        "Não encontrei documentos relevantes na base de conhecimento "
        "para responder à sua pergunta."
    )

    return {"answer": answer}

# ============================================================
# 3. NODE: RERANK
# ============================================================

from src.reranker import rerank_documents


def rerank_node(state: GraphState):

    # Recupera a pergunta original do estado.
    query = state["query"]

    # Obtém os documentos produzidos pelo nó Retrieve.
    # Aqui utilizamos o campo atualizado no State anteriormente.
    documents = [
        item["document"]
        for item in state["retrieved_documents"]
    ]

    # Executa o Cross-Encoder para calcular a relevância
    # e selecionar os 3 documentos mais relevantes.
    ranked_documents = rerank_documents(
        query=query,
        documents=documents,
        top_k=3
    )

    # Recupera os documentos completos, preservando os metadados.
    final_documents = []

    for item in ranked_documents:

        # Índice que identifica a posição do documento original.
        index = item["index"]

        # Recupera o documento correspondente no State.
        original_document = state["retrieved_documents"][index]

        final_documents.append({
            "document": item["document"],
            "metadata": original_document["metadata"],
            "rerank_score": item["score"]
        })
    # ============================================================
    # EXIBIÇÃO DOS SCORES DO RERANKER
    # ============================================================

    # Exibe a pontuação de relevância atribuída pelo Cross-Encoder
    # para cada documento selecionado.
    print("\nSCORES DO RERANKER:\n")

    for item in final_documents:
        print(f"Documento: {item['metadata']['source']}")
        print(f"Score: {item['rerank_score']:.4f}")
        print("-" * 50)


    # Atualiza o campo documents no State com os 3 documentos
    # selecionados. O próximo nó receberá essa versão atualizada.
    return {
        "documents": final_documents
    }


# ============================================================
# 4. NODE: GENERATE
# ============================================================

from src.generator import generate_answer


def generate_node(state: GraphState):

    # Recupera a pergunta original do usuário.
    query = state["query"]

    # Obtém os documentos selecionados pelo nó Rerank.
    # O State já contém os documentos atualizados anteriormente.
    documents = state["documents"]

    # Envia a pergunta e os documentos ao Gemini para geração
    # de uma resposta fundamentada no contexto recuperado.
    answer = generate_answer(
        query=query,
        documents=documents
    )

    # Atualiza o State com a resposta gerada pelo Gemini.
    # Esse será o resultado final disponibilizado pelo grafo.
    return {
        "answer": answer
    }

# ============================================================
# 5. CONSTRUÇÃO DO GRAFO
# ============================================================

# Inicializa o grafo utilizando a estrutura GraphState.
workflow = StateGraph(GraphState)


# ============================================================
# 6. REGISTRO DOS NÓS NO GRAFO
# ============================================================

# Registra o nó responsável pela recuperação dos documentos.
workflow.add_node("retrieve", retrieve_node)

# Registra o nó responsável pela reordenação dos documentos.
workflow.add_node("rerank", rerank_node)

# Registra o nó responsável pela geração da resposta.
workflow.add_node("generate", generate_node)

# Registra o nó responsável por informar a ausência de documentos.
workflow.add_node("no_documents", no_documents_node)

# ============================================================
# 7. CONEXÃO DOS NÓS
# ============================================================

# Define o início do fluxo no nó Retrieve.
workflow.add_edge(START, "retrieve")

# Após recuperar os documentos, encaminha diretamente
# para o Reranker, que avaliará a relevância de cada resultado.
workflow.add_edge("retrieve", "rerank")

# ============================================================
# 7.1. ROTEAMENTO CONDICIONAL APÓS O RERANKER
# ============================================================

# Após o reranking, o LangGraph executa a função de roteamento
# para decidir se existem documentos relevantes o suficiente.
workflow.add_conditional_edges(
    "rerank",
    route_after_rerank,
    {
        "generate": "generate",
        "no_documents": "no_documents"
    }
)

# Após gerar a resposta, encerra o fluxo.
workflow.add_edge("generate", END)

# Após informar que não existem documentos relevantes,
# encerra o fluxo.
workflow.add_edge("no_documents", END)

# ============================================================
# 8. COMPILAÇÃO DO GRAFO
# ============================================================

# Compila o workflow e prepara o grafo para execução.
app = workflow.compile()


# ============================================================
# 9. EXECUÇÃO DO GRAFO
# ============================================================

if __name__ == "__main__":

    # Pergunta enviada ao Assistente Corporativo.
    pergunta = (
        "Meu voo foi cancelado e precisei comprar outra passagem. Como devo proceder?"
    )

    print("\nExecutando o Assistente Corporativo...\n")

    # Inicia a execução do grafo com a pergunta do usuário.
    resultado = app.invoke({
        "query": pergunta
    })

    # Exibe a pergunta realizada.
    print("PERGUNTA:")
    print(pergunta)

    # Exibe os documentos recuperados pelo Retriever.
    print("\nDOCUMENTOS RECUPERADOS:")
    for i, documento in enumerate(
        resultado["retrieved_documents"], start=1
    ):
        print(f"\nDocumento {i}")
        print(f"Fonte: {documento['metadata']['source']}")

    # Exibe a resposta gerada pelo Gemini.
    print("\nRESPOSTA:")
    print(resultado["answer"])
