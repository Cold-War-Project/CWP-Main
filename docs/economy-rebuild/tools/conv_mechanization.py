"""Chain step mechanization (phase 12 L2 by production methods; designs/phase12_L2_pm.md section 3).

A country's 1946 entries of the mechanization buildings (gen_mechanization.py) start on Labor-Saving Mechanization
when, by rule: its labour reserve is used up (subsistence workers below RESERVE of its workforce, in a model of the
chain's working history at this point) and its buildings offer more jobs than it has workers (so the workers the
method frees have jobs to go to: without this Austria and Syria lost output in the model, 2026-11-29), its game GDP was below RATIO of target in the calibration run
(tools/data/calibration/l2_game_ratio_run2.json, normalised to the median country), and it has the method's
technology in 1946 (the working tree's country histories, as the additions' check). The method is added to the entry's
activate_production_methods; nothing else changes. Runs before gdp_levels; the tags it mechanizes are written to
tools/out/mech_tags.json, and gdp_levels does not scale them up. Prints totals.
"""
import json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
DATA = os.path.join(HERE, 'data', 'calibration', 'l2_game_ratio_run2.json')
TAGS_OUT = os.path.join(HERE, 'out', 'mech_tags.json')
RESERVE = 0.05   # [default] the AI's own test is "no unemployed or peasants"; 5% of the workforce in the model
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
    tags = []
    for t, pop in G.M['pops'].items():
        wf = pop * G.work_ratio(t)
        jobs = sum(sum(q['emp'].values()) for q in G.ROWS_BY_TAG.get(t, []))
        if wf > 0 and max(0.0, wf - jobs) / wf < RESERVE and jobs > wf and t in ratio and ratio[t] < RATIO:
            tags.append((t, ratio[t], max(0.0, wf - jobs) / wf))
    meth = methods(mod)
    import conv_agri
    techs = conv_agri.techs_by_tag(mod, worktree=True)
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
    print(f'  rule: reserve below {RESERVE:.0%} of the workforce, more jobs than workers, and game GDP below {RATIO} of target (run 2, year 1): '
          f'{len(tags)} countries: ' + ', '.join(f'{t} {r:.2f}' for t, r, _ in sorted(tags, key=lambda x: x[1])))
    print(f'  Labor-Saving Mechanization set on {entries} entries, {levels} levels '
          f'({", ".join(f"{t} {n}" for t, n in sorted(per.items(), key=lambda kv: -kv[1]))}); {notech} entries skipped (owner lacks the technology)')
