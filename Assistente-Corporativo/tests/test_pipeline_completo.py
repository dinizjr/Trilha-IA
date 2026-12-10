
"""
Teste integrado do pipeline RAG.

Executa o LangGraph diretamente, sem iniciar a interface Streamlit.
Salva os resultados em TXT para facilitar a análise posterior.
"""

import time
from pathlib import Path
from datetime import datetime

from src.graph import app


# ============================================================
# 1. CONFIGURAÇÃO DO TESTE
# ============================================================

# Pergunta contextual para validar recuperação e geração.
PERGUNTA = (
    "Quais são os principais objetivos do Assistente Corporativo?"
)

# Diretório onde os resultados dos testes serão armazenados.
DIRETORIO_RESULTADOS = Path(__file__).parent / "resultados"
DIRETORIO_RESULTADOS.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. EXECUÇÃO DO PIPELINE
# ============================================================

def executar_teste():

    print("\nIniciando teste integrado do RAG...")

    inicio_total = time.perf_counter()

    # Executa o grafo completo, incluindo Retrieve, Rerank,
    # roteamento condicional e, quando permitido, Gemini.
    resultado = app.invoke({
        "query": PERGUNTA,
        "stage_metrics": [],
    })

    tempo_total = time.perf_counter() - inicio_total

    # ========================================================
    # 3. MONTAGEM DO RELATÓRIO
    # ========================================================

    linhas = []

    linhas.append("RELATÓRIO DO TESTE INTEGRADO DO RAG")
    linhas.append("=" * 65)
    linhas.append(f"Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    linhas.append(f"Pergunta: {PERGUNTA}")
    linhas.append(f"Tempo total: {tempo_total:.2f} segundos")

    # --------------------------------------------------------
    # Documentos recuperados pelo Retriever
    # --------------------------------------------------------

    linhas.append("\n\n1. DOCUMENTOS RECUPERADOS PELO RETRIEVER")
    linhas.append("-" * 65)

    recuperados = resultado.get("retrieved_documents", [])

    for posicao, item in enumerate(recuperados, start=1):
        linhas.append(
            f"{posicao}. {item['metadata'].get('source', 'Fonte não identificada')}"
        )
        linhas.append(
            f"   Distância: {item.get('retriever_distance', 0):.4f}"
        )

    # --------------------------------------------------------
    # Documentos selecionados pelo Reranker
    # --------------------------------------------------------

    linhas.append("\n\n2. DOCUMENTOS SELECIONADOS PELO RERANKER")
    linhas.append("-" * 65)

    selecionados = resultado.get("documents", [])

    for posicao, item in enumerate(selecionados, start=1):
        linhas.append(
            f"{posicao}. {item['metadata'].get('source', 'Fonte não identificada')}"
        )
        linhas.append(
            f"   Score: {item.get('rerank_score', 0):.4f}"
        )

    # --------------------------------------------------------
    # Resposta do Gemini
    # --------------------------------------------------------

    linhas.append("\n\n3. RESPOSTA FINAL")
    linhas.append("-" * 65)
    linhas.append(resultado.get("answer", "Nenhuma resposta retornada."))

    # --------------------------------------------------------
    # Documentos efetivamente utilizados pelo Gemini
    # --------------------------------------------------------

    linhas.append("\n\n4. FONTES DECLARADAS PELO GEMINI")
    linhas.append("-" * 65)

    utilizados = resultado.get("used_documents", [])

    if utilizados:
        for posicao, item in enumerate(utilizados, start=1):
            linhas.append(
                f"{posicao}. {item['metadata'].get('source', 'Fonte não identificada')}"
            )
    else:
        linhas.append("Nenhuma fonte declarada pelo Gemini.")

    # --------------------------------------------------------
    # Métricas por etapa
    # --------------------------------------------------------

    linhas.append("\n\n5. MÉTRICAS DAS ETAPAS")
    linhas.append("-" * 65)

    for metrica in resultado.get("stage_metrics", []):
        linhas.append(
            f"Etapa: {metrica.get('stage_name')}"
        )
        linhas.append(
            f"Tempo: {metrica.get('duration_ms', 0) / 1000:.2f} segundos"
        )
        linhas.append(
            f"Entrada: {metrica.get('input_items', 0)}"
        )
        linhas.append(
            f"Saída: {metrica.get('output_items', 0)}"
        )
        linhas.append(
            f"Status: {metrica.get('status', 'não informado')}"
        )
        linhas.append("-" * 40)

    # ========================================================
    # 4. GRAVAÇÃO DO ARQUIVO
    # ========================================================

    nome_arquivo = (
        f"resultado_rag_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    )

    caminho_arquivo = DIRETORIO_RESULTADOS / nome_arquivo

    caminho_arquivo.write_text(
        "\n".join(linhas),
        encoding="utf-8"
    )

    print("\nTeste concluído.")
    print(f"Tempo total: {tempo_total:.2f} segundos")
    print(f"Documentos recuperados: {len(recuperados)}")
    print(f"Documentos selecionados: {len(selecionados)}")
    print(f"Fontes declaradas pelo Gemini: {len(utilizados)}")
    print(f"\nRelatório salvo em: {caminho_arquivo}")


# ============================================================
# 5. EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    executar_teste()
