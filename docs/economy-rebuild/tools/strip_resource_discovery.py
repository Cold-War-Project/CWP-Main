"""Phase 1: remove the mine sections of the mod's yearly resource discovery (ported from dev), which the
deposit growth of FP 21 replaces for all seven mine types. Oil and gas keep it (FP 21.6). Idempotent.
Usage: python strip_resource_discovery.py --mod <mod root> [--dry]
"""
import argparse, os, re

MINES = ['bauxite', 'coal', 'copper', 'gold', 'iron', 'lead', 'rare_earth_elements', 'sulfur', 'uranium']
LABELS = ['Bauxite', 'Coal', 'Copper', 'Gold', 'Iron', 'Lead', 'Rare Earth Elements', 'Sulfur', 'Uranium']

def close(t, o):
    d, i = 0, o
    while True:
        c = t[i]
        if c == '#': i = t.index('\n', i); continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return i
        i += 1

def cut(t, m):
    """remove the block whose header match m ends at '{', from its line start to the end of its closing line"""
    s = t.rfind('\n', 0, m.start()) + 1
    c = close(t, m.end() - 1)
    e = t.find('\n', c); e = len(t) if e < 0 else e + 1
    b = re.match(r'[ \t]*\r?\n', t[e:])
    return t[:s] + t[e + (b.end() if b else 0):]

def strip(t, kind):
    n = 0
    if kind == 'on_actions':
        for lab in LABELS:
            m = re.search(rf'\bif\s*=\s*\{{[ \t]*#[ \t]*{re.escape(lab)}[ \t]*\r?\n', t)
            if m:
                m2 = re.compile(r'\{').search(t, m.start())
                class M: pass
                mm = M(); mm.start = lambda: m.start(); mm.end = lambda: m2.end()
                t = cut(t, mm); n += 1
        t = re.sub(r'^# (?:' + '|'.join(map(re.escape, LABELS)) + r')(?:[ \t]+-[^\n]*)?\r?\n', '', t, flags=re.M)
    else:
        for g in MINES:
            for m in list(re.finditer(rf'^{g}_resource_discovery_add_levels?(?:_value)?\s*=\s*\{{', t, re.M))[::-1]:
                t = cut(t, m); n += 1
            t, k = re.subn(rf'^{g}_resource_discovery_add_level_amount\s*=[^\n]*\r?\n', '', t, flags=re.M); n += k
    return t, n

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    for rel, kind in (('common/on_actions/cwp_resource_discovery_on_actions.txt', 'on_actions'),
                      ('common/scripted_effects/cwp_resource_discovery_effects.txt', 'effects'),
                      ('common/script_values/cwp_resource_discovery_values.txt', 'values')):
        p = os.path.join(a.mod, rel); raw = open(p, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf')
        t, n = strip(raw.decode('utf-8-sig'), kind)
        print(f'{rel}: {n} removed')
        if n and not a.dry: open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))

if __name__ == '__main__':
    main()
