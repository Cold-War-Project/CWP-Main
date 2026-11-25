"""Removed-key report (build spec 7; CLAUDE.md section 5.8). Lists every remaining reference to keys the
rebuild removes, in the mod and in the live part of vanilla. Must print nothing for a key before it is removed.

Live vanilla = a file in a folder not under replace_paths, with no same-name mod file, in a top-level entry
the mod does not REPLACE:/TRY_REPLACE:/REPLACE_OR_CREATE:. Vanilla localization is reported separately
(dead text is harmless, but text the mod still shows must not name a removed good).

Usage: python conv_refs_report.py --mod <mod root> --game <vanilla game folder> --set <name> [--set ...] [--keys k1,k2]
Key sets are defined in SETS below; add a set per removal.
"""
import argparse, json, os, re
from collections import defaultdict

OLD_GOODS = ['iron', 'copper', 'lead', 'bauxite', 'sulfur']
OLD_MINES = ['iron', 'copper', 'lead', 'bauxite', 'gold', 'sulfur']
SETS = {
    # phase 1: the old mineral goods (word-boundary patterns that are key uses, not prose)
    'mining_goods': [rf'goods_(?:input|output)_{g}_(?:add|mult)\b' for g in OLD_GOODS] +
                    [rf'\bg:{g}\b' for g in OLD_GOODS] + [rf'(?<![\w.$@])(?:goods|good|type|target)\s*=\s*"?{g}"?(?![\w])' for g in OLD_GOODS] +
                    [rf'^\s*{g}\s*=\s*(?:\{{|\d)' for g in OLD_GOODS] +
                    [rf'\b[A-Z_]+\s*=\s*{g}\b' for g in OLD_GOODS],   # scripted effect/trigger macro arguments (INPUT = iron)
    'mine_buildings': [rf'\bbuilding_{m}_mine\b' for m in OLD_MINES] + [rf'\bbg_{m}_mining\b' for m in OLD_MINES],
    'mine_pms': [r'\bpm_(?:manual_resource_extraction|mechanized_extraction|bucket_wheel_excavators|borehole_tunneling|deep_vein_mining)_(?:iron|copper|lead|bauxite|gold|sulfur)\b',
                 r'\bpm_(?:conventional_blasting|bulk_explosives|safe_mining_explosives|computer_aided_mine_planning)_\w+',
                 r'\bpm_standard_process\b', r'\bpmg_(?:base|mining_processes|mine_transportation)_(?:iron|copper|lead|bauxite|gold|sulfur)_mine\b',
                 r'\bpmg_mining_processes_(?:coal|rare_earth_elements|uranium)_mine\b'],
    # phase 5: the good media, renamed entertainment (bg_media, building_media_industry, pm_home_media_devices stay)
    'media': [r'goods_(?:input|output)_media_(?:add|mult)\b', r'\b[msg]?g:media\b', r'\bpopneed_media\b', r'@media!',
              r'(?<![\w.$@/])(?:goods|good|type|target|default)\s*=\s*"?media"?(?![\w])', r'^\s*media\s*=\s*(?:\{|\d)',
              r'^\s*media:\d*\s', r'\burb_(?:in|out)_media\b', r'\bicon\s*=\s*media\b'],
}
SKIP_DIRS = {'.git', '.claude', 'docs', 'tools', 'Claude-Vic3-Modding-Guide', 'Claude-Vic3-Content-Design-Guide', '.metadata', '.github'}
TEXT = ('.txt', '.yml', '.gui', '.gfx', '.asset', '.settings')

def walk(root, skip=()):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in skip]
        for f in files:
            if f.endswith(TEXT): yield os.path.join(d, f)

def strip_comments(line):
    q = False
    for i, c in enumerate(line):
        if c == '"': q = not q
        elif c == '#' and not q: return line[:i]
    return line

def replaced_keys(mod):
    """{folder: set(keys)} replaced by keyword in mod files"""
    out = defaultdict(set)
    for p in walk(os.path.join(mod, 'common')):
        rel = os.path.relpath(os.path.dirname(p), mod).replace('\\', '/')
        for m in re.finditer(r'^(?:REPLACE|TRY_REPLACE|REPLACE_OR_CREATE):([\w.]+)\s*=', open(p, encoding='utf-8-sig', errors='replace').read(), re.M):
            out[rel].add(m.group(1))
    return out

def top_key_at(lines, i):
    for j in range(i, -1, -1):
        m = re.match(r'([\w.:]+)\s*=\s*\{', lines[j])
        if m: return m.group(1)
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--game', required=True)
    ap.add_argument('--set', action='append', default=[]); ap.add_argument('--keys', default='')
    a = ap.parse_args()
    pats = [p for s in a.set for p in SETS[s]] + [rf'\b{re.escape(k)}\b' for k in a.keys.split(',') if k]
    rx = re.compile('|'.join(f'(?:{p})' for p in pats), re.M)
    meta = json.load(open(os.path.join(a.mod, '.metadata/metadata.json'), encoding='utf-8'))
    rp = set(meta.get('game_custom_data', {}).get('replace_paths', []))
    rep = replaced_keys(a.mod)
    hits = {'mod': [], 'vanilla script': [], 'vanilla loc': []}
    for p in walk(a.mod, SKIP_DIRS):
        for i, ln in enumerate(open(p, encoding='utf-8-sig', errors='replace')):
            if rx.search(strip_comments(ln)): hits['mod'].append(f'{os.path.relpath(p, a.mod)}:{i + 1}: {ln.strip()[:140]}')
    for p in walk(a.game):
        rel = os.path.relpath(p, a.game).replace('\\', '/')
        rel = re.sub(r'^dlc/[^/]+/', '', rel)   # DLC files mount at their path inside the DLC
        folder = os.path.dirname(rel)
        if folder in rp or os.path.exists(os.path.join(a.mod, rel)): continue
        if rel.startswith('localization/') and not rel.startswith('localization/english/'): continue
        lines = open(p, encoding='utf-8-sig', errors='replace').read().split('\n')
        for i, ln in enumerate(lines):
            if not rx.search(strip_comments(ln)): continue
            if rel.startswith('localization/'):
                key = ln.split(':')[0].strip()
                if not os.path.exists(os.path.join(a.mod, 'localization')): pass
                hits['vanilla loc'].append(f'{rel}:{i + 1}: {ln.strip()[:120]}'); continue
            tk = top_key_at(lines, i)
            if tk and tk in rep.get(folder, ()): continue
            hits['vanilla script'].append(f'{rel}:{i + 1}: [{tk}] {ln.strip()[:120]}')
    for k, v in hits.items():
        print(f'== {k}: {len(v)}')
        for x in v: print('  ' + x)

if __name__ == '__main__':
    main()
