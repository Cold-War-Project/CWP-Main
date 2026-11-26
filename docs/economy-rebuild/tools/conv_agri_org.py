"""History chain step 'agri_org' (phase 7e, Module A; design docs/economy-rebuild/designs/phase7e.md).

Every farm, plantation and ranch entry of the 1946 history gets the Farm Organization PM its owner's 1946 laws allow
(land law, and Cooperative Ownership for smallholdings: none in 1946 [default], so Smallholdings), and on farmer-run
farms (Tenant Farms, Smallholdings) each standard mechanization PM becomes its small-farm twin. Owners without a country
history file are skipped and printed (the engine picks the valid PM under its default laws). Laws are read from the
pristine commit (starting-law packages, then the country file's own activate_law lines, later ones winning).
Adds no entries and no ownership entries; prints totals and a strip-and-compare check.
"""
import os, re, subprocess, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from conv_mines import read, write, blocks, match_brace
import conv_agri, gen_agri, gen_agri_org
from gen_mines import git_show

PRISTINE = None   # set by chain.py
LAND = set(gen_agri_org.LAND_LAWS)
FARMS = {f'building_{c}_farm' for c in gen_agri.CROPS}
PLANTS = {f'building_{p}_plantation' for p in gen_agri_org.PLANTATIONS} | {'building_vineyard'}
RANCH = {'building_livestock_ranch'}

def laws_by_tag(mod):
    eff_text = git_show(mod, PRISTINE, 'common/scripted_effects/00_starting_law_packages.txt')
    eff = {}
    for s, o, c, k in blocks(eff_text, r'effect_starting_laws_\w+'):
        body = eff_text[o + 1:c]
        eff[k] = re.findall(r'(?:activate_law\s*=\s*law_type:(\w+))|(?:\b(effect_starting_laws_\w+)\s*=\s*yes)', body)
    def expand(name, seen=()):
        out = []
        for law, call in eff.get(name, []):
            if law: out.append(law)
            elif call and call not in seen: out += expand(call, seen + (name,))
        return out
    files = subprocess.run(['git', '-C', mod, 'ls-tree', '--name-only', f'{PRISTINE}:common/history/countries'],
                           capture_output=True, check=True).stdout.decode('utf-8').split('\n')
    tags = {}
    for f in files:
        if not f.endswith('.txt'): continue
        t = git_show(mod, PRISTINE, f'common/history/countries/{f}')
        for m0 in re.finditer(r'\b(c:\w+)\s*\??=\s*\{', t):   # history files use 'c:TAG ?= {'
            k = m0.group(1); o = m0.end() - 1; c = match_brace(t, o)
            body = t[o + 1:c]
            laws = []
            for m in re.finditer(r'(?:activate_law\s*=\s*law_type:(\w+))|(?:\b(effect_starting_laws_\w+)\s*=\s*yes)', body):
                laws += [m.group(1)] if m.group(1) else expand(m.group(2))
            land = [l for l in laws if l in LAND]
            if land or k[2:] not in tags:   # an inner 'c:X ?= { }' block in another file must not erase a law
                tags[k[2:]] = (land[-1] if land else None, 'law_cooperative_ownership' in laws)
    return tags

def org_of(land):
    if land in gen_agri_org.ESTATE_LAWS: return 'estates'
    return {'law_tenant_farmers': 'tenant_farms', 'law_commercialized_agriculture': 'agribusiness',
            'law_peasant_proprietorship': 'smallholdings', 'law_homesteading': 'smallholdings',
            'law_collectivized_agriculture': 'collective_farms'}[land]

def run(work, mod):
    assert PRISTINE, 'run through chain.py'
    laws = laws_by_tag(mod)
    mech_keys = {k for _, (_, pms) in gen_agri.MECH.items() for k, *_ in pms if k != 'pm_manual_harvesting'}
    hb = os.path.join(work, 'common/history/buildings')
    files = [f for f in sorted(os.listdir(hb)) if f.endswith('.txt')]
    texts = {f: read(os.path.join(hb, f)) for f in files}
    assert not any('_org_' in t for t, _ in texts.values()), 'run from the pristine copy (chain.py)'
    before = {f: texts[f][0] for f in files}
    stats = defaultdict(lambda: [0, 0]); skipped = defaultdict(int); remap = defaultdict(int)
    jobs = defaultdict(float)
    for f in files:
        t, bom = texts[f]
        out, pos = [], 0
        for ss, so, sc, sk in blocks(t, r's:STATE_\w+'):
            for rs, ro, rc, rk in blocks(t, r'region_state:\w+', so + 1, sc):
                tag = rk.split(':')[1]
                for bs, bo, bc, bk in blocks(t, r'create_building', ro + 1, rc):
                    body = t[bo:bc + 1]
                    b = re.search(r'\bbuilding\s*=\s*"?(\w+)', body).group(1)
                    cls = 'farm' if b in FARMS else 'plantation' if b in PLANTS else 'ranch' if b in RANCH else None
                    if not cls: continue
                    lv = conv_agri.entry_levels(body)
                    if tag not in laws or not laws[tag][0]:
                        skipped[tag] += 1; continue
                    org = org_of(laws[tag][0])
                    new = add_first(body, f'pm_{cls}_org_{org}')
                    if cls == 'farm' and org in ('tenant_farms', 'smallholdings'):
                        for k in mech_keys:
                            if f'"{k}"' in new:
                                new = new.replace(f'"{k}"', f'"{k}_small_farm"'); remap[k] += lv
                        if org: jobs['laborers to farmers'] += lv * 1500
                    stats[(cls, org)][0] += 1; stats[(cls, org)][1] += lv
                    out.append(t[pos:bo]); out.append(new); pos = bc + 1
        out.append(t[pos:])
        write(os.path.join(hb, f), ''.join(out), bom)
        texts[f] = (''.join(out), bom)
    print('  Farm Organization in 1946 history (entries / levels):')
    for (cls, org), (n, lv) in sorted(stats.items()): print(f'    {cls:10s} {org:17s} {n:5d} / {lv:6d}')
    print(f'  mechanization remapped to small-farm twins: ' + ', '.join(f'{k} {v}' for k, v in sorted(remap.items())) + ' levels')
    print(f'  farm jobs moved from laborers to farmers (full staffing): {jobs["laborers to farmers"]:.0f}')
    print(f'  skipped (owner without a land law in its history): ' + ', '.join(f'{k} {v}' for k, v in sorted(skipped.items())))
    for f in files:
        x = re.sub(r' ?"pm_(?:farm|plantation|ranch)_org_\w+"', '', texts[f][0]).replace('_small_farm"', '"')
        x = re.sub(r'activate_production_methods=\{\s*\}', 'activate_production_methods={ }', x)
        y = re.sub(r'activate_production_methods=\{\s*\}', 'activate_production_methods={ }', before[f])
        # entries that had no activate_production_methods line got one: drop those
        x = re.sub(r'\n[ \t]*activate_production_methods=\{ \}', '', x); y = re.sub(r'\n[ \t]*activate_production_methods=\{ \}', '', y)
        assert x.split() == y.split(), f'strip-and-compare failed in {f}'
    print('  strip-and-compare: only organization PMs and small-farm twins changed')

def add_first(body, pm):
    m = re.search(r'activate_production_methods\s*=\s*\{', body)
    if m: return body[:m.end()] + f' "{pm}"' + body[m.end():]
    i = body.rindex('}'); nl = body.rfind('\n', 0, i); ind = body[nl + 1:i]
    return body[:nl] + f'\n{ind}\tactivate_production_methods={{ "{pm}" }}\n{ind}' + body[i:]
