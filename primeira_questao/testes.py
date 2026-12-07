# Testes automatizados da Operação Sentinela.
# Utiliza arquivos temporários, sem depender
# dos dados gerados manualmente.

import unittest
import tempfile

from pathlib import Path
from contextlib import closing

from bloom_filter import BloomFilter

from banco_dados import (
    criar_banco,
    inserir_historico,
    ler_identificadores
)

from main import classificar

from experimentos import (
    processar,
    validar,
    iniciar_metricas,
    atualizar_metricas,
    finalizar_metricas
)


# Agrupa os testes executados pelo unittest.
class Testes(unittest.TestCase):

    # Verifica a integração entre o Bloom Filter,
    # o banco de dados e o processamento das consultas.
    def test_integracao(self):

        conhecidos = [
            "ABC",
            "abc",
            "001",
            "1",
            "你好",
            "😀",
            " x ",
            "a\tb",
            "usuário",
            "ID@123#",
            ""
        ]

        desconhecidos = [
            "Abc",
            "0001",
            "x",
            "未知",
            "usuario",
            "z" * 10000
        ]

        with tempfile.TemporaryDirectory() as pasta:

            historico = Path(pasta) / "historico.txt"
            consultas = Path(pasta) / "consultas.txt"
            saida = Path(pasta) / "resultados.csv"

            historico.write_text(
                "\n".join(conhecidos + ["ABC"]) + "\n",
                encoding="utf-8"
            )

            consultas.write_text(
                "\n".join(
                    conhecidos + desconhecidos
                ) + "\n",
                encoding="utf-8"
            )

            with closing(
                criar_banco(Path(pasta) / "teste.sqlite")
            ) as banco:

                inserir_historico(banco, historico)

                for taxa in [0.05, 0.01, 0.001]:

                    filtro = BloomFilter(
                        len(conhecidos), taxa
                    )

                    for item in ler_identificadores(
                        historico
                    ):
                        filtro.inserir(item)

                    # Verifica a ausência de falsos negativos.
                    for item in conhecidos:

                        self.assertTrue(
                            filtro.consultar(item)
                        )

                    metricas = processar(
                        filtro,
                        banco,
                        consultas,
                        saida,
                        classificar
                    )

                    self.assertEqual(
                        metricas["conhecidos"],
                        len(conhecidos)
                    )

                    self.assertEqual(
                        metricas["desconhecidos"],
                        len(desconhecidos)
                    )

                    self.assertEqual(
                        metricas["total"],
                        len(conhecidos + desconhecidos)
                    )

                    # Confere os resultados diretamente
                    # no banco de dados.
                    self.assertEqual(
                        validar(banco, saida),
                        0
                    )


    # Verifica se os contadores são atualizados
    # corretamente para cada classificação.
    def test_metricas(self):

        metricas = iniciar_metricas()

        atualizar_metricas(
            metricas, "DISPENSADA"
        )

        atualizar_metricas(
            metricas, "ENCONTRADO"
        )

        atualizar_metricas(
            metricas, "NÃO_ENCONTRADO"
        )

        finalizar_metricas(metricas)

        self.assertEqual(metricas["total"], 3)

        self.assertEqual(metricas["dispensadas"], 1)

        self.assertEqual(metricas["verificacoes"], 2)

        self.assertEqual(metricas["conhecidos"], 1)

        self.assertEqual(metricas["desconhecidos"], 2)

        self.assertEqual(metricas["falsos_positivos"], 1)

        self.assertEqual(metricas["taxa_observada"], 0.5)


    # Verifica o comportamento quando nenhuma
    # consulta foi realizada.
    def test_metricas_vazias(self):

        metricas = iniciar_metricas()

        finalizar_metricas(metricas)

        self.assertEqual(metricas["total"], 0)

        self.assertEqual(metricas["desconhecidos"], 0)

        self.assertIsNone(metricas["taxa_observada"])


    # Verifica o comportamento quando todos
    # os identificadores são conhecidos.
    def test_apenas_conhecidos(self):

        metricas = iniciar_metricas()

        atualizar_metricas(
            metricas, "ENCONTRADO"
        )

        finalizar_metricas(metricas)

        self.assertEqual(metricas["conhecidos"], 1)

        self.assertEqual(metricas["desconhecidos"], 0)

        self.assertEqual(metricas["falsos_positivos"], 0)

        self.assertIsNone(metricas["taxa_observada"])


# Executa os testes quando o arquivo
# é chamado diretamente.
if __name__ == "__main__":
    unittest.main()