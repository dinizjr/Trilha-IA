"""
TESTE SEMÂNTICO DO RETRIEVER E DO RERANKER

Objetivo:
Avaliar se o Retriever e o Reranker conseguem localizar documentos
necessários para responder a perguntas formuladas em linguagem natural.

A matriz de avaliação separa os documentos em duas categorias:

- essential: documentos considerados indispensáveis para responder
  adequadamente à pergunta.
- complementary: documentos que acrescentam contexto ou detalhes,
  mas não são considerados indispensáveis.

Essa separação permite calcular duas perspectivas de cobertura:
1. Recall essencial: mede a recuperação dos documentos indispensáveis.
2. Recall total: mede a recuperação dos documentos essenciais e complementares.

Etapas avaliadas:
1. Retriever@10: busca inicial de documentos no ChromaDB.
2. Reranker Top 3: mantém os três documentos com maiores scores.
3. Reranker Top 5: mantém os cinco documentos com maiores scores.

Métricas:
- Recall por pergunta: proporção de documentos relevantes encontrados.
- Recall macro: média dos recalls individuais; cada pergunta tem o mesmo peso.
- Recall global: soma dos documentos encontrados dividida pela soma
  dos documentos esperados em todas as perguntas.

Limitações:
- A matriz é um gabarito de avaliação definido para este conjunto de testes.
  Os resultados dependem da qualidade e da abrangência dessa classificação.
- O teste avalia recuperação de documentos, não a qualidade factual da
  resposta final produzida pelo LLM.
- O script é experimental e não altera o fluxo principal do projeto.
"""

from src.retriever import search_documents
from src.reranker import rerank_documents


# ============================================================
# 1. MATRIZ DE RELEVÂNCIA — CASOS DE TESTE
# ============================================================

# Cada pergunta possui duas listas:
# - essential: documentos indispensáveis para responder à pergunta.
# - complementary: documentos que podem enriquecer a resposta.
#
# A separação foi definida durante a revisão conjunta da matriz.
# Os nomes dos arquivos precisam corresponder ao campo "source"
# armazenado nos metadados do ChromaDB.

TEST_CASES = [
    {
        "query": "Como evitar problemas para receber meu reembolso?",
        "essential": [
            "008_despesas_nao_reembolsaveis.txt",
            "009_comprovacao_das_despesas.txt",
            "010_prazo_para_prestacao_de_contas.txt",
            "011_analise_e_pagamento_dos_reembolsos.txt",
        ],
        "complementary": [
            "015_responsabilidades_do_colaborador.txt",
        ],
    },
    {
        "query": "Quais regras devo observar antes de viajar?",
        "essential": [
            "002_solicitacao_de_viagens.txt",
            "003_aprovacao_de_viagens.txt",
        ],
        "complementary": [
            "001_objetivo_e_abrangencia.txt",
            "012_adiantamento_de_despesas.txt",
        ],
    },
    {
        "query": "Como funciona uma viagem de emergência?",
        "essential": [
            "002_solicitacao_de_viagens.txt",
            "003_aprovacao_de_viagens.txt",
            "014_viagens_emergenciais.txt",
        ],
        "complementary": [],
    },
    {
        "query": "Quais cuidados devo ter com as despesas da viagem?",
        "essential": [
            "004_passagens_aereas.txt",
            "005_hospedagem.txt",
            "006_alimentacao.txt",
            "007_transporte_terrestre.txt",
            "008_despesas_nao_reembolsaveis.txt",
            "009_comprovacao_das_despesas.txt",
        ],
        "complementary": [
            "015_responsabilidades_do_colaborador.txt",
        ],
    },
    {
        "query": "O que preciso fazer quando sobra dinheiro do adiantamento?",
        "essential": [
            "012_adiantamento_de_despesas.txt",
            "013_devolucao_de_valores_nao_utilizados.txt",
        ],
        "complementary": [],
    },
]


# ============================================================
# 2. CONFIGURAÇÃO DO RETRIEVER E DO RERANKER
# ============================================================

