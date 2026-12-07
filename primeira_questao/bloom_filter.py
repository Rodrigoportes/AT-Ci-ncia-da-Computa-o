# Implementação própria do Bloom Filter: estrutura compacta e probabilística para testar
# pertinência.

import hashlib
import math


# Mantém um vetor de bits e usa as mesmas funções hash na inserção e na consulta. Um resultado
# positivo precisa de confirmação no banco.
class BloomFilter:

    # Recebe a quantidade prevista e a taxa desejada de falsos positivos (fração entre 0 e 1).
    # Calcula m = ceil(-n ln(p)/(ln(2))²) e k ≈ (m/n) ln(2). O bytearray reserva ceil(m/8)
    # bytes, pois cada byte contém oito bits.
    def __init__(self, quantidade, taxa):

        if quantidade <= 0 or not 0 < taxa < 1:
            raise ValueError(
                "Quantidade positiva e taxa entre 0 e 1 são necessárias."
            )

        self.m = math.ceil(
            -quantidade * math.log(taxa) / math.log(2)**2
        )

        self.k = max(
            1,
            round(self.m / quantidade * math.log(2))
        )

        self.bits = bytearray((self.m + 7) // 8)


    # Converte o identificador em UTF-8 e calcula k hashes SHA-256 com prefixos distintos.
    # Converte cada digest em inteiro e usa o resto da divisão por m para obter um índice
    # válido. yield entrega as posições sob demanda.
    def posicoes(self, identificador):

        dados = identificador.encode("utf-8")

        for i in range(self.k):

            resumo = hashlib.sha256(
                str(i).encode() + b":" + dados
            ).digest()

            yield int.from_bytes(resumo, "big") % self.m


    # Marca cada posição calculada. pos // 8 identifica o byte e pos % 8 identifica o bit; a
    # operação OR com uma máscara liga esse bit sem apagar os demais.
    def inserir(self, identificador):

        for pos in self.posicoes(identificador):

            self.bits[pos // 8] |= 1 << (pos % 8)


    # Verifica os mesmos bits com uma máscara AND. Se algum estiver zerado, o item não foi
    # inserido; se todos estiverem ligados, ele pode existir. Colisões podem gerar falsos
    # positivos, mas não falsos negativos em um filtro corretamente preenchido.
    def consultar(self, identificador):

        for pos in self.posicoes(identificador):

            if not self.bits[pos // 8] & (1 << (pos % 8)):
                return False

        return True