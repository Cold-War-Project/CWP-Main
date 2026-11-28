"""History chain step 'urban_center' (phase 2; R8-4 as decided 2026-11-24, build spec 7 conv_urban_center).

The Urban Center's retail jobs and deposits output move to the new building_retail. Each state gets as many
Retail levels as it had Urban Center levels in 1946, estimated from the pristine history: sum over its buildings of
levels x the building group's urbanization (pristine values, before the x100 of C13), divided by 100 (the base
urbanization per level). Retail levels are self-owned, as the Urban Center was. Prints totals before and after.
"""
import os, re, subprocess, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_mines import read, write, blocks, owner_entries

PRISTINE = None          # set by chain.py
BASE_PER_LEVEL = 100     # vanilla base_values state_urbanization_per_level_add
RETAIL_JOBS = 6000       # pm_open_air_markets, per level
RETAIL_DEPOSITS = 25

def git_show(mod, path):
    return subprocess.run(['git', '-C', mod, 'show', f'{PRISTINE}:{path}'], capture_output=True, check=True).stdout.decode('utf-8-sig').replace('\r\n', '\n')

def git_ls(mod, folder):
    out = subprocess.run(['git', '-C', mod, 'ls-tree', '--name-only', f'{PRISTINE}', folder + '/'], capture_output=True, check=True).stdout.decode()
    return [l for l in out.split('\n') if l.endswith('.txt')]

def group_urbanization(mod):
    t = git_show(mod, 'common/building_groups/00_building_groups.txt')
    parent, urb = {}, {}
    for s, o, c, k in blocks(t, r'bg_\w+'):
        body = t[o + 1:c]
        m = re.search(r'^\s*parent_group\s*=\s*(\w+)', body, re.M); parent[k] = m.group(1) if m else None
        m = re.search(r'^\s*urbanization\s*=\s*([\d.]+)', body, re.M)
        if m: urb[k] = float(m.group(1))
    def get(g):
        while g:
            if g in urb: return urb[g]
            g = parent.get(g)
        return 0.0
    return {g: get(g) for g in parent}

def building_groups(mod):
    out = {}
    for path in git_ls(mod, 'common/buildings'):
        t = git_show(mod, path)
        for s, o, c, k in blocks(t, r'building_\w+'):
            m = re.search(r'^\s*building_group\s*=\s*(\w+)', t[o + 1:c], re.M)
            if m: out[k] = m.group(1)
    return out

ADDED_HISTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'additions_history')   # written by step gdp_additions

def estimate(mod):
    """{(state, tag): urbanization} from the pristine history, or from the pristine history with the approved phase 12b
    additions when step gdp_additions has run (it leaves its result in ADDED_HISTORY, still on pristine names, and removes
    it when nothing is approved): the added buildings then count towards the Urban Centers and the providers (review)"""
    gu, bg = group_urbanization(mod), building_groups(mod)
    urb, missing = Counter(), Counter()
    if os.path.isdir(ADDED_HISTORY):
        texts = [open(os.path.join(ADDED_HISTORY, f), encoding='utf-8-sig').read() for f in sorted(os.listdir(ADDED_HISTORY)) if f.endswith('.txt')]
    else:
        texts = [git_show(mod, path) for path in git_ls(mod, 'common/history/buildings')]
    for t in texts:
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            st = t[so + 1:sc]
            for rs, ro, rc, rk in blocks(st, r'region_state:\w+'):
                region = st[ro + 1:rc]
                for cs, co, cc, ck in blocks(region, 'create_building'):
                    body = region[co + 1:cc]
                    b = re.search(r'\bbuilding\s*=\s*"(\w+)"', body).group(1)
                    ao = blocks(body, 'add_ownership')
                    lv = sum(l for _, l, _ in owner_entries(body[ao[0][1] + 1:ao[0][2]])) if ao else 0
                    if b not in bg: missing[b] += lv; continue
                    urb[(sk[2:], rk.split(':')[1])] += lv * gu.get(bg[b], 0.0)
    return urb, missing

def run(work, mod):
    urb, missing = estimate(mod)
    if missing: print('buildings without a group at the pristine commit:', dict(missing))
    levels = {k: int(round(v / BASE_PER_LEVEL)) for k, v in urb.items()}
    print(f'pristine Urban Center estimate: {sum(levels.values())} levels in {sum(1 for v in levels.values() if v)} states; '
          f'retail jobs {sum(levels.values()) * RETAIL_JOBS}, deposits {sum(levels.values()) * RETAIL_DEPOSITS}')
    hb = os.path.join(work, 'common/history/buildings'); done = Counter(); seen = set()
    for f in sorted(os.listdir(hb)):
        if not f.endswith('.txt'): continue
        t, bom = read(os.path.join(hb, f)); out, pos = [], 0
        assert 'building_retail' not in t
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            state = sk[2:]
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                tag = rk.split(':')[1]; lv = levels.get((state, tag), 0)
                if lv < 1 or (state, tag) in seen: continue   # a state's block can appear in several files: add once
                seen.add((state, tag))
                ind = re.match(r'[ \t]*', t[t.rfind('\n', 0, rs) + 1:]).group(0)
                i1, i2, i3, i4 = ind + '\t', ind + '\t\t', ind + '\t\t\t', ind + '\t\t\t\t'
                new = (f'{i1}create_building={{\n{i2}building="building_retail"\n{i2}add_ownership={{\n{i3}building={{\n'
                       f'{i4}type="building_retail"\n{i4}country="c:{tag}"\n{i4}levels={lv}\n{i4}region="{state}"\n{i3}}}\n{i2}}}\n'
                       f'{i2}reserves=1\n{i2}activate_production_methods={{ "pm_open_air_markets" }}\n{i1}}}\n')
                close = rc   # insert before the region_state's closing brace line
                ls = t.rfind('\n', 0, close) + 1
                out += [t[pos:ls], new]; pos = ls
                done['states'] += 1; done['levels'] += lv
        out.append(t[pos:])
        t2 = ''.join(out)
        if t2 != t: write(os.path.join(hb, f), t2, bom)
    print(f'history: building_retail added in {done["states"]} states, {done["levels"]} levels '
          f'(jobs {done["levels"] * RETAIL_JOBS}, deposits {done["levels"] * RETAIL_DEPOSITS}); estimate states without a history block: '
          f'{sum(1 for k, v in levels.items() if v >= 1) - done["states"]}')
    gb = levels.get(('STATE_HOME_COUNTIES', 'GBR'))
    print(f'check: Home Counties GBR {gb} levels (in game at 1946.1.1 with x100 groups: 16,237 -> 162)')