# Quantidade de documentos recuperados inicialmente pelo ChromaDB.
# Esse conjunto de candidatos será entregue ao Reranker.
RETRIEVER_TOP_K = 10

# Quantidades de documentos que serão mantidas pelo Reranker.
# As duas configurações usam a mesma busca inicial para permitir
# uma comparação controlada entre Top 3 e Top 5.
RERANKER_TOP_K_VALUES = [3, 5]


# ============================================================
# 3. FUNÇÕES AUXILIARES PARA CALCULAR O RECALL
# ============================================================

def calculate_recall(expected_documents, retrieved_documents):
    """
    Calcula o Recall para um conjunto de documentos esperados.

    Parâmetros:
    - expected_documents: lista de documentos que deveriam ser encontrados.
    - retrieved_documents: lista de documentos efetivamente recuperados.

    Retorna:
    - hits: quantidade de documentos esperados que foram encontrados.
    - total_expected: quantidade total de documentos esperados.
    - recall: proporção entre encontrados e esperados.
    - relevant_found: nomes dos documentos esperados que foram encontrados.

    O uso de uma função evita repetir a mesma lógica para o Retriever,
    para o Reranker e para as categorias essencial e total.
    """

    # Identifica a interseção entre o gabarito e os documentos recuperados.
    relevant_found = [
        document
        for document in expected_documents
        if document in retrieved_documents
    ]

    hits = len(relevant_found)
    total_expected = len(expected_documents)

    # Evita divisão por zero se uma categoria não tiver documentos.
    recall = (
        hits / total_expected
        if total_expected > 0
        else 0
    )

    return hits, total_expected, recall, relevant_found


def calculate_summary(summary_items, hits_key, expected_key, recall_key):
    """
    Consolida os resultados de várias perguntas.

    Retorna:
    - recall_macro: média dos recalls individuais.
    - total_hits: soma dos documentos encontrados.
    - total_expected: soma dos documentos esperados.
    - recall_global: total encontrado dividido pelo total esperado.

    A média macro dá o mesmo peso para cada pergunta.
    O Recall global considera conjuntamente todos os documentos do gabarito.
    """

    # Média aritmética dos recalls individuais.
    recall_macro = (
        sum(item[recall_key] for item in summary_items)
        / len(summary_items)
        if summary_items
        else 0
    )

    # Soma dos documentos encontrados em todas as perguntas.
    total_hits = sum(
        item[hits_key]
        for item in summary_items
    )

    # Soma dos documentos esperados em todas as perguntas.
    total_expected = sum(
        item[expected_key]
        for item in summary_items
    )

    # Recall global do conjunto completo.
    recall_global = (
        total_hits / total_expected
        if total_expected > 0
        else 0
    )

    return recall_macro, total_hits, total_expected, recall_global


# ============================================================
# 4. ESTRUTURAS PARA ARMAZENAR OS RESULTADOS
# ============================================================

# Guarda os resultados do Retriever, com um registro por pergunta.
retriever_summary = []

# Guarda os resultados do Reranker, com um registro por pergunta
# e por configuração (Top 3 ou Top 5).
reranker_summary = []


# ============================================================
# 5. EXECUÇÃO DOS TESTES
# ============================================================

print("\nINICIANDO TESTES SEMÂNTICOS DO RETRIEVER E DO RERANKER\n")

