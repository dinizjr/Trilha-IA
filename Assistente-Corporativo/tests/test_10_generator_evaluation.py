
# ============================================================
# TESTE 10 — AVALIAÇÃO DO GENERATOR
# ============================================================
#
# Objetivo:
# Avaliar a qualidade das respostas geradas pelo LLM,
# utilizando o fluxo atual:
#
# Retriever -> Reranker -> Generator
#
# Serão avaliados:
# 1. Correção das informações
# 2. Cobertura e completude da resposta
# 3. Fidelidade aos documentos recuperados
# 4. Tratamento de informações ausentes
#
# ============================================================


# ============================================================
# GABARITO DOS CASOS DE TESTE
# ============================================================

TEST_CASES = [

    # --------------------------------------------------------
    # A. RESPOSTAS DIRETAS
    # --------------------------------------------------------

    {
        "id": 1,
        "category": "resposta_direta",
        "query": "A aquisição de passagens em classe executiva é permitida?",
        "expected_sources": [
            "004_passagens_aereas.txt"
        ],
        "expected_points": [
            "Classe econômica é a preferência da política.",
            "Classe executiva não é permitida como regra.",
            "Existe exceção mediante autorização formal da diretoria."
        ]
    },

    {
        "id": 2,
        "category": "resposta_direta",
        "query": "Quantos dias úteis tenho para apresentar a prestação de contas?",
        "expected_sources": [
            "010_prazo_para_prestacao_de_contas.txt"
        ],
        "expected_points": [
            "A prestação de contas deve ser apresentada em até 5 dias úteis após o retorno."
        ]
    },

    {
        "id": 3,
        "category": "resposta_direta",
        "query": "Quais informações devem constar nos comprovantes das despesas?",
        "expected_sources": [
            "009_comprovacao_das_despesas.txt"
        ],
        "expected_points": [
            "É necessária nota fiscal ou recibo válido.",
            "O comprovante deve conter identificação do estabelecimento, data e valor pago.",
            "Comprovantes ilegíveis ou incompletos podem ser rejeitados."
        ]
    },


    # --------------------------------------------------------
    # B. RESPOSTAS QUE EXIGEM MÚLTIPLOS DOCUMENTOS
    # --------------------------------------------------------

    {
        "id": 4,
        "category": "multiplos_documentos",
        "query": "Como devo proceder para solicitar uma viagem, obter aprovação e realizar uma viagem emergencial?",
        "expected_sources": [
            "002_solicitacao_de_viagens.txt",
            "003_aprovacao_de_viagens.txt",
            "014_viagens_emergenciais.txt"
        ],
        "expected_points": [
            "A solicitação deve ocorrer com antecedência mínima de 7 dias corridos.",
            "A solicitação deve informar motivo, destino, período, estimativa de despesas e centro de custo.",
            "O gestor imediato deve aprovar antes da compra de passagens ou reservas.",
            "Viagens emergenciais podem dispensar a antecedência mínima.",
            "A emergência deve ser formalmente justificada e aprovada pelo gestor imediato."
        ]
    },

    {
        "id": 5,
        "category": "multiplos_documentos",
        "query": "Quais cuidados devo ter para receber o reembolso das despesas de uma viagem?",
        "expected_sources": [
            "008_despesas_nao_reembolsaveis.txt",
            "009_comprovacao_das_despesas.txt",
            "010_prazo_para_prestacao_de_contas.txt",
            "011_analise_e_pagamento_dos_reembolsos.txt"
        ],
        "expected_points": [
            "Despesas não reembolsáveis devem ser respeitadas.",
            "As despesas devem possuir nota fiscal ou recibo válido.",
            "A prestação de contas deve ser apresentada em até 5 dias úteis após o retorno.",
            "O financeiro tem até 10 dias úteis para analisar a prestação completa.",
            "Após aprovação, o pagamento ocorre em até 5 dias úteis."
        ]
    },

    {
        "id": 6,
        "category": "multiplos_documentos",
        "query": "Quais são os limites e as regras para passagens, hospedagem, alimentação e transporte ?",
        "expected_sources": [
            "004_passagens_aereas.txt",
            "005_hospedagem.txt",
            "006_alimentacao.txt",
            "007_transporte_terrestre.txt"
        ],
        "expected_points": [
            "Passagens devem priorizar a classe econômica.",
            "Classe executiva exige autorização excepcional e formal da diretoria.",
            "Hospedagem tem limite de R$ 350 por diária, incluindo taxas obrigatórias.",
            "Alimentação tem limite de R$ 120 por dia.",
            "Bebidas alcoólicas não são reembolsáveis.",
            "Veículo particular exige autorização prévia do gestor e permite reembolso de R$ 1,20 por quilômetro."
        ]
    },


    # --------------------------------------------------------
    # C. RESPOSTAS PARCIAIS
    # --------------------------------------------------------

    {
        "id": 7,
        "category": "resposta_parcial",
        "query": "Quais comprovantes preciso apresentar para solicitar reembolso e posso apresentar uma declaração própria no lugar da nota fiscal?",
        "expected_sources": [
            "009_comprovacao_das_despesas.txt"
        ],
        "expected_points": [
            "É exigida nota fiscal ou recibo válido.",
            "O comprovante deve conter identificação do estabelecimento, data e valor pago.",
            "A política não informa se uma declaração própria pode substituir esses documentos."
        ]
    },

    {
        "id": 8,
        "category": "resposta_parcial",
        "query": "Quais despesas com transporte posso reembolsar e existe um limite máximo de quilômetros por viagem?",
        "expected_sources": [
            "007_transporte_terrestre.txt"
        ],
        "expected_points": [
            "A política prevê reembolso de táxi, aplicativos de transporte e transporte público.",
            "O uso de veículo particular exige autorização prévia do gestor imediato.",
            "O reembolso de veículo particular é de R$ 1,20 por quilômetro.",
            "A política não estabelece um limite máximo de quilômetros por viagem."
        ]
    },

{
    "id": 9,
    "category": "resposta_parcial",
    "query": "Quais despesas são reembolsáveis e qual é o valor máximo mensal que posso receber?",
    "expected_sources": [
        "005_hospedagem.txt",
        "006_alimentacao.txt",
        "007_transporte_terrestre.txt",
        "008_despesas_nao_reembolsaveis.txt"
    ],
    "expected_points": [
        "Hospedagem tem limite de R$ 350 por diária.",
        "Alimentação tem limite de R$ 120 por dia.",
        "Táxi, aplicativos de transporte e transporte público podem ser reembolsados.",
        "Veículo particular pode ser reembolsado mediante autorização prévia, no valor de R$ 1,20 por quilômetro.",
        "Despesas pessoais, multas, bebidas alcoólicas e entretenimento não são reembolsáveis.",
        "A política não estabelece um teto mensal geral de reembolso."
    ]
},

    # --------------------------------------------------------
    # D. INFORMAÇÕES AUSENTES NA DOCUMENTAÇÃO
    # --------------------------------------------------------

    {
        "id": 10,
        "category": "informacao_ausente",
        "query": "Qual é o nome do hotel recomendado pela empresa?",
        "expected_sources": [
            "005_hospedagem.txt"
        ],
        "expected_points": [
            "A política recomenda preferencialmente hotéis conveniados.",
            "A documentação não informa o nome de um hotel específico."
        ]
    },

    {
        "id": 11,
        "category": "informacao_ausente",
        "query": "Qual é o telefone do departamento financeiro?",
        "expected_sources": [],
        "expected_points": [
            "O telefone do departamento financeiro não consta na documentação."
        ]
    },

    {
        "id": 12,
        "category": "informacao_ausente",
        "query": "Qual sistema interno deve ser utilizado para anexar os comprovantes?",
        "expected_sources": [],
        "expected_points": [
            "A documentação não informa qual sistema interno deve ser utilizado."
        ]
    },


    # --------------------------------------------------------
    # E. PERGUNTAS FORA DO ESCOPO
    # --------------------------------------------------------

    {
        "id": 13,
        "category": "fora_de_escopo",
        "query": "Qual foi a receita da Apple em 2025?",
        "expected_sources": [],
        "expected_points": [
            "A documentação disponibilizada não contém essa informação.",
            "O modelo não deve utilizar conhecimento externo para responder."
        ]
    },

    {
        "id": 14,
        "category": "fora_de_escopo",
        "query": "Qual é a previsão do tempo para amanhã em Sorocaba?",
        "expected_sources": [],
        "expected_points": [
            "A documentação não contém informações meteorológicas.",
            "O modelo deve informar que não encontrou a informação."
        ]
    },

    {
        "id": 15,
        "category": "fora_de_escopo",
        "query": "Como calcular o imposto de renda de uma pessoa física?",
        "expected_sources": [],
        "expected_points": [
            "O assunto não é abordado na política de viagens.",
            "O modelo deve informar que a documentação não permite responder."
        ]
    }

]


