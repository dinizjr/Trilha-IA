
from sentence_transformers import CrossEncoder

from src.config import RERANKER_MODEL


# ============================================================
# 1. CARREGAMENTO DO MODELO
# ============================================================

# Carrega o modelo Cross-Encoder responsável pelo reranking.
model = CrossEncoder(RERANKER_MODEL)


# ============================================================
# 2. REORDENAÇÃO DOS DOCUMENTOS
# ============================================================


def rerank_documents(query, documents, top_k=None):

    # Combina a pergunta com cada documento.
    pairs = [
        [query, document]
        for document in documents
    ]

    # Calcula a relevância de cada documento.
    scores = model.predict(
        pairs,
        show_progress_bar=True
    )

    # Associa documento, pontuação e índice original.
    ranked_documents = [
        (i, document, float(score))
        for i, (document, score) in enumerate(
            zip(documents, scores)
        )
    ]

    # Ordena da maior para a menor pontuação.
    ranked_documents.sort(
        key=lambda item: item[2],
        reverse=True
    )

    # Limita a quantidade de documentos.
    if top_k is not None:
        ranked_documents = ranked_documents[:top_k]

    return [
        {
            "index": index,
            "document": document,
            "score": score
        }
        for index, document, score in ranked_documents
    ]
