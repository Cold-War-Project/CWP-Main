"""Chain step gdp_levels (phase 12, lever L3; GDP doc 6.2 and 12; FP 45.3; decision G2): 1946 building levels per
country scaled towards Maddison 1946 GDP (gdp-calibration/).

Runs on the chain's working history after every earlier step, so the plan sees the rebuilt history (mines, providers,
offices, farms...) and never compounds: the chain always starts again from the pristine commit.

  1. gdp-calibration/model.py with HISTORY_DIR = the working history  -> tools/out/model_gdp_levels.json (its own model:
     gdp-calibration/model.json is left alone, gen_mines.py reads a model of the pristine history from there)
  2. gdp-calibration/plan_levels.py                                  -> tools/out/plan_levels.csv, copied to
     gdp-calibration/plan_levels.csv (the record) unless the chain runs with --dry
  3. gdp-calibration/apply_levels.py on the working history, in place (classes 'scale' and 'scale_floor' only)

Goods, production methods and pops are read from the mod itself, so L1 (subsistence output) and the G1 prices are in
the model. The 'research' class (additions sector by sector) and 'L2' (output per worker) are not done here.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
# user 2026-11-28 (Q11, option a): the planner values output at the prices the game settled at in the second observer
# run, a year in (tools/extract_prices.py; [default] the January 1947 snapshot); a frozen input, replaced only by a new run
PRICES = os.path.join(HERE, 'data', 'calibration', 'prices_1947_run2.json')
FIXED_CLASS = {'LBY': 'research', 'SLL': 'research', 'ERI': 'scale_floor'}   # as when their cuts were approved (Q10)

def sh(args, env=None):
    r = subprocess.run([sys.executable] + args, cwd=GDP, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout); print(r.stderr); raise SystemExit(f'gdp_levels: {args[0]} failed')
    return r.stdout

def run(work, mod):
    hist = os.path.join(work, 'common', 'history', 'buildings')
    model = os.path.join(HERE, 'out', 'model_gdp_levels.json'); plan = os.path.join(HERE, 'out', 'plan_levels.csv')
    env = dict(os.environ, HISTORY_DIR=hist, MODEL_OUT=model, GDP_MODEL=model, PLAN_CSV=plan,
               PLAN_PRICES=PRICES)   # Q11 (a): plan at the prices of an observer run, not base prices
    # phase 12b: countries given researched additions are not scaled up afterwards unless the approval says "l3_up": true
    import conv_gdp_additions
    tags, _ = conv_gdp_additions.approved()
    # round 3 G: the farm proposals (conv_gdp_additions.L3_FREE) were not sized to a GDP gap, so L3 scales those countries
    # as before, up or down
    # round 3 H2: the cut countries keep the class they had when the cuts were approved (plan of e859786d8)
    env['L3_FIXED'] = ','.join(f'{k}:{v}' for k, v in FIXED_CLASS.items())
    env['L3_NO_UP'] = '' if conv_gdp_additions.l3_up() else ','.join(t for t in tags if t not in conv_gdp_additions.L3_FREE)
    # L2 (designs/phase12_L2_pm.md): the countries step mechanization put on Labor-Saving Mechanization are not scaled up
    import json
    mt = os.path.join(HERE, 'out', 'mech_tags.json')
    mech = json.load(open(mt)) if os.path.exists(mt) else []
    env['L3_NO_UP'] = ','.join(sorted(set(filter(None, env['L3_NO_UP'].split(','))) | set(mech)))
    env['L3_MECH'] = ','.join(mech)
    print('  ' + sh(['model.py', os.path.abspath(mod)], env).strip().replace('\n', '\n  '))   # the scripts run in gdp-calibration/
    out = sh(['plan_levels.py'], env).strip().split('\n')
    print('  ' + '\n  '.join(out))
    res = sh(['apply_levels.py', hist, hist], env).strip().split('\n')
    if not os.environ.get('CWP_CHAIN_DRY'):
        import shutil
        shutil.copyfile(plan, os.path.join(GDP, 'plan_levels.csv'))
    print('  ' + '\n  '.join(l for l in res if not l.endswith('numbers changed')))
