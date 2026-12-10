"""Preparação do contexto e geração de respostas com o modelo Gemini."""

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


# Carrega as variáveis do arquivo .env quando ele existe.
# No Streamlit Community Cloud, a chave será obtida de st.secrets.
load_dotenv()


def _get_gemini_api_key():
    """
    Recupera a chave do Gemini sem armazená-la no código-fonte.

    A variável de ambiente/.env é priorizada para preservar o fluxo local.
    Se não estiver definida, consulta os Secrets do Streamlit Cloud.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key

    try:
        # Importação dentro da função para preservar a compatibilidade
        # com a execução local, mesmo quando st.secrets não está configurado.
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


# Recupera a chave usando a configuração correspondente ao ambiente.
GEMINI_API_KEY = _get_gemini_api_key()

# Inicializa o cliente do Gemini.
client = genai.Client(api_key=GEMINI_API_KEY)

# Modelo utilizado para geração.
MODEL_NAME = "gemini-3.5-flash-lite"

# ============================================================
# 2. CONSTRUÇÃO DO CONTEXTO
# ============================================================

# PREPARAÇÃO DO CONTEXTO DOCUMENTAL
# Converte os documentos selecionados pelo Reranker em um texto organizado
# para ser incluído no prompt enviado ao Gemini.
def build_context(documents):
    # Prepara uma lista de blocos de texto, um para cada documento selecionado.
    context = []

    for i, item in enumerate(documents, start=1):
        metadata = item["metadata"]
        source = metadata.get("source", "Fonte não identificada")
        title = metadata.get("title", "Título não identificado")
        document = item["document"]

        # Inclui identificação, título e conteúdo para que o Gemini
        # consiga distinguir as fontes durante a elaboração da resposta.
        context.append(f"""
Documento {i}
Fonte: {source}
Título: {title}

Conteúdo:
{document}
""")

    # Separa os documentos por duas quebras de linha para facilitar a leitura do contexto.
    return "\n\n".join(context)


# ============================================================
# 3. GERAÇÃO DA RESPOSTA
# ============================================================

# CHAMADA AO MODELO DE LINGUAGEM (GEMINI)
# Recebe a pergunta e os documentos selecionados, monta o prompt e solicita
# a resposta. Esta é a fronteira entre o pipeline de recuperação e o LLM.
def generate_answer(query, documents):
    # Evita chamar a API quando não há documentos selecionados para fundamentar a resposta.
    if not documents:
        return ("Não encontrei informações suficientes "
                "na documentação disponibilizada para responder "
                "a essa pergunta.")

    # Constrói o contexto com os documentos recuperados.
    context = build_context(documents)

    # Monta o prompt utilizando as instruções centralizadas no módulo prompts.py.
    prompt = build_prompt(query=query, context=context)

    # Mede somente o tempo de resposta da API Gemini; o tempo de rede
    # e processamento remoto faz parte dessa medição.
    inicio = time.perf_counter()
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    duration_ms = round((time.perf_counter() - inicio) * 1000)
    print(f"[TEMPO] Resposta da API Gemini: {duration_ms / 1000:.2f} s")

    # Captura a quantidade de tokens utilizados na chamada, quando informada pela API.
    usage = response.usage_metadata
    input_tokens = usage.prompt_token_count if usage else 0
    output_tokens = usage.candidates_token_count if usage else 0
    total_tokens = usage.total_token_count if usage else 0

    # Disponibiliza os dados técnicos da chamada para o LangGraph.
    # Nenhum prompt, resposta ou conteúdo documental é incluído nas métricas.
    generation_metrics = {
        "stage_name": "gemini",
        "duration_ms": duration_ms,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "model_name": MODEL_NAME,
        "status": "success",
    }

    # Exibe o consumo para acompanhar tamanho do contexto e custo potencial da chamada.
    print("\nConsumo de tokens:")
    print(f"Tokens de entrada: {input_tokens}")
    print(f"Tokens de saída:   {output_tokens}")
    print(f"Total de tokens:   {total_tokens}")

    # Trata respostas vazias retornadas pelo serviço.
    if not response.text:
        return {
            "answer": "Não foi possível gerar uma resposta.",
            "sources": [],
            "metrics": generation_metrics
        }

    # Interpreta o JSON solicitado no prompt, que separa o texto da resposta
    # dos nomes dos arquivos que realmente sustentam as informações utilizadas.
    try:
        resultado = json.loads(response.text)
        answer = resultado.get("answer", "").strip()
        sources = resultado.get("sources", [])

        # Aceita somente fontes que existam entre os documentos enviados ao Gemini.
        # Isso impede que um nome de arquivo inventado seja exibido na interface.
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
        # Se o modelo não respeitar o formato estruturado, preserva a resposta
        # textual quando possível, mas não atribui fontes sem validação.
        print(f"[AVISO] Não foi possível interpretar as fontes retornadas pelo Gemini: {erro}")
        return {
            "answer": response.text,
            "sources": [],
            "metrics": generation_metrics
        }


# ============================================================
# 4. TESTE DO GENERATOR
# ============================================================

if __name__ == "__main__":
    # Pergunta de exemplo para executar Retriever, Reranker e Gemini isoladamente.
    pergunta = "Posso comprar uma passagem aérea em classe executiva se o voo for muito longo?"
    print("\nGerando resposta...\n")

    # Aqui utilizaremos os documentos do Retriever + Reranker.
    from src.retriever import search_and_rerank
    documentos = search_and_rerank(pergunta, 10, 3)
    resposta = generate_answer(pergunta, documentos)

    print("PERGUNTA:")
    print(pergunta)
    print("\nRESPOSTA:")
    print(resposta)
