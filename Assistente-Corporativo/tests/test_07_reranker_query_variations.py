
from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# DIAGNÓSTICO: INFLUÊNCIA DA PERGUNTA NO RERANKER
# ============================================================
# Objetivo:
# Verificar se perguntas mais específicas ajudam o Reranker
# a classificar melhor os documentos essenciais.
#
# IMPORTANTE:
# - Utilizamos sempre os mesmos 13 documentos candidatos.
# - Alteramos somente a pergunta enviada ao Reranker.
# - Não modificamos nenhum módulo principal.
# - Este teste não integra Multi-Query ao LangGraph.


# ============================================================
# 1. PERGUNTAS DO EXPERIMENTO
# ============================================================

original_query = (
    "Quais cuidados devo ter com as despesas da viagem?"
)

sub_queries = [
    "Quais são as regras para comprar passagens aéreas "
    "e reservar hospedagem?",

    "Quais são os limites e as regras para despesas com "
    "alimentação, transporte terrestre e gastos não reembolsáveis?",

    "Quais documentos e comprovantes são necessários para "
    "prestar contas das despesas de uma viagem corporativa?"
]


# Documentos essenciais definidos no gabarito.
expected_documents = {
    "004_passagens_aereas",
    "005_hospedagem",
    "006_alimentacao",
    "007_transporte_terrestre",
    "008_despesas_nao_reembolsaveis",
    "009_comprovacao_das_despesas"
}


# ============================================================
# 2. RECUPERAÇÃO DOS 13 DOCUMENTOS
# ============================================================

print("\n" + "=" * 70)
print("1. RECUPERAÇÃO DOS DOCUMENTOS — MULTI-QUERY")
print("=" * 70)

unique_candidates = {}

for query in sub_queries:

    results = search_documents(query, top_k=10)

    for i, document_id in enumerate(results["ids"][0]):

        # Consolida os resultados sem duplicar documentos.
        if document_id not in unique_candidates:

            unique_candidates[document_id] = {
                "id": document_id,
                "document": results["documents"][0][i]
            }


candidates = list(unique_candidates.values())

documents = [item["document"] for item in candidates]

print(f"\nTotal de documentos únicos: {len(candidates)}")


# ============================================================
# 3. FUNÇÃO PARA AVALIAR UMA PERGUNTA
# ============================================================

def evaluate_query(query, label):

    print("\n" + "=" * 70)
    print(label)
    print("=" * 70)

    # O Reranker recebe uma pergunta e os mesmos 13 documentos.
    ranked = rerank_documents(
        query=query,
        documents=documents,
        top_k=None
    )

    ranking = []

    for item in ranked:

        document_id = candidates[item["index"]]["id"]

        ranking.append({
            "id": document_id,
            "score": item["score"]
        })

    # Mostra o ranking completo.
    for position, item in enumerate(ranking, start=1):

        status = (
            "ESSENCIAL"
            if item["id"] in expected_documents
            else "complementar"
        )

        print(
            f"{position:02d}. {item['id']} "
            f"| Score: {item['score']:.4f} "
            f"| {status}"
        )

    # Avalia a cobertura em diferentes posições.
    print("\nRecall:")

    for k in [3, 5, 10, len(ranking)]:

        selected = {
            item["id"] for item in ranking[:k]
        }

        found = selected.intersection(expected_documents)

        recall = len(found) / len(expected_documents) * 100

        print(
            f"Top {k}: {len(found)}/6 "
            f"| Recall: {recall:.2f}%"
        )

    # Retorna as pontuações associadas aos IDs.
    return {
        item["id"]: item["score"]
        for item in ranking
    }


# ============================================================
# 4. RERANKER COM A PERGUNTA ORIGINAL
# ============================================================

original_scores = evaluate_query(
    original_query,
    "2. PERGUNTA ORIGINAL"
)


# ============================================================
# 5. RERANKER COM CADA SUBCONSULTA
# ============================================================

subquery_scores = []

for number, query in enumerate(sub_queries, start=1):

    scores = evaluate_query(
        query,
        f"SUBCONSULTA {number}"
    )

    subquery_scores.append(scores)


# ============================================================
# 6. AGREGAÇÃO: MAIOR SCORE ENTRE AS SUBCONSULTAS
# ============================================================
# Para cada documento, selecionamos a maior pontuação
# recebida entre as três subconsultas.
#
# Isso permite verificar se algum documento é considerado
# relevante por pelo menos um dos assuntos específicos.
#
# Não é uma calibração definitiva do Reranker.
# É apenas uma estratégia experimental de comparação.


max_scores = {}

for candidate in candidates:

    document_id = candidate["id"]

    scores = [
        result[document_id]
        for result in subquery_scores
    ]

    max_scores[document_id] = max(scores)


aggregated_ranking = sorted(
    [
        {
            "id": document_id,
            "score": score
        }
        for document_id, score in max_scores.items()
    ],
    key=lambda item: item["score"],
    reverse=True
)


# ============================================================
# 7. RESULTADO CONSOLIDADO
# ============================================================

print("\n" + "=" * 70)
print("RESULTADO — MAIOR SCORE ENTRE AS SUBCONSULTAS")
print("=" * 70)

for position, item in enumerate(aggregated_ranking, start=1):

    status = (
        "ESSENCIAL"
        if item["id"] in expected_documents
        else "complementar"
    )

    print(
        f"{position:02d}. {item['id']} "
        f"| Score: {item['score']:.4f} "
        f"| {status}"
    )


print("\nRecall da agregação:")

for k in [3, 5, 10, len(aggregated_ranking)]:

    selected = {
        item["id"] for item in aggregated_ranking[:k]
    }

    found = selected.intersection(expected_documents)

    recall = len(found) / len(expected_documents) * 100

    print(
        f"Top {k}: {len(found)}/6 "
        f"| Recall: {recall:.2f}%"
    )


# ============================================================
# 8. COMPARAÇÃO FINAL
# ============================================================

print("\n" + "=" * 70)
print("COMPARAÇÃO FINAL — RECALL")
print("=" * 70)

rankings = {
    "Pergunta original": original_scores,
    "Agregação das subconsultas": {
        item["id"]: item["score"]
        for item in aggregated_ranking
    }
}

for label, scores in rankings.items():

    ranking_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    print(f"\n{label}:")

    for k in [3, 5, 10]:

        found = set(ranking_ids[:k]).intersection(
            expected_documents
        )

        print(
            f"Top {k}: {len(found)}/6 "
            f"| Recall: {len(found) / 6 * 100:.2f}%"
        )
