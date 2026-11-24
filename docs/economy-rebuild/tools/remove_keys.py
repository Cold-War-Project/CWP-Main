"""Remove top-level entries and localization lines of keys the rebuild removes (user's word given, R10-3).
Run conv_refs_report.py first: only keys with no remaining reference may be removed. Idempotent.

Usage: python remove_keys.py --mod <mod root> --set <name> [--dry]
"""
import argparse, os, re

OLD = ['iron', 'copper', 'lead', 'bauxite', 'sulfur']
MINES = ['iron', 'copper', 'lead', 'bauxite', 'gold', 'sulfur']
SETS = {
    'mining': {
        # file: top-level keys to remove (with an optional keyword prefix such as REPLACE_OR_CREATE:)
        'entries': {
            'common/goods/00_goods.txt': OLD,
            'common/modifier_type_definitions/cwp_goods_modifier_types.txt':
                [f'goods_{io}_{g}_{k}' for g in OLD for io in ('input', 'output') for k in ('add', 'mult')],
            'common/modifier_type_definitions/cwp_building_modifier_types.txt': [f'building_{m}_mine_throughput_add' for m in MINES],
        },
        # localization line keys to remove, in every mod .yml
        'loc': [f'goods_{io}_{g}_{k}{d}' for g in OLD for io in ('input', 'output') for k in ('add', 'mult') for d in ('', '_desc')] +
               [f'bg_{m}_mining' for m in MINES] +
               [f'building_{m}_mine{s}' for m in MINES for s in ('', '_lens_option', '_discovered_resource', '_throughput_add', '_throughput_add_desc')],
    },
}

def remove_entries(t, keys):
    n = 0
    for k in keys:
        m = re.search(rf'^(?:[A-Z_]+:)?{re.escape(k)}\s*=\s*\{{', t, re.M)
        if not m: continue
        i, d = m.end() - 1, 0
        while True:
            c = t[i]
            if c == '#': i = t.index('\n', i); continue
            if c == '{': d += 1
            elif c == '}':
                d -= 1
                if d == 0: break
            i += 1
        s = m.start()
        e = t.find('\n', i); e = len(t) if e < 0 else e + 1          # end of the closing line
        blank = re.match(r'[ \t]*\r?\n', t[e:])                      # and one blank line after it
        if blank: e += blank.end()
        t = t[:s] + t[e:]; n += 1
    return t, n

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--set', required=True)
    ap.add_argument('--dry', action='store_true'); a = ap.parse_args(); S = SETS[a.set]
    for rel, keys in S['entries'].items():
        p = os.path.join(a.mod, rel); raw = open(p, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf')
        t, n = remove_entries(raw.decode('utf-8-sig'), keys)
        print(f'{rel}: {n} entries removed')
        if n and not a.dry: open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
    rx = re.compile(r'^\s*(' + '|'.join(map(re.escape, S['loc'])) + r')(?::\d*)?\s*:?\s*"[^\n]*\n?', re.M)
    rx = re.compile(r'^[ \t]*(?:' + '|'.join(map(re.escape, S['loc'])) + r'):\d*[ \t]*"[^\n]*(?:\r?\n|$)', re.M)
    for d, dirs, files in os.walk(os.path.join(a.mod, 'localization')):
        for f in files:
            if not f.endswith('.yml'): continue
            p = os.path.join(d, f); raw = open(p, 'rb').read(); t = raw.decode('utf-8-sig')
            new, n = rx.subn('', t)
            if not n: continue
            body = [ln for ln in new.splitlines() if ln.strip() and not ln.strip().startswith('#')]
            rel = os.path.relpath(p, a.mod)
            if body == ['l_english:']:
                print(f'{rel}: {n} lines removed; file now empty, deleted')
                if not a.dry: os.remove(p)
            else:
                print(f'{rel}: {n} lines removed')
                if not a.dry: open(p, 'wb').write(b'\xef\xbb\xbf' + new.encode('utf-8'))

if __name__ == '__main__':
    main()
