#!/usr/bin/env python3
"""Greedy admissible sequence (OEIS A135311): a(1)=0, a(n)=least m>a(n-1) keeping the set admissible."""
import sys
def primes_upto(n):
    return [p for p in range(2, n+1) if all(p % d for d in range(2, int(p**.5)+1))]
def admissible(S):
    for p in primes_upto(len(S)):
        if len({x % p for x in S}) == p: return False
    return True
def greedy(N):
    a = [0]
    while len(a) < N:
        m = a[-1] + 1
        while not admissible(a + [m]): m += 1
        a.append(m)
    return a
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    g = greedy(N)
    s = 0
    for i, x in enumerate(g, 1):
        s += x
        print(i, x, s)
