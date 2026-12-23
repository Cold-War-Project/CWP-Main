#!/usr/bin/env python3
"""Generate the CWP technology tree from tools/tech_tree/tree.csv.

Run from the mod root:
    python3 tools/tech_tree/gen.py            # write the files
    python3 tools/tech_tree/gen.py --check    # validate only, and fail if a generated file is stale

Writes:
    common/technology/technologies/10_production.txt, 20_military.txt, 30_society.txt
    localization/english/cwp/technology/cwp_technologies_l_english.yml (names and descriptions), and
    localization/english/replace/technology/cwp_technologies_l_english.yml for keys vanilla loc also defines
    common/script_values/cwp_ai_tech_pace_values.txt (how ready a country is for an era's technologies, read by ai_weight)

Does not touch 00_engine_compatibility.txt (engine dummies) or any other file in the folder
(for example a future cwp_mining_technologies.txt): those keys are read only for prerequisite checks.

tree.csv columns:
    era, category, key, prereqs (space separated), texture, modifiers ("type = value; type = value"),
    ai_weight (base AI research priority: 1 ordinary, 1.15 important, 1.3 key),
    ai_profile (optional: multiplies the weight by the script value cwp_ai_tech_<profile>, which says which
    countries want this kind of technology; common/script_values/cwp_ai_tech_values.txt), name, description, pm_to_create (note only: PM family still to author; the tech carries an
    interim modifier until then)
Rows are written in file order: by era, then in the order of the CSV.
"""
import csv
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VANILLA = os.environ.get('VIC3_GAME', os.path.expanduser('~/.steam/steam/steamapps/common/Victoria 3/game'))
TECH_DIR = os.path.join(ROOT, 'common', 'technology', 'technologies')
LOC = os.path.join(ROOT, 'localization', 'english', 'cwp', 'technology', 'cwp_technologies_l_english.yml')
# Keys vanilla's own loc already defines (radio, academia, automobiles...) must go in the replace folder,
# or the game logs a duplicate localization key.
LOC_REPLACE = os.path.join(ROOT, 'localization', 'english', 'replace', 'technology', 'cwp_technologies_l_english.yml')


def vanilla_loc_keys():
    keys = set()
    for f in glob.glob(VANILLA + '/localization/english/**/*.yml', recursive=True):
        keys |= set(re.findall(r'^\s+([\w.\-]+):', rd(f), re.M))
    return keys
PACE = os.path.join(ROOT, 'common', 'script_values', 'cwp_ai_tech_pace_values.txt')
FILES = {'production': '10_production.txt', 'military': '20_military.txt', 'society': '30_society.txt'}
CATS = list(FILES)


