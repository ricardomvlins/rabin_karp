"""
Script de testes do Rabin-Karp em Python.

Gera resultados em Markdown com 30 rodadas para cada tamanho de entrada e cenario:
melhor caso, caso medio e pior caso.
"""

import random
import statistics
import time
from pathlib import Path

from algoritmo import rabin_karp_count

TAMANHOS = {
    "pequena": 2_000,
    "media": 20_000,
    "grande": 100_000,
}

TAMANHO_PADRAO = 16
RODADAS = 30
ALFABETO = "ACGT"


def gerar_entrada(cenario: str, n: int, m: int, rodada: int) -> tuple[str, str]:
    if cenario == "melhor":
        # O padrao nunca aparece e as hashes dificilmente coincidem.
        return "A" * n, "B" * m

    if cenario == "medio":
        rng = random.Random(10_000 + n + rodada)
        texto = "".join(rng.choice(ALFABETO) for _ in range(n))
        padrao = "".join(rng.choice(ALFABETO) for _ in range(m))
        return texto, padrao

    if cenario == "pior":
        # Todas as janelas possuem a mesma sequencia de caracteres do padrao.
        # Como o algoritmo conta todas as ocorrencias, ele faz verificacao caractere a caractere em quase todas as posicoes.
        return "A" * n, "A" * m

    raise ValueError(f"Cenario desconhecido: {cenario}")


def medir(texto: str, padrao: str) -> tuple[int, float]:
    inicio = time.perf_counter()
    ocorrencias = rabin_karp_count(texto, padrao)
    fim = time.perf_counter()
    return ocorrencias, fim - inicio


def escrever_markdown(saida: Path, linhas: list[dict[str, object]]) -> None:
    campos = ["linguagem", "cenario", "tamanho_nome", "n", "m", "rodada", "ocorrencias", "tempo_segundos"]
    alinhamento = ["---", "---", "---", "---:", "---:", "---:", "---:", "---:"]

    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write("| " + " | ".join(campos) + " |\n")
        arquivo.write("| " + " | ".join(alinhamento) + " |\n")
        for linha in linhas:
            arquivo.write("| " + " | ".join(str(linha[campo]) for campo in campos) + " |\n")


def executar(saida: Path) -> None:
    linhas = []
    for cenario in ["melhor", "medio", "pior"]:
        for nome_tamanho, n in TAMANHOS.items():
            tempos = []
            for rodada in range(1, RODADAS + 1):
                texto, padrao = gerar_entrada(cenario, n, TAMANHO_PADRAO, rodada)
                ocorrencias, tempo = medir(texto, padrao)
                tempos.append(tempo)
                linhas.append({
                    "linguagem": "Python",
                    "cenario": cenario,
                    "tamanho_nome": nome_tamanho,
                    "n": n,
                    "m": TAMANHO_PADRAO,
                    "rodada": rodada,
                    "ocorrencias": ocorrencias,
                    "tempo_segundos": f"{tempo:.10f}",
                })
            media = statistics.mean(tempos)
            desvio = statistics.stdev(tempos) if len(tempos) > 1 else 0.0
            print(f"Python | {cenario:6s} | {nome_tamanho:7s} | media={media:.8f}s | desvio={desvio:.8f}s")

    escrever_markdown(saida, linhas)


if __name__ == "__main__":
    executar(Path("../dados/resultados_python.md"))
