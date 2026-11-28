"""Add the approved research additions (group A) to a staged history folder, in place.

Source: the first table of proposals/proposal_<TAG>.md (state | building | levels to add | PMs | owner | ...).
Decision 2026-11-24 ("core + city services"): every row is added except building_service_sectors outside
the major-city states in CITY. TRIM overrides single rows (state, building) -> levels after a later
correction. Where the tag already has that building in that state, its levels are raised (on the
ownership entry of the same owner type, else the first one); otherwise a new create_building block is
inserted in the tag's region_state block, in the file's own format.
Usage: python apply_additions.py STAGE_DIR [--dry]"""
import json, os, re, sys, collections
from histlib import read, write, newline, state_block, region_block, blocks, building_of, line_start, match_brace

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = sys.argv[1]; DRY = '--dry' in sys.argv
M = json.load(open(os.environ.get('GDP_MODEL', os.path.join(HERE, 'model.json'))))   # phase 12: the model of the history being edited
TAGS = os.environ['ADD_TAGS'].split(',') if os.environ.get('ADD_TAGS') else ['HND', 'THA', 'SPA', 'YUG', 'WAU', 'ETH']   # phase 12b: the approved tags
CITY = {'HND': {'STATE_WEST_BENGAL', 'STATE_BOMBAY', 'STATE_MADRAS', 'STATE_DELHI', 'STATE_PUNJAB', 'STATE_SINDH'},
        'THA': {'STATE_BANGKOK'}, 'SPA': {'STATE_NEW_CASTILE', 'STATE_CATALONIA'},
        'YUG': {'STATE_WESTERN_SERBIA', 'STATE_CROATIA'}, 'WAU': {'STATE_SENEGAL', 'STATE_IVORY_COAST'},
        'ETH': {'STATE_OROMIA'}}
TRIM = json.load(open(os.path.join(HERE, 'additions_trim.json'))) if os.path.exists(os.path.join(HERE, 'additions_trim.json')) else {}
OWNER = {'financial district': 'building_financial_district', 'manor house': 'building_manor_house', 'country': None}

def rows(tag):
    out = []; inside = False
    for line in open(os.path.join(HERE, 'proposals', f'proposal_{tag}.md'), encoding='utf-8'):
        if re.match(r'\|\s*state\s*\|\s*building\s*\|\s*levels to add', line): inside = True; continue
        if inside:
            if not line.startswith('|'): break
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            if not c[0].startswith('STATE_'): continue
            out.append(dict(state=c[0], b=c[1].strip('`'), n=int(re.match(r'\d+', c[2]).group()),
                            pms=[] if c[3].startswith('(') else c[3].split(), owner=c[4].lower()))  # '(default, ...)' = keep the existing block's PMs
    return out

def pm_ok(b, pms):
    groups = M['buildings'][b]['pmgs']
    return [p for p in pms if not any(p in M['pmgs'].get(g, []) for g in groups)]

# phase 12b (launch 2026-11-28): create_building fails in game when the owner lacks a technology the building or one of
# its methods needs ('India must have invented Telephone'). With ADD_TECHS (json: tag -> 1946 technologies) and ADD_DB
# (folders holding common/buildings and common/production_methods), such rows are skipped and listed, so the model
# counts only what the game creates.
TECHS = {k: set(v) for k, v in json.load(open(os.environ['ADD_TECHS'])).items()} if os.environ.get('ADD_TECHS') else None

def _unlocks(sub):
    need = {}
    for root in filter(None, os.environ.get('ADD_DB', '').split(os.pathsep)):
        d = os.path.join(root, 'common', sub)
        if not os.path.isdir(d): continue
        for f in os.listdir(d):
            if not f.endswith('.txt'): continue
            t = open(os.path.join(d, f), encoding='utf-8-sig', errors='replace').read()
            t = re.sub(r'#[^\n]*', '', t)
            for m in re.finditer(r'^(\w+)\s*=\s*\{', t, re.M):
                c = match_brace(t, m.end() - 1)
                u = re.search(r'\bunlocking_technologies\s*=\s*\{([^}]*)\}', t[m.end():c])
                if u: need.setdefault(m.group(1), set()).update(u.group(1).split())
    return need
NEED_B = _unlocks('buildings') if TECHS is not None else {}
NEED_PM = _unlocks('production_methods') if TECHS is not None else {}

CHAIN_RENAMED = {'building_skyscraper'}   # converted by a later chain step (conv_offices) into a building with other needs

def missing_techs(tag, b, pms):
    if TECHS is None: return set()
    # the building's own technologies only: a method the owner lacks does not stop create_building (two Yugoslav
    # shipyards on pm_refined_oil_propulsion, which needs automobiles, logged nothing in the run of 2026-11-28; the
    # engine presumably falls back to an allowed method, unverified). Methods are reported, not skipped.
    pm_lack = set().union(*[NEED_PM.get(p, set()) for p in pms]) - TECHS.get(tag, set()) if pms else set()
    if pm_lack: PM_NOTES.append(f'{tag} {b}: methods need {" ".join(sorted(pm_lack))}')
    return set(NEED_B.get(b, set())) - TECHS.get(tag, set())
PM_NOTES = []