def rd(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        return f.read()


def era_n(e):
    return int(e.split('_')[1])


def load_rows():
    with open(os.path.join(HERE, 'tree.csv'), encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r['prereqs'] = r['prereqs'].split()
        mods = []
        for part in [p.strip() for p in r['modifiers'].split(';') if p.strip()]:
            k, v = [x.strip() for x in part.split('=')]
            mods.append((k, v))
        r['mods'] = mods
    return rows


def modifier_types():
    mt = set()
    for f in glob.glob(VANILLA + '/common/modifier_type_definitions/*.txt') + glob.glob(ROOT + '/common/modifier_type_definitions/*.txt'):
        mt |= set(re.findall(r'^(?:[A-Z_]+:)?(\w+)\s*=\s*\{', rd(f), re.M))
    return mt


def mod_valid(k, mt, bld, bg, goods):
    """A modifier type is usable if it is defined and, for building/group/goods types, names something the mod has."""
    if k not in mt:
        # institution investment caps come from the mod's institutions
        m = re.match(r'country_(institution_\w+)_max_investment_add$', k)
        return bool(m and m.group(1) in INSTITUTIONS)
    m = re.match(r'building_group_(bg_\w+?)_(throughput_add|employee_mult)$', k)
    if m:
        return m.group(1) in bg
    m = re.match(r'goods_output_(\w+)_mult$', k)
    if m:
        return m.group(1) in goods
    m = re.match(r'(building_\w+?)_(throughput_add|throughput_mult)$', k)
    if m:
        return m.group(1) in bld
    return True


def defs(folder, pat):
    return set(re.findall(pat, ''.join(rd(f) for f in glob.glob(ROOT + '/common/' + folder + '/*.txt')), re.M))


INSTITUTIONS = defs('institutions', r'^(institution_\w+)\s*=\s*\{')
AI_PROFILES = defs('script_values', r'^cwp_ai_tech_(\w+)\s*=\s*\{')


def validate(rows):
    errs = []
    keys = [r['key'] for r in rows]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        errs.append(f'duplicate keys {sorted(dup)}')
    by = {r['key']: r for r in rows}
    other = set()
    for f in glob.glob(TECH_DIR + '/*.txt'):
        if os.path.basename(f) not in FILES.values():
            other |= set(re.findall(r'^([\w\-]+)\s*=\s*\{', rd(f), re.M))
    mt = modifier_types()
    bld = defs('buildings', r'^(building_\w+)\s*=\s*\{')
    bg = defs('building_groups', r'^(bg_\w+)\s*=')
    goods = defs('goods', r'^(\w+)\s*=\s*\{')
    for r in rows:
        k = r['key']
        if not re.match(r'era_([1-9]|1[0-2])$', r['era']):
            errs.append(f'{k}: bad era {r["era"]}')
        if r['category'] not in CATS:
            errs.append(f'{k}: bad category {r["category"]}')
        if not r['name'] or not r['description']:
            errs.append(f'{k}: missing name or description')
        tex = os.path.join(ROOT, r['texture'])
        if not (os.path.exists(tex) or os.path.exists(os.path.join(VANILLA, r['texture']))):
            errs.append(f'{k}: texture missing {r["texture"]}')
        for p in r['prereqs']:
            if p in by:
                if era_n(by[p]['era']) > era_n(r['era']):
                    errs.append(f'{k}: prereq {p} is in a later era')
            elif p not in other:
                errs.append(f'{k}: unknown prereq {p}')
        if not re.match(r'\d+(\.\d+)?$', r['ai_weight'] or '1'):
            errs.append(f'{k}: bad ai_weight {r["ai_weight"]}')
        if r['ai_profile'] and r['ai_profile'] not in AI_PROFILES:
            errs.append(f'{k}: no script value cwp_ai_tech_{r["ai_profile"]}')
        for m, v in r['mods']:
            if not mod_valid(m, mt, bld, bg, goods):
                errs.append(f'{k}: modifier type {m} is not defined or names nothing in the mod')
            if v != 'yes' and not re.match(r'-?\d+(\.\d+)?$', v):
                errs.append(f'{k}: bad value {m} = {v}')
    for k, (era, body) in other_techs().items():
        if pace_line(era).strip() not in body:
            errs.append(f'{k}: ai_weight needs "{pace_line(era).strip()}"')
    # cycles
    state = {}

    def visit(k, path):
        if state.get(k) == 1:
            errs.append('cycle: ' + ' > '.join(path + [k]))
            return
        if state.get(k) == 2 or k not in by:
            return
        state[k] = 1
        for p in by[k]['prereqs']:
            visit(p, path + [k])
        state[k] = 2
    for k in by:
        visit(k, [])
    return errs


def other_techs():
    """Researchable technologies in the folder's hand-written files: key -> (era, body)."""
    out = {}
    for f in sorted(glob.glob(TECH_DIR + '/*.txt')):
        if os.path.basename(f) in FILES.values():
            continue
        for m in re.finditer(r'^([\w\-]+)\s*=\s*\{(.*?)^\}', rd(f), re.M | re.S):
            if not re.search(r'can_research\s*=\s*no', m.group(2)):
                out[m.group(1)] = (int(re.search(r'era\s*=\s*era_(\d+)', m.group(2)).group(1)), m.group(2))
    return out


def pace_line(era):
    return f'\t\tmultiply = cwp_ai_tech_pace_era_{era}'


def render_pace(rows):
    # The engine's ahead-of-time penalty counts only the technology's own category, so without this an AI that prefers
    # one category (the arms race) runs decades ahead in it. 1 once the country holds 95% as many technologies as the
    # earlier eras have, falling to 0.1 at 72.5% and below.
    eras = [era_n(r['era']) for r in rows] + [e for e, _ in other_techs().values()]
    out = ['\ufeff' + HEADER,
           '# How ready a country is for the technologies of an era: its number of technologies over the number in all',
           '# earlier eras (the divisor), 0.7 or less giving 0.1 and 0.95 or more giving 1 (docs/agents/areas/ai.md item 29).', '']
    for n in range(2, 13):
        out += [f'cwp_ai_tech_pace_era_{n} = {{', '\tvalue = techs_researched', f'\tdivide = {sum(1 for e in eras if e < n)}',
                '\tsubtract = 0.7', '\tdivide = 0.25', '\tmin = 0.1', '\tmax = 1', '}', '']
    return '\n'.join(out)


def block(r):
    out = [f'{r["key"]} = {{', f'\tera = {r["era"]}', f'\ttexture = "{r["texture"]}"', f'\tcategory = {r["category"]}']
    if r['mods']:
        out.append('\tmodifier = {')
        out += [f'\t\t{k} = {v}' for k, v in r['mods']]
        out.append('\t}')
    out.append('\tunlocking_technologies = {')
    out += [f'\t\t{p}' for p in r['prereqs']]
    out.append('\t}')
    out += ['\tai_weight = {', f'\t\tvalue = {r["ai_weight"] or 1}']
    if r['ai_profile']:
        out.append(f'\t\tmultiply = cwp_ai_tech_{r["ai_profile"]}')
    if era_n(r['era']) > 1:
        out.append(pace_line(era_n(r['era'])))
    out += ['\t}', '}', '']
    return out


HEADER = '# Cold War Project: GENERATED by tools/tech_tree/gen.py from tools/tech_tree/tree.csv. Edit the CSV, not this file.'


def render(rows):
    files = {}
    for cat, fn in FILES.items():
        out = ['\ufeff' + HEADER, '']
        sel = sorted([r for r in rows if r['category'] == cat], key=lambda r: era_n(r['era']))
        era = None
        for r in sel:
            if r['era'] != era:
                era = r['era']
                out += ['#' * 73, f'# {era.upper().replace("_", " ")}', '#' * 73, '']
            out += block(r)
        files[os.path.join(TECH_DIR, fn)] = '\n'.join(out)
    files[PACE] = render_pace(rows)
    vk = vanilla_loc_keys()
    for path, replace in ((LOC, False), (LOC_REPLACE, True)):
        loc = ['\ufeffl_english:', '  ' + HEADER, ''] + (
            ['  # Keys that vanilla loc also defines; the replace folder overrides them without a duplicate-key error.', '']
            if replace else [])
        for cat in CATS:
            loc.append(f'  # {cat.capitalize()}')
            sel = sorted([r for r in rows if r['category'] == cat], key=lambda r: era_n(r['era']))
            era = None
            for r in sel:
                if (r['key'] in vk or r['key'] + '_desc' in vk) != replace:
                    continue
                if r['era'] != era:
                    era = r['era']
                    loc.append(f'  # {era}')
                loc.append(f'  {r["key"]}: "{r["name"]}"')
                loc.append(f'  {r["key"]}_desc: "{r["description"]}"')
            loc.append('')
        files[path] = '\n'.join(loc)
    return files


def main():
    check = '--check' in sys.argv
    rows = load_rows()
    errs = validate(rows)
    for e in errs:
        print('ERROR', e)
    files = render(rows)
    stale = []
    for path, text in files.items():
        cur = open(path, encoding='utf-8', newline='').read() if os.path.exists(path) else None
        if cur != text:
            stale.append(os.path.relpath(path, ROOT))
            if not check and not errs:
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(text)
    n = {c: sum(1 for r in rows if r['category'] == c) for c in CATS}
    print(f'{len(rows)} techs {n}; {len(errs)} errors; ' + (f'stale: {stale}' if check else f'written: {stale}' if not errs else 'nothing written'))
    sys.exit(1 if errs or (check and stale) else 0)


if __name__ == '__main__':
    main()
