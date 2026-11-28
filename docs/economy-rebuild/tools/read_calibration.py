"""Read an observer run's debug logs into calibration tables (phase 12c; designs/calibration_instrument.md).

  python read_calibration.py OUT_DIR SOURCE [SOURCE ...]

A SOURCE is a debug log file, or a folder holding a copy of the game's logs folder (its debug.5.log ... debug.1.log,
debug.log are read oldest first). debug.log rotates at 512 KB and only five copies are kept, so a long run is collected
as several copies of the logs folder taken during the run (TESTING step 16): give them oldest first. Copies may overlap;
lines read twice are kept once. Writes to OUT_DIR:
  cal_country.csv, cal_goods.csv, cal_state.csv, cal_world.csv, cal_mark.csv   one row per CWP_CAL line (snap, date,
      key, then the fields), sorted by snapshot
  raw_<TAG>_<N>.txt   the other passes' lines as they are, for their tools, split by the snapshot N they follow
      (raw_CWP_URB_1.txt is the start measurement; give fit_*.py one snapshot at a time). Lines that follow no snapshot
      line in their source go to raw_<TAG>_unknown.txt
      CWP_URB, CWP_SVC (fit_urbanization.py, fit_services.py), CWP_AGRI, CWP_AGRI_MEGA, CWP_AGRI_UPKEEP, CWP_AGRI_ORG,
      CWP_AGRI_CLIMATE, CWP_P10_FUND, CWP_INFORMAL, CWP_LICENCE
  v52_gdp.csv   the start snapshot's GDP (snapshot 1) against the GDP model's (gdp-calibration/model.py on the mod's
      current history, at base prices): V52, and the construction-sector question
  summary.txt   what was found, which snapshots are present or missing, and the V52 verdict
"""
import csv, collections, math, os, statistics, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GDPDIR = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
RAW = ['CWP_URB', 'CWP_SVC', 'CWP_AGRI', 'CWP_AGRI_MEGA', 'CWP_AGRI_UPKEEP', 'CWP_AGRI_UPKEEP_PROJECT', 'CWP_AGRI_ORG',
       'CWP_AGRI_CLIMATE', 'CWP_P10_FUND', 'CWP_INFORMAL', 'CWP_LICENCE']
LOG_ORDER = ['debug.5.log', 'debug.4.log', 'debug.3.log', 'debug.2.log', 'debug.1.log', 'debug.log']

def payload(line, tag):
    i = line.find(tag + ';')
    return line[i:].rstrip('\r\n') if i >= 0 else None

def sources(args):
    """[[files of one source], ...]"""
    out = []
    for a in args:
        if os.path.isdir(a):
            fs = [os.path.join(a, f) for f in LOG_ORDER if os.path.exists(os.path.join(a, f))]
            if not fs: sys.exit(f'{a}: no debug logs in this folder')
            out.append(fs)
        else:
            out.append([a])
    return out

def read(srcs):
    rows = collections.defaultdict(dict); raw = collections.defaultdict(list); seen = set(); bad = 0
    for files in srcs:
        cur = None   # the snapshot the lines follow; unknown until this source shows a snapshot line
        for p in files:
            for line in open(p, encoding='utf-8', errors='replace'):
                if 'CWP_CAL;' in line:
                    parts = payload(line, 'CWP_CAL').split(';')
                    if len(parts) < 5:
                        bad += 1; continue
                    kind, snap, date = parts[1], parts[2], parts[3]
                    try: n = int(float(snap or 0))
                    except ValueError: bad += 1; continue
                    if kind == 'MARK':
                        if parts[4] == 'snapshot': cur = n
                        rows['mark'][(n, date, parts[4])] = {'snap': n, 'date': date, 'what': ';'.join(parts[4:])}
                        continue
                    pos = [x for x in parts[4:] if '=' not in x]
                    d = {'snap': n, 'date': date}
                    if kind == 'COUNTRY': d['tag'] = pos[0] if pos else ''
                    elif kind == 'GOODS': d['good'] = pos[0] if pos else ''
                    elif kind in ('STATE', 'FAMINE'): d['state'], d['owner'] = (pos + ['', ''])[:2]   # FAMINE: every state at stage 3 (Q13)
                    for x in parts[4:]:
                        if '=' in x:
                            k, v = x.split('=', 1); d[k] = v
                    key = (n, d.get('tag') or d.get('good') or (d.get('state'), d.get('owner')) or '')
                    rows[kind.lower()].setdefault(key, d)   # a line read twice (overlapping copies) is kept once
                    continue
                for t in RAW:
                    pl = payload(line, t)
                    if pl and pl.split(';', 1)[0] == t:
                        if pl not in seen:
                            seen.add(pl); raw[(t, 'unknown' if cur is None else cur)].append(pl)
                        break
    return {k: sorted(v.values(), key=lambda r: r['snap']) for k, v in rows.items()}, raw, bad

