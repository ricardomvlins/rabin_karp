# Projeto Rabin-Karp - Teoria da Complexidade

Este projeto implementa e mede o algoritmo Rabin-Karp em duas linguagens distintas: Python e C.
A implementacao do algoritmo usa recursos basicos das linguagens nos testes, e os resultados ficam registrados em tabelas Markdown.

## Estrutura

```text
projeto/
|-- python/
|   |-- algoritmo.py
|   |-- testes.py
|   `-- gerar_graficos.py
|-- c/
|   |-- algoritmo.c
|   |-- algoritmo.h
|   `-- testes.c
|-- dados/
|   |-- resultados.md
|   |-- resultados_python.md
|   |-- resultados_c.md
|   `-- resultados_resumo.md
|-- graficos/
|   |-- grafico_melhor_caso.png
|   |-- grafico_tempos.png
|   |-- grafico_pior_caso.png
|   `-- grafico_todos_cenarios.png
|-- relatorio_rabin_karp.docx
`-- relatorio_rabin_karp.pdf
```

## Como executar os testes em Python

A partir da pasta `python`:

```bash
python3 testes.py
```

O arquivo `../dados/resultados_python.md` sera gerado.

## Como compilar e executar os testes em C

A partir da pasta `c`:

```powershell
gcc algoritmo.c testes.c -O2 -o testes.exe
.\testes.exe | Out-File -Encoding utf8 ..\dados\resultados_c.md
```

## Como combinar os resultados

Os resultados finais foram combinados no arquivo:

```text
dados/resultados.md
```

Cada linha contem: linguagem, cenario, tamanho da entrada, tamanho do padrao, rodada, numero de ocorrencias e tempo em segundos.
O resumo estatistico usado nos graficos esta em `dados/resultados_resumo.md`.

## Como gerar os graficos

Os graficos sao gerados a partir de `dados/resultados_resumo.md`:

```bash
python3 python/gerar_graficos.py
```

O script usa a biblioteca Pillow para escrever os arquivos PNG.

## Observacoes

- Foram usadas 30 rodadas para cada combinacao de linguagem, cenario e tamanho de entrada.
- Os cenarios medidos foram: melhor caso, caso medio e pior caso.
- O tamanho do padrao foi fixado em 16 caracteres.
- Os tamanhos de entrada foram 2.000, 20.000 e 100.000 caracteres.
- Em Python, a medicao usa `time.perf_counter()`.
- Em C, a medicao usa `QueryPerformanceCounter()`.
