
from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# 1. CONFIGURAÇÕES
# ============================================================

RETRIEVER_TOP_K = 10

TEST_CASES = [
    {
        "id": 6,
        "description": "Limites e regras de viagem",
        "queries": [
            "Quais são os limites e as regras para passagens, hospedagem, alimentação e transporte terrestre?",

            "Quais são as regras para compra de passagens aéreas e utilização de transporte terrestre em viagens corporativas?",

            "Como funciona o reembolso de passagens aéreas e deslocamentos terrestres durante viagens a trabalho?",

            "Quais são as regras para viajar de avião e utilizar táxi, aplicativos, transporte público ou veículo próprio?"
        ]
    },
    {
        "id": 9,
        "description": "Despesas reembolsáveis e teto mensal",
        "queries": [
            "Quais despesas são reembolsáveis e qual é o valor máximo mensal que posso receber?",

            "Quais tipos de despesas de uma viagem corporativa podem ser reembolsados pela empresa?",

            "Quais são as regras de reembolso para passagens aéreas, hospedagem, alimentação e transporte terrestre?",

            "Quais gastos com transporte, passagens, hotel e alimentação podem ser pagos pela empresa?"
        ]
    }
]


# ============================================================
# 2. FUNÇÃO DE DIAGNÓSTICO
# ============================================================

def diagnose_query(query):

    print("\n" + "=" * 75)
    print(f"PERGUNTA: {query}")
    print("=" * 75)

    # --------------------------------------------------------
    # RETRIEVER
    # --------------------------------------------------------

    results = search_documents(
        query=query,
        top_k=RETRIEVER_TOP_K
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    print("\n--- RESULTADO DO RETRIEVER ---")

    for position, (metadata, distance) in enumerate(
        zip(metadatas, distances), start=1
    ):
        source = metadata.get("source", "Fonte não identificada")

        print(
            f"{position:02d}. {source} | "
            f"Distância: {distance:.4f}"
        )

    # --------------------------------------------------------
    # RERANKER
    # --------------------------------------------------------

    ranked_documents = rerank_documents(
        query=query,
        documents=documents,
        top_k=len(documents)
    )

    print("\n--- RESULTADO DO RERANKER ---")

    for position, item in enumerate(ranked_documents, start=1):

        index = item["index"]
        source = metadatas[index].get(
            "source",
            "Fonte não identificada"
        )

        print(
            f"{position:02d}. {source} | "
            f"Score: {item['score']:.4f}"
        )

    # --------------------------------------------------------
    # VERIFICAÇÃO DOS DOCUMENTOS DE INTERESSE
    # --------------------------------------------------------

    targets = [
        "004_passagens_aereas.txt",
        "007_transporte_terrestre.txt",
        "005_hospedagem.txt",
        "006_alimentacao.txt",
        "008_despesas_nao_reembolsaveis.txt"
    ]

    retriever_positions = {
        metadata.get("source"): position
        for position, metadata in enumerate(metadatas, start=1)
    }

    reranker_positions = {
        metadatas[item["index"]].get("source"): position
        for position, item in enumerate(ranked_documents, start=1)
    }

    print("\n--- POSIÇÃO DOS DOCUMENTOS DE INTERESSE ---")

    for target in targets:

        retriever_position = retriever_positions.get(target)
        reranker_position = reranker_positions.get(target)

        print(
            f"{target} | "
            f"Retriever: {retriever_position or 'Não encontrado'} | "
            f"Reranker: {reranker_position or 'Não encontrado'}"
        )


# ============================================================
# 3. EXECUÇÃO DOS TESTES
# ============================================================

if __name__ == "__main__":

    for test in TEST_CASES:

        print("\n\n" + "#" * 75)
        print(f"TESTE {test['id']} — {test['description']}")
        print("#" * 75)

        for query in test["queries"]:
            diagnose_query(query)

    print("\n\nDIAGNÓSTICO CONCLUÍDO!")
