"""Preparação do contexto, geração de consultas e respostas com o modelo Gemini."""

# Importa recursos da biblioteca padrão para variáveis de ambiente e medição de tempo.
import os
import time
import json

# Carrega as variáveis de ambiente e o SDK oficial do Gemini.
from dotenv import load_dotenv
from google import genai

# Importa a função que monta o prompt centralizado do projeto.
from src.prompts import build_prompt


# ============================================================
# 1. CONFIGURAÇÃO DO GEMINI
# ============================================================

load_dotenv()


def _get_gemini_api_key():
    """Recupera a chave do Gemini pelo ambiente local ou Secrets do Streamlit."""
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key

    try:
        import streamlit as st
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        api_key = None

    if not api_key:
        raise ValueError(
            "A chave GEMINI_API_KEY não foi encontrada. "
            "Configure-a no arquivo .env ou nos Secrets do Streamlit."
        )
    return api_key


GEMINI_API_KEY = _get_gemini_api_key()
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-3.5-flash-lite"


# ============================================================
# 2. GERAÇÃO DE CONSULTAS ALTERNATIVAS (MULTI-QUERY)
# ============================================================

def generate_multi_queries(query, num_queries=3):
    """Gera reformulações semânticas sem executar Retriever ou Reranker.

    Retorna um dicionário com as consultas e métricas técnicas da chamada.
    Em caso de falha, retorna queries=[] e status='fallback'; assim, o
    chamador pode continuar usando apenas a pergunta original.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("A pergunta original deve ser um texto não vazio.")
    if not isinstance(num_queries, int) or num_queries < 1:
        raise ValueError("num_queries deve ser um número inteiro maior que zero.")

    prompt = f"""
Você é um componente de expansão de consultas para um sistema corporativo RAG.
Crie {num_queries} reformulações diferentes da pergunta original para ampliar
as possibilidades de recuperação de documentos relevantes.

Regras obrigatórias:
1. Preserve a intenção e o escopo da pergunta original.
2. Não responda à pergunta.
3. Não invente nomes, datas, valores, regras ou condições.
4. Não acrescente assuntos que não foram solicitados.
5. Use termos alternativos que possam aparecer em documentos corporativos.
6. Cada consulta deve ser clara, autônoma e semanticamente útil.
7. Evite consultas repetidas ou diferenças meramente cosméticas.
8. Retorne somente JSON válido, sem Markdown ou explicações, neste formato:
{{"queries": ["consulta 1", "consulta 2", "consulta 3"]}}

Pergunta original:
{query}
"""

    inicio = time.perf_counter()
    try:
        # Reutiliza o cliente e o modelo já configurados para o Generator.
        # Esta chamada é isolada e não altera generate_answer().
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        duration_ms = round((time.perf_counter() - inicio) * 1000)

        # A API pode não disponibilizar metadados de uso em todas as respostas.
        usage = getattr(response, "usage_metadata", None)
        input_tokens = getattr(usage, "prompt_token_count", 0) or 0
        output_tokens = getattr(usage, "candidates_token_count", 0) or 0

        response_text = getattr(response, "text", None)
        if not response_text:
            raise ValueError("O Gemini retornou uma resposta vazia.")

        parsed = json.loads(response_text)
        if isinstance(parsed, dict):
            raw_queries = parsed.get("queries", [])
        elif isinstance(parsed, list):
            raw_queries = parsed
        else:
            raise ValueError("Formato JSON inesperado na resposta do Gemini.")

        if not isinstance(raw_queries, list):
            raise ValueError("O campo 'queries' não contém uma lista.")

        # Remove valores inválidos, vazios, duplicados e a própria pergunta.
        original_normalized = " ".join(query.casefold().split())
        seen = {original_normalized}
        unique_queries = []
        for item in raw_queries:
            if not isinstance(item, str):
                continue
            cleaned = " ".join(item.strip().split())
            normalized = cleaned.casefold()
            if not cleaned or normalized in seen:
                continue
            seen.add(normalized)
            unique_queries.append(cleaned)
            if len(unique_queries) >= num_queries:
                break

        if not unique_queries:
            raise ValueError("Nenhuma consulta alternativa válida foi gerada.")

        metrics = {
            "stage_name": "multi_query",
            "duration_ms": duration_ms,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "model_name": MODEL_NAME,
            "generated_query_count": len(unique_queries),
            "status": "success",
        }
        print(
            f"[MULTI-QUERY] {len(unique_queries)} consultas alternativas "
            f"geradas em {duration_ms / 1000:.2f} s."
        )
        return {"queries": unique_queries, "metrics": metrics}

    except Exception as erro:
        # A expansão é complementar: falhas não devem impedir a busca padrão.
        duration_ms = round((time.perf_counter() - inicio) * 1000)
        print(
            "[MULTI-QUERY][AVISO] Falha ao gerar consultas alternativas. "
            f"A busca poderá continuar com a pergunta original. Detalhe: {erro}"
        )
        return {
            "queries": [],
            "metrics": {
                "stage_name": "multi_query",
                "duration_ms": duration_ms,
                "input_tokens": 0,
                "output_tokens": 0,
                "model_name": MODEL_NAME,
                "generated_query_count": 0,
                "status": "fallback",
                "error": str(erro),
            },
        }


# ============================================================
# 3. CONSTRUÇÃO DO CONTEXTO
# ============================================================

def build_context(documents):
    """Converte documentos selecionados pelo Reranker em contexto textual."""
    context = []
    for i, item in enumerate(documents, start=1):
        metadata = item["metadata"]
        source = metadata.get("source", "Fonte não identificada")
        title = metadata.get("title", "Título não identificado")
        document = item["document"]
        context.append(f"""
