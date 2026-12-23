#!/usr/bin/env python3
"""Build results.txt from data/raw/*.txt (bb.c output) and greedy.txt."""
import re, os
from fractions import Fraction

greedy = {}
for l in open("greedy.txt"):
    i, a, s = map(int, l.split()); greedy[i] = (a, s)
gseq = [greedy[i][0] for i in sorted(greedy)]
H = {int(l.split()[0]): int(l.split()[1]) for l in open("data/b008407.txt") if l.strip() and not l.startswith("#")}

def parse(fn):
    if not os.path.exists(fn): return None
    lines = open(fn).read().strip().split("\n")
    if not lines[0].startswith("k="): return None
    m = re.match(r"k=(\d+) mode=(\w+) UB=(\d+) opt=(-?\d+) nsol=(\d+) nodes=(\d+) leaves=(\d+) time=([\d.]+)", lines[0])
    sols = [list(map(int, l.split(":")[1].split())) for l in lines if l.startswith("SOL")]
    return dict(opt=int(m[4]), nsol=int(m[5]), nodes=int(m[6]), time=float(m[8]), sols=sols)

out = []
out.append("# Erdos #1204: exact S(k) = min sum of an admissible k-subset of N, B(k) = S(k)/k, A(k) = min max.")
out.append("# G(k) = sum of first k terms of the greedy admissible sequence (OEIS A135311).")
out.append("# nmin = number of distinct sum-minimizers; Amatch = some sum-minimizer has max = A(k).")
out.append("# A(k) column: computed by bb.c in max mode (blank = not computed); equals OEIS A008407 wherever computed.")
out.append("# nodes/time: bb.c sum-mode search tree size and CPU seconds (3 jobs in parallel).")
out.append("# k  A(k)  S(k)  B(k)  G(k)  S==G  nmin  max(minimizer)  Amatch  nodes  time_s  minimizer_vs_greedy")
first_fail = None; first_noboth = None
done = []
for k in range(1, 400):
    if not parse(f"data/raw/sum_{k}.txt"): continue
    done.append(k)
    s = parse(f"data/raw/sum_{k}.txt"); a = parse(f"data/raw/max_{k}.txt")
    S = s["opt"]; G = greedy[k][1]
    B = Fraction(S, k)
    W = s["sols"][0]
    gp = gseq[:k]
    if W == gp: diff = "greedy prefix"
    else:
        rem = sorted(set(gp) - set(W)); add = sorted(set(W) - set(gp))
        diff = f"greedy prefix minus {rem} plus {add}"
    A = a["opt"] if a else None
    mx = min(max(x) for x in s["sols"])
    if A is not None:
        am = "yes" if mx == A else "NO"
    else:  # not computed here: compare with OEIS A008407 (marked with *)
        am = ("yes*" if mx == H[k] else "NO*") if k in H else "?"
    if S != G and first_fail is None: first_fail = k
    if am.startswith("NO") and first_noboth is None: first_noboth = k
    out.append(f"{k:3d} {A if A is not None else '':>5} {S:7d} {str(B):>12} {G:7d} {'yes' if S==G else 'NO':>4} {s['nsol']:3d} {mx:5d} {am:>4} {s['nodes']:9d} {s['time']:8.3f}  {diff}")
kmax = max(done)
missing = [k for k in range(1, kmax + 1) if k not in done]
out.append("")
out.append(f"# exact range: 1 <= k <= {kmax}" + (f", except k in {missing} (not run)" if missing else ""))
out.append(f"# first k with S(k) < G(k): {first_fail}")
out.append(f"# first k where no single set minimizes both sum and max: {first_noboth}")
out.append("")
out.append("# Explicit minimizers (all of them, sum mode):")
for k in done:
    s = parse(f"data/raw/sum_{k}.txt")
    for W in s["sols"]:
        out.append(f"k={k} sum={sum(W)} max={max(W)} : " + " ".join(map(str, W)))
open("results.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[:6])); print(f"kmax={kmax} first_fail={first_fail} first_noboth={first_noboth}")
