"""Step 0(a): wage bill against value added, by class, from 1946 saves.

  python3 -m tools.labour_density calibrate SAVE [SAVE ...] --rev REV
  python3 -m tools.labour_density margins SAVE      (addon.py's MARGIN: see margins())

REV is the commit the saves were made from: its production methods give each building's job mix (the save keeps
only the headcount). Units: a worker's weekly wage is salary_rate / 10,000 x the pop type's wage_weight (checked
against the budget's government_wages for construction: the ratio is the sector's mean wage weight, 1.1-1.6).
VA at base prices = outputs minus inputs at common/goods cost (as econ_bench); VA at market = goods_sales - goods_cost.
"""
from __future__ import annotations

import collections
import io
import os
import re
import statistics
import subprocess
import tarfile
import tempfile

from tools.econ_bench import save as S
from .model import Data
from .rules import load_classes


def data_at(root, rev):
    blob = subprocess.run(["git", "-C", root, "archive", rev, "common/production_methods", "common/production_method_groups",
                           "common/buildings", "common/building_groups", "common/goods", "common/pop_types"],
                          capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory(dir=os.environ.get("LD_TMP")) as td:
        tarfile.open(fileobj=io.BytesIO(blob)).extractall(td, filter="data")
        from tools.econ_bench.sectors import goods_list
        d = Data(td)
        d.goods_ids = {i: c for i, (_, c) in enumerate(goods_list(td))}   # save goods ids at that build
        return d


def buildings(path, data):
    text = S.read_text(path)
    date = text.split("date=", 1)[1].split("\n", 1)[0]
    owner = {sid: S.field(b, "country") for sid, b in S.db_entries(S.top_section(text, "states"))}
    tag = {cid: S.field(b, "definition") for cid, b in S.db_entries(S.top_section(text, "country_manager"))}
    goods = data.goods_ids
    out = []
    for _, b in S.db_entries(S.top_section(text, "building_manager")):
        bt = S.field(b, "building")
        c = owner.get(S.field(b, "state", default=""))
        if not bt or c not in tag:
            continue
        people = S.fnum(b, "previous_staffing")
        lv = S.fnum(b, "levels")
        og = S.sub_block(b, "output_goods")
        ob = sum(float(q) * (goods.get(int(g)) or 0) for g, q in re.findall(r"(\d+)=\{\s*value=([\d.]+)", og))
        ib = sum(float(q) * (goods.get(int(g)) or 0) for g, q in
                 re.findall(r"(\d+)=\{\s*value=([\d.]+)", S.sub_block(b, "input_goods")))
        pms = re.search(r"^\tproduction_methods=\{([^}]*)\}", b, re.M)
        pms = pms.group(1).replace('"', "").split() if pms else []
        emp = collections.Counter()
        for p in pms:
            if p in data.pm:
                emp.update(data.pm[p]["emp"])
        tot = sum(v for v in emp.values() if v > 0)
        ww = (sum(max(0, v) * data.ww.get(t, 1.0) for t, v in emp.items()) / tot) if tot else 1.0
        sr = S.fnum(b, "salary_rate")
        out.append({"tag": tag[c], "type": bt, "levels": lv, "people": people, "salary_rate": sr,
                    "wage": sr / 1e4 * people * ww, "lab_wage": sr / 1e4, "va_base": ob - ib,
                    "va_market": S.fnum(b, "goods_sales") - S.fnum(b, "goods_cost"), "ww": ww})
    return date, out, text


def gdp_per_capita(path):
    d = S.extract(path)
    return {t: (c["gdp_per_capita"] or 0.0, c["gdp"], c["population"]) for t, c in d["countries"].items()}


def run(args):
    root = args.root
    data = data_at(root, args.rev)
    classes = load_classes()
    lines = []
    for path in args.saves:
        date, rows, _ = buildings(path, data)
        gpc = gdp_per_capita(path)
        tags = [t for t in gpc if gpc[t][1] > 0]
        med = statistics.median(gpc[t][0] for t in tags)
        poor = {t for t in tags if gpc[t][0] < med}
        lines.append(f"## {os.path.basename(path)} ({date}), build {args.rev}\n")
        lines.append(f"Countries with GDP: {len(tags)}; median GDP per head {med:.4f}; below-median (poor) countries: {len(poor)}.\n")
        # W0: median laborer wage over poor countries (each country's staff-weighted salary_rate of its market buildings)
        cw = collections.defaultdict(lambda: [0.0, 0.0])
        for r in rows:
            if r["type"] in classes and r["people"] > 0:
                cw[r["tag"]][0] += r["lab_wage"] * r["people"]
                cw[r["tag"]][1] += r["people"]
        cwage = {t: a / b for t, (a, b) in cw.items() if b > 0}
        pw = sorted(cwage[t] for t in poor if t in cwage)
        rw = sorted(cwage[t] for t in cwage if t not in poor)
        w0 = statistics.median(pw)
        lines.append(f"**W0** (median over poor countries of the staff-weighted laborer wage, salary_rate / 10,000 a worker-week): "
                     f"**{w0:.4f}** (salary_rate {w0 * 1e4:.0f}); poor quartiles {pw[len(pw)//4]:.4f} / {pw[len(pw)*3//4]:.4f}, "
                     f"max {pw[-1]:.4f}; rich median {statistics.median(rw):.4f}.\n")
        # by class and band
        agg = collections.defaultdict(lambda: collections.Counter())
        bytype = collections.defaultdict(lambda: collections.Counter())
        for r in rows:
            k = classes.get(r["type"])
            if not k or r["people"] <= 0:
                continue
            band = "poor" if r["tag"] in poor else "rich"
            for key in ((k["class"], band), (k["class"], "all")):
                a = agg[key]
                a["wage"] += r["wage"]; a["va_base"] += r["va_base"]; a["va_market"] += r["va_market"]
                a["people"] += r["people"]; a["lab"] += r["lab_wage"] * r["people"]
            t = bytype[(r["type"], band)]
            t["wage"] += r["wage"]; t["va_base"] += r["va_base"]; t["va_market"] += r["va_market"]; t["people"] += r["people"]
        lines.append("| class | band | workers (M) | VA base / 1,000 workers | VA market / 1,000 | wage bill / 1,000 | laborer wage | omega base (wage/VA base) | omega market |")
        lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
        for c in "LMK":
            for band in ("poor", "rich", "all"):
                a = agg.get((c, band))
                if not a or not a["people"]:
                    continue
                p = a["people"]
                lines.append(f"| {c} | {band} | {p / 1e6:.2f} | {a['va_base'] / p * 1e3:.0f} | {a['va_market'] / p * 1e3:.0f} | "
                             f"{a['wage'] / p * 1e3:.1f} | {a['lab'] / p:.4f} | {a['wage'] / a['va_base']:.2f} | "
                             f"{(a['wage'] / a['va_market']) if a['va_market'] > 0 else float('nan'):.2f} |")
        lines.append("")
        lvl = {c: agg[(c, 'poor')] for c in "LMK"}
        lva = lvl["L"]["va_base"] / lvl["L"]["people"] if lvl["L"]["people"] else 0
        lines.append(f"Inversion test: poor-country L-class VA a worker (base prices) {lva:.4f} against the highest poor-country "
                     f"laborer wage {pw[-1]:.4f} and W0 {w0:.4f}; the L target 0.150. "
                     f"{'PASS: wages are below L-class VA per worker.' if pw[-1] < min(lva, 0.15) else 'FAIL: the ladder inverts.'}\n")
        lines.append("| building | band | workers (M) | VA base / 1,000 | wage / 1,000 | omega base | omega market |")
        lines.append("|---|---|---:|---:|---:|---:|---:|")
        for (bt, band), t in sorted(bytype.items()):
            p = t["people"]
            lines.append(f"| {bt.replace('building_', '')} | {band} | {p / 1e6:.2f} | {t['va_base'] / p * 1e3:.0f} | {t['wage'] / p * 1e3:.1f} | "
                         f"{(t['wage'] / t['va_base']) if t['va_base'] > 0 else float('nan'):.2f} | "
                         f"{(t['wage'] / t['va_market']) if t['va_market'] > 0 else float('nan'):.2f} |")
        lines.append("")
    out = "\n".join(lines)
    if args.report:
        open(args.report, "w").write(out)
    print(out)
    return 0


def margins(path):
    """The add-on's market margin a fully staffed level, by class, net of economy of scale (addon.py MARGIN).

    Over add-on-scope buildings with staff: sum of (goods_sales - goods_cost) / (1 + economy of scale) over the sum of
    `staffing` (the save's staffed-level count). Throughput t adds to the building's other throughput, so t yields
    t x the margin at throughput 1; observed margins carry economy of scale (+0.01 a level above the first, capped at
    20 levels; vanilla static modifier economy_of_scale). Other throughput sources (techs, laws) are not removed, so
    the result is an upper bound and the break-evens built on it slightly high. Per staffed level, not per worker,
    because the add-on's extra laborers are per level (automated levels run fewer jobs)."""
    from .rules import load_classes
    cl = load_classes()
    text = S.read_text(path)
    acc = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for _, b in S.db_entries(S.top_section(text, "building_manager")):
        bt = S.field(b, "building")
        if bt not in cl or cl[bt]["addon"] != "yes":
            continue
        sl, people = S.fnum(b, "staffing"), S.fnum(b, "previous_staffing")
        if sl <= 0 or people <= 0:
            continue
        eos = min(max(S.fnum(b, "levels") - 1, 0), 20) * 0.01
        a = acc[cl[bt]["class"]]
        va = S.fnum(b, "goods_sales") - S.fnum(b, "goods_cost")
        a[0] += sl; a[1] += va / (1 + eos); a[2] += va
    out = {}
    for c, (sl, net, gross) in acc.items():
        out[c] = dict(levels=sl, net=net / sl, gross=gross / sl)
    return out


def run_margins(args):
    m = margins(args.save)
    print(f"add-on margin a staffed level, {os.path.basename(args.save)}")
    for c in "LMK":
        if c in m:
            x = m[c]
            print(f"class {c}: {x['levels']:.0f} staffed levels, gross {x['gross']:.0f}, net of economy of scale {x['net']:.0f}")
    return 0
