
from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL


# Carrega o modelo de embeddings
model = SentenceTransformer(EMBEDDING_MODEL)


def generate_embeddings(texts):
    """
    Transforma uma lista de textos em vetores numéricos.
    """

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings.tolist()
