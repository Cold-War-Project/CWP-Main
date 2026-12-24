"""Living standards in a plain-text save, from the pops themselves.

    python3 tools/sol_scale/read_sol.py SAVE [SAVE ...] [--tags USA,GBR]

One row per country: average SoL of its pops in each save, then peasants, wage workers and radicals (%) in the last one,
and the change from the first save to the last. Use this, not the country's `avgsoltrend`: at the start of 1946 that
trend still holds the value from before game start effects, up to 8 points too high for poor countries.
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.econ_bench import save as S  # noqa: E402


def read(path: str) -> dict:
    text = S.read_text(path)
    tags = {c: S.field(b, "definition") for c, b in S.db_entries(S.top_section(text, "country_manager"))}
    owner, radicals = {}, collections.Counter()
    for sid, b in S.db_entries(S.top_section(text, "states")):
        tag = tags.get(S.field(b, "country"))
        if tag:
            owner[sid] = tag
            for k in (tag, "WORLD"):
                radicals[k] += S.fnum(S.sub_block(b, "pop_statistics"), "population_radicals", 2)
    subsistence = {i for i, b in S.db_entries(S.top_section(text, "building_manager"))
                   if "subsistence" in (S.field(b, "building") or "")}
    sums = collections.defaultdict(lambda: collections.defaultdict(float))
    for _, b in S.db_entries(S.top_section(text, "pops")):
        tag = owner.get(S.field(b, "location"))
        n = float(S.field(b, "workforce") or 0) + float(S.field(b, "dependents") or 0)
        if not tag or not n:
            continue
        sol = float(S.field(b, "previous_quality_of_life") or 0)
        group = ("peasants" if S.field(b, "workplace") in subsistence
                 else "workers" if S.field(b, "type") in ("laborers", "machinists") else None)
        for k in (tag, "WORLD"):
            for g in ("all", group):
                if g:
                    sums[k][g] += n
                    sums[k][g + "_sol"] += n * sol
    out = {}
    for k, a in sums.items():
        out[k] = {g: a[g + "_sol"] / a[g] if a[g] else None for g in ("all", "peasants", "workers")}
        out[k]["people"] = a["all"]
        out[k]["radicals"] = 100 * radicals[k] / a["all"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("saves", nargs="+")
    ap.add_argument("--tags", help="comma-separated; default: every country over 1 million people")
    a = ap.parse_args()
    runs = [read(p) for p in a.saves]
    last = runs[-1]
    tags = a.tags.split(",") if a.tags else sorted((t for t in last if last[t]["people"] > 1e6), key=lambda t: -last[t]["people"])
    fmt = lambda v: f"{v:6.1f}" if v is not None else "     -"
    print("tag   " + " ".join(f"save{i + 1:<2}" for i in range(len(runs))) + " change peasants workers radicals%")
    for t in tags:
        v = [r.get(t, {}).get("all") for r in runs]
        change = v[-1] - v[0] if v[-1] is not None and v[0] is not None else None
        e = last.get(t, {})
        print(f"{t:<5}", *map(fmt, v), fmt(change), fmt(e.get("peasants")), " ", fmt(e.get("workers")), " ", fmt(e.get("radicals")))


if __name__ == "__main__":
    main()
