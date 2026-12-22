
"""
Histórico local de conversas do Assistente Corporativo.

Este módulo implementa a mesma interface pública de src/history.py,
mas utiliza SQLite em vez do Supabase.

Objetivos:
- Permitir que avaliadores executem o projeto sem conta Supabase.
- Persistir conversas e mensagens entre execuções do aplicativo.
- Armazenar fontes e métricas técnicas de cada resposta em JSON.
- Manter compatibilidade com a estrutura utilizada pelo app.py.

O banco será criado automaticamente em:
database/local_demo.sqlite3

IMPORTANTE:
Este módulo não altera o pipeline RAG, os embeddings,
o Retriever, o Reranker ou o modelo Gemini.
"""
# annotations: permite usar tipos de dados avançados como list[str] e dict[str, Any] sem precisar importar List ou Dict do módulo typing.
from __future__ import annotations

# json: utilizado para serializar e desserializar métricas técnicas em JSON para armazenamento no SQLite.
import json

# sqlite3: fornece acesso ao banco de dados SQLite local, utilizado para armazenar conversas e mensagens.
import sqlite3

# uuid: utilizado para gerar identificadores únicos para conversas e mensagens.
import uuid

# datetime, timezone: utilizado para gerar timestamps em UTC para registro de criação e atualização de conversas e mensagens.
from datetime import datetime, timezone

# pathlib: utilizado para manipular caminhos de arquivos e diretórios de forma independente do sistema operacional.
from pathlib import Path

# typing: fornece tipos de dados avançados como Any, list e dict para anotações de tipo.
from typing import Any

# zoneinfo: fornece suporte a fusos horários, utilizado para converter timestamps UTC para o horário de Brasília (UTC-3).
from zoneinfo import ZoneInfo

# ---------------------------------------------------------------------
# CAMINHOS E CONFIGURAÇÕES
# ---------------------------------------------------------------------

# Identifica a pasta raiz do projeto.
BASE_DIR = Path(__file__).resolve().parent.parent

# Separa o banco de histórico local do banco vetorial ChromaDB.
DATABASE_DIR = BASE_DIR / "database"

# Arquivo SQLite utilizado exclusivamente pelo modo local_demo.
DATABASE_PATH = DATABASE_DIR / "local_demo.sqlite3"


# ---------------------------------------------------------------------
# FUNÇÕES AUXILIARES
# ---------------------------------------------------------------------

def _now_iso() -> str:
    """
    Retorna a data e hora atual em formato ISO 8601, em UTC.

    Utilizamos UTC para manter consistência entre ambientes
    e evitar problemas de ordenação por fuso horário.
    """
    return datetime.now(timezone.utc).isoformat()


def _get_connection() -> sqlite3.Connection:
    """
    Abre uma conexão SQLite para cada operação.

    Cada chamada utiliza sua própria conexão. Isso evita compartilhar
    uma conexão SQLite entre a thread principal do Streamlit e a
    thread responsável pela execução do RAG em segundo plano.
    """
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30,
    )

    # Permite acessar os registros como dicionários.
    connection.row_factory = sqlite3.Row

    # Ativa chaves estrangeiras.
    connection.execute("PRAGMA foreign_keys = ON")

    # Melhora a convivência entre leituras e gravações concorrentes.
    connection.execute("PRAGMA journal_mode = WAL")

    return connection


def _serialize_json(value: Any) -> str:
    """
    Converte estruturas Python em JSON para armazenamento no SQLite.

    default=str permite armazenar valores especiais que eventualmente
    apareçam nas métricas, como objetos de data ou tipos numéricos.
    """
    return json.dumps(
        value,
        ensure_ascii=False,
        default=str,
    )


def _deserialize_json(value: str | None, default: Any) -> Any:
    """
    Recupera um JSON armazenado no SQLite.

    Caso o conteúdo esteja vazio ou inválido, retorna o valor padrão.
    """
    if not value:
        return default

    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default


# ---------------------------------------------------------------------
# INICIALIZAÇÃO DO BANCO
# ---------------------------------------------------------------------

def initialize_database() -> None:
    """
    Cria as tabelas locais caso ainda não existam.

    Estrutura:
    - conversations: cadastro das conversas.
    - messages: perguntas e respostas, incluindo fontes e métricas.

    O método é idempotente: pode ser executado várias vezes
    sem duplicar ou apagar os dados existentes.
    """
    with _get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources TEXT NOT NULL DEFAULT '[]',
                metrics TEXT NOT NULL DEFAULT '[]',
                execution_id TEXT,
                total_time_ms REAL,
                created_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        # Índices para acelerar a recuperação do histórico.
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversations_updated
            ON conversations(updated_at)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_conversation
            ON messages(conversation_id, created_at)
        """)


# Garante que o banco e as tabelas existam ao importar o módulo.
initialize_database()


# ---------------------------------------------------------------------
# CONVERSAS
# ---------------------------------------------------------------------

def list_conversations() -> list[dict[str, Any]]:
    """
    Lista todas as conversas locais, da mais recente para a mais antiga.

    No modo local_demo existe apenas um usuário lógico:
    local_demo. Não há autenticação ou compartilhamento de dados.
    """
    with _get_connection() as connection:
        rows = connection.execute("""
            SELECT
                id,
                user_id,
                title,
                created_at,
                updated_at
            FROM conversations
            WHERE user_id = ?
            ORDER BY updated_at DESC
        """, ("local_demo",)).fetchall()

    return [dict(row) for row in rows]


def create_conversation(
    title: str | None = None,
) -> dict[str, Any]:
    # Cria uma conversa local; sem título, utiliza data e hora de Brasília.
    conversation_id = str(uuid.uuid4())
    timestamp = _now_iso()

    clean_title = (title or "").strip()
    if not clean_title:
        clean_title = datetime.now(
            ZoneInfo("America/Sao_Paulo")
        ).strftime("Conversa %d/%m/%Y – %H:%M")
    clean_title = clean_title[:200]

    record = {
        "id": conversation_id,
        "user_id": "local_demo",
        "title": clean_title,
        "created_at": timestamp,
        "updated_at": timestamp,
    }

    with _get_connection() as connection:
        connection.execute("""
            INSERT INTO conversations (
                id,
                user_id,
                title,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            record["id"],
            record["user_id"],
            record["title"],
            record["created_at"],
            record["updated_at"],
        ))

    return record


