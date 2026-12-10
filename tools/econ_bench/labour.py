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

Part-2 adoption checks, reported only (the wage channel; labour-density.md "Part-2 adoption checks"), by laborer-wage quartile across countries
(each country's staff-weighted salary_rate / 10,000 over its in-scope buildings, calibrate's W0 measure), adoption
pooled over the quartile's countries (add-on levels / levels of the buildings with the group), each run's samples
ordered by parsed date (never by file name):
  - early flag, first sample on or after 1947.1.1: L adoption in the top wage quartile above 25%;
  - 1950 gate, first sample on or after 1950.1.1: L adoption in the bottom wage half under 70%, or L
    adoption in the top quartile is above 10%, or K adoption is not below L in some quartile (K must be strictly
    below L wherever L is adopted, and 0 where L is 0).
Part 2 is player-only (5 Dec 2026): these checks never fail a run and `labour` always exits 0.
"""
from __future__ import annotations

import collections
import statistics
from pathlib import Path

from .sectors import building_sectors

EARLY_BY, EARLY_TOP_MAX = (1947, 1, 1), 0.25
GATE_BY, GATE_BOTTOM_MIN, GATE_TOP_MAX = (1950, 1, 1), 0.70, 0.10

TAGS = ["USA", "GBR", "FRA", "JAP", "RUS", "ITA", "BRZ", "HND", "MEX", "STK", "ROC", "PRC", "TUR", "EGY", "IDS", "PAK"]


def classes():
    from tools.labour_density.rules import load_classes
    return {b: (x["class"], x["addon"] == "yes") for b, x in load_classes().items()}


def _cuts(vals):
    """The three quartile cuts of the sorted `vals`: the largest value of each of the first three quarters, so with
    `_quartile` (v > cut) the quarters hold n//4 or n//4+1 countries each (8 countries: 2/2/2/2)."""
    if not vals:
        return [0, 0, 0]
    return [vals[max(len(vals) * k // 4 - 1, 0)] for k in (1, 2, 3)]


def _quartile(v, cuts):
    return sum(v > c for c in cuts)


def sample_metrics(s, cls):
    sect = building_sectors()
    jobs_sector, jobs_class = collections.Counter(), collections.Counter()
    va = collections.defaultdict(lambda: collections.Counter())      # (class, half) -> {va, jobs}
    adopt = collections.defaultdict(lambda: collections.Counter())   # (class, quartile) -> {addon, levels}
    per = {}
    by_wage = collections.defaultdict(lambda: collections.Counter())   # (class, wage quartile) -> {addon, levels}
    gpc = {t: c.get("gdp_per_capita") or 0.0 for t, c in s["countries"].items() if c.get("gdp")}
    vals = sorted(gpc.values())
    cuts = _cuts(vals)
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
    # laborer wage per country: staff-weighted salary_rate / 10,000 over its in-scope buildings (calibrate's measure)
    wage = {}
    for tag, c in s["countries"].items():
        sal = jobs = 0.0
        for b, x in (c.get("buildings") or {}).items():
            if b in cls and x.get("jobs", 0.0) > 0:
                sal += x.get("salary_staff", 0.0)
                jobs += x["jobs"]
        if jobs > 0:
            wage[tag] = sal / jobs / 1e4
    wv = sorted(wage.values())
    wcuts = _cuts(wv)
    for tag, w in wage.items():
        q = _quartile(w, wcuts)
        for b, x in (s["countries"][tag].get("buildings") or {}).items():
            k, has = cls.get(b, ("other", False))
            if has and x.get("jobs", 0.0) > 0:
                by_wage[(k, q)]["addon"] += x.get("labour_addon_levels", 0.0)
                by_wage[(k, q)]["levels"] += x.get("levels", 0.0)
    return dict(jobs_sector=jobs_sector, jobs_class=jobs_class, va=va, adopt=adopt, per=per, by_wage=by_wage,
                wage_cuts=wcuts)


def _share(c):
    return c["addon"] / c["levels"] if c["levels"] else None


def wage_adoption(m, k, qs):
    """Pooled adoption of class k over the laborer-wage quartiles qs (0 = lowest), or None without levels."""
    tot = collections.Counter()
    for q in qs:
        tot.update(m["by_wage"].get((k, q), collections.Counter()))
    return _share(tot)


def gates(samples, cls=None):
    """Markdown lines and 0 (the checks are reported only), each run's samples by parsed date."""
    from .steel_route import _date
    cls = cls or classes()
    pct = lambda v: f"{v:.0%}" if v is not None else "-"
    md = ["### Part-2 add-on adoption by laborer-wage quartile (reported, not a gate)", "",
          "Part 2 is player-only (decision of 5 Dec 2026): the engine's AI production-method score "
          "has no throughput term and applies the employment-change penalty, so the AI cannot be expected to adopt the "
          "add-on. The verdicts below are informational and never fail a run.", "",
          f"Former early flag: L adoption in the top wage quartile above {EARLY_TOP_MAX:.0%} at the first sample on or after "
          f"{'.'.join(map(str, EARLY_BY))}. Former 1950 gate (first sample on or "
          f"after {'.'.join(map(str, GATE_BY))}): flags L adoption in the bottom wage half under "
          f"{GATE_BOTTOM_MIN:.0%}, L in the top quartile above {GATE_TOP_MAX:.0%}, or K not below L in a quartile.", "",
          "| run | date | wage cuts Q1/Q2/Q3 | L by wage quartile Q1..Q4 | M | K | L bottom half |", "|---|---|---|---|---|---|---|"]
    runs = collections.defaultdict(list)
    for run, s in samples:
        runs[run].append(s)
    bad = 0
    verdicts = []
    for run, ss in runs.items():
        ss = sorted(ss, key=lambda s: _date(s["date"]))
        early = gate = None
        for s in ss:
            d = _date(s["date"])
            m = sample_metrics(s, cls)
            row = {k: [wage_adoption(m, k, [q]) for q in range(4)] for k in "LMK"}
            md.append(f"| {run} | {s['date']} | {' / '.join(f'{c:.4f}' for c in m['wage_cuts'])} | "
                      f"{' '.join(pct(v) for v in row['L'])} | {' '.join(pct(v) for v in row['M'])} | "
                      f"{' '.join(pct(v) for v in row['K'])} | {pct(wage_adoption(m, 'L', [0, 1]))} |")
            if early is None and d >= EARLY_BY:
                early = (s["date"], row)
            if gate is None and d >= GATE_BY:
                gate = (s["date"], row, wage_adoption(m, "L", [0, 1]))
        if early is None:
            verdicts.append(f"- {run}: no sample on or after {'.'.join(map(str, EARLY_BY))}: the early flag is not evaluated.")
        else:
            top = early[1]["L"][3]
            if top is not None and top > EARLY_TOP_MAX:
                bad += 1
                verdicts.append(f"- (info) {run}: L adoption {top:.0%} in the top wage quartile at {early[0]} (> "
                                f"{EARLY_TOP_MAX:.0%}).")
            else:
                verdicts.append(f"- {run}: early flag clear at {early[0]} (top-quartile L adoption {pct(top)}).")
        if gate is None:
            verdicts.append(f"- {run}: no sample on or after {'.'.join(map(str, GATE_BY))}: the 1950 gate is not evaluated.")
            continue
        date, row, bottom = gate
        why = []
        if bottom is None or bottom < GATE_BOTTOM_MIN:
            why.append(f"L adoption in the bottom wage half {pct(bottom)} < {GATE_BOTTOM_MIN:.0%}")
        top = row["L"][3]
        if top is not None and top > GATE_TOP_MAX:
            why.append(f"L adoption in the top quartile {top:.0%} > {GATE_TOP_MAX:.0%}")
        for q in range(4):
            lq, kq = row["L"][q], row["K"][q]
            if lq is None or kq is None:
                continue
            if kq > lq or (kq == lq and lq > 0):
                why.append(f"K {kq:.0%} not below L {lq:.0%} in Q{q + 1}")
        if why:
            bad += 1
            verdicts.append(f"- (info) {run} (former 1950 gate, {date}): " + "; ".join(why) + ".")
        else:
            verdicts.append(f"- (info) {run}: former 1950 gate criteria met at {date} (L bottom half {pct(bottom)}, top quartile {pct(top)}, "
                            "K below L in every quartile).")
    md += [""] + verdicts + [""]
    return md, 0  # reported only (5 Dec 2026); `bad` counts the informational misses


def load(src: Path):
    from .steel_route import load as L
    return L(src)


def section(samples, tags=TAGS, flags=None):
    """Markdown lines; `flags` (a list) receives 0: the part-2 adoption checks are reported only."""
    from .steel_route import _date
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
        ms.sort(key=lambda dm: _date(dm[0]))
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
    g, bad = gates(samples, cls)
    if flags is not None:
        flags.append(bad)
    return md + g


def main(src, tags=None):
    flags = []
    print("\n".join(section(load(Path(src).expanduser()), tags or TAGS, flags)))
    return 1 if sum(flags) else 0
