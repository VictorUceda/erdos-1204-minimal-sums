/*
 * Exact branch and bound for Erdos #1204.
 *
 *   S(k) = min { sum(S) : S subset of N, |S| = k, S admissible }   (mode "sum")
 *   A(k) = min { max(S) : S subset of N, |S| = k, S admissible }   (mode "max")
 *
 * Node = partial residue assignment (P, r): a set P of primes <= k and for each
 * p in P a residue r_p in {1..p-1}.  T(P,r) = { n >= 0 : n mod p != r_p, p in P }.
 * The node "covers" every admissible S containing 0 with S subset T(P,r).
 * W = k smallest elements of T(P,r); bound = sum(W) (resp. max(W)).
 * If W is admissible for every prime <= k, W is optimal (and for "sum" the
 * unique optimum) in the subtree: leaf.  Otherwise some prime q <= k, q not in P,
 * has all q classes occupied by W ("violated"); we branch on r_q = 1..q-1.
 * See README.md for the correctness argument.
 *
 * usage: bb k mode UB
 *   mode = sum : enumerate ALL sets with sum <= UB (prune bound > UB), report min and all minimizers
 *   mode = max : find min max, pruning bound >= current best (UB = max of a known witness)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int K, MODE; /* MODE 0 = sum, 1 = max */
static int primes[64], np; /* np <= 64 required (usedmask is 64-bit); residue tables have size 256, so k <= 256 */
static long long best;
static long long nodes = 0, leaves = 0;
#define MAXSOL 2000
static int sols[MAXSOL][512];
static int nsol = 0;
static int UBV;

static long long objective(const int *w) {
    if (MODE == 1) return w[K - 1];
    long long s = 0;
    for (int i = 0; i < K; i++) s += w[i];
    return s;
}

/* bound of child obtained by removing class c mod p from arr (len n); returns LLONG_MAX-ish if < K elems */
static long long child_bound(const int *arr, int n, int p, int c) {
    long long s = 0; int cnt = 0, last = 0;
    for (int i = 0; i < n && cnt < K; i++) {
        if (arr[i] % p == c) continue;
        s += arr[i]; last = arr[i]; cnt++;
    }
    if (cnt < K) return (long long)1 << 60;
    return MODE == 1 ? last : s;
}

static int pruned(long long b) {
    /* sum mode: keep b <= best (enumerate all optimal);  max mode: keep b < best */
    return MODE == 0 ? (b > best) : (b >= best);
}

static void add_sol(const int *w, long long val) {
    if (MODE == 0) {
        if (val < best) { best = val; nsol = 0; }
        for (int s = 0; s < nsol; s++)
            if (memcmp(sols[s], w, K * sizeof(int)) == 0) return;
        if (nsol < MAXSOL) { memcpy(sols[nsol], w, K * sizeof(int)); nsol++; }
    } else {
        best = val; nsol = 0;
        memcpy(sols[0], w, K * sizeof(int)); nsol = 1;
    }
}

static void dfs(const int *arr, int n, unsigned long long usedmask, int depth) {
    nodes++;
    if (n < K) return;
    long long b = objective(arr);
    if (pruned(b)) return;
    /* find violated primes */
    int bestp = -1, bestcnt = 1 << 30;
    static char seen[256];
    for (int j = 0; j < np; j++) {
        if (usedmask >> j & 1ULL) continue;
        int p = primes[j];
        memset(seen, 0, p);
        int cov = 0;
        for (int i = 0; i < K && cov < p; i++) { int c = arr[i] % p; if (!seen[c]) { seen[c] = 1; cov++; } }
        if (cov < p) continue;               /* W already misses a class mod p */
        /* violated: count surviving children (one-step lookahead) */
        int cnt = 0;
        for (int c = 1; c < p; c++) if (!pruned(child_bound(arr, n, p, c))) cnt++;
        if (cnt < bestcnt) { bestcnt = cnt; bestp = j; }
        if (cnt == 0) break;
    }
    if (bestp < 0) { leaves++; add_sol(arr, b); return; }
    if (bestcnt == 0) return;
    int p = primes[bestp];
    /* order children by bound */
    long long cb[256]; int order[256], m = 0;
    for (int c = 1; c < p; c++) { cb[c] = child_bound(arr, n, p, c); if (!pruned(cb[c])) order[m++] = c; }
    for (int i = 1; i < m; i++) { int x = order[i], j = i; while (j > 0 && cb[order[j-1]] > cb[x]) { order[j] = order[j-1]; j--; } order[j] = x; }
    int *child = malloc(sizeof(int) * (n + 1));
    for (int t = 0; t < m; t++) {
        int c = order[t];
        if (pruned(cb[c])) continue;       /* best may have improved */
        int nn = 0;
        for (int i = 0; i < n; i++) if (arr[i] % p != c) child[nn++] = arr[i];
        dfs(child, nn, usedmask | (1ULL << bestp), depth + 1);
    }
    free(child);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: bb k sum|max UB\n"); return 1; }
    K = atoi(argv[1]);
    MODE = strcmp(argv[2], "max") == 0;
    UBV = atoi(argv[3]);
    for (int q = 2; q <= K; q++) { int pr = 1; for (int d = 2; d * d <= q; d++) if (q % d == 0) pr = 0; if (pr) primes[np++] = q; }
    best = UBV;
    /* candidate universe: all n in [0, UB]; any set with objective <= UB lies inside it
       (elements are distinct nonnegative, so max <= sum and max <= UB in both modes) */
    int n = UBV + 1;
    int *arr = malloc(sizeof(int) * n);
    for (int i = 0; i < n; i++) arr[i] = i;
    clock_t t0 = clock();
    dfs(arr, n, 0, 0);
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("k=%d mode=%s UB=%d opt=%lld nsol=%d nodes=%lld leaves=%lld time=%.3f\n",
           K, MODE ? "max" : "sum", UBV, nsol ? best : -1LL, nsol, nodes, leaves, secs);
    for (int s = 0; s < nsol; s++) {
        long long sm = 0; for (int i = 0; i < K; i++) sm += sols[s][i];
        printf("SOL sum=%lld max=%d :", sm, sols[s][K-1]);
        for (int i = 0; i < K; i++) printf(" %d", sols[s][i]);
        printf("\n");
    }
    return 0;
}
