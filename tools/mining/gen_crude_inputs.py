#!/usr/bin/env python3
"""Scale every crude input outside the refineries by crude_output_scale (refinery yield rule P1-3).

The refinery yield rule (econ/refinery-yield, docs/agents/areas/oil.md) multiplied every crude
output of the oil rig and platform ladders by `fuel.crude_output_scale` (tools/mining/ladders.json),
so one unit of `oil` is now 1/scale of the old unit. A method that burns or processes crude with the
old numbers would get scale x the energy (or feedstock) per unit of crude. This tool writes every
such crude input as old value x scale, so physical crude per unit of output is unchanged.

Rule (no hand list):
  scaled    every `goods_input_oil_add` line in common/production_methods, common/ship_types and
            common/ship_modifications (ship construction and materiel goods), except the excluded PMs
  excluded  the refineries: every PM of a building that has a method turning crude into refined_fuel
            (input oil and output refined_fuel). Their crude-to-fuel ratio is the yield rule itself.
            Crude producers (output oil) are excluded too; none of them takes crude.
  rounding  half up to 3 decimals (fixed point)

Idempotent: a scaled line carries its old-unit value in a trailing marker,
    goods_input_oil_add = 75 # crude 30 x2.5 (gen_crude_inputs)
and the tool always writes round(old x scale) from the marker, so a rerun changes nothing and a new
scale in ladders.json rescales from the old units. A marked line whose value no longer equals its
marker's product was edited by hand: the run stops and names it (fix the marker or the value).
A changed PM's "# balance:" comment is rewritten from the new numbers (gen_recipes.rebalance_comment).

Order after a rebase: gen_ladders.py, gen_recipes.py, then this tool.

    python3 -I tools/mining/gen_crude_inputs.py            # apply, print every changed line
    python3 -I tools/mining/gen_crude_inputs.py --check    # report only; exit 1 if anything would change
    python3 -I tools/mining/gen_crude_inputs.py --list     # every line the rule covers, old -> new
"""
import argparse
import glob
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladder_check as L  # noqa: E402
import gen_recipes as R  # noqa: E402

TAG = "gen_crude_inputs"
LINE = re.compile(r"^(\s*)goods_input_oil_add(\s*)=(\s*)(-?[\d.]+)(.*?)(\r?\n)?$")
MARK = re.compile(r"\s*#\s*crude\s+(-?[\d.]+)\s+x([\d.]+)\s+\(" + TAG + r"\)\s*$")
TOP = re.compile(r"^([A-Za-z0-9_.:-]+)\s*=\s*\{")
SECTION = re.compile(r"^\s*([a-z_]+)\s*=\s*\{")
DIRS = ("common/production_methods", "common/ship_types", "common/ship_modifications")


def scale_of(root):
    with open(os.path.join(root, "tools/mining/ladders.json"), encoding="utf-8") as fh:
        return Decimal(str(json.load(fh)["fuel"]["crude_output_scale"]))


def fmt(d):
    return format(d.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP).normalize(), "f")


def excluded_pms(db):
    """PM -> reason, for the refineries (rule above) and the crude producers."""
    out = {}
    pms = db["pms"]
    for bk, bd in db["buildings"].items():
        mine = [p for g in bd["pmgs"] for p in db["pmgs"].get(g, {}).get("pms", []) if p in pms]
        if any(pms[p]["inputs"].get("oil", 0) > 0 and pms[p]["outputs"].get("refined_fuel", 0) > 0 for p in mine):
            for p in mine:
                out[p] = "refinery (%s)" % bk
    for p, d in pms.items():
        if d["outputs"].get("oil", 0) > 0:
            out.setdefault(p, "crude producer")
    return out


def scan(root):
    """Yield (path, lines, [(index, block, section, old_units, current, new_line)]) for each file."""
    for d in DIRS:
        for path in sorted(glob.glob(os.path.join(root, d, "*.txt"))):
            with open(path, encoding="utf-8-sig", newline="") as fh:
                text = fh.read()
            lines = text.splitlines(keepends=True)
            hits, depth, block, stack = [], 0, None, []
            for i, raw in enumerate(lines):
                code = raw.split("#", 1)[0]
                if depth == 0:
                    m = TOP.match(code)
                    if m:
                        block, stack = m.group(1), []
                m = LINE.match(raw)
                if m and depth > 0:
                    hits.append((i, block, "/".join(stack), m))
                sm = SECTION.match(code)
                opens, closes = code.count("{"), code.count("}")
                if depth > 0 and sm and opens > closes:
                    stack.append(sm.group(1))
                depth += opens - closes
                for _ in range(max(0, closes - opens)):
                    if stack:
                        stack.pop()
                if depth == 0:
                    block, stack = None, []
            yield path, text, lines, hits


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if anything would change")
    ap.add_argument("--list", action="store_true", help="print every covered line, old units -> value")
    args = ap.parse_args(argv)
    root = args.root
    scale = scale_of(root)
    db = L.load_db(root)
    costs = {g: d["cost"] for g, d in db["goods"].items()}
    excl = excluded_pms(db)
    problems, changed, covered, skipped = [], 0, 0, []
    for path, text, lines, hits in scan(root):
        rel = os.path.relpath(path, root)
        is_pm = rel.startswith("common/production_methods")
        touched_pms = set()
        for i, block, section, m in hits:
            if is_pm and block in excl:
                skipped.append((rel, block, excl[block], m.group(4)))
                continue
            covered += 1
            cur = Decimal(m.group(4))
            tail = m.group(5) or ""
            mk = MARK.search(tail)
            if mk:
                base, was = Decimal(mk.group(1)), Decimal(mk.group(2))
                if Decimal(fmt(base * was)) != cur:
                    problems.append("%s:%d %s: value %s but marker says %s x%s; edited by hand?"
                                    % (rel, i + 1, block, m.group(4), fmt(base), fmt(was)))
                    continue
                rest = tail[:mk.start()]
            else:
                base, rest = cur, tail
            new = fmt(base * scale)
            line = "%sgoods_input_oil_add%s=%s%s%s # crude %s x%s (%s)%s" % (
                m.group(1), m.group(2), m.group(3), new, rest.rstrip(), fmt(base), fmt(scale), TAG, m.group(6) or "")
            if args.list:
                print("%s\t%s\t%s\t%s\t%s" % (rel, block, section, fmt(base), new))
            if line != lines[i]:
                changed += 1
                if not args.list:
                    print("%s:%d %s [%s]: oil %s -> %s" % (rel, i + 1, block, section, m.group(4), new))
                lines[i] = line
                if is_pm:
                    touched_pms.add(block)
        if problems or args.check:
            continue
        for pm in sorted(touched_pms):
            R.rebalance_comment(lines, pm, costs)
        new_text = "".join(lines)
        if new_text != text:
            with open(path, "rb") as fh:
                bom = fh.read(3) == b"\xef\xbb\xbf"
            with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as fh:
                fh.write(new_text)
    for rel, block, why, v in skipped:
        print("excluded: %s %s oil %s (%s)" % (rel, block, v, why))
    if problems:
        print("\n".join(problems))
        return 2
    print("crude scale x%s: %d crude input lines covered, %d %s, %d excluded"
          % (fmt(scale), covered, changed, "would change" if args.check else "changed", len(skipped)))
    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
