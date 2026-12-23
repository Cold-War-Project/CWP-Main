#!/usr/bin/env python3
"""Read the currency observer log and print the counts the stage gates ask for (spec 9.1, 9.2, 9.2c, 9.3).

The yearly pulse writes these lines to debug.log while the global flag cwp_fx_debug exists (console, with a
country still selected and before switching to observer mode: effect cwp_fx_debug_on = yes):

    ...CWPFX;C;n=3;c=France;law=2;gdp=412;...        one currency authority, pulse 3 (0 = the start census)
    ...CWPFX;A;n=3;c=France;anchor=United States      its anchor, when it has one
    ...CWPFX;L;n=3;c=Algeria;gdp=..;banks=..;...      one subject inside its overlord's market
    ...CWPFX;W;n=3;key=United States;key_claims=..;cover=98;...   the world
    ...CWPFX;X;n=3;largest_other_claims=...;claims=...
    ...CWPFX;M;c=France;war_months=2                  the monthly step (prototype check of the January order)
    ...CWPFX;E;n=3;c=France;ev=1;ai=1;p=0;eff=27;...  something happened (EVENTS below names the codes; p=1: inside
                                                      step C8 of the yearly pulse)

Usage:  python3 tools/econ_bench/fx_log.py <debug.log> [<debug.log> ...]      one file per run

The 2a criteria are always printed. The 2b, 2c and stage 3 criteria are printed when the log holds what they
read (the live switch was on: stance and event lines, bank and gold fields). Each section ends with the
numbers of the criteria it cannot compute and where they are read instead.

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


EVENTS = {
    1: "devaluation to par", 2: "devaluation to a competitive rate", 3: "revaluation", 4: "float by the control",
    5: "exchange controls", 6: "currency reform", 7: "forced exit", 8: "run opened", 9: "run ended",
    10: "support received", 11: "change of anchor", 12: "defense on", 13: "defense off",
    14: "regime changed by enactment", 21: "stance tight", 22: "stance neutral", 23: "stance easy",
    24: "stance financing", 30: "banking crisis opened", 31: "banking crisis ended", 32: "banks recapitalized",
    40: "gold price raised", 41: "convertibility suspended by the control", 42: "forced suspension",
    43: "the key currency left gold", 44: "key currency changed", 45: "system state changed",
    46: "the key currency returned to gold", 47: "gold defense on", 48: "gold defense off",
}


def ev(rec):
    return int(num(rec, "ev"))


def streaks(flags):
    """Lengths of the runs of True in a list of booleans."""
    out, n = [], 0
    for f in flags:
        if f:
            n += 1
        elif n:
            out.append(n)
            n = 0
    if n:
        out.append(n)
    return out


def by_country(recs):
    out = defaultdict(list)
    for r in recs:
        out[(r["_file"], r.get("c"))].append(r)
    for v in out.values():
        v.sort(key=pulse)
    return out


def gate_2b(rows, runs):
    c, e = [r for r in rows["C"] if pulse(r) > 0], rows["E"]
    if not e and not any("stance" in r for r in c):
        print("\n2b: no stance or event lines (the live switch was off): nothing to judge")
        return
    print("\n---- stage 2b (spec 9.2) ----")
    per = by_country(c)
    # 1
    long_hyper, unexplained = [], []
    for (run, name), recs in per.items():
        if max(streaks([num(r, "inf") == 3 for r in recs]), default=0) > 5:
            long_hyper.append(name)
        for i, r in enumerate(recs):
            if num(r, "inf") == 3 and (i == 0 or num(recs[i - 1], "inf") < 3):
                if not any(num(x, "mf") > 0 for x in recs[max(0, i - 2):i + 1]):
                    unexplained.append("%s (pulse %d)" % (name, pulse(r)))
    print("1  hyperinflation over five years in a row: %s; begun without monetary financing in the two pulses "
          "before (check each for a revolution): %s  %s" %
          (", ".join(sorted(set(long_hyper))) or "none", ", ".join(unexplained) or "none",
           verdict(not long_hyper and not unexplained)))
    # 2
    stable, high = sum(num(r, "inf") == 0 for r in c), sum(num(r, "inf") >= 2 for r in c)
    print("2  price stability in %s of authority-years (at least 60%%); high inflation or worse in %s (at most "
          "10%%)  %s" % (share(stable, len(c)), share(high, len(c)),
                        verdict(c and stable >= 0.6 * len(c) and high <= 0.1 * len(c))))
    # 3
    good = 0
    for run in runs:
        first = [r for r in rows["C"] if r["_file"] == run and pulse(r) == 0 and num(r, "mis") >= 15]
        top = {r["c"] for r in sorted(first, key=lambda r: -num(r, "gdp"))[:5]}
        cut = {r.get("c") for r in e if r["_file"] == run and ev(r) in (1, 2) and pulse(r) <= 8} & top
        good += len(cut) >= 2
        print("3  %s: of the five largest economies that started at +15, devalued within eight years: %s" %
              (run, ", ".join(sorted(cut)) or "none"))
    print("3  runs with two or more: %d of %d (needs three of five)  %s" %
          (good, len(runs), verdict(good >= 3) if len(runs) >= 5 else "needs five runs"))
    # 4
    last = max((pulse(r) for r in c), default=0)
    ok4 = True
    for run in runs:
        counts = [sum(1 for r in e if r["_file"] == run and ev(r) in (1, 2) and lo < pulse(r) <= lo + 10)
                  for lo in range(0, last - last % 10, 10)]
        ok4 = ok4 and all(5 <= n <= 15 for n in counts)
        print("4  %s: devaluations in each full decade: %s (5 to 15)" % (run, counts or "no full decade"))
    print("4  %s" % verdict(ok4))
    # 5
    open_by_year = Counter((r["_file"], pulse(r)) for r in c if num(r, "open") == 1)
    most = max(open_by_year.values(), default=0)
    longest = max((max(streaks([num(r, "open") == 1 for r in recs]), default=0) for recs in per.values()), default=0)
    ended, forced = sum(ev(r) == 9 for r in e), sum(ev(r) == 7 for r in e)
    twice = []
    for (run, name), recs in by_country(e).items():
        n = 0
        for r in recs:
            if ev(r) == 8:
                n = 0
            elif ev(r) == 10:
                n += 1
                if n == 2:
                    twice.append(name)
    print("5  most runs open at one January count: %d (under 10); longest run: %d January counts in a row (four "
          "or fewer is 48 months or less); runs ended: %d, of them forced: %d (at most half); support twice in one "
          "run: %s  %s" % (most, longest, ended, forced, ", ".join(twice) or "none",
                           verdict(most < 10 and longest <= 4 and 2 * forced <= ended and not twice)))
    # 6
    ai = [r for r in c if num(r, "ai") == 1]
    fin_peace = sorted({r["c"] for r in ai if num(r, "stance") == -2 and num(r, "war_months") == 0})
    easy = sorted({r["c"] for r in ai if num(r, "stance") == -1 and num(r, "bc") == 0})
    stock = sorted({r["c"] for r in ai if num(r, "easy") > 12})
    late = sorted({r.get("c") for r in e if num(r, "ai") == 1 and 21 <= ev(r) <= 24 and num(r, "p") == 0})
    flips = []
    for (run, name), recs in by_country([r for r in e if ev(r) == 14 and num(r, "ai") == 1]).items():
        if any(pulse(b) - pulse(a) < 5 for a, b in zip(recs, recs[1:])):
            flips.append(name)
    print("6  AI: monetary financing in a year without a war month: %s; easy money outside a banking crisis: %s; "
          "over 12 months of easy credit: %s; stance changed outside the January count (an IMF programme start is "
          "allowed): %s; two enactments within five years: %s  %s" %
          (tuple(", ".join(x) or "none" for x in (fin_peace, easy, stock, late, flips)) +
           (verdict(not (fin_peace or easy or stock or flips)),)))
    # 7
    years = sorted({(r["_file"], pulse(r)) for r in c})
    defaults = [r for r in c if num(r, "default") == 1]
    per_year = len(defaults) / len(years) if years else 0
    ai_def = [num(r, "inf") for r in defaults if num(r, "ai") == 1]
    med = statistics.median(ai_def) if ai_def else 0
    print("7  states in default per January count: mean %.1f (compare with the control run); median inflation step "
          "of a defaulted AI state: %s (1 or less)  %s" % (per_year, med, verdict(med <= 1)))
    print("not computed: 8, 9, 12 (bureaucracy, trade and construction against the control: tools/econ_bench), "
          "10 (screenshots, error.log), 11 (hands-on session), 13 (two console arms: compare dry= of the arm and "
          "its twin in the C lines)")


def gate_2c(rows, runs):
    c, e = [r for r in rows["C"] + rows["L"] if pulse(r) > 0], rows["E"]
    if not any("bc" in r for r in c):
        return
    print("\n---- stage 2c (spec 9.2c) ----")
    per = by_country(c)
    # 1
    opened = Counter(r["_file"] for r in e if ev(r) == 30)
    print("1  banking crises opened per run: %s (1 to 15)  %s" %
          (", ".join("%d" % opened[r] for r in runs), verdict(all(1 <= opened[r] <= 15 for r in runs))))
    # 2
    longest = max((max(streaks([num(r, "bc") == 1 for r in recs]), default=0) for recs in per.values()), default=0)
    soon = []
    for (run, name), recs in by_country([r for r in e if ev(r) in (30, 31, 32)]).items():
        end = None
        for r in recs:
            if ev(r) in (31, 32):
                end = pulse(r)
            elif end is not None and pulse(r) - end < 3:
                soon.append(name)
    print("2  longest crisis: open at %d January counts (five or fewer); reopened within three years: %s  %s" %
          (longest, ", ".join(soon) or "none", verdict(longest <= 5 and not soon)))
    # 3
    odd = []
    for r in e:
        if ev(r) == 30 and num(r, "rank") >= 5 and num(r, "shock") == 0:
            odd.append("%s (pulse %d)" % (r.get("c"), pulse(r)))
    print("3  great powers that entered a banking crisis with no shock logged: %s  %s" %
          (", ".join(odd) or "none", verdict(not odd)))
    # 4
    twin_runs = {r["_file"] for r in c if num(r, "bc") == 1 and num(r, "open") == 1}
    stuck = sorted({name for (run, name), recs in per.items()
                    if max(streaks([num(r, "bc") == 1 and num(r, "open") == 1 for r in recs]), default=0) > 2})
    print("4  runs with a currency and banking crisis: %d of %d (at least two of five); still both open at a third "
          "January count: %s  %s" % (len(twin_runs), len(runs), ", ".join(stuck) or "none",
                                     verdict(len(twin_runs) >= 2 and not stuck)))
    # 5
    bad = sorted({r.get("c") for r in e if ev(r) == 32 and num(r, "ai") == 1 and
                  (num(r, "depth") < 2 or num(r, "borrowing") == 1)})
    print("5  AI rescues at depth 0 or 1, or while borrowing: %s  %s" % (", ".join(bad) or "none", verdict(not bad)))
    # 6
    auth = [r for r in rows["C"] if pulse(r) > 0]
    moved = sum(1 for r in auth if num(r, "p12") == 1 and num(r, "target") != num(r, "target_no12"))
    print("6  the credit boom term changed the step the pressure points to in %s of authority-years (under 5%%)  %s"
          % (share(moved, len(auth)), verdict(auth and moved < 0.05 * len(auth))))
    print("not computed: 7 (the 2b section above repeats criteria 1, 2, 5 and 7; shots G9 and G12)")


def gate_3(rows, runs):
    w, e = rows["W"], rows["E"]
    if not any("band" in r for r in w):
        return
    print("\n---- stage 3 (spec 9.3) ----")
    # 1
    for r in w:
        if pulse(r) == 0:
            ok = num(r, "cover") == 100 and num(r, "system") == 1 and num(r, "peg_share") >= 50
            print("1  %s: day 1 cover %d, system state %d, peg share %d  %s" %
                  (r["_file"], num(r, "cover"), num(r, "system"), num(r, "peg_share"), verdict(ok)))
    for run in runs:
        world = sorted((r for r in w if r["_file"] == run and pulse(r) > 0), key=pulse)
        if not world:
            continue
        ev_run = [r for r in e if r["_file"] == run]
        left = [pulse(r) for r in ev_run if ev(r) == 43]
        low = min(num(r, "cover") for r in world)
        on_gold_end = num(world[-1], "key_law") == 1
        # 2, 3: the two arms are the same reading; the reader knows which arm the file is.
        print("2/3 %s: lowest cover %d; on gold at the last pulse: %s; the key currency left gold at pulse: %s "
              "(arm A: never, and the cover never under 75; arm B: before pulse 19)" %
              (run, low, "yes" if on_gold_end else "no", ", ".join("%d" % n for n in left) or "never"))
        # 4a: the path equals the sum of the logged terms (yearly terms at the pulse, the rest between pulses).
        wrong = []
        for r in world:
            if num(r, "key_law") != 1:
                continue
            yearly = sum(num(r, k) for k in ("c1", "c2", "c3", "c4", "c6", "c7"))
            want = max(0, min(150, num(r, "cover_prev") + yearly))
            if want != num(r, "cover"):
                wrong.append(pulse(r))
        print("4  %s: pulses where the cover is not last year's plus the logged terms: %s  %s" %
              (run, wrong or "none", verdict(not wrong)))
        # 4b: every suspension has a cause in the log before it.
        key = {pulse(r): r.get("key") for r in world}
        for n in left:
            keyname = key.get(n) or key.get(n - 1)
            kc = [r for r in rows["C"] if r["_file"] == run and r.get("c") == keyname and 0 < pulse(r) <= n]
            wars = sum(num(r, "war") == 1 for r in kc)
            debt25 = sum(num(r, "debt") >= 0.25 for r in kc)
            wardebt = sum(num(r, "war") == 1 and num(r, "debt") >= 0.5 for r in kc)
            raised = any(ev(r) == 40 and pulse(r) <= n for r in ev_run)
            stall = max((num(r, "stall") for r in world if pulse(r) <= n), default=0)
            cause = wars >= 8 or debt25 >= 5 or wardebt >= 3 or (raised and stall >= 3)
            print("4  %s: left gold at pulse %d after %d war pulses, %d at debt 0.25 or more, %d war pulses at "
                  "debt 0.5 or more, gold price raised: %s, stall count %d  %s" %
                  (run, n, wars, debt25, wardebt, "yes" if raised else "no", stall, verdict(cause)))
        short_unseen = [pulse(r) for r in world if num(r, "key_law") == 1 and num(r, "cover") < 50
                        and num(r, "band") < 2]
        print("4  %s: pulses with the cover under 50 and no short band stored: %s  %s" %
              (run, short_unseen or "none", verdict(not short_unseen)))
        back = [pulse(r) for r in ev_run if ev(r) == 46]
        if back:
            print("4  %s: returned to gold at pulse %s: compare the cover in the W lines either side" % (run, back))
        # 5
        first_key = world[0].get("key")
        print("5  %s: the key currency is %s at the first pulse and %s at the last; changes of key currency: %d" %
              (run, first_key, world[-1].get("key"), sum(ev(r) == 44 for r in ev_run)))
        # 6
        for n in left:
            hit = sorted({r.get("c") for r in ev_run if ev(r) == 8 and n <= pulse(r) <= n + 1})
            states = {num(r, "system") for r in world if n <= pulse(r) <= n + 10}
            told = any(ev(r) == 45 and n <= pulse(r) <= n + 10 for r in ev_run)
            print("6  %s: runs opened in the year after the suspension at pulse %d: %s (were they followers, and "
                  "was the suspension the cause?); system state 2 or 3 within ten years: %s; change reported: %s"
                  % (run, n, ", ".join(hit) or "none", "yes" if states & {2, 3} else "no", "yes" if told else "no"))
    # 7
    pegged = [r for r in rows["C"] if pulse(r) > 0 and num(r, "law") in (1, 2, 3) and "p11" in r]
    moved = sum(1 for r in pegged if num(r, "p11") == 1 and num(r, "target") != num(r, "target_no11"))
    print("7  the scarce reserves term changed the step the pressure points to in %s of the years of pegged "
          "authorities (under 20%%)  %s" % (share(moved, len(pegged)), verdict(pegged and moved < 0.2 * len(pegged))))
    print("not computed: 8 (the 2b section above repeats criteria 1, 2, 5 and 7; shot G8; error.log)")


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
    gate_2b(rows, runs)
    gate_2c(rows, runs)
    gate_3(rows, runs)
    if rows["E"]:
        names = Counter(EVENTS.get(ev(r), "code %d" % ev(r)) for r in rows["E"])
        print("\nevents logged: " + "; ".join("%s %d" % kv for kv in sorted(names.items())))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
