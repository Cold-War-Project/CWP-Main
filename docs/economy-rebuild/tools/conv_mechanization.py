"""Chain step mechanization (phase 12 L2 by production methods; designs/phase12_L2_pm.md section 3).

A country's 1946 entries of the mechanization buildings (gen_mechanization.py) start on Labor-Saving Mechanization
when, by rule: its buildings offer more jobs than it has workers (in a model of the chain's working history at this
point; in the model that also means no subsistence workers, the AI's own "no labour available" test), its game GDP was
below RATIO of target in the calibration run (tools/data/calibration/l2_game_ratio_run2.json, normalised to the median
country), mechanizing it raises its modelled GDP at the planner's prices (review 2026-11-29: Austria qualified on the
first two and lost output), and it has the method's technology in 1946 (the working tree's country histories, as the
additions' check). The method is added to the entry's
activate_production_methods; nothing else changes. Runs before gdp_levels; the tags it mechanizes are written to
tools/out/mech_tags.json, and gdp_levels does not scale them up. Prints totals.
"""
import json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
DATA = os.path.join(HERE, 'data', 'calibration', 'l2_game_ratio_run2.json')
TAGS_OUT = os.path.join(HERE, 'out', 'mech_tags.json')
RATIO = 0.9      # [default] game GDP below this share of target (normalised) in the calibration run
PM_FILE = 'common/production_methods/cwp_econ_mech_pms.txt'

RS = re.compile(r'region_state:([A-Z0-9_]+)\s*=\s*\{')
CB = re.compile(r'\bcreate_building\s*=\s*\{')
BLD = re.compile(r'\bbuilding\s*=\s*"?(building_\w+)"?')
APM = re.compile(r'activate_production_methods\s*=\s*\{')

def match_brace(t, i):
    depth = 0; n = len(t)
    while i < n:
        c = t[i]
        if c == '#':
            j = t.find('\n', i); i = n if j < 0 else j; continue
        if c == '"':
            i = t.index('"', i + 1) + 1; continue
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return i
        i += 1
    raise ValueError('unbalanced')

def methods(mod):
    """{building: (pm, [technologies])} from the generated file"""
    t = open(os.path.join(mod, PM_FILE), encoding='utf-8-sig').read()
    out = {}
    for m in re.finditer(r'(?m)^pm_cwp_econ_mech_(\w+) = \{', t):
        nxt = re.search(r'(?m)^\S', t[m.end():]); body = t[m.end():m.end() + (nxt.start() if nxt else len(t))]
        u = re.search(r'unlocking_technologies = \{([^}]*)\}', body)
        out['building_' + m.group(1)] = ('pm_cwp_econ_mech_' + m.group(1), u.group(1).split() if u else [])
    return out

