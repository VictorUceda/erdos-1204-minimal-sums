#!/usr/bin/env python3
"""Compare bb.c results (data/raw) with the independent set-DFS (setdfs_out.txt)
and the naive Python brute force (naive_out.txt)."""
import re
def bb(k, mode="sum"):
    L = open(f"data/raw/{mode}_{k}.txt").read().split("\n")
    m = re.match(r"k=\d+ mode=\w+ UB=\d+ opt=(-?\d+) nsol=(\d+)", L[0])
    sols = [list(map(int, l.split(":")[1].split())) for l in L if l.startswith("SOL")]
    return int(m[1]), int(m[2]), sols
bad = 0; n1 = n2 = 0
for l in open("setdfs_out.txt"):
    m = re.match(r"k=(\d+) S=(\d+) nsol=(\d+) .*?: (.*)", l)
    if not m: continue
    k, S, ns, W = int(m[1]), int(m[2]), int(m[3]), list(map(int, m[4].split()))
    o, nb, sols = bb(k)
    if (o, nb) != (S, ns) or W not in sols: print("setdfs MISMATCH", k, S, ns, o, nb); bad += 1
    n1 = k
for l in open("naive_out.txt"):
    m = re.match(r"k=(\d+) S=(\d+) nsol=(\d+) minimizer=(\[.*?\])(?: A=(\d+))?", l)
    if not m: continue
    k, S, ns, W = int(m[1]), int(m[2]), int(m[3]), eval(m[4])
    o, nb, sols = bb(k)
    if (o, nb) != (S, ns) or W not in sols: print("naive MISMATCH", k); bad += 1
    if m[5] is not None and int(m[5]) != bb(k, "max")[0]: print("naive A MISMATCH", k); bad += 1
    n2 = k
print(f"setdfs agrees with bb for k=1..{n1}; naive agrees for k=1..{n2}; mismatches={bad}")
