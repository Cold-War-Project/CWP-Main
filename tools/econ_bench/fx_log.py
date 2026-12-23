#!/usr/bin/env python3
"""Read the currency stage 2a observer log and print the counts its gate asks for.

The yearly pulse writes one line per currency authority and one world line to debug.log while the global
flag cwp_fx_debug exists (console: effect cwp_fx_debug_on = yes). Lines look like

    ...CWPFX;C;n=3;c=France;law=2;tier=2;...      one authority, pulse 3 (the third January; 0 = the start)
    ...CWPFX;W;n=3;key=United States;cover=98;...  the world
    ...CWPFX;X;n=3;largest_other_claims=...;claims=...
    ...CWPFX;M;c=France                            the monthly step (prototype check of the January order)

Usage:  python3 tools/econ_bench/fx_log.py <debug.log> [<debug.log> ...]

Prints, over all files given: the share of authority-years by inflation target and by dear staples, how
often the borrowing test is true and a run would open among parity countries, the day-1 start cohort, the
shadow gold cover by pulse, the median and spread of weekly revenue over GDP, and the percentiles of the two
bank measures from which the depth thresholds are frozen. Standard library only.
"""
import statistics
import sys
from collections import Counter, defaultdict


def parse(paths):
    rows = defaultdict(list)
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                at = line.find("CWPFX;")
                if at < 0:
                    continue
                parts = line[at:].strip().split(";")
                rec = {"run": path}
                for part in parts[2:]:
                    key, _, value = part.partition("=")
                    rec[key] = value
                rows[parts[1]].append(rec)
    return rows


def num(rec, key):
    try:
        return float(rec.get(key, "").replace(",", ""))
    except ValueError:
        return 0.0


def share(part, whole):
    return "%5.1f%%" % (100.0 * part / whole) if whole else "   n/a"


def percentile(values, q):
    if not values:
        return float("nan")
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))]


def main(paths):
    rows = parse(paths)
    c = rows["C"]
    if not c:
        print("No CWPFX;C lines found. Was cwp_fx_debug set before the first January?")
        return 1
    print("authority-years: %d in %d file(s)" % (len(c), len(paths)))
    targets = Counter(int(num(r, "target")) for r in c)
    print("target step      : " + "  ".join("%d %s" % (k, share(v, len(c))) for k, v in sorted(targets.items())))
    print("5+ dear staples  : %s    3+: %s" % (share(sum(num(r, "staples") >= 5 for r in c), len(c)),
                                                share(sum(num(r, "staples") >= 3 for r in c), len(c))))
    peace = [num(r, "press") for r in c if num(r, "war") == 0]
    print("median pressure at peace: %s" % (statistics.median(peace) if peace else "n/a"))
    parity = [r for r in c if r.get("law") in ("1", "2", "3")]
    print("parity authority-years: %d" % len(parity))
    print("  borrowing true : %s" % share(sum(num(r, "borrowing") == 1 for r in parity), len(parity)))
    print("  run would open : %s" % share(sum(num(r, "run") > 0 for r in parity), len(parity)))
    open_by_year = Counter((r["run"], r.get("n")) for r in parity if num(r, "run") > 0)
    print("  most runs open in one year: %d" % (max(open_by_year.values()) if open_by_year else 0))
    start = "0" if any(r.get("n") == "0" for r in c) else "1"    # pulse 0 is the start census
    first = [r for r in c if r.get("n") == start]
    print("pulse %s: %d authority lines; figure of 10 or more: %d" %
          (start, len(first), sum(num(r, "mis") >= 10 for r in first)))
    frag5 = Counter(r.get("c") for r in c if num(r, "frag") >= 5)
    years = Counter(r.get("c") for r in c)
    print("countries at fragility 5 in over a tenth of their years: %s" %
          (sorted(k for k, v in frag5.items() if v > 0.1 * years[k]) or "none"))
    rev = [num(r, "rev1000") / 1000.0 for r in c if num(r, "rev1000") > 0]
    if rev:
        print("weekly revenue / GDP: median %.5f   10th %.5f   90th %.5f" %
              (statistics.median(rev), percentile(rev, 0.1), percentile(rev, 0.9)))
    banks = [r for r in first if num(r, "banks") > 0]
    for field in ("bank_ratio", "bank_share"):
        values = [num(r, field) for r in banks]
        print("%s at that pulse (%d countries with a bank): 25th %.5f  60th %.5f  90th %.5f" %
              (field, len(values), percentile(values, 0.25), percentile(values, 0.6), percentile(values, 0.9)))
    print("countries without a bank level at that pulse: %d" % (len(first) - len(banks)))
    for r in rows["W"]:
        print("world n=%s key=%s cover=%s peg_share=%s authorities=%s locked=%s" %
              (r.get("n"), r.get("key"), r.get("cover"), r.get("peg_share"), r.get("authorities"),
               r.get("locked")))
    months = Counter((r["run"], r.get("c")) for r in rows["M"])
    if months:
        print("monthly lines: %d for %d countries" % (sum(months.values()), len(months)))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
