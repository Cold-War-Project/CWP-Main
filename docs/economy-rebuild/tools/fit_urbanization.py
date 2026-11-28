"""Phase 4 group-value calibration (build spec C13: in 1946 the engine's urbanization Y should be close to the script's X).

Input: the CWP_URB lines that the console command `event cwp_econ_debug.1` writes to debug.log
(CWP_URB;<state name>;<country name>;X;Y;Urban Center levels;<group>=<levels>;...), any date. The tool:
  1. rebuilds each state's Y from the logged building levels per group x the group's urbanization (older logs without
     the group fields: from the 1946 history, matched by state region name, which fails for split and occupied
     states) and compares it with the logged Y, so the model is checked first;
  2. fits one factor per urbanization-carrying group (ridge toward 1, weighted by 1/X so large states don't dominate)
     so that the rebuilt Y matches X;
  3. prints the proposed group values (rounded to 10) and the error before and after.
It writes nothing: apply the values to common/building_groups/00_building_groups.txt by hand or with a later step.
Usage:
  python fit_urbanization.py --mod <mod root> --game <vanilla game folder> --log <debug.log> [--ridge 0.2]
"""
import argparse, glob, os, re, sys
from collections import defaultdict

def read(p):
    return open(p, encoding='utf-8-sig', errors='replace').read()

def match(t, i):
    d = 0
    for j in range(i, len(t)):
        if t[j] == '{': d += 1
        elif t[j] == '}':
            d -= 1
            if d == 0: return j
    return len(t)

def groups(mod):
    t = read(os.path.join(mod, 'common/building_groups/00_building_groups.txt'))
    parent, urb, cur = {}, {}, None
    for line in t.splitlines():
        m = re.match(r'^(bg_\w+)\s*=', line)
        if m: cur = m.group(1); continue
        m = re.match(r'^\s*parent_group\s*=\s*(bg_\w+)', line)
        if m and cur: parent[cur] = m.group(1)
        m = re.match(r'^\turbanization\s*=\s*([\d.]+)', line)
        if m and cur: urb[cur] = float(m.group(1))
        if cur and re.match(r'^\tis_subsistence\s*=\s*yes', line): urb[cur] = 0.0   # no urbanization (launch 2026-11-25)
    def carrier(g):   # the group whose urbanization value applies (inherited from the parent: launch 2026-11-25)
        while g and g not in urb: g = parent.get(g)
        return g
    return urb, carrier, parent

def building_groups(mod):
    out = {}
    for f in glob.glob(os.path.join(mod, 'common/buildings/*.txt')):
        t = read(f)
        for m in re.finditer(r'(?m)^(building_\w+)\s*=\s*\{', t):
            body = t[m.end() - 1:match(t, m.end() - 1)]
            g = re.search(r'(?m)^\tbuilding_group\s*=\s*(bg_\w+)', body)
            if g: out[m.group(1)] = g.group(1)
    return out

def history_levels(mod):
    """{STATE_KEY: {building: levels}} summed over owners and region states"""
    out = defaultdict(lambda: defaultdict(int))
    for f in glob.glob(os.path.join(mod, 'common/history/buildings/*.txt')):
        t = read(f)
        for m in re.finditer(r's:(STATE_\w+)\s*=\s*\{', t):
            st, end = m.group(1), match(t, m.end() - 1)
            body = t[m.end():end]
            for b in re.finditer(r'create_building\s*=\s*\{', body):
                cb = body[b.end() - 1:match(body, b.end() - 1)]
                name = re.search(r'building\s*=\s*"?(building_\w+)', cb)
                if name:
                    out[st][name.group(1)] += sum(int(x) for x in re.findall(r'levels\s*=\s*(\d+)', cb))
    return out

def state_names(mod, game):
    """{display name: STATE key}: vanilla's text first, the mod's overrides it"""
    key_name = {}
    for root in ([game] if game else []) + [mod]:
        for f in sorted(glob.glob(os.path.join(root, 'localization/english/**/*.yml'), recursive=True)):
            for m in re.finditer(r'(?m)^\s*(STATE_\w+):\d*\s*"([^"]*)"', read(f)):
                key_name[m.group(1)] = m.group(2).strip()
    names = {}
    for k, n in key_name.items():
        names.setdefault(n, k)
    return names

