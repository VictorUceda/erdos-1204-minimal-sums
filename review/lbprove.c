/*
 * Independent referee program for Erdos #1204 (written from scratch, no code shared with bb.c).
 *
 * usage: lbprove k T
 *   Enumerates every admissible k-set S of naturals with 0 in S and sum(S) <= T.
 *   Reports any set with sum < T as a COUNTEREXAMPLE to "S(k) >= T", and lists all sets with sum == T.
 *   Reduction: if S is admissible with min m > 0, then S - m is admissible with sum smaller by k*m,
 *   so "no admissible k-set with sum < T" follows from "none containing 0 with sum < T".
 *
 * Search: node = residues r_q (q prime <= k, r_q != 0 since 0 in S) forbidden for a subset of primes.
 *   U = survivors (sorted).  Any S in node with sum <= T has max(S) <= T - (sum of k-1 smallest of U),
 *   so U is truncated there (different from bb.c, which keeps all of [0,UB]).
 *   W = k smallest of U.  If sum(W) > T prune.  If no unassigned prime q<=k has all q classes hit by W,
 *   W is admissible and is the unique minimum-sum k-subset of U -> leaf.  Otherwise branch on a violated
 *   prime (fewest children with bound <= T, ties -> LARGEST prime), children in natural order c=1..q-1.
 *   Children bounds computed incrementally.  Leaves re-checked for admissibility from the definition
 *   (every prime up to max(W)).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef long long ll;
static int K; static ll T;
static int P[128], NP;
static ll nodes = 0, leaves = 0, eqcount = 0, ltcount = 0;
#define MAXS 64
static int sols[MAXS][400]; static int nsols = 0;

static int isprime(int x) { if (x < 2) return 0; for (int d = 2; d * d <= x; d++) if (x % d == 0) return 0; return 1; }

static int admissible_def(const int *w, int k) {
    int mx = w[k - 1];
    static char hit[200000];
    for (int p = 2; p <= mx + 1; p++) {
        if (!isprime(p)) continue;
        if (p > 199999) { fprintf(stderr, "p too large\n"); exit(2); }
        memset(hit, 0, p); int cov = 0;
        for (int i = 0; i < k; i++) { int c = w[i] % p; if (!hit[c]) { hit[c] = 1; cov++; } }
        if (cov == p) return 0;
    }
    return 1;
}

/* bound of child removing class c mod q from U (length n), using W = U[0..K-1] with sum sw. */
static ll child_bound(const int *U, int n, int q, int c, ll sw) {
    ll s = sw; int removed = 0;
    for (int i = 0; i < K; i++) if (U[i] % q == c) { s -= U[i]; removed++; }
    if (!removed) return s;
    for (int i = K; i < n && removed; i++) if (U[i] % q != c) { s += U[i]; removed--; }
    if (removed) return (ll)1 << 60;
    return s;
}

static void rec(int *U, int n, unsigned long long used) {
    nodes++;
    if (n < K) return;
    ll L = 0; for (int i = 0; i < K - 1; i++) L += U[i];
    ll sw = L + U[K - 1];
    if (sw > T) return;
    ll X = T - L;  /* max element allowed */
    while (n > K && U[n - 1] > X) n--;
    int bq = -1, bcnt = 1 << 30;
    char hit[256];
    for (int j = 0; j < NP; j++) {
        if (used >> j & 1) continue;
        int q = P[j];
        memset(hit, 0, q); int cov = 0;
        for (int i = 0; i < K; i++) { int c = U[i] % q; if (!hit[c]) { hit[c] = 1; cov++; } }
        if (cov < q) continue;
        int cnt = 0;
        for (int c = 1; c < q; c++) if (child_bound(U, n, q, c, sw) <= T) cnt++;
        if (cnt == 0) return;            /* every S in node misses some class c!=0 mod q; none fits */
        if (cnt <= bcnt) { bcnt = cnt; bq = j; }   /* ties -> later (larger) prime */
    }
    if (bq < 0) {
        leaves++;
        if (!admissible_def(U, K)) { fprintf(stderr, "INTERNAL ERROR: leaf not admissible\n"); exit(3); }
        if (sw < T) {
            ltcount++;
            printf("COUNTEREXAMPLE sum=%lld :", sw); for (int i = 0; i < K; i++) printf(" %d", U[i]); printf("\n");
        } else {
            for (int s = 0; s < nsols; s++) if (!memcmp(sols[s], U, K * sizeof(int))) return;
            eqcount++;
            if (nsols < MAXS) { memcpy(sols[nsols], U, K * sizeof(int)); nsols++; }
        }
        return;
    }
    int q = P[bq];
    int *C = malloc(sizeof(int) * n);
    for (int c = 1; c < q; c++) {
        if (child_bound(U, n, q, c, sw) > T) continue;
        int m = 0; for (int i = 0; i < n; i++) if (U[i] % q != c) C[m++] = U[i];
        rec(C, m, used | (1ULL << bq));
    }
    free(C);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: lbprove k T\n"); return 1; }
    K = atoi(argv[1]); T = atoll(argv[2]);
    if (K < 1 || K > 390) return 1;
    for (int q = 2; q <= K; q++) if (isprime(q)) P[NP++] = q;
    if (NP > 64) { fprintf(stderr, "too many primes\n"); return 1; }
    /* initial universe: [0, T] (max(S) <= sum(S) <= T) */
    int n = (int)T + 1;
    int *U = malloc(sizeof(int) * n); for (int i = 0; i < n; i++) U[i] = i;
    clock_t t0 = clock();
    rec(U, n, 0);
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("RESULT k=%d T=%lld lt=%lld eq=%lld nodes=%lld leaves=%lld cpu=%.2f primes=%d\n",
           K, T, ltcount, eqcount, nodes, leaves, secs, NP);
    for (int s = 0; s < nsols; s++) {
        ll sm = 0; for (int i = 0; i < K; i++) sm += sols[s][i];
        printf("EQ sum=%lld :", sm); for (int i = 0; i < K; i++) printf(" %d", sols[s][i]); printf("\n");
    }
    printf("%s\n", ltcount == 0 ? "LOWER_BOUND_PROVED" : "LOWER_BOUND_FAILED");
    return 0;
}
