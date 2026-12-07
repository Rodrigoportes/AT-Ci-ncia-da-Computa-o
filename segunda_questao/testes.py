# Testes automatizados de correção do Union-Find, Kruskal e leitura/gravação de arquivos.

import unittest
import tempfile
from pathlib import Path

from union_find import UnionFind
from kruskal import kruskal
from arquivos import ler_rede, salvar_conexoes


# Agrupa nove casos de teste independentes, executados pelo unittest.
class Testes(unittest.TestCase):

    # Confere grupos iniciais, uniões válidas, rejeição de união redundante e consultas de
    # conectividade.
    def test_union_find(self):
        uf = UnionFind(5)

        self.assertEqual(uf.grupos, 5)

        self.assertTrue(uf.unir(1, 2))
        self.assertTrue(uf.unir(2, 3))
        self.assertFalse(uf.unir(1, 3))

        self.assertTrue(uf.conectados(1, 3))
        self.assertFalse(uf.conectados(1, 5))

        self.assertEqual(uf.grupos, 3)

    # Verifica que quatro municípios são conectados por três arestas com custo mínimo esperado
    # de 9.
    def test_rede_conectada(self):
        conexoes = [
            (1, 2, 4),
            (1, 3, 2),
            (2, 4, 3),
            (3, 4, 6),
            (1, 4, 9)
        ]

        selecionadas, custo, uf = kruskal(4, conexoes)

        self.assertEqual(len(selecionadas), 3)
        self.assertEqual(custo, 9)
        self.assertEqual(uf.grupos, 1)

    # Confere que duas componentes permanecem separadas e que a floresta tem três arestas e
    # custo 10.
    def test_rede_desconectada(self):
        conexoes = [
            (1, 2, 3),
            (2, 3, 5),
            (4, 5, 2)
        ]

        selecionadas, custo, uf = kruskal(5, conexoes)

        self.assertEqual(len(selecionadas), 3)
        self.assertEqual(custo, 10)
        self.assertEqual(uf.grupos, 2)

        self.assertTrue(uf.conectados(1, 3))
        self.assertFalse(uf.conectados(1, 5))

    # Verifica que empates de custo não impedem a seleção de uma árvore mínima com três arestas
    # e custo 15.
    def test_custos_iguais(self):
        conexoes = [
            (1, 2, 5),
            (2, 3, 5),
            (3, 4, 5),
            (4, 1, 5)
        ]

        selecionadas, custo, uf = kruskal(4, conexoes)

        self.assertEqual(len(selecionadas), 3)
        self.assertEqual(custo, 15)
        self.assertEqual(uf.grupos, 1)

    # Confere que ligações repetidas ou invertidas não geram ciclos e que a alternativa mais
    # barata é selecionada.
    def test_conexoes_duplicadas(self):
        conexoes = [
            (1, 2, 10),
            (1, 2, 3),
            (2, 1, 3),
            (2, 3, 4)
        ]

        selecionadas, custo, uf = kruskal(3, conexoes)

        self.assertEqual(len(selecionadas), 2)
        self.assertEqual(custo, 7)
        self.assertEqual(uf.grupos, 1)

    # Confere que uma ligação de um município consigo mesmo não é selecionada, mesmo sendo a
    # mais barata.
    def test_autolaco(self):
        conexoes = [
            (1, 1, 1),
            (1, 2, 5),
            (2, 3, 6)
        ]

        selecionadas, custo, uf = kruskal(3, conexoes)

        self.assertEqual(len(selecionadas), 2)
        self.assertEqual(custo, 11)
        self.assertEqual(uf.grupos, 1)

    # Verifica que um município sem ligações permanece em um grupo separado.
    def test_municipio_isolado(self):
        conexoes = [
            (1, 2, 3),
            (2, 3, 4)
        ]

        selecionadas, custo, uf = kruskal(4, conexoes)

        self.assertEqual(len(selecionadas), 2)
        self.assertEqual(custo, 7)
        self.assertEqual(uf.grupos, 2)

        self.assertFalse(uf.conectados(1, 4))

    # Confere que uma rede sem arestas mantém todos os municípios isolados e tem custo zero.
    def test_sem_conexoes(self):
        selecionadas, custo, uf = kruskal(4, [])

        self.assertEqual(len(selecionadas), 0)
        self.assertEqual(custo, 0)
        self.assertEqual(uf.grupos, 4)

    # Cria uma rede temporária, lê, processa e grava as arestas. Confere custo, conectividade e
    # conteúdo exato do TXT de saída.
    def test_arquivos(self):
        with tempfile.TemporaryDirectory() as pasta:

            entrada = Path(pasta) / "rede.txt"
            saida = Path(pasta) / "selecionadas.txt"

            entrada.write_text(
                "3 3\n"
                "1 2 5\n"
                "2 3 2\n"
                "1 3 10\n",
                encoding="utf-8"
            )

            municipios, conexoes = ler_rede(entrada)

            self.assertEqual(municipios, 3)
            self.assertEqual(len(conexoes), 3)

            selecionadas, custo, uf = kruskal(
                municipios, conexoes
            )

            salvar_conexoes(saida, selecionadas)

            self.assertEqual(custo, 7)
            self.assertEqual(uf.grupos, 1)

            self.assertEqual(
                saida.read_text(encoding="utf-8"),
                "2 3 2\n1 2 5\n"
            )


# Executa este ponto de entrada apenas quando o arquivo é chamado diretamente.
if __name__ == "__main__":
    unittest.main()