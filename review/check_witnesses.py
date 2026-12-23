"""Referee check: re-verify every witness in results.txt from the definition; own greedy; compare to b-file,
table, raw outputs and the prior repo table."""
import re, json, sys
from fractions import Fraction

BASE = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..') + '/'

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b'\x00\x00'
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n + 1) if s[i]]

PR = primes_upto(200000)

def admissible(S):
    m = max(S)
    for p in PR:
        if p > max(m + 1, len(S)) + 1: break
        if len({a % p for a in S}) == p: return False
    return True

# own greedy: a(1)=0, next = least integer > previous keeping admissibility
def greedy(n):
    seq = [0]; x = 0
    while len(seq) < n:
        x += 1
        if admissible(seq + [x]): seq.append(x)
    return seq

g = greedy(240)
bfile = [int(l.split()[1]) for l in open(BASE + 'data/b135311.txt') if l.strip() and not l.startswith('#')]
assert g == bfile[:240], 'greedy mismatch with b-file'
print('own greedy == A135311 b-file for 240 terms')
G = {k: sum(g[:k]) for k in range(1, 241)}

wit = {}
for l in open(BASE + 'results.txt'):
    m = re.match(r'k=(\d+) sum=(\d+) max=(\d+) : (.*)', l)
    if m:
        k, s, mx = int(m[1]), int(m[2]), int(m[3]); S = list(map(int, m[4].split()))
        wit.setdefault(k, []).append((s, mx, S))
table = {}
for l in open(BASE + 'results.txt'):
    f = l.split()
    if f and f[0].isdigit() and len(f) > 8 and not l.startswith('k='):
        table[int(f[0])] = f

bad = 0
for k in sorted(wit):
    sums = set()
    for s, mx, S in wit[k]:
        ok = len(S) == k and len(set(S)) == k and sum(S) == s and max(S) == mx and min(S) >= 0 and admissible(S)
        if not ok: print('BAD witness', k); bad += 1
        sums.add(s)
    if len(sums) != 1: print('different sums', k); bad += 1
    s = sums.pop()
    f = table[k]
    # columns: k [A] S B G ...
    nums = [x for x in f]
    # S(k) and G(k): find from table by locating B fraction
    if str(s) not in f: print('table S mismatch', k); bad += 1
    if str(G[k]) not in f: print('table G mismatch', k, G[k]); bad += 1
    if (s == G[k]) != (k <= 92): print('C2 violated', k, s, G[k]); bad += 1
    if (s == G[k]) and sorted(wit[k][0][2]) != g[:k]: print('equal sum but not greedy prefix', k)
    nmin = len(wit[k])
    if (nmin != 1) != (k == 109): print('C3 pattern', k, nmin); bad += 1
    # raw file
    raw = open(BASE + f'data/raw/sum_{k}.txt').read().splitlines()
    if f'opt={s}' not in raw[0] or f'nsol={nmin}' not in raw[0]: print('raw mismatch', k, raw[0]); bad += 1
    rawsets = sorted(tuple(map(int, r.split(':')[1].split())) for r in raw[1:] if r.startswith('SOL'))
    if rawsets != sorted(tuple(S) for _, _, S in wit[k]): print('raw sets mismatch', k); bad += 1

prior = json.load(open(BASE + 'prior/backlands_table.json'))
for kk, (s, S) in prior.items():
    k = int(kk)
    if k in wit:
        if s != wit[k][0][0]: print('prior S mismatch', k); bad += 1
        if sorted(S) not in [sorted(x[2]) for x in wit[k]]: print('prior witness not among ours', k)
print('witness ks:', min(wit), '..', max(wit), 'count', len(wit), 'missing', sorted(set(range(1, 235)) - set(wit)))
print('total witnesses', sum(len(v) for v in wit.values()))
print('k=109 sets differ at:', sorted(set(wit[109][0][2]) ^ set(wit[109][1][2])))
print('prior table ks', min(map(int, prior)), max(map(int, prior)))
print('BAD', bad)
