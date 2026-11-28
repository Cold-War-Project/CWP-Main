"""Chain step gdp_removals (phase 12b round 3 B, user 2026-11-28: "approve the list for all countries").

Removes the approved single-entry 1946 buildings of the countries still too rich after L3 at its 0.2 floor
(gdp-calibration/removals_approved_cwp2.csv, a copy of propose_removals.py's removals_proposed_cwp2.csv: 294 rows in
16 countries; farms, plantations, mines, logging, fishing and oil never listed). Runs LAST, after gdp_levels. The list
was made on the history before round 3 A and F (construction cut, nine additions), so its ratios ("until 1.2") no longer
describe the outcome; an entry is removed only if it is the country's one entry of that building in the state and holds
the levels the row names, or, since Q11 moved L3's levels after the approval, any number of levels (--any-levels:
the approval is for the entry, the rows whose size differs are printed; gdp-calibration/apply_removals.py).
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
CSV = os.path.join(GDP, 'removals_approved_cwp2.csv')

def run(work, mod):
    hist = os.path.join(work, 'common', 'history', 'buildings')
    if not os.path.exists(CSV):
        print('  no approved removals: nothing to do'); return
    def total():
        n = e = 0
        for f in os.listdir(hist):
            t = open(os.path.join(hist, f), encoding='utf-8-sig').read()
            n += sum(int(x) for x in re.findall(r'\blevels?\s*=\s*(\d+)', t)); e += len(re.findall(r'\bcreate_building\s*=', t))
        return n, e
    before = total()
    r = subprocess.run([sys.executable, 'apply_removals.py', hist, CSV, '--any-levels'], cwd=GDP, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout); print(r.stderr); raise SystemExit('gdp_removals: apply_removals.py failed')
    print('  ' + r.stdout.strip().replace('\n', '\n  '))
    after = total()
    print(f'  history building levels {before[0]} -> {after[0]}, create_building entries {before[1]} -> {after[1]}')
