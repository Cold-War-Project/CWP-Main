#!/usr/bin/env python3
"""Write unlocking_technologies into every ship modification (common/ship_modifications/cwp_*.txt).

Rule: tier 1 of every slot, tier 2 of armor and propulsion, and the plain utility mods stay free.
Every other tier gets the one tech of its (tier, slot) cell in MATRIX. Gun batteries use the control
column, carrier air wings the air-wing column, submarine weapons T7 autonomous_swarms, and 19 utility
mods are gated by content (UTILITY). Rerunnable: an existing unlocking_technologies line is replaced.

Also writes default_modifications into the warship types (common/ship_types/cwp_*.txt), so the base design of every
hull is buildable as soon as the hull itself is. Without it the engine fills the base design with the second mod of
every slot (SHIP_TEMPLATE_DEFAULT_MODIFICATION_LEVEL = 2), and a base design with an unresearched mod cannot be built.

Usage: python3 tools/ship_mod_gates/gen.py [--check]   (--check: assert only, write nothing)
"""
import csv, glob, os, re, sys, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SLOTS = ['weapons', 'sensors', 'control', 'propulsion', 'armor', 'range', 'air_wing']
FREE = None
MATRIX = {  # tier -> slot -> tech (None = free)
    2: dict(weapons='guided_missiles', sensors='solid_state_electronics', control='electronic_data_processing', propulsion=FREE, armor=FREE, range='modern_food_packaging', air_wing='jet_engine'),
    3: dict(weapons='anti_ship_missile', sensors='integrated_air_defense', control='third_generation_computers', propulsion='cargo_jets', armor='oxygen_steelmaking_process', range='containerization', air_wing='heavy_jet_engines'),
    4: dict(weapons='electronic_command_and_control', sensors='microprocessors', control='electronic_command_and_control', propulsion='wide_body_jetliners', armor='carbon_fibers', range='hyperprocessed_foods', air_wing='multi_role_jets'),
    5: dict(weapons='cruise_missiles', sensors='fourth_generation_computers', control='fourth_generation_computers', propulsion='vacuum_arc_remelting', armor='ballistic_vests', range='globalized_logistics', air_wing='thermal_guidance'),
    6: dict(weapons='satellite_navigation', sensors='network_centric_warfare', control='network_centric_warfare', propulsion='lithium_ion_batteries', armor='ballistic_missile_defense', range='industrial_internet_of_things', air_wing='fifth_generation_fighters'),
    7: dict(weapons='hypersonic_missiles', sensors='space_based_sensor_networks', control='ai_battle_management', propulsion='solid_state_batteries', armor='directed_energy_weapons', range='autonomous_vehicles', air_wing='collaborative_combat_aircraft'),
}
SUB_WEAPONS_T7 = 'autonomous_swarms'
SUBMARINES = ('attack_submarine', 'diesel_electric_submarine', 'nuclear_attack_submarine', 'cruise_missile_submarine')
UTILITY = {
    'utility_helicopters': ['asw_helicopter_detachment', 'asw_helicopter_squadron', 'advanced_asw_helicopter_detachment'],
    'airmobile_warfare': ['helicopter_assault_facilities', 'marine_assault_aviation_detachment', 'airborne_assault_support_facilities'],
    'integrated_air_defense': ['airborne_early_warning_detachment'],
    'electronic_command_and_control': ['expanded_vls_magazine_complex', 'automated_missile_handling_system', 'signals_intelligence_suite', 'advanced_signals_intelligence_suite'],
    'anti_submarine_warfare': ['towed_sonar_handling_facilities', 'variable_depth_sonar_system'],
    'recon_drones': ['unmanned_reconnaissance_detachment', 'unmanned_surface_aerial_systems_bay'],
    'armed_drones': ['unmanned_targeting_support_detachment', 'advanced_unmanned_targeting_support_detachment'],
    'network_centric_warfare': ['distributed_strike_coordination_facilities'],
    'autonomous_swarms': ['unmanned_underwater_vehicle_support_bay'],
}
UTILITY_TECH = {'ship_mod_utility_' + k: t for t, ks in UTILITY.items() for k in ks}
# Per-hull overrides: {(hull, slot, tier): tech or None}.
OVERRIDES = {}
# Transports: the first two tiers of every slot are free, as in vanilla. Their base design (second tier everywhere) is then
# buildable from the start, also in saves made before the warships got default_modifications (a save keeps its base designs).
TRANSPORTS = ('landing_ship', 'troopship', 'underway_replenishment_ship')
for _h in TRANSPORTS:
    for _s in ('sensors', 'control', 'range'):
        OVERRIDES[(_h, _s, 2)] = FREE
# Late hulls whose lowest tier is not tier 1: that tier comes with the hull.
LATE_HULLS = {'ultracarrier': 4, 'arsenal_ship': 5}
for _h, _t in LATE_HULLS.items():
    for _s in SLOTS[:-1]:
        OVERRIDES[(_h, _s, _t)] = FREE

