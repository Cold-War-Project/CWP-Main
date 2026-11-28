"""Read an observer run's debug logs into calibration tables (phase 12c; designs/calibration_instrument.md).

  python read_calibration.py OUT_DIR LOG [LOG ...]

Give the logs oldest first (debug.5.log ... debug.1.log, debug.log: the game rotates them by size). Writes to OUT_DIR:
  cal_country.csv, cal_goods.csv, cal_state.csv, cal_world.csv   one row per CWP_CAL line (date, key, then the fields)
  raw_<TAG>_<N>.txt                                              the other passes' lines as they are, for their tools, split
      by the snapshot N they follow (raw_CWP_URB_1.txt is the start measurement; give fit_*.py one snapshot at a time):
      CWP_URB, CWP_SVC (fit_urbanization.py, fit_services.py), CWP_AGRI, CWP_AGRI_MEGA, CWP_AGRI_UPKEEP,
      CWP_P10_FUND, CWP_INFORMAL, CWP_LICENCE
  v52_gdp.csv                                                    the first COUNTRY snapshot's GDP against the GDP model's
      (gdp-calibration/model.py on the mod's current history, at base prices): V52, and the construction-sector question
  summary.txt                                                    what was found, the years covered, and the V52 verdict
"""
import csv, collections, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GDPDIR = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
RAW = ['CWP_URB', 'CWP_SVC', 'CWP_AGRI', 'CWP_AGRI_MEGA', 'CWP_AGRI_UPKEEP', 'CWP_AGRI_UPKEEP_PROJECT', 'CWP_P10_FUND', 'CWP_INFORMAL', 'CWP_LICENCE']

def payload(line, tag):
    i = line.find(tag + ';')
    return line[i:].rstrip('\r\n') if i >= 0 else None

def main(out, logs):
    os.makedirs(out, exist_ok=True)
    rows = collections.defaultdict(list); raw = collections.defaultdict(list); cur = 0
    for p in logs:
        for line in open(p, encoding='utf-8', errors='replace'):
            if 'CWP_CAL;' in line:
                parts = payload(line, 'CWP_CAL').split(';')
                kind, snap, date = parts[1], parts[2], parts[3]
                if kind == 'MARK':
                    rows['mark'].append({'snap': snap, 'date': date, 'what': ';'.join(parts[4:])})
                    if parts[4:5] == ['snapshot']: cur = int(float(snap or 0))
                    continue
                d = {'snap': int(float(snap or 0)), 'date': date}
                pos = [x for x in parts[4:] if '=' not in x]
                if kind == 'COUNTRY': d['tag'] = pos[0]
                elif kind == 'GOODS': d['good'] = pos[0]
                elif kind == 'STATE': d['state'], d['owner'] = pos[0], (pos[1] if len(pos) > 1 else '')
                for x in parts[4:]:
                    if '=' in x:
                        k, v = x.split('=', 1); d[k] = v
                rows[kind.lower()].append(d)
                continue
            for t in RAW:
                pl = payload(line, t)
                if pl and pl.split(';', 1)[0] == t:
                    raw[(t, cur)].append(pl); break
    for kind, rs in rows.items():
        keys = list(dict.fromkeys(k for r in rs for k in r))
        with open(os.path.join(out, f'cal_{kind}.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rs)
    per = collections.Counter()
    for (t, n), ls in raw.items():
        open(os.path.join(out, f'raw_{t}_{n}.txt'), 'w', encoding='utf-8').write('\n'.join(ls) + '\n')
        per[t] += len(ls)
    summary = [f'logs: {len(logs)}; lines: ' + ', '.join(f'{k} {len(v)}' for k, v in sorted(rows.items())) + '; ' + ', '.join(f'{t} {v}' for t, v in sorted(per.items()))]
    snaps = sorted({(r['snap'], r['date']) for r in rows.get('country', [])})
    summary.append(f'COUNTRY snapshots: {len(snaps)} ({snaps[0][1] if snaps else "-"} to {snaps[-1][1] if snaps else "-"})')
    # V52: the first snapshot against the model
    first = [r for r in rows.get('country', []) if snaps and r['snap'] == snaps[0][0]]
    if first:
        model = os.path.join(HERE, 'out', 'model_read_calibration.json')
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
            cons = sum(52 * (sum(x * gdp.BASE[k] for k, x in q['out'].items()) - sum(x * gdp.BASE[k] for k, x in q['inp'].items()))
                       for q in gdp.M['rows'] if q['tag'] == t and q['b'] == 'building_construction_sector')
            game = float(r.get('gdp') or 0)
            res.append(dict(tag=t, pop=round(pop), game_gdp=round(game), model_gdp=round(g), model_without_construction=round(g - cons),
                            ratio=round(game / g, 3) if g > 0 else '', ratio_without_construction=round(game / (g - cons), 3) if g - cons > 0 else ''))
        res.sort(key=lambda x: -x['pop'])
        with open(os.path.join(out, 'v52_gdp.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
        import math, statistics
        def spread(key):
            v = [math.log(x[key]) for x in res if isinstance(x[key], float) and x[key] > 0 and x['pop'] > 1e6]
            return (math.exp(statistics.median(v)), sum(1 for x in v if abs(x - statistics.median(v)) < math.log(1.2)) / len(v)) if v else (0, 0)
        m1, w1 = spread('ratio'); m2, w2 = spread('ratio_without_construction')
        summary.append(f'V52 (countries above 1 M people): game/model median {m1:.3f}, {w1:.0%} within 20% of the median; '
                       f'counting construction as 0: median {m2:.3f}, {w2:.0%} within 20%. The model is sound if one of the two is tight; '
                       f'the tighter one says how the game counts the construction sector')
        for t in ('USA', 'GBR', 'HND', 'MEX', 'BRZ', 'RUS', 'JAP'):
            x = next((x for x in res if x['tag'] == t), None)
            if x: summary.append(f'  {t}: game {x["game_gdp"]:,} model {x["model_gdp"]:,} ratio {x["ratio"]}')
    open(os.path.join(out, 'summary.txt'), 'w', encoding='utf-8').write('\n'.join(summary) + '\n')
    print('\n'.join(summary))

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
