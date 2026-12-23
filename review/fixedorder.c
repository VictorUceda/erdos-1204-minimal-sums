/*
 * Second referee method (no "violated prime"/lazy-leaf logic at all):
 * assign the omitted class r_p in {1..p-1} for EVERY prime p <= k, in increasing order of p.
 * Bound at a node: sum of the k smallest survivors (further assignments only remove numbers).
 * Prune if bound >= T.  A complete assignment whose k smallest survivors have sum < T would be an
 * admissible k-set with sum < T -> COUNTEREXAMPLE.  usage: fixedorder k T   (proves S(k) >= T)
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
typedef long long ll;
static int K, NP, P[64]; static ll T, nodes = 0, bad = 0; static int STOP1 = 0;
static void rec(const int *U, int n, int j) {
    nodes++;
    if (n < K) return;
    ll L = 0; for (int i = 0; i < K - 1; i++) L += U[i];
    if (L + U[K - 1] >= T) return;
    ll X = T - 1 - L; while (n > K && U[n - 1] > X) n--;
    if (j == NP) { bad++; printf("COUNTEREXAMPLE sum=%lld :", L + U[K - 1]); for (int i = 0; i < K; i++) printf(" %d", U[i]); printf("\n"); if (STOP1) { printf("FIXED k=%d T=%lld FAILED (stopped at first)\n", K, T); exit(0);} return; }
    int q = P[j]; int *C = malloc(sizeof(int) * n);
    for (int c = 1; c < q; c++) {
        int m = 0; for (int i = 0; i < n; i++) if (U[i] % q != c) C[m++] = U[i];
        rec(C, m, j + 1);
    }
    free(C);
}
int main(int argc, char **argv) {
    K = atoi(argv[1]); T = atoll(argv[2]); STOP1 = argc > 3;
    for (int q = 2; q <= K; q++) { int pr = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) pr = 0; if (pr) P[NP++] = q; }
    int n = (int)T; int *U = malloc(sizeof(int) * n); for (int i = 0; i < n; i++) U[i] = i; /* elements <= T-1 */
    clock_t t0 = clock(); rec(U, n, 0);
    printf("FIXED k=%d T=%lld counterexamples=%lld nodes=%lld cpu=%.2f %s\n", K, T, bad, nodes,
           (double)(clock() - t0) / CLOCKS_PER_SEC, bad ? "FAILED" : "LOWER_BOUND_PROVED");
    return 0;
}
