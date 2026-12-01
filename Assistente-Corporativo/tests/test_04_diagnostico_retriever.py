"""
DIAGNÓSTICO DO RETRIEVER — FORMULAÇÕES DE CONSULTA

Objetivo:
Investigar por que a pergunta abrangente sobre despesas de viagem
não recuperou alguns documentos essenciais entre os 10 primeiros.

O teste compara quatro formulações abrangentes e três consultas
específicas de controle. Exibe documentos, distâncias e posições.

Este script é somente de leitura:
- usa search_documents() já existente;
- não altera modelos, configurações ou dados do ChromaDB;
- não executa Reranker nem Generator.

Na coleção configurada com distância cosseno, valores menores
indicam maior proximidade vetorial.
"""

from src.retriever import search_documents


# ============================================================
# 1. CONFIGURAÇÃO DO EXPERIMENTO
# ============================================================

TOP_K = 10

TARGET_DOCUMENTS = [
    "004_passagens_aereas.txt",
    "005_hospedagem.txt",
    "009_comprovacao_das_despesas.txt",
]

# Consultas abrangentes: verificam se diferentes formulações
# conseguem recuperar os documentos-alvo.
BROAD_QUERIES = [
    {
        "label": "A - Pergunta original",
        "query": "Quais cuidados devo ter com as despesas da viagem?",
    },
    {
        "label": "B - Categorias explícitas",
        "query": (
            "Quais são as regras para passagens aéreas, "
            "hospedagem e comprovação de despesas?"
        ),
    },
    {
        "label": "C - Regras e limites",
        "query": (
            "Quais são os limites e as regras para gastos "
            "durante viagens corporativas?"
        ),
    },
    {
        "label": "D - Ações concretas",
        "query": (
            "Como devo comprar passagens, reservar hotéis "
            "e comprovar os gastos da viagem?"
        ),
    },
]

# Consultas específicas de controle: cada uma procura diretamente
# o assunto de um dos documentos que faltaram na pergunta original.
CONTROL_QUERIES = [
    {
        "label": "Controle - Passagens aéreas",
        "query": "Quais são as regras para comprar passagens aéreas?",
        "target": "004_passagens_aereas.txt",
    },
    {
        "label": "Controle - Hospedagem",
        "query": "Qual é o limite de reembolso para hospedagem por diária?",
        "target": "005_hospedagem.txt",
    },
    {
        "label": "Controle - Comprovação",
        "query": "Quais comprovantes são exigidos para solicitar reembolso?",
        "target": "009_comprovacao_das_despesas.txt",
    },
]


# ============================================================
# 2. FUNÇÃO PARA EXECUTAR E EXIBIR UMA CONSULTA
# ============================================================

def run_diagnostic_query(label, query, target_documents):
    """
    Executa uma consulta no Retriever e apresenta os resultados.

    O índice do documento na lista de metadados corresponde
    ao documento e à distância na mesma posição retornados pelo ChromaDB.
    """

    print("\n" + "=" * 80)
    print(label)
    print("=" * 80)
    print(f"Pergunta: {query}")

    # search_documents() já aplica o prefixo query: internamente.
    results = search_documents(query=query, top_k=TOP_K)

    # Como há uma consulta por chamada, [0] acessa seus resultados.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    found_targets = {}

    print("\nDOCUMENTOS RECUPERADOS:")
    for position, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1,
    ):
        source = metadata["source"]
        print(
            f"{position:2}. {source} "
            f"| Distância: {float(distance):.6f}"
        )

        if source in target_documents:
            found_targets[source] = {
                "position": position,
                "distance": float(distance),
            }

    print("\nDOCUMENTOS-ALVO:")
    for target in target_documents:
        if target in found_targets:
            item = found_targets[target]
            print(
                f"- {target}: posição {item['position']} "
                f"| distância {item['distance']:.6f}"
            )
        else:
            print(f"- {target}: não apareceu no Top {TOP_K}")

    return found_targets


# ============================================================
# 3. EXECUÇÃO DAS PERGUNTAS ABRANGENTES
# ============================================================

print("\nINICIANDO DIAGNÓSTICO DE FORMULAÇÕES DO RETRIEVER")

broad_results = []

for test in BROAD_QUERIES:
    found = run_diagnostic_query(
        label=test["label"],
        query=test["query"],
        target_documents=TARGET_DOCUMENTS,
    )

    broad_results.append({
        "label": test["label"],
        "query": test["query"],
        "found": found,
    })


# ============================================================
# 4. EXECUÇÃO DAS CONSULTAS ESPECÍFICAS DE CONTROLE
# ============================================================

control_results = []

for test in CONTROL_QUERIES:
    found = run_diagnostic_query(
        label=test["label"],
        query=test["query"],
        target_documents=[test["target"]],
    )

    control_results.append({
        "label": test["label"],
        "target": test["target"],
        "found": found,
    })


# ============================================================
# 5. RESUMO COMPARATIVO
# ============================================================

print("\n" + "=" * 80)
print("RESUMO — PERGUNTAS ABRANGENTES")
print("=" * 80)

for item in broad_results:
    print(f"\n{item['label']}: {item['query']}")

    for target in TARGET_DOCUMENTS:
        if target in item["found"]:
            result = item["found"][target]
            print(
                f"  {target}: posição {result['position']}, "
                f"distância {result['distance']:.6f}"
            )
        else:
            print(f"  {target}: fora do Top {TOP_K}")


print("\n" + "=" * 80)
print("RESUMO — CONSULTAS ESPECÍFICAS DE CONTROLE")
print("=" * 80)

for item in control_results:
    target = item["target"]

    if target in item["found"]:
        result = item["found"][target]
        print(
            f"{item['label']}: {target} encontrado na posição "
            f"{result['position']}, distância {result['distance']:.6f}"
        )
    else:
        print(f"{item['label']}: {target} fora do Top {TOP_K}")


# ============================================================
# 6. ENCERRAMENTO
# ============================================================

print("\nDIAGNÓSTICO CONCLUÍDO!")
print("Nenhuma configuração ou registro do ChromaDB foi alterado.")
