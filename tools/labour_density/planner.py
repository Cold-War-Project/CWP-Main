"""The AI planner's caps in output units (docs/agents/areas/labour-density.md, coordinator 4 Dec, judge F3).

  python3 -m tools.labour_density planner [--write]

The command-economy planner (common/scripted_effects/cwp_ai_effects.txt) caps what it queues in pre-resize levels.
A level of a rescaled building now makes f x the output of a pre-resize level (factors.tsv), so each cap is
converted to output units:
  OUT        the monthly cap (cwp_plan_cap, shared by every good) counts a level of the building as f
  T5..T40    the per-type cap of 5/10/20/40 projects in progress, per building: old / f, rounded half up, at least 1
  PASS       levels a pass (one before the resize): 1 / f, rounded half up, at least 1
Buildings not in factors.tsv keep f = 1 only if listed in OUT_OF_SCOPE (mines); any other is an error, as is a call
line the pattern does not read. Only the call lines in BLOCKS (cwp_ai_plan_all_goods, the living-standards
pass cwp_ai_plan_consumer_goods and the heavy industry priority's cwp_ai_plan_heavy_goods) are rewritten, each from its GOODS/BUILDING/INPUT, so a rerun writes the same
text; every block must have at least one call. The consumer-goods pass shares cwp_plan_cap and cwp_plan_type_cap
with the main passes, so its calls get the same per-building caps (furniture and automobiles are planned only
there and take their f from factors.tsv like the rest). Without --write, prints the table and exits 1 if the
file is stale.
The power pass cwp_ai_plan_power calls cwp_ai_plan_power_plant with BUILDING/INPUT and
gets OUT and T5..T40 the same way (one level a state, so no PASS).
"""
from __future__ import annotations

import os
import re

FILE = os.path.join("common", "scripted_effects", "cwp_ai_effects.txt")
TYPE_CAPS = (5, 10, 20, 40)
BLOCKS = ("cwp_ai_plan_all_goods", "cwp_ai_plan_consumer_goods", "cwp_ai_plan_heavy_goods",
          "cwp_ai_plan_power")   # effects whose call lines are generated
OUT_OF_SCOPE = {"building_coal_mine", "building_iron_mine", "building_copper_mine", "building_bauxite_mine", "building_lead_mine",
                "building_sulfur_mine", "building_media_industry", "building_skyscraper"}   # planned, not resized by the rule: f = 1
CALL = re.compile(r"^(\s*)cwp_ai_plan_industry = \{ GOODS = (\S+) BUILDING = (\S+) INPUT = (\S+)(?: [^}]*)?\}[ \t]*$")
POWER_CALL = re.compile(r"^(\s*)cwp_ai_plan_power_plant = \{ BUILDING = (\S+) INPUT = (\S+)(?: [^}]*)?\}[ \t]*$")


def half_up_min1(x):
    import math
    return max(1, int(math.floor(x + 0.5)))


def caps(f):
    return {"OUT": f, "PASS": half_up_min1(1 / f), **{f"T{c}": half_up_min1(c / f) for c in TYPE_CAPS}}


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def rewrite(text, factors):
    """(new text, [(building, f, caps)]) for the file's text."""
    out, rows, inside = [], [], None
    seen = {b: 0 for b in BLOCKS}
    for ln in text.split("\n"):
        head = next((b for b in BLOCKS if ln.startswith(f"{b} = {{")), None)
        if head:
            inside = head
        elif inside and ln.startswith("}"):
            inside = None
        m = CALL.match(ln) if inside else None
        pm = POWER_CALL.match(ln) if inside else None
        if inside and not m and "cwp_ai_plan_industry =" in ln:
            raise SystemExit(f"planner: unrecognised call in {inside}: {ln.strip()}")
        if inside and not pm and "cwp_ai_plan_power_plant =" in ln:
            raise SystemExit(f"planner: unrecognised call in {inside}: {ln.strip()}")
        if pm:
            ind, b, inp = pm.groups()
            if b not in factors:
                raise SystemExit(f"planner: {b} is not in factors.tsv")
            f = factors[b]
            c = {k: v for k, v in caps(f).items() if k != "PASS"}
            rows.append((inside, b, f, {**c, "PASS": "-"}))
            seen[inside] += 1
            ln = (f"{ind}cwp_ai_plan_power_plant = {{ BUILDING = {b} INPUT = {inp} "
                  + " ".join(f"{k} = {fmt(v)}" for k, v in c.items()) + " }")
        elif m:
            ind, goods, b, inp = m.groups()
            if b not in factors and b not in OUT_OF_SCOPE:
                raise SystemExit(f"planner: {b} is not in factors.tsv nor OUT_OF_SCOPE")
            f = factors.get(b, 1.0)
            c = caps(f)
            rows.append((inside, b, f, c))
            seen[inside] += 1
            ln = (f"{ind}cwp_ai_plan_industry = {{ GOODS = {goods} BUILDING = {b} INPUT = {inp} "
                  + " ".join(f"{k} = {fmt(v)}" for k, v in c.items()) + " }")
        out.append(ln)
    missing = [b for b, n in seen.items() if not n]
    if missing:
        raise SystemExit(f"planner: no cwp_ai_plan_industry calls found in {', '.join(missing)} ({FILE})")
    return "\n".join(out), rows


def run(args):
    from .apply import load_factors
    path = os.path.join(args.root, FILE)
    raw = open(path, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    new, rows = rewrite(text, load_factors())
    print("| effect | building | f | monthly cap counts a level as | levels a pass | per-type cap 5/10/20/40 -> |")
    print("|---|---|---:|---:|---:|---|")
    for blk, b, f, c in rows:
        print(f"| {blk.replace('cwp_ai_plan_', '')} | {b.replace('building_', '')} | {f:g} | {fmt(c['OUT'])} | {c['PASS']} | "
              + "/".join(str(c[f'T{t}']) for t in TYPE_CAPS) + " |")
    stale = new != text
    if args.write and stale:
        open(path, "wb").write((b"\xef\xbb\xbf" if bom else b"") + new.encode("utf-8"))
        print(f"wrote {FILE}")
    elif stale:
        print(f"{FILE} is stale: run `python3 -m tools.labour_density planner --write`")
        return 1
    else:
        print(f"{FILE} up to date")
    return 0
