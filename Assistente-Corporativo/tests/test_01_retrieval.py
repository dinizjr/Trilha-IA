"""
Avaliação do Retriever (busca semântica).

Objetivo:
    Verificar se o documento considerado correto para cada pergunta aparece
    entre os TOP_K documentos retornados pelo ChromaDB.

Este teste avalia somente a recuperação semântica. Ele não executa o
Reranker nem o modelo de linguagem (LLM).

Como interpretar:
    - Documento encontrado: o arquivo esperado apareceu nos resultados.
    - Posição: colocação do documento esperado na lista recuperada.
    - Taxa de recuperação@K: proporção de perguntas em que o documento
      esperado apareceu entre os K primeiros resultados.

Observação:
    Os documentos esperados foram definidos previamente com base no
    conteúdo da política corporativa. Portanto, este conjunto funciona
    como uma referência de avaliação (ground truth) para estes testes.
"""

# Importa a função que consulta a coleção vetorial e retorna os documentos
# mais próximos semanticamente da pergunta.
from src.retriever import search_documents


# ============================================================
# 1. CONFIGURAÇÃO / CONJUNTO DE AVALIAÇÃO
# ============================================================

# Cada elemento representa um caso de teste.
#
# "query"    -> pergunta que será enviada ao Retriever.
# "expected" -> nome do arquivo que contém a informação esperada.
#
# A associação entre pergunta e documento esperado é definida antes da
# execução. Assim, o resultado retornado pelo sistema pode ser comparado
# com uma referência conhecida.
#
# Manter os casos em uma lista facilita adicionar novas perguntas sem
# precisar alterar a lógica responsável por executar a avaliação.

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
# 2. PARÂMETROS DA BUSCA E ESTRUTURA PARA RESULTADOS
# ============================================================

# TOP_K define quantos documentos serão solicitados ao ChromaDB.
# Por exemplo, TOP_K = 10 significa que a busca retorna até dez documentos,
# ordenados pela proximidade semântica em relação à pergunta.
#
# Neste teste usamos 10 para verificar se o documento esperado aparece
# dentro de um conjunto relativamente amplo de candidatos.
TOP_K = 10

# Lista que armazenará o resultado de cada pergunta.
# Guardamos os dados para calcular as métricas somente depois que todos
# os casos forem executados.
results_summary = []

print("\nINICIANDO TESTES DO RETRIEVER\n")


# ============================================================
# 3. EXECUÇÃO DA BUSCA E VERIFICAÇÃO DOS RESULTADOS
# ============================================================

# O laço percorre cada caso de teste. Em cada repetição, "test" é um
# dicionário com a pergunta e o nome do documento esperado.
for test in TEST_CASES:

    # Separa os campos do caso atual para facilitar a leitura do código.
    query = test["query"]
    expected = test["expected"]

    # Executa exclusivamente a busca vetorial.
    # A função search_documents gera o embedding da pergunta e consulta
    # o ChromaDB. O parâmetro top_k controla a quantidade de resultados.
    results = search_documents(
        query=query,
        top_k=TOP_K
    )

    # O ChromaDB organiza os resultados em listas agrupadas por consulta.
    # Como enviamos uma única pergunta, acessamos o primeiro grupo [0].
    #
    # "documents" contém os textos recuperados.
    # "metadatas" contém os metadados associados a cada texto, incluindo
    # o campo "source", que identifica o arquivo de origem.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # Cria uma lista apenas com os nomes dos arquivos recuperados.
    #
    # Esta compreensão de lista percorre os metadados e extrai "source".
    # A ordem é preservada: o primeiro nome corresponde ao primeiro
    # documento recuperado, o segundo nome ao segundo documento etc.
    retrieved_sources = [
        metadata["source"]
        for metadata in metadatas
    ]

    # Verifica se o arquivo esperado está entre os documentos recuperados.
    if expected in retrieved_sources:

        # index() retorna a posição começando em zero.
        # Somamos 1 para apresentar a posição de forma mais natural
        # (primeira posição, segunda posição...).
        position = retrieved_sources.index(expected) + 1
        found = True

    else:
        # None indica que o documento esperado não apareceu no TOP_K.
        # Usamos None em vez de zero porque zero poderia ser confundido
        # com uma posição válida.
        position = None
        found = False

    # Armazena as informações do caso atual para o cálculo consolidado.
    # Cada dicionário da lista representa uma pergunta avaliada.
    results_summary.append({
        "query": query,
        "expected": expected,
        "found": found,
        "position": position
    })

    # --------------------------------------------------------
    # 3.1. Exibição detalhada do caso atual
    # --------------------------------------------------------

    print("=" * 70)
    print(f"PERGUNTA: {query}")
    print(f"DOCUMENTO ESPERADO: {expected}")

    if found:
        print(f"RESULTADO: ENCONTRADO - POSIÇÃO {position}")
    else:
        print("RESULTADO: NÃO ENCONTRADO")

    print("\nDOCUMENTOS RECUPERADOS:")

    # zip() percorre simultaneamente os textos e seus metadados.
    # enumerate(..., start=1) acrescenta uma numeração iniciada em 1.
    # Neste relatório, exibimos o nome do arquivo de origem para facilitar
    # a conferência; o texto completo continua disponível em "documents".
    for i, (document, metadata) in enumerate(
        zip(documents, metadatas), start=1
    ):
        print(f"{i}. {metadata['source']}")


# ============================================================
# 4. CÁLCULO DAS MÉTRICAS DE RECUPERAÇÃO
# ============================================================

# Quantidade total de perguntas executadas.
total = len(results_summary)

# Soma os valores booleanos do campo "found".
# Em Python, True equivale a 1 e False equivale a 0.
# Portanto, "hits" representa quantas perguntas tiveram o documento
# esperado encontrado dentro do TOP_K.
hits = sum(
    result["found"]
    for result in results_summary
)

# Calcula a taxa de recuperação no TOP_K:
#
#       documentos esperados encontrados
#       ---------------------------------
#              total de perguntas
#
# A condição "if total else 0" evita divisão por zero caso a lista de
# testes esteja vazia.
retrieval_rate = hits / total if total else 0


# ============================================================
# 5. RESUMO FINAL DA AVALIAÇÃO
# ============================================================

print("\n" + "=" * 70)
print("RESUMO DA AVALIAÇÃO DO RETRIEVER")
print("=" * 70)

print(f"Total de perguntas: {total}")
print(f"Documentos encontrados: {hits}")
print(f"Documentos não encontrados: {total - hits}")

# :.2% formata o número como porcentagem com duas casas decimais.
# Exemplo: 0.9333 será exibido como 93.33%.
print(f"Taxa de recuperação@{TOP_K}: {retrieval_rate:.2%}")
