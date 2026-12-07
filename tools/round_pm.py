"""Round production-method numbers to Jack's rule (2026-12-07). Run from the mod root:
  python3 tools/round_pm.py            # dry run, prints counts
  python3 tools/round_pm.py --write
Rule: whole below 10 (0.1 grid below 10 for pmg_automation_* and 12_subsistence), multiples of 5 to 1000, 100 to 10000,
1000 above. Goods inputs/outputs: per PM, pick floor/ceil per value so profit (outputs - inputs at goods cost) changes by
-2%..+7% of the block's gross goods value, no value moves over 25%, profit order inside each PM group is unchanged.
Employment lines keep their block sum (residual on the largest line). Percent-style values are never touched.
Cement plants and flipped-ladder PMs stay as they are. Keeps BOM and per-line CRLF/LF."""
import re, glob, math, itertools, collections, sys
PAT = re.compile(r'^(\s+)([a-z_0-9]+)\s*=\s*(-?[0-9]*\.?[0-9]+)(\s*#.*)?$')
GK = re.compile(r'goods_(input|output)_([a-z_]+)_add$')
EMP = re.compile(r'building_employment_[a-z_]+_add$')
LO, HI = 0.02, 0.07
EXEMPT_BUILDINGS = ['cement_plants']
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
            for p in gorder[m.group(1)]: pm2g[p] = m.group(1)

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
def cands(v, fn):
    a = abs(v); s = 0.1 if (fn and a < 10) else step(a)
    out = []
    for c in {math.floor(a / s + 1e-9) * s, math.ceil(a / s - 1e-9) * s}:
        c = round(c, 1)
        if c > 0 and abs(c - a) / a <= .25: out.append(math.copysign(c, v))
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
def emp_round(vals, keys, up_only=True):
    """Round each line onto the rule's grid keeping the exact block sum. A dynamic programme over the lines picks, for
    each, a grid point within the coarsest step of the block of its old value; the block's wage-weighted bill may not rise
    (a rise would pull a band-edge building under the labour-density band), then total movement is minimised. Falls back
    to the largest-line residual when no grid combination hits the sum."""
    tgt = round(sum(vals) * 1000); D = max(step(abs(v)) for v in vals)
    ww = [WW.get(EMP.match(k).group(0)[len('building_employment_'):-len('_add')], 1.0) for k in keys]
    def grid(v):
        out = []; sgn = 1 if v >= 0 else -1; a = abs(v)
        lo, hi = max(0.0, a - D), a + D
        x = lo
        while x <= hi + 1e-9:
            s_ = step(x if x > 0 else 0.0)
            g = math.ceil(x / s_ - 1e-9) * s_
            if g > hi + 1e-9: break
            if g not in out: out.append(g)
            x = g + s_ if g >= x - 1e-9 else x + s_
        return [sgn * g for g in out]
    w0 = sum(w * v for w, v in zip(ww, vals))
    states = {(0, 0): (0.0, [])}
    for v, w, k in zip(vals, ww, keys):
        pt = k[len('building_employment_'):-len('_add')]
        lock = up_only and pt in ('laborers', 'machinists') and v > 0   # automation cuts come off these: never round them down
        nxt = {}
        for (sm, wb), (sc, ch) in states.items():
            for g in grid(v):
                if lock and g < v - 1e-9: continue
                k = (sm + round(g * 1000), wb + round(g * w * 1000)); n = sc + abs(g - v)
                if k not in nxt or n < nxt[k][0]: nxt[k] = (n, ch + [g])
        states = nxt
    ok = [(max(0.0, wb / 1000 - w0 - 1e-6) > 0, max(0.0, wb / 1000 - w0), sc, ch) for (sm, wb), (sc, ch) in states.items() if sm == tgt]
    if ok: return min(ok, key=lambda t: t[:3])[3]
    if up_only: return emp_round(vals, keys, False)
    near = [(abs(sm - tgt), sc, ch) for (sm, wb), (sc, ch) in states.items() if abs(sm - tgt) <= 0.01 * abs(tgt) + 1e-6]
    if near: return min(near, key=lambda t: t[:2])[2]    # no grid combination keeps the sum: closest sum within 1%
    rs = [rnd(v) for v in vals]; res = sum(vals) - sum(rs)
    if res: rs[max(range(len(rs)), key=lambda t: abs(rs[t]))] += res
    return rs
def run(write):
    skip = exempt_pms(); noloss = exempt_pms(NO_LOSS_BUILDINGS); changed = collections.Counter(); newvals = {}
    files = {}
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
        def put(i, v):
            m = PAT.match(lines[i].rstrip('\r')); cr = '\r' if lines[i].endswith('\r') else ''
            lines[i] = m.group(1) + m.group(2) + ' = ' + num(v) + (m.group(4) or '') + cr
        for pm, its in emp.items():                      # employment: sum-preserving
            if pm in skip: continue
            vals = [v for _, v in its]
            if any(v < 0 for v in vals):                 # automation job cuts: toward zero, never past the base headcount
                rs = [math.copysign(math.floor(abs(v) / step(abs(v)) + 1e-9) * step(abs(v)), v) if v < 0 else rnd(v) for v in vals]
                if all(abs(a - b) < 1e-9 for a, b in zip(rs, vals)): continue
            else: rs = emp_round(vals, [m_ for _, m_ in its_k[pm]])
            for (i, v), r in zip(its, rs):
                if r != v: put(i, r); changed['employment'] += 1
        for pm, its in blocks.items():                   # goods: profit-safe
            if pm in skip: continue
            fn = fine(pm, f); vals = [v for _, _, v in its]
            if all(on_grid(v, fn) for v in vals): continue
            gross = sum(abs(v) * price.get(GK.match(k).group(2), 0) for _, k, v in its) or 1
            base = profit([(k, v) for _, k, v in its])
            opts = [[v] if on_grid(v, fn) else (cands(v, fn) or [v]) for _, _, v in its]
            if math.prod(len(o) for o in opts) > 200000: continue
            best = None
            for combo in itertools.product(*opts):
                d = profit([(its[j][1], combo[j]) for j in range(len(its))]) - base
                if d < -(0 if pm in noloss else LO) * gross - 1e-9 or d > HI * gross: continue
                sc = (sum(1 for j in range(len(its)) if not on_grid(combo[j], fn)), abs(d))
                if best is None or sc < best[0]: best = (sc, combo)
            if not best: continue
            newvals[pm] = best[1]
            for (i, k, v), nv in zip(its, best[1]):
                if nv != v: put(i, nv); changed['goods'] += 1
    # ladder check: undo flipped PMs
    def pm_profit(getter):
        d = {}
        for f in files:
            pm = None; its = collections.defaultdict(list)
            for l in getter(f):
                m = re.match(r'^(pm_\w+)\s*=\s*\{', l)
                if m: pm = m.group(1)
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
            if db * da < 0 or (db != 0 and da == 0): flip |= {a, b}
    print(dict(changed), 'ladder-flip PMs left alone:', sorted(flip))
    if flip: return run_without(flip, write)
    return finish(files, write)
# Hand-set values applied last, so a rerun after a generator reproduces them. Each fixes a ladder or headcount finding
# that plain rounding caused (docs/agents/areas/pm-number-rounding.md): paper-mill automation cuts stay within the base laborer headcount of 600.
OVERRIDES = {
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
        if l != orig[i] and mm and (gm or EMP.match(mm.group(2))): touched.add(pm)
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
if __name__ == '__main__':
    run('--write' in sys.argv)
