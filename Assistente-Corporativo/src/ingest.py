
from chromadb import PersistentClient

from src.config import (
    CHUNKS_DIR,
    DATABASE_DIR,
    COLLECTION_NAME
)

from src.embeddings import generate_embeddings


def ingest_documents():

    # ============================================================
    # 1. LOCALIZAÇÃO E VALIDAÇÃO DOS DOCUMENTOS
    # ============================================================

    # Localiza todos os arquivos TXT disponíveis na pasta de documentos.
    # O sorted() mantém uma ordem previsível durante o processamento.
    files = sorted(CHUNKS_DIR.glob("*.txt"))

    # Interrompe a execução caso não existam arquivos para processar.
    if not files:
        print("Nenhum arquivo TXT encontrado na pasta chunks.")
        return

    print(f"Documentos encontrados: {len(files)}")

    # ============================================================
    # 2. LEITURA E PREPARAÇÃO DOS DOCUMENTOS
    # ============================================================

    # Prepara as listas que armazenarão os dados dos documentos.
    # Cada documento terá um conteúdo, um identificador único e metadados.
    documents = []
    ids = []
    metadatas = []

    for file in files:

        # Lê o conteúdo do arquivo utilizando codificação UTF-8.
        # strip() remove espaços e quebras de linha das extremidades.
        content = file.read_text(encoding="utf-8").strip()

        # Ignora arquivos sem conteúdo.
        if not content:
            print(f"Arquivo vazio ignorado: {file.name}")
            continue

        # Armazena o texto do documento.
        documents.append(content)

        # Utiliza o nome do arquivo, sem extensão, como identificador.
        # Isso permite identificar e atualizar cada documento no ChromaDB.
        ids.append(file.stem)

        # Armazena informações adicionais para identificar a origem
        # e o título do documento durante as consultas.
        metadatas.append({
            "source": file.name,
            "title": file.stem
        })

    # Verifica se restou algum documento válido após a leitura.
    if not documents:
        print("Nenhum documento válido para ingestão.")
        return

    # ============================================================
    # 3. GERAÇÃO DOS EMBEDDINGS
    # ============================================================

    # O prefixo "passage:" identifica os textos como conteúdos
    # que serão utilizados para recuperação semântica pelo modelo E5.
    texts_for_embedding = [
        f"passage: {document}" for document in documents
    ]

    # Converte os textos em vetores numéricos utilizando o modelo
    # definido no módulo embeddings.py.
    embeddings = generate_embeddings(texts_for_embedding)

    # ============================================================
    # 4. CONEXÃO COM O BANCO VETORIAL
    # ============================================================

    # Cria a pasta do banco caso ela ainda não exista.
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # PersistentClient permite armazenar os dados localmente,
    # mantendo a persistência entre diferentes execuções do projeto.
    client = PersistentClient(
        path=str(DATABASE_DIR)
    )

    # ============================================================
    # 5. CRIAÇÃO OU RECUPERAÇÃO DA COLEÇÃO
    # ============================================================

    # A coleção funciona como um agrupamento de documentos e vetores.
    # A métrica cosine será utilizada para calcular a similaridade
    # entre os embeddings durante a recuperação.
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    # ============================================================
    # 6. ARMAZENAMENTO DOS DOCUMENTOS E VETORES
    # ============================================================

    # upsert insere novos registros ou atualiza os existentes
    # quando os identificadores já estão presentes na coleção.
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # ============================================================
    # 7. RESULTADO DA INGESTÃO
    # ============================================================

    # Exibe um resumo da operação de ingestão.
    print("\nIngestão concluída!")
    print(f"Documentos processados: {len(documents)}")
    print(f"Vetores gerados: {len(embeddings)}")
    print(f"Dimensões dos vetores: {len(embeddings[0])}")
    print(f"Total na coleção: {collection.count()}")
    print(f"Banco de dados: {DATABASE_DIR}")


# ============================================================
# 8. EXECUÇÃO DO SCRIPT
# ============================================================

# Executa a ingestão somente quando este arquivo é chamado diretamente.
# Isso evita que a função seja executada automaticamente quando
# ingest.py for importado por outro módulo.
if __name__ == "__main__":
    ingest_documents()
