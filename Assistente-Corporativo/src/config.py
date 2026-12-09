"""Configurações centralizadas de caminhos, modelos e parâmetros do RAG."""


from pathlib import Path

# CONFIGURAÇÃO CENTRAL DO PROJETO
# Este arquivo concentra caminhos, nomes de coleções e identificadores
# dos modelos. Altere configurações compartilhadas aqui, evitando valores
# duplicados e divergentes nos demais módulos.
# Diretório raiz do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

# Diretório dos documentos
CHUNKS_DIR = BASE_DIR / "chunks"

# Diretório do banco vetorial
DATABASE_DIR = BASE_DIR / "database" / "chroma_db"

# Configurações do ChromaDB
COLLECTION_NAME = "assistente_corporativo"

# Modelo de embeddings
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"

# Modelo de Reranking
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"

# ============================================================
# CONFIGURAÇÕES DO RERANKER
# ============================================================

# Score mínimo de relevância exigido para permitir a geração
# de uma resposta baseada nos documentos recuperados.
RERANKER_THRESHOLD = 0.10
