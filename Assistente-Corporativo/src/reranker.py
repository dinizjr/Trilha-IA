"""Reordenação de documentos recuperados usando Cross-Encoder."""

# Importa o recurso de medição de tempo da biblioteca padrão.
import time

# Importa o PyTorch para verificar se existe uma GPU CUDA disponível.
# O PyTorch também é responsável por disponibilizar o dispositivo CUDA
# para o CrossEncoder quando a GPU pode ser utilizada.
import torch

# Importa a classe CrossEncoder, responsável por calcular a relevância
# entre um par formado pela pergunta e o conteúdo de um documento.
from sentence_transformers import CrossEncoder

# Importa o identificador do modelo definido nas configurações do projeto.
from src.config import RERANKER_MODEL


# ============================================================
# 1. CARREGAMENTO DO MODELO
# ============================================================

# Marca o início do carregamento para medir o tempo de inicialização.
_inicio = time.perf_counter()

# Verifica se o PyTorch consegue disponibilizar uma GPU compatível com CUDA.
# Quando disponível, o Reranker será carregado na GPU; caso contrário,
# será utilizado o processador (CPU), mantendo o funcionamento do projeto.
device = "cuda" if torch.cuda.is_available() else "cpu"

try:
    # Carrega o modelo Cross-Encoder responsável pelo reranking.
    # O parâmetro device define explicitamente onde os cálculos serão executados.
    model = CrossEncoder(RERANKER_MODEL, device=device)

    # Informa no terminal qual dispositivo foi selecionado para o modelo.
    print(f"[RERANKER] Dispositivo utilizado: {device.upper()}")

except Exception as erro:
    # Se a GPU estiver disponível, mas ocorrer uma falha ao carregar o modelo
    # nela (por exemplo, uma incompatibilidade ou falta de memória), tenta
    # carregar o mesmo modelo na CPU para evitar interromper a aplicação.
    if device == "cuda":
        print(f"[AVISO] Não foi possível carregar o Reranker na GPU: {erro}")
        print("[AVISO] Tentando carregar o Reranker na CPU...")

        device = "cpu"
        model = CrossEncoder(RERANKER_MODEL, device=device)
        print("[RERANKER] Dispositivo utilizado: CPU (fallback)")

    else:
        # Se a falha também ocorrer na CPU, propaga o erro para que a causa
        # real seja exibida e não fique escondida durante a inicialização.
        raise

# Exibe o tempo necessário para carregar os pesos do CrossEncoder.
print(f"[TEMPO] Carregamento do CrossEncoder: {time.perf_counter() - _inicio:.2f} s")


# ============================================================
# 2. REORDENAÇÃO DOS DOCUMENTOS
# ============================================================

# REORDENAÇÃO DOS DOCUMENTOS (CROSS-ENCODER)
# Avalia cada par pergunta-documento, atribui um score de relevância e
# devolve os candidatos ordenados do maior para o menor score. O score não
# deve ser interpretado como probabilidade.
def rerank_documents(query, documents, queries=None, top_k=None):
    """
    Calcula a relevância de cada documento em relação à pergunta.

    O CrossEncoder recebe pares [pergunta, documento], calcula um score
    para cada par e ordena os documentos da maior para a menor relevância.
    O parâmetro top_k limita quantos resultados ordenados serão devolvidos.
    """

    # Inicia a medição da execução do Reranker para esta pergunta.
    inicio = time.perf_counter()

    if not documents:
        return []

    # Usa a pergunta original como fallback
    # caso não sejam fornecidas as consultas correspondentes.
    if queries is None:
        queries = [query] * len(documents)

    # Cria um par para cada documento,
    # utilizando a consulta que o recuperou.
    pairs = [
        [queries[i], document]
        for i, document in enumerate(documents)
    ]

    # Calcula a relevância de cada documento.
    # show_progress_bar mantém a indicação de progresso no terminal.
    scores = model.predict(pairs, show_progress_bar=True)

    # Associa documento, pontuação e índice original.
    # O índice permite recuperar posteriormente os metadados correspondentes.
    ranked = [
        (i, doc, float(score))
        for i, (doc, score) in enumerate(zip(documents, scores))
    ]

    # Ordena da maior para a menor pontuação de relevância.
    ranked.sort(key=lambda item: item[2], reverse=True)

    # Limita a quantidade de documentos somente depois da ordenação.
    # O valor top_k não interfere no cálculo dos scores dos documentos recebidos.
    if top_k is not None:
        ranked = ranked[:top_k]

    # Mantém a estrutura de retorno utilizada pelo restante do projeto.
    resultado = [
        {"index": i, "document": doc, "score": score}
        for i, doc, score in ranked
    ]

    # Registra o tempo total de preparação dos pares, inferência e ordenação.
    print(f"[TEMPO] Execução do Reranker ({len(documents)} documento(s)): {time.perf_counter() - inicio:.2f} s")
    return resultado
