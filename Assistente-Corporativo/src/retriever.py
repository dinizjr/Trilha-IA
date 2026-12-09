"""Busca semântica no ChromaDB e integração com o reranking."""

# Importa o recurso de medição de tempo da biblioteca padrão.
import time

# Importa o cliente persistente do ChromaDB.
from chromadb import PersistentClient

# Importa as configurações do projeto.
from src.config import DATABASE_DIR, COLLECTION_NAME

# Importa a função de geração de embeddings.
from src.embeddings import generate_embeddings

# Importa a função de reranking.
from src.reranker import rerank_documents


# ============================================================
# 1. CONEXÃO COM A COLEÇÃO DO CHROMADB
# ============================================================

# CONEXÃO COM A COLEÇÃO VETORIAL
# Recupera a coleção persistida no ChromaDB. Use esta função quando outra
# rotina precisar acessar a base sem recriar a configuração do cliente.
def get_collection():
    # Inicia a medição do tempo necessário para abrir a coleção persistida.
    inicio = time.perf_counter()

    # PersistentClient conecta ao banco vetorial armazenado localmente.
    client = PersistentClient(path=str(DATABASE_DIR))

    # Recupera a coleção já criada durante a etapa de ingestão.
    collection = client.get_collection(name=COLLECTION_NAME)

    # Exibe o tempo de conexão para identificar eventual custo de acesso ao banco.
    print(f"[TEMPO] Conexão com ChromaDB: {time.perf_counter() - inicio:.2f} s")
    return collection


# ============================================================
# 2. BUSCA SEMÂNTICA DOS DOCUMENTOS
# ============================================================

# BUSCA SEMÂNTICA (RETRIEVER)
# Transforma a pergunta em embedding e consulta o ChromaDB. top_k controla
# quantos candidatos iniciais são recuperados; distâncias menores indicam
# maior proximidade vetorial.
def search_documents(query, top_k=3):
    # Mede o tempo total da operação de recuperação vetorial.
    inicio_total = time.perf_counter()

    # Obtém a coleção que contém os documentos e seus embeddings.
    collection = get_collection()

    # O modelo E5 utiliza o prefixo "query:" para identificar
    # que o texto recebido representa uma pergunta de busca.
    query_embedding = generate_embeddings([f"query: {query}"])

    # Mede separadamente a consulta executada no ChromaDB.
    inicio_busca = time.perf_counter()

    # Recupera os top_k documentos mais próximos do embedding da pergunta.
    results = collection.query(query_embeddings=query_embedding, n_results=top_k)

    # Exibe o tempo gasto exclusivamente na consulta vetorial.
    print(f"[TEMPO] Consulta vetorial no ChromaDB: {time.perf_counter() - inicio_busca:.2f} s")

    # Exibe o tempo total do Retriever, incluindo conexão, embedding e consulta.
    print(f"[TEMPO] Retriever completo: {time.perf_counter() - inicio_total:.2f} s")

    # Informa quantos documentos foram efetivamente encontrados.
    print(f"[INFO] Documentos recuperados: {len(results.get('documents', [[]])[0])}")
    return results


# ============================================================
# 3. BUSCA SEMÂNTICA + RERANKING
# ============================================================

# PIPELINE COMBINADO: RETRIEVER + RERANKER
# Executa a recuperação inicial e entrega os candidatos ao Cross-Encoder.
# Os parâmetros permitem ajustar separadamente o volume recuperado e a
# quantidade final selecionada.
def search_and_rerank(query, retriever_top_k=10, reranker_top_k=5):
    # 1. Recupera os documentos pelo Retriever.
    results = search_documents(query, top_k=retriever_top_k)

    # Separa textos, metadados e distâncias retornados pelo ChromaDB.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # 2. Reordena os documentos pelo Reranker.
    ranked = rerank_documents(query=query, documents=documents, top_k=reranker_top_k)

    # 3. Recupera os metadados e as distâncias dos documentos originais.
    # O índice devolvido pelo Reranker aponta para a posição original no Retriever.
    return [{
        "document": item["document"],
        "metadata": metadatas[item["index"]],
        "distance": distances[item["index"]],
        "rerank_score": item["score"]
    } for item in ranked]


# ============================================================
# 4. TESTE DO RETRIEVER COM RERANKING
# ============================================================

if __name__ == "__main__":
    # Pergunta de exemplo para testar a busca semântica e a reordenação.
    pergunta = "Posso comprar uma passagem aérea em classe executiva se o voo for muito longo?"

    # Mantém a configuração atual: Retriever Top 10 e Reranker Top 5.
    resultados = search_and_rerank(pergunta, 10, 5)

    # Exibe os documentos, distâncias, scores e metadados para inspeção.
    for i, resultado in enumerate(resultados, start=1):
        print(f"\nResultado {i}")
        print(f"Documento: {resultado['document']}")
        print(f"Distância original: {resultado['distance']}")
        print(f"Pontuação Reranker: {resultado['rerank_score']}")
        print(f"Metadados: {resultado['metadata']}")
