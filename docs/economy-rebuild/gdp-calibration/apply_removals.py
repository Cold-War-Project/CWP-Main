"""Remove the approved group C entries (removals.csv: tag,state,building,...) from a staged history folder,
in place. An entry is removed only if the tag has exactly one create_building of that building in that
state and it holds the levels the row names (column 'levels', default 1: an office block of one 1946 skyscraper holds
several after the step offices, round 3 B); anything else is reported and left alone.
Usage: python apply_removals.py STAGE_DIR [CSV] [--dry]"""
import csv, os, re, sys
from histlib import read, write, region_block, blocks, building_of, line_start

DIR = sys.argv[1]
CSV = next((a for a in sys.argv[2:] if a.endswith('.csv')), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'removals.csv'))
DRY = '--dry' in sys.argv
want = [(r['tag'], r['state'], r['building'], int(r.get('levels') or 1)) for r in csv.DictReader(open(CSV, encoding='utf-8'))]
files = {f: read(os.path.join(DIR, f)) for f in sorted(os.listdir(DIR)) if f.endswith('.txt')}
done, refused = 0, []
for tag, state, b, want_lv in want:
    hit = False
    for f, (t, bom) in files.items():
        rb = region_block(t, state, tag)
        if not rb: continue
        cbs = [cb for cb in blocks(t, r'\bcreate_building', rb[1], rb[2]) if building_of(t, cb) == b]
        if not cbs: continue
        hit = True
        lv = sum(int(x) for x in re.findall(r'\blevels?\s*=\s*(\d+)', t[cbs[0][1]:cbs[0][2]])) if len(cbs) == 1 else -1
        if len(cbs) != 1 or lv != want_lv:
            refused.append(f'{tag} {state} {b}: {len(cbs)} entries, {lv} levels'); break
        cb = cbs[0]; s = line_start(t, cb[0]); e = t.index('\n', cb[2]) + 1
        files[f] = (t[:s] + t[e:], bom); done += 1; break
    if not hit: refused.append(f'{tag} {state} {b}: not found')
if not DRY:
    for f, (t, bom) in files.items(): write(os.path.join(DIR, f), t, bom)
print(f'removed {done} of {len(want)}; refused: {refused if refused else "none"}')
print('(dry run)' if DRY else 'written')
