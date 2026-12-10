"""Round production-method numbers to Jack's rule (2026-12-07). Run from the mod root:
  python3 tools/round_pm.py            # dry run, prints counts
  python3 tools/round_pm.py --write
Rule: whole below 10 (0.1 grid below 10 for pmg_automation_*, 12_subsistence and any value no whole number reaches within the cap), multiples of 5 to 1000, 100 to 10000,
1000 above. Goods inputs/outputs: per PM, pick floor/ceil per value so profit (outputs - inputs at goods cost) changes by
-2%..+7% of the block's gross goods value, no value moves over 25%, profit order inside each PM group is unchanged.
Employment lines keep their block sum (residual on the largest line). Percent-style values are never touched.
Cement plants are rounded like the rest (rounding-exempt in the labour-density band check); flipped-ladder PMs stay as they are. Keeps BOM and per-line CRLF/LF."""
import re, glob, math, itertools, collections, sys, os
CHANGED_LAST = [0]
PAT = re.compile(r'^(\s+)([a-z_0-9]+)\s*=\s*(-?[0-9]*\.?[0-9]+)(\s*#.*)?$')
GK = re.compile(r'goods_(input|output)_([a-z_]+)_add$')
EMP = re.compile(r'building_employment_[a-z_]+_add$')
LO, HI = 0.02, 0.07
# escalation (Jack, 7 Dec): a PM with no combination in the first band takes the narrowest wider one that has a combination
# that keeps the ladder order; (lowest allowed profit change, highest, cap on any one value's move), shares of the block's gross goods value
TIERS = [(0.02, 0.07, .25), (0.05, 0.10, .25), (0.10, 0.15, .25), (0.15, 0.25, .25), (0.15, 0.25, .5), (0.25, 0.40, .5), (0.40, 0.60, .5)]
pm2gs = collections.defaultdict(list)
EXEMPT_BUILDINGS = []
# cement plants are rounded like everything else and listed 'rounding: exempt' in the labour-density band check (Jack, 7 Dec)
# buildings whose value added per worker sits at the labour-density band edge: profit may not fall at all
NO_LOSS_BUILDINGS = ['aircraft_manufactories', 'explosives_industry', 'motor_industry', 'munitions_plants', 'combustion_plant', 'oil_refineries']

def step(a):
    return 1 if a < 10 else 5 if a <= 1000 else 100 if a <= 10000 else 1000
def rnd(v):
    a = abs(v); s = step(a); return math.copysign(math.floor(a / s + .5) * s, v)

price = {m.group(1): float(m.group(2)) for m in re.finditer(
    r'^(\w+)\s*=\s*\{[^{}]*?cost\s*=\s*([0-9.]+)', open('common/goods/00_goods.txt', encoding='utf-8-sig').read(), re.M | re.S)}
pm2g, gorder = {}, {}
for f in glob.glob('common/production_method_groups/*.txt'):
    s = open(f, encoding='utf-8-sig').read()
    for m in re.finditer(r'^(pmg_\w+)\s*=\s*\{(.*?)^\}', s, re.M | re.S):
        mm = re.search(r'production_methods\s*=\s*\{(.*?)\}', m.group(2), re.S)
        if mm:
            gorder[m.group(1)] = mm.group(1).split()
            for p in gorder[m.group(1)]: pm2g[p] = m.group(1); pm2gs[p].append(m.group(1))

def exempt_pms(blist=None):
    blist = EXEMPT_BUILDINGS if blist is None else blist
    out = set()
    for f in glob.glob('common/buildings/*.txt'):
        s = open(f, encoding='utf-8-sig').read()
        for b in blist:
            m = re.search(r'^building_' + b + r'\s*=\s*\{', s, re.M)
            if not m: continue
            nx = re.search(r'^\w+\s*=\s*\{', s[m.end():], re.M)
            body = s[m.start():m.end() + (nx.start() if nx else len(s))]
            for g in set(re.findall(r'(pmg_\w+)', body)): out |= set(gorder.get(g, []))
    return out

def fine(pm, f):
    return 'automation' in pm2g.get(pm, '') or f.endswith('12_subsistence.txt')
def on_grid(v, fn):
    a = abs(v)
    if fn and a < 10: return abs(a * 10 - round(a * 10)) < 1e-6
    return rnd(v) == v
def settled(v, fn):
    """Rounded under the rule, with Jack's 7 Dec extension: a value under 10 that no whole number reaches within the 50% cap
    may sit on the 0.1 grid."""
    return on_grid(v, fn) or (abs(v) < 10 and on_grid(v, True) and not cands(v, False, .5))
