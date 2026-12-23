#!/usr/bin/env python3
"""Completely naive brute force for small k (independent of bb.c / setdfs.c).

For each k: enumerate ALL subsets S of {0,...,U} with |S| = k and 0 in S, where
U = greedy prefix sum G(k) (any set with sum <= G(k) has max <= G(k)).  Only two
trivially valid prunings are used: (i) a partial set that is already inadmissible
has no admissible superset; (ii) partial sum + (smallest possible completion,
i.e. next consecutive integers) > G(k).  Reports S(k) = min sum, the number of
minimizers, and A(k) = min max (over sets with sum <= G(k) -- NOT the full A(k);
so A(k) is computed separately by enumerating subsets of {0..m} for increasing m).
"""
import sys
from itertools import combinations

def primes_upto(n):
    return [p for p in range(2, n + 1) if all(p % d for d in range(2, int(p ** .5) + 1))]

def admissible(S, ps):
    return all(len({x % p for x in S}) < p for p in ps)

def min_sum(k, G):
    ps = primes_upto(k)
    best = [G, []]
    def rec(S, s):
        j = len(S)
        if j == k:
            if s < best[0]:
                best[0], best[1] = s, []
            if s == best[0]:
                best[1].append(tuple(S))
            return
        rem = k - j
        n = S[-1] + 1
        while s + rem * n + rem * (rem - 1) // 2 <= best[0]:
            T = S + [n]
            if admissible(T, ps):
                rec(T, s + n)
            n += 1
    rec([0], 0)
    return best[0], best[1]

def min_max(k):
    ps = primes_upto(k)
    m = k - 1
    while True:
        for C in combinations(range(1, m + 1), k - 1):
            if admissible((0,) + C, ps):
                return m, (0,) + C
        m += 1

if __name__ == "__main__":
    kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    G = {int(l.split()[0]): int(l.split()[2]) for l in open("greedy.txt")}
    for k in range(1, kmax + 1):
        s, sols = min_sum(k, G[k])
        line = f"k={k} S={s} nsol={len(sols)} minimizer={list(sols[0])}"
        if k <= 8:   # min_max via raw combinations is exponential; keep it small
            a, w = min_max(k)
            line += f" A={a} witness={list(w)}"
        print(line, flush=True)
