#!/usr/bin/env python3
"""Read the currency stage 2a observer log and print the counts its gate asks for (spec 9.1).

The yearly pulse writes these lines to debug.log while the global flag cwp_fx_debug exists (console, with a
country still selected and before switching to observer mode: effect cwp_fx_debug_on = yes):

    ...CWPFX;C;n=3;c=France;law=2;gdp=412;...        one currency authority, pulse 3 (0 = the start census)
    ...CWPFX;A;n=3;c=France;anchor=United States      its anchor, when it has one
    ...CWPFX;L;n=3;c=Algeria;gdp=..;banks=..;...      one subject inside its overlord's market
    ...CWPFX;W;n=3;key=United States;key_claims=..;cover=98;...   the world
    ...CWPFX;X;n=3;largest_other_claims=...;claims=...
    ...CWPFX;M;c=France;war_months=2                  the monthly step (prototype check of the January order)

Usage:  python3 tools/econ_bench/fx_log.py <debug.log> [<debug.log> ...]      one file per run

A country is identified by run (the file) and name. A run without pulse 0 is void for criteria 6, 9, 10, 11
and 13: the flag was set after the first month. Criteria are numbered as in spec 9.1. Standard library only.

Not computed here, and why:
   1  error.log lines and the static check of the diff are not in debug.log.
   9  the counts are printed; the stage 1 census they must match is not in the log.
  13  the countries without a bank level at the start are listed; which nine are the reference cases of
      spec 3.2 is for the reader.
  14  screenshots.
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
                if len(parts) < 2:
                    continue
                rec = {"_file": path}    # "run" is a field of the C line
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


def pulse(rec):
    return int(num(rec, "n"))


def share(part, whole):
    return "%5.1f%%" % (100.0 * part / whole) if whole else "   n/a"


def percentile(values, q):
    if not values:
        return float("nan")
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))]


def verdict(ok):
    return "PASS" if ok else "FAIL"


def depth_of(value, lines):
    return sum(value >= t for t in lines)


def main(paths):
    rows = parse(paths)
    c = rows["C"]
    if not c:
        print("No CWPFX;C lines found. Was cwp_fx_debug set before the first January?")
        return 1
    runs = sorted({r["_file"] for r in c})
    print("authority-years: %d in %d run(s)" % (len(c), len(runs)))
    void = [run for run in runs if not any(r["_file"] == run and pulse(r) == 0 for r in c)]
    for run in void:
        print("VOID for criteria 6, 9, 10, 11, 13 (no pulse 0): %s" % run)
    yearly = [r for r in c if pulse(r) > 0]          # the start census is not a year
    everyone = c + rows["L"]                         # authorities and locked subjects

    # 2
    stable = sum(int(num(r, "target")) == 0 for r in yearly)
    by_year = defaultdict(list)
    for r in yearly:
        if num(r, "war") == 0:
            by_year[(r["_file"], pulse(r))].append(num(r, "press"))
    worst = max((statistics.median(v) for v in by_year.values()), default=0)
    print("2  target of price stability: %s of authority-years (needs 70%%); highest yearly median pressure "
          "at peace: %s (needs 1 or less)  %s" %
          (share(stable, len(yearly)), worst, verdict(yearly and stable >= 0.7 * len(yearly) and worst <= 1)))
    # 3
    five = sum(num(r, "staples") >= 5 for r in yearly)
    three = sum(num(r, "staples") >= 3 for r in yearly)
    print("3  five or more dear staples: %s (under 15%%); three or more: %s (under 40%%)  %s" %
          (share(five, len(yearly)), share(three, len(yearly)),
           verdict(yearly and five < 0.15 * len(yearly) and three < 0.4 * len(yearly))))
    counts = Counter(int(num(r, "staples")) for r in yearly)
    if yearly and max(counts.values()) > 0.8 * len(yearly):
        print("   the count is %d in over 80%% of authority-years: term p6 is dropped (retune table)" %
              counts.most_common(1)[0][0])
    # 4, 5
    parity = [r for r in yearly if r.get("law") in ("1", "2", "3")]
    borrowing = sum(num(r, "borrowing") == 1 for r in parity)
    print("4  borrowing test true: %s of %d parity authority-years (10%% to 60%%)  %s" %
          (share(borrowing, len(parity)), len(parity),
           verdict(parity and 0.1 * len(parity) <= borrowing <= 0.6 * len(parity))))
    opened = sum(num(r, "run") > 0 for r in parity)
    open_by_year = Counter((r["_file"], pulse(r)) for r in parity if num(r, "run") > 0)
    most = max(open_by_year.values()) if open_by_year else 0
    print("5  a run would open: %s (under 10%%); most open in one year: %d (under 10)  %s" %
          (share(opened, len(parity)), most, verdict(parity and opened < 0.1 * len(parity) and most < 10)))
    # 6
    for run in runs:
        first = [r for r in c if r["_file"] == run and pulse(r) == 0]
        if not first:
            continue
        cohort = [r for r in first if num(r, "mis") >= 15]
        top = sorted(first, key=lambda r: -num(r, "gdp"))[:10]
        big = [r["c"] for r in top if r.get("law") == "2" and num(r, "mis") >= 15]
        print("6  %s: %d authorities start at +15 (5 to 15); of the ten largest economies with an adjustable "
              "peg: %s (at least three)  %s" %
              (run, len(cohort), ", ".join(big) or "none", verdict(5 <= len(cohort) <= 15 and len(big) >= 3)))
    # 7
    for run in runs:
        world = sorted((r for r in rows["W"] if r["_file"] == run and 1 <= pulse(r) <= 10), key=pulse)
        if not world:
            continue
        keys = {r.get("key") for r in world}
        lines = [r for r in c if r["_file"] == run and 1 <= pulse(r) <= 10 and r.get("c") in keys]
        wars = sum(num(r, "war") == 1 for r in lines)
        calm = wars < 3 and all(num(r, "inf") == 0 and num(r, "debt") < 0.25 for r in lines)
        low = min(num(r, "cover") for r in world)
        print("7  %s: lowest shadow cover through pulse 10: %d; key currency: %d war pulses, %s  %s" %
              (run, low, wars, "calm, so the criterion applies" if calm else "not calm, so it does not apply",
               verdict(low >= 50) if calm else "n/a"))
    # 8
    start_key = {}
    for r in sorted(rows["W"], key=pulse):
        start_key.setdefault(r["_file"], r.get("key"))
    key_claims = {(r["_file"], pulse(r)): num(r, "key_claims") for r in rows["W"]}
    rivals = [r for r in rows["X"] if pulse(r) <= 20 and r.get("largest_other_claims") != start_key.get(r["_file"])
              and key_claims.get((r["_file"], pulse(r)), 0) > 0
              and num(r, "claims") >= 1.25 * key_claims[(r["_file"], pulse(r))]]
    print("8  a country other than the start's key currency at 1.25 times its claims: %s  %s" %
          (", ".join(sorted({"%s (pulse %d)" % (r["largest_other_claims"], pulse(r)) for r in rivals})) or "none",
           verdict(not rivals)))
    # 9
    for r in rows["W"]:
        if pulse(r) == 0:
            print("9  %s: %s authorities and %s locked subjects at the start (compare with the stage 1 census)" %
                  (r["_file"], r.get("authorities"), r.get("locked")))
    # 10, 11
    first = [r for r in everyone if pulse(r) == 0 and num(r, "banks") > 0]
    last_n = {run: max(pulse(r) for r in c if r["_file"] == run) for run in runs}
    for field in ("bank_ratio", "bank_share"):
        values = [num(r, field) for r in first]
        if not values:
            print("10 %s: no country with a bank level at pulse 0" % field)
            continue
        lines = [percentile(values, q) for q in (0.25, 0.6, 0.9)]
        steps = Counter(depth_of(v, lines) for v in values)
        print("10 %s over %d countries with a bank level: thresholds %.5f / %.5f / %.5f; countries per depth "
              "step 0-3: %s  %s" %
              (field, len(values), lines[0], lines[1], lines[2], " ".join(str(steps[k]) for k in range(4)),
               verdict(all(steps[k] >= 0.1 * len(values) for k in range(4)))))
        falls = []
        for run in runs:
            if run in void:
                continue
            start = {r["c"]: r for r in everyone if r["_file"] == run and pulse(r) == 0}
            end = {r["c"]: r for r in everyone if r["_file"] == run and pulse(r) == last_n[run]}
            top = sorted(start.values(), key=lambda r: -num(r, "gdp"))[:10]
            falls.append(sum(1 for r in top if r["c"] in end and
                             depth_of(num(end[r["c"]], field), lines) < depth_of(num(r, field), lines)))
        if falls:
            print("11 %s: of the ten largest economies, depth lower at the last pulse than at the start, per "
                  "run: %s; median %s  %s" %
                  (field, falls, statistics.median(falls), verdict(statistics.median(falls) == 0)))
    # 12
    years = Counter((r["_file"], r.get("c")) for r in everyone if pulse(r) > 0)
    frag5 = Counter((r["_file"], r.get("c")) for r in everyone if pulse(r) > 0 and num(r, "frag") >= 5)
    stuck = sorted("%s (%d of %d)" % (k[1], v, years[k]) for k, v in frag5.items() if v > 0.1 * years[k])
    print("12 shadow fragility at 5 in over a tenth of a country's years: %s  %s" %
          (", ".join(stuck) or "none", verdict(not stuck)))
    # 13
    for run in runs:
        none = sorted(r["c"] for r in everyone if r["_file"] == run and pulse(r) == 0 and num(r, "banks") == 0)
        if run not in void:
            print("13 %s: %d countries without a bank level at the start: %s" % (run, len(none), ", ".join(none)))
    print("not computed: 1 (error.log, static check), 14 (screenshots); 9 and 13 are printed for the reader")

    # Numbers the gate freezes (retune table of 9.1).
    rev = [num(r, "rev1000") / 1000.0 for r in yearly if num(r, "rev1000") > 0]
    if rev:
        low, high = percentile(rev, 0.1), percentile(rev, 0.9)
        print("weekly revenue / GDP among authorities: median %.5f   10th %.5f   90th %.5f%s" %
              (statistics.median(rev), low, high,
               "   (spread over a factor of three: tell the owner, D24)" if low > 0 and high > 3 * low else ""))
    c4 = [r for r in rows["W"] if pulse(r) > 0]
    if c4:
        print("cover term c4 on in %s of pulses (a constant if over 90%% or under 10%%)" %
              share(sum(num(r, "c4") != 0 for r in c4), len(c4)))
    months = Counter((r["_file"], r.get("c")) for r in rows["M"])
    if months:
        print("monthly lines: %d for %d countries" % (sum(months.values()), len(months)))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
