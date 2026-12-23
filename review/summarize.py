import os, re, json
BASE = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..') + '/'
wit = {}
for l in open(BASE + 'results.txt'):
    m = re.match(r'k=(\d+) sum=(\d+) max=(\d+) : (.*)', l)
    if m: wit.setdefault(int(m[1]), []).append(tuple(map(int, m[4].split())))
S = json.load(open(BASE + 'review/claimedS.json'))
lbk, uniq, fxk, bad = [], [], [], []
cpu = 0
for f in sorted(os.listdir(BASE + 'review/out')):
    p = BASE + 'review/out/' + f
    if f.startswith('lb_') and f.endswith('.txt'):
        txt = open(p).read(); k = int(f[3:-4])
        r = re.search(r'RESULT k=(\d+) T=(\d+) lt=(\d+) eq=(\d+) nodes=(\d+) leaves=(\d+) cpu=([\d.]+)', txt)
        assert int(r[2]) == S[str(k)]
        eqs = sorted(tuple(map(int, l.split(':')[1].split())) for l in txt.splitlines() if l.startswith('EQ'))
        cpu += float(r[7])
        if r[3] == '0' and 'LOWER_BOUND_PROVED' in txt: lbk.append(k)
        else: bad.append((k, 'lb'))
        if int(r[4]) == len(wit[k]) and eqs == sorted(wit[k]): uniq.append((k, int(r[4])))
        else: bad.append((k, 'eq', r[4]))
    if f.startswith('fx_') and f.endswith('.txt'):
        for l in open(p):
            m = re.match(r'FIXED k=(\d+) T=(\d+) counterexamples=0 .*cpu=([\d.]+) LOWER_BOUND_PROVED', l)
            if m and int(m[2]) == S[m[1]]: fxk.append(int(m[1])); cpu += float(m[3])
def rng(ks):
    ks = sorted(set(ks)); out = []; s = ks[0]; p = s
    for k in ks[1:] + [None]:
        if k != p + 1:
            out.append(f'{s}-{p}' if s != p else f'{s}'); s = k
        p = k if k else p
    return ','.join(out)
print('lbprove lower bound + full minimiser list:', rng(lbk), len(lbk))
print('fixedorder lower bound:', rng(fxk), len(fxk))
allk = set(lbk) | set(fxk)
print('lower bound by some referee program, 102..234 missing:', sorted(set(range(102, 235)) - allk))
print('minimiser count == claimed and sets identical for', len(uniq), 'k; non-unique:', [u for u in uniq if u[1] != 1])
print('bad', bad, 'total referee cpu s', round(cpu))
