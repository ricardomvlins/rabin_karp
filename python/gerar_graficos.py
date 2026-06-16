"""
Gera os graficos do experimento Rabin-Karp a partir de dados em Markdown.

Dependencia para graficos:
    pip install pillow
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados" / "resultados_resumo.md"
SAIDA = RAIZ / "graficos"

LARGURA = 1600
ALTURA = 1000
MARGEM_ESQ = 150
MARGEM_DIR = 80
MARGEM_SUP = 95
MARGEM_INF = 130

CORES = {
    "python": (31, 119, 180),
    "python_medio": (255, 127, 14),
    "python_pior": (44, 160, 44),
    "c": (44, 160, 44),
    "c_melhor": (214, 39, 40),
    "c_medio": (148, 103, 189),
    "c_pior": (140, 86, 75),
    "teorica_python": (255, 127, 14),
    "teorica_c": (214, 39, 40),
    "texto": (20, 20, 20),
    "grade": (215, 215, 215),
    "borda": (0, 0, 0),
}


def fonte(tamanho: int, negrito: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    nomes = ["arialbd.ttf" if negrito else "arial.ttf", "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for nome in nomes:
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


FONTE_TITULO = fonte(38)
FONTE_EIXO = fonte(30)
FONTE_TICK = fonte(24)
FONTE_LEGENDA = fonte(28)


def partes_tabela(linha: str) -> list[str]:
    return [parte.strip() for parte in linha.strip().strip("|").split("|")]


def ler_tabela_markdown(caminho: Path) -> list[dict[str, str]]:
    linhas = [linha.strip() for linha in caminho.read_text(encoding="utf-8").splitlines() if linha.strip().startswith("|")]
    if len(linhas) < 3:
        raise ValueError(f"Tabela Markdown vazia ou invalida: {caminho}")

    cabecalho = partes_tabela(linhas[0])
    registros = []
    for linha in linhas[2:]:
        valores = partes_tabela(linha)
        if len(valores) == len(cabecalho):
            registros.append(dict(zip(cabecalho, valores)))
    return registros


def numero(valor: str) -> float:
    return float(valor.replace(",", "."))


def log10(valor: float) -> float:
    return math.log10(max(valor, 1e-20))


class Grafico:
    def __init__(self, titulo: str, xs: list[float], ys: list[float]) -> None:
        self.imagem = Image.new("RGB", (LARGURA, ALTURA), "white")
        self.draw = ImageDraw.Draw(self.imagem)
        self.titulo = titulo
        self.x_min = 10 ** (math.floor(log10(min(xs))) - 0.05)
        self.x_max = 10 ** (math.ceil(log10(max(xs))) + 0.05)
        self.y_min = 10 ** (math.floor(log10(min(ys))) - 0.15)
        self.y_max = 10 ** (math.ceil(log10(max(ys))) + 0.15)

    def x(self, valor: float) -> float:
        largura_plot = LARGURA - MARGEM_ESQ - MARGEM_DIR
        return MARGEM_ESQ + (log10(valor) - log10(self.x_min)) / (log10(self.x_max) - log10(self.x_min)) * largura_plot

    def y(self, valor: float) -> float:
        altura_plot = ALTURA - MARGEM_SUP - MARGEM_INF
        return MARGEM_SUP + (log10(self.y_max) - log10(valor)) / (log10(self.y_max) - log10(self.y_min)) * altura_plot

    def moldura(self) -> None:
        d = self.draw
        esquerda, topo = MARGEM_ESQ, MARGEM_SUP
        direita, baixo = LARGURA - MARGEM_DIR, ALTURA - MARGEM_INF

        d.rectangle([esquerda, topo, direita, baixo], outline=CORES["borda"], width=2)

        for potencia in range(math.floor(log10(self.y_min)), math.ceil(log10(self.y_max)) + 1):
            valor = 10.0 ** potencia
            if self.y_min <= valor <= self.y_max:
                y = self.y(valor)
                d.line([esquerda, y, direita, y], fill=CORES["grade"], width=1)
                d.line([esquerda - 10, y, esquerda, y], fill=CORES["borda"], width=2)
                d.text((esquerda - 22, y), f"10^{potencia}", fill=CORES["texto"], font=FONTE_TICK, anchor="rm")

        for valor, rotulo in [(2000, "2.000"), (20000, "20.000"), (100000, "100.000")]:
            if self.x_min <= valor <= self.x_max:
                x = self.x(valor)
                d.line([x, baixo, x, baixo + 10], fill=CORES["borda"], width=2)
                d.text((x, baixo + 24), rotulo, fill=CORES["texto"], font=FONTE_TICK, anchor="mt")

        d.text((LARGURA / 2, 45), self.titulo, fill=CORES["texto"], font=FONTE_TITULO, anchor="mm")
        d.text((LARGURA / 2, ALTURA - 38), "Tamanho da entrada (n)", fill=CORES["texto"], font=FONTE_EIXO, anchor="mm")
        self.texto_rotacionado("Tempo medio (segundos)", (45, ALTURA / 2), 90)

    def texto_rotacionado(self, texto: str, centro: tuple[float, float], angulo: int) -> None:
        bbox = self.draw.textbbox((0, 0), texto, font=FONTE_EIXO)
        largura = bbox[2] - bbox[0] + 20
        altura = bbox[3] - bbox[1] + 20
        camada = Image.new("RGBA", (largura, altura), (255, 255, 255, 0))
        draw_camada = ImageDraw.Draw(camada)
        draw_camada.text((largura / 2, altura / 2), texto, fill=CORES["texto"], font=FONTE_EIXO, anchor="mm")
        rotacionada = camada.rotate(angulo, expand=True)
        x = int(centro[0] - rotacionada.width / 2)
        y = int(centro[1] - rotacionada.height / 2)
        self.imagem.paste(rotacionada, (x, y), rotacionada)

    def linha(self, pontos: list[tuple[float, float]], cor: tuple[int, int, int], largura: int = 4, tracejada: bool = False) -> None:
        pixels = [(self.x(x), self.y(y)) for x, y in pontos]
        for inicio, fim in zip(pixels, pixels[1:]):
            if tracejada:
                self.linha_tracejada(inicio, fim, cor, largura)
            else:
                self.draw.line([inicio, fim], fill=cor, width=largura)

    def linha_tracejada(self, inicio: tuple[float, float], fim: tuple[float, float], cor: tuple[int, int, int], largura: int) -> None:
        x1, y1 = inicio
        x2, y2 = fim
        dx, dy = x2 - x1, y2 - y1
        distancia = math.hypot(dx, dy)
        if distancia == 0:
            return

        dash, gap = 18, 12
        avancado = 0.0
        while avancado < distancia:
            fim_dash = min(avancado + dash, distancia)
            ax = x1 + dx * (avancado / distancia)
            ay = y1 + dy * (avancado / distancia)
            bx = x1 + dx * (fim_dash / distancia)
            by = y1 + dy * (fim_dash / distancia)
            self.draw.line([(ax, ay), (bx, by)], fill=cor, width=largura)
            avancado += dash + gap

    def marcador(self, x: float, y: float, cor: tuple[int, int, int], forma: str = "circulo", tamanho: int = 10) -> None:
        px, py = self.x(x), self.y(y)
        r = tamanho
        d = self.draw
        if forma == "quadrado":
            d.rectangle([px - r, py - r, px + r, py + r], fill=cor, outline="white", width=2)
        elif forma == "diamante":
            d.polygon([(px, py - r), (px + r, py), (px, py + r), (px - r, py)], fill=cor, outline="white")
        elif forma == "triangulo":
            d.polygon([(px, py - r), (px + r, py + r), (px - r, py + r)], fill=cor, outline="white")
        else:
            d.ellipse([px - r, py - r, px + r, py + r], fill=cor, outline="white", width=2)

    def legenda(self, entradas: list[dict[str, object]]) -> None:
        x0, y0 = MARGEM_ESQ + 15, MARGEM_SUP + 15
        largura = max(420, max(self.draw.textlength(str(e["rotulo"]), font=FONTE_LEGENDA) for e in entradas) + 150)
        altura = 24 + 42 * len(entradas)
        self.draw.rounded_rectangle([x0, y0, x0 + largura, y0 + altura], radius=8, fill=(250, 250, 250), outline=(210, 210, 210), width=2)
        for i, entrada in enumerate(entradas):
            y = y0 + 30 + i * 42
            cor = entrada["cor"]
            tracejada = bool(entrada.get("tracejada", False))
            forma = str(entrada.get("forma", "circulo"))
            if tracejada:
                self.linha_tracejada((x0 + 18, y), (x0 + 88, y), cor, 4)
            else:
                self.draw.line([(x0 + 18, y), (x0 + 88, y)], fill=cor, width=4)
                self._marcador_legenda(x0 + 53, y, cor, forma)
            self.draw.text((x0 + 110, y), str(entrada["rotulo"]), fill=CORES["texto"], font=FONTE_LEGENDA, anchor="lm")

    def _marcador_legenda(self, px: float, py: float, cor: tuple[int, int, int], forma: str) -> None:
        r = 10
        d = self.draw
        if forma == "quadrado":
            d.rectangle([px - r, py - r, px + r, py + r], fill=cor, outline="white", width=2)
        elif forma == "diamante":
            d.polygon([(px, py - r), (px + r, py), (px, py + r), (px - r, py)], fill=cor, outline="white")
        elif forma == "triangulo":
            d.polygon([(px, py - r), (px + r, py + r), (px - r, py + r)], fill=cor, outline="white")
        else:
            d.ellipse([px - r, py - r, px + r, py + r], fill=cor, outline="white", width=2)

    def salvar(self, caminho: Path) -> None:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        self.imagem.save(caminho)


def pontos(registros: list[dict[str, str]], linguagem: str, cenario: str) -> list[tuple[float, float, float]]:
    filtrados = [
        (numero(r["n"]), numero(r["media_segundos"]), numero(r["m"]))
        for r in registros
        if r["linguagem"] == linguagem and r["cenario"] == cenario
    ]
    return sorted(filtrados)


def curva_teorica(pontos_medidos: list[tuple[float, float, float]], cenario: str) -> list[tuple[float, float]]:
    fatores = []
    tempos = []
    for n, tempo, m in pontos_medidos:
        fator = n * m if cenario == "pior" else n + m
        fatores.append(fator)
        tempos.append(tempo)

    escala = sum(t * f for t, f in zip(tempos, fatores)) / sum(f * f for f in fatores)
    return [(n, escala * (n * m if cenario == "pior" else n + m)) for n, _, m in pontos_medidos]


def desenhar_cenario(registros: list[dict[str, str]], cenario: str, nome_arquivo: str) -> None:
    titulo = f"Rabin-Karp - {cenario} caso: tempo medido x curva teorica"
    if cenario == "medio":
        titulo = "Rabin-Karp - caso medio: tempo medido x curva teorica"
    if cenario == "pior":
        titulo = "Rabin-Karp - pior caso: tempo medido x curva teorica"
    if cenario == "melhor":
        titulo = "Rabin-Karp - melhor caso: tempo medido x curva teorica"

    python = pontos(registros, "Python", cenario)
    c = pontos(registros, "C", cenario)
    teoria_python = curva_teorica(python, cenario)
    teoria_c = curva_teorica(c, cenario)
    ys = [tempo for _, tempo, _ in python + c] + [tempo for _, tempo in teoria_python + teoria_c]
    xs = [n for n, _, _ in python + c]

    grafico = Grafico(titulo, xs, ys)
    grafico.moldura()

    grafico.linha([(n, tempo) for n, tempo, _ in python], CORES["python"], largura=4)
    for n, tempo, _ in python:
        grafico.marcador(n, tempo, CORES["python"], "circulo")

    grafico.linha(teoria_python, CORES["teorica_python"], largura=4, tracejada=True)

    grafico.linha([(n, tempo) for n, tempo, _ in c], CORES["c"], largura=4)
    for n, tempo, _ in c:
        grafico.marcador(n, tempo, CORES["c"], "circulo")

    grafico.linha(teoria_c, CORES["teorica_c"], largura=4, tracejada=True)

    complexidade = "O(n*m)" if cenario == "pior" else "O(n + m)"
    grafico.legenda([
        {"rotulo": "Python medido", "cor": CORES["python"], "forma": "circulo"},
        {"rotulo": f"{complexidade} ajustado - Python", "cor": CORES["teorica_python"], "tracejada": True},
        {"rotulo": "C medido", "cor": CORES["c"], "forma": "circulo"},
        {"rotulo": f"{complexidade} ajustado - C", "cor": CORES["teorica_c"], "tracejada": True},
    ])
    grafico.salvar(SAIDA / nome_arquivo)


def desenhar_todos(registros: list[dict[str, str]]) -> None:
    series = [
        ("Python", "melhor", "Python - melhor", CORES["python"], "circulo"),
        ("Python", "medio", "Python - medio", CORES["python_medio"], "quadrado"),
        ("Python", "pior", "Python - pior", CORES["python_pior"], "diamante"),
        ("C", "melhor", "C - melhor", CORES["c_melhor"], "triangulo"),
        ("C", "medio", "C - medio", CORES["c_medio"], "quadrado"),
        ("C", "pior", "C - pior", CORES["c_pior"], "diamante"),
    ]
    dados = {
        rotulo: pontos(registros, linguagem, cenario)
        for linguagem, cenario, rotulo, _, _ in series
    }
    xs = [n for valores in dados.values() for n, _, _ in valores]
    ys = [tempo for valores in dados.values() for _, tempo, _ in valores]

    grafico = Grafico("Rabin-Karp - comparacao geral de tempos", xs, ys)
    grafico.moldura()

    ordem_desenho = ["C - melhor", "C - medio", "C - pior", "Python - medio", "Python - pior", "Python - melhor"]
    por_rotulo = {rotulo: (cor, forma) for _, _, rotulo, cor, forma in series}
    for rotulo in ordem_desenho:
        cor, forma = por_rotulo[rotulo]
        valores = dados[rotulo]
        largura = 5 if rotulo == "Python - melhor" else 4
        grafico.linha([(n, tempo) for n, tempo, _ in valores], cor, largura=largura)
        for n, tempo, _ in valores:
            grafico.marcador(n, tempo, cor, forma, tamanho=12 if rotulo == "Python - melhor" else 10)

    grafico.legenda([
        {"rotulo": rotulo, "cor": cor, "forma": forma}
        for _, _, rotulo, cor, forma in series
    ])
    grafico.salvar(SAIDA / "grafico_todos_cenarios.png")


def main() -> None:
    registros = ler_tabela_markdown(DADOS)
    desenhar_cenario(registros, "melhor", "grafico_melhor_caso.png")
    desenhar_cenario(registros, "medio", "grafico_tempos.png")
    desenhar_cenario(registros, "pior", "grafico_pior_caso.png")
    desenhar_todos(registros)


if __name__ == "__main__":
    main()