def cands(v, fn, cap=.25):
    a = abs(v); s = 0.1 if (fn and a < 10) else step(a)
    out = []
    for c in {math.floor(a / s + 1e-9) * s, math.ceil(a / s - 1e-9) * s}:
        c = round(c, 1)
        if c > 0 and abs(c - a) / a <= cap + 1e-9: out.append(math.copysign(c, v))
    return out
def profit(items):
    t = 0
    for k, v in items:
        m = GK.match(k); p = price.get(m.group(2), 0)
        t += v * p if m.group(1) == 'output' else -v * p
    return t
def num(v): return '%d' % v if v == int(v) else '%.1f' % v

WW = {}
for _f in glob.glob('common/pop_types/*.txt'):
    for _m in re.finditer(r'^(\w+)\s*=\s*\{(.*?)^\}', open(_f, encoding='utf-8-sig').read(), re.M | re.S):
        _w = re.search(r'wage_weight\s*=\s*([0-9.]+)', _m.group(2))
        if _w: WW[_m.group(1)] = float(_w.group(1))
def emp_ok(v, a250=True):
    """On the job-line grid: the rule's grid, or (Jack, 8 Dec) a multiple of 250 between 1000 and 10000."""
    a = abs(v)
    return rnd(v) == v or (a250 and 1000 <= a <= 10000 and abs(a / 250 - round(a / 250)) < 1e-9)
def emp_round(vals, keys, up_only=True):
    """Round every line of a job block onto the grid. Stages, narrowest first: exact block sum on the plain grid; exact sum
    allowing multiples of 250 (1,000 to 10,000); then the sum may drift by 1%, 3%, 10%, 50%, always ending on round numbers.
    Inside a stage a dynamic programme minimises total movement; a rise in the wage-weighted bill (it would pull a band-edge
    building under the labour-density band) is the second choice. Laborer and machinist lines never go down (automation cuts
    come off them) until the last stage."""
    tgt = round(sum(vals) * 1000)
    ww = [WW.get(EMP.match(k).group(0)[len('building_employment_'):-len('_add')], 1.0) for k in keys]
    w0 = sum(w * v for w, v in zip(ww, vals))
    def build(a250, D, lockon):
        def grid(v):
            out = []; sgn = 1 if v >= 0 else -1; a = abs(v); x = max(0.0, a - D)
            while x <= a + D + 1e-9:
                s_ = step(x if x > 0 else 0.0); g = math.ceil(x / s_ - 1e-9) * s_
                if g > a + D + 1e-9: break
                if g not in out: out.append(g)
                x = g + s_ if g >= x - 1e-9 else x + s_
            if a250:
                y = math.ceil(max(a - D, 1000) / 250 - 1e-9) * 250
                while y <= min(a + D, 10000) + 1e-9:
                    if y not in out: out.append(y)
                    y += 250
            return [sgn * g for g in sorted(out)]
        states = {(0, 0): (0.0, [])}
        for v, w, k in zip(vals, ww, keys):
            pt = k[len('building_employment_'):-len('_add')]
            lock = lockon and pt in ('laborers', 'machinists') and v > 0
            nxt = {}
            for (sm, wb), (sc, ch) in states.items():
                for g in grid(v):
                    if lock and g < v - 1e-9: continue
                    kk = (sm + round(g * 1000), wb + round(g * w * 1000)); n = sc + abs(g - v)
                    if kk not in nxt or n < nxt[kk][0]: nxt[kk] = (n, ch + [g])
            states = nxt
        return [(sm - tgt, max(0.0, wb / 1000 - w0), sc, ch) for (sm, wb), (sc, ch) in states.items()]
    D0 = max(step(abs(v)) for v in vals)
    for a250, Dm, frac, lockon in ((False, 1, 0, True), (True, 1, 0, True), (True, 1, .01, True), (True, 2, .03, True),
                                    (True, 3, .10, True), (True, 5, .50, True), (True, 5, .50, False)):
        cand = build(a250, D0 * Dm, lockon); slack = frac * abs(tgt) + 1e-6
        for rise in (False, True):
            pool = [c for c in cand if abs(c[0]) <= slack and (rise or c[1] <= 1e-6)]
            if pool: return min(pool, key=lambda c: (abs(c[0]), c[2]))[3]
    return list(vals)
def ref_values():
    import subprocess
    out = {}
    for f in sorted(glob.glob('common/production_methods/*.txt')):
        r = subprocess.run(['git', 'show', 'origin/CWP2:' + f], capture_output=True, text=True)
        if r.returncode: return {}
        pm = None
        for l in r.stdout.lstrip('\ufeff').split('\n'):
            m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
            if m: pm = m.group(1); out[pm] = []
            mm = PAT.match(l.rstrip('\r'))
            if pm and mm and GK.match(mm.group(2)): out[pm].append(float(mm.group(3)))
    return out
