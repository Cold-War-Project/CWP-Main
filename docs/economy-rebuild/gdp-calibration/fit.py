"""Fit goods base prices so that 1946 country GDP matches Maddison, in log space.
Loss = huber(log GDP error) per benchmark (weight log pop)
     + MU * sector-share error for countries with known 1950 shares
     + LAM * sum (log p/p0)^2                       (stay near the mod's price structure)
     + NU * profitability: building types whose value added per worker falls below
            FLOOR x the average change are penalised; negative value added heavily.
Pure Python, Adam on log prices. Usage: python fit.py LAM [MU] [NU]"""
import math, sys, json, collections
from gdp import M, GOODS, BASE, country, NO_OUTPUT_GROUPS
from targets import load

LAM = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
MU = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
NU = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
LO, HI = float(__import__("os").environ.get("LO","0.3333")), float(__import__("os").environ.get("HI","3"))
FLOOR = math.log(0.6)      # a building type may lose at most 40 % productivity against the average
FIXED = {g for g, v in M['goods'].items() if v['fixed']}
HUBER = 0.35

# 1950 sector shares of GDP (agriculture, industry incl. mining/utilities, services) [recall, approx:
# Kuznets / national accounts; check before quoting]
SHARES = {('USA',): (0.07, 0.38, 0.55), ('GBR',): (0.06, 0.47, 0.47), ('FRA',): (0.15, 0.42, 0.43),
          ('ITA',): (0.27, 0.36, 0.37), ('JAP',): (0.26, 0.32, 0.42), ('HND',): (0.52, 0.15, 0.33),
          ('CAN', 'NEW'): (0.12, 0.39, 0.49), ('SWE',): (0.12, 0.43, 0.45), ('BRZ',): (0.27, 0.24, 0.49),
          ('MEX',): (0.20, 0.30, 0.50), ('ROC', 'PRC'): (0.50, 0.21, 0.29), ('AST',): (0.20, 0.37, 0.43)}
SECS = ('agri', 'industry', 'services')

T = load()
idx = {g: i for i, g in enumerate(GOODS)}
n = len(GOODS)
p0 = [BASE[g] for g in GOODS]

C = []  # (weight, logtarget, A (vector), sector vectors or None, target shares)
for tags, (tgt, src) in T.items():
    sec, jobs, sw, pop = country(tags)
    A = [0.0] * n; S = {}
    for s, c in sec.items():
        v = [0.0] * n
        for g, x in c.items():
            v[idx[g]] += 52 * x; A[idx[g]] += 52 * x
        S[s] = v
    C.append((math.log(pop), math.log(tgt), A, S, SHARES.get(tags), tags))
WC = sum(c[0] for c in C)

# building types: per-worker net flow vector, weight sqrt(world jobs)
agg = collections.defaultdict(lambda: [collections.Counter(), 0.0])
for r in M['rows']:
    if r['root'] in NO_OUTPUT_GROUPS or not r['out']:
        continue
    key = r['b'] + '|' + '+'.join(r['pms'])
    a = agg[key]
    for g, x in r['out'].items(): a[0][g] += x
    for g, x in r['inp'].items(): a[0][g] -= x
    a[1] += sum(r['emp'].values())
B = []
for key, (v, jobs) in agg.items():
    if jobs <= 0: continue
    vec = [0.0] * n
    for g, x in v.items(): vec[idx[g]] = x / jobs
    va0 = sum(vec[i] * p0[i] for i in range(n))
    if va0 <= 0: continue
    B.append((math.sqrt(jobs), vec, math.log(va0), key))
WB = sum(b[0] for b in B)

def evaluate(q, want_grad=True):
    p = [math.exp(x) for x in q]
    grad = [0.0] * n; L = 0.0
    # country GDP
    res = []
    for w, lt, A, S, sh, tags in C:
        G = sum(A[i] * p[i] for i in range(n))
        res.append(G)
    good = [(c, G) for c, G in zip(C, res) if G > 0]
    lk = sum(c[0] * (c[1] - math.log(G)) for c, G in good) / sum(c[0] for c, G in good)
    for (w, lt, A, S, sh, tags), G in zip(C, res):
        if G <= 0:
            L += 10.0; continue
        e = math.log(G) + lk - lt
        if abs(e) <= HUBER: l, d = 0.5 * e * e, e
        else: l, d = HUBER * (abs(e) - 0.5 * HUBER), HUBER * (1 if e > 0 else -1)
        L += w / WC * l
        for i in range(n):
            if A[i]: grad[i] += w / WC * d * A[i] * p[i] / G
        if sh:
            for s, ts in zip(SECS, sh):
                v = S.get(s, [0.0] * n)
                Gs = sum(v[i] * p[i] for i in range(n))
                e2 = Gs / G - ts
                L += MU / len(SHARES) * e2 * e2
                for i in range(n):
                    if v[i] or A[i]:
                        grad[i] += MU / len(SHARES) * 2 * e2 * p[i] * (v[i] * G - Gs * A[i]) / (G * G)
    # profitability
    logs = []
    for wb, vec, lva0, key in B:
        va = sum(vec[i] * p[i] for i in range(n))
        logs.append(math.log(va) - lva0 if va > 0 else None)
    valid = [(b, x) for b, x in zip(B, logs) if x is not None]
    mean = sum(b[0] * x for b, x in valid) / sum(b[0] for b, x in valid)
    for (wb, vec, lva0, key), x in zip(B, logs):
        if x is None:
            L += NU * wb / WB * 5.0; continue
        dev = x - mean - FLOOR
        if dev < 0:
            L += NU * wb / WB * dev * dev
            va = sum(vec[i] * p[i] for i in range(n))
            for i in range(n):
                if vec[i]: grad[i] += NU * wb / WB * 2 * dev * vec[i] * p[i] / va
    # regularisation
    for i in range(n):
        r = q[i] - math.log(p0[i])
        L += LAM * r * r; grad[i] += LAM * 2 * r
    return L, grad, lk

def fit(iters=4000, lr=0.02):
    q = [math.log(x) for x in p0]
    m = [0.0] * n; v = [0.0] * n
    for t in range(1, iters + 1):
        L, g, lk = evaluate(q)
        for i, gname in enumerate(GOODS):
            if gname in FIXED: continue
            m[i] = 0.9 * m[i] + 0.1 * g[i]; v[i] = 0.999 * v[i] + 0.001 * g[i] * g[i]
            q[i] -= lr * (m[i] / (1 - 0.9 ** t)) / ((v[i] / (1 - 0.999 ** t)) ** .5 + 1e-9)
            lo, hi = math.log(p0[i] * LO), math.log(p0[i] * HI)
            q[i] = min(hi, max(lo, q[i]))
        if t % 1000 == 0:
            print(f'iter {t} loss {L:.5f}', file=sys.stderr)
    return {g: math.exp(q[i]) for i, g in enumerate(GOODS)}, L

if __name__ == '__main__':
    prices, L = fit()
    out = f'prices_lam{LAM}_mu{MU}_nu{NU}.json'
    json.dump(prices, open(out, 'w'), indent=1)
    print('wrote', out, 'loss', L)
