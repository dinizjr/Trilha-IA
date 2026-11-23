
from chromadb import PersistentClient

from src.config import (
    CHUNKS_DIR,
    DATABASE_DIR,
    COLLECTION_NAME
)

from src.embeddings import generate_embeddings


def ingest_documents():

    # 1. Localiza os arquivos TXT
    files = sorted(CHUNKS_DIR.glob("*.txt"))

    if not files:
        print("Nenhum arquivo TXT encontrado na pasta chunks.")
        return

    print(f"Documentos encontrados: {len(files)}")

    # 2. Lê o conteúdo dos documentos
    documents = []
    ids = []
    metadatas = []

    for file in files:
        content = file.read_text(encoding="utf-8").strip()

        if not content:
            print(f"Arquivo vazio ignorado: {file.name}")
            continue

        documents.append(content)
        ids.append(file.stem)

        metadatas.append({
            "source": file.name,
            "title": file.stem
        })

    if not documents:
        print("Nenhum documento válido para ingestão.")
        return

    # 3. Gera os embeddings
    texts_for_embedding = [
        f"passage: {document}" for document in documents
    ]

    embeddings = generate_embeddings(texts_for_embedding)

    # 4. Conecta ao banco vetorial
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    client = PersistentClient(
        path=str(DATABASE_DIR)
    )

    # 5. Cria ou recupera a coleção
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    # 6. Armazena documentos, vetores e metadados
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # 7. Exibe o resultado
    print("\nIngestão concluída!")
    print(f"Documentos processados: {len(documents)}")
    print(f"Vetores gerados: {len(embeddings)}")
    print(f"Dimensões dos vetores: {len(embeddings[0])}")
    print(f"Total na coleção: {collection.count()}")
    print(f"Banco de dados: {DATABASE_DIR}")


if __name__ == "__main__":
    ingest_documents()
