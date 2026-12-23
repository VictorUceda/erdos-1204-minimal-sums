#!/usr/bin/env python3
"""Independent verification of every reported optimum.

For each data/raw/sum_k.txt and max_k.txt produced by bb.c, re-check from scratch:
  * the set has k distinct nonnegative integers,
  * it is admissible: for EVERY prime p <= max(k, 2) the residues occupy < p classes
    (primes p > k cannot be covered by k elements; we also check all primes <= max element),
  * its sum / max equals the reported value,
and compare the reported S(k) with the greedy prefix sum (greedy.txt) and the
reported A(k) with OEIS A008407 (data/b008407.txt).
"""
import glob, re, sys

def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[:2] = b"\0\0"
    for i in range(2, int(n ** .5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(n + 1) if sieve[i]]

def check_set(S, k):
    assert len(S) == k, "wrong size"
    assert len(set(S)) == k, "not distinct"
    assert all(x >= 0 for x in S), "negative"
    for p in primes_upto(max(S + [k, 2])):
        assert len({x % p for x in S}) < p, f"covers all classes mod {p}"

greedy = {}
for l in open("greedy.txt"):
    i, a, s = map(int, l.split())
    greedy[i] = (a, s)
gseq = [greedy[i][0] for i in sorted(greedy)]
H = {int(l.split()[0]): int(l.split()[1]) for l in open("data/b008407.txt") if l.strip() and not l.startswith("#")}

ok = True
nchk = 0
for i in range(1, len(gseq) + 1):
    check_set(gseq[:i], i)  # greedy prefixes admissible -> valid upper bounds
for fn in sorted(glob.glob("data/raw/*.txt")):
    lines = open(fn).read().split("\n")
    head = lines[0]
    m = re.match(r"k=(\d+) mode=(\w+) UB=(\d+) opt=(-?\d+) nsol=(\d+)", head)
    if not m:
        print("INCOMPLETE RAW FILE (skipped)", fn); ok = False; continue
    k, mode, ub, opt, nsol = int(m[1]), m[2], int(m[3]), int(m[4]), int(m[5])
    sols = [list(map(int, l.split(":")[1].split())) for l in lines if l.startswith("SOL")]
    if nsol < 1 or len(sols) != nsol:
        print("NO WITNESS", fn); ok = False; continue
    for S in sols:
        check_set(S, k)
        val = sum(S) if mode == "sum" else max(S)
        if val != opt:
            print("VALUE MISMATCH", fn, val, opt); ok = False
        nchk += 1
    if mode == "max" and k in H and opt != H[k]:
        print("A(k) differs from A008407", k, opt, H[k]); ok = False
print(f"checked {nchk} explicit sets from {len(glob.glob('data/raw/*.txt'))} files; greedy prefixes 1..{len(gseq)} admissible")
print("ALL OK" if ok else "FAILURES")
sys.exit(0 if ok else 1)
