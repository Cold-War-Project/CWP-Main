"""History chain step 'mines' (phase 1; FP 24.3 steps 3-4, build spec 7 conv_mines).

State regions: capped_resources of the old mines become the four group mines, summing where several old
mines map to one group (copper + lead + bauxite -> non-ferrous, factor 1 [default]).
History: create_building of an old mine becomes the group mine; entries of one owner state that map to
the same group mine are merged (ownership levels summed per owner). Every mine's production methods are
remapped to the generated ones (gen_mines.py): extraction by tier, old blasting PMs to ore processing.
Prints levels and entries per building before and after.
"""
import os, re, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_mines import OLD_EXTRACTION, OLD_PROCESS

GROUP_OF = {'iron': 'ferroalloy', 'copper': 'nonferrous', 'lead': 'nonferrous', 'bauxite': 'nonferrous',
            'gold': 'precious_metals', 'sulfur': 'industrial_minerals',
            'coal': 'coal', 'rare_earth_elements': 'rare_earth_elements', 'uranium': 'uranium'}
CAP_FACTOR = {'nonferrous': 1.0}   # [default]: levels of the merged mines add up

def read(p):
    raw = open(p, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    return raw[3 if bom else 0:].decode('utf-8').replace('\r\n', '\n'), bom

def write(p, t, bom):
    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))

def match_brace(t, i):
    depth = 0
    while True:
        c = t[i]
        if c == '#': i = t.index('\n', i); continue
        if c == '"': i = t.index('"', i + 1) + 1; continue
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return i
        i += 1

def blocks(t, key_re, start=0, end=None):
    """(start, open, close) of every 'key = {' (key_re) block directly inside t[start:end], in order"""
    end = len(t) if end is None else end
    out, pos, rx = [], start, re.compile(r'\b(' + key_re + r')\s*=\s*\{')
    while True:
        m = rx.search(t, pos, end)
        if not m: return out
        if '#' in t[t.rfind('\n', 0, m.start()) + 1:m.start()]:   # inside a comment
            pos = m.end(); continue
        c = match_brace(t, m.end() - 1)
        out.append((m.start(), m.end() - 1, c, m.group(1))); pos = c + 1

# ------------------------------------------------------------------ state regions
def convert_caps(t):
    stats = Counter()
    def fix(block):
        caps = Counter(); first = None; lines = block.split('\n'); keep = []
        for ln in lines:
            m = re.match(r'(\s*)building_(\w+)_mine\s*=\s*(\d+)\s*$', ln)
            if m and m.group(2) in GROUP_OF and GROUP_OF[m.group(2)] != m.group(2):
                g = GROUP_OF[m.group(2)]; caps[g] += int(m.group(3)) * 1.0; stats['old_' + m.group(2)] += int(m.group(3))
                if first is None: first = (len(keep), m.group(1))
                continue
            keep.append(ln)
        if first:
            ins = [f'{first[1]}building_{g}_mine = {round(v * CAP_FACTOR.get(g, 1.0))}' for g, v in caps.items()]
            for g, v in caps.items(): stats['new_' + g] += round(v * CAP_FACTOR.get(g, 1.0))
            keep[first[0]:first[0]] = ins
        return '\n'.join(keep)
    out, pos = [], 0
    for s, o, c, k in blocks(t, 'capped_resources'):
        out += [t[pos:o + 1], fix(t[o + 1:c])]; pos = c
    out.append(t[pos:])
    return ''.join(out), stats

# ------------------------------------------------------------------ history
def remap_pm(pm, g):
    if pm == 'pm_standard_process': return 'pm_direct_shipping_ore'
    for old, new in OLD_EXTRACTION.items():
        m = re.fullmatch(rf'pm_{old}_(\w+)', pm)
        if m and m.group(1) in GROUP_OF and GROUP_OF[m.group(1)] != m.group(1): return f'pm_{new}_{g}'
    for old, new in OLD_PROCESS.items():
        m = re.fullmatch(rf'pm_{old}_(\w+)', pm)
        if m and m.group(1) in GROUP_OF: return f'pm_{new}_separation_{g}' if new == 'advanced' else f'pm_gravity_concentration_{g}'
    return pm

def owner_entries(body):
    """[(key, levels, text)] for the ownership entries of an add_ownership body"""
    out = []
    for s, o, c, k in blocks(body, 'building|country'):
        inner = body[o + 1:c]
        lv = int(re.search(r'\blevels\s*=\s*(\d+)', inner).group(1))
        key = (k,) + tuple(re.findall(r'\b(type|country|region)\s*=\s*"?([\w:]+)"?', inner))
        out.append((key, lv, body[s:c + 1]))
    return out

