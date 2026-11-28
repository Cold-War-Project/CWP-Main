"""Apply a fit_urbanization.py printout to the building-group urbanization values (phase 12c, FP 45.2 step 1).

Reads the 'group  now  factor  proposed' table of a saved fit_urbanization.py output and sets
`urbanization = <proposed>` in common/building_groups/00_building_groups.txt for each group whose value the fit moves
by MIN_MOVE or more (a smaller move is within the fit's noise: phase 4b rule). The line's comment records the fit.
Keeps the file's BOM and CRLF line endings. Rerunnable: a group already at its proposed value is left alone.

Usage: python apply_group_fit.py --mod <mod root> --fit <saved fit output> --note "<what the fit was>" [--dry]
"""
import argparse, os, re

MIN_MOVE = 0.05
FILE = 'common/building_groups/00_building_groups.txt'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--fit', required=True); ap.add_argument('--note', required=True)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    prop = {}
    for line in open(a.fit, encoding='utf-8', errors='replace'):
        m = re.match(r'(bg_\w+)\s+(\d+)\s+([\d.]+)\s+(\d+)\s*$', line)
        if m: prop[m.group(1)] = (int(m.group(2)), int(m.group(4)), float(m.group(3)))
    if not prop: raise SystemExit(f'{a.fit}: no group table')
    p = os.path.join(a.mod, FILE)
    raw = open(p, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    t = raw.decode('utf-8-sig')
    nl = '\r\n' if '\r\n' in t else '\n'
    out, changed, cur = [], [], None
    for line in t.split(nl):
        m = re.match(r'^(bg_\w+)\s*=\s*\{', line)
        if m: cur = m.group(1)
        u = re.match(r'^(\s*)urbanization\s*=\s*(\d+)(.*)$', line)
        if u and cur in prop:
            now, new = int(u.group(2)), prop[cur][1]
            if now != prop[cur][0]:
                raise SystemExit(f'{cur}: file has {now}, the fit was made at {prop[cur][0]}: refit on the current values')
            # the rule is tested on the fit's factor, not on the value rounded to 10 (review 2026-11-28: rounding took two
            # factors of 1.03 and 0.97 to exactly 5%)
            if now and abs(prop[cur][2] - 1) >= MIN_MOVE:
                line = f'{u.group(1)}urbanization = {new}\t# {a.note} (was {now})'
                changed.append((cur, now, new))
        out.append(line)
    for g, o, n in changed: print(f'{g:30s} {o:6d} -> {n:6d}')
    print(f'{len(changed)} groups changed (moves under {MIN_MOVE:.0%} left alone)')
    if not a.dry and changed:
        data = nl.join(out).encode('utf-8')
        open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + data)
        print('written', FILE)

if __name__ == '__main__':
    main()
