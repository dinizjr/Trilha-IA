
# ============================================================
# TESTE 11 — DIAGNÓSTICO DO RETRIEVER E RERANKER
# ============================================================
#
# Objetivo:
# Investigar por que alguns documentos necessários para
# responder perguntas compostas não aparecem entre os
# primeiros resultados do pipeline.
#
# Fluxo:
# Retriever (Top 10) -> Reranker (Top 10)
#
# Não utiliza o Generator nem consome tokens do Gemini.
# ============================================================

from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# PERGUNTAS SELECIONADAS DO TESTE 10
# ============================================================

TEST_CASES = [
    {
        "id": 5,
        "query": "Quais cuidados devo ter para receber o reembolso das despesas de uma viagem?",
        "expected_sources": [
            "008_despesas_nao_reembolsaveis.txt",
            "009_comprovacao_das_despesas.txt",
            "010_prazo_para_prestacao_de_contas.txt",
            "011_analise_e_pagamento_dos_reembolsos.txt"
        ]
    },
    {
        "id": 6,
        "query": "Quais são os limites e as regras para passagens, hospedagem, alimentação e transporte terrestre?",
        "expected_sources": [
            "004_passagens_aereas.txt",
            "005_hospedagem.txt",
            "006_alimentacao.txt",
            "007_transporte_terrestre.txt"
        ]
    },
    {
        "id": 9,
        "query": "Quais despesas são reembolsáveis e qual é o valor máximo mensal que posso receber?",
        "expected_sources": [
            "004_passagens_aereas.txt",
            "005_hospedagem.txt",
            "006_alimentacao.txt",
            "007_transporte_terrestre.txt",
            "008_despesas_nao_reembolsaveis.txt"
        ]
    }
]


# ============================================================
# EXECUÇÃO DO DIAGNÓSTICO
# ============================================================

def run_diagnostic():

    for test in TEST_CASES:

        query = test["query"]
        expected_sources = test["expected_sources"]

        print("\n" + "=" * 80)
        print(f"DIAGNÓSTICO — TESTE {test['id']}")
        print("=" * 80)

        print(f"\nPergunta: {query}")

        # ----------------------------------------------------
        # 1. RETRIEVER
        # ----------------------------------------------------

        results = search_documents(query=query, top_k=10)

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        print("\n1. RESULTADOS DO RETRIEVER — TOP 10")
        print("-" * 80)

        for position, (metadata, distance) in enumerate(
            zip(metadatas, distances), start=1
        ):

            source = metadata.get("source", "Fonte não identificada")
            expected = "OK" if source in expected_sources else ""

            print(
                f"{position:02d}. {source} | "
                f"Distância: {distance:.4f} | {expected}"
            )

        # ----------------------------------------------------
        # 2. RERANKER
        # ----------------------------------------------------

        ranked_documents = rerank_documents(
            query=query,
            documents=documents,
            top_k=10
        )

        print("\n2. RESULTADOS DO RERANKER — TOP 10")
        print("-" * 80)

        for position, item in enumerate(ranked_documents, start=1):

            original_index = item["index"]
            source = metadatas[original_index].get(
                "source", "Fonte não identificada"
            )

            score = item["score"]
            expected = "OK" if source in expected_sources else ""

            print(
                f"{position:02d}. {source} | "
                f"Score: {score:.4f} | {expected}"
            )

        # ----------------------------------------------------
        # 3. RESUMO DA RECUPERAÇÃO
        # ----------------------------------------------------

        retriever_sources = [
            metadata.get("source", "")
            for metadata in metadatas
        ]

        reranker_sources = [
            metadatas[item["index"]].get("source", "")
            for item in ranked_documents
        ]

        print("\n3. RESUMO")
        print("-" * 80)

        for source in expected_sources:

            in_retriever = source in retriever_sources
            in_reranker = source in reranker_sources

            if not in_retriever:
                status = "NÃO RECUPERADO PELO RETRIEVER"
            elif not in_reranker:
                status = "NÃO APARECEU NO RERANKER"
            else:
                position = reranker_sources.index(source) + 1
                status = f"RECUPERADO — POSIÇÃO {position} NO RERANKER"

            print(f"{source}: {status}")


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

if __name__ == "__main__":
    run_diagnostic()
