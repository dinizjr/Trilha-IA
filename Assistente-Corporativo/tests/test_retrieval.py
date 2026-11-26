
from src.retriever import search_documents


# ============================================================
# 1. CONFIGURAÇÃO DOS TESTES
# ============================================================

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
# 2. EXECUÇÃO DOS TESTES
# ============================================================

TOP_K = 10

results_summary = []

print("\nINICIANDO TESTES DO RETRIEVER\n")

for test in TEST_CASES:

    query = test["query"]
    expected = test["expected"]

    # Executa somente a busca semântica.
    results = search_documents(
        query=query,
        top_k=TOP_K
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # Identifica a posição do documento esperado.
    retrieved_sources = [
        metadata["source"]
        for metadata in metadatas
    ]

    if expected in retrieved_sources:
        position = retrieved_sources.index(expected) + 1
        found = True
    else:
        position = None
        found = False

    results_summary.append({
        "query": query,
        "expected": expected,
        "found": found,
        "position": position
    })

    # Exibe os resultados individuais.
    print("=" * 70)
    print(f"PERGUNTA: {query}")
    print(f"DOCUMENTO ESPERADO: {expected}")

    if found:
        print(f"RESULTADO: ENCONTRADO - POSIÇÃO {position}")
    else:
        print("RESULTADO: NÃO ENCONTRADO")

    print("\nDOCUMENTOS RECUPERADOS:")

    for i, (document, metadata) in enumerate(
        zip(documents, metadatas), start=1
    ):
        print(f"{i}. {metadata['source']}")


# ============================================================
# 3. RESUMO DA AVALIAÇÃO
# ============================================================

total = len(results_summary)

hits = sum(
    result["found"]
    for result in results_summary
)

accuracy = hits / total if total else 0

print("\n" + "=" * 70)
print("RESUMO DA AVALIAÇÃO DO RETRIEVER")
print("=" * 70)

print(f"Total de perguntas: {total}")
print(f"Documentos encontrados: {hits}")
print(f"Documentos não encontrados: {total - hits}")
print(f"Taxa de recuperação: {accuracy:.2%}")
