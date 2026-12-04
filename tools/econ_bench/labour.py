"""Labour density metrics (docs/agents/areas/labour-density.md): jobs and value added a worker by factor-intensity
class, and the labor-intensive methods add-on's adoption by GDP per head.

  python3 -m tools.econ_bench labour <out dir | save.v3> [--tags USA,JAP,...]

Per sample (each run's saves, or one save):
  - jobs by sector (primary / secondary / tertiary) and by class (L / M / K from tools/labour_density/classes.tsv;
    "other" = every other building with staff);
  - value added a 1,000 workers by class at base prices (outputs minus inputs at common/goods cost), world and by
    GDP-per-head half (the class ladder L < M < K should hold in both);
  - add-on adoption: levels running pm_labour_intensive_methods_* over the levels of the buildings that have the
    group, by class and GDP-per-head quartile (the rule's test: L adopted in the poor half, dropped in the top
    quartile, K below L everywhere);
  - per country and class: adoption share and the laborer wage (staff-weighted salary_rate / 10,000), and the turning
    point: the first sample at which a country's adoption of a class falls below 50% after being 50% or more (the
    Lewis turning point by class; the rule predicts K first, then M, then L).
Saves from builds without the add-on read 0 adoption; jobs and VA by class still apply.
"""
from __future__ import annotations

import collections
import statistics
from pathlib import Path

from .sectors import building_sectors

TAGS = ["USA", "GBR", "FRA", "JAP", "RUS", "ITA", "BRZ", "HND", "MEX", "STK", "ROC", "PRC", "TUR", "EGY", "IDS", "PAK"]


def classes():
    from tools.labour_density.rules import load_classes
    return {b: (x["class"], x["addon"] == "yes") for b, x in load_classes().items()}


def _quartile(v, cuts):
    return sum(v > c for c in cuts)


def sample_metrics(s, cls):
    sect = building_sectors()
    jobs_sector, jobs_class = collections.Counter(), collections.Counter()
    va = collections.defaultdict(lambda: collections.Counter())      # (class, half) -> {va, jobs}
    adopt = collections.defaultdict(lambda: collections.Counter())   # (class, quartile) -> {addon, levels}
    per = {}
    gpc = {t: c.get("gdp_per_capita") or 0.0 for t, c in s["countries"].items() if c.get("gdp")}
    vals = sorted(gpc.values())
    cuts = [vals[len(vals) * k // 4] for k in (1, 2, 3)] if vals else [0, 0, 0]
    med = statistics.median(vals) if vals else 0
    for tag, c in s["countries"].items():
        q = _quartile(gpc.get(tag, 0.0), cuts)
        half = "poor" if gpc.get(tag, 0.0) < med else "rich"
        pc = collections.defaultdict(lambda: collections.Counter())
        for b, x in (c.get("buildings") or {}).items():
            j = x.get("jobs", 0.0)
            if j <= 0:
                continue
            k, has = cls.get(b, ("other", False))
            jobs_class[k] += j
            jobs_sector[sect.get(b, "other")] += j
            if "out_base" in x:
                for h in (half, "all"):
                    va[(k, h)]["va"] += x["out_base"] - x.get("in_base", 0.0)
                    va[(k, h)]["jobs"] += j
            if has:
                a = x.get("labour_addon_levels", 0.0)
                adopt[(k, q)]["addon"] += a
                adopt[(k, q)]["levels"] += x.get("levels", 0.0)
                pc[k]["addon"] += a
                pc[k]["levels"] += x.get("levels", 0.0)
                pc[k]["sal"] += x.get("salary_staff", 0.0)
                pc[k]["jobs"] += j
        per[tag] = {k: (v["addon"] / v["levels"] if v["levels"] else None,
                        v["sal"] / v["jobs"] / 1e4 if v["jobs"] else None) for k, v in pc.items()}
    return dict(jobs_sector=jobs_sector, jobs_class=jobs_class, va=va, adopt=adopt, per=per)


def load(src: Path):
    from .steel_route import load as L
    return L(src)


def section(samples, tags=TAGS):
    cls = classes()
    md = ["## Labour density: jobs, value added a worker and the labor-intensive add-on", ""]
    md += ["| run | date | jobs M primary / secondary / tertiary | jobs M L / M / K / other | "
           "VA a 1,000 workers L / M / K (poor half; rich half) | add-on adoption L / M / K by GDP-per-head quartile Q1..Q4 |",
           "|---|---|---|---|---|---|"]
    by_run = collections.defaultdict(list)
    for run, s in samples:
        m = sample_metrics(s, cls)
        by_run[run].append((s["date"], m))
        js = " / ".join(f"{m['jobs_sector'][k] / 1e6:.1f}" for k in ("primary", "secondary", "tertiary"))
        jc = " / ".join(f"{m['jobs_class'][k] / 1e6:.1f}" for k in ("L", "M", "K", "other"))

        def vpw(k, h):
            x = m["va"].get((k, h))
            return f"{x['va'] / x['jobs'] * 1e3:.0f}" if x and x["jobs"] else "-"
        vv = " / ".join(vpw(k, "poor") for k in "LMK") + "; " + " / ".join(vpw(k, "rich") for k in "LMK")

        def ad(k):
            return " ".join(f"{m['adopt'][(k, q)]['addon'] / m['adopt'][(k, q)]['levels']:.0%}"
                            if m["adopt"][(k, q)]["levels"] else "-" for q in range(4))
        md.append(f"| {run} | {s['date']} | {js} | {jc} | {vv} | L {ad('L')}; M {ad('M')}; K {ad('K')} |")
    md += ["", "Per country (adoption share / laborer wage, last sample of each run) and turning points "
               "(first sample with adoption under 50% after 50% or more):", "",
           "| run | country | L | M | K | turning point L / M / K |", "|---|---|---|---|---|---|"]
    for run, ms in by_run.items():
        ms.sort(key=lambda dm: tuple(int(x) for x in dm[0].split(".")[:3]))
        last = ms[-1][1]["per"]
        for tag in tags:
            if tag not in last:
                continue
            cells = []
            for k in "LMK":
                a, w = last[tag].get(k, (None, None))
                cells.append(f"{a:.0%} / {w:.4f}" if a is not None and w is not None else "-")
            tp = []
            for k in "LMK":
                seen, when = False, "-"
                for d, m in ms:
                    a = (m["per"].get(tag) or {}).get(k, (None, None))[0]
                    if a is None:
                        continue
                    if a >= 0.5:
                        seen = True
                    elif seen:
                        when = d
                        break
                tp.append(when)
            md.append(f"| {run} | {tag} | {' | '.join(cells)} | {' / '.join(tp)} |")
    md.append("")
    return md


def main(src, tags=None):
    print("\n".join(section(load(Path(src).expanduser()), tags or TAGS)))
    return 0