# Percorre cada pergunta da matriz de avaliação.
for test in TEST_CASES:

    query = test["query"]

    # Recupera separadamente os documentos essenciais e complementares.
    essential_documents = test["essential"]
    complementary_documents = test["complementary"]

    # Para o Recall total, as duas categorias são consideradas.
    # A concatenação cria o gabarito completo daquela pergunta.
    all_relevant_documents = (
        essential_documents + complementary_documents
    )

    print("\n" + "=" * 70)
    print(f"PERGUNTA: {query}")
    print("=" * 70)

    print(
        f"Documentos no gabarito: "
        f"{len(essential_documents)} essenciais + "
        f"{len(complementary_documents)} complementares"
    )

    # --------------------------------------------------------
    # 5.1. RECUPERAÇÃO INICIAL PELO RETRIEVER
    # --------------------------------------------------------

    # Executa a busca semântica no ChromaDB uma única vez.
    # O mesmo conjunto de candidatos será utilizado no Top 3 e Top 5.
    results = search_documents(
        query=query,
        top_k=RETRIEVER_TOP_K,
    )

    # O ChromaDB organiza os resultados em listas por consulta.
    # Como há uma consulta por chamada, [0] acessa a primeira lista.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # Recupera os nomes dos arquivos de origem.
    # O campo "source" foi gravado nos metadados durante a ingestão.
    retrieved_sources = [
        metadata["source"]
        for metadata in metadatas
    ]

    # Calcula separadamente o Recall dos documentos essenciais.
    (
        retriever_essential_hits,
        retriever_essential_expected,
        retriever_essential_recall,
        retriever_essential_found,
    ) = calculate_recall(
        essential_documents,
        retrieved_sources,
    )

    # Calcula o Recall considerando essenciais + complementares.
    (
        retriever_total_hits,
        retriever_total_expected,
        retriever_total_recall,
        retriever_total_found,
    ) = calculate_recall(
        all_relevant_documents,
        retrieved_sources,
    )

    # Guarda os resultados do Retriever para consolidação posterior.
    retriever_summary.append({
        "query": query,
        "essential_hits": retriever_essential_hits,
        "essential_expected": retriever_essential_expected,
        "essential_recall": retriever_essential_recall,
        "essential_found": retriever_essential_found,
        "total_hits": retriever_total_hits,
        "total_expected": retriever_total_expected,
        "total_recall": retriever_total_recall,
        "total_found": retriever_total_found,
        "retrieved_sources": retrieved_sources,
    })

    # Exibe as duas perspectivas de cobertura do Retriever.
    print("\nAVALIAÇÃO DO RETRIEVER:")
    print(
        f"Recall essencial@{RETRIEVER_TOP_K}: "
        f"{retriever_essential_hits}/{retriever_essential_expected} "
        f"= {retriever_essential_recall * 100:.2f}%"
    )
    print(
        f"Recall total@{RETRIEVER_TOP_K}: "
        f"{retriever_total_hits}/{retriever_total_expected} "
        f"= {retriever_total_recall * 100:.2f}%"
    )

    # Lista todos os documentos recuperados pelo Retriever.
    print("\nDOCUMENTOS RECUPERADOS PELO RETRIEVER:")
    for position, metadata in enumerate(metadatas, start=1):
        print(f"{position}. {metadata['source']}")

    # --------------------------------------------------------
    # 5.2. AVALIAÇÃO COM RERANKER TOP 3 E TOP 5
    # --------------------------------------------------------

    # Executa cada configuração sobre os mesmos documentos candidatos.
    for top_k in RERANKER_TOP_K_VALUES:

        print(f"\n--- AVALIAÇÃO RERANKER TOP {top_k} ---")

        # O CrossEncoder compara a pergunta com cada documento e
        # devolve os documentos ordenados pelo score de relevância.
        ranked_documents = rerank_documents(
            query=query,
            documents=documents,
            top_k=top_k,
        )

        # O Reranker devolve o índice original de cada documento.
        # Esse índice permite localizar seu nome nos metadados.
        ranked_sources = [
            metadatas[item["index"]]["source"]
            for item in ranked_documents
        ]

        # Exibe a classificação e o score atribuído a cada documento.
        print("\nDOCUMENTOS CLASSIFICADOS PELO RERANKER:")
        for position, item in enumerate(ranked_documents, start=1):
            source = metadatas[item["index"]]["source"]
            print(
                f"{position}. {source} "
                f"| Score: {item['score']:.4f}"
            )

        # Calcula Recall apenas dos documentos essenciais.
        (
            essential_hits,
            essential_expected,
            essential_recall,
            essential_found,
        ) = calculate_recall(
            essential_documents,
            ranked_sources,
        )

        # Calcula Recall do gabarito completo:
        # documentos essenciais + documentos complementares.
        (
            total_hits,
            total_expected,
            total_recall,
            total_found,
        ) = calculate_recall(
            all_relevant_documents,
            ranked_sources,
        )

        # Armazena resultados separados por pergunta e por Top K.
        reranker_summary.append({
            "query": query,
            "top_k": top_k,
            "essential_hits": essential_hits,
            "essential_expected": essential_expected,
            "essential_recall": essential_recall,
            "essential_found": essential_found,
            "total_hits": total_hits,
            "total_expected": total_expected,
            "total_recall": total_recall,
            "total_found": total_found,
            "ranked_sources": ranked_sources,
        })

        # Mostra os documentos essenciais encontrados.
        print("\nDOCUMENTOS ESSENCIAIS ENCONTRADOS:")
        if essential_found:
            for document in essential_found:
                print(f"- {document}")
        else:
            print("- Nenhum documento essencial foi encontrado.")

        # Mostra também os documentos complementares encontrados.
        complementary_found = [
            document
            for document in complementary_documents
            if document in ranked_sources
        ]

        print("\nDOCUMENTOS COMPLEMENTARES ENCONTRADOS:")
        if complementary_found:
            for document in complementary_found:
                print(f"- {document}")
        else:
            print("- Nenhum documento complementar foi encontrado.")

        # Exibe os dois indicadores de Recall para esta pergunta.
        print(
            f"\nRecall essencial@{top_k}: "
            f"{essential_hits}/{essential_expected} "
            f"= {essential_recall * 100:.2f}%"
        )
        print(
            f"Recall total@{top_k}: "
            f"{total_hits}/{total_expected} "
            f"= {total_recall * 100:.2f}%"
        )