def rename_conversation(
    conversation_id: str,
    title: str,
) -> bool:
    """
    Altera o título de uma conversa local.
    """
    clean_title = (title or "").strip()

    if not clean_title:
        raise ValueError(
            "O título da conversa não pode ficar vazio."
        )

    with _get_connection() as connection:
        cursor = connection.execute("""
            UPDATE conversations
            SET
                title = ?,
                updated_at = ?
            WHERE
                id = ?
                AND user_id = ?
        """, (
            clean_title[:200],
            _now_iso(),
            str(conversation_id),
            "local_demo",
        ))

        if cursor.rowcount == 0:
            raise ValueError("Conversa local não encontrada.")

    return True


# ---------------------------------------------------------------------
# MENSAGENS
# ---------------------------------------------------------------------

def load_messages(
    conversation_id: str,
) -> list[dict[str, Any]]:
    """
    Recupera as mensagens de uma conversa.

    Para respostas do assistente, recupera também:
    - fontes utilizadas;
    - métricas do Retriever;
    - métricas do Reranker;
    - informações de geração;
    - tempo total da execução.

    A estrutura retornada mantém compatibilidade com src/history.py
    e com os componentes de exibição do app.py.
    """
    with _get_connection() as connection:

        # Confirma que a conversa pertence ao ambiente local.
        conversation = connection.execute("""
            SELECT id
            FROM conversations
            WHERE id = ?
              AND user_id = ?
        """, (
            str(conversation_id),
            "local_demo",
        )).fetchone()

        if not conversation:
            raise ValueError("Conversa local não encontrada.")

        rows = connection.execute("""
            SELECT
                id,
                role,
                content,
                sources,
                metrics,
                execution_id,
                total_time_ms,
                created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at, id
        """, (str(conversation_id),)).fetchall()

    messages = []

    for row in rows:
        messages.append({
            "role": row["role"],
            "content": row["content"],
            "sources": _deserialize_json(
                row["sources"],
                [],
            ),
            "metrics": _deserialize_json(
                row["metrics"],
                [],
            ),
            "total_time_ms": row["total_time_ms"],
            "message_id": row["id"],
            "execution_id": row["execution_id"],
            "created_at": row["created_at"],
        })

    return messages


def save_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: list | None = None,
    execution_id: str | None = None,
    metrics: list | None = None,
    total_time_ms: float | None = None,
) -> dict[str, Any]:
    """
    Salva uma pergunta ou resposta no banco local.

    Parâmetros adicionais:
    - metrics: etapas e detalhes técnicos da execução RAG.
    - total_time_ms: tempo total da execução.

    Os parâmetros adicionais permitem persistir as métricas
    necessárias para o painel por resposta, sem depender do Supabase.
    """
    if role not in {"user", "assistant"}:
        raise ValueError("Papel de mensagem inválido.")

    if not isinstance(content, str):
        raise TypeError("O conteúdo da mensagem deve ser texto.")

    message_id = str(uuid.uuid4())
    timestamp = _now_iso()

    record = {
        "id": message_id,
        "conversation_id": str(conversation_id),
        "role": role,
        "content": content,
        "sources": sources or [],
        "metrics": metrics or [],
        "execution_id": str(execution_id) if execution_id else None,
        "total_time_ms": total_time_ms,
        "created_at": timestamp,
    }

    with _get_connection() as connection:

        # Confirma que a conversa existe antes de inserir a mensagem.
        conversation = connection.execute("""
            SELECT id
            FROM conversations
            WHERE id = ?
              AND user_id = ?
        """, (
            str(conversation_id),
            "local_demo",
        )).fetchone()

        if not conversation:
            raise ValueError("Conversa local não encontrada.")

        connection.execute("""
            INSERT INTO messages (
                id,
                conversation_id,
                role,
                content,
                sources,
                metrics,
                execution_id,
                total_time_ms,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record["id"],
            record["conversation_id"],
            record["role"],
            record["content"],
            _serialize_json(record["sources"]),
            _serialize_json(record["metrics"]),
            record["execution_id"],
            record["total_time_ms"],
            record["created_at"],
        ))

        # Atualiza a atividade da conversa para mantê-la no topo
        # da lista de histórico.
        connection.execute("""
            UPDATE conversations
            SET updated_at = ?
            WHERE id = ?
        """, (
            timestamp,
            str(conversation_id),
        ))

    return record
