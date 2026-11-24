"""Ownership corrections to the 1946 history, applied before the GDP scaling (decided 2026-11-24).

Dakar: GAM (The Gambia, 284,000 pops in STATE_SENEGAL) owned a full city of buildings there, while WAU's
2.3 M pops in the same state owned only government buildings. Every GAM create_building in STATE_SENEGAL
except those in KEEP moves to WAU's block in the same state, with c:GAM changed to c:WAU.

Copies every file from SRC to DST, then edits DST. Rerunnable (always starts from SRC).
Usage: python fix_ownership.py SRC_DIR DST_DIR"""
import os, re, shutil, sys
from histlib import read, write, region_block, blocks, building_of, line_start

MOVES = [  # (state, from_tag, to_tag, buildings the from_tag keeps)
    ('STATE_SENEGAL', 'GAM', 'WAU', {'building_millet_farm', 'building_livestock_ranch', 'building_port',
                                     'building_service_sectors', 'building_barrack'}),
]

def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'): shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    for state, a, b, keep in MOVES:
        for f in sorted(os.listdir(dst)):
            p = os.path.join(dst, f); t, bom = read(p)
            ra = region_block(t, state, a)
            if not ra: continue
            rb = region_block(t, state, b)
            if not rb: sys.exit(f'{state}: no region_state:{b} block in {f}')
            cbs = blocks(t, r'\bcreate_building', ra[1], ra[2])
            move = [cb for cb in cbs if building_of(t, cb) not in keep]
            texts = []
            for cb in move:
                s = line_start(t, cb[0]); e = t.index('\n', cb[2]) + 1
                texts.append(t[s:e].replace(f'"c:{a}"', f'"c:{b}"'))
            # remove from a (back to front), then insert before b's closing brace line
            for cb in sorted(move, reverse=True):
                s = line_start(t, cb[0]); e = t.index('\n', cb[2]) + 1
                t = t[:s] + t[e:]
            rb = region_block(t, state, b)
            ins = line_start(t, rb[2])
            t = t[:ins] + ''.join(texts) + t[ins:]
            write(p, t, bom)
            print(f'{f}: {state} moved {len(move)} entries {a} -> {b}: {sorted(building_of_text(x) for x in texts)}; {a} keeps {len(cbs) - len(move)}')

def building_of_text(x):
    m = re.search(r'building\s*=\s*"?(building_\w+)', x); return m.group(1).replace('building_', '') if m else '?'

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
