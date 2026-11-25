"""History chain step 'offices' (phase 5; FP 13.4-13.5, build spec 7 conv_offices).

1. Every 1946 `building_skyscraper` becomes `building_office_blocks`. Office Blocks have a quarter of the old
   building's jobs, inputs and outputs per level (FP 13.4: ~2,000-3,000 jobs a level; the old one had 7,500-10,000),
   so every `levels=` of those entries is multiplied by LEVEL_SCALE and the totals stay the same [default]. The
   Building Form PM `pm_low_rise_offices` is added to each entry's production methods.
2. The new landmark `building_skyscraper` is placed only where real 1946 landmark towers stood (LANDMARKS), owned
   like the state's office blocks (a financial district of the same country).
Prints totals before and after. Runs after 'providers' (gen_providers reads the pristine history, so order does
not change its result).
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_mines import read, write, blocks

LEVEL_SCALE = 4
FORM_PM = 'pm_low_rise_offices'
# (state, tag): landmark levels. 1946 towers of 200 m or more [facts from general knowledge, not checked against a
# source]: New York (Woolworth 1913, 40 Wall Street and Chrysler 1930, Empire State 1931, 30 Rockefeller Plaza 1933);
# Chicago had none of that height and gets one level for its tallest office towers [default]
LANDMARKS = {('STATE_NEW_YORK', 'USA'): 5, ('STATE_ILLINOIS', 'USA'): 1}

def run(work, mod):
    hb = os.path.join(work, 'common/history/buildings')
    n_entries = lv_before = lv_after = 0
    placed = {}
    for f in sorted(os.listdir(hb)):
        if not f.endswith('.txt'): continue
        p = os.path.join(hb, f)
        t, bom = read(p)
        assert 'building_office_blocks' not in t, 'run from the pristine copy (chain.py)'
        out, pos = [], 0
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                key = (sk[2:], rk.split(':')[1])
                for bs, bo, bc, bk in blocks(t, r'create_building', ro + 1, rc):
                    body = t[bo:bc + 1]
                    if '"building_skyscraper"' not in body: continue
                    n_entries += 1
                    def scale(m):
                        global_n = int(m.group(1))
                        nonlocal lv_before, lv_after
                        lv_before += global_n; lv_after += global_n * LEVEL_SCALE
                        return f'levels={global_n * LEVEL_SCALE}'
                    new = re.sub(r'levels=(\d+)', scale, body.replace('"building_skyscraper"', '"building_office_blocks"'))
                    new = re.sub(r'(activate_production_methods=\{[^}]*?)\s*\}', rf'\1 "{FORM_PM}" }}', new, count=1)
                    if key in LANDMARKS and key not in placed:
                        ind = re.match(r'[ \t]*', t[t.rfind('\n', 0, bs) + 1:]).group(0)
                        ao = blocks(new, r'add_ownership')[0]
                        first = blocks(new, r'building|country', ao[1] + 1, ao[2])[0]   # the first owner only
                        sub = re.sub(r'levels=\d+', f'levels={LANDMARKS[key]}', new[first[0]:first[2] + 1])
                        own = f'add_ownership={{\n{ind}\t\t{sub}\n{ind}\t}}'
                        new += (f'\n{ind}create_building={{\n{ind}\tbuilding="building_skyscraper"\n{ind}\t{own}\n'
                                f'{ind}\treserves=1\n{ind}\tactivate_production_methods={{ "pm_landmark_office_tower" }}\n{ind}}}')
                        placed[key] = LANDMARKS[key]
                    out.append(t[pos:bo]); out.append(new); pos = bc + 1
        out.append(t[pos:])
        write(p, ''.join(out), bom)
    missing = set(LANDMARKS) - set(placed)
    print(f'  office blocks: {n_entries} entries (unchanged), levels {lv_before} -> {lv_after} (x{LEVEL_SCALE}; jobs, inputs and outputs per level /{LEVEL_SCALE}, totals unchanged)')
    print(f'  landmark skyscrapers placed: {placed}' + (f'; NOT placed (no office blocks in the state): {sorted(missing)}' if missing else ''))
    assert not missing
