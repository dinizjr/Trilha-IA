"""
Avaliação do Reranker (reordenação dos documentos).

Objetivo:
    Verificar se o documento esperado, depois de recuperado pelo Retriever,
    permanece entre os RERANKER_TOP_K primeiros documentos após a
    reordenação feita pelo Cross-Encoder.

O teste executa duas etapas:
    1. Retriever: recupera documentos candidatos no ChromaDB.
    2. Reranker: compara a pergunta com cada documento e reordena os
       candidatos por score de relevância.

Métricas utilizadas:
    - Hit Rate@K: proporção de perguntas em que o documento esperado
      aparece entre os K primeiros resultados do Reranker.
    - MRR@K: considera também a posição do documento esperado. Quanto
      mais alta a posição, maior a contribuição para a métrica.

Importante:
    Este teste avalia um documento esperado por pergunta. Perguntas que
    dependem de vários documentos precisarão de um conjunto de avaliação
    próprio, com mais de uma fonte esperada por caso.
"""

# Função responsável pela recuperação inicial dos documentos no ChromaDB.
from src.retriever import search_documents

# Função que recebe a pergunta e os documentos candidatos e os reordena
# utilizando o modelo Cross-Encoder configurado no projeto.
from src.reranker import rerank_documents


# ============================================================
# 1. CONFIGURAÇÃO / CONJUNTO DE AVALIAÇÃO
# ============================================================

# Cada caso contém:
#   query    -> pergunta enviada ao sistema.
#   expected -> arquivo que contém a informação esperada.
#
# Esses documentos esperados funcionam como referência para avaliar
# a qualidade da ordenação produzida pelo Reranker.
#
# Mantemos as mesmas perguntas do teste do Retriever para que seja
# possível comparar as duas etapas usando o mesmo conjunto de avaliação.

TEST_CASES = [
    {
        "query": "Qual é o prazo mínimo para solicitar uma viagem?",
        "expected": "002_solicitacao_de_viagens.txt"
    },
    {
        "query": "Uma viagem que custa mais de cinco mil reais precisa de aprovação de quem?",
        "expected": "003_aprovacao_de_viagens.txt"
    },
    {
        "query": "É permitido comprar passagem aérea em classe executiva?",
        "expected": "004_passagens_aereas.txt"
    },
    {
        "query": "Qual o valor máximo que posso gastar por diária de hotel?",
        "expected": "005_hospedagem.txt"
    },
    {
        "query": "Existe um limite diário para despesas com refeições?",
        "expected": "006_alimentacao.txt"
    },
    {
        "query": "Posso utilizar meu próprio carro durante uma viagem corporativa?",
        "expected": "007_transporte_terrestre.txt"
    },
    {
        "query": "Quais despesas pessoais não são reembolsadas?",
        "expected": "008_despesas_nao_reembolsaveis.txt"
    },
    {
        "query": "Quais informações precisam constar nos comprovantes?",
        "expected": "009_comprovacao_das_despesas.txt"
    },
    {
        "query": "Quantos dias tenho para entregar minha prestação de contas?",
        "expected": "010_prazo_para_prestacao_de_contas.txt"
    },
    {
        "query": "Quanto tempo o financeiro tem para analisar um pedido de reembolso?",
        "expected": "011_analise_e_pagamento_dos_reembolsos.txt"
    },
    {
        "query": "Qual o percentual máximo de adiantamento permitido?",
        "expected": "012_adiantamento_de_despesas.txt"
    },
    {
        "query": "O que acontece quando sobra dinheiro do adiantamento?",
        "expected": "013_devolucao_de_valores_nao_utilizados.txt"
    },
    {
        "query": "É possível realizar uma viagem sem respeitar os sete dias de antecedência?",
        "expected": "014_viagens_emergenciais.txt"
    },
    {
        "query": "Quais são as obrigações do colaborador durante uma viagem?",
        "expected": "015_responsabilidades_do_colaborador.txt"
    },
    {
        "query": "Qual é o objetivo e a quem se aplica a política de viagens?",
        "expected": "001_objetivo_e_abrangencia.txt"
    }
]


# ============================================================
# 2. PARÂMETROS DA AVALIAÇÃO
# ============================================================

# Quantidade de documentos que o Retriever entrega como candidatos
# para a etapa seguinte.
RETRIEVER_TOP_K = 10

# Quantidade de documentos que serão mantidos após a reordenação.
# O fluxo atual do projeto utiliza os três primeiros documentos como
# contexto potencial para a geração da resposta.
RERANKER_TOP_K = 3

# Armazena os resultados individuais de cada pergunta. Depois, essa lista
# será utilizada para calcular Hit Rate@K e MRR@K.
results_summary = []

print("\nINICIANDO TESTES DO RERANKER\n")


# ============================================================
# 3. EXECUÇÃO: RETRIEVER + RERANKER
# ============================================================

