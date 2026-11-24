
# Importa a classe responsável por carregar modelos de embeddings.
from sentence_transformers import SentenceTransformer

# Importa o modelo de embeddings definido nas configurações do projeto.
from src.config import EMBEDDING_MODEL


# ============================================================
# 1. CARREGAMENTO DO MODELO DE EMBEDDINGS
# ============================================================

# Carrega o modelo pré-treinado responsável por transformar textos
# em representações vetoriais (embeddings).
# O modelo é carregado uma única vez, evitando recarregamentos
# desnecessários a cada chamada da função.
model = SentenceTransformer(EMBEDDING_MODEL)


# ============================================================
# 2. GERAÇÃO DOS EMBEDDINGS
# ============================================================

def generate_embeddings(texts):
    """
    Transforma uma lista de textos em vetores numéricos.

    Os embeddings representam semanticamente os textos,
    permitindo comparar sua similaridade por meio de operações
    matemáticas. Esses vetores são utilizados pelo Retriever
    na busca semântica dos documentos.
    """

    # Converte os textos em vetores numéricos utilizando o modelo.
    embeddings = model.encode(
        texts,

        # Normaliza os vetores para facilitar comparações
        # de similaridade utilizando distância e similaridade vetorial.
        normalize_embeddings=True,

        # Exibe o progresso durante a geração dos embeddings.
        show_progress_bar=True
    )

    # Converte os vetores para listas Python, facilitando
    # sua utilização e armazenamento no ChromaDB.
    return embeddings.tolist()
