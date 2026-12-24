
"""Configurações centralizadas de caminhos, modelos e parâmetros do RAG."""

from pathlib import Path

# ============================================================
# CAMINHOS E DIRETÓRIOS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
CHUNKS_DIR = BASE_DIR / "chunks"
DATABASE_DIR = BASE_DIR / "database" / "chroma_db"

# ============================================================
# CONFIGURAÇÕES DO CHROMADB
# ============================================================

COLLECTION_NAME = "assistente_corporativo"
CHROMA_DISTANCE_METRIC = "cosine"

# ============================================================
# MODELOS DE IA
# ============================================================

EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
GEMINI_MODEL = "gemini-3.5-flash-lite"

# ============================================================
# PARÂMETROS DO PIPELINE RAG
# ============================================================
# Quantidade de consultas alternativas geradas pelo MultiQuery.
MULTI_QUERY_COUNT = 3
# Quantidade de documentos recuperados pelo Retriever.
RETRIEVER_TOP_K = 10
# Quantidade de documentos reranqueados pelo Reranker.
RERANKER_TOP_K = 5
# Limite de diferença mínima de pontuação para considerar um documento relevante.
RERANKER_THRESHOLD = 0.10
