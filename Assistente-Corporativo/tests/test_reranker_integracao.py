
# Teste integrado do Retriever e do Reranker.
# Recupera os 10 documentos mais próximos e reordena os 5 mais relevantes.

from src.retriever import search_and_rerank

pergunta = "Quais informações devem constar na solicitação de uma viagem corporativa?"

print("\nIniciando teste integrado...\n")

resultados = search_and_rerank(
    pergunta,
    retriever_top_k=10,
    reranker_top_k=5
)

print("\nRESULTADOS DO RERANKER:")

for posicao, item in enumerate(resultados, start=1):
    print(f"\nPosição: {posicao}")
    print(f"Documento: {item['metadata'].get('title')}")
    print(f"Distância: {item['distance']:.4f}")
    print(f"Score: {item['rerank_score']:.4f}")
    print(f"Conteúdo: {item['document']}")

print("\nTeste concluído.")
