"""
Benchmark de desempenho do CrossEncoder em CPU e GPU.

Objetivo:
    Comparar o tempo de inferência do modelo BAAI/bge-reranker-v2-m3
    nos dois dispositivos, usando exatamente a mesma pergunta e os mesmos
    10 textos de referência.

Observações:
    - Este script é independente do Assistente Corporativo.
    - Ele não altera a configuração nem os arquivos do projeto.
    - O primeiro carregamento pode baixar os arquivos do modelo.
    - Os tempos de carregamento são apresentados separadamente dos tempos
      de inferência.
"""

import gc
import time

import torch
from sentence_transformers import CrossEncoder


# ---------------------------------------------------------------------
# 1. Configurações do benchmark
# ---------------------------------------------------------------------

# Mesmo modelo CrossEncoder utilizado no fluxo de reranking do projeto.
MODEL_NAME = "BAAI/bge-reranker-v2-m3"

# Pergunta fixa usada nas duas medições.
QUERY = "Quais são as regras para solicitar uma passagem aérea corporativa?"

# Dez textos de exemplo. Para uma comparação mais fiel com o aplicativo,
# estes textos podem ser substituídos pelos mesmos dez documentos retornados
# pelo Retriever do Assistente Corporativo.
DOCUMENTS = [
    "As passagens aéreas corporativas devem ser solicitadas pelo sistema interno, com aprovação do gestor responsável.",
    "O colaborador deve informar origem, destino, datas da viagem e justificativa da solicitação.",
    "A hospedagem deve respeitar os limites diários definidos pela política de viagens da empresa.",
    "As despesas de alimentação em viagens são reembolsadas até o limite diário estabelecido pela organização.",
    "A compra de passagens deve priorizar tarifas econômicas e considerar as regras de alteração e cancelamento.",
    "Solicitações de viagem internacional exigem aprovação adicional da diretoria e apresentação dos documentos necessários.",
    "O relatório mensal de despesas deve ser enviado ao departamento financeiro até o quinto dia útil.",
    "A política de segurança da informação determina o uso de senhas fortes e autenticação multifator.",
    "O processo de reembolso exige comprovantes fiscais legíveis e o preenchimento do formulário de despesas.",
    "Os equipamentos de informática devem ser solicitados ao departamento de tecnologia por meio do portal de serviços.",
]

# Número de medições após o aquecimento.
REPETITIONS = 5

# Tamanho do lote utilizado nas duas execuções.
BATCH_SIZE = 10


def synchronize_cuda():
    """
    Aguarda a GPU terminar as operações pendentes.

    As operações CUDA são assíncronas. A sincronização evita que o cronômetro
    pare antes de a GPU concluir efetivamente a inferência.
    """
    if torch.cuda.is_available():
        torch.cuda.synchronize()


def benchmark_device(device):
    """
    Carrega o CrossEncoder no dispositivo informado e mede sua inferência.

    Parâmetro:
        device: 'cpu' ou 'cuda'.

    Retorna:
        Um dicionário com os tempos de carregamento e inferência.
    """
    print("\n" + "=" * 65)
    print(f"INICIANDO BENCHMARK: {device.upper()}")
    print("=" * 65)

    # Mede separadamente o tempo necessário para carregar o modelo.
    start_load = time.perf_counter()
    model = CrossEncoder(MODEL_NAME, device=device)
    load_time = time.perf_counter() - start_load

    print(f"Tempo de carregamento: {load_time:.2f} segundos")

    # Monta os pares pergunta-documento que serão avaliados pelo CrossEncoder.
    sentence_pairs = [(QUERY, document) for document in DOCUMENTS]

    # Na GPU, registra o uso de memória antes das inferências.
    if device == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()

    # Aquecimento: a primeira inferência pode incluir inicializações internas.
    # Por isso, ela não entra no cálculo da média.
    print("Executando aquecimento...")
    model.predict(
        sentence_pairs,
        batch_size=BATCH_SIZE,
        show_progress_bar=False,
    )
    synchronize_cuda()

    # Executa várias medições com os mesmos dez pares.
    inference_times = []

    print(f"Executando {REPETITIONS} medições...")
    for repetition in range(REPETITIONS):
        synchronize_cuda()
        start_inference = time.perf_counter()

        scores = model.predict(
            sentence_pairs,
            batch_size=BATCH_SIZE,
            show_progress_bar=False,
        )

        synchronize_cuda()
        elapsed = time.perf_counter() - start_inference
        inference_times.append(elapsed)

        print(f"  Execução {repetition + 1}: {elapsed:.3f} segundos")

    # Calcula a média das medições, sem incluir o aquecimento.
    average_time = sum(inference_times) / len(inference_times)

    # Registra o pico de memória alocado pela aplicação na GPU.
    peak_memory_gb = None
    if device == "cuda":
        peak_memory_gb = torch.cuda.max_memory_allocated() / (1024 ** 3)

    # Guarda uma cópia dos resultados antes de liberar a memória do modelo.
    result = {
        "device": device,
        "load_time": load_time,
        "average_time": average_time,
        "times": inference_times,
        "peak_memory_gb": peak_memory_gb,
        "scores": scores,
    }

    # Libera o modelo e a memória antes de carregar o próximo dispositivo.
    del model
    gc.collect()

    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return result


def main():
    """Executa o benchmark em CPU e, se disponível, também em GPU."""

    print("=" * 65)
    print("BENCHMARK CROSSENCODER — CPU x GPU")
    print("=" * 65)
    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA disponível: {torch.cuda.is_available()}")

    if torch.cuda.is_available():
        print(f"GPU detectada: {torch.cuda.get_device_name(0)}")
    else:
        print("GPU não detectada. Apenas o teste de CPU será executado.")

    print(f"Modelo: {MODEL_NAME}")
    print(f"Quantidade de documentos: {len(DOCUMENTS)}")
    print(f"Repetições por dispositivo: {REPETITIONS}")

    # Executa primeiro na CPU para estabelecer a referência de comparação.
    cpu_result = benchmark_device("cpu")

    # Executa na GPU somente quando o PyTorch identifica uma GPU CUDA.
    gpu_result = None
    if torch.cuda.is_available():
        gpu_result = benchmark_device("cuda")

    # Apresenta os resultados consolidados.
    print("\n" + "=" * 65)
    print("RESULTADO FINAL")
    print("=" * 65)

    print(f"CPU — carregamento: {cpu_result['load_time']:.2f} s")
    print(f"CPU — inferência média: {cpu_result['average_time']:.3f} s")

    if gpu_result:
        print(f"GPU — carregamento: {gpu_result['load_time']:.2f} s")
        print(f"GPU — inferência média: {gpu_result['average_time']:.3f} s")
        print(f"Pico de VRAM alocada: {gpu_result['peak_memory_gb']:.2f} GB")

        # Calcula quantas vezes a GPU foi mais rápida na inferência.
        speedup = cpu_result["average_time"] / gpu_result["average_time"]
        print(f"\nGPU em relação à CPU: {speedup:.2f}x")

        if speedup > 1:
            print(f"A GPU foi aproximadamente {speedup:.2f} vezes mais rápida.")
        else:
            print("Neste teste, a GPU não foi mais rápida que a CPU.")

    print("\nBenchmark concluído.")


if __name__ == "__main__":
    main()