Documento {i}
Fonte: {source}
Título: {title}

Conteúdo:
{document}
""")
    return "\n\n".join(context)


# ============================================================
# 4. GERAÇÃO DA RESPOSTA
# ============================================================

def generate_answer(query, documents):
    """Gera a resposta final. Mantida funcionalmente igual à versão original."""
    if not documents:
        return ("Não encontrei informações suficientes "
                "na documentação disponibilizada para responder "
                "a essa pergunta.")

    context = build_context(documents)
    prompt = build_prompt(query=query, context=context)

    inicio = time.perf_counter()
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    duration_ms = round((time.perf_counter() - inicio) * 1000)
    print(f"[TEMPO] Resposta da API Gemini: {duration_ms / 1000:.2f} s")

    usage = response.usage_metadata
    input_tokens = usage.prompt_token_count if usage else 0
    output_tokens = usage.candidates_token_count if usage else 0
    total_tokens = usage.total_token_count if usage else 0

    generation_metrics = {
        "stage_name": "gemini",
        "duration_ms": duration_ms,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "model_name": MODEL_NAME,
        "status": "success",
    }

    print("\nConsumo de tokens:")
    print(f"Tokens de entrada: {input_tokens}")
    print(f"Tokens de saída:   {output_tokens}")
    print(f"Total de tokens:   {total_tokens}")

    if not response.text:
        return {
            "answer": "Não foi possível gerar uma resposta.",
            "sources": [],
            "metrics": generation_metrics
        }

    try:
        resultado = json.loads(response.text)
        answer = resultado.get("answer", "").strip()
        sources = resultado.get("sources", [])
        fontes_disponiveis = {
            item["metadata"].get("source")
            for item in documents
            if item.get("metadata", {}).get("source")
        }
        sources_validated = [
            source for source in sources
            if isinstance(source, str) and source in fontes_disponiveis
        ]
        if not answer:
            raise ValueError("O JSON retornado não contém o campo 'answer'.")
        return {
            "answer": answer,
            "sources": list(dict.fromkeys(sources_validated)),
            "metrics": generation_metrics
        }
    except (json.JSONDecodeError, AttributeError, TypeError, ValueError) as erro:
        print(f"[AVISO] Não foi possível interpretar as fontes retornadas pelo Gemini: {erro}")
        return {
            "answer": response.text,
            "sources": [],
            "metrics": generation_metrics
        }


# ============================================================
# 5. TESTE MANUAL DO GENERATOR
# ============================================================

if __name__ == "__main__":
    # Teste rápido e isolado: não chama Retriever nem Reranker.
    pergunta = "Quais cuidados devo ter com as despesas da viagem?"
    print("\nGerando consultas alternativas...\n")
    resultado = generate_multi_queries(pergunta, num_queries=3)
    print("PERGUNTA ORIGINAL:")
    print(pergunta)
    print("\nCONSULTAS GERADAS:")
    for numero, consulta in enumerate(resultado["queries"], start=1):
        print(f"{numero}. {consulta}")
    print("\nMÉTRICAS:")
    print(resultado["metrics"])
