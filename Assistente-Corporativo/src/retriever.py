"""Busca semântica no ChromaDB e integração com o reranking."""

# Importa o recurso de medição de tempo da biblioteca padrão.
import time

# Importa o cliente persistente do ChromaDB.
from chromadb import PersistentClient

# Importa as configurações do projeto.
from src.config import (
DATABASE_DIR, 
COLLECTION_NAME, 
CHROMA_DISTANCE_METRIC,
RETRIEVER_TOP_K,
RERANKER_TOP_K
)

# Importa a função de geração de embeddings.
from src.embeddings import generate_embeddings

# Importa a função de reranking.
from src.reranker import rerank_documents

# Importa a rotina de ingestão para inicializar a base vetorial
# automaticamente quando a coleção ainda não possuir documentos.
from src.ingest import ingest_documents

# ============================================================
# 1. CONEXÃO COM A COLEÇÃO DO CHROMADB
# ============================================================

# CONEXÃO E INICIALIZAÇÃO DA COLEÇÃO VETORIAL
# Recupera a coleção persistida no ChromaDB.
# Se ela não existir ou estiver vazia, executa a ingestão dos arquivos
# disponíveis em chunks antes de disponibilizá-la para as consultas.
def get_collection():

    # Inicia a medição do tempo necessário para conectar e preparar a coleção.
    inicio = time.perf_counter()

    # Garante que o diretório do banco vetorial exista.
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # Cria o cliente persistente do ChromaDB.
    client = PersistentClient(path=str(DATABASE_DIR))

    # Recupera a coleção existente ou cria uma nova.
    # A métrica cosseno permanece igual à utilizada na ingestão original.
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": CHROMA_DISTANCE_METRIC}
    )

    # Verifica se a coleção possui documentos.
    # Uma coleção vazia indica que a base ainda precisa ser indexada.
    if collection.count() == 0:

        print("[CHROMADB] Coleção vazia. Iniciando ingestão documental...")

        # Reutiliza o mesmo cliente para executar a ingestão.
        # Isso evita abrir uma segunda conexão com o banco vetorial.
        ingest_documents(client=client)

        # Recupera novamente a coleção após a ingestão.
        collection = client.get_collection(name=COLLECTION_NAME)

        # Impede que o Retriever continue com uma base sem documentos.
        if collection.count() == 0:
            raise RuntimeError(
                "A coleção ChromaDB continua vazia após a ingestão. "
                "Verifique os arquivos TXT disponíveis na pasta chunks."
            )

        print(
            f"[CHROMADB] Ingestão concluída. "
            f"Documentos disponíveis: {collection.count()}"
        )

    else:
        # Se já existem documentos, reutiliza a coleção normalmente.
        print(
            f"[CHROMADB] Coleção existente. "
            f"Documentos disponíveis: {collection.count()}"
        )

    # Exibe o tempo total de conexão e eventual inicialização da base.
    print(
        f"[TEMPO] Conexão/inicialização ChromaDB: "
        f"{time.perf_counter() - inicio:.2f} s"
    )

    return collection


# ============================================================
# 2. BUSCA SEMÂNTICA DOS DOCUMENTOS
# ============================================================

# BUSCA SEMÂNTICA (RETRIEVER)
# Transforma a pergunta em embedding e consulta o ChromaDB. top_k controla
# quantos candidatos iniciais são recuperados; distâncias menores indicam
# maior proximidade vetorial.
def search_documents(query, RETRIEVER_TOP_K):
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
    results = collection.query(query_embeddings=query_embedding, n_results=RETRIEVER_TOP_K)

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
def search_and_rerank(query, RETRIEVER_TOP_K, RERANKER_TOP_K):
    # 1. Recupera os documentos pelo Retriever.
    results = search_documents(query, top_k=RETRIEVER_TOP_K)

    # Separa textos, metadados e distâncias retornados pelo ChromaDB.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # 2. Reordena os documentos pelo Reranker.
    ranked = rerank_documents(query=query, documents=documents, top_k=RERANKER_TOP_K)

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
    resultados = search_and_rerank(pergunta)

    # Exibe os documentos, distâncias, scores e metadados para inspeção.
    for i, resultado in enumerate(resultados, start=1):
        print(f"\nResultado {i}")
        print(f"Documento: {resultado['document']}")
        print(f"Distância original: {resultado['distance']}")
        print(f"Pontuação Reranker: {resultado['rerank_score']}")
        print(f"Metadados: {resultado['metadata']}")
