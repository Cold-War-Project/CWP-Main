"""Chain step gdp_cuts (phase 12b round 3 H, user 2026-11-28: H1): researched cuts of multi-level 1946 entries in the
countries listed in gdp-calibration/cuts_approved.json, from gdp-calibration/proposals/cuts_<TAG>.md. Runs last, on the
finished history whose names the proposals use (gdp-calibration/cuts.py apply). Nothing happens until a tag is approved.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))

def run(work, mod):
    hist = os.path.join(work, 'common', 'history', 'buildings')
    def total():
        return sum(int(x) for f in os.listdir(hist) for x in re.findall(r'\blevels?\s*=\s*(\d+)', open(os.path.join(hist, f), encoding='utf-8-sig').read()))
    before = total()
    r = subprocess.run([sys.executable, 'cuts.py', 'apply', hist], cwd=GDP, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout); print(r.stderr); raise SystemExit('gdp_cuts: cuts.py apply failed')
    print('  ' + r.stdout.strip().replace('\n', '\n  '))
    print(f'  history building levels {before} -> {total()}')