# ============================================================
# 6. CONSOLIDAÇÃO DOS RESULTADOS DO RETRIEVER
# ============================================================

# Consolida os resultados essenciais do Retriever.
(
    retriever_essential_macro,
    retriever_essential_total_hits,
    retriever_essential_total_expected,
    retriever_essential_global,
) = calculate_summary(
    retriever_summary,
    hits_key="essential_hits",
    expected_key="essential_expected",
    recall_key="essential_recall",
)

# Consolida os resultados totais do Retriever.
(
    retriever_total_macro,
    retriever_all_total_hits,
    retriever_all_total_expected,
    retriever_total_global,
) = calculate_summary(
    retriever_summary,
    hits_key="total_hits",
    expected_key="total_expected",
    recall_key="total_recall",
)

print("\n\n" + "=" * 70)
print("RESUMO GERAL - RETRIEVER")
print("=" * 70)
print(f"Perguntas avaliadas: {len(retriever_summary)}")

print("\nDOCUMENTOS ESSENCIAIS:")
print(
    f"Encontrados: {retriever_essential_total_hits}/"
    f"{retriever_essential_total_expected}"
)
print(
    f"Recall@{RETRIEVER_TOP_K} macro: "
    f"{retriever_essential_macro * 100:.2f}%"
)
print(
    f"Recall@{RETRIEVER_TOP_K} global: "
    f"{retriever_essential_global * 100:.2f}%"
)

print("\nDOCUMENTOS ESSENCIAIS + COMPLEMENTARES:")
print(
    f"Encontrados: {retriever_all_total_hits}/"
    f"{retriever_all_total_expected}"
)
print(
    f"Recall@{RETRIEVER_TOP_K} macro: "
    f"{retriever_total_macro * 100:.2f}%"
)
print(
    f"Recall@{RETRIEVER_TOP_K} global: "
    f"{retriever_total_global * 100:.2f}%"
)


# ============================================================
# 7. CONSOLIDAÇÃO DOS RESULTADOS DO RERANKER
# ============================================================

print("\n\n" + "=" * 70)
print("RESUMO DA AVALIAÇÃO SEMÂNTICA DO RERANKER")
print("=" * 70)

