#!/usr/bin/env python3
# Provenance: copied 2026-12-12 from the AI thread's ~/forge/notes/ai/automation_fallback.py (mtime 2026-12-12 04:16).
# Changes for tools/aar: .zst saves are read in-process with compression.zstd when available (zstd CLI fallback),
# and --json lists every country with eligible levels (not only those with fallen-back levels), so shares of 0% show.
"""Count buildings sitting on pm_no_automation although their owner has unlocked the first automation rung.

Usage: python3 automation_fallback.py <mod_root> <save.v3[.zst]> [--json]

For each automation production method group (pmg_automation*), the first rung after pm_no_automation is taken
as "a higher rung". A building counts as fallen back when its active methods include pm_no_automation, its
type has that group, and the state owner has researched the rung's unlocking technology (or the rung has none).
Levels are summed. Output: world totals and the top countries by fallen-back levels.
"""
import json, re, subprocess, sys, collections, os

def read_text(path):
    if path.endswith('.zst'):
        try:
            from compression import zstd  # Python 3.14+
            with zstd.open(path, 'rb') as f:
                return f.read().decode('utf-8', 'replace')
        except ImportError:
            return subprocess.run(['zstd', '-dc', path], check=True, capture_output=True).stdout.decode('utf-8', 'replace')
    return open(path, encoding='utf-8', errors='replace').read()

def blocks(text):
    out = {}
    for m in re.finditer(r'^(?:REPLACE:|TRY_REPLACE:)?(\w+)\s*=\s*\{', text, re.M):
        i = m.end(); d = 1; j = i
        while d and j < len(text):
            c = text[j]; d += (c == '{') - (c == '}'); j += 1
        out[m.group(1)] = text[i:j - 1]
    return out

def mod_tables(root):
    def load(sub):
        res = {}
        d = os.path.join(root, sub)
        for f in sorted(os.listdir(d)):
            if f.endswith('.txt'):
                res.update(blocks(re.sub(r'#[^\n]*', '', open(os.path.join(d, f), encoding='utf-8-sig').read())))
        return res
    pmgs = load('common/production_method_groups')
    pms = load('common/production_methods')
    blds = load('common/buildings')
    rung1 = {}   # pmg -> (pm, [techs])
    for g, b in pmgs.items():
        if not g.startswith('pmg_automation'):
            continue
        lst = re.findall(r'\b(pm_\w+)', b)
        if 'pm_no_automation' not in lst or len(lst) < 2:
            continue
        first = lst[lst.index('pm_no_automation') + 1]
        m = re.search(r'unlocking_technologies\s*=\s*\{([^}]*)\}', pms.get(first, ''))
        rung1[g] = (first, m.group(1).split() if m else [])
    btype = {}   # building -> automation pmg
    for k, b in blds.items():
        m = re.search(r'production_method_groups\s*=\s*\{([^}]*)\}', b)
        for g in (m.group(1).split() if m else []):
            if g in rung1:
                btype[k] = g
    return rung1, btype

def section(text, name):
    i = text.find('\n' + name + '={')
    if i < 0:
        return ''
    i = text.index('{', i) + 1; d = 1; j = i
    while d and j < len(text):
        c = text[j]; d += (c == '{') - (c == '}'); j += 1
    return text[i:j - 1]

def entries(sec):
    for m in re.finditer(r'\n(\d+)=\{', sec):
        i = m.end(); d = 1; j = i
        while d and j < len(sec):
            c = sec[j]; d += (c == '{') - (c == '}'); j += 1
        yield m.group(1), sec[i:j - 1]

def main():
    root, save = sys.argv[1], sys.argv[2]
    rung1, btype = mod_tables(root)
    t = read_text(save)
    tag = {}
    for cid, b in entries(section(t, 'country_manager')):
        m = re.search(r'\n\tdefinition="?(\w+)', b)
        if m:
            tag[cid] = m.group(1)
    techs = collections.defaultdict(set)
    tech = section(t, 'technology')
    for m in re.finditer(r'\n\tcountry=(\d+)\n(.*?)\n\}', tech, re.S):
        a = re.search(r'acquired_technologies=\{([^}]*)\}', m.group(2))
        if a:
            techs[m.group(1)] |= set(a.group(1).split())
    owner = {}
    for sid, b in entries(section(t, 'states')):
        m = re.search(r'\n\tcountry=(\d+)', b)
        if m:
            owner[sid] = m.group(1)
    fell = collections.Counter(); total = collections.Counter()
    for _, b in entries(section(t, 'building_manager')):
        bm = re.search(r'\n\tbuilding="?(\w+)', b)
        if not bm or bm.group(1) not in btype:
            continue
        sm = re.search(r'\n\tstate=(\d+)', b)
        lv = re.search(r'\n\tlevels=([\d.]+)', b)
        pm = re.search(r'\n\tproduction_methods=\{([^}]*)\}', b)
        if not (sm and lv and pm):
            continue
        c = owner.get(sm.group(1))
        levels = float(lv.group(1))
        g = btype[bm.group(1)]
        first, need = rung1[g]
        if need and not set(need) <= techs.get(c, set()):
            continue
        total[c] += levels
        if 'pm_no_automation' in pm.group(1).replace('"', '').split():
            fell[c] += levels
    w_f, w_t = sum(fell.values()), sum(total.values())
    rows = sorted(((tag.get(c, c), fell[c], total[c]) for c in total), key=lambda r: -r[1])
    if '--json' in sys.argv:
        print(json.dumps({'world_fallen': w_f, 'world_eligible': w_t,
                          'countries': [{'tag': a, 'fallen': f, 'eligible': e} for a, f, e in rows if e]}))
        return
    print(f'eligible automation-group levels (rung 1 unlocked): {w_t:.0f}; on pm_no_automation: {w_f:.0f}'
          f' ({100 * w_f / w_t if w_t else 0:.1f}%)')
    for a, f, e in rows[:15]:
        if f:
            print(f'  {a}: {f:.0f} of {e:.0f} levels ({100 * f / e:.0f}%)')

if __name__ == '__main__':
    main()