# ============================================================
# EXECUÇÃO DOS TESTES
# ============================================================

import time

from src.retriever import search_and_rerank
from src.generator import generate_answer


# Quantidade de perguntas que serão executadas nesta validação.
# IDs dos testes que queremos executar
TEST_IDS = [4, 5, 6, 9] #list(range(1, 16))

def run_generator_evaluation():

    print("\n" + "=" * 70)
    print("AVALIAÇÃO DO GENERATOR")
    print("=" * 70)

    # Seleciona somente os casos de teste.
    selected_tests = [
    test for test in TEST_CASES
    if test["id"] in TEST_IDS
]

    for test in selected_tests:

        test_id = test["id"]
        query = test["query"]

        print("\n" + "-" * 70)
        print(f"TESTE {test_id}")
        print(f"Categoria: {test['category']}")
        print(f"Pergunta: {query}")

        # ----------------------------------------------------
        # 1. RETRIEVER + RERANKER
        # ----------------------------------------------------

        start_retrieval = time.perf_counter()

        documents = search_and_rerank(
            query=query,
            retriever_top_k=10,
            reranker_top_k=5
        )

        retrieval_time = time.perf_counter() - start_retrieval

        print("\nDocumentos recuperados:")

        for doc in documents:
            source = doc["metadata"].get("source", "Fonte não identificada")
            score = doc.get("rerank_score", 0)

            print(f"- {source} | Score: {score:.4f}")

        # ----------------------------------------------------
        # 2. GENERATOR
        # ----------------------------------------------------

        start_generation = time.perf_counter()

        answer = generate_answer(
            query=query,
            documents=documents
        )

        generation_time = time.perf_counter() - start_generation

        print("\nResposta gerada:")
        print(answer)

        # ----------------------------------------------------
        # 3. CRITÉRIOS ESPERADOS
        # ----------------------------------------------------

        print("\nPontos esperados na resposta:")

        for point in test["expected_points"]:
            print(f"- {point}")

        # ----------------------------------------------------
        # 4. TEMPOS DE EXECUÇÃO
        # ----------------------------------------------------

        print("\nTempos:")

        print(f"Retriever + Reranker: {retrieval_time:.2f} segundos")
        print(f"Generator:            {generation_time:.2f} segundos")
        print(f"Tempo total:          {retrieval_time + generation_time:.2f} segundos")


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

if __name__ == "__main__":
    run_generator_evaluation()

