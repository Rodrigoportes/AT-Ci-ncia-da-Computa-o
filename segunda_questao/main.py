import argparse
from pathlib import Path

from experimentos import executar_experimento, salvar_metricas


# Apresenta os resultados financeiros, a conectividade
# e as métricas de desempenho.
def exibir_resultados(metricas):

    print("\n--- RESULTADOS ---")

    print("Municípios:", metricas["municipios"])
    print("Conexões disponíveis:", metricas["conexoes_disponiveis"])
    print("Conexões selecionadas:", metricas["conexoes_selecionadas"])
    print("Conexões descartadas:", metricas["conexoes_descartadas"])

    print("Custo original:", metricas["custo_original"])
    print("Custo total:", metricas["custo_total"])

    if metricas["rede_conectada"]:

        print("Economia:", metricas["economia"])

        print(
            f"Economia percentual: "
            f"{metricas['economia_percentual']:.2f}%"
        )

    else:

        print("Economia: não se aplica")
        print("Economia percentual: não se aplica")

    print("Grupos conectados:", metricas["grupos"])

    if metricas["rede_conectada"]:
        print("Situação: REDE COMPLETAMENTE CONECTADA")
    else:
        print("Situação: REDE DESCONECTADA")
        print("Não é possível conectar todos os municípios.")

    print(
        f"Tempo total: "
        f"{metricas['tempo_total_segundos']:.6f} segundos"
    )

    print(
        f"Tempo do algoritmo: "
        f"{metricas['tempo_algoritmo_segundos']:.6f} segundos"
    )

    memoria = metricas["memoria_pico_bytes"]

    print("Memória de pico:", memoria, "bytes")
    print(f"Memória de pico: {memoria / 1024**2:.3f} MiB")


# Exibe as conexões selecionadas em redes pequenas.
def exibir_conexoes(caminho):

    print("\n--- CONEXÕES SELECIONADAS ---")

    with open(caminho, "r", encoding="utf-8") as arquivo:

        for linha in arquivo:

            origem, destino, custo = linha.split()

            print(f"{origem} - {destino} | Custo: {custo}")


# Agrupa os municípios que possuem a mesma raiz
# no Union-Find.
def exibir_grupos(uf, municipios):

    grupos = {}

    for municipio in range(1, municipios + 1):

        raiz = uf.encontrar(municipio)

        if raiz not in grupos:
            grupos[raiz] = []

        grupos[raiz].append(municipio)

    print("\n--- GRUPOS CONECTADOS ---")

    for numero, grupo in enumerate(grupos.values(), start=1):
        print(f"Grupo {numero}:", grupo)


# Permite consultar se dois municípios pertencem
# ao mesmo grupo.
def consultar_conectividade(uf, municipios):

    print("\n--- CONSULTAS DE CONECTIVIDADE ---")
    print("Digite dois municípios separados por espaço.")
    print("Digite sair para encerrar.")

    while True:

        try:

            entrada = input("Municípios: ")

            if entrada.lower() == "sair":
                break

            origem, destino = map(int, entrada.split())

            if not (
                1 <= origem <= municipios
                and 1 <= destino <= municipios
            ):
                print("Municípios inválidos.")
                continue

            if uf.conectados(origem, destino):
                print("Municípios conectados.")
            else:
                print("Municípios não conectados.")

        except ValueError:
            print("Informe dois números inteiros.")

        except (KeyboardInterrupt, EOFError):
            print("\nConsultas encerradas.")
            break


# Configura os parâmetros e executa uma rede individual
# ou os três cenários experimentais.
def main():

    parser = argparse.ArgumentParser(
        description="Operação Conecta Brasil"
    )

    parser.add_argument("--rede", default="rede.txt")

    parser.add_argument(
        "--modo",
        choices=["individual", "experimentos"],
        default="individual"
    )

    parser.add_argument(
        "--pasta-saida",
        default="resultados"
    )

    parser.add_argument(
        "--consultar",
        action="store_true"
    )

    args = parser.parse_args()

    pasta = Path(args.pasta_saida)
    pasta.mkdir(parents=True, exist_ok=True)

    resultados = []

    if args.modo == "experimentos":
        redes = ["rede_A.txt", "rede_B.txt", "rede_C.txt"]
    else:
        redes = [args.rede]

    try:

        for rede in redes:

            print(f"\nProcessando: {rede}")

            nome = Path(rede).stem

            pasta_rede = pasta / nome
            pasta_rede.mkdir(parents=True, exist_ok=True)
         
            saida = pasta_rede / "selecionadas.txt"


            metricas, uf = executar_experimento(rede, saida)

            resultados.append(metricas)

            exibir_resultados(metricas)

            # Evita imprimir milhares de conexões no terminal.
            if metricas["municipios"] <= 100:
                exibir_conexoes(saida)

            print("\nConexões salvas em:", saida)
            print(
                "Histórico salvo em:",
                pasta_rede / "historico.txt"
        )

            if not metricas["rede_conectada"]:
                exibir_grupos(uf, metricas["municipios"])

            if args.consultar:

                consultar_conectividade(
                    uf, metricas["municipios"]
                )

        salvar_metricas(
            pasta / "metricas.csv",
            resultados
        )

        print("\nResultados salvos em:", pasta)

    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()