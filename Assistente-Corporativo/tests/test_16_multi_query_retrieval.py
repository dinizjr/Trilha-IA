"""
TESTE 15 — MULTI-QUERY RETRIEVAL COM GERAÇÃO DINÂMICA

Objetivo:
Comparar a recuperação vetorial usando somente a pergunta original
(Baseline) com a recuperação usando a pergunta original + consultas
alternativas geradas dinamicamente pelo Gemini.

Escopo deliberadamente isolado:
- Usa generate_multi_queries() para gerar as consultas alternativas.
- Usa search_documents() para consultar o ChromaDB.
- NÃO executa o Reranker.
- NÃO altera retriever.py, reranker.py ou graph.py.
- NÃO modifica o fluxo de produção do Assistente Corporativo.

Critério de avaliação:
O conjunto de documentos esperados abaixo é o mesmo utilizado no
experimento manual test_05_multi_query_retrieval.py. Ele funciona como
gabarito deste caso específico, não como avaliação geral do RAG.

Métricas:
- Quantidade de documentos únicos recuperados.
- Documentos do gabarito encontrados (recall/ cobertura).
- Documentos adicionais encontrados pelo Multi-Query.
- Consultas responsáveis por recuperar cada documento.
- Menor distância observada para cada documento.
- Tempo de geração, tempo de busca vetorial e tempo total.
"""

# Biblioteca padrão para medir os tempos de execução.
import time

# A função de geração dinâmica de consultas implementada no generator.py.
from src.generator import generate_multi_queries

# A busca vetorial existente. Nenhum código do Retriever será alterado.
from src.retriever import search_documents


# ============================================================
# 1. CONFIGURAÇÃO DO EXPERIMENTO
# ============================================================

# Pergunta abrangente utilizada anteriormente no teste manual.
ORIGINAL_QUERY = "Quais cuidados devo ter com as despesas da viagem?"

# Quantidade de documentos solicitada em cada consulta ao ChromaDB.
TOP_K = 10

# Quantidade de consultas alternativas solicitadas ao Gemini.
NUM_GENERATED_QUERIES = 3

# Gabarito herdado do teste manual test_05_multi_query_retrieval.py.
# Os IDs são comparados exatamente com os IDs retornados pelo ChromaDB.
EXPECTED_DOCUMENTS = {
    "004_passagens_aereas",
    "005_hospedagem",
    "006_alimentacao",
    "007_transporte_terrestre",
    "008_despesas_nao_reembolsaveis",
    "009_comprovacao_das_despesas",
}


# ============================================================
# 2. FUNÇÕES AUXILIARES
# ============================================================

def execute_search(query, top_k=TOP_K):
    """
    Executa uma busca no ChromaDB e normaliza os resultados.

    Mantemos o ID original do ChromaDB para deduplicar documentos
    de forma confiável. O texto e os metadados também são preservados
    para facilitar a inspeção manual dos resultados.
    """

    start = time.perf_counter()
    results = search_documents(query, top_k=top_k)
    elapsed_ms = (time.perf_counter() - start) * 1000

    # O ChromaDB retorna listas aninhadas: a posição [0] corresponde
    # ao único texto de consulta enviado nesta chamada.
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    normalized = []

    for index, document_id in enumerate(ids):
        normalized.append({
            "id": document_id,
            "document": documents[index] if index < len(documents) else "",
            "metadata": metadatas[index] if index < len(metadatas) else {},
            "distance": (
                distances[index] if index < len(distances) else None
            ),
        })

    return normalized, elapsed_ms


def print_search_results(query_label, query, results):
    """Exibe os documentos e suas distâncias para cada consulta."""

    print(f"\n{query_label}")
    print(f"Consulta: {query}")
    print("-" * 70)

    if not results:
        print("Nenhum documento retornado.")
        return

    for position, item in enumerate(results, start=1):
        distance = item["distance"]

        distance_text = (
            f"{distance:.6f}"
            if isinstance(distance, (int, float))
            else str(distance)
        )

        print(f"{position:02d}. {item['id']} | Distância: {distance_text}")


def recall_percentage(found_documents, expected_documents):
    """Calcula a cobertura do conjunto de documentos esperados."""

    if not expected_documents:
        return 0.0

    return len(found_documents.intersection(expected_documents)) / len(
        expected_documents
    ) * 100


