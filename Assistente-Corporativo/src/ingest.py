"""
Módulo responsável pela ingestão dos documentos preparados em chunks.

Fluxo geral:
1. Localiza os arquivos TXT na pasta configurada em CHUNKS_DIR.
2. Lê o conteúdo e prepara identificadores e metadados.
3. Gera embeddings com o modelo definido em src/embeddings.py.
4. Conecta ao banco vetorial persistente do ChromaDB.
5. Cria ou recupera a coleção e grava os registros com upsert.

A ingestão transforma os textos em registros pesquisáveis semanticamente.
Ela não executa a busca nem gera respostas: essas etapas acontecem
posteriormente, durante a consulta feita pelo Retriever e pelo restante do RAG.
"""

# Cliente responsável por acessar e persistir os dados no ChromaDB.
from chromadb import PersistentClient

# Importa os caminhos e identificadores centralizados na configuração.
# Dessa forma, os diretórios e o nome da coleção não ficam espalhados
# como valores fixos ao longo do código.
from src.config import (
    CHUNKS_DIR,
    DATABASE_DIR,
    COLLECTION_NAME,
    CHROMA_DISTANCE_METRIC
)

# Reutiliza a função de embeddings do projeto.
# O modelo é carregado e configurado no módulo embeddings.py;
# aqui apenas enviamos os textos que precisam ser vetorizados.
from src.embeddings import generate_embeddings


