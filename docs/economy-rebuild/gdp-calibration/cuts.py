"""Phase 12b round 3 H (user 2026-11-28: H1): researched cuts of multi-level 1946 entries in countries far above their
GDP target that L3 and single-level removals cannot bring down (Libya, Eritrea, Somaliland).

Three commands, run in gdp-calibration/:

  python cuts.py datapack TAG [TAG ...]
      proposals/cuts_datapack_<TAG>.md from a model of the mod's finished history (tools/out/model_final.json, rebuilt
      first): population, workforce, jobs, ratio to target, and every entry (state, building, group, levels, jobs, value
      added a year). Names are the FINISHED history's (after every chain step), because cuts apply last.

  python cuts.py check TAG
      reads proposals/cuts_<TAG>.md (first table, header
      | state | building | levels now | levels after | reason | certainty | source |), checks every row names one of the
      tag's entries with that many levels, and prints the model's ratio before and after the cuts.

  python cuts.py apply HISTORY_DIR
      (chain step gdp_cuts) applies the proposals of the tags listed in cuts_approved.json ({"tags": [...]}): an entry is
      changed only if it is the tag's one create_building of that building in the state and holds `levels now`; levels
      after 0 removes the block. Anything else is printed and left.

Value added at base prices; staffing at workforce / jobs where jobs exceed the workforce (gdp.py), so cutting an
over-staffed economy lowers GDP only once its jobs fall towards its workforce.

Retail follows the cuts (`check --retail`; in `apply` when cuts_approved.json has "rescale_retail": true): step
urban_center gave each state as many building_retail levels as its 1946 buildings' urbanization (levels x group
urbanization / 100), before any cut, so in every state a tag's cuts touch, its retail is scaled by its urbanization
after / before (working-tree group values, retail itself and subsistence left out), rounded, at least 1 level.
"""
import collections, contextlib, io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FINAL = os.path.normpath(os.path.join(HERE, '..', 'tools', 'out', 'model_final.json'))
PROP = os.path.join(HERE, 'proposals')
APPROVED = os.path.join(HERE, 'cuts_approved.json')
HEADER = '| state | building | levels now | levels after | reason | certainty | source |'

def build_final_from(hist):
    env = dict(os.environ, MODEL_OUT=FINAL, HISTORY_DIR=hist)
    subprocess.run([sys.executable, 'model.py', MOD], cwd=HERE, env=env, check=True, capture_output=True)

def build_final():
    env = dict(os.environ, MODEL_OUT=FINAL); env.pop('HISTORY_DIR', None)
    subprocess.run([sys.executable, 'model.py', MOD], cwd=HERE, env=env, check=True, capture_output=True)

def planner():
    os.environ['GDP_MODEL'] = FINAL
    os.environ.setdefault('PLAN_CSV', os.path.join(HERE, '..', 'tools', 'out', 'plan_cuts.csv'))
    with contextlib.redirect_stdout(io.StringIO()):
        import plan_levels as PL
    import gdp as G
    return PL, G

def entries(G, tag):
    """{(state, building): [levels, jobs, value added a year]} summed over the tag's rows"""
    out = collections.defaultdict(lambda: [0.0, 0.0, 0.0, ''])
    for r in G.ROWS_BY_TAG.get(tag, []):
        e = out[(r['state'], r['b'])]
        e[0] += r['lv']; e[1] += sum(r['emp'].values()); e[3] = r['root']
        if not (r['root'] in G.NO_OUTPUT_GROUPS and not r['out']):
            e[2] += 52 * (sum(x * G.BASE[g] for g, x in r['out'].items()) - sum(x * G.BASE[g] for g, x in r['inp'].items()))
    return out

def group_urb():
    """{group: urbanization} with inheritance, from the working tree (tools/fit_urbanization.groups)"""
    sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
    import fit_urbanization
    urb, carrier, parent = fit_urbanization.groups(MOD)
    return lambda g: urb.get(carrier(g), 0.0) if carrier(g) else 0.0

def retail_rescale(G, tag, cuts):
    """{(state, 'building_retail'): new levels} for the states the cuts touch"""
    u = group_urb(); es = entries(G, tag); out = {}
    for st in {s for s, b in cuts}:
        key = (st, 'building_retail')
        if key not in es or key in cuts: continue
        before = after = 0.0
        for (s, b), (lv, j, v, g) in es.items():
            if s != st or b == 'building_retail': continue
            x = u(G.M['buildings'][b]['group']) if b in G.M['buildings'] else 0.0
            before += lv * x; after += cuts.get((s, b), lv) * x
        now = round(es[key][0])
        new = max(1, round(now * after / before)) if before > 0 else now
        if new < now: out[key] = new
    return out

def ratio(PL, G, tag, cuts=None):
    """model GDP / target with cuts {(state, building): levels after}"""
    wf = G.M['pops'][tag] * G.work_ratio(tag); va = jobs = 0.0
    for k, (lv, j, v, _) in entries(G, tag).items():
        f = (cuts[k] / lv) if cuts and k in cuts and lv else 1.0
        va += v * f; jobs += j * f
    s = min(1.0, wf / jobs) if jobs else 1.0
    return (va * s + PL.SUBS_VA * max(0.0, wf - jobs)) / (PL.target[tag] / PL.K), jobs, wf

def read_table(tag):
    p = os.path.join(PROP, f'cuts_{tag}.md')
    rows, on = [], False
    for line in open(p, encoding='utf-8-sig'):
        line = line.strip()
        if line.startswith(HEADER): on = True; continue
        if on:
            if not line.startswith('|'): break
            c = [x.strip() for x in line.strip('|').split('|')]
            if set(c[0]) <= set('-: '): continue
            rows.append((c[0], c[1].strip('`'), int(c[2]), int(c[3])))
    if not rows: raise SystemExit(f'{p}: no table with header {HEADER}')
    return rows