def run(write):
    skip = exempt_pms(); noloss = exempt_pms(NO_LOSS_BUILDINGS); changed = collections.Counter(); newvals = {}; curp = {}; reg = {}; bumps = {}
    files = {}
    for f in sorted(glob.glob('common/production_methods/*.txt')):          # every PM's profit before this run (ladder peers)
        pm0 = None; acc = collections.defaultdict(list)
        for l in open(f, encoding='utf-8-sig', newline='').read().split('\n'):
            m0 = re.match(r'^(pm_\w+)\s*=\s*\{', l)
            if m0: pm0 = m0.group(1); acc[pm0]
            m1 = PAT.match(l.rstrip('\r'))
            if pm0 and m1 and GK.match(m1.group(2)): acc[pm0].append((m1.group(2), float(m1.group(3))))
        for q, it in acc.items(): curp[q] = profit(it)
    curp0 = dict(curp)
    for f in sorted(glob.glob('common/production_methods/*.txt')):
        raw = open(f, encoding='utf-8-sig', newline='').read(); lines = raw.split('\n'); files[f] = lines
        pm = None; blocks = collections.defaultdict(list); emp = collections.defaultdict(list); its_k = collections.defaultdict(list)
        for i, l in enumerate(lines):
            m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
            if m: pm = m.group(1)
            mm = PAT.match(l.rstrip('\r'))
            if not (pm and mm): continue
            if GK.match(mm.group(2)): blocks[pm].append((i, mm.group(2), float(mm.group(3))))
            elif EMP.match(mm.group(2)): emp[pm].append((i, float(mm.group(3)))); its_k[pm].append((i, mm.group(2)))
        for pm_, its_ in blocks.items(): reg[pm_] = (f, [i_ for i_, _, _ in its_], [k_ for _, k_, _ in its_])
        def put(i, v):
            m = PAT.match(lines[i].rstrip('\r')); cr = '\r' if lines[i].endswith('\r') else ''
            lines[i] = m.group(1) + m.group(2) + ' = ' + num(v) + (m.group(4) or '') + cr
        for pm, its in emp.items():                      # employment: sum-preserving
            if pm in skip: continue
            vals = [v for _, v in its]
            if any(v < 0 for v in vals):                 # automation job cuts: toward zero, never past the base headcount
                def tz(v):                                  # toward zero: the plain grid or a multiple of 250 (1,000 to 10,000)
                    a = abs(v); g = math.floor(a / step(a) + 1e-9) * step(a)
                    if 1000 <= a <= 10000: g = max(g, math.floor(a / 250 + 1e-9) * 250)
                    return math.copysign(g, v)
                rs = [tz(v) if v < 0 else rnd(v) for v in vals]
                if all(abs(a - b) < 1e-9 for a, b in zip(rs, vals)): continue
            elif all(emp_ok(v) for v in vals): continue      # already on the grid (250s allowed): leave the block alone
            else: rs = emp_round(vals, [m_ for _, m_ in its_k[pm]])
            for (i, v), r in zip(its, rs):
                if r != v: put(i, r); changed['employment'] += 1
        for pm, its in blocks.items():                   # goods: profit-safe
            if pm in skip: continue
            fn = fine(pm, f); vals = [v for _, _, v in its]
            if all(settled(v, fn) for v in vals): continue
            gross = sum(abs(v) * price.get(GK.match(k).group(2), 0) for _, k, v in its) or 1
            base = profit([(k, v) for _, k, v in its])
            peers = [(q, curp.get(q, 0.0)) for g in pm2gs[pm] for q in gorder[g] if q != pm]
            best = None
            for mode in ('whole', 'fine'):                # fine: a value no whole number reaches may take the 0.1 grid
                for ti, (lo, hi, cap) in enumerate(TIERS):
                    def opt(v):
                        if on_grid(v, fn): return [v]
                        w = cands(v, fn, cap)
                        if w: return w + [v]            # a whole step, or leave it (partial roundings may be the only legal ones)
                        if mode == 'whole' or abs(v) >= 10 or cands(v, False, .5): return [v]
                        return cands(v, True, cap) + [v]   # no whole step within 50%: the 0.1 grid
                    opts = [opt(v) for _, _, v in its]
                    if math.prod(len(o) for o in opts) > 200000: break
                    tb = None
                    for combo in itertools.product(*opts):
                        np_ = profit([(its[j][1], combo[j]) for j in range(len(its))])
                        d = np_ - base
                        if d < -(0 if pm in noloss else lo) * gross - 1e-9 or d > hi * gross: continue
                        # ladder: every strict order AND every existing tie against the group's other PMs stays exactly as it was
                        if any((base - qp) * (np_ - qp) < 0 or ((base - qp) != 0 and abs(np_ - qp) < 1e-9)
                               or ((base - qp) == 0 and abs(np_ - qp) > 1e-9) for q, qp in peers): continue
                        sc = (sum(1 for j in range(len(its)) if not settled(combo[j], fn)), abs(d))
                        if tb is None or sc < tb[0]: tb = (sc, combo)
                    if tb and (best is None or tb[0][0] < best[0][0]): best = tb
                    if best and best[0][0] == 0: break    # fully rounded in the narrowest tier that can do it
                if best and best[0][0] == 0: break
            if not best: continue
            newvals[pm] = best[1]; curp[pm] = profit([(its[j][1], best[1][j]) for j in range(len(its))])
            for (i, k, v), nv in zip(its, best[1]):
                if nv != v: put(i, nv); changed['goods'] += 1
    # ladder bump (Jack, 8 Dec): a value no combination could round without breaking the ladder is rounded to the nearest grid value
    # and the PMs it now conflicts with are re-rounded one notch (grid steps) until strict order and ties match the original again
    orig_p = dict(curp0)
    def vals_of(pm):
        f_, idx, ks = reg[pm]; return [float(PAT.match(files[f_][i].rstrip('\r')).group(3)) for i in idx]
    orig_v = {q: vals_of(q) for q in reg}
    ref_v = ref_values()                         # CWP2's values: the 50% cap and the no-loss rule are measured against them
    for q in reg:
        if q in ref_v and len(ref_v[q]) == len(orig_v[q]): orig_v[q] = ref_v[q]
    def nl_ok(pm, newp):
        base_ = profit(list(zip(reg[pm][2], orig_v[pm]))) if pm in reg else orig_p.get(pm, 0.0)
        return pm not in noloss or newp >= base_ - 1e-9
    def cap_ok(pm, vs): return all(abs(a_) <= 1e-12 or abs(b_ - a_) / abs(a_) <= .5 + 1e-9 for a_, b_ in zip(orig_v[pm], vs))
    def put_vals(pm, vs):
        f_, idx, ks = reg[pm]
        for i, v in zip(idx, vs):
            m = PAT.match(files[f_][i].rstrip('\r')); cr = '\r' if files[f_][i].endswith('\r') else ''
            files[f_][i] = m.group(1) + m.group(2) + ' = ' + num(v) + (m.group(4) or '') + cr
    def prof(pm, vs): return profit(list(zip(reg[pm][2], vs)))
    def grosso(pm, vs): return sum(abs(v) * price.get(GK.match(k).group(2), 0) for k, v in zip(reg[pm][2], vs)) or 1
    def nearest(v, fn):
        a = abs(v)
        if a < 10 and not fn and cands(v, False, .5):
            c = rnd(v)
            if c != 0 and abs(c - a) / a <= .5 + 1e-9: return c
        if a < 10:
            c = round(a * 10) / 10
            if c == 0: c = 0.1
            if (not fn) and not cands(v, False, .5): return math.copysign(round(c, 1), v)
            if fn: return math.copysign(round(c, 1), v)
        return rnd(v)
    def peers_of(pm): return {q for g in pm2gs[pm] for q in gorder[g] if q != pm}
    def rel(a, b): return (a > b + 1e-6) - (a < b - 1e-6)
    def ok_pair(pm, newp, q, qp): return rel(newp, qp) == rel(orig_p.get(pm, 0.0), orig_p.get(q, 0.0))
    def neighbours(v, fn, k=2):
        """Grid values within k steps of the nearest grid value to v (same sign), at most 60% from v."""
        a = abs(v); out = set(); x = abs(nearest(v, fn))
        fine_ = lambda y: y < 10 and (fn or not cands(v, False, .5))
        def up(y):
            return round(y + (0.1 if fine_(y) else step(y + 1e-6)), 1)
        def down(y):
            return round(y - (0.1 if (y <= 10 and fine_(y - 1e-6)) else step(y - 1e-6)), 1)
        for d in range(-k, k + 1):
            y = x
            for _ in range(abs(d)): y = up(y) if d > 0 else down(y)
            if y > 0 and abs(y - a) / a <= .6 + 1e-9: out.add(math.copysign(y, v))
        return sorted(out)
    def attempt(X, fixed):
        """Set X to `fixed`, then re-round the PMs it conflicts with, breadth first, one notch at a time. Returns the saved
        old values if it worked (state kept), else None (state restored)."""
        saved = {X: vals_of(X)}
        if not cap_ok(X, fixed) or not nl_ok(X, prof(X, fixed)): return None
        put_vals(X, fixed); curp[X] = prof(X, fixed)
        queue = [X]; seen = {X}; steps = 0; ok = True
        while queue and ok:
            cur = queue.pop(0); steps += 1
            if steps > 40:
                ok = False; break
            for Q in sorted(peers_of(cur), key=lambda q_: (abs(orig_p.get(q_, 0.0) - orig_p.get(cur, 0.0)), q_)):   # nearest rung first
                if ok_pair(Q, curp.get(Q, 0.0), cur, curp[cur]): continue
                if Q in skip or Q not in reg:
                    if os.environ.get('RPM_DEBUG') and os.environ['RPM_DEBUG'] in X: print('FIXEDPEER', X, fixed, Q, curp.get(Q), 'vs', cur, curp.get(cur))
                    ok = False; break      # a goods-free or exempt PM cannot move
                if Q in seen and Q != X:
                    if os.environ.get('RPM_DEBUG') and os.environ['RPM_DEBUG'] in X: print('SEEN', X, fixed, Q)
                    ok = False; break          # a PM already moved this attempt would have to move again
                fQ = reg[Q][0]; fnQ = fine(Q, fQ); vq = vals_of(Q); saved.setdefault(Q, vq)
                opts = [neighbours(v, fnQ) for v in vq]
                if math.prod(len(o) for o in opts) > 60000: ok = False; break
                frozen = seen | {cur}
                bestq = None
                for combo in itertools.product(*opts):
                    np_ = prof(Q, list(combo))
                    if not nl_ok(Q, np_) or not cap_ok(Q, list(combo)): continue
                    if not all(ok_pair(Q, np_, R, curp.get(R, 0.0)) for R in peers_of(Q) if R in frozen or R not in reg or R in skip): continue
                    sc = (abs(np_ - prof(Q, vq)) / grosso(Q, vq), sum(1 for a_, b_ in zip(combo, vq) if a_ != b_))
                    if bestq is None or sc < bestq[0]: bestq = (sc, list(combo), np_)
                if bestq is None:
                    if os.environ.get('RPM_DEBUG') and os.environ['RPM_DEBUG'] in X:
                        t_ = [c_ for c_ in itertools.product(*opts) if prof(Q, list(c_)) < -150][:2]
                        print('DBG', len(list(itertools.product(*opts))), t_, [(R, curp.get(R), orig_p.get(R), R in frozen, R in reg, R in skip) for R in peers_of(Q)], 'origQ', orig_p.get(Q), 'frozen', frozen)
                    if os.environ.get('RPM_DEBUG') and os.environ['RPM_DEBUG'] in X: print('NOBUMP', X, 'fixed', fixed, 'Q', Q, 'orig', vq, 'cur peer profits', {R: curp.get(R) for R in peers_of(Q)}, 'newX', curp[X])
                    ok = False; break
                put_vals(Q, bestq[1]); curp[Q] = bestq[2]; seen.add(Q); queue.append(Q)
        if not ok:
            for q_, v_ in saved.items(): put_vals(q_, v_); curp[q_] = prof(q_, v_)
            return None
        return saved
    def grid_both(v, fn):
        """The grid values just below and above v (the nearest first); whole steps first, the 0.1 grid only when no whole step reaches."""
        a = abs(v)
        if a >= 10 or fn: cs = cands(v, fn, 9.0)
        elif cands(v, False, .5): cs = cands(v, False, 9.0)
        else: cs = cands(v, True, 9.0)
        cs = sorted(set(cs), key=lambda c: abs(abs(c) - a))
        return cs[:2] or [nearest(v, fn)]
    left = []
    for X in sorted(reg):
        if X in skip: continue
        fX = reg[X][0]; fnX = fine(X, fX); vx = vals_of(X)
        if all(settled(v, fnX) for v in vx): continue
        opts = [neighbours(v, fnX, 3) if not settled(v, fnX) else neighbours(v, fnX, 2) for v in vx]
        if math.prod(len(o) for o in opts) > 20000: opts = [grid_both(v, fnX) if not settled(v, fnX) else neighbours(v, fnX, 1) for v in vx]
        base_p = prof(X, vx)
        cands_x = sorted(itertools.product(*opts), key=lambda c: (sum(1 for a_, b_ in zip(c, vx) if a_ != b_ and settled(b_, fnX)), abs(prof(X, list(c)) - base_p)))
        done_ = None
        for c in cands_x[:4000]:
            done_ = attempt(X, list(c))
            if done_ is not None: break
        if done_ is None: left.append(X); continue
        for q_, v_ in done_.items():
            if vals_of(q_) != v_: changed['goods'] += 1; bumps[q_] = ('bumped for ' + X) if q_ != X else 'nearest grid value (ladder rethought)'
    if left: print('ladder bump failed for:', sorted(left))
    # ladder check: undo flipped PMs
    def pm_profit(getter):
        d = {}
        for f in files:
            pm = None; its = collections.defaultdict(list)
            for l in getter(f):
                m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
                if m: pm = m.group(1); its[pm]
                mm = PAT.match(l.rstrip('\r'))
                if pm and mm and GK.match(mm.group(2)): its[pm].append((mm.group(2), float(mm.group(3))))
            for p, i in its.items(): d[p] = profit(i)
        return d
    before = pm_profit(lambda f: open(f, encoding='utf-8-sig', newline='').read().split('\n'))
    after = pm_profit(lambda f: files[f])
    flip = set()
    for g, pms in gorder.items():
        pms = [p for p in pms if p in before and p in after]
        for a, b in itertools.combinations(pms, 2):
            db, da = before[a] - before[b], after[a] - after[b]
            if db * da < 0 or (db != 0 and da == 0):
                flip |= {a, b}
                if os.environ.get('RPM_DEBUG'): print('FLIP', g, a, b, db, da)
    print(dict(changed), 'ladder-flip PMs left alone:', sorted(flip)); CHANGED_LAST[0] = sum(changed.values())
    if flip: return run_without(flip, write)
    return finish(files, write)
