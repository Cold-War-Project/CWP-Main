"""History chain step 'tourism_traits' (phase 5; FP 15.2): natural-beauty state traits on state regions.

The four traits are defined in common/state_traits/cwp_econ_tourism_traits.txt (a tourism throughput bonus). This
step adds them to the `traits = { }` list of the state regions below [default list, picked by Claude from general
knowledge of 1946-2046 tourist destinations, not checked against a source]. Prints the count per trait.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_mines import read, write

TRAITS = {
    'state_trait_cwp_econ_beaches': ['STATE_PROVENCE', 'STATE_FLORIDA', 'STATE_HAWAIIAN_ISLANDS', 'STATE_LOWER_ANDALUSIA', 'STATE_BALEARIC_ISLANDS',
                                     'STATE_CANARY_ISLANDS', 'STATE_YUCATAN', 'STATE_RIO_DE_JANEIRO', 'STATE_QUEENSLAND', 'STATE_CRIMEA',
                                     'STATE_JAMAICA', 'STATE_BAHAMAS', 'STATE_CRETE', 'STATE_CYPRUS', 'STATE_MALTA', 'STATE_MADEIRA',
                                     'STATE_TAHITI', 'STATE_FIJI'],
    'state_trait_cwp_econ_mountain_resorts': ['STATE_TYROL', 'STATE_SOUTH_TYROL', 'STATE_SAVOY', 'STATE_EAST_SWITZERLAND', 'STATE_WEST_SWITZERLAND',
                                              'STATE_COLORADO', 'STATE_BRITISH_COLUMBIA', 'STATE_ALBERTA', 'STATE_SOUTH_ISLAND', 'STATE_BAVARIA'],
    'state_trait_cwp_econ_historic_cities': ['STATE_LAZIO', 'STATE_ILE_DE_FRANCE', 'STATE_VENETIA', 'STATE_TUSCANY', 'STATE_ATTICA',
                                             'STATE_EASTERN_THRACE', 'STATE_KYOTO', 'STATE_UPPER_EGYPT', 'STATE_PALESTINE', 'STATE_BEIJING',
                                             'STATE_AGRA', 'STATE_BOHEMIA', 'STATE_CAMPANIA', 'STATE_CATALONIA', 'STATE_HOME_COUNTIES'],
    'state_trait_cwp_econ_wildlife_reserves': ['STATE_KENYA', 'STATE_TANGANYIKA', 'STATE_TRANSVAAL', 'STATE_BOTSWANA'],
}

def run(work, mod):
    sr = os.path.join(work, 'map_data/state_regions')
    want = {s: [t for t, ss in TRAITS.items() if s in ss] for ss in TRAITS.values() for s in ss}
    done = {}
    for f in sorted(os.listdir(sr)):
        if not f.endswith('.txt'): continue
        p = os.path.join(sr, f); t, bom = read(p)
        def fix(m):
            key, body = m.group(1), m.group(2)
            if key not in want: return m.group(0)
            add = ' '.join(f'"{x}"' for x in want[key])
            if re.search(r'^\s*traits\s*=\s*\{', body, re.M):
                body = re.sub(r'(^\s*traits\s*=\s*\{)([^}]*)\}', lambda q: f'{q.group(1)} {(q.group(2).strip() + " " + add).strip()} }}', body, count=1, flags=re.M)
            else:
                body = re.sub(r'(^([ \t]*)id[ \t]*=[ \t]*\d+\n)', lambda q: f'{q.group(1)}{q.group(2)}traits = {{ {add} }}\n', body, count=1, flags=re.M)
            done[key] = want[key]
            return f'{key} = {{{body}}}'
        t2 = re.sub(r'(?ms)^(STATE_\w+) = \{(.*?)^\}', fix, t)
        if t2 != t: write(p, t2, bom)
    missing = sorted(set(want) - set(done))
    for tr, ss in TRAITS.items():
        print(f'  {tr}: {sum(1 for s in ss if s in done)} state regions')
    assert not missing, f'state regions not found: {missing}'