# Calcula os indicadores separadamente para Top 3 e Top 5.
for top_k in RERANKER_TOP_K_VALUES:

    # Filtra os registros correspondentes à configuração atual.
    scenario_results = [
        item
        for item in reranker_summary
        if item["top_k"] == top_k
    ]

    # Consolida o Recall essencial.
    (
        essential_macro,
        essential_total_hits,
        essential_total_expected,
        essential_global,
    ) = calculate_summary(
        scenario_results,
        hits_key="essential_hits",
        expected_key="essential_expected",
        recall_key="essential_recall",
    )

    # Consolida o Recall total.
    (
        total_macro,
        all_total_hits,
        all_total_expected,
        total_global,
    ) = calculate_summary(
        scenario_results,
        hits_key="total_hits",
        expected_key="total_expected",
        recall_key="total_recall",
    )

    print(f"\nRESULTADOS DO RERANKER TOP {top_k}")
    print("-" * 60)

    print("\nDOCUMENTOS ESSENCIAIS:")
    print(
        f"Encontrados: {essential_total_hits}/"
        f"{essential_total_expected}"
    )
    print(f"Recall macro: {essential_macro * 100:.2f}%")
    print(f"Recall global: {essential_global * 100:.2f}%")

    print("\nDOCUMENTOS ESSENCIAIS + COMPLEMENTARES:")
    print(
        f"Encontrados: {all_total_hits}/{all_total_expected}"
    )
    print(f"Recall macro: {total_macro * 100:.2f}%")
    print(f"Recall global: {total_global * 100:.2f}%")


# ============================================================
# 8. COMPARAÇÃO FINAL ENTRE TOP 3 E TOP 5
# ============================================================

# Organiza as médias macro de cada configuração para comparar
# separadamente a recuperação essencial e a recuperação total.
comparison = {}

for top_k in RERANKER_TOP_K_VALUES:

    scenario_results = [
        item
        for item in reranker_summary
        if item["top_k"] == top_k
    ]

    essential_macro = (
        sum(item["essential_recall"] for item in scenario_results)
        / len(scenario_results)
        if scenario_results
        else 0
    )

    total_macro = (
        sum(item["total_recall"] for item in scenario_results)
        / len(scenario_results)
        if scenario_results
        else 0
    )

    comparison[top_k] = {
        "essential_macro": essential_macro,
        "total_macro": total_macro,
    }

# A comparação solicitada é feita quando as duas configurações existem.
if 3 in comparison and 5 in comparison:

    essential_difference = (
        comparison[5]["essential_macro"]
        - comparison[3]["essential_macro"]
    ) * 100

    total_difference = (
        comparison[5]["total_macro"]
        - comparison[3]["total_macro"]
    ) * 100

    print("\n" + "=" * 70)
    print("COMPARAÇÃO FINAL - RERANKER TOP 3 X TOP 5")
    print("=" * 70)

    print("\nRECALL ESSENCIAL:")
    print(
        f"Top 3: "
        f"{comparison[3]['essential_macro'] * 100:.2f}%"
    )
    print(
        f"Top 5: "
        f"{comparison[5]['essential_macro'] * 100:.2f}%"
    )
    print(
        f"Diferença: {essential_difference:+.2f} "
        "pontos percentuais"
    )

    print("\nRECALL TOTAL (ESSENCIAIS + COMPLEMENTARES):")
    print(
        f"Top 3: "
        f"{comparison[3]['total_macro'] * 100:.2f}%"
    )
    print(
        f"Top 5: "
        f"{comparison[5]['total_macro'] * 100:.2f}%"
    )
    print(
        f"Diferença: {total_difference:+.2f} "
        "pontos percentuais"
    )

else:
    print(
        "\nComparação Top 3 x Top 5 não realizada. "
        "Verifique RERANKER_TOP_K_VALUES."
    )


# ============================================================
# 9. ENCERRAMENTO
# ============================================================

print("\nAVALIAÇÃO CONCLUÍDA!")
print("=" * 70)