# Hand-set values applied last, so a rerun after a generator reproduces them. Each fixes a ladder or headcount finding
# that plain rounding caused (docs/agents/areas/pm-number-rounding.md): paper-mill automation cuts stay within the base laborer headcount of 600.
OVERRIDES = {
    'pm_wet_process_kilns': {'building_employment_laborers_add': 1700, 'building_employment_machinists_add': 700, 'building_employment_engineers_add': 100},
    'pm_pneumatic_hydraulic_control_for_motor_industry': {'goods_input_tools_add': 0.5, 'goods_input_electricity_add': 0.8},
    'pm_conveyor_assembly_lines_industry_for_paper_manufactories': {'building_employment_laborers_add': -600},
    'pm_articulated_robotic_automation_industry_for_paper_manufactories': {'building_employment_laborers_add': -600},
    'pm_programmable_robotic_automation_industry_for_paper_manufactories': {'building_employment_laborers_add': -600},
    'pm_autonomous_robotic_automation_for_paper_manufactories': {'building_employment_laborers_add': -600},
}
def apply_overrides(lines):
    pm = None
    for i, l in enumerate(lines):
        m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
        if m: pm = m.group(1)
        mm = PAT.match(l.rstrip('\r'))
        if pm in OVERRIDES and mm and mm.group(2) in OVERRIDES[pm]:
            cr = '\r' if l.endswith('\r') else ''
            lines[i] = mm.group(1) + mm.group(2) + ' = ' + num(OVERRIDES[pm][mm.group(2)]) + (mm.group(4) or '') + cr
