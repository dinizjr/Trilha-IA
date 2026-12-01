
from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# TESTE: MULTI-QUERY + RERANKER
# ============================================================
# Compara:
# A) Retriever Top 10 + Reranker
# B) Multi-Query (3 buscas) + Reranker
#
# O Reranker recebe sempre a pergunta original.
# Assim, isolamos o efeito da ampliação dos candidatos.


original_query = "Quais cuidados devo ter com as despesas da viagem?"


sub_queries = [
    "Quais são as regras para comprar passagens aéreas e reservar hospedagem?",

    "Quais são os limites e as regras para despesas com alimentação, "
    "transporte terrestre e gastos não reembolsáveis?",

    "Quais documentos e comprovantes são necessários para prestar "
    "contas das despesas de uma viagem corporativa?"
]


expected_documents = {
    "004_passagens_aereas",
    "005_hospedagem",
    "006_alimentacao",
    "007_transporte_terrestre",
    "008_despesas_nao_reembolsaveis",
    "009_comprovacao_das_despesas"
}


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def execute_search(query, top_k=10):
    """Executa uma busca vetorial e retorna os documentos."""

    results = search_documents(query, top_k=top_k)

    return [
        {
            "id": results["ids"][0][i],
            "document": results["documents"][0][i]
        }
        for i in range(len(results["ids"][0]))
    ]


def evaluate_reranking(label, candidates):
    """
    Aplica o Reranker à pergunta original e aos documentos candidatos.
    Calcula o Recall nos diferentes tamanhos de Top K.
    """

    documents = [item["document"] for item in candidates]

    ranked = rerank_documents(
        query=original_query,
        documents=documents,
        top_k=None
    )

    # Recupera o ID de cada documento usando sua posição
    # original na lista de candidatos.
    ranked_with_ids = []

    for item in ranked:
        candidate = candidates[item["index"]]

        ranked_with_ids.append({
            "id": candidate["id"],
            "score": item["score"]
        })

    print("\n" + "=" * 70)
    print(label)
    print("=" * 70)

    print("\nRanking completo:")

    for position, item in enumerate(ranked_with_ids, start=1):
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

    print("\nRecall por posição:")

    for k in [3, 5, 10, len(ranked_with_ids)]:

        selected_ids = {
            item["id"] for item in ranked_with_ids[:k]
        }

        found = selected_ids.intersection(expected_documents)

        recall = len(found) / len(expected_documents) * 100

        print(
            f"Reranker Top {k}: "
            f"{len(found)}/{len(expected_documents)} "
            f"| Recall: {recall:.2f}%"
        )

    return ranked_with_ids


# ============================================================
# CAMINHO A — BUSCA ÚNICA
# ============================================================

print("\nExecutando Caminho A: busca única...")

single_candidates = execute_search(original_query, top_k=10)

single_ranking = evaluate_reranking(
    "CAMINHO A — BUSCA ÚNICA + RERANKER",
    single_candidates
)


# ============================================================
# CAMINHO B — MULTI-QUERY
# ============================================================

print("\nExecutando Caminho B: Multi-Query...")

unique_candidates = {}

for query in sub_queries:

    results = execute_search(query, top_k=10)

    for item in results:

        # Evita que um mesmo documento entre mais de uma vez.
        if item["id"] not in unique_candidates:
            unique_candidates[item["id"]] = item


multi_query_candidates = list(unique_candidates.values())

print(
    f"\nTotal de documentos únicos no Multi-Query: "
    f"{len(multi_query_candidates)}"
)

multi_query_ranking = evaluate_reranking(
    "CAMINHO B — MULTI-QUERY + RERANKER",
    multi_query_candidates
)


# ============================================================
# COMPARAÇÃO FINAL
# ============================================================

print("\n" + "=" * 70)
print("COMPARAÇÃO FINAL")
print("=" * 70)

for k in [3, 5, 10]:

    single_found = {
        item["id"] for item in single_ranking[:k]
    }.intersection(expected_documents)

    multi_found = {
        item["id"] for item in multi_query_ranking[:k]
    }.intersection(expected_documents)

    print(f"\nTop {k}:")
    print(
        f"Busca única + Reranker: "
        f"{len(single_found)}/{len(expected_documents)}"
    )
    print(
        f"Multi-Query + Reranker: "
        f"{len(multi_found)}/{len(expected_documents)}"
    )
