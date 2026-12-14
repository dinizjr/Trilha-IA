"""Teste isolado da geração de consultas alternativas com Gemini.

Execução:
    python -m tests.test_11_multi_query_generator

Este teste NÃO importa nem executa Retriever ou Reranker.
"""

import json
from src.generator import generate_multi_queries


# Casos com diferentes intenções do domínio corporativo.
TEST_QUERIES = [
    "Quais cuidados devo ter com as despesas da viagem?",
    "Como funciona a aprovação de uma viagem emergencial?",
    "Qual é o prazo para apresentar os comprovantes e receber o reembolso?",
]


def run_test():
    """Executa a expansão e valida a estrutura das respostas."""
    print("\n" + "=" * 78)
    print("TESTE 11 — GERAÇÃO ISOLADA DE MULTI-QUERY")
    print("=" * 78)
    print("Escopo: somente Gemini + generate_multi_queries().")
    print("Retriever: não executado | Reranker: não executado")

    results = []
    for test_number, original_query in enumerate(TEST_QUERIES, start=1):
        print("\n" + "-" * 78)
        print(f"CASO {test_number}")
        print(f"Pergunta original: {original_query}")

        result = generate_multi_queries(query=original_query, num_queries=3)
        generated_queries = result["queries"]
        metrics = result["metrics"]

        print("\nConsultas alternativas:")
        if generated_queries:
            for position, generated_query in enumerate(generated_queries, start=1):
                print(f"{position}. {generated_query}")
        else:
            print("Nenhuma consulta alternativa válida. Usar a pergunta original.")

        # Validações automáticas: tipo, limite, estágio e status.
        assert isinstance(generated_queries, list)
        assert len(generated_queries) <= 3
        assert metrics["stage_name"] == "multi_query"
        assert metrics["status"] in {"success", "fallback"}

        # Não aceitar consulta vazia, duplicada ou igual à pergunta original.
        normalized_original = " ".join(original_query.casefold().split())
        normalized_generated = [
            " ".join(item.casefold().split()) for item in generated_queries
        ]
        assert all(normalized_generated)
        assert normalized_original not in normalized_generated
        assert len(normalized_generated) == len(set(normalized_generated))

        print("\nMétricas:")
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
        results.append({
            "test_number": test_number,
            "generated_count": len(generated_queries),
            "status": metrics["status"],
            "duration_ms": metrics["duration_ms"],
            "input_tokens": metrics["input_tokens"],
            "output_tokens": metrics["output_tokens"],
        })

    print("\n" + "=" * 78)
    print("RESUMO DO TESTE")
    print("=" * 78)
    for item in results:
        print(
            f"Caso {item['test_number']}: {item['generated_count']} consultas | "
            f"status={item['status']} | tempo={item['duration_ms']} ms | "
            f"tokens entrada/saída={item['input_tokens']}/{item['output_tokens']}"
        )

    print("\nAvalie também a qualidade semântica:")
    print("- As consultas representam aspectos úteis da pergunta?")
    print("- A intenção original foi preservada?")
    print("- Foram introduzidas premissas ou detalhes inexistentes?")
    print("- As consultas são realmente diferentes entre si?")


if __name__ == "__main__":
    run_test()
