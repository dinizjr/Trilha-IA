
from src.retriever import search_documents


# ============================================================
# TESTE DE MULTI-QUERY RETRIEVAL
# ============================================================
# Objetivo:
# Comparar uma busca única com uma estratégia que divide
# uma pergunta abrangente em três consultas mais específicas.
#
# Importante:
# Este é um experimento com consultas definidas manualmente.
# Ainda não estamos usando um LLM para gerar perguntas.
# Também não estamos alterando o fluxo principal do projeto.


# Pergunta original do teste semântico
original_query = "Quais cuidados devo ter com as despesas da viagem?"


# Três consultas que representam os diferentes assuntos
# presentes na pergunta original.
sub_queries = [
    "Quais são as regras para comprar passagens aéreas e reservar hospedagem?",

    "Quais são os limites e as regras para despesas com alimentação, "
    "transporte terrestre e gastos não reembolsáveis?",

    "Quais documentos e comprovantes são necessários para prestar "
    "contas das despesas de uma viagem corporativa?"
]


# Documentos considerados essenciais no gabarito
# da pergunta original do teste semântico.
expected_documents = {
    "004_passagens_aereas",
    "005_hospedagem",
    "006_alimentacao",
    "007_transporte_terrestre",
    "008_despesas_nao_reembolsaveis",
    "009_comprovacao_das_despesas"
}


# ============================================================
# FUNÇÃO AUXILIAR PARA EXECUTAR UMA BUSCA
# ============================================================

def execute_search(query, top_k=10):
    """
    Executa a busca vetorial e organiza os resultados.

    Retorna uma lista com:
    - ID do documento
    - Conteúdo
    - Distância calculada pelo ChromaDB
    """

    results = search_documents(query, top_k=top_k)

    documents_found = []

    for i, document_id in enumerate(results["ids"][0]):
        documents_found.append({
            "id": document_id,
            "document": results["documents"][0][i],
            "distance": results["distances"][0][i]
        })

    return documents_found


# ============================================================
# 1. BUSCA ÚNICA — MÉTODO ATUAL
# ============================================================

print("\n" + "=" * 70)
print("1. BUSCA ÚNICA")
print("=" * 70)

single_results = execute_search(original_query, top_k=10)

single_ids = {item["id"] for item in single_results}

single_found = single_ids.intersection(expected_documents)

print(f"\nPergunta: {original_query}")
print("\nDocumentos recuperados:")

for position, item in enumerate(single_results, start=1):
    print(
        f"{position:02d}. {item['id']} "
        f"| Distância: {item['distance']:.6f}"
    )

print(
    f"\nDocumentos essenciais encontrados: "
    f"{len(single_found)}/{len(expected_documents)}"
)


# ============================================================
# 2. MULTI-QUERY — TRÊS BUSCAS SEPARADAS
# ============================================================

print("\n" + "=" * 70)
print("2. MULTI-QUERY RETRIEVAL")
print("=" * 70)


# Dicionário para reunir os documentos sem duplicá-los.
# A chave é o ID do documento.
# Se um documento aparecer em mais de uma busca,
# guardaremos apenas uma ocorrência.
unique_documents = {}

for query_number, query in enumerate(sub_queries, start=1):

    print(f"\n--- Consulta {query_number} ---")
    print(query)

    results = execute_search(query, top_k=10)

    for item in results:

        document_id = item["id"]

        # Guarda o documento somente na primeira ocorrência.
        if document_id not in unique_documents:
            unique_documents[document_id] = {
                **item,
                "found_by": [query_number]
            }

        else:
            # Registra que o documento também apareceu
            # em outra consulta.
            unique_documents[document_id]["found_by"].append(
                query_number
            )

    print("\nDocumentos recuperados:")

    for position, item in enumerate(results, start=1):
        print(
            f"{position:02d}. {item['id']} "
            f"| Distância: {item['distance']:.6f}"
        )


# ============================================================
# 3. CONSOLIDAÇÃO DOS RESULTADOS
# ============================================================

print("\n" + "=" * 70)
print("3. RESULTADO CONSOLIDADO — SEM DUPLICIDADES")
print("=" * 70)

multi_query_ids = set(unique_documents.keys())

multi_found = multi_query_ids.intersection(expected_documents)

for document_id, item in unique_documents.items():
    print(
        f"{document_id} "
        f"| Encontrado nas consultas: {item['found_by']}"
    )


# ============================================================
# 4. COMPARAÇÃO DOS RESULTADOS
# ============================================================

print("\n" + "=" * 70)
print("4. COMPARAÇÃO")
print("=" * 70)

print(f"\nTotal de documentos essenciais: {len(expected_documents)}")

print(
    f"Busca única: "
    f"{len(single_found)}/{len(expected_documents)}"
)

print(
    f"Multi-Query: "
    f"{len(multi_found)}/{len(expected_documents)}"
)

print(f"\nDocumentos únicos na busca única: {len(single_ids)}")
print(f"Documentos únicos no Multi-Query: {len(multi_query_ids)}")

print(
    f"Documentos essenciais adicionais recuperados: "
    f"{len(multi_found - single_found)}"
)

print(
    f"Documentos essenciais que continuaram ausentes: "
    f"{sorted(expected_documents - multi_found)}"
)


# ============================================================
# 5. RESULTADO FINAL
# ============================================================

print("\n" + "=" * 70)
print("5. RESUMO FINAL")
print("=" * 70)

single_recall = len(single_found) / len(expected_documents) * 100
multi_recall = len(multi_found) / len(expected_documents) * 100

print(f"Recall da busca única: {single_recall:.2f}%")
print(f"Recall do Multi-Query: {multi_recall:.2f}%")

print(
    f"Variação: "
    f"{multi_recall - single_recall:+.2f} pontos percentuais"
)

