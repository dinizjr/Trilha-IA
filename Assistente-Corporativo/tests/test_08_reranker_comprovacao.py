
from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# TESTE: VARIAÇÕES DA PERGUNTA SOBRE COMPROVAÇÃO
# ============================================================
# Objetivo:
# Verificar se diferentes formulações ajudam o Reranker
# a identificar o documento 009_comprovacao_das_despesas.
#
# IMPORTANTE:
# - Recuperamos sempre os mesmos documentos candidatos.
# - Alteramos somente a pergunta enviada ao Reranker.
# - Não modificamos os módulos principais do projeto.


# ============================================================
# 1. CONSULTAS UTILIZADAS PARA RECUPERAR OS CANDIDATOS
# ============================================================

retrieval_queries = [
    "Quais são as regras para comprar passagens aéreas "
    "e reservar hospedagem?",

    "Quais são os limites e as regras para despesas com "
    "alimentação, transporte terrestre e gastos não reembolsáveis?",

    "Quais documentos e comprovantes são necessários para "
    "prestar contas das despesas de uma viagem corporativa?"
]


# ============================================================
# 2. PERGUNTAS QUE SERÃO TESTADAS NO RERANKER
# ============================================================

reranker_queries = [
    {
        "label": "FORMULAÇÃO ORIGINAL",
        "query": (
            "Quais documentos e comprovantes são necessários "
            "para prestar contas das despesas de uma viagem corporativa?"
        )
    },
    {
        "label": "ALTERNATIVA 1 — NOTAS FISCAIS E RECIBOS",
        "query": (
            "Quais notas fiscais, recibos e comprovantes "
            "devem ser apresentados para solicitar reembolso?"
        )
    },
    {
        "label": "ALTERNATIVA 2 — COMPROVAR OS GASTOS",
        "query": (
            "Como comprovar os gastos realizados durante "
            "uma viagem corporativa?"
        )
    },
    {
        "label": "ALTERNATIVA 3 — PROCEDIMENTOS E DOCUMENTOS",
        "query": (
            "Quais são os procedimentos e documentos exigidos "
            "para a prestação de contas de uma viagem?"
        )
    }
]


# Documento que queremos investigar.
target_document = "009_comprovacao_das_despesas"


# Documentos essenciais do teste semântico.
expected_documents = {
    "004_passagens_aereas",
    "005_hospedagem",
    "006_alimentacao",
    "007_transporte_terrestre",
    "008_despesas_nao_reembolsaveis",
    "009_comprovacao_das_despesas"
}


# ============================================================
# 3. RECUPERAÇÃO E CONSOLIDAÇÃO DOS CANDIDATOS
# ============================================================

print("\n" + "=" * 70)
print("1. RECUPERAÇÃO DOS DOCUMENTOS — MULTI-QUERY")
print("=" * 70)

unique_candidates = {}

for query in retrieval_queries:

    results = search_documents(query, top_k=10)

    for i, document_id in enumerate(results["ids"][0]):

        if document_id not in unique_candidates:

            unique_candidates[document_id] = {
                "id": document_id,
                "document": results["documents"][0][i]
            }


candidates = list(unique_candidates.values())

documents = [item["document"] for item in candidates]

print(f"\nTotal de documentos únicos: {len(candidates)}")

print("\nDocumentos candidatos:")

for item in candidates:
    print(item["id"])


# ============================================================
# 4. AVALIAÇÃO DE CADA FORMULAÇÃO
# ============================================================

all_results = []

for test in reranker_queries:

    print("\n" + "=" * 70)
    print(test["label"])
    print("=" * 70)

    print(f"\nPergunta: {test['query']}")

    # Todos os testes utilizam os mesmos documentos.
    ranked = rerank_documents(
        query=test["query"],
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

    # Localiza a posição do documento investigado.
    target_position = next(
        (
            position
            for position, item in enumerate(ranking, start=1)
            if item["id"] == target_document
        ),
        None
    )

    print("\nRanking completo:")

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

    print(
        f"\nPosição do documento 009: {target_position}"
    )

    # Calcula o Recall dos seis documentos essenciais.
    recalls = {}

    for k in [3, 5, 10, len(ranking)]:

        selected = {
            item["id"] for item in ranking[:k]
        }

        found = selected.intersection(expected_documents)

        recall = len(found) / len(expected_documents) * 100

        recalls[k] = recall

        print(
            f"Recall@{k}: {len(found)}/6 "
            f"| {recall:.2f}%"
        )

    all_results.append({
        "label": test["label"],
        "target_position": target_position,
        "target_score": next(
            item["score"]
            for item in ranking
            if item["id"] == target_document
        ),
        "recalls": recalls
    })


# ============================================================
# 5. COMPARAÇÃO FINAL
# ============================================================

print("\n" + "=" * 70)
print("COMPARAÇÃO FINAL DAS FORMULAÇÕES")
print("=" * 70)

print(
    f"\n{'Formulação':<43}"
    f"{'Pos. 009':>10}"
    f"{'Score':>10}"
    f"{'Recall@5':>12}"
)

for result in all_results:

    print(
        f"{result['label']:<43}"
        f"{result['target_position']:>10}"
        f"{result['target_score']:>10.4f}"
        f"{result['recalls'][5]:>11.2f}%"
    )
