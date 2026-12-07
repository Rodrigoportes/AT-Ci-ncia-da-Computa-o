import tracemalloc
import csv
from pathlib import Path
from time import perf_counter

from arquivos import ler_rede, salvar_conexoes, salvar_historico
from kruskal import kruskal


# Executa o Kruskal e registra os resultados financeiros
# e as métricas de desempenho.
def executar_experimento(caminho, saida):

    # Inicia as medições antes da leitura da rede.
    tracemalloc.start()
    inicio_total = perf_counter()

    try:

        municipios, conexoes = ler_rede(caminho)

        custo_original = sum(
            conexao[2] for conexao in conexoes
        )

        # Mede especificamente o tempo do algoritmo.
        inicio_algoritmo = perf_counter()

        selecionadas, custo_total, uf = kruskal(
            municipios, conexoes
        )

        tempo_algoritmo = perf_counter() - inicio_algoritmo

        rede_conectada = uf.grupos == 1

        # A economia da rede completa só se aplica
        # quando todos os municípios estão conectados.
        if rede_conectada:
            economia = custo_original - custo_total

            if custo_original > 0:
                economia_percentual = economia / custo_original * 100
            else:
                economia_percentual = 0
        else:
            economia = None
            economia_percentual = None

        # Salva as conexões selecionadas.
        salvar_conexoes(saida, selecionadas)

        # Cria o histórico das decisões.
        caminho_historico = Path(saida).with_name("historico.txt")

        salvar_historico(
            caminho_historico, municipios, selecionadas
        )

        # Finaliza as medições.
        tempo_total = perf_counter() - inicio_total

        _, memoria_pico = tracemalloc.get_traced_memory()

    finally:
        tracemalloc.stop()

    metricas = {
        "municipios": municipios,
        "conexoes_disponiveis": len(conexoes),
        "conexoes_selecionadas": len(selecionadas),
        "conexoes_descartadas": len(conexoes) - len(selecionadas),
        "custo_original": custo_original,
        "custo_total": custo_total,
        "economia": economia,
        "economia_percentual": economia_percentual,
        "grupos": uf.grupos,
        "rede_conectada": rede_conectada,
        "tempo_total_segundos": tempo_total,
        "tempo_algoritmo_segundos": tempo_algoritmo,
        "memoria_pico_bytes": memoria_pico
    }

    return metricas, uf


# Exporta as métricas para um arquivo CSV.
def salvar_metricas(caminho, resultados):

    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(resultados[0])
        )

        escritor.writeheader()
        escritor.writerows(resultados)