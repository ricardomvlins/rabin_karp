"""
Implementacao do algoritmo Rabin-Karp em Python puro.

O algoritmo procura todas as ocorrencias de um padrao dentro de um texto.
Foi usada somente a biblioteca padrao da linguagem nos testes.
"""

BASE = 256
MOD = 1_000_000_007


def rabin_karp_count(texto: str, padrao: str) -> int:
    """Retorna a quantidade de ocorrencias exatas de padrao em texto."""
    n = len(texto)
    m = len(padrao)

    if m == 0 or n == 0 or m > n:
        return 0

    # BASE^(m-1) % MOD, usado para remover o caractere mais antigo da janela.
    fator = 1
    for _ in range(m - 1):
        fator = (fator * BASE) % MOD

    hash_padrao = 0
    hash_janela = 0

    for i in range(m):
        hash_padrao = (BASE * hash_padrao + ord(padrao[i])) % MOD
        hash_janela = (BASE * hash_janela + ord(texto[i])) % MOD

    ocorrencias = 0

    for inicio in range(n - m + 1):
        if hash_padrao == hash_janela:
            igual = True
            for j in range(m):
                if texto[inicio + j] != padrao[j]:
                    igual = False
                    break
            if igual:
                ocorrencias += 1

        if inicio < n - m:
            hash_janela = (
                BASE * (hash_janela - ord(texto[inicio]) * fator)
                + ord(texto[inicio + m])
            ) % MOD

    return ocorrencias