def datapack(tags):
    build_final(); PL, G = planner()
    for t in tags:
        r, jobs, wf = ratio(PL, G, t)
        es = entries(G, t)
        lines = [f'# Cut data pack: {t} (finished history, phase 12b round 3 H)', '',
                 f'- Population {G.M["pops"][t] / 1e6:.2f} M; workforce {wf / 1e3:,.0f}k; building jobs {jobs / 1e3:,.0f}k',
                 f'- Model GDP / target **{r:.2f}** (target {PL.target[t] / PL.K:,.0f} game money a year; subsistence value per worker {PL.SUBS_VA:,.0f})',
                 '- Value added is at base prices and full staffing; the model staffs every building at workforce / jobs while jobs exceed the workforce',
                 '- Names are those of the finished history (after the conversions), the names a cut proposal uses', '',
                 '| state | building | group | levels | jobs | value added a year |', '|---|---|---|---|---|---|']
        for (st, b), (lv, j, v, g) in sorted(es.items(), key=lambda kv: -kv[1][2]):
            lines.append(f'| {st} | `{b}` | {g} | {lv:.0f} | {j:,.0f} | {v:,.0f} |')
        open(os.path.join(PROP, f'cuts_datapack_{t}.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
        print(f'{t}: ratio {r:.2f}, {len(es)} entries, jobs {jobs:,.0f}, workforce {wf:,.0f}')

def check(tag, retail=False):
    build_final(); PL, G = planner()
    es = entries(G, tag); rows = read_table(tag); bad = []
    cuts = {}
    for st, b, now, after in rows:
        e = es.get((st, b))
        if not e: bad.append(f'{st} {b}: no such entry'); continue
        if round(e[0]) != now: bad.append(f'{st} {b}: entry has {e[0]:.0f} levels, the row says {now}')
        if not 0 <= after < now: bad.append(f'{st} {b}: levels after {after} must be 0..{now - 1}')
        cuts[(st, b)] = after
    if retail:
        rr = retail_rescale(G, tag, cuts)
        for (st, b), n in sorted(rr.items()): print(f'  retail {st}: {round(es[(st, b)][0])} -> {n}')
        cuts = {**cuts, **rr}
    r0 = ratio(PL, G, tag); r1 = ratio(PL, G, tag, cuts)
    print(f'{tag}: {len(rows)} rows, levels {sum(r[2] for r in rows)} -> {sum(r[3] for r in rows)}; '
          f'ratio {r0[0]:.2f} -> {r1[0]:.2f}; jobs {r0[1]:,.0f} -> {r1[1]:,.0f} (workforce {r0[2]:,.0f})')
    print('problems:', bad if bad else 'none')

def apply(hist):
    sys.path.insert(0, HERE)
    from histlib import read, write, region_block, blocks, building_of, line_start
    cfg = json.load(open(APPROVED, encoding='utf-8')) if os.path.exists(APPROVED) else {}
    tags = cfg.get('tags', [])
    if not tags: print('no approved cuts: nothing to do'); return
    if cfg.get('rescale_retail'):   # from the model of the history before the cuts (the chain's final model of step gdp_levels
        build_final_from(hist)       # is older): this history, rebuilt here
        PL, G = planner()
    files = {f: read(os.path.join(hist, f)) for f in sorted(os.listdir(hist)) if f.endswith('.txt')}
    done, refused, before, after_total = 0, [], 0, 0
    for tag in tags:
        rows = read_table(tag)
        if cfg.get('rescale_retail'):
            es = entries(G, tag)
            rr = retail_rescale(G, tag, {(st, b): after for st, b, now, after in rows})
            rows += [(st, b, round(es[(st, b)][0]), n) for (st, b), n in sorted(rr.items())]
        for st, b, now, after in rows:
            hit = False
            for f, (t, bom) in files.items():
                rb = region_block(t, st, tag)
                if not rb: continue
                cbs = [cb for cb in blocks(t, r'\bcreate_building', rb[1], rb[2]) if building_of(t, cb) == b]
                if not cbs: continue
                hit = True
                body = t[cbs[0][1]:cbs[0][2]]
                lvs = list(re.finditer(r'\blevels?\s*=\s*(\d+)', body))
                if len(cbs) != 1 or len(lvs) != 1 or int(lvs[0].group(1)) != now:
                    refused.append(f'{tag} {st} {b}: {len(cbs)} entries, {[int(m.group(1)) for m in lvs]} levels'); break
                cb = cbs[0]
                if after == 0:
                    s = line_start(t, cb[0]); e = t.index('\n', cb[2]) + 1
                    t = t[:s] + t[e:]
                else:
                    a = cb[1] + lvs[0].start(1); t = t[:a] + str(after) + t[a + len(lvs[0].group(1)):]
                files[f] = (t, bom); done += 1; before += now; after_total += after; break
            if not hit: refused.append(f'{tag} {st} {b}: not found')
    for f, (t, bom) in files.items(): write(os.path.join(hist, f), t, bom)
    print(f'tags {",".join(tags)}: {done} entries cut, levels {before} -> {after_total}; refused: {refused if refused else "none"}')

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'datapack': datapack(sys.argv[2:])
    elif cmd == 'check': check(sys.argv[2], '--retail' in sys.argv)
    elif cmd == 'apply': apply(sys.argv[2])
    else: raise SystemExit(__doc__)