def v52(first, out, summary):
    model = os.path.join(HERE, 'out', 'model_read_calibration.json')
    os.makedirs(os.path.dirname(model), exist_ok=True)
    env = dict(os.environ, MODEL_OUT=model); env.pop('HISTORY_DIR', None)
    subprocess.run([sys.executable, 'model.py', MOD], cwd=GDPDIR, env=env, check=True, capture_output=True)
    os.environ['GDP_MODEL'] = model
    sys.path.insert(0, GDPDIR)
    import gdp
    res = []
    for r in first:
        t = r['tag']
        if t not in gdp.M['pops']: continue
        sec, jobs, sw, pop = gdp.country([t]); g, by = gdp.gdp(sec, gdp.BASE)
        # the construction sector's value added, scaled by the same staffing factor gdp.country applies
        wf = gdp.M['pops'].get(t, 0) * gdp.work_ratio(t)
        f = min(1.0, wf / jobs) if jobs else 1.0
        cons = f * sum(52 * (sum(x * gdp.BASE[k] for k, x in q['out'].items()) - sum(x * gdp.BASE[k] for k, x in q['inp'].items()))
                       for q in gdp.M['rows'] if q['tag'] == t and q['b'] == 'building_construction_sector')
        game = float(r.get('gdp') or 0)
        res.append(dict(tag=t, pop=round(pop), game_gdp=round(game), model_gdp=round(g), model_without_construction=round(g - cons),
                        ratio=round(game / g, 3) if g > 0 else '', ratio_without_construction=round(game / (g - cons), 3) if g - cons > 0 else ''))
    if not res:
        summary.append('V52: no logged country is in the GDP model'); return
    res.sort(key=lambda x: -x['pop'])
    with open(os.path.join(out, 'v52_gdp.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
    def spread(key):
        v = [math.log(x[key]) for x in res if isinstance(x[key], float) and x[key] > 0 and x['pop'] > 1e6]
        if not v: return 0, 0
        m = statistics.median(v)
        return math.exp(m), sum(1 for x in v if abs(x - m) < math.log(1.2)) / len(v)
    m1, w1 = spread('ratio'); m2, w2 = spread('ratio_without_construction')
    summary.append(f'V52 (snapshot 1, {first[0]["date"]}; countries above 1 M people): game/model median {m1:.3f}, {w1:.0%} within 20% '
                   f'of the median; counting construction as 0: median {m2:.3f}, {w2:.0%} within 20%. The model is sound if one '
                   f'of the two is tight; the tighter one says how the game counts the construction sector. The game GDP is a '
                   f'month into the game, at market prices; the model is at base prices (cal_goods.csv snapshot 1 shows the drift)')
    for t in ('USA', 'GBR', 'HND', 'MEX', 'BRZ', 'RUS', 'JAP'):
        x = next((x for x in res if x['tag'] == t), None)
        if x: summary.append(f'  {t}: game {x["game_gdp"]:,} model {x["model_gdp"]:,} ratio {x["ratio"]}')

def main(out, args):
    os.makedirs(out, exist_ok=True)
    rows, raw, bad = read(sources(args))
    for kind, rs in rows.items():
        keys = list(dict.fromkeys(k for r in rs for k in r))
        with open(os.path.join(out, f'cal_{kind}.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rs)
    per = collections.Counter()
    for (t, n), ls in raw.items():
        open(os.path.join(out, f'raw_{t}_{n}.txt'), 'w', encoding='utf-8').write('\n'.join(ls) + '\n')
        per[t] += len(ls)
    summary = [f'sources: {len(args)}; lines: ' + ', '.join(f'{k} {len(v)}' for k, v in sorted(rows.items()))
               + '; ' + ', '.join(f'{t} {v}' for t, v in sorted(per.items())) + (f'; unreadable CWP_CAL lines {bad}' if bad else '')]
    snaps = sorted({(r['snap'], r['date']) for r in rows.get('country', [])})
    nums = [n for n, _ in snaps]
    missing = sorted(set(range(1, max(nums) + 1)) - set(nums)) if nums else []
    summary.append(f'COUNTRY snapshots: {len(snaps)} ({snaps[0][1] if snaps else "-"} to {snaps[-1][1] if snaps else "-"})'
                   + (f'; missing (rotated out of the logs): {", ".join(map(str, missing))}' if missing else ''))
    unknown = sum(len(v) for (t, n), v in raw.items() if n == 'unknown')
    if unknown:
        summary.append(f'{unknown} other-pass lines follow no snapshot line in their source (raw_*_unknown.txt)')
    first = [r for r in rows.get('country', []) if r['snap'] == 1]
    if first:
        v52(first, out, summary)
    else:
        summary.append('V52: the start snapshot (1) is not in these logs: it rotated out. Collect it from a run stopped in '
                       'spring 1946 (TESTING step 16)')
    open(os.path.join(out, 'summary.txt'), 'w', encoding='utf-8').write('\n'.join(summary) + '\n')
    print('\n'.join(summary))

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
