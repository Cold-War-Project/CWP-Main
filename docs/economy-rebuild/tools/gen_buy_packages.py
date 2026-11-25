"""Phase 5: buy packages for the services split (FP 6.1, 6.2).

Rerunnable: reads common/buy_packages/00_buy_packages.txt from the pristine commit, so the result never compounds.
  - popneed_media is renamed popneed_entertainment (conv_media.py renames the need itself).
  - popneed_healthcare, popneed_education and popneed_private_security take a share of each wealth level's
    package; every other entry of that level is scaled down by the same factor, so the package total (the cost
    of the level, which sets standard of living) is unchanged within rounding [default].
  - popneed_digital takes DIGITAL_SHARE of popneed_communication (both buy telecommunications until
    digital_services is produced, so 1946 demand does not move) [default].
Shares are FP 6.2's shape (high/medium/small as fractions of the package): the numbers are [default], to be
calibrated in phase 12 (FP 45.2 step 2).
Usage: python gen_buy_packages.py --mod <mod root> --pristine <commit> [--dry]
"""
import argparse, re, subprocess

PATH = 'common/buy_packages/00_buy_packages.txt'
DIGITAL_SHARE = 0.5

def ramp(w, pts):
    """piecewise-linear share over wealth level w; pts = [(w, share), ...] ascending; flat beyond the ends"""
    if w <= pts[0][0]: return pts[0][1]
    for (w0, s0), (w1, s1) in zip(pts, pts[1:]):
        if w <= w1: return s0 + (s1 - s0) * (w - w0) / (w1 - w0)
    return pts[-1][1]

# FP 6.2: healthcare 0 at SoL 1-5, small 6-12, medium 13-20, medium-high 21-30, high 31+
SHARES = {
    'popneed_healthcare':       [(5, 0.0), (12, 0.02), (20, 0.04), (30, 0.06), (40, 0.08)],
    'popneed_education':        [(5, 0.0), (12, 0.015), (20, 0.03), (30, 0.04)],
    'popneed_private_security': [(20, 0.0), (30, 0.01), (40, 0.02)],
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--pristine', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    src = subprocess.run(['git', '-C', a.mod, 'show', f'{a.pristine}:{PATH}'], capture_output=True, check=True).stdout.decode('utf-8-sig')
    src = src.replace('\r\n', '\n')
    out, report = [], []
    pos = 0
    for m in re.finditer(r'(?ms)^wealth_(\d+) = \{\n(.*?)^\}\n', src):
        out.append(src[pos:m.start()]); pos = m.end()
        w, body = int(m.group(1)), m.group(2)
        ps = re.search(r'political_strength = ([\d.]+)', body).group(1)
        goods = [(k.replace('popneed_media', 'popneed_entertainment'), int(v)) for k, v in re.findall(r'(popneed_\w+) = (\d+)', body)]
        total = sum(v for _, v in goods)
        new = {k: ramp(w, pts) for k, pts in SHARES.items()}
        keep = 1.0 - sum(new.values())
        d = {k: round(v * keep) for k, v in goods}
        for k, s in new.items():
            if round(total * s) > 0: d[k] = round(total * s)
        if 'popneed_communication' in d:
            dig = round(d['popneed_communication'] * DIGITAL_SHARE)
            if dig > 0:
                d['popneed_communication'] -= dig; d['popneed_digital'] = dig
        d = {k: v for k, v in d.items() if v > 0}
        lines = ''.join(f'\t\t{k} = {v}\n' for k, v in d.items())
        out.append(f'wealth_{w} = {{\n\tpolitical_strength = {ps}\n\tgoods = {{\n{lines}\t}}\n}}\n')
        report.append((w, total, sum(d.values()), {k: d.get(k, 0) for k in list(SHARES) + ['popneed_digital', 'popneed_services']}))
    out.append(src[pos:])
    txt = ''.join(out)
    for w, t0, t1, d in report:
        if w in (1, 5, 10, 15, 20, 25, 30, 40, 50, 70, 99):
            print(f'wealth_{w:<3} total {t0:>8} -> {t1:>8}  ' + '  '.join(f'{k[8:]} {v}' for k, v in d.items()))
    worst = max(abs(t1 - t0) / t0 for _, t0, t1, _ in report)
    print(f'levels {len(report)}; largest change of a package total {worst:.2%}')
    if not a.dry:
        with open(f'{a.mod}/{PATH}', 'wb') as f:
            f.write(b'\xef\xbb\xbf' + txt.replace('\n', '\r\n').encode('utf-8'))   # the file is CRLF

if __name__ == '__main__':
    main()
