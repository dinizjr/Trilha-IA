
# ============================================================
# TESTE 12 — DIAGNÓSTICO DO DOCUMENTO 011
# ============================================================
#
# Objetivo:
# Comparar diferentes formulações de perguntas e verificar
# como elas afetam a recuperação do documento 011.
#
# Fluxo:
# Retriever Top 10 -> Reranker Top 10
#
# Não utiliza o Generator nem consome tokens do Gemini.
# ============================================================

from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# 1. CONSULTAS EXPERIMENTAIS
# ============================================================

TEST_CASES = [

    {
        "name": "Pergunta original do Teste 5",
        "query": "Quais cuidados devo ter para receber o reembolso das despesas de uma viagem?"
    },

    {
        "name": "Pergunta específica já utilizada",
        "query": "Quanto tempo o financeiro tem para analisar um pedido de reembolso?"
    },

    {
        "name": "Variação 1 — Prazo de análise",
        "query": "Qual é o prazo para o setor financeiro analisar uma prestação de contas completa?"
    },

    {
        "name": "Variação 2 — Recebimento da prestação",
        "query": "Após receber a prestação de contas completa, quanto tempo o financeiro tem para analisar as despesas?"
    },

    {
        "name": "Variação 3 — Análise e pagamento",
        "query": "Quais são os prazos para análise e pagamento do reembolso das despesas de viagem?"
    }

]


# ============================================================
# 2. CONFIGURAÇÕES
# ============================================================

TOP_K = 10

EXPECTED_SOURCE = "011_analise_e_pagamento_dos_reembolsos.txt"


# ============================================================
# 3. EXECUÇÃO DOS TESTES
# ============================================================

results_summary = []

for test in TEST_CASES:

    query = test["query"]

    print("\n" + "=" * 80)
    print(test["name"])
    print("=" * 80)

    print(f"\nPergunta: {query}")

    # --------------------------------------------------------
    # RETRIEVER
    # --------------------------------------------------------

    results = search_documents(
        query=query,
        top_k=TOP_K
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    retriever_sources = [
        metadata.get("source", "")
        for metadata in metadatas
    ]

    if EXPECTED_SOURCE in retriever_sources:

        retriever_position = retriever_sources.index(
            EXPECTED_SOURCE
        ) + 1

        retriever_distance = distances[retriever_position - 1]

    else:
        retriever_position = None
        retriever_distance = None

    print("\n1. RETRIEVER — TOP 10")
    print("-" * 80)

    for position, (metadata, distance) in enumerate(
        zip(metadatas, distances), start=1
    ):

        source = metadata.get("source", "")

        marker = " <<< DOCUMENTO 011" if source == EXPECTED_SOURCE else ""

        print(
            f"{position:02d}. {source} | "
            f"Distância: {distance:.4f}{marker}"
        )

    # --------------------------------------------------------
    # RERANKER
    # --------------------------------------------------------

    ranked_documents = rerank_documents(
        query=query,
        documents=documents,
        top_k=TOP_K
    )

    reranker_sources = [
        metadatas[item["index"]].get("source", "")
        for item in ranked_documents
    ]

    if EXPECTED_SOURCE in reranker_sources:

        reranker_position = reranker_sources.index(
            EXPECTED_SOURCE
        ) + 1

        reranker_score = ranked_documents[
            reranker_position - 1
        ]["score"]

    else:
        reranker_position = None
        reranker_score = None

    print("\n2. RERANKER — TOP 10")
    print("-" * 80)

    for position, item in enumerate(ranked_documents, start=1):

        source = metadatas[item["index"]].get("source", "")
        score = item["score"]

        marker = " <<< DOCUMENTO 011" if source == EXPECTED_SOURCE else ""

        print(
            f"{position:02d}. {source} | "
            f"Score: {score:.4f}{marker}"
        )

    # --------------------------------------------------------
    # RESUMO
    # --------------------------------------------------------

    results_summary.append({
        "name": test["name"],
        "retriever_position": retriever_position,
        "retriever_distance": retriever_distance,
        "reranker_position": reranker_position,
        "reranker_score": reranker_score
    })


# ============================================================
# 4. COMPARAÇÃO FINAL
# ============================================================

print("\n" + "=" * 80)
print("COMPARAÇÃO FINAL — DOCUMENTO 011")
print("=" * 80)

for result in results_summary:

    print(f"\n{result['name']}")

    print(
        f"Retriever: posição {result['retriever_position']} | "
        f"Distância: {result['retriever_distance']}"
    )

    print(
        f"Reranker: posição {result['reranker_position']} | "
        f"Score: {result['reranker_score']}"
    )
