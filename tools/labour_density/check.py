"""Static checks of the labour-density rule (judged spec section 6). Exit 1 on a failure.

  python3 -m tools.labour_density check [--base REF] [--report OUT.md]

On the tree:
  HEAD     every free-standing building in classes.tsv has its class headcount on the default PMs; resource-bound
           buildings sit in band
  BAND     VA a 1,000 workers (1946 history PMs, automation off) in the class band x0.7-1.4 (calibrated rows and ROUNDING_EXEMPT buildings exempt,
           reported)
  ADDON    every building with addon = yes has its class's pmg_labour_intensity_<class> group, ai_selection
           most_profitable, and the add-on's throughput t <= 0.5 x its extra laborers / class headcount (part 2;
           skipped while no group exists)
With --base (the tree before the rule), the static model (every history block x its PM recipes, tools/start_history
balance.Model):
  GOODS    world supply and building demand of every good within +-2% of --base (goods under 50 a week on both
           sides are listed, not judged)
  JOBS     jobs per country within +-5% of --base (countries under 100,000 jobs listed, not judged)
"""
from __future__ import annotations

import collections

from tools.start_history import parse as P
from tools.start_history.balance import Model
from .model import Data, history, extract_at
from . import rules as R
from .apply import plan

# PM number rounding (docs/agents/areas/pm-number-rounding.md): cement's rounded kilns may leave the class K band; reported, not failed
ROUNDING_EXEMPT = {"building_cement_plants"}
GOODS_TOL = 0.02
JOBS_TOL = 0.05


def country_jobs(data, rows):
    j = collections.Counter()
    for owner, state, b, lv, pms, *_ in rows:
        if b in data.bld and lv > 0:
            j[owner] += lv * data.combo_jobs(data.effective(b, pms))
    return j


