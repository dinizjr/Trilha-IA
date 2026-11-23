
# Importa o cliente persistente do ChromaDB.
from chromadb import PersistentClient

# Importa as configurações do projeto.
from src.config import (
    DATABASE_DIR,
    COLLECTION_NAME
)

# Importa a função de geração de embeddings.
from src.embeddings import generate_embeddings

# Importa a função de reranking.
from src.reranker import rerank_documents


# ============================================================
# 1. CONEXÃO COM A COLEÇÃO DO CHROMADB
# ============================================================

def get_collection():

    client = PersistentClient(
        path=str(DATABASE_DIR)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    return collection


# ============================================================
# 2. BUSCA SEMÂNTICA DOS DOCUMENTOS
# ============================================================

def search_documents(query, top_k=3):

    collection = get_collection()

    # Prepara a pergunta para o modelo E5.
    query_text = f"query: {query}"

    # Gera o embedding da pergunta.
    query_embedding = generate_embeddings([query_text])

    # Recupera os documentos mais semelhantes.
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    return results


# ============================================================
# 3. BUSCA SEMÂNTICA + RERANKING
# ============================================================


def search_and_rerank(
    query,
    retriever_top_k=10,
    reranker_top_k=3
):

    # 1. Recupera os documentos pelo Retriever.
    results = search_documents(
        query,
        top_k=retriever_top_k
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # 2. Reordena os documentos pelo Reranker.
    ranked_documents = rerank_documents(
        query=query,
        documents=documents,
        top_k=reranker_top_k
    )

    # 3. Recupera os metadados originais.
    final_results = []

    for item in ranked_documents:

        index = item["index"]

        final_results.append({
            "document": item["document"],
            "metadata": metadatas[index],
            "distance": distances[index],
            "rerank_score": item["score"]
        })

    return final_results


# ============================================================
# 4. TESTE DO RETRIEVER COM RERANKING
# ============================================================

if __name__ == "__main__":

    pergunta = (
        "Posso comprar uma passagem aérea em classe executiva se o voo for muito longo?"
    )

    resultados = search_and_rerank(
        query=pergunta,
        retriever_top_k=10,
        reranker_top_k=3
    )

    for i, resultado in enumerate(resultados):

        print(f"\nResultado {i + 1}")

        print(f"Documento: {resultado['document']}")

        print(f"Distância original: {resultado['distance']}")

        print(f"Pontuação Reranker: {resultado['rerank_score']}")

        print(f"Metadados: {resultado['metadata']}")
 