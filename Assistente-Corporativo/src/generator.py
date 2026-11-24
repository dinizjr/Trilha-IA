
import os

from dotenv import load_dotenv
from google import genai



# ============================================================
# 1. CONFIGURAÇÃO DO GEMINI
# ============================================================

# Carrega as variáveis do arquivo .env.
load_dotenv()

# Recupera a chave da API.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "A chave GEMINI_API_KEY não foi encontrada no arquivo .env."
    )

# Inicializa o cliente do Gemini.
client = genai.Client(
    api_key=GEMINI_API_KEY
)

# Modelo utilizado para geração.
MODEL_NAME = "gemini-3.5-flash-lite"


# ============================================================
# 2. CONSTRUÇÃO DO CONTEXTO
# ============================================================

def build_context(documents):

    context = []

    for i, item in enumerate(documents, start=1):

        metadata = item["metadata"]

        source = metadata.get("source", "Fonte não identificada")
        title = metadata.get("title", "Título não identificado")

        document = item["document"]

        context.append(
            f"""
            Documento {i}
            Fonte: {source}
            Título: {title}

            Conteúdo:
            {document}
            """
        )

    return "\n\n".join(context)


# ============================================================
# 3. GERAÇÃO DA RESPOSTA
# ============================================================

def generate_answer(query, documents):

    # Verifica se existem documentos recuperados.
    if not documents:
        return (
            "Não encontrei informações suficientes "
            "na documentação disponibilizada para responder "
            "a essa pergunta."
        )

    # Constrói o contexto com os documentos recuperados.
    context = build_context(documents)

    # Prompt que orienta o comportamento do modelo.
    prompt = f"""
    Você é um assistente corporativo especializado
    na política de viagens e reembolsos da empresa.

    Sua tarefa é responder às perguntas dos colaboradores
    utilizando exclusivamente as informações do contexto fornecido.

    REGRAS:

    1. Utilize somente as informações presentes no contexto.
    2. Não invente valores, prazos ou procedimentos.
    3. Não utilize conhecimentos externos.
    4. Se a informação não estiver disponível no contexto,
       informe que não encontrou essa informação na documentação.
    5. Responda em português brasileiro.
    6. Seja claro, objetivo e coerente.
    7. Quando possível, identifique a fonte da informação.

    CONTEXTO:
    {context}

    PERGUNTA:
    {query}

    RESPOSTA:
    """

    # Envia a pergunta e o contexto ao Gemini.
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        return "Não foi possível gerar uma resposta."

    return response.text


# ============================================================
# 4. TESTE DO GENERATOR
# ============================================================

if __name__ == "__main__":

    pergunta = (
        "Posso comprar uma passagem aérea em classe executiva "
        "se o voo for muito longo?"
    )

    print("\nGerando resposta...\n")

    # Aqui utilizaremos os documentos do Retriever + Reranker.
    from src.retriever import search_and_rerank

    documentos = search_and_rerank(
        query=pergunta,
        retriever_top_k=10,
        reranker_top_k=3
    )

    print("\nDOCUMENTOS RECUPERADOS:")

    for i, documento in enumerate(documentos, start=1):
        print(f"\nDocumento {i}")
        print(f"Fonte: {documento['metadata']['source']}")
        print(f"Conteúdo: {documento['document']}")
        print(f"Pontuação: {documento['rerank_score']}")

    resposta = generate_answer(
        query=pergunta,
        documents=documentos
    )

    print("PERGUNTA:")
    print(pergunta)

    print("\nRESPOSTA:")
    print(resposta)
