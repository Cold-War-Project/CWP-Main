"""Phase 5 service demand measurement: CWP_SVC lines to the table gen_providers sizes 1946 providers from.

Input: the CWP_SVC lines the console command `event cwp_econ_debug.1` writes to debug.log
(CWP_SVC;<state name>;<country name>;<Urban Center levels>;<population>;<good>=supply/demand/funding step;...),
logged a month or so into a 1946 game (Launches needed 11). Concatenate the rotated logs oldest first.

For each logged state the tool finds the state region key (state names from vanilla's text, the mod's overriding;
culture-specific names such as STATE_TONKIN_vietnamese count for their region) and the owner tag (the tag that holds
the most of the country's logged state regions in common/history/pops, so dynamic names such as 'Occupied Japan'
resolve). Fallbacks (2026-11-25, Launches 13): a country none of whose candidate tags holds its states votes without
the name filter, leaving out tags another logged country's name claims (Ceylon -> SRI); a country with no votes at all
takes its one name-tag that holds regions; a state logged under its owner's name (Luxembourg's part of STATE_WALLONIA)
takes the tag's one region the country's other states do not resolve to. Ties and duplicates stay unmatched.
It splits each good's consumption into
  public = Urban Center levels x INPUT_PER_STEP x funding step   (the Urban Center's funding input, at full staff)
  other  = consumption - public                                  (pop needs, university and medical school inputs)
and writes, per (state, tag): Urban Center levels, population and the 'other' demand of each good.
gen_providers adds the public demand at its own opening step to 'other' (docs/economy-rebuild/PROGRESS.md, 2026-11-25).

Usage:
  python fit_services.py --mod <mod root> --game <vanilla game folder> --log <combined debug log> [--out <tsv>]
The default --out is tools/data/svc_demand_1946.tsv, the frozen input of chain step 'providers'.
"""
import argparse, glob, os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fit_urbanization import read
import gen_urban_center

SERVICES = ('healthcare', 'education', 'public_security')
DEFAULT_OUT = os.path.join(HERE, 'data', 'svc_demand_1946.tsv')

def holders(mod):
    """{state key: set of tags} from common/history/pops"""
    out = defaultdict(set)
    for f in glob.glob(os.path.join(mod, 'common/history/pops/*.txt')):
        t = read(f)
        for m in re.finditer(r's:(STATE_\w+)\s*=\s*\{', t):
            i, d = m.end(), 1
            j = i
            while d and j < len(t):
                d += {'{': 1, '}': -1}.get(t[j], 0); j += 1
            for tag in re.findall(r'region_state:(\w+)', t[i:j]):
                out[m.group(1)].add(tag)
    return out

def state_names(mod, game, regions):
    """{display name: set of STATE keys}; culture-named keys reduced to their region"""
    key_name = {}
    for root in ([game] if game else []) + [mod]:
        for f in sorted(glob.glob(os.path.join(root, 'localization/english/**/*.yml'), recursive=True)):
            for m in re.finditer(r'(?m)^\s*(STATE_\w+):\d*\s*"([^"]*)"', read(f)):
                key_name[m.group(1)] = m.group(2).strip()
    names = defaultdict(set)
    for k, n in key_name.items():
        base = k
        while base not in regions and '_' in base[6:]:
            base = base.rsplit('_', 1)[0]
        if base in regions: names[n].add(base)
    return names

def parse(path):
    rows = []
    for raw in open(path, 'rb'):
        try: line = raw.decode('utf-8')
        except UnicodeDecodeError: line = raw.decode('cp1252', errors='replace')   # the log mixes encodings
        i = line.find('CWP_SVC;')
        if i < 0: continue
        p = line[i:].strip().split(';')
        r = {'state': p[1], 'country': p[2], 'uc': float(p[3]), 'pop': float(p[4])}
        for kv in p[5:]:
            k, v = kv.split('=')
            r[k] = tuple(float(x) for x in v.split('/'))
        rows.append(r)
    return rows

def lookup(names, name):
    """keys for a logged state name; split and occupied states carry a prefix ('British Upper Andalusia',
    'American Occupied Westphalia'): drop leading words until a name matches"""
    words = name.split()
    for i in range(len(words)):
        k = names.get(' '.join(words[i:]))
        if k: return k
    return set()

