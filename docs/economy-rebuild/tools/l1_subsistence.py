"""Phase 12, lever L1 (GDP doc 6.2, 12; FP 45.3; decision G2): subsistence goods output x FACTOR.

Every `goods_output_<good>_add` line in common/production_methods/12_subsistence.txt is multiplied by FACTOR and marked
`# phase 12 L1 xF (was N)`; the balance comment of the same block gets its output amounts and total multiplied and the
mark ' [L1 xF]'. `building_subsistence_output_add` (not a good, not in GDP) is left alone. Idempotent: marked lines are
skipped, so rerunning changes nothing; to change the factor, restore the file from git and rerun.

Why x2: with the 1946 history of this branch, the GDP model (gdp-calibration/) gives a typical country error of x1.87
at x1, x1.80 at x1.5, x1.76 at x2, x1.74 at x2.5 and x2.16 at x3 (2026-11-28, before L3). FP 45.3 says x2 to x3.
Usage: python l1_subsistence.py --mod <mod root> [--dry]
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reprice

FACTOR = 2
MARK = f'# phase 12 L1 x{FACTOR}'
CMARK = f' [L1 x{FACTOR}]'
LINE = re.compile(r'^(\t+goods_output_\w+_add = )(-?[\d.]+)(.*)$')

def num(x):
    return str(int(x)) if x == int(x) else f'{x:.4f}'.rstrip('0').rstrip('.')

def scale_comment(l):
    if CMARK in l: return l
    head, body = l.split('# balance:', 1)
    parts = body.split(';')
    a, b = reprice.side(parts[0]), reprice.side(parts[1])
    if not b or b[3] is None or not b[2]: return l   # 'outputs 0 (none)': nothing was doubled (review)
    kind, tot, ts, tt, tail = b
    terms = ' + '.join(f'{g} {num(float(x) * FACTOR)}x{c}' for g, x, c in ts)
    parts[1] = f' {kind} {reprice.fmt(float(tot) * FACTOR, tot)} ({terms}){tail}'
    return head + '# balance:' + ';'.join(parts) + CMARK

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    p = os.path.join(a.mod, 'common/production_methods/12_subsistence.txt')
    raw = open(p, 'rb').read(); crlf = b'\r\n' in raw
    lines = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n')
    n = c = 0
    for i, l in enumerate(lines):
        m = LINE.match(l)
        if m and MARK not in l:
            rest = m.group(3).rstrip()
            lines[i] = f'{m.group(1)}{num(float(m.group(2)) * FACTOR)}{rest}\t{MARK} (was {m.group(2)})'
            n += 1
        elif '# balance:' in l and CMARK not in l and 'outputs' in l:
            nl = scale_comment(l)
            if nl != l: lines[i] = nl; c += 1
    print(f'subsistence outputs x{FACTOR}: {n} lines, {c} balance comments')
    if not a.dry and (n or c):
        s = '\n'.join(lines)
        if crlf: s = s.replace('\n', '\r\n')
        open(p, 'wb').write(b'\xef\xbb\xbf' + s.encode('utf-8'))

if __name__ == '__main__':
    main()
