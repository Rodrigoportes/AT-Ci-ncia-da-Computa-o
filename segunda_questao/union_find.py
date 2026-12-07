# Representa componentes por árvores de pais, com compressão de caminho e união por tamanho.
class UnionFind:

    # Inicializa cada município como seu próprio representante e com tamanho 1. A posição zero
    # não é usada; grupos começa com N.
    def __init__(self, quantidade):
        self.pai = list(range(quantidade + 1))
        self.tamanho = [1] * (quantidade + 1)
        self.grupos = quantidade

    # Busca recursivamente a raiz do município e atualiza os pais no caminho para apontar
    # diretamente para ela. A compressão acelera consultas futuras.
    def encontrar(self, municipio):
        if self.pai[municipio] != municipio:
            self.pai[municipio] = self.encontrar(
                self.pai[municipio]
            )

        return self.pai[municipio]

    # Busca as duas raízes. Se forem iguais, retorna False, pois a ligação seria redundante.
    # Caso contrário, liga a árvore menor à maior, atualiza tamanho e reduz o número de grupos;
    # retorna True.
    def unir(self, origem, destino):
        raiz_origem = self.encontrar(origem)
        raiz_destino = self.encontrar(destino)

        if raiz_origem == raiz_destino:
            return False

        if self.tamanho[raiz_origem] < self.tamanho[raiz_destino]:
            raiz_origem, raiz_destino = raiz_destino, raiz_origem

        self.pai[raiz_destino] = raiz_origem
        self.tamanho[raiz_origem] += self.tamanho[raiz_destino]
        self.grupos -= 1

        return True

    # Retorna True quando os dois municípios têm a mesma raiz, ou seja, pertencem à mesma
    # componente.
    def conectados(self, origem, destino):
        return self.encontrar(origem) == self.encontrar(destino)