def run(args):
    root = args.root
    data = Data(root)
    classes = R.load_classes()
    _, rows = history(root)
    out, fails = [], 0
    # HEAD and BAND on the tree's PMs, weighted by the --base history (the weights the rule was sized on; the
    # rescale's rounding shifts the tree's own weights a little)
    rows_w = history(root, args.base)[1] if args.base else rows
    pl = plan(data, rows_w, classes)
    out.append("## Class headcount and band (tree)\n")
    out.append("| building | class | kind | default jobs | VA a 1,000 workers | band | result |")
    out.append("|---|---|---|---:|---:|---|---|")
    for b, x in sorted(pl.items(), key=lambda kv: ("LMK".index(kv[1]["cls"]), kv[0])):
        lo, hi = R.band(x["cls"])
        res = []
        if x["kind"] == "free" and abs(x["jdef"] - R.HEADCOUNT[x["cls"]]) > 0.5:
            res.append("HEAD")
        inband = lo * 0.995 <= x["v"] <= hi * 1.005
        if not inband:
            res.append("BAND (calibrated: exempt)" if x["calibrated"] else
                       "BAND (rounding: exempt)" if b in ROUNDING_EXEMPT else "BAND")
        bad = [r for r in res if "exempt" not in r]
        fails += len(bad)
        out.append(f"| {b.replace('building_', '')} | {x['cls']} | {x['kind']} | {x['jdef']:g} | {x['v']:.0f} | "
                   f"{lo:.0f}-{hi:.0f} | {', '.join(res) or 'ok'} |")
    # ADDON
    groups = {c: f"pmg_labour_intensity_{c.lower()}" for c in "LMK"}
    if any(g in data.pmg for g in groups.values()):
        out.append("\n## Labour-intensive methods group\n")
        for b, c in sorted(classes.items()):
            if c["addon"] != "yes":
                if any(g in data.bld[b]["pmgs"] for g in groups.values()):
                    out.append(f"- FAIL {b}: has a labour-intensity group but addon = no"); fails += 1
                continue
            g = groups[c["class"]]
            if g not in data.bld[b]["pmgs"]:
                out.append(f"- FAIL {b}: no {g}"); fails += 1
        for c, g in groups.items():
            if g not in data.pmg:
                out.append(f"- FAIL {g} missing"); fails += 1
                continue
            if (data.pmg_ai.get(g) or "most_profitable") != "most_profitable":
                out.append(f"- FAIL {g}: ai_selection {data.pmg_ai.get(g)}"); fails += 1
            for p in data.pmg[g][1:]:
                d = data.pm[p]
                lam = d["emp"].get("laborers", 0) / R.HEADCOUNT[c]
                ok = d["thr"] <= 0.5 * lam + 1e-9 and not d["in"] and not d["out"] and not d["techs"]
                out.append(f"- {g} {p}: +{d['emp'].get('laborers', 0):g} laborers (lambda {lam:.2f}), throughput "
                           f"{d['thr']:g} (cap {0.5 * lam:.3f}){'' if ok else ' FAIL'}")
                fails += 0 if ok else 1
    # GOODS and JOBS against --base
    if args.base:
        td = extract_at(root, args.base)
        files0 = P.parse_all_at(root, args.base)
        files1 = P.parse_all(root)
        m0, m1 = Model(td.name, files0), Model(root, files1)
        S0, D0 = m0.flows()
        S1, D1 = m1.flows()
        out.append(f"\n## Start goods, static model, against {args.base}\n")
        out.append("| good | supply before | after | x | building demand before | after | x | s/d before | after | result |")
        out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for g in sorted(set(S0) | set(D0) | set(S1) | set(D1)):
            s0, s1, d0, d1 = S0[g], S1[g], D0[g], D1[g]
            small = max(s0, s1) < 50 and max(d0, d1) < 50
            xs = s1 / s0 if s0 else float("inf") if s1 else 1.0
            xd = d1 / d0 if d0 else float("inf") if d1 else 1.0
            bad = [k for k, x, a in (("supply", xs, max(s0, s1)), ("demand", xd, max(d0, d1)))
                   if a >= 50 and abs(x - 1) > GOODS_TOL]
            if not small:
                fails += len(bad)
            sd0 = s0 / d0 if d0 else float("nan")
            sd1 = s1 / d1 if d1 else float("nan")
            out.append(f"| {g} | {s0:,.0f} | {s1:,.0f} | {xs:.3f} | {d0:,.0f} | {d1:,.0f} | {xd:.3f} | {sd0:.2f} | {sd1:.2f} | "
                       f"{'listed (small)' if small else ('FAIL ' + ' '.join(bad)) if bad else 'ok'} |")
        d0 = Data(td.name)
        _, rows0 = history(root, args.base)
        j0, j1 = country_jobs(d0, rows0), country_jobs(data, rows)
        tot0, tot1 = sum(j0.values()), sum(j1.values())
        out.append(f"\n## Jobs per country against {args.base}\n")
        out.append(f"World: {tot0 / 1e6:.2f}M -> {tot1 / 1e6:.2f}M ({tot1 / tot0 - 1:+.2%}).\n")
        out.append("| country | jobs before (M) | after (M) | change | result |")
        out.append("|---|---:|---:|---:|---|")
        for t in sorted(set(j0) | set(j1), key=lambda t: -j0.get(t, 0)):
            a, b = j0.get(t, 0), j1.get(t, 0)
            ch = b / a - 1 if a else 0.0
            small = max(a, b) < 100000
            bad = not small and abs(ch) > JOBS_TOL
            fails += bad
            out.append(f"| {t} | {a / 1e6:.3f} | {b / 1e6:.3f} | {ch:+.1%} | {'FAIL' if bad else 'listed (small)' if small else 'ok'} |")
    out.insert(0, f"# Labour-density static check: {fails} failure(s)\n")
    text = "\n".join(out)
    if args.report:
        open(args.report, "w").write(text + "\n")
    print(text)
    return 1 if fails else 0