def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12: continue
        for r in range(n):
            if r != c and M[r][c]:
                k = M[r][c] / M[c][c]
                M[r] = [x - k * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 1.0 for i in range(n)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--log', required=True); ap.add_argument('--ridge', type=float, default=0.2)
    ap.add_argument('--game', help='vanilla game folder (state names)')
    ap.add_argument('--eval', action='append', default=[],
                    help='another log (one snapshot): print the error of the fitted values on it alone (phase 12c: '
                         'a fit over several snapshots is checked on each)')
    a = ap.parse_args()
    urb, carrier, parent = groups(a.mod)
    bgroup = building_groups(a.mod)
    hist = history_levels(a.mod)
    names = state_names(a.mod, a.game)
    logged, contrib, unmatched = parse(a.log, urb, carrier, parent, bgroup, hist, names)
    if not logged: sys.exit('no CWP_URB lines matched')
    # 1. model check
    pairs = [(sum(contrib[s].values()), logged[s][1]) for s in logged if logged[s][1] > 0]
    ratio = sorted(m / y for m, y in pairs if y)
    print(f'states matched {len(logged)}, unmatched names {len(unmatched)}')
    if ratio:
        lo, md, hi = ratio[len(ratio) // 10], ratio[len(ratio) // 2], ratio[9 * len(ratio) // 10]
        print(f'model Y / logged Y: median {md:.3f}, 10th {lo:.3f}, 90th {hi:.3f}'
              + (' (far from 1: the model misses a source of urbanization; fix before trusting the fit)' if max(abs(lo - 1), abs(hi - 1)) > 0.05 else ' (the model rebuilds the logged Y)'))
    print('(the "after" errors below are for every fitted factor; apply_group_fit.py applies only factors at least 5% from 1)')
    # 2. fit
    gs = sorted({g for c in contrib.values() for g in c})
    idx = {g: i for i, g in enumerate(gs)}
    n = len(gs)
    AtA = [[0.0] * n for _ in range(n)]; Atb = [0.0] * n
    states = [s for s in logged if logged[s][0] > 0]
    for s in states:
        x, w = logged[s][0], 1.0 / logged[s][0]
        row = [0.0] * n
        for g, v in contrib[s].items(): row[idx[g]] = v
        for i in range(n):
            if row[i]:
                Atb[i] += w * row[i] * x
                for j in range(n):
                    if row[j]: AtA[i][j] += w * row[i] * row[j]
    scale = sum(AtA[i][i] for i in range(n)) / max(n, 1)
    for i in range(n):
        AtA[i][i] += a.ridge * scale; Atb[i] += a.ridge * scale
    f = [max(0.0, v) for v in solve(AtA, Atb)]
    def err(fac, lg=logged, ct=contrib):
        sts = [s for s in lg if lg[s][0] > 0]
        e = sorted(abs(sum((fac[idx[g]] if g in idx else 1.0) * v for g, v in ct[s].items()) - lg[s][0]) / lg[s][0] for s in sts)
        return e[len(e) // 2], e[9 * len(e) // 10]
    print('relative |Y - X| / X (median, 90th): before %.2f %.2f, after %.2f %.2f' % (*err([1.0] * n), *err(f)))
    for ev in a.eval:
        lg, ct, _ = parse(ev, urb, carrier, parent, bgroup, hist, names)
        print('  on %s alone: before %.2f %.2f, after %.2f %.2f' % (os.path.basename(ev), *err([1.0] * n, lg, ct), *err(f, lg, ct)))
    print('\ngroup                              now   factor  proposed')
    for g in gs:
        print(f'{g:34s} {urb[g]:6.0f}  {f[idx[g]]:6.2f}  {round(urb[g] * f[idx[g]] / 10) * 10:8.0f}')
    if unmatched:
        print('\nunmatched state names (first 10):', sorted(unmatched)[:10])

def parse(path, urb, carrier, parent, bgroup, hist, names):
    logged = defaultdict(lambda: [0.0, 0.0])
    contrib = {}
    unmatched = set()
    num = lambda s: float(s.replace(',', ''))
    for n, line in enumerate(read(path).splitlines()):
        i = line.find('CWP_URB;')
        if i < 0: continue
        parts = line[i:].split(';')
        if len(parts) < 6: continue
        fields = dict(p.split('=', 1) for p in parts[6:] if '=' in p)
        try:
            x, y = num(parts[3]), num(parts[4])
            if fields:   # levels per group logged in game: no history or names needed
                key = f'{parts[1]}|{parts[2]}|{n}'
                # is_building_group matches a group's descendants too (launch 2026-11-25: the military count
                # includes the logistics centres, urban facilities include owner buildings), so a logged field
                # is its whole subtree: subtract the fields of the nested carriers to get its own levels
                lv = {g: num(v) for g, v in fields.items() if g in urb}
                own = {g: v - sum(w for c, w in lv.items() if c != g and carrier(parent.get(c)) == g) for g, v in lv.items()}
                contrib[key] = {g: v * urb[g] for g, v in own.items() if v}
            else:        # older log format: composition from the 1946 history, matched by state name
                key = names.get(parts[1].strip())
                if not key: unmatched.add(parts[1]); continue
            logged[key][0] += x; logged[key][1] += y
        except ValueError:
            continue
    if not logged: sys.exit('no CWP_URB lines matched')
    for st in logged:
        if st in contrib: continue
        c = defaultdict(float)
        for b, lv in hist.get(st, {}).items():
            g = carrier(bgroup.get(b))
            if g: c[g] += lv * urb[g]
        contrib[st] = c
    return logged, contrib, unmatched

if __name__ == '__main__':
    main()
