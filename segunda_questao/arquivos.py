# Lê N e M no cabeçalho e depois triplas origem, destino e custo.
# Valida quantidade, municípios de 1 a N e custos positivos.
# Preserva duplicatas e autolaços para o Kruskal tratar.
def ler_rede(caminho):
    with open(caminho, "r", encoding="utf-8-sig") as arquivo:
        municipios, quantidade = map(int, arquivo.readline().split())

        if municipios <= 0 or quantidade < 0:
            raise ValueError("Cabeçalho inválido.")

        conexoes = []

        for linha in arquivo:
            if not linha.strip():
                continue

            origem, destino, custo = map(int, linha.split())

            if not 1 <= origem <= municipios:
                raise ValueError("Município de origem inválido.")

            if not 1 <= destino <= municipios:
                raise ValueError("Município de destino inválido.")

            if custo <= 0:
                raise ValueError("O custo deve ser positivo.")

            conexoes.append((origem, destino, custo))

        if len(conexoes) != quantidade:
            raise ValueError("Quantidade de conexões incorreta.")

    return municipios, conexoes


# Salva as conexões selecionadas na ordem de seleção do Kruskal.
def salvar_conexoes(caminho, conexoes):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        for origem, destino, custo in conexoes:
            arquivo.write(f"{origem} {destino} {custo}\n")


# Registra cada conexão selecionada e a evolução dos grupos.
# Cada conexão aceita pelo Kruskal une dois grupos distintos,
# reduzindo em uma unidade a quantidade de grupos independentes.
def salvar_historico(caminho, municipios, conexoes):
    grupos = municipios

    with open(caminho, "w", encoding="utf-8") as arquivo:
        for origem, destino, custo in conexoes:
            grupos -= 1

            arquivo.write(f"Conexão: {origem} - {destino}\n")
            arquivo.write(f"Custo: {custo}\n")
            arquivo.write(f"Grupos independentes restantes: {grupos}\n\n")