# INGESTÃO E INDEXAÇÃO DA BASE DOCUMENTAL
# Lê os arquivos da pasta chunks, gera embeddings e grava documentos,
# vetores e metadados no ChromaDB.
# A ingestão pode ser executada manualmente para incorporar alterações
# nos arquivos TXT ou automaticamente pela aplicação quando identificar
# que a coleção ainda não existe ou está vazia.
def ingest_documents(client=None):

    # ============================================================
    # 1. LOCALIZAÇÃO E VALIDAÇÃO DOS DOCUMENTOS
    # ============================================================

    # Busca somente arquivos com extensão .txt dentro da pasta de chunks.
    # glob("*.txt") não percorre subpastas; considera os arquivos diretamente
    # presentes em CHUNKS_DIR.
    # sorted() organiza os caminhos em ordem previsível, facilitando
    # a conferência dos resultados entre diferentes execuções.
    files = sorted(CHUNKS_DIR.glob("*.txt"))

    # Não há nada para ingerir se a pasta estiver vazia ou não contiver TXT.
    # O return encerra a função antes de carregar embeddings ou acessar o banco.
    if not files:
        print("Nenhum arquivo TXT encontrado na pasta chunks.")
        return

    # Informa quantos arquivos foram localizados.
    # Esse número ainda pode ser maior que o total processado,
    # pois arquivos vazios serão descartados na etapa de leitura.
    print(f"Documentos encontrados: {len(files)}")

    # ============================================================
    # 2. LEITURA E PREPARAÇÃO DOS DOCUMENTOS
    # ============================================================

    # Estas três listas precisam manter correspondência por posição:
    # documents[0], ids[0] e metadatas[0] descrevem o mesmo chunk.
    # O ChromaDB utiliza essa correspondência para armazenar o texto,
    # seu identificador e suas informações de origem no mesmo registro.
    documents = []
    ids = []
    metadatas = []

    # Processa cada arquivo TXT encontrado na etapa anterior.
    for file in files:

        # Lê o arquivo como UTF-8, codificação utilizada para preservar
        # corretamente acentos e caracteres da língua portuguesa.
        # strip() remove espaços e quebras de linha somente das extremidades;
        # o conteúdo interno do texto é mantido.
        content = file.read_text(encoding="utf-8").strip()

        # Arquivos vazios não geram informação útil para a busca semântica.
        # O continue pula apenas o arquivo atual e segue para o próximo.
        if not content:
            print(f"Arquivo vazio ignorado: {file.name}")
            continue

        # Guarda o conteúdo textual que será enviado ao modelo de embeddings
        # e, posteriormente, armazenado na coleção do ChromaDB.
        documents.append(content)

        # file.stem retorna o nome do arquivo sem a extensão .txt.
        # Esse valor será o ID do registro no ChromaDB.
        # Para que upsert atualize um registro existente, o ID precisa
        # permanecer estável entre as execuções.
        ids.append(file.stem)

        # Os metadados acompanham o texto e permitem identificar sua origem.
        # "source" mantém o nome completo do arquivo para que o sistema
        # possa citar a fonte na resposta.
        # "title" guarda o nome sem extensão, útil como identificação curta.
        metadatas.append({
            "source": file.name,
            "title": file.stem
        })

    # Pode haver arquivos na pasta, mas todos estarem vazios.
    # Nesse caso, encerra antes de gerar embeddings ou gravar no banco.
    if not documents:
        print("Nenhum documento válido para ingestão.")
        return

    # ============================================================
    # 3. GERAÇÃO DOS EMBEDDINGS
    # ============================================================

    # O modelo multilingual-e5 utiliza prefixos para distinguir o tipo
    # de texto recebido. "passage:" sinaliza que cada conteúdo é um trecho
    # documental que poderá ser recuperado em resposta a uma consulta.
    # Na busca, a pergunta recebe o prefixo correspondente "query:".
    texts_for_embedding = [
        f"passage: {document}" for document in documents
    ]

    # Transforma cada texto em um vetor numérico que representa seu conteúdo
    # semântico. Esses vetores permitem ao ChromaDB localizar trechos
    # próximos da pergunta mesmo quando as palavras não são idênticas.
    # A dimensão e o modelo utilizados são definidos em embeddings.py/config.py.
    embeddings = generate_embeddings(texts_for_embedding)

    # ============================================================
    # 4. CONEXÃO COM O BANCO VETORIAL
    # ============================================================

    # Garante que o diretório configurado para o banco exista.
    # parents=True também cria diretórios intermediários, se necessário.
    # exist_ok=True evita erro quando a pasta já estiver criada.
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # Se um cliente foi fornecido pelo chamador, reutiliza a conexão existente.
    # Caso contrário, cria um novo cliente persistente, preservando o
    # comportamento original quando o script é executado diretamente.
    if client is None:
        client = PersistentClient(
            path=str(DATABASE_DIR)
        )

    # ============================================================
    # 5. CRIAÇÃO OU RECUPERAÇÃO DA COLEÇÃO
    # ============================================================

    # A coleção é o agrupamento lógico onde ficam textos, embeddings,
    # identificadores e metadados utilizados pelo Retriever.
    # get_or_create_collection cria a coleção se ela ainda não existir;
    # se já existir, recupera a coleção existente sem apagar seus registros.
    #
    # "hnsw:space": "cosine" define a métrica de distância cosseno
    # utilizada pelo índice vetorial para comparar os embeddings.
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": CHROMA_DISTANCE_METRIC}
    )

    # ============================================================
    # 6. ARMAZENAMENTO DOS DOCUMENTOS E VETORES
    # ============================================================

    # upsert combina inserção e atualização:
    # - ID ainda não existente: cria um novo registro;
    # - ID já existente: atualiza os dados daquele registro.
    #
    # Isso permite executar a ingestão novamente sem criar duplicatas
    # para os mesmos IDs. Registros antigos cujos arquivos tenham sido
    # removidos da pasta não são apagados automaticamente por este comando.
    #
    # As quatro listas devem ter o mesmo tamanho e a mesma ordem:
    # cada ID recebe seu texto, embedding e metadados correspondentes.
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # ============================================================
    # 7. RESULTADO DA INGESTÃO
    # ============================================================

    # Apresenta um resumo para conferência após a gravação.
    # len(documents): quantidade de chunks válidos processados.
    # len(embeddings[0]): dimensão do vetor gerado para cada texto.
    # collection.count(): total de registros atualmente existentes
    # na coleção, incluindo registros de execuções anteriores.
    # DATABASE_DIR: local físico onde o ChromaDB mantém os dados.
    print("\\nIngestão concluída!")
    print(f"Documentos processados: {len(documents)}")
    print(f"Vetores gerados: {len(embeddings)}")
    print(f"Dimensões dos vetores: {len(embeddings[0])}")
    print(f"Total na coleção: {collection.count()}")
    print(f"Banco de dados: {DATABASE_DIR}")


# ============================================================
# 8. EXECUÇÃO DO SCRIPT
# ============================================================

# __name__ recebe "__main__" quando este arquivo é executado diretamente,
# por exemplo: python -m src.ingest (conforme a estrutura do projeto).
# Quando ingest_documents é importada por outro módulo, o bloco abaixo
# não é executado automaticamente. Isso evita iniciar uma nova ingestão
# apenas por importar a função.
if __name__ == "__main__":
    ingest_documents()
