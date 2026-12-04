"""Steel-route gate: the electric (arc) share of steelworks levels per country and world, by sample date.

  python3 -m tools.econ_bench arcgate <out dir | save.v3> [--limit 0.20] [--by 1947.1.1]

The 1946 steel recipe (steel recipe, econ audit 3 Dec 2026) puts the open hearth and the electric arc furnace in
one base group at equal steel, so the AI picks the route by price: the arc wins when the electricity price is under
about 0.93x the coal price. The real 1946 arc share of steel was about 6-10% (shares_1946.tsv). A cheap-power glut
at the start can tip the AI into switching, so the gate flags a world arc share of steel levels above LIMIT (20%)
at the first sample on or after BY (1947.1.1).

Remedy when it fires: raise the early arc furnace's electricity input (common/production_methods, steelworks base
group): each +1 electricity a level costs about 30 value added a level, which moves the price point at which the
arc beats the open hearth. Re-derive the PM's `# balance:` line and rerun the checks in economy-ladders.md.

"Electric" is read from the tree's recipes, not from PM names: a steelworks base-group PM with no coal input.
"""
from __future__ import annotations

import json
from pathlib import Path

LIMIT = 0.20
BY = (1947, 1, 1)
STEEL = "building_steelworks"
MIN_LEVELS = 5      # countries under this many steelworks levels are listed, never flagged


def electric_pms(root="."):
    from tools.start_history import gamedata as GD
    pms, groups, blds = GD.production_methods(root)
    base = [g for g in blds.get(STEEL, []) if "base" in g] or blds.get(STEEL, [])[:1]
    return {p for g in base for p in groups.get(g, []) if "coal" not in (pms.get(p, {}).get("inputs") or {})}


def _date(d):
    """(y, m, d) from a sample date, "1947.3.1" or "1947-03-01": samples are ordered by this, never by file name
    (an unpadded "1947-10-1" sorts before "1947-3-1" as text)."""
    return tuple(int(x) for x in d.replace("-", ".").split(".")[:3])


def sample_date(sample, path=None):
    """A sample's parsed date: its own `date` field, else its file name's stem."""
    return _date(sample["date"] if sample.get("date") else Path(path).stem)


def shares(sample, electric):
    """{tag: (arc levels, steelworks levels)} and the world total, from one extracted sample."""
    out = {}
    for tag, c in sample["countries"].items():
        d = (c.get("production_methods") or {}).get(STEEL)
        lv = (c.get("buildings") or {}).get(STEEL, {}).get("levels", 0.0)
        if not d or lv <= 0:
            continue
        out[tag] = (sum(v for p, v in d.items() if p in electric), lv)
    world = (sum(a for a, _ in out.values()), sum(b for _, b in out.values()))
    return out, world


def load(src: Path):
    """[(run, sample)] from an econ_bench out dir (run-*/<date>.json) or one save."""
    if src.is_file():
        from .save import extract
        return [("save", extract(str(src)))]
    out = []
    for rd in sorted(p for p in src.glob("run-*") if p.is_dir()):
        got = [(f, json.loads(f.read_text())) for f in rd.glob("[0-9]*.json")]
        out += [(rd.name, d) for f, d in sorted(got, key=lambda fd: sample_date(fd[1], fd[0]))]
    return out


def section(samples, electric, limit=LIMIT, by=BY):
    """Markdown lines and the number of flags (world share above `limit` at the first sample on or after `by`)."""
    md = ["## Steel route: arc share of steelworks levels", "",
          f"Gate: world arc share above {limit:.0%} at the first sample on or after {'.'.join(map(str, by))} "
          "(remedy: raise early arc electricity, +1 = -30 VA a level; see tools/econ_bench/steel_route.py).", "",
          "| run | date | world arc share | levels | countries above the limit (>= 5 levels) |", "|---|---|---|---|---|"]
    flags = 0
    gated = {}
    order = {}
    for run, _ in samples:
        order.setdefault(run, len(order))
    # by run, then by parsed date, whatever order the caller passed: the gate reads each run's first sample on/after BY
    for run, s in sorted(samples, key=lambda rs: (order[rs[0]], _date(rs[1]["date"]))):
        per, (a, t) = shares(s, electric)
        if t <= 0:
            continue
        over = sorted((tag for tag, (x, y) in per.items() if y >= MIN_LEVELS and x / y > limit),
                      key=lambda tag: -per[tag][1])
        md.append(f"| {run} | {s['date']} | {a / t:.1%} | {t:.0f} | "
                  + (", ".join(f"{tag} {per[tag][0] / per[tag][1]:.0%} of {per[tag][1]:.0f}" for tag in over) or "-") + " |")
        if _date(s["date"]) >= by and run not in gated:
            gated[run] = a / t
    md.append("")
    for run, sh in gated.items():
        if sh > limit:
            flags += 1
            md.append(f"- **FLAG {run}: world arc share {sh:.1%} > {limit:.0%} at the first sample on or after "
                      f"{'.'.join(map(str, by))}.**")
        else:
            md.append(f"- {run}: world arc share {sh:.1%}, within the {limit:.0%} gate.")
    if not gated:
        md.append(f"- No sample on or after {'.'.join(map(str, by))}: the gate is not evaluated.")
    md.append("")
    return md, flags


def main(src, limit=LIMIT, by=BY, root="."):
    md, flags = section(load(Path(src).expanduser()), electric_pms(root), limit, by)
    print("\n".join(md))
    return 1 if flags else 0
