"""Public hospitals at the 1946 start (docs/agents/areas/public-health.md).

    python3 tools/start_hospitals/gen.py            # report: levels, coverage, people per country
    python3 tools/start_hospitals/gen.py --write    # rewrite common/history/global/cwp_hl_hospitals_1946.txt

Rule: a country whose 1946 law gives it a health system gets hospitals for a share of its people set by its
state-capacity tier (COVER). One level serves 1,000,000 people. Each incorporated state gets its people x share /
1,000,000, rounded up from a quarter; a country of 250,000 or more with none gets one in its most populous state.
PLANTS adds pharmaceutical plants where the hospitals of a big country need more medicine than its 1946 plants make.
Reads history/pops, history/states, history/countries and the starting law packages. Rerun after changing any of them.
"""
import glob
import math
import os
import re
import sys
from collections import Counter, defaultdict

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = 'common/history/global/cwp_hl_hospitals_1946.txt'
PLACES = 1_000_000
COVER = {5: 1.0, 4: 1.0, 3: 0.6, 2: 0.4, 1: 0.2}
# tag, state, levels, private (owned by the state's financial district) or not. Only states without a plant in
# history/buildings: create_building keeps the larger level, it does not add.
PLANTS = [('USA', 'STATE_NEW_JERSEY', 4, True), ('RUS', 'STATE_MOSCOW', 5, False),
          ('FRA', 'STATE_ILE_DE_FRANCE', 3, True)]


def read(path):
    with open(path, encoding='utf-8-sig') as f:
        return re.sub(r'#.*', '', f.read())


def mod(pattern):
    return sorted(glob.glob(os.path.join(MOD, pattern)))


def populations():
    pops = defaultdict(Counter)
    for path in mod('common/history/pops/*.txt'):
        state = tag = None
        for m in re.finditer(r's:(STATE_\w+)|region_state:(\w+)|size\s*=\s*(\d+)', read(path)):
            if m[1]:
                state = m[1]
            elif m[2]:
                tag = m[2]
            else:
                pops[tag][state] += int(m[3])
    return pops


def unincorporated():
    out, state = set(), None
    text = read(mod('common/history/states/00_states.txt')[0])
    for m in re.finditer(r's:(STATE_\w+)|create_state\s*=\s*\{(.*?)\n\t\t\}', text, re.S):
        if m[1]:
            state = m[1]
        elif re.search(r'state_type\s*=\s*(unincorporated|treaty_port)', m[2]):
            out.add((re.search(r'country\s*=\s*c:(\w+)', m[2])[1], state))
    return out


def countries():
    """tag -> (health law, tier)"""
    packages = {}
    for m in re.finditer(r'^(effect_starting_laws_\w+) = \{(.*?)^\}',
                         read(mod('common/scripted_effects/00_starting_law_packages.txt')[0]), re.S | re.M):
        packages[m[1]] = health_law(m[2])
    out = {}
    for path in mod('common/history/countries/*.txt'):
        text = read(path)
        tag = re.search(r'c:(\w+)', text)
        if not tag:
            continue
        law = tier = None
        for m in re.finditer(r'(effect_starting_laws_1946_\w+) = yes|activate_law = law_type:(\w+)|capacity_tier_(\d)', text):
            if m[1]:
                law = packages[m[1]]
            elif m[2] and health_law('law_type:' + m[2]):
                law = m[2]
            elif m[3]:
                tier = int(m[3])
        if law and tier:
            out[tag[1]] = (law, tier)
    return out


def health_law(text):
    m = re.findall(r'law_type:(law_\w*health\w*)', text)
    return m[-1] if m else None


def plan():
    pops, skip, out = populations(), unincorporated(), {}
    for tag, (law, tier) in sorted(countries().items()):
        if law == 'law_no_health_system':
            continue
        states = {s: n for s, n in pops[tag].items() if (tag, s) not in skip}
        levels = {}
        for state, people in states.items():
            x = people * COVER[tier] / PLACES
            n = math.floor(x) + (x % 1 >= 0.25)
            if n:
                levels[state] = n
        if not levels and sum(states.values()) >= 250_000:
            levels[max(states, key=states.get)] = 1
        total = sum(states.values())
        served = sum(min(states[s], n * PLACES) for s, n in levels.items())
        out[tag] = dict(law=law, tier=tier, levels=levels, people=total, share=served / total if total else 0)
    return out


def government(tag, levels):
    return f'country = {{ country = "c:{tag}" levels = {levels} }}'


def block(building, owner, extra=()):
    lines = [f'building = "{building}"', 'add_ownership = {', f'\t{owner}', '}', 'reserves = 1', *extra]
    return '\t\tcreate_building = {\n' + ''.join(f'\t\t\t{x}\n' for x in lines) + '\t\t}\n'


def main():
    rows = plan()
    for tag, r in sorted(rows.items(), key=lambda kv: -sum(kv[1]['levels'].values())):
        print(f"{tag} {sum(r['levels'].values()):4d} levels  {r['share']:.0%} served of {r['people'] / 1e6:.1f}M  "
              f"tier {r['tier']}  {r['law']}")
    print(sum(sum(r['levels'].values()) for r in rows.values()), 'levels')
    if '--write' not in sys.argv:
        return
    by_state = defaultdict(lambda: defaultdict(list))
    for tag, r in rows.items():
        for state, n in r['levels'].items():
            by_state[state][tag].append(block('building_public_hospital', government(tag, n)))
    for tag, state, n, private in PLANTS:
        owner = (f'building = {{ type = "building_financial_district" country = "c:{tag}" levels = {n} region = "{state}" }}'
                 if private else government(tag, n))
        by_state[state][tag].append(block('building_pharmaceutical_industry', owner, (
            'activate_production_methods = { "pm_antibiotics" "pm_no_drug_delivery_systems" "pm_pneumatic_hydraulic_control" }',)))
    text = ('\ufeff# Cold War Project: public hospitals at the 1946 start. Generated: python3 tools/start_hospitals/gen.py --write\n'
            '# (rule in that file and in docs/agents/areas/public-health.md). Do not edit by hand.\nGLOBAL = {\n')
    for state in sorted(by_state):
        for tag in sorted(by_state[state]):
            text += f'\ts:{state}.region_state:{tag} ?= {{\n' + ''.join(by_state[state][tag]) + '\t}\n'
    text += '}\n'
    with open(os.path.join(MOD, OUT), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


if __name__ == '__main__':
    main()