def owner_block(ind, tag, state, owner, n, nl):
    t = OWNER[owner]
    if t is None:
        return f'{ind}\t\tcountry={{{nl}{ind}\t\t\tcountry="c:{tag}"{nl}{ind}\t\t\tlevels={n}{nl}{ind}\t\t}}{nl}'
    return (f'{ind}\t\tbuilding={{{nl}{ind}\t\t\ttype="{t}"{nl}{ind}\t\t\tcountry="c:{tag}"{nl}'
            f'{ind}\t\t\tlevels={n}{nl}{ind}\t\t\tregion="{state}"{nl}{ind}\t\t}}{nl}')

files = {f: read(os.path.join(DIR, f)) for f in sorted(os.listdir(DIR)) if f.endswith('.txt')}
summary = collections.Counter(); problems = []
for tag in TAGS:
    for r in rows(tag):
        key = f"{tag}|{r['state']}|{r['b']}"
        if r['b'] == 'building_service_sectors' and r['state'] not in CITY.get(tag, set()) and not os.environ.get('ADD_ALL_SERVICES'):   # phase 12b: option (b) adds them all
            summary[(tag, 'skipped services')] += r['n']; continue
        n = TRIM.get(key, r['n'])
        if n <= 0: summary[(tag, 'trimmed')] += r['n']; continue
        if r['b'] not in M['buildings']: problems.append(f'{key}: unknown building'); continue
        bad = pm_ok(r['b'], r['pms'])
        if bad: problems.append(f'{key}: PMs not in this building: {bad}'); continue
        if r['owner'] not in OWNER: problems.append(f'{key}: owner "{r["owner"]}"'); continue
        # find the file holding this tag in this state (or the state, or the tag)
        fname = next((f for f, (t, _) in files.items() if region_block(t, r['state'], tag)), None) \
            or next((f for f, (t, _) in files.items() if state_block(t, r['state'])), None) \
            or next((f for f, (t, _) in files.items() if f'region_state:{tag}' in t), None)
        t, bom = files[fname]; nl = newline(t)
        rb = region_block(t, r['state'], tag)
        if not rb:
            sb = state_block(t, r['state'])
            if not sb:  # new state block at the end of BUILDINGS={ }
                top = re.search(r'BUILDINGS\s*=\s*\{', t); close = match_brace(t, top.end() - 1)
                ins = line_start(t, close); t = t[:ins] + f'\ts:{r["state"]}={{{nl}\t}}{nl}' + t[ins:]
                sb = state_block(t, r['state'])
            ind = t[line_start(t, sb[0]):sb[0]] + '\t'
            ins = line_start(t, sb[2]); t = t[:ins] + f'{ind}region_state:{tag}={{{nl}{ind}}}{nl}' + t[ins:]
            rb = region_block(t, r['state'], tag)
        existing = [cb for cb in blocks(t, r'\bcreate_building', rb[1], rb[2]) if building_of(t, cb) == r['b']]
        # technology check for new blocks only: raised levels keep the entry the game already builds; skyscrapers become
        # office blocks (no technology) in step offices, so the pristine skyscraper's early_highrises does not apply
        lack = set() if existing or r['b'] in CHAIN_RENAMED else \
            missing_techs(tag, r['b'], r['pms'] or [M['pmgs'][g][0] for g in M['buildings'][r['b']]['pmgs']])
        if lack:
            summary[(tag, 'skipped: owner lacks a technology')] += n
            print(f'skipped {key} +{n}: {tag} lacks {" ".join(sorted(lack))} in 1946'); continue
        if existing:
            cb = existing[0]; body = t[cb[1]:cb[2]]
            want = OWNER[r['owner']]
            ents = list(re.finditer(r'(building|country)\s*=\s*\{', body))
            target = None
            for e in ents:
                eb = body[e.end() - 1:match_brace(body, e.end() - 1)]
                if 'levels' not in eb: continue
                if (want and f'"{want}"' in eb) or (not want and e.group(1) == 'country' and 'type=' not in eb):
                    target = e; break
            if target is None:
                target = next(e for e in ents if 'levels' in body[e.end() - 1:match_brace(body, e.end() - 1)])
            eo = cb[1] + target.end() - 1; ec = match_brace(t, eo)
            lm = re.search(r'\blevels\s*=\s*(\d+)', t[eo:ec])
            a = eo + lm.start(1); b = eo + lm.end(1)
            t = t[:a] + str(int(lm.group(1)) + n) + t[b:]
            summary[(tag, 'levels raised')] += n
        else:
            ind = t[line_start(t, rb[0]):rb[0]] + '\t'
            pms = ' '.join(f'"{p}"' for p in (r['pms'] or [M['pmgs'][g][0] for g in M['buildings'][r['b']]['pmgs']]))
            new = (f'{ind}create_building={{{nl}{ind}\tbuilding="{r["b"]}"{nl}{ind}\tadd_ownership={{{nl}'
                   + owner_block(ind, tag, r['state'], r['owner'], n, nl)
                   + f'{ind}\t}}{nl}{ind}\treserves=1{nl}{ind}\tactivate_production_methods={{ {pms} }}{nl}{ind}}}{nl}')
            ins = line_start(t, rb[2]); t = t[:ins] + new + t[ins:]
            summary[(tag, 'levels in new blocks')] += n
        files[fname] = (t, bom)
if not DRY:
    for f, (t, bom) in files.items(): write(os.path.join(DIR, f), t, bom)
for k in sorted(summary): print(k, summary[k])
for note in sorted(set(PM_NOTES)): print('note (new block, method the owner lacks):', note)
print('problems:', problems if problems else 'none'); print('(dry run)' if DRY else 'written')
