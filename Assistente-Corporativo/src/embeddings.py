"""Carregamento do modelo E5 e geração de embeddings para consultas e documentos."""

# Importa o recurso de medição de tempo da biblioteca padrão.
# Ele será utilizado apenas para registrar a duração das operações, sem alterar
# o resultado ou o comportamento da geração dos embeddings.
import time

# Importa a classe responsável por carregar modelos de embeddings.
from sentence_transformers import SentenceTransformer

# Importa o modelo de embeddings definido nas configurações do projeto.
from src.config import EMBEDDING_MODEL


# ============================================================
# 1. CARREGAMENTO DO MODELO DE EMBEDDINGS
# ============================================================

# Registra o instante inicial para medir quanto tempo o modelo demora para carregar.
_inicio = time.perf_counter()

# Carrega o modelo pré-treinado responsável por transformar textos
# em representações vetoriais (embeddings).
# O modelo é carregado uma única vez, evitando recarregamentos
# desnecessários a cada chamada da função.
model = SentenceTransformer(EMBEDDING_MODEL)

# Exibe no terminal o tempo de carregamento inicial do E5.
# Essa medição acontece na importação do módulo e, por isso, normalmente
# aparece apenas na primeira execução do processo Python.
print(f"[TEMPO] Carregamento do modelo E5: {time.perf_counter() - _inicio:.2f} s")


# ============================================================
# 2. GERAÇÃO DOS EMBEDDINGS
# ============================================================

# GERAÇÃO DE EMBEDDINGS
# Recebe uma lista de textos e transforma cada item em um vetor numérico.
# O Retriever reutiliza esta função para perguntas; o Ingest utiliza a mesma
# implementação para documentos, mantendo o espaço vetorial consistente.
def generate_embeddings(texts):
    """
    Transforma uma lista de textos em vetores numéricos.

    Os embeddings representam semanticamente os textos,
    permitindo comparar sua similaridade por meio de operações
    matemáticas. Esses vetores são utilizados pelo Retriever
    na busca semântica dos documentos.
    """

    # Inicia a medição da geração dos embeddings para esta chamada.
    inicio = time.perf_counter()

    # Converte os textos em vetores numéricos utilizando o modelo.
    embeddings = model.encode(
        texts,

        # Normaliza os vetores para facilitar comparações
        # de similaridade utilizando distância e similaridade vetorial.
        normalize_embeddings=True,

        # Exibe o progresso durante a geração dos embeddings.
        show_progress_bar=True
    )

    # Registra quanto tempo a codificação dos textos levou.
    # A quantidade de textos é incluída para facilitar a comparação entre testes.
    print(f"[TEMPO] Geração de embeddings ({len(texts)} texto(s)): {time.perf_counter() - inicio:.2f} s")

    # Converte os vetores para listas Python, facilitando
    # sua utilização e armazenamento no ChromaDB.
    return embeddings.tolist()