TERM = re.compile(r'([a-z_]+) (-?[0-9]*\.?[0-9]+)x([0-9.]+)')
def fnum(v): return ('%.2f' % v).rstrip('0').rstrip('.')
def refresh_balance(lines, orig):
    """Rewrite the numbers of `# balance:` comments (inputs / outputs / machines totals and their `good NxP` terms) in
    every PM whose goods changed, so the comment follows the rounded values."""
    pm = None; spans = collections.defaultdict(list); ins = collections.defaultdict(dict); outs = collections.defaultdict(dict)
    touched = set()
    for i, l in enumerate(lines):
        m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
        if m: pm = m.group(1)
        mm = PAT.match(l.rstrip('\r')); gm = mm and GK.match(mm.group(2))
        if gm: (ins if gm.group(1) == 'input' else outs)[pm][gm.group(2)] = float(mm.group(3))
        if l != orig[i] and gm: touched.add(pm)
        if pm and '# balance:' in l: spans[pm].append(i)
    for pm in touched | set(OVERRIDES):
        for i in spans[pm]:
            l = lines[i]
            def sect(label, d):
                def rep(m):
                    terms = m.group(2); tot = 0.0; ok = True
                    def t(x):
                        nonlocal tot, ok
                        g = x.group(1)
                        if g not in d: ok = False; return x.group(0)
                        tot += d[g] * float(x.group(3)); return '%s %sx%s' % (g, fnum(d[g]), x.group(3))
                    new = TERM.sub(t, terms)
                    return '%s %s (%s)' % (m.group(1), fnum(tot), new) if ok else m.group(0)
                return rep
            l = re.sub(r'(inputs) -?[0-9.]+ \(([^()]*)\)', sect('inputs', ins[pm]), l)
            l = re.sub(r'(outputs) -?[0-9.]+ \(([^()]*)\)', sect('outputs', outs[pm]), l)
            l = re.sub(r'(machines) -?[0-9.]+ \(([^()]*)\)', sect('machines', ins[pm]), l)
            if 'refined_fuel' in outs[pm] and ins[pm].get('oil'):
                l = re.sub(r'(fuel per crude) [0-9.]+(?! marginal)(?=[;)\s]|$)', lambda m: '%s %s' % (m.group(1), fnum(outs[pm]['refined_fuel'] / ins[pm]['oil'])), l)
            lines[i] = l
