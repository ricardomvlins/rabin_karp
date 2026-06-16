#include "algoritmo.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>

#define RODADAS 30
#define TAMANHO_PADRAO 16

static double agora_segundos(void) {
    static LARGE_INTEGER frequencia;
    static int inicializado = 0;
    LARGE_INTEGER contador;

    if (!inicializado) {
        if (!QueryPerformanceFrequency(&frequencia)) {
            fprintf(stderr, "QueryPerformanceFrequency indisponivel\n");
            exit(1);
        }
        inicializado = 1;
    }

    QueryPerformanceCounter(&contador);
    return (double)contador.QuadPart / (double)frequencia.QuadPart;
}

static unsigned int lcg(unsigned int *estado) {
    *estado = (*estado * 1664525u) + 1013904223u;
    return *estado;
}

static char *criar_repetido(int n, char c) {
    char *s = (char *)malloc((size_t)n + 1);
    if (!s) {
        fprintf(stderr, "Erro de memoria\n");
        exit(1);
    }
    memset(s, c, (size_t)n);
    s[n] = '\0';
    return s;
}

static char *criar_aleatorio(int n, unsigned int semente) {
    const char alfabeto[] = "ACGT";
    char *s = (char *)malloc((size_t)n + 1);
    if (!s) {
        fprintf(stderr, "Erro de memoria\n");
        exit(1);
    }
    unsigned int estado = semente;
    for (int i = 0; i < n; i++) {
        s[i] = alfabeto[lcg(&estado) % 4];
    }
    s[n] = '\0';
    return s;
}

static void gerar_entrada(const char *cenario, int n, int m, int rodada, char **texto, char **padrao) {
    if (strcmp(cenario, "melhor") == 0) {
        *texto = criar_repetido(n, 'A');
        *padrao = criar_repetido(m, 'B');
    } else if (strcmp(cenario, "medio") == 0) {
        *texto = criar_aleatorio(n, (unsigned int)(10000 + n + rodada));
        *padrao = criar_aleatorio(m, (unsigned int)(20000 + n + rodada));
    } else if (strcmp(cenario, "pior") == 0) {
        *texto = criar_repetido(n, 'A');
        *padrao = criar_repetido(m, 'A');
    } else {
        fprintf(stderr, "Cenario desconhecido: %s\n", cenario);
        exit(1);
    }
}

int main(void) {
    const char *cenarios[] = {"melhor", "medio", "pior"};
    const char *nomes_tamanhos[] = {"pequena", "media", "grande"};
    int tamanhos[] = {2000, 20000, 100000};

    printf("| linguagem | cenario | tamanho_nome | n | m | rodada | ocorrencias | tempo_segundos |\n");
    printf("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |\n");

    for (int c = 0; c < 3; c++) {
        for (int t = 0; t < 3; t++) {
            for (int rodada = 1; rodada <= RODADAS; rodada++) {
                char *texto = NULL;
                char *padrao = NULL;
                gerar_entrada(cenarios[c], tamanhos[t], TAMANHO_PADRAO, rodada, &texto, &padrao);

                double inicio = agora_segundos();
                int ocorrencias = rabin_karp_count(texto, padrao);
                double fim = agora_segundos();

                printf("| C | %s | %s | %d | %d | %d | %d | %.10f |\n",
                       cenarios[c], nomes_tamanhos[t], tamanhos[t], TAMANHO_PADRAO,
                       rodada, ocorrencias, fim - inicio);

                free(texto);
                free(padrao);
            }
        }
    }

    return 0;
}