KEY_RE = re.compile(r'^(ship_mod_(\w+?)_(armor|control|propulsion|range|sensors|weapons)_tier_(\d+)) = \{[ \t]*(?:#[ \t]*(.*?))?[ \t]*$')
UTIL_RE = re.compile(r'^(ship_mod_utility_\w+) = \{[ \t]*(?:#[ \t]*(.*?))?[ \t]*$')
UNLOCK_RE = re.compile(r'^[ \t]*unlocking_technologies[ \t]*=.*$')
TYPE_RE = re.compile(r'^([ \t]*)type[ \t]*=[ \t]*ship_mod_slot_\w+')


def read(path):
    return open(path, 'rb').read().decode('utf-8')


def tech_eras():
    eras = {}
    for f in glob.glob(os.path.join(ROOT, 'common/technology/technologies/*.txt')):
        cur = None
        for l in read(f).split('\n'):
            m = re.match(r'^(\w[\w-]*) = \{', l)
            if m:
                cur = m[1]
            m = re.match(r'^\s*era = era_(\d+)', l)
            if m and cur:
                eras[cur] = int(m[1])
    return eras


def loc_names():
    names = {}
    for f in glob.glob(os.path.join(ROOT, 'localization/english/**/*.yml'), recursive=True):
        for m in re.finditer(r'^ (ship_mod_\w+):\d* "(.*)"', read(f), re.M):
            names.setdefault(m[1], m[2])
    return names


def classify(hull, slot, tier, name):
    """Return (slot_column, tech)."""
    col = slot
    if slot == 'weapons':
        if 'Air Wing' in name or 'Strike Wing' in name:
            col = 'air_wing'
        elif 'Gun Battery' in name or 'Gun-Battery' in name or 'Heavy-Gun' in name:
            col = 'control'
    if (hull, slot, tier) in OVERRIDES:
        return col, OVERRIDES[(hull, slot, tier)]
    if tier == 1:
        return col, FREE
    if hull in SUBMARINES and slot == 'weapons' and tier == 7:
        return col, SUB_WEAPONS_T7
    return col, MATRIX[tier][col]


def process(write=True):
    locs = loc_names()
    rows, files = [], {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'common/ship_modifications/cwp_*.txt'))):
        lines = read(f).split('\n')
        out, blocks = [], []  # blocks: (line number of mod header, tech)
        for n, l in enumerate(lines):
            m = KEY_RE.match(l)
            u = UTIL_RE.match(l)
            if m:
                key, hull, slot, tier, cmt = m.group(1), m.group(2), m.group(3), int(m.group(4)), m.group(5) or ''
                name = locs.get(key, cmt)
                col, tech = classify(hull, slot, tier, name)
                rows.append(dict(hull=hull, slot=col if col == 'air_wing' else slot, tier=tier, key=key, name=name, tech=tech, kind='tiered', col=col))
                blocks.append((n, tech))
            elif u:
                key = u.group(1)
                tech = UTILITY_TECH.get(key)
                rows.append(dict(hull='utility', slot='utility', tier=0, key=key, name=locs.get(key, u.group(2) or ''), tech=tech, kind='utility', col='utility'))
                blocks.append((n, tech))
        starts = dict(blocks)
        pending = None
        for n, l in enumerate(lines):
            if n in starts:
                pending = starts[n]
                out.append(l)
                continue
            if UNLOCK_RE.match(l):
                continue  # dropped; re-added below
            out.append(l)
            tm = TYPE_RE.match(l)
            if tm and pending is not None:
                if pending:
                    out.append('%sunlocking_technologies = { %s }' % (tm.group(1), pending))
                pending = None
            elif tm:
                pending = None
        files[f] = '\n'.join(out)
    return rows, files


def checks(rows, eras, hull_tech):
    errs = []
    for r in rows:
        if r['tech'] and r['tech'] not in eras:
            errs.append('unknown tech %s for %s' % (r['tech'], r['key']))
    by = collections.defaultdict(dict)
    for r in rows:
        if r['kind'] == 'tiered':
            by[(r['hull'], r['slot'] if r['col'] != 'air_wing' else 'weapons')][r['tier']] = r
    for (hull, slot), tiers in by.items():
        prev = 0
        for t in sorted(tiers):
            tech = tiers[t]['tech']
            era = eras.get(tech, 0) if tech else 0
            if era < prev:
                errs.append('non-monotone %s %s T%d %s (era %d) after era %d' % (hull, slot, t, tech, era, prev))
            prev = max(prev, era)
        low = tiers[min(tiers)]
        ht = hull_tech.get(hull)
        if low['tech'] and ht and eras.get(low['tech'], 0) > eras.get(ht, 99):
            errs.append('lowest tier of %s %s (%s, era %d) later than hull tech %s (era %d)' % (hull, slot, low['tech'], eras[low['tech']], ht, eras[ht]))
    return errs


def ship_type_techs():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'common/ship_types/cwp_*.txt')):
        cur = None
        for l in read(f).split('\n'):
            m = re.match(r'^ship_type_(\w+) = \{', l)
            if m:
                cur = m[1]
            m = re.match(r'^\s*unlocking_technologies = \{\s*(\w+)\s*\}', l)
            if m and cur:
                out[cur] = m[1]
    return out


