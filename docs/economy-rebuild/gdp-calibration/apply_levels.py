"""Apply lever L3: scale 1946 building levels of the tags in class 'scale' of plan_levels.csv.

Reads the pristine history from SOURCE (the backup taken before the first run) and writes the result to
DEST, so it is rerunnable and never compounds. Only the numbers after `levels=` / `level=` inside a
create_building block change; BOM and line endings are kept byte for byte. Rounding per ownership entry,
minimum 1, no entry removed. Groups as in plan_levels.py: manufacturing, urban facilities and power up
or down; plantations down only (farms, mines, oil: not at all, phase 12 review); everything else untouched.
Usage: python apply_levels.py SOURCE_DIR DEST_DIR [--dry]"""
import csv, json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = sys.argv[1], sys.argv[2]; DRY = '--dry' in sys.argv
M = json.load(open(os.environ.get('GDP_MODEL', os.path.join(HERE, 'model.json'))))
UP_DOWN = {'bg_manufacturing', 'bg_urban_facilities', 'bg_power'}
CAPPED_GROUPS = {'bg_renewable_power', 'bg_solar_power', 'bg_wind_power', 'bg_hydroelectric_power', 'bg_tidal_power', 'bg_biomass_power'}  # resource-capped: down only
DOWN_ONLY = {'bg_plantations'}   # phase 12: farms (bg_agriculture) left out: Module A's food security reads them, and a calibration cut
# would start a food crisis no player could see the cause of; mines and oil (bg_extraction, bg_fossil_fuels) left out (review):
# the cuts fell on exporters, and world supply of ferroalloys, coal and refined fuel dropped below demand (FP 22.4: 1.05)
FIXED = {'bg_skyscraper', 'bg_company_headquarter', 'bg_company_regional_headquarter', 'bg_manor_houses'}   # landmarks and owner buildings: never scaled

def root(g):
    for _ in range(10):
        p = M['bgs'].get(g)
        if not p: return g
        g = p
    return g

PLAN = {r['tag']: float(r['m_required']) for r in csv.DictReader(open(os.environ.get('PLAN_CSV', os.path.join(HERE, 'plan_levels.csv')), encoding='utf-8')) if r['cls'] in ('scale', 'scale_floor')}

def match_brace(t, i):
    """t[i] == '{'; return index of matching '}' (skips comments and strings)"""
    depth = 0; n = len(t)
    while i < n:
        c = t[i]
        if c == '#':
            j = t.find('\n', i); i = n if j < 0 else j; continue
        if c == '"':
            i = t.index('"', i + 1) + 1; continue
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return i
        i += 1
    raise ValueError('unbalanced')

RS = re.compile(r'region_state:([A-Z0-9_]+)\s*=\s*\{')
CB = re.compile(r'\bcreate_building\s*=\s*\{')
BLD = re.compile(r'\bbuilding\s*=\s*"?(building_\w+)"?')
LV = re.compile(r'\b(levels?)(\s*=\s*)(\d+)')
stats = collections.defaultdict(lambda: [0, 0])  # tag -> [levels before, after]

for fn in sorted(os.listdir(SRC)):
    if not fn.endswith('.txt'): continue
    raw = open(os.path.join(SRC, fn), 'rb').read()
    bom = raw[:3] == b'\xef\xbb\xbf'
    t = (raw[3:] if bom else raw).decode('utf-8')
    edits = []  # (start, end, replacement)
    for rm in RS.finditer(t):
        tag = rm.group(1)
        if tag not in PLAN: continue
        m = PLAN[tag]
        rs_open = rm.end() - 1; rs_close = match_brace(t, rs_open)
        pos = rs_open
        while True:
            cm = CB.search(t, pos, rs_close)
            if not cm: break
            cb_open = cm.end() - 1; cb_close = match_brace(t, cb_open); pos = cb_close
            body = t[cb_open:cb_close]
            bm = BLD.search(body)
            if not bm or bm.group(1) not in M['buildings']: continue
            grp = M['buildings'][bm.group(1)]['group']; r = root(grp)
            if grp in FIXED: continue
            up_ok = r in UP_DOWN and grp not in CAPPED_GROUPS
            if not (up_ok or ((r in DOWN_ONLY or grp in CAPPED_GROUPS) and m < 1)): continue
            for lm in LV.finditer(body):
                old = int(lm.group(3)); new = max(1, round(old * m))
                stats[tag][0] += old; stats[tag][1] += new
                if new != old:
                    a = cb_open + lm.start(3); edits.append((a, a + len(lm.group(3)), str(new)))
    if not DRY:  # every file is written, so DST is always a complete history
        for a, b, s in sorted(edits, reverse=True):
            t = t[:a] + s + t[b:]
        os.makedirs(DST, exist_ok=True)
        open(os.path.join(DST, fn), 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
    if edits: print(f'{fn}: {len(edits)} numbers changed')
missing = sorted(set(PLAN) - set(stats))
print(f'{len(stats)} tags scaled; plan tags with no scalable entry: {missing}')
for tag in sorted(stats, key=lambda x: -stats[x][0])[:15]:
    b, a = stats[tag]; print(f'  {tag}: scalable levels {b} -> {a} (m {PLAN[tag]:.2f})')
print('(dry run)' if DRY else 'written')
