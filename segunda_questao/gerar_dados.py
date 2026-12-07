# Gera redes sintéticas reproduzíveis; o algoritmo também aceita redes externas.

import random
import argparse


# Fixa a semente e escreve N e M. Cria uma cadeia de ligações consecutivas para garantir
# conectividade dentro de cada grupo. Se desconectada, divide os municípios em dois grupos sem
# ligações entre eles. Completa M com conexões aleatórias internas e custos de 1 a 1000; pode
# gerar duplicatas e autolaços.
def gerar_rede(municipios, conexoes, caminho, desconectada):
    random.seed(42)

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"{municipios} {conexoes}\n")

        geradas = 0

        if desconectada:
            grupos = [
                (1, municipios // 2),
                (municipios // 2 + 1, municipios)
            ]
        else:
            grupos = [(1, municipios)]

        for inicio, fim in grupos:
            for municipio in range(inicio, fim):
                custo = random.randint(1, 1000)

                arquivo.write(
                    f"{municipio} {municipio + 1} {custo}\n"
                )

                geradas += 1

        while geradas < conexoes:
            inicio, fim = random.choice(grupos)

            origem = random.randint(inicio, fim)
            destino = random.randint(inicio, fim)
            custo = random.randint(1, 1000)

            arquivo.write(f"{origem} {destino} {custo}\n")

            geradas += 1


# Recebe quantidades, caminho e opção de rede desconectada pelo terminal. Exige pelo menos dois
# municípios e arestas suficientes para as cadeias iniciais (N-1 ou N-2). Chama o gerador.
def main():
    parser = argparse.ArgumentParser(
        description="Gerador de dados - Operação Conecta Brasil"
    )

    parser.add_argument("--municipios", type=int, default=100)
    parser.add_argument("--conexoes", type=int, default=500)
    parser.add_argument("--saida", default="rede.txt")
    parser.add_argument("--desconectada", action="store_true")

    args = parser.parse_args()

    if args.municipios < 2:
        parser.error("Informe pelo menos dois municípios.")

    minimo = args.municipios - 1

    if args.desconectada:
        minimo = args.municipios - 2

    if args.conexoes < minimo:
        parser.error("Quantidade insuficiente de conexões.")

    gerar_rede(
        args.municipios,
        args.conexoes,
        args.saida,
        args.desconectada
    )

    print("Arquivo gerado com sucesso!")


# Executa este ponto de entrada apenas quando o arquivo é chamado diretamente.
if __name__ == "__main__":
    main()