# Executa consultas, coleta métricas e exporta
# resultados para comparação entre taxas.

import csv
import json
import sys

from time import perf_counter

from bloom_filter import BloomFilter

from banco_dados import (
    ler_identificadores,
    existe
)


# Inicializa os contadores das métricas.
# Pode ser utilizada no modo individual e em lote.
def iniciar_metricas():

    return {
        "total": 0,
        "dispensadas": 0,
        "verificacoes": 0,
        "conhecidos": 0,
        "falsos_positivos": 0
    }


# Atualiza os contadores de acordo com o
# resultado definitivo de cada consulta.
def atualizar_metricas(metricas, definitivo):

    metricas["total"] += 1

    if definitivo == "DISPENSADA":

        metricas["dispensadas"] += 1

    else:

        metricas["verificacoes"] += 1

        if definitivo == "ENCONTRADO":
            metricas["conhecidos"] += 1
        else:
            metricas["falsos_positivos"] += 1


# Calcula a quantidade de desconhecidos
# e a taxa observada de falsos positivos.
def finalizar_metricas(metricas):

    metricas["desconhecidos"] = (
        metricas["total"] - metricas["conhecidos"]
    )

    if metricas["desconhecidos"]:

        metricas["taxa_observada"] = (
            metricas["falsos_positivos"]
            / metricas["desconhecidos"]
        )

    else:
        metricas["taxa_observada"] = None

    return metricas


# Classifica cada consulta e grava o resultado no CSV.
# O tempo inclui leitura, classificação e escrita.
def processar(
    filtro, banco, consultas, saida, classificar
):

    metricas = iniciar_metricas()

    inicio = perf_counter()

    with open(
        saida, "w", encoding="utf-8", newline=""
    ) as arquivo:

        escritor = csv.writer(arquivo)

        escritor.writerow([
            "identificador",
            "classificacao",
            "verificacao_definitiva"
        ])

        for identificador in ler_identificadores(consultas):

            preliminar, definitivo = classificar(
                filtro, banco, identificador
            )

            escritor.writerow([
                identificador,
                preliminar,
                definitivo
            ])

            atualizar_metricas(metricas, definitivo)

    metricas["tempo_consultas_s"] = (
        perf_counter() - inicio
    )

    return finalizar_metricas(metricas)


# Relê o CSV e consulta o SQLite para todos os
# identificadores, inclusive os dispensados.
# Compara a presença real com o resultado final
# e conta divergências.
# Esta etapa é separada do tempo das consultas.
def validar(banco, saida):

    erros = 0

    with open(
        saida, encoding="utf-8", newline=""
    ) as arquivo:

        for linha in csv.DictReader(arquivo):

            real = existe(
                banco, linha["identificador"]
            )

            previsto = (
                linha["verificacao_definitiva"]
                == "ENCONTRADO"
            )

            erros += real != previsto

    return erros


# Para cada taxa, cria e preenche um novo filtro,
# mede sua construção e chama processar.
# Registra m, k, tamanho do vetor em bytes e
# tamanho do objeto bytearray.
# Reutiliza o banco, opcionalmente valida o CSV,
# imprime as métricas e grava a tabela comparativa.
def executar_experimentos(
    banco,
    historico,
    consultas,
    quantidade,
    taxas,
    pasta,
    tempo_banco,
    fazer_validacao,
    classificar
):

    relatorios = []

    for taxa in taxas:

        print(f"\nExecutando com taxa de {taxa:.1%}")

        inicio = perf_counter()

        filtro = BloomFilter(quantidade, taxa)

        for identificador in ler_identificadores(historico):
            filtro.inserir(identificador)

        tempo_filtro = perf_counter() - inicio

        saida = pasta / f"consultas_{taxa}.csv"

        metricas = processar(
            filtro,
            banco,
            consultas,
            saida,
            classificar
        )

        metricas.update(
            taxa_desejada=taxa,
            bits=filtro.m,
            hashes=filtro.k,
            memoria_bits_bytes=len(filtro.bits),
            memoria_bytearray_bytes=sys.getsizeof(
                filtro.bits
            ),
            tempo_historico_s=tempo_filtro,
            tempo_banco_s=tempo_banco
        )

        if fazer_validacao:

            metricas["erros_resultado_final"] = validar(
                banco, saida
            )

        relatorios.append(metricas)

        print(
            json.dumps(
                metricas,
                ensure_ascii=False,
                indent=2
            )
        )

        del filtro

    with open(
        pasta / "metricas.csv",
        "w",
        encoding="utf-8",
        newline=""
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(relatorios[0])
        )

        escritor.writeheader()
        escritor.writerows(relatorios)