# ============================================================
# 3. EXECUÇÃO DO EXPERIMENTO
# ============================================================

def main():

    print("\n" + "=" * 78)
    print("TESTE 15 — MULTI-QUERY RETRIEVAL COM GERAÇÃO DINÂMICA")
    print("=" * 78)
    print("Escopo: Gemini + Retriever/ChromaDB")
    print("Reranker: NÃO executado")
    print("Fluxo de produção: NÃO alterado")
    print(f"\nPergunta original: {ORIGINAL_QUERY}")
    print(f"Top-K por consulta: {TOP_K}")
    print(f"Consultas alternativas solicitadas: {NUM_GENERATED_QUERIES}")

    # --------------------------------------------------------
    # ETAPA A — BASELINE: SOMENTE A PERGUNTA ORIGINAL
    # --------------------------------------------------------

    print("\n" + "=" * 78)
    print("ETAPA A — BASELINE (BUSCA ÚNICA)")
    print("=" * 78)

    baseline_results, baseline_search_ms = execute_search(ORIGINAL_QUERY)

    baseline_by_id = {
        item["id"]: item
        for item in baseline_results
    }
    baseline_ids = set(baseline_by_id)

    print_search_results(
        "Busca baseline",
        ORIGINAL_QUERY,
        baseline_results
    )

    # --------------------------------------------------------
    # ETAPA B — GERAÇÃO DAS CONSULTAS ALTERNATIVAS
    # --------------------------------------------------------

    print("\n" + "=" * 78)
    print("ETAPA B — GERAÇÃO DINÂMICA DE CONSULTAS")
    print("=" * 78)

    generation_start = time.perf_counter()

    generation_result = generate_multi_queries(
        ORIGINAL_QUERY,
        num_queries=NUM_GENERATED_QUERIES
    )

    generation_elapsed_ms = (
        time.perf_counter() - generation_start
    ) * 1000

    generated_queries = generation_result.get("queries", [])
    generation_metrics = generation_result.get("metrics", {})

    print(f"\nStatus da geração: {generation_metrics.get('status', 'não informado')}")
    print(f"Tempo medido pelo teste: {generation_elapsed_ms:.2f} ms")
    print(f"Tempo informado pelo Generator: "
          f"{generation_metrics.get('duration_ms', 'não informado')} ms")
    print(f"Tokens de entrada: {generation_metrics.get('input_tokens', 'n/i')}")
    print(f"Tokens de saída: {generation_metrics.get('output_tokens', 'n/i')}")
    print(f"Modelo: {generation_metrics.get('model_name', 'n/i')}")
    print(f"Consultas geradas: {len(generated_queries)}")

    for index, query in enumerate(generated_queries, start=1):
        print(f"{index}. {query}")

    # Se o Gemini falhar ou não retornar alternativas válidas,
    # ainda executamos a busca com a pergunta original. Isso permite
    # observar o comportamento de fallback sem perder o baseline.
    multi_queries = [ORIGINAL_QUERY]

    for query in generated_queries:
        if isinstance(query, str) and query.strip():
            # Evita repetir a pergunta original ou alternativas duplicadas.
            normalized = " ".join(query.casefold().split())
            existing = {
                " ".join(item.casefold().split())
                for item in multi_queries
            }

            if normalized not in existing:
                multi_queries.append(query.strip())

    print("\nConsultas efetivamente utilizadas na etapa Multi-Query:")
    for index, query in enumerate(multi_queries, start=1):
        label = "Original" if index == 1 else f"Alternativa {index - 1}"
        print(f"{index}. [{label}] {query}")

    # --------------------------------------------------------
    # ETAPA C — BUSCAS VETORIAIS E CONSOLIDAÇÃO
    # --------------------------------------------------------

    print("\n" + "=" * 78)
    print("ETAPA C — MULTI-QUERY RETRIEVAL")
    print("=" * 78)

    # Cada ID aparece uma única vez no consolidado.
    # Guardamos todas as consultas que o encontraram e todas as
    # distâncias observadas, em vez de descartar ocorrências repetidas.
    multi_documents = {}
    multi_search_ms = 0.0
    raw_hits = 0

    for query_index, query in enumerate(multi_queries, start=1):

        query_label = (
            "Consulta original"
            if query_index == 1
            else f"Consulta alternativa {query_index - 1}"
        )

        results, elapsed_ms = execute_search(query)

        multi_search_ms += elapsed_ms
        raw_hits += len(results)

        print_search_results(query_label, query, results)

        for item in results:
            document_id = item["id"]
            distance = item["distance"]

            if document_id not in multi_documents:
                multi_documents[document_id] = {
                    "id": document_id,
                    "document": item["document"],
                    "metadata": item["metadata"],
                    "found_by": [],
                    "distances": [],
                }

            multi_documents[document_id]["found_by"].append(query_index)

            if distance is not None:
                multi_documents[document_id]["distances"].append(distance)

    multi_ids = set(multi_documents)

    # --------------------------------------------------------
    # ETAPA D — COMPARAÇÃO DO GABARITO
    # --------------------------------------------------------

    baseline_expected = baseline_ids.intersection(EXPECTED_DOCUMENTS)
    multi_expected = multi_ids.intersection(EXPECTED_DOCUMENTS)

    additional_expected = multi_expected - baseline_expected
    missing_expected = EXPECTED_DOCUMENTS - multi_ids

    print("\n" + "=" * 78)
    print("ETAPA D — DOCUMENTOS CONSOLIDADOS")
    print("=" * 78)

    # Ordena por menor distância observada para facilitar a leitura.
    consolidated = sorted(
        multi_documents.values(),
        key=lambda item: (
            min(item["distances"])
            if item["distances"]
            else float("inf")
        )
    )

    for position, item in enumerate(consolidated, start=1):
        best_distance = (
            min(item["distances"])
            if item["distances"]
            else None
        )

        distance_text = (
            f"{best_distance:.6f}"
            if isinstance(best_distance, (int, float))
            else "n/i"
        )

        print(
            f"{position:02d}. {item['id']} "
            f"| Menor distância: {distance_text} "
            f"| Consultas: {item['found_by']}"
        )

    # --------------------------------------------------------
    # ETAPA E — MÉTRICAS E TEMPOS
    # --------------------------------------------------------

    baseline_recall = recall_percentage(
        baseline_expected,
        EXPECTED_DOCUMENTS
    )
    multi_recall = recall_percentage(
        multi_expected,
        EXPECTED_DOCUMENTS
    )

    total_multi_ms = generation_elapsed_ms + multi_search_ms

    print("\n" + "=" * 78)
    print("ETAPA E — COMPARAÇÃO FINAL")
    print("=" * 78)

    print(f"\nDocumentos esperados no gabarito: {len(EXPECTED_DOCUMENTS)}")
    print(f"Baseline — documentos únicos: {len(baseline_ids)}")
    print(f"Multi-Query — documentos únicos: {len(multi_ids)}")
    print(f"Multi-Query — ocorrências brutas: {raw_hits}")

    print("\nCobertura do gabarito:")
    print(
        f"Baseline: {len(baseline_expected)}/{len(EXPECTED_DOCUMENTS)} "
        f"({baseline_recall:.2f}%)"
    )
    print(
        f"Multi-Query: {len(multi_expected)}/{len(EXPECTED_DOCUMENTS)} "
        f"({multi_recall:.2f}%)"
    )
    print(
        f"Variação de cobertura: "
        f"{multi_recall - baseline_recall:+.2f} pontos percentuais"
    )

    print("\nDocumentos esperados adicionais recuperados:")
    if additional_expected:
        for document_id in sorted(additional_expected):
            print(f"- {document_id}")
    else:
        print("- Nenhum")

    print("\nDocumentos esperados ainda ausentes:")
    if missing_expected:
        for document_id in sorted(missing_expected):
            print(f"- {document_id}")
    else:
        print("- Nenhum")

    print("\nTempos:")
    print(f"Baseline — busca vetorial: {baseline_search_ms:.2f} ms")
    print(f"Multi-Query — geração Gemini: {generation_elapsed_ms:.2f} ms")
    print(f"Multi-Query — buscas vetoriais: {multi_search_ms:.2f} ms")
    print(f"Multi-Query — total (geração + buscas): {total_multi_ms:.2f} ms")

    print("\n" + "=" * 78)
    print("FIM DO EXPERIMENTO")
    print("=" * 78)

    # Não definimos aprovação automática com base em um único caso.
    # O resultado deve ser interpretado junto a outros casos de teste,
    # observando cobertura, relevância dos documentos e custo de latência.


if __name__ == "__main__":
    main()
