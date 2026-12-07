# Ponto de entrada da Operação Sentinela.
# Integra o Bloom Filter, o banco de dados
# e os modos de execução.

import argparse
import csv
import json
import sys
import sqlite3

from pathlib import Path
from contextlib import closing
from time import perf_counter

from bloom_filter import BloomFilter

from banco_dados import (
    criar_banco,
    inserir_historico,
    ler_identificadores,
    existe
)

from experimentos import (
    executar_experimentos,
    iniciar_metricas,
    atualizar_metricas,
    finalizar_metricas,
    validar
)


# Consulta primeiro o Bloom Filter.
# Se positivo, confirma a existência no banco.
def classificar(filtro, banco, identificador):

    if not filtro.consultar(identificador):
        return (
            "DEFINITIVAMENTE_DESCONHECIDO",
            "DISPENSADA"
        )

    if existe(banco, identificador):
        return (
            "POSSIVELMENTE_CONHECIDO",
            "ENCONTRADO"
        )

    return (
        "POSSIVELMENTE_CONHECIDO",
        "NÃO_ENCONTRADO"
    )


# Recebe consultas pelo terminal, registra os
# resultados e gera as métricas ao encerrar.
def consulta_individual(
    filtro,
    banco,
    pasta,
    taxa,
    tempo_filtro,
    tempo_banco,
    fazer_validacao
):

    metricas = iniciar_metricas()

    tempo_consultas = 0

    saida = pasta / "consultas_individuais.csv"

    print("Digite um identificador.")
    print("Pressione Ctrl+C para sair.")

    with open(
        saida, "w", encoding="utf-8", newline=""
    ) as arquivo:

        escritor = csv.writer(arquivo)

        escritor.writerow([
            "identificador",
            "classificacao",
            "verificacao_definitiva"
        ])

        while True:

            try:

                identificador = input(
                    "Identificador: "
                )

            except (EOFError, KeyboardInterrupt):

                print("\nConsultas encerradas.")
                break

            # Cronometra somente o processamento,
            # sem contar o tempo de digitação.
            inicio = perf_counter()

            preliminar, definitivo = classificar(
                filtro, banco, identificador
            )

            escritor.writerow([
                identificador,
                preliminar,
                definitivo
            ])

            atualizar_metricas(
                metricas, definitivo
            )

            tempo_consultas += (
                perf_counter() - inicio
            )

            print("Classificação:", preliminar)
            print("Verificação:", definitivo)

    finalizar_metricas(metricas)

    metricas.update(
        taxa_desejada=taxa,
        bits=filtro.m,
        hashes=filtro.k,
        memoria_bits_bytes=len(filtro.bits),
        memoria_bytearray_bytes=sys.getsizeof(
            filtro.bits
        ),
        tempo_historico_s=tempo_filtro,
        tempo_banco_s=tempo_banco,
        tempo_consultas_s=tempo_consultas
    )

    # Confere os resultados diretamente no banco,
    # quando a opção --validar estiver ativa.
    if fazer_validacao:

        metricas["erros_resultado_final"] = validar(
            banco, saida
        )

    print("\nMétricas da execução:")

    print(
        json.dumps(
            metricas,
            ensure_ascii=False,
            indent=2
        )
    )

    # Salva o relatório do modo individual.
    with open(
        pasta / "metricas_individual.csv",
        "w",
        encoding="utf-8",
        newline=""
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(metricas)
        )

        escritor.writeheader()
        escritor.writerow(metricas)


# Configura os parâmetros e coordena
# a execução do sistema.
def main():

    parser = argparse.ArgumentParser(
        description="Operação Sentinela - Bloom Filter"
    )

    parser.add_argument(
        "--historico", default="historico.txt"
    )

    parser.add_argument(
        "--consultas", default="consultas.txt"
    )

    parser.add_argument(
        "--registros", type=int, default=None
    )

    parser.add_argument(
        "--taxa", type=float, default=0.01
    )

    parser.add_argument(
        "--modo",
        choices=["individual", "lote", "experimentos"],
        default="lote"
    )

    parser.add_argument(
        "--pasta-saida", default="resultados"
    )

    parser.add_argument(
        "--validar", action="store_true"
    )

    args = parser.parse_args()

    try:

        # Conta os registros sem carregar
        # todo o histórico na memória.
        total_real = sum(
            1 for _ in ler_identificadores(
                args.historico
            )
        )

        quantidade = (
            args.registros
            if args.registros is not None
            else max(1, total_real)
        )

        # Validação dos parâmetros.
        if quantidade <= 0 or quantidade < total_real:

            parser.error(
                "Quantidade de registros inválida."
            )

        if not 0 < args.taxa < 1:

            parser.error(
                "A taxa deve estar entre 0 e 1."
            )

        pasta = Path(args.pasta_saida)

        pasta.mkdir(
            parents=True,
            exist_ok=True
        )

        # Criação e preenchimento do banco.
        inicio = perf_counter()

        with closing(
            criar_banco(pasta / "historico.sqlite")
        ) as banco:

            inserir_historico(
                banco, args.historico
            )

            tempo_banco = (
                perf_counter() - inicio
            )

            # Modo individual.
            if args.modo == "individual":

                inicio = perf_counter()

                filtro = BloomFilter(
                    quantidade, args.taxa
                )

                for identificador in ler_identificadores(
                    args.historico
                ):

                    filtro.inserir(identificador)

                tempo_filtro = (
                    perf_counter() - inicio
                )

                consulta_individual(
                    filtro,
                    banco,
                    pasta,
                    args.taxa,
                    tempo_filtro,
                    tempo_banco,
                    args.validar
                )

            # Modo em lote ou experimental.
            else:

                if args.modo == "experimentos":

                    taxas = [0.05, 0.01, 0.001]

                else:

                    taxas = [args.taxa]

                executar_experimentos(
                    banco,
                    args.historico,
                    args.consultas,
                    quantidade,
                    taxas,
                    pasta,
                    tempo_banco,
                    args.validar,
                    classificar
                )

    except (
        OSError,
        UnicodeError,
        ValueError,
        sqlite3.Error
    ) as erro:

        parser.exit(
            1, f"Erro: {erro}\n"
        )


if __name__ == "__main__":
    main()