def tech_ancestors():
    """tech -> itself and every technology that must be researched before it."""
    pre = {}
    for f in glob.glob(os.path.join(ROOT, 'common/technology/technologies/*.txt')):
        for m in re.finditer(r'^(\w+) = \{(.*?)^\}', read(f).lstrip('\ufeff').replace('\r', ''), re.S | re.M):
            u = re.search(r'unlocking_technologies\s*=\s*\{([^}]*)\}', re.sub(r'#.*', '', m[2]))
            pre[m[1]] = u[1].split() if u else []
    out = {}

    def walk(t):
        if t not in out:
            out[t] = {t}
            for p in pre.get(t, []):
                out[t] |= walk(p)
        return out[t]
    for t in pre:
        walk(t)
    return out


def default_mods(rows, hull_tech, ancestors):
    """hull -> [(slot key, mod key)]: per slot the highest tier that every owner of the hull tech can already build."""
    by = collections.defaultdict(dict)
    for r in rows:
        if r['kind'] == 'tiered':
            slot = KEY_RE.match(r['key'] + ' = {').group(3)
            by[(r['hull'], slot)][r['tier']] = r
    out, errs = collections.defaultdict(list), []
    for (hull, slot), tiers in by.items():
        if hull not in hull_tech:
            continue
        have = ancestors[hull_tech[hull]]
        best = None
        for t in sorted(tiers):
            if not tiers[t]['tech'] or tiers[t]['tech'] in have:
                best = tiers[t]
        if hull in TRANSPORTS:  # no default_modifications: the engine takes the second mod
            second = tiers[sorted(tiers)[1]]
            if second['tech'] and second['tech'] not in have:
                errs.append('base design of %s: %s needs %s, which the hull tech %s does not imply' % (hull, second['key'], second['tech'], hull_tech[hull]))
        elif best is None:
            errs.append('base design of %s: the lowest %s tier needs %s, which the hull tech %s does not imply' % (hull, slot, tiers[min(tiers)]['tech'], hull_tech[hull]))
        else:
            out[hull].append(('ship_mod_slot_' + ('supply' if slot == 'range' else slot), best['key']))
    return out, errs


def ship_type_files(defaults):
    """Ship type files with a default_modifications block after the modifications block of every warship hull."""
    files = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'common/ship_types/cwp_*.txt'))):
        text = re.sub(r'\n\tdefault_modifications = \{\n.*?\n\t\}\n', '', read(f), flags=re.S)
        out, hull, in_mods = [], None, False
        for l in text.split('\n'):
            out.append(l)
            m = re.match(r'^ship_type_(\w+) = \{', l)
            if m:
                hull = m[1]
            if l == '\tmodifications = {':
                in_mods = True
            elif in_mods and l == '\t}':
                in_mods = False
                if hull not in TRANSPORTS:
                    out += ['', '\tdefault_modifications = {'] + ['\t\t%s = %s' % x for x in defaults[hull]] + ['\t}']
        files[f] = '\n'.join(out)
    return files


def main():
    check_only = '--check' in sys.argv
    eras = tech_eras()
    rows, files = process()
    for r in rows:
        r['era'] = eras.get(r['tech'], '') if r['tech'] else 0
    hull_tech = ship_type_techs()
    errs = checks(rows, eras, hull_tech)
    defaults, base_errs = default_mods(rows, hull_tech, tech_ancestors())
    errs += base_errs
    files.update(ship_type_files(defaults))
    tiered = [r for r in rows if r['kind'] == 'tiered' and r['tech']]
    util = [r for r in rows if r['kind'] == 'utility' and r['tech']]
    print('mods: %d tiered (%d gated), %d utility (%d gated)' % (sum(r['kind'] == 'tiered' for r in rows), len(tiered), sum(r['kind'] == 'utility' for r in rows), len(util)))
    c = collections.Counter(r['tech'] for r in rows if r['tech'])
    for t, n in sorted(c.items(), key=lambda x: (eras.get(x[0], 0), x[0])):
        print('  era %-2s %-34s %d' % (eras.get(t), t, n))
    ce = collections.Counter(eras[r['tech']] for r in rows if r['tech'])
    print('per era:', dict(sorted(ce.items())))
    if errs:
        print('\n'.join('ERROR ' + e for e in errs))
        sys.exit(1)
    if check_only:
        return
    csv_path = os.path.join(ROOT, 'tools/ship_mod_gates/gates.csv')
    with open(csv_path, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['hull', 'slot', 'tier', 'key', 'loc_name', 'tech', 'tech_era'])
        for r in rows:
            w.writerow([r['hull'], r['slot'], r['tier'], r['key'], r['name'], r['tech'] or '(free)', r['era']])
    for f, text in files.items():
        if read(f) != text:
            open(f, 'wb').write(text.encode('utf-8'))
    print('wrote', csv_path)


if __name__ == '__main__':
    main()