def run(work, mod):
    hist = os.path.join(work, 'common', 'history', 'buildings')
    model = os.path.join(HERE, 'out', 'model_mechanization.json')
    env = dict(os.environ, HISTORY_DIR=hist, MODEL_OUT=model, GDP_MODEL=model)
    r = subprocess.run([sys.executable, 'model.py', os.path.abspath(mod)], cwd=GDP, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout); print(r.stderr); raise SystemExit('mechanization: model.py failed')
    sys.path.insert(0, GDP)
    os.environ['GDP_MODEL'] = model
    import importlib, gdp as G
    importlib.reload(G)
    ratio = json.load(open(DATA, encoding='utf-8'))['ratio']
    meth = methods(mod)
    import conv_agri
    techs = conv_agri.techs_by_tag(mod, worktree=True)
    # the planner's prices (the run's markets, their median elsewhere: conv_gdp_levels.PRICES)
    import conv_gdp_levels
    P = json.load(open(conv_gdp_levels.PRICES, encoding='utf-8'))
    world = {g: P['world'].get(g, c) for g, c in G.BASE.items()}
    def price(tag): return {g: P['markets'].get(tag, {}).get(g, world[g]) for g in G.BASE}
    pm_of = {pm: b for b, (pm, _) in meth.items()}
    def gdp(tag, mech):
        """modelled GDP a week, with the method on every eligible entry when mech"""
        p = price(tag); wf = G.M['pops'][tag] * G.work_ratio(tag); va = jobs = 0.0
        for q in G.ROWS_BY_TAG.get(tag, []):
            emp = dict(q['emp']); inp = dict(q['inp'])
            if mech and q['b'] in meth and set(meth[q['b']][1]) <= techs.get(tag, set()) and meth[q['b']][0] not in q['pms']:
                d = G.M['pms'][meth[q['b']][0]]
                for k, x in d['emp'].items(): emp[k] = max(0.0, emp.get(k, 0) + x * q['lv'])
                for g, x in d['inp'].items(): inp[g] = inp.get(g, 0) + x * q['lv']
            jobs += sum(emp.values())
            if not (q['root'] in G.NO_OUTPUT_GROUPS and not q['out']):
                va += sum(x * p[g] for g, x in q['out'].items()) - sum(x * p[g] for g, x in inp.items())
        f = min(1.0, wf / jobs) if jobs else 1.0
        return va * f + sum(x * p[g] for g, x in G.SUBS.items()) * max(0.0, wf - jobs)
    tags, losers = [], []
    for t, pop in G.M['pops'].items():
        wf = pop * G.work_ratio(t)
        jobs = sum(sum(q['emp'].values()) for q in G.ROWS_BY_TAG.get(t, []))
        if not (wf > 0 and jobs > wf and t in ratio and ratio[t] < RATIO): continue
        g0, g1 = gdp(t, False), gdp(t, True)
        (tags if g1 > g0 else losers).append((t, ratio[t], g1 / g0 if g0 > 0 else 1.0))
    qual = {t for t, _, _ in tags}
    entries = levels = notech = 0
    per = defaultdict(int)
    for fn in sorted(os.listdir(hist)):
        if not fn.endswith('.txt'): continue
        p = os.path.join(hist, fn)
        raw = open(p, 'rb').read(); bom = raw[:3] == b'\xef\xbb\xbf'
        t = (raw[3:] if bom else raw).decode('utf-8')
        edits = []
        for rm in RS.finditer(t):
            tag = rm.group(1)
            if tag not in qual: continue
            o = rm.end() - 1; c = match_brace(t, o); pos = o
            while True:
                cm = CB.search(t, pos, c)
                if not cm: break
                co = cm.end() - 1; cc = match_brace(t, co); pos = cc
                body = t[co:cc]
                bm = BLD.search(body)
                if not bm or bm.group(1) not in meth: continue
                pm, need = meth[bm.group(1)]
                if pm in body: continue
                if not set(need) <= techs.get(tag, set()):
                    notech += 1; continue
                lv = sum(int(x) for x in re.findall(r'\blevels?\s*=\s*(\d+)', body))
                am = APM.search(body)
                if am:
                    a = co + am.end()
                    edits.append((a, a, f' "{pm}"'))
                else:   # no method list: one after the building line
                    ls = t.index('\n', co + bm.end()) + 1
                    indent = re.match(r'\s*', t[ls:]).group(0)
                    edits.append((ls, ls, f'{indent}activate_production_methods={{ "{pm}" }}\n'))
                entries += 1; levels += lv; per[tag] += lv
        if edits:
            for a, b, s in sorted(edits, reverse=True): t = t[:a] + s + t[b:]
            open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
    json.dump(sorted(per), open(TAGS_OUT, 'w'))
    print(f'  rule: more jobs than workers, game GDP below {RATIO} of target (run 2, year 1), and a modelled gain: '
          f'{len(tags)} countries: ' + ', '.join(f'{t} {r:.2f} (x{x:.3f})' for t, r, x in sorted(tags, key=lambda x: x[1])))
    if losers: print('  left out, mechanizing lowers their modelled GDP: ' + ', '.join(f'{t} {r:.2f} (x{x:.3f})' for t, r, x in losers))
    print(f'  Labor-Saving Mechanization set on {entries} entries, {levels} levels '
          f'({", ".join(f"{t} {n}" for t, n in sorted(per.items(), key=lambda kv: -kv[1]))}); {notech} entries skipped (owner lacks the technology)')
