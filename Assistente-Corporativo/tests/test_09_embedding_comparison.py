"""
Teste 09 — Comparação de modelos de embedding.

Compara três modelos usando os mesmos documentos de chunks/ e as mesmas
15 perguntas do teste inicial do Retriever. Cada modelo usa uma coleção
temporária independente no ChromaDB; o banco principal não é alterado.

Métricas: Recall@5, Recall@10, MRR@10, tempo de carregamento,
tempo de geração dos embeddings e tempo médio de consulta.

E5 usa "passage:" nos documentos e "query:" nas perguntas.
BGE-M3 é utilizado sem esses prefixos.
"""

from time import perf_counter

import chromadb
from sentence_transformers import SentenceTransformer
from FlagEmbedding import BGEM3FlagModel

from src.config import CHUNKS_DIR


# ============================================================
# 1. MESMO CONJUNTO DE AVALIAÇÃO DO TESTE INICIAL
# ============================================================

TEST_CASES = [
    {"query": "Qual é o prazo mínimo para solicitar uma viagem?", "expected": "002_solicitacao_de_viagens.txt"},
    {"query": "Uma viagem que custa mais de cinco mil reais precisa de aprovação de quem?", "expected": "003_aprovacao_de_viagens.txt"},
    {"query": "É permitido comprar passagem aérea em classe executiva?", "expected": "004_passagens_aereas.txt"},
    {"query": "Qual o valor máximo que posso gastar por diária de hotel?", "expected": "005_hospedagem.txt"},
    {"query": "Existe um limite diário para despesas com refeições?", "expected": "006_alimentacao.txt"},
    {"query": "Posso utilizar meu próprio carro durante uma viagem corporativa?", "expected": "007_transporte_terrestre.txt"},
    {"query": "Quais despesas pessoais não são reembolsadas?", "expected": "008_despesas_nao_reembolsaveis.txt"},
    {"query": "Quais informações precisam constar nos comprovantes?", "expected": "009_comprovacao_das_despesas.txt"},
    {"query": "Quantos dias tenho para entregar minha prestação de contas?", "expected": "010_prazo_para_prestacao_de_contas.txt"},
    {"query": "Quanto tempo o financeiro tem para analisar um pedido de reembolso?", "expected": "011_analise_e_pagamento_dos_reembolsos.txt"},
    {"query": "Qual o percentual máximo de adiantamento permitido?", "expected": "012_adiantamento_de_despesas.txt"},
    {"query": "O que acontece quando sobra dinheiro do adiantamento?", "expected": "013_devolucao_de_valores_nao_utilizados.txt"},
    {"query": "É possível realizar uma viagem sem respeitar os sete dias de antecedência?", "expected": "014_viagens_emergenciais.txt"},
    {"query": "Quais são as obrigações do colaborador durante uma viagem?", "expected": "015_responsabilidades_do_colaborador.txt"},
    {"query": "Qual é o objetivo e a quem se aplica a política de viagens?", "expected": "001_objetivo_e_abrangencia.txt"},
]

TOP_K = 10

MODELS = [
    {
        "name": "multilingual-e5-small",
        "model_id": "intfloat/multilingual-e5-small",
        "type": "e5",
        "document_prefix": "passage: ",
        "query_prefix": "query: ",
    },
    {
        "name": "multilingual-e5-base",
        "model_id": "intfloat/multilingual-e5-base",
        "type": "e5",
        "document_prefix": "passage: ",
        "query_prefix": "query: ",
    },
    {
        "name": "bge-m3",
        "model_id": "BAAI/bge-m3",
        "type": "bge-m3",
        "document_prefix": "",
        "query_prefix": "",
    },
]


# ============================================================
# 2. LEITURA DOS DOCUMENTOS
# ============================================================

def load_documents():
    """Lê os TXT, preservando o nome do arquivo nos metadados."""

    files = sorted(CHUNKS_DIR.glob("*.txt"))

    if not files:
        raise FileNotFoundError(f"Nenhum TXT encontrado em {CHUNKS_DIR}")

    documents, ids, metadatas = [], [], []

    for file in files:
        content = file.read_text(encoding="utf-8").strip()

        if not content:
            print(f"Arquivo vazio ignorado: {file.name}")
            continue

        documents.append(content)
        ids.append(file.stem)
        metadatas.append({"source": file.name})

    if not documents:
        raise ValueError("Nenhum documento válido encontrado.")

    return documents, ids, metadatas


# ============================================================
# 3. CARREGAMENTO DOS MODELOS E GERAÇÃO DOS VETORES
# ============================================================

def load_model(config):
    """Usa SentenceTransformer para E5 e FlagEmbedding para BGE-M3."""

    if config["type"] == "e5":
        return SentenceTransformer(config["model_id"])

    if config["type"] == "bge-m3":
        return BGEM3FlagModel(config["model_id"], use_fp16=False)

    raise ValueError(f"Tipo de modelo desconhecido: {config['type']}")