def finish(files, write):
    for lines in files.values(): apply_overrides(lines)
    for f, lines in files.items():
        refresh_balance(lines, open(f, encoding='utf-8-sig', newline='').read().split('\n'))
    if write:
        for f, lines in files.items(): open(f, 'w', encoding='utf-8-sig', newline='').write('\n'.join(lines))
    return files
EXTRA_SKIP = set()
def run_without(flip, write):
    global exempt_pms
    old = exempt_pms; exempt_pms = lambda blist=None: old(blist) | (flip if blist is None else set())
    try: return run(write)
    finally: exempt_pms = old
def report(outdir, prevref='HEAD'):
    """Per-PM profit changes against origin/CWP2: profits at goods cost, % of the block's gross goods value, band used."""
    import subprocess
    os.makedirs(outdir, exist_ok=True)
    def goods(text):
        pm = None; d = collections.OrderedDict()
        for l in text.split('\n'):
            m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
            if m: pm = m.group(1); d[pm] = []
            mm = PAT.match(l.rstrip('\r'))
            if pm and mm and GK.match(mm.group(2)): d[pm].append((mm.group(2), float(mm.group(3))))
        return d
    old, new = {}, {}
    for f in sorted(glob.glob('common/production_methods/*.txt')):
        old.update(goods(subprocess.run(['git', 'show', 'origin/CWP2:' + f], capture_output=True, text=True).stdout.lstrip('\ufeff')))
        new.update(goods(open(f, encoding='utf-8-sig', newline='').read()))
    exempt = exempt_pms(); rows = []
    for pm, a in old.items():
        b = new.get(pm, [])
        if a == b or not a: continue
        gross = sum(abs(v) * price.get(GK.match(k).group(2), 0) for k, v in a) or 1
        pa, pb = profit(a), profit(b); pct = (pb - pa) / gross
        mv = max((abs(y - x) / abs(x) for (k, x), (k2, y) in zip(a, b) if x), default=0)
        tier = next((i for i, (lo, hi, cap) in enumerate(TIERS) if -lo - 1e-9 <= pct <= hi + 1e-9 and mv <= cap + 1e-9), len(TIERS))
        label = 'pass 1: -2%..+7%' if tier == 0 else ('pass 2: %d%%..+%d%%, cap %d%%' % (-TIERS[tier][0] * 100, TIERS[tier][1] * 100, TIERS[tier][2] * 100) if tier < len(TIERS) else 'outside tiers (hand-set override or bump step)')
        rows.append(dict(pm=pm, group=pm2g.get(pm, ''), before=pa, after=pb, pct=pct, maxmove=mv, band=label, gross=gross))
    rows.sort(key=lambda r: -abs(r['pct']))
    with open(os.path.join(outdir, 'profit-changes.tsv'), 'w', encoding='utf-8') as h:
        h.write('pm\tgroup\tprofit_before\tprofit_after\tchange_pct_of_gross\tmax_value_move_pct\tband\n')
        for r in rows: h.write('%s\t%s\t%.1f\t%.1f\t%.2f\t%.1f\t%s\n' % (r['pm'], r['group'], r['before'], r['after'], r['pct'] * 100, r['maxmove'] * 100, r['band']))
    hist = collections.Counter(r['band'] for r in rows)
    left = []
    for pm, b in new.items():
        if pm in exempt: continue
        f = next((f for f in glob.glob('common/production_methods/*.txt') if re.search(r'^' + pm + r'\s*=', open(f, encoding='utf-8-sig').read(), re.M)), '')
        off = [(k, v) for k, v in b if not settled(v, fine(pm, f))]
        if off: left.append((pm, off))
    with open(os.path.join(outdir, 'profit-changes.md'), 'w', encoding='utf-8') as h:
        h.write('# PM rounding: profit change per PM (generated by `python3 tools/round_pm.py --report DIR`)\n\n')
        h.write('Profit = outputs minus inputs at goods cost (per week at full level), before = origin/CWP2, after = this branch. Change is a share of the block\'s gross goods value (inputs + outputs).\n\n## Histogram\n\n| band | PMs |\n|---|---:|\n')
        for k, n in sorted(hist.items()): h.write('| %s | %d |\n' % (k, n))
        h.write('\nPMs changed: %d. Largest absolute change: %.1f%%.\n\n## All PMs, widest change first\n\n| PM | group | before | after | change %% of gross | max value move %% | band |\n|---|---|---:|---:|---:|---:|---|\n' % (len(rows), abs(rows[0]['pct']) * 100 if rows else 0))
        for r in rows: h.write('| %s | %s | %.1f | %.1f | %+.1f | %.0f | %s |\n' % (r['pm'], r['group'], r['before'], r['after'], r['pct'] * 100, r['maxmove'] * 100, r['band']))
        h.write('\n## Ladders whose widest PM change exceeds 7%\n\n')
        wide = collections.defaultdict(list)
        for r in rows:
            if abs(r['pct']) > 0.07:
                for g in pm2gs[r['pm']]: wide[g].append(r['pm'])
        chg = {r['pm']: r for r in rows}
        for g in sorted(wide):
            h.write('### %s\n\n| rung | PM | profit before | profit after | change %% |\n|---:|---|---:|---:|---:|\n' % g)
            for i, q in enumerate(gorder[g], 1):
                r = chg.get(q); pb = profit(old.get(q, [])); pa = profit(new.get(q, []))
                h.write('| %d | %s | %.1f | %.1f | %s |\n' % (i, q, pb, pa, '%+.1f' % (r['pct'] * 100) if r else '0'))
            h.write('\n')
        prev = {}
        for f in sorted(glob.glob('common/production_methods/*.txt')):
            prev.update(goods(subprocess.run(['git', 'show', prevref + ':' + f], capture_output=True, text=True).stdout.lstrip('\ufeff')))
        ripple = [(pm, prev[pm], new[pm]) for pm in new if pm in prev and prev[pm] != new[pm]]
        h.write('## Ladder-bump step (8 Dec): PMs changed against the previous commit (see --prev)\n\n')
        h.write('The leftovers that could not round without breaking ladder order were rounded to the nearest grid value and the PMs they conflicted with were re-rounded one notch (grid steps) so that strict order and ties match CWP2 again. Profit is per week at goods cost.\n\n')
        h.write('| PM | group | profit CWP2 | profit previous | profit now | now vs CWP2 % of gross | values (previous -> now) |\n|---|---|---:|---:|---:|---:|---|\n')
        for pm, a_, b_ in sorted(ripple, key=lambda t: t[0]):
            o_ = old.get(pm, []); gr = sum(abs(v) * price.get(GK.match(k).group(2), 0) for k, v in o_) or 1
            h.write('| %s | %s | %.1f | %.1f | %.1f | %+.1f | %s |\n' % (pm, ', '.join(pm2gs.get(pm, [])), profit(o_), profit(a_), profit(b_), 100 * (profit(b_) - profit(o_)) / gr,
                    ', '.join('%s %g->%g' % (k.replace('goods_', '').replace('_add', ''), x, y) for (k, x), (_, y) in zip(a_, b_) if x != y)))
        h.write('\n')
        h.write('## Remaining unrounded goods values (true exceptions)\n\nCement plants are rounded like the rest. A value under 10 that no whole number reaches within the 50% cap may sit on the 0.1 grid and counts as rounded; the values listed here have neither a whole nor a 0.1 combination, or no combination that keeps ladder order inside the widest band tried (up to -40%..+60% of gross).\n\n')
        h.write('%d PMs, %d values.\n\n' % (len(left), sum(len(o) for _, o in left)))
        for pm, off in left: h.write('- %s (%s) [%s]: %s\n' % (pm, pm2g.get(pm, ''), 'value under 1, no whole-number step within the cap' if any(abs(v) < 1 and not fine(pm, f) for _, v in off) else 'no combination keeps the ladder order in the widest band', ', '.join('%s %g' % (k.replace('goods_', '').replace('_add', ''), v) for k, v in off)))
    print('report: %d PMs changed, %d with leftovers -> %s' % (len(rows), len(left), outdir))

if __name__ == '__main__':
    for _ in range(6):                                  # peers' profits move between passes: run to a fixpoint
        r = run('--write' in sys.argv)
        if '--write' not in sys.argv or not CHANGED_LAST[0]: break
    if '--report' in sys.argv: report(sys.argv[sys.argv.index('--report') + 1], sys.argv[sys.argv.index('--prev') + 1] if '--prev' in sys.argv else 'HEAD')
