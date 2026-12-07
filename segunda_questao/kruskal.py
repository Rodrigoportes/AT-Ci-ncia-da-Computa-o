# Algoritmo de Kruskal para obter uma árvore geradora mínima ou, se inviável conectar tudo, uma
# floresta geradora mínima.

from union_find import UnionFind


# Inicializa o Union-Find e ordena as arestas por custo crescente com sorted. Seleciona uma
# aresta somente se unir grupos distintos, evitando ciclos, e acumula seu custo. Encerra cedo se
# restar um grupo; caso contrário percorre todas as arestas. Retorna a lista selecionada, custo
# e estrutura para consultas. A ordenação domina o tempo: O(M log M), além da inicialização O(N)
# e operações eficientes de união.
def kruskal(municipios, conexoes):
    uf = UnionFind(municipios)

    selecionadas = []
    custo_total = 0

    conexoes_ordenadas = sorted(
        conexoes,
        key=lambda conexao: conexao[2]
    )

    for origem, destino, custo in conexoes_ordenadas:

        if uf.unir(origem, destino):
            selecionadas.append((origem, destino, custo))
            custo_total += custo

        if uf.grupos == 1:
            break

    return selecionadas, custo_total, uf