
from src.retriever import search_documents
from src.reranker import rerank_documents


# Pergunta original do Teste 6
query = (
    "Quais são os limites e as regras para passagens, "
    "hospedagem, alimentação e transporte?"
)

print("\n" + "=" * 70)
print("DIAGNÓSTICO — TESTE 6")
print("=" * 70)


# ============================================================
# 1. RETRIEVER — RECUPERA OS 10 DOCUMENTOS
# ============================================================

results = search_documents(query=query, top_k=10)

documents = results["documents"][0]
metadatas = results["metadatas"][0]
distances = results["distances"][0]

print("\nDOCUMENTOS RECUPERADOS PELO RETRIEVER:")

for i, (metadata, distance) in enumerate(
    zip(metadatas, distances), start=1
):
    source = metadata.get("source", "Fonte não identificada")

    print(
        f"{i:02d}. {source} | "
        f"Distância: {distance:.4f}"
    )


# ============================================================
# 2. RERANKER — CLASSIFICA OS 10 DOCUMENTOS
# ============================================================

ranked_documents = rerank_documents(
    query=query,
    documents=documents,
    top_k=None
)

print("\nCLASSIFICAÇÃO COMPLETA DO RERANKER:")

for rank, item in enumerate(ranked_documents, start=1):
    original_index = item["index"]
    source = metadatas[original_index].get(
        "source", "Fonte não identificada"
    )

    print(
        f"{rank:02d}. {source} | "
        f"Score: {item['score']:.4f} | "
        f"Posição original no Retriever: "
        f"{original_index + 1}"
    )


# ============================================================
# 3. DIAGNÓSTICO DO DOCUMENTO 007
# ============================================================

target = "007_transporte_terrestre.txt"

retriever_position = None
reranker_position = None

for i, metadata in enumerate(metadatas, start=1):
    if metadata.get("source") == target:
        retriever_position = i
        break

for i, item in enumerate(ranked_documents, start=1):
    original_index = item["index"]

    if metadatas[original_index].get("source") == target:
        reranker_position = i
        target_score = item["score"]
        break

print("\nDIAGNÓSTICO DO DOCUMENTO 007:")

if retriever_position is None:
    print("Documento 007 NÃO apareceu entre os 10 candidatos.")
else:
    print(
        f"Posição no Retriever: {retriever_position}"
    )
    print(
        f"Posição no Reranker: {reranker_position}"
    )
    print(
        f"Score do Reranker: {target_score:.4f}"
    )

print("\nDiagnóstico concluído.")