def country_names(mod, game):
    """{display name: set of tags}: TAG: keys and the dyn_c_* names of common/dynamic_country_names (vanilla's text
    first, the mod's overriding)"""
    loc = {}
    for root in ([game] if game else []) + [mod]:
        for f in sorted(glob.glob(os.path.join(root, 'localization/english/**/*.yml'), recursive=True)):
            for m in re.finditer(r'(?m)^\s*([A-Z][A-Z0-9]{2}|dyn_c_\w+):\d*\s*"([^"]*)"', read(f)):
                loc[m.group(1)] = m.group(2).strip()
    out = defaultdict(set)
    for k, n in loc.items():
        if not k.startswith('dyn_c_'): out[n].add(k)
    for f in sorted(glob.glob(os.path.join(mod, 'common/dynamic_country_names/*.txt'))):
        t = read(f)
        for m in re.finditer(r'(?m)^([A-Z][A-Z0-9]{2})\s*=\s*\{', t):
            i, d = m.end(), 1
            j = i
            while d and j < len(t):
                d += {'{': 1, '}': -1}.get(t[j], 0); j += 1
            for key in re.findall(r'name\s*=\s*(dyn_c_\w+)', t[i:j]):
                if key in loc: out[loc[key]].add(m.group(1))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--game'); ap.add_argument('--log', required=True)
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--supply-out', help='also write the matched supply per service (gen_start_services.py --measure)')
    a = ap.parse_args()
    rows = parse(a.log)
    if not rows: sys.exit('no CWP_SVC lines')
    hold = holders(a.mod)
    names = state_names(a.mod, a.game, set(hold))
    cnames = country_names(a.mod, a.game)
    # owner tag per country name: the tag holding most of its logged regions, among the tags whose name (or dynamic
    # name) it is when there are any; a tie is unmatched (review 2026-11-25, finding 1: no hash-order guessing)
    votes = defaultdict(Counter)
    for r in rows:
        cand = cnames.get(r['country'])
        for k in sorted(lookup(names, r['state'])):
            for tag in sorted(hold[k]):
                if not cand or tag in cand: votes[r['country']][tag] += 1
    # 2026-11-25, Launches 13: a country whose display name belongs to another tag (Ceylon is SRI in history, the
    # name 'Ceylon' is BCE's and CEY's) gets no restricted vote: vote without the name filter, leaving out the tags
    # that another logged country's name claims (MLD, 'Maldives', also holds STATE_CEYLON)
    logged = sorted({r['country'] for r in rows})
    for c in logged:
        if votes.get(c): continue
        taken = set().union(*(cnames.get(c2, set()) for c2 in logged if c2 != c))
        for r in rows:
            if r['country'] != c: continue
            for k in sorted(lookup(names, r['state'])):
                for tag in sorted(hold[k] - taken): votes[c][tag] += 1
    regions_of = defaultdict(set)
    for k, tags in hold.items():
        for t in tags: regions_of[t].add(k)
    tag_of, ties = {}, {}
    for c, v in sorted(votes.items()):
        if not v: continue
        best = sorted(v.items(), key=lambda x: (-x[1], x[0]))
        if len(best) > 1 and best[0][1] == best[1][1]: ties[c] = [t for t, n in best if n == best[0][1]]
        else: tag_of[c] = best[0][0]
    for c in logged:   # no votes at all (no state name resolved, e.g. all its states named after it): its one tag with regions
        if c in tag_of or c in ties: continue
        held = sorted(t for t in cnames.get(c, ()) if regions_of[t])
        if len(held) == 1: tag_of[c] = held[0]
    out, unmatched, clamped, seen = {}, [], [], Counter()
    for r in rows:
        tag = tag_of.get(r['country'])
        keys = sorted(k for k in lookup(names, r['state']) if tag in hold[k])
        if not keys and tag and r['state'] == r['country']:
            # a split state named after its owner ('Luxembourg' in STATE_WALLONIA): the tag's one region that none
            # of the country's other logged states resolves to
            other = {k for r2 in rows if r2['country'] == r['country'] and r2 is not r
                     for k in lookup(names, r2['state']) if tag in hold[k]}
            rest = sorted(regions_of[tag] - other)
            if len(rest) == 1: keys = rest
        if not tag or len(keys) != 1:
            unmatched.append((r['state'], r['country'], ties.get(r['country']) or len(keys))); continue
        rec = [r['uc'], r['pop']]
        sup_rec = [r[svc][0] for svc in SERVICES]
        for svc in SERVICES:
            sup, dem, step = r[svc]
            pub = r['uc'] * gen_urban_center.INPUT_PER_STEP * step
            if dem < pub: clamped.append((r['state'], svc, round(dem), round(pub)))
            rec.append(max(0.0, dem - pub))
        seen[(keys[0], tag)] += 1
        out.setdefault((keys[0], tag), []).append((r['state'], r['country'], rec + sup_rec))
    for k, lst in list(out.items()):   # two logged states on one (region, tag): both dropped and reported
        if len(lst) > 1:
            unmatched += [(st, c, f'duplicate {k[0]} {k[1]}') for st, c, _ in lst]; del out[k]
        else: out[k] = lst[0][2]
    supply = {k: rec[5:] for k, rec in out.items()}
    out = {k: rec[:5] for k, rec in out.items()}
    if a.supply_out:
        with open(a.supply_out, 'w', encoding='utf-8', newline='\n') as f:
            f.write('state\ttag\t' + '\t'.join(f'{s}_supply' for s in SERVICES) + '\n')
            for (k, tag), rec in sorted(supply.items()): f.write(f'{k}\t{tag}\t' + '\t'.join(f'{x:.2f}' for x in rec) + '\n')
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# generated by fit_services.py from a CWP_SVC measurement; input of gen_providers (chain step providers)\n')
        f.write('state\ttag\turban_center_levels\tpopulation\t' + '\t'.join(f'{s}_other' for s in SERVICES) + '\n')
        for (k, tag), rec in sorted(out.items()):
            f.write(f'{k}\t{tag}\t{rec[0]:.0f}\t{rec[1]:.0f}\t' + '\t'.join(f'{x:.2f}' for x in rec[2:]) + '\n')
    tot = [sum(r[i] for r in out.values()) for i in range(2, 5)]
    print(f'logged states {len(rows)}, matched {len(out)}, unmatched {len(unmatched)}; countries {len(tag_of)}')
    print('other demand (pops, universities) in matched states: ' + ', '.join(f'{s} {t:.0f}' for s, t in zip(SERVICES, tot)))
    if unmatched: print('unmatched:', unmatched)
    if clamped:   # consumption below the funding formula: Urban Center short of staff, throughput or a step change
        print(f'consumption below the public formula (other set to 0) in {len(clamped)} cases, '
              f'shortfall {sum(p - d for _, _, d, p in clamped)}:', clamped[:20])
    print(f'wrote {a.out}')

if __name__ == '__main__':
    main()
