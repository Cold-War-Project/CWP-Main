"""Chain step construction (phase 12b round 3 A, user 2026-11-28: "apply the rule at 3%").

building_construction_sector buys goods and makes none, and some 1946 histories hold far more of it than the economy
carries (round 3 A, before the additions: Ecuador's inputs were 170% of the rest of its value added, Argentina's 26%;
the world 2.8%). This step cuts a
country's 1946 construction levels so their inputs are at most SHARE of its other value added, never raises them, and
keeps at least one level per country.

Runs twice: before gdp_levels (step construction), so L3 plans with the cut in its model, and again after it (step
construction_after), because L3 cuts the other value added of countries it scales down (Mexico, Turkey, South Africa)
and does not scale construction, so their share rose above the rule again (review 2026-11-28: Mexico 6.6%). The second
pass only cuts further; L3 is not replanned after it. Each pass runs gdp-calibration/model.py on the chain's working
history (its own model, tools/out/model_construction[_after].json); value added at base prices and full staffing, as
designs/phase12b_round3.md A. The one-level minimum leaves tiny economies above the share (Maldives, Somalia, Abu Dhabi):
the rule as approved.
"Other value added" is the sum over every building row other than construction of output minus input (government and
military inputs included, subsistence not). Levels are shared over the country's construction entries by largest
remainder in proportion to their levels; an entry that gets none is removed (every 1946 construction entry has one
ownership, checked 2026-11-28: 248 entries). Prints totals before and after and every country changed.
"""
import json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
SHARE = 0.03   # user 2026-11-28 (round 3 A); the world's 1946 share is 2.8%
B = 'building_construction_sector'

RS = re.compile(r'region_state:([A-Z0-9_]+)\s*=\s*\{')
CB = re.compile(r'\bcreate_building\s*=\s*\{')
BLD = re.compile(r'\bbuilding\s*=\s*"?(building_\w+)"?')
LV = re.compile(r'\b(levels?)(\s*=\s*)(\d+)')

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

def plan(model):
    """{tag: (levels now, levels allowed, input share now)}"""
    M = json.load(open(model))
    base = {g: v['cost'] for g, v in M['goods'].items()}
    lv, cin, va = defaultdict(float), defaultdict(float), defaultdict(float)
    for r in M['rows']:
        inp = sum(x * base[g] for g, x in r['inp'].items())
        if r['b'] == B:
            lv[r['tag']] += r['lv']; cin[r['tag']] += inp
        else:
            va[r['tag']] += sum(x * base[g] for g, x in r['out'].items()) - inp
    out = {}
    for t, L in lv.items():
        if L <= 0: continue
        per = cin[t] / L
        allowed = int(SHARE * va[t] / per) if per > 0 and va[t] > 0 else 0
        out[t] = (int(L), max(1, min(int(L), allowed)), cin[t] / va[t] if va[t] > 0 else float('inf'))
    return out

def share_out(n, sizes):
    """n levels over entries of the given sizes, largest remainder"""
    tot = sum(sizes)
    raw = [n * s / tot for s in sizes]
    got = [int(x) for x in raw]
    for i in sorted(range(len(sizes)), key=lambda i: -(raw[i] - got[i]))[:n - sum(got)]:
        got[i] += 1
    return got

def run_after(work, mod):
    run(work, mod, 'model_construction_after.json')

def run(work, mod, model_name='model_construction.json'):
    hist = os.path.join(work, 'common', 'history', 'buildings')
    model = os.path.join(HERE, 'out', model_name)
    env = dict(os.environ, HISTORY_DIR=hist, MODEL_OUT=model, GDP_MODEL=model)
    r = subprocess.run([sys.executable, 'model.py', os.path.abspath(mod)], cwd=GDP, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout); print(r.stderr); raise SystemExit('construction: model.py failed')
    p = plan(model)
    cut = {t: v for t, v in p.items() if v[1] < v[0]}
    # the entries, file by file
    files, entries = {}, defaultdict(list)   # entries[tag] = [(file, cb start, cb end, level span, levels)]
    for fn in sorted(os.listdir(hist)):
        if not fn.endswith('.txt'): continue
        raw = open(os.path.join(hist, fn), 'rb').read()
        bom = raw[:3] == b'\xef\xbb\xbf'
        t = (raw[3:] if bom else raw).decode('utf-8')
        files[fn] = (t, bom)
        for rm in RS.finditer(t):
            tag = rm.group(1)
            if tag not in cut: continue
            o = rm.end() - 1; c = match_brace(t, o); pos = o
            while True:
                cm = CB.search(t, pos, c)
                if not cm: break
                co = cm.end() - 1; cc = match_brace(t, co); pos = cc
                body = t[co:cc]
                bm = BLD.search(body)
                if not bm or bm.group(1) != B: continue
                lvs = list(LV.finditer(body))
                if len(lvs) != 1:
                    raise SystemExit(f'construction: {fn} {tag} has a construction entry with {len(lvs)} ownerships')
                entries[tag].append((fn, cm.start(), cc, (co + lvs[0].start(3), co + lvs[0].end(3)), int(lvs[0].group(3))))
    edits = defaultdict(list)   # file -> (start, end, replacement)
    before = after = removed = 0
    for tag, (L, n, sh) in sorted(cut.items(), key=lambda kv: -kv[1][0]):
        es = entries[tag]
        if sum(e[4] for e in es) != L:
            raise SystemExit(f'construction: {tag} model has {L} levels, the history {sum(e[4] for e in es)}')
        new = share_out(n, [e[4] for e in es])
        for (fn, s, cc, (a, b), old), k in zip(es, new):
            t = files[fn][0]
            if k:
                if k != old: edits[fn].append((a, b, str(k)))
            else:   # the whole create_building line block
                ls = t.rfind('\n', 0, s) + 1; le = t.index('\n', cc) + 1
                edits[fn].append((ls, le, '')); removed += 1
        before += L; after += n
        print(f'  {tag}: {L} -> {n} levels (inputs {sh:.1%} of other value added)')
    for fn, ed in edits.items():
        t, bom = files[fn]
        for a, b, s in sorted(ed, reverse=True): t = t[:a] + s + t[b:]
        open(os.path.join(hist, fn), 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
    allv = sum(v[0] for v in p.values())
    print(f'  rule: inputs at most {SHARE:.0%} of other value added; {len(cut)} of {len(p)} countries cut, '
          f'construction levels {allv} -> {allv - before + after} ({before - after} removed), {removed} entries removed')