for test in TEST_CASES:

    # Recupera a pergunta e o nome do documento que esperamos encontrar.
    query = test["query"]
    expected = test["expected"]

    # --------------------------------------------------------
    # 3.1. Primeira etapa: recuperação semântica
    # --------------------------------------------------------

    # O Retriever consulta o ChromaDB e retorna os dez documentos mais
    # próximos semanticamente da pergunta.
    #
    # O Reranker não pesquisa em toda a base: ele trabalha somente com
    # os documentos candidatos que chegaram desta etapa.
    results = search_documents(
        query=query,
        top_k=RETRIEVER_TOP_K
    )

    # Como foi enviada uma única pergunta, acessamos o primeiro grupo [0].
    # "documents" contém os textos e "metadatas" contém os dados de origem.
    # As duas listas mantêm a mesma ordem e correspondência por índice.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # --------------------------------------------------------
    # 3.2. Segunda etapa: reordenação pelo Cross-Encoder
    # --------------------------------------------------------

    # O Reranker recebe a pergunta e os textos recuperados.
    # O Cross-Encoder avalia cada par (pergunta, documento), atribui um
    # score e devolve os documentos em ordem decrescente de pontuação.
    #
    # O parâmetro top_k limita a saída aos três primeiros colocados.
    ranked_documents = rerank_documents(
        query=query,
        documents=documents,
        top_k=RERANKER_TOP_K
    )

    # --------------------------------------------------------
    # 3.3. Associação entre documentos reordenados e metadados
    # --------------------------------------------------------

    # Cada item retornado por rerank_documents contém "index".
    # Esse índice aponta para a posição original do texto na lista
    # "documents" enviada ao Reranker.
    #
    # Como "metadatas" foi retornada pelo Retriever na mesma ordem de
    # "documents", usamos o mesmo índice para recuperar o campo "source".
    #
    # Essa associação é importante: o Reranker retorna textos e scores,
    # enquanto o nome do arquivo de origem está nos metadados do Retriever.
    ranked_sources = [
        metadatas[item["index"]]["source"]
        for item in ranked_documents
    ]

    # --------------------------------------------------------
    # 3.4. Verificação do documento esperado
    # --------------------------------------------------------

    # Confere se o arquivo esperado aparece na lista final do Reranker.
    if expected in ranked_sources:

        # A posição é calculada a partir de 1 para facilitar a leitura.
        position = ranked_sources.index(expected) + 1

        # Recupera o score do documento esperado.
        # Como "position" começa em 1, subtraímos 1 para acessar a lista.
        score = ranked_documents[position - 1]["score"]

        found = True

        # Reciprocal Rank (RR): transforma a posição em uma pontuação.
        # 1º lugar -> 1.0
        # 2º lugar -> 0.5
        # 3º lugar -> 0.333...
        #
        # O cálculo recompensa documentos relevantes que aparecem
        # mais próximos do início da lista.
        reciprocal_rank = 1 / position

    else:
        # Se o documento esperado não aparece no Top K do Reranker,
        # registramos ausência de posição e score.
        position = None
        score = None
        found = False

        # Para o MRR, um documento fora do Top K contribui com zero.
        reciprocal_rank = 0

    # Salva os indicadores do caso atual para consolidar as métricas
    # depois que todas as perguntas forem processadas.
    results_summary.append({
        "query": query,
        "expected": expected,
        "found": found,
        "position": position,
        "score": score,
        "reciprocal_rank": reciprocal_rank
    })

    # --------------------------------------------------------
    # 3.5. Exibição dos resultados individuais
    # --------------------------------------------------------

    print("=" * 70)
    print(f"PERGUNTA: {query}")
    print(f"DOCUMENTO ESPERADO: {expected}")

    print("\nDOCUMENTOS APÓS RERANKING:")

    # enumerate inicia a numeração em 1.
    # O índice de cada item permite localizar o metadado correspondente
    # àquele documento na lista original do Retriever.
    for i, item in enumerate(ranked_documents, start=1):

        source = metadatas[item["index"]]["source"]

        print(f"{i}. {source}")

        # :.4f exibe o score com quatro casas decimais, facilitando
        # a comparação entre os documentos selecionados.
        print(f"   Score: {item['score']:.4f}")

    if found:
        print(f"\nRESULTADO: ENCONTRADO NA POSIÇÃO {position}")
    else:
        print(f"\nRESULTADO: NÃO ENCONTRADO NO TOP {RERANKER_TOP_K}")


# ============================================================
# 4. CÁLCULO DAS MÉTRICAS DE AVALIAÇÃO
# ============================================================

# Total de perguntas executadas.
total = len(results_summary)

# Conta quantas perguntas tiveram o documento esperado dentro do Top K.
# Valores booleanos são somados como 1 (True) e 0 (False).
hits = sum(
    result["found"]
    for result in results_summary
)

# Hit Rate@K:
# Mede a proporção de perguntas em que o documento esperado apareceu
# entre os primeiros RERANKER_TOP_K resultados.
#
# Não considera se o documento ficou em primeiro, segundo ou terceiro;
# para essa métrica, basta estar dentro do Top K.
hit_rate = hits / total if total else 0

# MRR@K (Mean Reciprocal Rank):
# Calcula a média dos Reciprocal Ranks registrados para todas as perguntas.
#
# Diferentemente do Hit Rate, o MRR considera a posição:
# documentos na primeira posição contribuem mais do que documentos
# na segunda ou terceira posição. Casos fora do Top K contribuem com zero.
#
# O denominador é o total de perguntas, inclusive as que não tiveram
# o documento esperado no Top K.
mrr = (
    sum(result["reciprocal_rank"] for result in results_summary)
    / total
    if total else 0
)


# ============================================================
# 5. RESUMO FINAL DA AVALIAÇÃO
# ============================================================

print("\n" + "=" * 70)
print("RESUMO DA AVALIAÇÃO DO RERANKER")
print("=" * 70)

print(f"Total de perguntas: {total}")
print(f"Documentos esperados no Top {RERANKER_TOP_K}: {hits}")
print(f"Documentos fora do Top {RERANKER_TOP_K}: {total - hits}")

# Formatação percentual e decimal para facilitar a leitura do relatório.
print(f"Hit Rate@{RERANKER_TOP_K}: {hit_rate:.2%}")
print(f"MRR@{RERANKER_TOP_K}: {mrr:.4f}")
