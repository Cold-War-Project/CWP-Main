import math, sys, json
from gdp import *
from targets import load
T = load()
def table(price, label, out=sys.stdout):
    rows = []
    for tags, (tgt, src) in T.items():
        sec, jobs, sw, pop = country(tags)
        g, by = gdp(sec, price)
        rows.append((tags, tgt, g, by, jobs, sw, pop))
    good = [r for r in rows if r[2] > 0]
    # scale fitted in log space (geometric mean), population-weighted
    W = sum(math.log(r[6]) for r in good)
    lk = sum(math.log(r[6]) * (math.log(r[1]) - math.log(r[2])) for r in good) / W
    k = math.exp(lk)
    print(f"== {label}: 1 game money = {k:,.0f} 2011 int$", file=out)
    print(f"{'tags':18}{'pop M':>7}{'GDP game M':>11}{'pc model':>9}{'pc hist':>9}{'ratio':>7}  agri/ind/serv  wf-staffed", file=out)
    errs = []
    for tags, tgt, g, by, jobs, sw, pop in sorted(rows, key=lambda r: -r[1]):
        pcg = g / pop * k; pch = tgt / pop
        tot = sum(by.values()) or 1
        sh = "/".join(f"{by.get(s,0)/tot:.0%}" for s in ('agri', 'industry', 'services'))
        r = pcg / pch if pcg > 0 else float('nan')
        if pcg > 0: errs.append((math.log(r), math.log(pop)))
        print(f"{'+'.join(tags):18}{pop/1e6:7.1f}{g/1e6:11.1f}{pcg:9.0f}{pch:9.0f}{r:7.2f}  {sh:16}", file=out)
    rms = (sum(e*e*w for e, w in errs) / sum(w for e, w in errs)) ** .5
    within = sum(1 for e, w in errs if abs(e) < math.log(1.5)) / len(errs)
    print(f"pop-log-weighted RMS log error {rms:.3f} (x{math.exp(rms):.2f});  within x1.5: {within:.0%};  nonpositive GDP: {len(rows)-len(good)}", file=out)
    return k, rms
if __name__ == '__main__':
    table(BASE, 'current prices')