def convert_history(t, stats):
    out, pos = [], 0
    for rs, ro, rc, rk in blocks(t, r'region_state:\w+'):
        region = t[ro + 1:rc]
        cbs = blocks(region, 'create_building')
        groups = defaultdict(list)
        for cb in cbs:
            body = region[cb[1] + 1:cb[2]]
            m = re.search(r'\bbuilding\s*=\s*"building_(\w+)_mine"', body)
            if m and m.group(1) in GROUP_OF:
                groups[GROUP_OF[m.group(1)]].append((cb, m.group(1), body))
        if not groups: continue
        edits = []   # (start, end, replacement) within region
        for g, items in groups.items():
            owners, order, best, reserves, sub = {}, [], None, '1', None
            for cb, old, body in items:
                lv_total = 0
                ao = blocks(body, 'add_ownership')
                for key, lv, txt in owner_entries(body[ao[0][1] + 1:ao[0][2]]) if ao else []:
                    if key not in owners: owners[key] = [lv, txt]; order.append(key)
                    else: owners[key][0] += lv
                    lv_total += lv
                    stats[f'old_{old}_levels'] += lv
                stats[f'old_{old}_entries'] += 1
                pms = re.search(r'activate_production_methods\s*=\s*\{([^}]*)\}', body)
                if best is None or lv_total > best[0]: best = (lv_total, pms.group(1) if pms else '')
                r = re.search(r'\breserves\s*=\s*(\d+)', body)
                if r: reserves = max(reserves, r.group(1), key=int)
                if re.search(r'\bsubsidized\s*=\s*yes', body): sub = 'yes'
            first = items[0][0]
            ind = re.match(r'[ \t]*', region[region.rfind('\n', 0, first[0]) + 1:]).group(0)
            i1, i2, i3 = ind + '\t', ind + '\t\t', ind + '\t\t\t'
            own_txt = []
            for key in order:
                lv, txt = owners[key]
                txt = re.sub(r'\blevels\s*=\s*\d+', f'levels={lv}', txt)
                own_txt.append(i2 + txt.strip())
                stats[f'new_{g}_levels'] += lv
            stats[f'new_{g}_entries'] += 1
            pms = [remap_pm(p, g) for p in re.findall(r'"([\w]+)"', best[1])]
            new = (f'create_building={{\n{i1}building="building_{g}_mine"\n{i1}add_ownership={{\n' + '\n'.join(own_txt) +
                   f'\n{i1}}}\n{i1}reserves={reserves}\n' + (f'{i1}subsidized={sub}\n' if sub else '') +
                   (f'{i1}activate_production_methods={{ ' + ' '.join(f'"{p}"' for p in pms) + f' }}\n' if pms else '') + f'{ind}}}')
            edits.append((first[0], first[2] + 1, new))
            for cb, old, body in items[1:]:   # merged entries: remove with their whole lines
                s = region.rfind('\n', 0, cb[0]) + 1; e = region.index('\n', cb[2]) + 1 if '\n' in region[cb[2]:] else cb[2] + 1
                edits.append((s, e, ''))
        for s, e, rep in sorted(edits, reverse=True):
            region = region[:s] + rep + region[e:]
        out += [t[pos:ro + 1], region]; pos = rc
    out.append(t[pos:])
    return ''.join(out)

def run(work, mod):
    sr = os.path.join(work, 'map_data/state_regions'); stats = Counter()
    for f in sorted(os.listdir(sr)):
        if not f.endswith('.txt'): continue
        t, bom = read(os.path.join(sr, f)); t2, st = convert_caps(t); stats.update(st)
        if t2 != t: write(os.path.join(sr, f), t2, bom)
    print('caps:', ', '.join(f'{k} {v}' for k, v in sorted(stats.items())))
    hb = os.path.join(work, 'common/history/buildings'); hs = Counter()
    for f in sorted(os.listdir(hb)):
        if not f.endswith('.txt'): continue
        t, bom = read(os.path.join(hb, f)); t2 = convert_history(t, hs)
        if t2 != t: write(os.path.join(hb, f), t2, bom)
    print('history:', ', '.join(f'{k} {v}' for k, v in sorted(hs.items())))
    left = Counter()
    for d in (sr, hb):
        for f in os.listdir(d):
            for m in re.finditer(r'building_(iron|copper|lead|bauxite|gold|sulfur)_mine|pm_(standard_process|conventional_blasting|bulk_explosives|safe_mining_explosives|computer_aided_mine_planning)\w*|pm_(manual_resource_extraction|mechanized_extraction|bucket_wheel_excavators|borehole_tunneling|deep_vein_mining)_(iron|copper|lead|bauxite|gold|sulfur)\b', open(os.path.join(d, f), encoding='utf-8-sig').read()):
                left[m.group(0)] += 1
    print('old keys left:', dict(left) if left else 'none')
