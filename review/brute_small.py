# third check for tiny k: enumerate ALL k-subsets of [0, M] containing 0 with sum <= claimed+10,
# by plain combinations (no admissibility pruning), test admissibility from definition.
import itertools, json
S = json.load(open('claimedS.json'))
def adm(s):
    for p in range(2, max(s) + 2):
        if all(p % d for d in range(2, p)) and len({x % p for x in s}) == p: return False
    return True
for k in range(1, 8):
    T = S[str(k)] + 10
    sums = {}
    for c in itertools.combinations(range(1, T + 1), k - 1):
        if sum(c) > T: continue
        s = (0,) + c
        if adm(s): sums.setdefault(sum(s), []).append(s)
    m = min(sums); print(k, 'brute min', m, 'claimed', S[str(k)], 'n_min', len(sums[m]))
