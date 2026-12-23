#!/usr/bin/env python3
"""Rescale the wealth levels of common/buy_packages/00_buy_packages.txt (docs/agents/areas/standard-of-living.md).

The levels up to PIVOT stay as they are; every level above it costs GROWTH times the level below. A new level takes
the basket and the political strength that the old table gave the same spending, interpolated between the two old
levels around it. So a household with a given income buys the same goods and has the same political weight as
before; only the number on its standard of living changes.

Usage: rescale_buy_packages.py [--source OLD_FILE] [--check]
The source must be an unscaled table: a file that carries MARK is refused, so running it twice cannot scale twice.
After a merge that changed the old table (medicines as a need, for example), pass the merged unscaled file as --source.
"""
import argparse
import math
import re
import sys
from pathlib import Path

PIVOT = 8
GROWTH = 1.11
MARK = "# Wealth scale: rescaled by tools/sol_scale/rescale_buy_packages.py"
TARGET = Path(__file__).resolve().parents[2] / "common/buy_packages/00_buy_packages.txt"


def parse(text):
    table = {}
    for m in re.finditer(r"^wealth_(\d+) = \{(.*?)^\}", text, re.S | re.M):
        strength = float(re.search(r"political_strength = ([\d.]+)", m[2])[1])
        goods = {k: float(v) for k, v in re.findall(r"(popneed_\w+) = ([\d.]+)", m[2])}
        table[int(m[1])] = (strength, goods)
    assert sorted(table) == list(range(1, 100)), "expected wealth_1 .. wealth_99"
    return table


def cost(entry):
    return sum(entry[1].values())


def at_cost(table, target):
    """Strength and basket of the old table at this total cost."""
    low = max(w for w in table if cost(table[w]) <= target + 1e-9)
    if low == max(table):
        low -= 1
    a, b = table[low], table[low + 1]
    f = (target - cost(a)) / (cost(b) - cost(a))
    strength = math.exp(math.log(a[0]) * (1 - f) + math.log(b[0]) * f)
    goods = {k: a[1].get(k, 0) * (1 - f) + b[1].get(k, 0) * f for k in {**a[1], **b[1]}}
    return strength, goods


def rescale(table):
    new = {}
    for w in table:
        if w <= PIVOT:
            new[w] = table[w]
        else:
            new[w] = at_cost(table, cost(table[PIVOT]) * GROWTH ** (w - PIVOT))
    return new


def order(table):
    """The needs in the order the full middle packages list them, then any that only other levels have."""
    keys = []
    for w in [10, *sorted(table)]:
        for k in table[w][1]:
            if k not in keys:
                keys.append(k)
    return keys


def whole(goods, total):
    """Whole numbers that still add up to the level's cost (largest remainders)."""
    out = {k: math.floor(v) for k, v in goods.items()}
    rest = sorted(goods, key=lambda k: goods[k] - out[k], reverse=True)
    for k in rest[:round(total) - sum(out.values())]:
        out[k] += 1
    return out


def number(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def render(table, keys):
    out = [MARK + ".",
           f"# Levels 1-{PIVOT} are the old ones; above, each level costs {GROWTH} times the last. Do not edit by hand.", ""]
    for w in sorted(table):
        strength, goods = table[w]
        out += [f"wealth_{w} = {{", f"\tpolitical_strength = {number(strength)}", "\tgoods = {"]
        goods = whole(goods, sum(goods.values()))
        out += [f"\t\t{k} = {goods[k]}" for k in keys if goods.get(k, 0) > 0]
        out += ["\t}", "}", ""]
    return "\ufeff" + "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=TARGET)
    ap.add_argument("--check", action="store_true", help="check the table in place: cost ratio per level, no strength drop")
    args = ap.parse_args()
    text = args.source.read_text(encoding="utf-8-sig")
    if args.check:
        table = parse(text)
        bad = [w for w in range(PIVOT + 1, 100) if abs(cost(table[w]) / cost(table[w - 1]) - GROWTH) > 0.005]
        bad += [w for w in range(2, 100) if table[w][0] < table[w - 1][0]]
        print("wealth scale:", "clean" if MARK in text and not bad else f"wrong at {bad or 'header'}")
        return 0 if MARK in text and not bad else 1
    if MARK in text:
        print("already rescaled: pass an unscaled table with --source", file=sys.stderr)
        return 1
    old = parse(text)
    keys = order(old)
    TARGET.write_text(render(rescale(old), keys), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
