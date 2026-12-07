# SQLite guarda o histórico exato em disco; o Bloom Filter apenas faz a triagem.

import sqlite3


# Lê um identificador por vez, sem carregar todo o TXT na memória. Aceita BOM UTF-8 e remove
# somente a quebra de linha, preservando espaços e zeros.
def ler_identificadores(caminho):
    with open(caminho, encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            yield linha.rstrip("\n")


# Abre o SQLite e cria uma tabela indexada pela chave primária textual. WITHOUT ROWID evita uma
# estrutura de identificação adicional. Limpa o histórico anterior para não misturar execuções e
# retorna a conexão.
def criar_banco(caminho):
    banco = sqlite3.connect(caminho)

    banco.execute(
        "CREATE TABLE IF NOT EXISTS historico "
        "(identificador TEXT PRIMARY KEY) WITHOUT ROWID"
    )

    banco.execute("DELETE FROM historico")
    banco.commit()

    return banco


# Insere os identificadores em uma transação usando executemany e um gerador. INSERT OR IGNORE
# ignora duplicatas da chave primária; os parâmetros SQL evitam interpretar o identificador como
# comando.
def inserir_historico(banco, caminho):
    with banco:
        banco.executemany(
            "INSERT OR IGNORE INTO historico VALUES (?)",
            (
                (identificador,)
                for identificador in ler_identificadores(caminho)
            )
        )


# Consulta a chave primária no banco e retorna True se houver registro. É a confirmação exata
# dos candidatos apontados pelo filtro.
def existe(banco, identificador):
    resultado = banco.execute(
        "SELECT 1 FROM historico WHERE identificador = ?",
        (identificador,)
    ).fetchone()

    return resultado is not None