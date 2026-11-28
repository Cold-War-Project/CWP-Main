"""Phase 12 (user 2026-11-28, Q11 option a): goods prices from an observer run, for the GDP planner.

Reads cal_goods.csv (read_calibration.py output) and writes a price file for gdp-calibration/plan_levels.py
(environment PLAN_PRICES): {"source": ..., "snap": N, "date": ..., "markets": {TAG: {good: price}}, "world": {good: price}}.
A price is base x (1 + the logged premium); the logged premium is a ladder from -0.75 (the engine's floor) upward in
steps (designs/calibration_instrument.md, "Prices"). "markets" holds the four capitals the instrument logs (USA, GBR,
HND, RUS); "world" is the median of the four per good, used for every other country [default].

Usage: python extract_prices.py CAL_GOODS_CSV SNAP OUT_JSON --source "<what run>"
"""
import argparse, csv, json, statistics

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('goods'); ap.add_argument('snap', type=int); ap.add_argument('out'); ap.add_argument('--source', required=True)
    a = ap.parse_args()
    markets, world, date = {}, {}, None
    for r in csv.DictReader(open(a.goods, encoding='utf-8')):
        if int(r['snap']) != a.snap: continue
        date = r['date']; base = float(r['base']); ps = []
        for k, v in r.items():
            if k.startswith('price_') and v not in ('', None) and float(v) > -1:   # -1: that capital was not found
                p = round(base * (1 + float(v)), 4)
                markets.setdefault(k[6:], {})[r['good']] = p; ps.append(p)
        world[r['good']] = round(statistics.median(ps), 4) if ps else base
    if not world: raise SystemExit(f'no goods rows for snapshot {a.snap}')
    json.dump({'source': a.source, 'snap': a.snap, 'date': date, 'markets': markets, 'world': world},
              open(a.out, 'w', encoding='utf-8', newline='\n'), indent=1, sort_keys=True)
    print(f'{len(world)} goods, markets {sorted(markets)}, snapshot {a.snap} ({date}) -> {a.out}')

if __name__ == '__main__':
    main()
