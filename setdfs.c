/*
 * Independent exact method (no residue-vector reduction, no lookahead):
 * depth-first enumeration of sets 0 = a_1 < a_2 < ... < a_k built element by element,
 * keeping the partial set admissible (admissibility is inherited by subsets, so an
 * inadmissible partial set has no admissible extension) and pruning with
 *
 *     sum(a_1..a_j) + (k-j)*a_{j+1} + S(k-j)  <=  best,
 *
 * valid because {a_{j+1},...,a_k} - a_{j+1} is an admissible (k-j)-set containing 0,
 * so its sum is >= S(k-j).  S(m) for m < k are computed earlier by this same program
 * (k = 1, 2, ... in order).  Every set containing 0 with sum <= best is visited unless
 * pruned by one of the two valid rules, so all minimizers are found.
 * Only minimizers containing 0 are relevant: translating a set with min > 0 down
 * keeps admissibility and strictly lowers the sum.
 *
 * usage: setdfs KMAX   (reads greedy.txt for the initial upper bound)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int K, primes[64], np;
static long long Sval[400];
static long long best, nodes;
static int cnt[64][400];   /* cnt[j][c] = # elements of partial set == c mod primes[j] */
static int occ[64];        /* # occupied classes mod primes[j] */
static int cur[400];
static int nsol;
static int firstsol[400];

static void dfs(int j, long long sum) {
    nodes++;
    if (j == K) {
        if (sum < best) { best = sum; nsol = 0; }
        if (sum == best) { if (nsol == 0) memcpy(firstsol, cur, sizeof(int) * K); nsol++; }
        return;
    }
    int rem = K - j;
    for (int n = cur[j - 1] + 1;; n++) {
        if (sum + (long long)rem * n + Sval[rem] > best) break;
        int ok = 1;
        for (int t = 0; t < np; t++) {
            int p = primes[t];
            if (cnt[t][n % p] == 0 && occ[t] == p - 1) { ok = 0; break; }
        }
        if (!ok) continue;
        for (int t = 0; t < np; t++) { int c = n % primes[t]; if (cnt[t][c]++ == 0) occ[t]++; }
        cur[j] = n;
        dfs(j + 1, sum + n);
        for (int t = 0; t < np; t++) { int c = n % primes[t]; if (--cnt[t][c] == 0) occ[t]--; }
    }
}

int main(int argc, char **argv) {
    int KMAX = atoi(argv[1]);
    long long gsum[400];
    FILE *f = fopen("greedy.txt", "r");
    int i, a; long long s;
    while (fscanf(f, "%d %d %lld", &i, &a, &s) == 3) if (i < 400) gsum[i] = s;
    fclose(f);
    Sval[0] = 0;
    for (K = 1; K <= KMAX; K++) {
        np = 0;
        for (int q = 2; q <= K; q++) { int pr = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) pr = 0; if (pr) primes[np++] = q; }
        memset(cnt, 0, sizeof cnt); memset(occ, 0, sizeof occ);
        best = gsum[K]; nodes = 0; nsol = 0;
        clock_t t0 = clock();
        cur[0] = 0;
        for (int t = 0; t < np; t++) { cnt[t][0] = 1; occ[t] = 1; }
        dfs(1, 0);
        Sval[K] = best;
        printf("k=%d S=%lld nsol=%d nodes=%lld time=%.2f :", K, best, nsol, nodes, (double)(clock() - t0) / CLOCKS_PER_SEC);
        for (int t = 0; t < K; t++) printf(" %d", firstsol[t]);
        printf("\n");
        fflush(stdout);
    }
    return 0;
}