def encode_texts(model, config, texts, is_query=False):
    """Aplica os prefixos adequados e gera os embeddings."""

    prefix = config["query_prefix"] if is_query else config["document_prefix"]
    prepared_texts = [prefix + text for text in texts]

    if config["type"] == "e5":
        vectors = model.encode(
            prepared_texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return vectors.tolist()

    output = model.encode(
        prepared_texts,
        batch_size=8,
        max_length=8192,
        return_dense=True,
        return_sparse=False,
        return_colbert_vecs=False,
    )
    return output["dense_vecs"].tolist()


# ============================================================
# 4. MÉTRICAS
# ============================================================

def calculate_metrics(case_results):
    """Calcula Recall@5, Recall@10 e MRR@10."""

    total = len(case_results)
    metrics = {}

    for k in (5, 10):
        hits = sum(
            result["position"] is not None and result["position"] <= k
            for result in case_results
        )
        metrics[f"recall@{k}"] = hits / total if total else 0

    reciprocal_ranks = [
        1 / result["position"]
        if result["position"] is not None and result["position"] <= 10
        else 0
        for result in case_results
    ]

    metrics["mrr@10"] = (
        sum(reciprocal_ranks) / total if total else 0
    )

    return metrics


# ============================================================
# 5. AVALIAÇÃO DE UM MODELO
# ============================================================

def evaluate_model(config, documents, ids, metadatas):
    """Cria uma coleção temporária e executa as 15 perguntas."""

    print("\n" + "=" * 75)
    print(f"MODELO: {config['name']}")
    print("=" * 75)

    start = perf_counter()
    model = load_model(config)
    load_seconds = perf_counter() - start
    print(f"Tempo de carregamento: {load_seconds:.2f} s")

    start = perf_counter()
    document_vectors = encode_texts(
        model, config, documents, is_query=False
    )
    indexing_seconds = perf_counter() - start

    dimensions = len(document_vectors[0])

    print(f"Documentos: {len(documents)}")
    print(f"Dimensões: {dimensions}")
    print(f"Geração dos embeddings: {indexing_seconds:.2f} s")

    # Cliente em memória: não toca no ChromaDB persistente do projeto.
    client = chromadb.EphemeralClient()
    collection = client.create_collection(
        name=f"comparison_{config['name'].replace('-', '_')}",
        metadata={"hnsw:space": "cosine"},
    )

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=document_vectors,
    )

    case_results = []
    query_times = []

    print("\nResultados por pergunta:")

    for test in TEST_CASES:
        start = perf_counter()

        query_vector = encode_texts(
            model, config, [test["query"]], is_query=True
        )

        result = collection.query(
            query_embeddings=query_vector,
            n_results=min(TOP_K, len(documents)),
            include=["metadatas", "distances"],
        )

        query_times.append(perf_counter() - start)

        sources = [
            metadata["source"]
            for metadata in result["metadatas"][0]
        ]

        position = (
            sources.index(test["expected"]) + 1
            if test["expected"] in sources
            else None
        )

        case_results.append({"position": position})

        status = f"posição {position}" if position else "não encontrado"
        print(f"{test['expected']}: {status}")

    metrics = calculate_metrics(case_results)
    average_query_seconds = sum(query_times) / len(query_times)

    print("\nMÉTRICAS:")
    print(f"Recall@5:  {metrics['recall@5']:.2%}")
    print(f"Recall@10: {metrics['recall@10']:.2%}")
    print(f"MRR@10:    {metrics['mrr@10']:.4f}")
    print(f"Consulta média: {average_query_seconds:.4f} s")

    result_summary = {
        "model": config["name"],
        "dimensions": dimensions,
        "load_seconds": load_seconds,
        "indexing_seconds": indexing_seconds,
        "average_query_seconds": average_query_seconds,
        **metrics,
    }

    # Libera referências antes de carregar o próximo modelo.
    del collection, client, model

    return result_summary


# ============================================================
# 6. EXECUÇÃO E COMPARAÇÃO FINAL
# ============================================================

def main():
    print("\nTESTE 09 — COMPARAÇÃO DE MODELOS DE EMBEDDING")

    documents, ids, metadatas = load_documents()

    print(f"Documentos encontrados: {len(documents)}")
    print(f"Perguntas de avaliação: {len(TEST_CASES)}")

    if len(documents) != 15:
        print("ATENÇÃO: esperávamos 15 documentos na pasta chunks/.")

    summaries = []

    for config in MODELS:
        summaries.append(
            evaluate_model(config, documents, ids, metadatas)
        )

    print("\n" + "=" * 110)
    print("COMPARAÇÃO FINAL")
    print("=" * 110)

    header = (
        f"{'Modelo':<25}{'Dim.':>8}{'Recall@5':>12}"
        f"{'Recall@10':>12}{'MRR@10':>10}"
        f"{'Indexação(s)':>15}{'Consulta média(s)':>19}"
    )
    print(header)
    print("-" * len(header))

    for item in summaries:
        print(
            f"{item['model']:<25}"
            f"{item['dimensions']:>8}"
            f"{item['recall@5']:>11.2%}"
            f"{item['recall@10']:>11.2%}"
            f"{item['mrr@10']:>10.4f}"
            f"{item['indexing_seconds']:>15.2f}"
            f"{item['average_query_seconds']:>19.4f}"
        )

    best = max(summaries, key=lambda item: item["recall@10"])

    print("\nMelhor Recall@10 nesta avaliação:")
    print(f"Modelo: {best['model']}")
    print(f"Recall@10: {best['recall@10']:.2%}")
    print(f"MRR@10: {best['mrr@10']:.4f}")

    print("\nExperimento concluído. O banco vetorial principal não foi alterado.")


if __name__ == "__main__":
    main()
