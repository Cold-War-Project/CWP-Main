"""Rebuild the mod's 1946 history/buildings from the pristine backup through every GDP-calibration step.

  1 fix_ownership.py   pristine -> stage/1_fixed     (ownership corrections, e.g. Dakar to WAU)
  2 model.py + plan_levels.py on stage/1_fixed       (targets and scaling factors)
  3 apply_levels.py    stage/1_fixed -> stage/2_scaled
  4 apply_additions.py on a copy -> stage/3_added     (approved research additions, group A)
  5 apply_removals.py  on a copy -> stage/4_final     (approved removals, group C), when removals.csv exists
  6 with --to-mod: copy stage/4_final into the mod's common/history/buildings

Every run starts again from the backup, so it is safe to rerun after any change to a step's input.
Usage: python build_history.py [--to-mod]"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PRISTINE = 'D:/backups/2026-11-24_history-buildings-gdp-levels/common/history/buildings'
MOD = 'D:/mod'
PY = sys.executable
S = lambda *p: os.path.join(HERE, 'stage', *p)

def run(args, env=None):
    e = dict(os.environ, PYTHONIOENCODING='utf-8', **(env or {}))
    r = subprocess.run([PY] + args, cwd=HERE, env=e, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        sys.exit(f'FAILED {args}:\n{r.stdout}\n{r.stderr}')
    return r.stdout

def fresh(d):
    if os.path.exists(d): shutil.rmtree(d)

for d in ('1_fixed', '2_scaled', '3_added', '4_final'): fresh(S(d))
print(run(['fix_ownership.py', PRISTINE, S('1_fixed')]).strip())
run(['model.py', MOD], {'HISTORY_DIR': S('1_fixed')})
print(run(['plan_levels.py']).strip().splitlines()[-2:])
print(run(['apply_levels.py', S('1_fixed'), S('2_scaled')]).strip().splitlines()[-1])
shutil.copytree(S('2_scaled'), S('3_added'))
print(run(['apply_additions.py', S('3_added')]).strip().splitlines()[-2:])
shutil.copytree(S('3_added'), S('4_final'))
if os.path.exists(os.path.join(HERE, 'removals.csv')):
    print(run(['apply_removals.py', S('4_final')]).strip().splitlines()[-2:])
if '--to-mod' in sys.argv:
    dst = os.path.join(MOD, 'common/history/buildings')
    for f in os.listdir(S('4_final')):
        shutil.copyfile(S('4_final', f), os.path.join(dst, f))
    print('copied to', dst)
