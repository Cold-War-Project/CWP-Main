"""Phase 12, G1 (GDP doc section 9; spec 2.2 R9-2): goods base prices, and every '# balance:' comment that prices them.

Sets `cost` of the goods in PRICES in common/goods/00_goods.txt, then rewrites every production-method balance comment
whose inputs or outputs list one of those goods at its old price ('grain 3.125x20'): the term takes the new price, the
inputs and outputs totals are recomputed from the listed terms, and the weekly productivity (if given) is scaled by the
change in net value (output minus input), so its workforce basis is kept. Comment text after the productivity
('per 25,000 peasants', '(before services)') is kept. Idempotent: once no term carries an old price, nothing changes.

Generated production-method files are covered as well; their generators read costs from the goods file, so a rerun
writes the same numbers. Usage: python reprice.py --mod <mod root> [--dry]
"""
import argparse, os, re

PRICES = {'grain': (20, 22), 'professional_services': (90, 82)}   # good: (old, new); G1, decided 2026-11-24

TERM = re.compile(r'(\w+) (-?[\d.]+)x([\d.]+)')

def fmt(x, like):
    """format like the original number: integers stay integers, else up to the original's decimals (at least 2)"""
    if float(x) == int(x) and '.' not in like:
        return str(int(x))
    dec = max(2, len(like.split('.')[1]) if '.' in like else 0)
    s = f'{x:.{dec}f}'.rstrip('0').rstrip('.')
    return s

def side(text):
    """'inputs 280 (fertilizer 8x35)' or 'outputs 0' or 'outputs 900 (...) [note]' or 'outputs 25 country bureaucracy'
    -> (kind, total_str, terms [(good, amount_str, cost_str)], term_text or None, tail)"""
    m = re.match(r'(\s*)(inputs|outputs) (-?[\d.]+)(?: \(([^()]*)\))?(.*)$', text)
    if not m: return None
    tt = m.group(4)
    terms = [] if tt in (None, 'none') else [TERM.match(t.strip()) for t in tt.split(' + ')]
    if any(t is None for t in terms): return None
    return m.group(2), m.group(3), [(t.group(1), t.group(2), t.group(3)) for t in terms], tt, m.group(5)

def redo(line):
    head, body = line.split('# balance:', 1)
    parts = body.split(';')
    if len(parts) < 2: return line, False
    a, b = side(parts[0]), side(parts[1])
    if not a or not b: return line, False
    hit = any(g in PRICES and float(c) == PRICES[g][0] for _, _, ts, _, _ in (a, b) for g, _, c in ts)
    if not hit: return line, False
    def delta(ts):   # change of the side's total from the repriced terms only (keeps the original's rounding and non-goods)
        return sum(float(x) * (PRICES[g][1] - PRICES[g][0]) for g, x, c in ts if g in PRICES and float(c) == PRICES[g][0])
    def render(sd):
        kind, tot, ts, tt, tail = sd
        if tt is None:
            return f' {kind} {tot}{tail}'
        terms = [f'{g} {x}x{PRICES[g][1] if g in PRICES and float(c) == PRICES[g][0] else c}' for g, x, c in ts]
        return f' {kind} {fmt(float(tot) + delta(ts), tot)} ({" + ".join(terms) if terms else "none"}){tail}'
    old_net = float(b[1]) - float(a[1])
    new_net = old_net + delta(b[2]) - delta(a[2])
    out = [render(a), render(b)]
    for p in parts[2:]:
        m = re.match(r'(\s*weekly productivity(?: per worker removed)?) (-?[\d.]+)(.*)$', p)
        if m and old_net and '(before services)' not in m.group(3):   # that figure predates the service inputs (review)
            out.append(f'{m.group(1)} {float(m.group(2)) * new_net / old_net:.3f}{m.group(3)}')
        else:
            out.append(p)
    return head + '# balance:' + ';'.join(out), True

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    gp = os.path.join(a.mod, 'common/goods/00_goods.txt')
    raw = open(gp, 'rb').read(); crlf = b'\r\n' in raw
    t = raw.decode('utf-8-sig').replace('\r\n', '\n')
    for g, (old, new) in PRICES.items():
        m = re.search(rf'(?m)^{g} = \{{[^}}]*?\n\tcost = (\d+)', t)
        assert m, g
        if int(m.group(1)) == old:
            t = t[:m.start(1)] + str(new) + t[m.end(1):]
            print(f'{g}: cost {old} -> {new}')
        else:
            print(f'{g}: cost {m.group(1)} (unchanged)')
    if not a.dry:
        n = t.replace('\n', '\r\n') if crlf else t
        open(gp, 'wb').write(b'\xef\xbb\xbf' + n.encode('utf-8'))
    pdir = os.path.join(a.mod, 'common/production_methods'); total_n = 0
    for f in sorted(os.listdir(pdir)):
        p = os.path.join(pdir, f)
        raw = open(p, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf'); crlf = b'\r\n' in raw
        lines = raw.decode('utf-8-sig').replace('\r\n', '\n').split('\n'); n = 0; skipped = 0
        for i, l in enumerate(lines):
            if '# balance:' in l:
                nl, ch = redo(l)
                if ch: lines[i] = nl; n += 1
                elif any(f'{g} ' in l and f'x{o}' in l for g, (o, _) in PRICES.items()): skipped += 1
        if n or skipped:
            print(f'  {f}: {n} comments repriced' + (f', {skipped} not parsed (check by hand)' if skipped else ''))
        total_n += n
        if n and not a.dry:
            s = '\n'.join(lines)
            if crlf: s = s.replace('\n', '\r\n')
            open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + s.encode('utf-8'))
    print('comments repriced:', total_n)

if __name__ == '__main__':
    main()
