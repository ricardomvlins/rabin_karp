#include "algoritmo.h"
#include <string.h>

#define BASE 256LL
#define MOD 1000000007LL

int rabin_karp_count(const char *texto, const char *padrao) {
    int n = (int)strlen(texto);
    int m = (int)strlen(padrao);

    if (m == 0 || n == 0 || m > n) {
        return 0;
    }

    long long fator = 1;
    for (int i = 0; i < m - 1; i++) {
        fator = (fator * BASE) % MOD;
    }

    long long hash_padrao = 0;
    long long hash_janela = 0;

    for (int i = 0; i < m; i++) {
        hash_padrao = (BASE * hash_padrao + (unsigned char)padrao[i]) % MOD;
        hash_janela = (BASE * hash_janela + (unsigned char)texto[i]) % MOD;
    }

    int ocorrencias = 0;

    for (int inicio = 0; inicio <= n - m; inicio++) {
        if (hash_padrao == hash_janela) {
            int igual = 1;
            for (int j = 0; j < m; j++) {
                if (texto[inicio + j] != padrao[j]) {
                    igual = 0;
                    break;
                }
            }
            if (igual) {
                ocorrencias++;
            }
        }

        if (inicio < n - m) {
            hash_janela = (BASE * (hash_janela - ((unsigned char)texto[inicio]) * fator)
                          + (unsigned char)texto[inicio + m]) % MOD;
            if (hash_janela < 0) {
                hash_janela += MOD;
            }
        }
    }

    return ocorrencias;
}
