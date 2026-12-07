# Gera arquivos sintéticos reproduzíveis para testes; não é necessário para consultar arquivos
# fornecidos pelo professor.

import random
import argparse


# Transforma um número em texto usando um dos 14 formatos, escolhido pelo resto da divisão.
# Exercita diferenças de caixa, zeros, espaços, acentos, símbolos e Unicode.
def gerar_identificador(numero):
    formatos = [
        f"USR-{numero:08X}",
        str(numero),
        f"{numero:012d}",
        f"ABC{numero}",
        f"abc{numero}",
        f"AbC{numero}",
        f"ID@{numero}#",
        f"usuario{numero}@email.com",
        f"usuário{numero}",
        f"usuario {numero}",
        f"IDENTIFICADOR-{numero:020d}",
        f"你好-{numero}",
        f"😀-{numero}",
        f" usuario{numero} "
    ]

    return formatos[numero % len(formatos)]


# Escreve os identificadores de 0 até quantidade - 1, um por linha, sem guardar a lista inteira
# em memória.
def gerar_historico(quantidade, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        for i in range(quantidade):
            identificador = gerar_identificador(i)
            arquivo.write(identificador + "\n")


# Sorteia números do histórico com probabilidade de 10% e da faixa seguinte com 90%. A proporção
# é aproximada e pode haver consultas repetidas. Escreve cada identificador no TXT.
def gerar_consultas(quantidade, total_historico, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        for i in range(quantidade):

            if random.random() < 0.1:
                numero = random.randrange(total_historico)
            else:
                numero = random.randrange(
                    total_historico,
                    total_historico * 2
                )

            identificador = gerar_identificador(numero)
            arquivo.write(identificador + "\n")


# Define argumentos de terminal, valida quantidades e nomes de arquivos, fixa a semente
# aleatória para repetir experimentos e chama as duas funções de geração. Os padrões são 2
# milhões de registros e 500 mil consultas.
def main():
    parser = argparse.ArgumentParser(
        description="Gerador de dados para a Operação Sentinela"
    )

    parser.add_argument(
        "--registros", type=int, default=2_000_000
    )

    parser.add_argument(
        "--consultas", type=int, default=500_000
    )

    parser.add_argument(
        "--historico", default="historico.txt"
    )

    parser.add_argument(
        "--saida", default="consultas.txt"
    )

    args = parser.parse_args()

    if args.registros <= 0 or args.consultas < 0:
        parser.error("Quantidades inválidas.")

    if args.historico == args.saida:
        parser.error("Os arquivos devem ter nomes diferentes.")

    random.seed(42)

    gerar_historico(args.registros, args.historico)

    gerar_consultas(
        args.consultas,
        args.registros,
        args.saida
    )

    print("Arquivos gerados com sucesso!")


# Executa este ponto de entrada apenas quando o arquivo é chamado diretamente.
if __name__ == "__main__":
    main()