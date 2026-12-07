"""Metrics and REPORT-longterm.md for the long-term economy program (see longterm.py for the extraction).

Every target of JUDGED-2 section 2 is one row: the run median, the control median, the verdict on the median
(PASS / FAIL / between / n/a) and how many runs pass on their own. "Holds" in the plan means 3 of 4 runs.
"""
from __future__ import annotations

import math
import statistics
from collections import defaultdict

from . import longterm as L

INF = math.inf
BI = L.BRITISH_ISLES


# ----------------------------------------------------------------------------------------------------------------
# access
# ----------------------------------------------------------------------------------------------------------------

def _dyears(d: str) -> float:
    y, m, dd = (int(x) for x in d.split(".")[:3])
    return y + (m - 1) / 12 + (dd - 1) / 365


def cty(run, year, tag):
    s = run["samples"].get(year)
    if not s:
        return None
    for t in (L.INDIA_TAGS if tag == "IND" else [tag]):
        if t in s["countries"]:
            return s["countries"][t]
    return None


def full(run, year, tag):
    c = cty(run, year, tag)
    return c if c is not None and "sector" in c else None


def years_of(run, lo=0, hi=9999, only_full=False):
    return [y for y, s in run["samples"].items() if lo <= y <= hi and (s["full"] or not only_full)]


def med(vals):
    v = [x for x in vals if x is not None]
    return statistics.median(v) if v else None


def _ratio(a, b):
    """a / b; a zero control with a positive run is infinitely worse (INF), 0 over 0 is 1."""
    if a is None or b is None:
        return None
    if b == 0:
        return 1.0 if a == 0 else INF
    return a / b


# ----------------------------------------------------------------------------------------------------------------
# per-run metrics: each takes (run) and returns a number or None
# ----------------------------------------------------------------------------------------------------------------

def pop(run, tag, year):
    c = cty(run, year, tag)
    return c["population"] / 1e6 if c else None


def growth_pa(run, tag, y0, y1):
    """Annualised population growth between two labelled samples, by their real dates."""
    a, b = cty(run, y0, tag), cty(run, y1, tag)
    if not a or not b or not a["population"]:
        return None
    dt = _dyears(run["samples"][y1]["date"]) - _dyears(run["samples"][y0]["date"])
    return (b["population"] / a["population"]) ** (1 / dt) - 1 if dt > 0 else None


def last_year(run):
    return max(run["samples"]) if run["samples"] else None


def famine_total(run, tags=None):
    """Deaths of every famine seen in the run's samples, each famine (state, start date) counted at its largest
    reading. A lower bound: famines that start and end between two saves are never seen, and a famine's
    deaths after its last save before it ends are lost."""
    seen = {}
    for y, s in run["samples"].items():
        for t, c in s["countries"].items():
            if tags and c["tag"] not in tags:
                continue
            for st, start, deaths in c.get("famine", []):
                k = (c["cid"], st, start)
                seen[k] = max(seen.get(k, 0.0), deaths)
    return sum(seen.values())


def unemployment(run, tag, year):
    c = cty(run, year, tag)
    return c["unemployed"] / c["pop_workforce"] if c and c["pop_workforce"] else None


def subs(run, tag, year):
    c = cty(run, year, tag)
    return c["subsistence_share"] if c else None


def land_terms(run, tag, year):
    """R (arable land per million people), S (average SoL), the urban ratio U/(U+A), and the room and urban
    modifier multipliers JUDGED-2 lever 1 prescribes for them (K = 25, urban cap 10)."""
    c = cty(run, year, tag)
    if not c or not c["population"]:
        return None
    R = c["arable"] / (c["population"] / 1e6)
    S = c["sol"] or 0.0
    cl = lambda x: min(max(x, 0.0), 1.0)
    room = round(25 * cl((R - 40) / 40) * cl((S - 20) / 6))
    out = {"R": R, "S": S, "room_model": room, "room_var": c.get("vars", {}).get("cwp_demog_room"),
           "urban_var": c.get("vars", {}).get("cwp_demog_urban")}
    if "urban_levels" in c:
        U = c["urban_levels"]
        out["U"] = U
        out["urban_ratio"] = U / (U + c["arable"]) if U + c["arable"] else None
        out["urban_model"] = round(10 * out["urban_ratio"]) if out["urban_ratio"] is not None else None
    return out


def peasant_flows(run, tag, years=(1950, 1953, 1955)):
    """Median over the full samples in `years`: peasant -> non-peasant and peasant -> laborer transfers (last week)
    per million peasant workers, and the laborer qualification stock a peasant holds."""
    ex, lab, q, below = [], [], [], []
    for y in years:
        c = full(run, y, tag)
        p = c.get("pops") if c else None
        if not p or p["peasant_wf"] <= 0:
            continue
        t = c.get("peasant_transfers", {})
        m = p["peasant_wf"] / 1e6
        ex.append(sum(v for k, v in t.items() if k != "peasants") / m)
        lab.append(t.get("laborers", 0) / m)
        q.append(p["peasant_q"] / p["peasant_wf"])
        below.append(p["peasant_wf_below"] / p["peasant_wf"])
    return {"exit": med(ex), "to_laborer": med(lab), "qual": med(q), "below": med(below), "n": len(ex)}


def soldier_route(run, tag, year):
    """R7 side route (peasant -> soldier -> unemployed soldier -> laborer): soldiers (workforce), soldier pops with
    no workplace (unemployed soldiers), their share of the country's workforce, and last week's transfers
    peasants -> soldiers and soldiers -> laborers (full samples only)."""
    c = full(run, year, tag)
    if not c or "soldiers_wf" not in c:
        return None
    wf = c["pop_workforce"]
    return {"soldiers": c["soldiers_wf"], "unemployed": c["soldiers_unemployed"],
            "share": c["soldiers_unemployed"] / wf if wf else None,
            "p2s": c.get("peasant_transfers", {}).get("soldiers", 0), "s2l": c.get("soldier_transfers", {}).get("laborers", 0)}


def mobility_group(run, year=1950):
    """Countries the engine check applies to: those whose country variables show a mobility value <= -0.5
    (any `cwp_mobil*` variable), else the four poor peasant economies RUS, PRC, HND, BRZ."""
    s = run["samples"].get(year)
    g = []
    if s:
        for c in s["countries"].values():
            if c["tag"] in L.FOCUS and any("mobil" in k and v <= -0.5 for k, v in (c.get("vars") or {}).items()):
                g.append(c["tag"])
    return g or ["RUS", "PRC", "HND", "BRZ"]


def group_flow(run, years=(1950, 1953, 1955)):
    """Peasant -> laborer transfers per million peasant workers, summed over the mobility group, median of the samples."""
    out = []
    for y in years:
        tags = mobility_group(run)
        n = w = 0.0
        for t in tags:
            c = full(run, y, t)
            p = c.get("pops") if c else None
            if p and p["peasant_wf"] > 0:
                n += c.get("peasant_transfers", {}).get("laborers", 0)
                w += p["peasant_wf"] / 1e6
        if w:
            out.append(n / w)
    return med(out)


def inst(run, tag, year, key):
    c = cty(run, year, tag)
    if not c or not c.get("institutions"):
        return None
    return c["institutions"].get(key, 0.0)  # the save writes no record for a level-0 institution


def auto(run, tag, year):
    c = full(run, year, tag)
    a = c.get("auto") if c else None
    if not a or not a["auto_levels"]:
        return None
    return {"era3": a["era3"] / a["elig3"] if a["elig3"] else None, "adopt": a["auto_on"] / a["auto_levels"],
            "rung": a["rung_sum"] / a["auto_levels"], "all_rung": a["all_rung_sum"] / a["all_levels"] if a["all_levels"] else None}


def emp_share(run, tag, year, sector):
    c = full(run, year, tag)
    if not c:
        return None
    j = c["sector"]["jobs"]
    tot = sum(j.values())
    return j[sector] / tot if tot else None


def va_share(run, tag, year, sector):
    c = full(run, year, tag)
    if not c or not c["sector"]["va_pos"]:
        return None
    return c["sector"]["va"][sector] / c["sector"]["va_pos"]


def mfg_per_worker(run, tag, year):
    c = full(run, year, tag)
    m = c["sector"]["mfg"] if c else None
    return (m["out_base"] - m["in_base"]) / m["jobs"] if m and m["jobs"] else None


def pool(run, tag, year):
    c = cty(run, year, tag)
    if not c or not c["gdp"]:
        return None
    return {"pool_gdp": c["investment_pool"] / c["gdp"],
            "spend_in": c["pool_spend"] / c["pool_inflow"] if c.get("pool_inflow") else None,
            "inflow": c.get("pool_inflow"), "spend": c.get("pool_spend")}


def bur_ratio(run, tag, lo=1955, hi=1985):
    v = []
    for y in years_of(run, lo, hi):
        c = cty(run, y, tag)
        if c and c.get("bureaucracy_produced"):
            v.append(c["bureaucracy_used"] / c["bureaucracy_produced"])
    return med(v)


def bur_surplus(run, tag, lo=1955, hi=1985):
    """(produced - used) / produced, median of the samples in lo..hi."""
    v = []
    for y in years_of(run, lo, hi):
        c = cty(run, y, tag)
        if c and c.get("bureaucracy_produced"):
            v.append((c["bureaucracy_produced"] - c["bureaucracy_used"]) / c["bureaucracy_produced"])
    return med(v)


def command_defaults(run):
    """Tags that were in default in a sample while on law_command_economy: {tag: [years]}."""
    out = defaultdict(list)
    for y, s in run["samples"].items():
        for c in s["countries"].values():
            if c.get("cmd") and c.get("in_default"):
                out[c["tag"]].append(y)
    return dict(out)


def command_economies(run):
    out = set()
    for s in run["samples"].values():
        out |= {c["tag"] for c in s["countries"].values() if c.get("cmd")}
    return out


def inst_cuts(run, tag):
    """Number of times the institution-level sum fell between two consecutive samples."""
    prev, n = None, 0
    for y in sorted(run["samples"]):
        c = cty(run, y, tag)
        if c and c.get("institution_sum") is not None:
            if prev is not None and c["institution_sum"] < prev:
                n += 1
            prev = c["institution_sum"]
    return n


def gdp(run, tag, year):
    c = cty(run, year, tag)
    return c["gdp"] if c else None


def workforce(run, tag, year):
    c = cty(run, year, tag)
    return c["pop_workforce"] if c else None


def culture_mix(run, tag, year):
    c = cty(run, year, tag)
    cp = c.get("culture_pop") if c else None
    if not cp:
        return None
    tot = sum(cp.values())
    prim = set(c.get("primary", []))
    return {"total": tot, "bi_share": sum(v for k, v in cp.items() if k in BI) / tot if tot else None,
            "nonprimary": sum(v for k, v in cp.items() if k not in prim), "nonprimary_share":
            sum(v for k, v in cp.items() if k not in prim) / tot if tot else None}


def foreign_share(run, tag, year):
    m = culture_mix(run, tag, year)
    return 1 - m["bi_share"] if m and m["bi_share"] is not None else None


def weekly_net_migration_per_m(run, tag, year):
    c = cty(run, year, tag)
    if not c or not c["population"]:
        return None
    return (c["mig_in"] - c["mig_out"]) / (c["population"] / 1e6)


def episodes(run):
    """Mass-migration episodes: a marker (state, culture, origin) counted once, at the first save that shows it.
    -> list of dicts. A marker that appears and ends between two saves is never seen."""
    seen = {}
    for d in run["markers"]:
        for sid, region, tag, cult, origin, spop, cpop in d["markers"]:
            k = (sid, cult, origin)
            if k not in seen:
                seen[k] = {"date": d["date"], "state": region, "target": tag, "culture": cult, "origin": origin,
                           "state_pop": spop, "culture_pop": cpop, "growth": 0}
            else:
                seen[k]["growth"] = max(seen[k]["growth"], cpop - seen[k]["culture_pop"])
    return list(seen.values())


# ----------------------------------------------------------------------------------------------------------------
# verdicts
# ----------------------------------------------------------------------------------------------------------------

def band(pl, ph, fl, fh):
    def f(v):
        if v is None:
            return "n/a"
        if pl <= v <= ph:
            return "PASS"
        if v < fl or v > fh:
            return "FAIL"
        return "between"
    return f


def le(p, f):
    return band(-INF, p, -INF, f)


def ge(p, f):
    return band(p, INF, f, INF)


def info(v):
    return "info" if v is not None else "n/a"


class Report:
    def __init__(self, runs, controls):
        self.runs, self.controls = runs, controls
        self.out = []
        self.rows = []     # machine-readable copy of every target row
        self.guards = {}   # guard name -> (breached?, text)

    def md(self, s=""):
        self.out.append(s)

    def per(self, fn, runs=None):
        return [fn(r) for r in (runs if runs is not None else self.runs)]

    def ctrl(self, fn):
        return med([fn(r) for r in self.controls])

    def row(self, section, label, spec, fn, verdict, fmt="{:.1f}", ctrl_fn=None, rel=False, unit=""):
        """One target. fn(run) -> value; with rel=True the value is divided by the control median of fn."""
        c = self.ctrl(ctrl_fn or fn)
        vals = [fn(r) for r in self.runs]
        if rel:
            vals = [_ratio(v, c) for v in vals]
        m = med(vals)
        v = verdict(m)
        k = sum(1 for x in vals if verdict(x) == "PASS")
        n = sum(1 for x in vals if x is not None)
        f = lambda x: "n/a" if x is None else fmt.format(x) + unit
        cell_c = f(c) if not rel else f(c) + " (base)"
        self.md(f"| {label} | {spec} | {f(m)} | {cell_c} | **{v}** | {k}/{n} |")
        self.rows.append({"section": section, "label": label, "spec": spec, "median": m, "control": c, "verdict": v,
                          "runs_pass": k, "runs": n, "values": vals})
        return m, vals

    def head(self, cols="| target | pass / fail line | run median | control | verdict | runs passing |"):
        self.md(cols)
        self.md("|---|---|---:|---:|---|---:|")

    def table(self, title, header, rows):
        if title:
            self.md(f"**{title}**\n")
        self.md("| " + " | ".join(header) + " |")
        self.md("|" + "|".join("---" if i == 0 else "---:" for i in range(len(header))) + "|")
        for r in rows:
            self.md("| " + " | ".join(r) + " |")
        self.md()


def fx(v, f="{:.1f}", scale=1.0):
    return "n/a" if v is None else f.format(v * scale)


def series_table(rep, title, tags, years, fn, f="{:.1f}", scale=1.0):
    rows = []
    for t in tags:
        rows.append([t] + [fx(med([fn(r, t, y) for r in rep.runs]), f, scale) for y in years])
    rep.table(title, ["tag"] + [str(y) for y in years], rows)


# ----------------------------------------------------------------------------------------------------------------
# sections
# ----------------------------------------------------------------------------------------------------------------

def sec_population(rep):
    R = rep.runs
    rep.md("## 1. Lever 1: population (`econ/demography`)\n")
    rep.md("Population is summed from the states' `pop_statistics` (the country-level count can lag). Medians over "
           f"{len(R)} run(s); control = {len(rep.controls)} run(s).\n")
    ys = [1946, 1950, 1960, 1970, 1980, 1990, 1991]
    series_table(rep, "Population (M), run median", ["USA", "GBR", "FRA", "GER", "JAP", "RUS", "PRC", "IND", "BRZ", "SOK", "IDS"],
                 ys, pop, "{:.1f}")
    rows = []
    for t in ["USA", "RUS", "PRC", "IND", "GBR"]:
        rows.append([t] + [fx(med([((full(r, y, t) or {}).get("pops") or {}).get("pop") and full(r, y, t)["pops"]["pop"] / 1e6 for r in R]), "{:.1f}") for y in (1950, 1965, 1980, 1990)])
    rep.table("Population from the pops themselves (workforce + dependents), full samples; differs from the state strata sums above by up to 0.5%",
              ["tag", "1950", "1965", "1980", "1990"], rows)
    dec = [(1950, 1960), (1960, 1970), (1970, 1980), (1980, 1990)]
    rows = []
    for t in ["USA", "GBR", "JAP", "FRA", "RUS"]:
        rows.append([t] + [fx(med([growth_pa(r, t, a, b) for r in R]), "{:.2f}%", 100) for a, b in dec])
    rep.table("Population growth a year by decade, run median", ["tag"] + [f"{a}-{b}" for a, b in dec], rows)
    rows = []
    for t in ["USA", "GBR"]:
        rows.append([t] + [fx(med([weekly_net_migration_per_m(r, t, y) for r in R]), "{:.0f}") for y in (1950, 1960, 1970, 1980, 1990)])
    rep.table("Net immigration in the sampled week, per million residents (weekly_immigration - weekly_emigration; one week, so noisy)",
              ["tag", "1950", "1960", "1970", "1980", "1990"], rows)

    rep.md("**Land and urbanization terms** (R = arable land per million people, S = average SoL, U = urban-centre levels, A = arable "
           "land; modifier multipliers computed as JUDGED-2 prescribes: room = round(25 x clamp((R-40)/40) x clamp((S-20)/6)), urban = "
           "round(10 x U/(U+A)). `cwp_demog_room`/`cwp_demog_urban` are the build's own country variables, read when the build has them).\n")
    rows = []
    for t in ["USA", "GBR", "JAP", "FRA", "HND", "PRC"]:
        for y in (1950, 1965, 1980):
            lts = [land_terms(r, t, y) for r in R]
            lts = [x for x in lts if x]
            if not lts:
                continue
            g = lambda k, f="{:.1f}": fx(med([x.get(k) for x in lts]), f)
            rows.append([t, str(y), g("R", "{:.0f}"), g("S"), g("U", "{:.0f}"), g("urban_ratio", "{:.3f}"), g("room_model", "{:.0f}"),
                         g("urban_model", "{:.0f}"), g("room_var", "{:.0f}"), g("urban_var", "{:.0f}")])
    rep.table("", ["tag", "year", "R", "S", "U", "U/(U+A)", "room (model)", "urban (model)", "cwp_demog_room", "cwp_demog_urban"], rows)

    rep.md("### Targets (run median against the same-base control)\n")
    rep.head()
    S = "pop"
    rep.row(S, "US population 1950 (M)", "pass 146-158, fail outside 140-165", lambda r: pop(r, "USA", 1950), band(146, 158, 140, 165))
    rep.row(S, "US population 1990 (M)", "pass 235-262, fail < 228 or > 270", lambda r: pop(r, "USA", 1990), band(235, 262, 228, 270))

    def usdec(r):
        a, b = growth_pa(r, "USA", 1950, 1960), growth_pa(r, "USA", 1980, 1990)
        return None if a is None or b is None else (b - a) * 100
    rep.row(S, "US growth 1980-90 minus 1950-60 (points a year)", "pass < 0 (falling), fail > 0 (rising)", usdec, band(-INF, -1e-9, -INF, 1e-9), "{:+.2f}")
    for t, y, nm in (("IND", 1990, "India"), ("PRC", 1990, "PRC"), ("SOK", 1980, "Nigeria (SOK)"), ("IDS", 1980, "Indonesia (IDS)")):
        rep.row(S, f"{nm} population {y}, ratio to control", "pass within +-5%, fail outside +-8%",
                lambda r, t=t, y=y: pop(r, t, y), band(0.95, 1.05, 0.92, 1.08), "{:.3f}", rel=True)

    def decades_above(tag):
        def f(r):
            n, seen = 0, 0
            for a, b in ((1960, 1970), (1970, 1980), (1980, 1990)):
                g, u = growth_pa(r, tag, a, b), growth_pa(r, "USA", a, b)
                if g is not None and u is not None:
                    seen += 1
                    n += g > u
            return n if seen else None
        return f
    for t in ("GBR", "JAP"):
        rep.row(S, f"{t} decades (1960s-80s) with growth above the US's", "pass 0, fail >= 2", decades_above(t), le(0, 1), "{:.0f}")
    rep.row(S, "Famine deaths seen, run total over control (lower bound, see notes)", "pass <= 1.25x, fail > 1.5x",
            famine_total, le(1.25, 1.5), "{:.0f}", rel=True)
    gc, wc = rep.ctrl(lambda r: gdp(r, "USA", 1991)), rep.ctrl(lambda r: workforce(r, "USA", 1991))
    gr = [_ratio(gdp(r, "USA", 1991), gc) for r in R]
    wr = [_ratio(workforce(r, "USA", 1991), wc) for r in R]

    def gv(g, w):
        if g is None:
            return "n/a"
        return "PASS" if g >= 1.08 else ("FAIL" if g < 1.03 and w is not None and w >= 1.15 else "between")
    m, mw = med(gr), med(wr)
    rep.md(f"| US GDP 1991, ratio to control | pass >= 1.08; fail < 1.03 with US workforce up >= 15% (labour not converting to output: stop, diagnose) | {fx(m, '{:.3f}')} (workforce {fx(mw, '{:.3f}')}) | n/a | **{gv(m, mw)}** | "
           f"{sum(1 for g, w in zip(gr, wr) if gv(g, w) == 'PASS')}/{sum(1 for g in gr if g is not None)} |")
    rep.rows.append({"section": S, "label": "US GDP 1991 vs control", "median": m, "workforce_ratio": mw, "verdict": gv(m, mw), "values": gr})
    rep.md()
    fam = rep.per(famine_total)
    rep.md(f"Famine deaths seen per run: {', '.join(f'{x:,.0f}' for x in fam)}; control {rep.ctrl(famine_total):,.0f}.\n")


def sec_peasants(rep):
    R = rep.runs
    rep.md("## 2. Lever 2: depeasantization and institutions (`econ/peasant-mobility`)\n")
    rep.md("Subsistence share = subsisting workforce / (subsisting + salaried + unemployed). Peasant flows come from the "
           "buildings' `employee_transfers` (the last week's pop-type changes; `old_pop_type=peasants`, `new_pop_type` other) per "
           "million peasant workers (`pops` of type peasants), median of the full samples 1950, 1953, 1955.\n")
    ys = [1946, 1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990]
    series_table(rep, "Subsistence share of the workforce (%), run median", ["RUS", "PRC", "IND", "BRZ", "JAP", "USA", "GBR"], ys, subs, "{:.1f}", 100)
    rows = []
    for t in ["RUS", "PRC", "IND", "BRZ", "JAP", "USA", "GBR", "ITA", "FRA"]:
        fl = [peasant_flows(r, t) for r in R]
        g = lambda k, f="{:.0f}": fx(med([x[k] for x in fl]), f)
        rows.append([t, g("exit"), g("to_laborer"), g("qual", "{:.2f}"), g("below", "{:.2f}")])
    rep.table("Peasant flows 1950-55", ["tag", "peasant to non-peasant (per M peasants, last week)", "of which to laborer",
                                       "laborer qualification stock per peasant worker", "share of peasants whose stock < workforce"], rows)
    rows = []
    for t in ["RUS", "PRC", "IND", "BRZ", "JAP", "USA"]:
        row = [t]
        for y in (1950, 1965, 1980):
            row.append(f"{fx(med([inst(r, t, y, 'schools') for r in R]), '{:.0f}')} / {fx(med([inst(r, t, y, 'administration') for r in R]), '{:.0f}')}")
        rows.append(row)
    rep.table("Institution levels, schools / administration", ["tag", "1950", "1965", "1980"], rows)
    rows, flagged = [], []
    for t in ["RUS", "PRC", "IND", "BRZ"]:
        for y in (1950, 1953, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990):
            sr = [soldier_route(r, t, y) for r in R]
            sr = [x for x in sr if x]
            if not sr:
                continue
            g = lambda k, f="{:,.0f}", sc=1: fx(med([x[k] for x in sr]), f, sc)
            shs = [x["share"] for x in sr if x["share"] is not None]
            sh = max(shs) if shs else None   # worst run: one run over 2% is enough to flag
            flag = sh is not None and sh > 0.02
            if flag:
                flagged.append(f"{t} {y}")
            rows.append([t, str(y), g("soldiers"), g("unemployed"), fx(sh, "{:.2f}%", 100) + (" **FLAG**" if flag else ""), g("p2s"), g("s2l")])
    rep.table("R7 side route: soldiers and unemployed soldiers (soldier pops with no workplace), workers; share = unemployed soldiers / workforce "
              "(flag above 2%); transfers are the last week's pop-type changes, peasants to soldiers and soldiers to laborers",
              ["tag", "year", "soldiers", "unemployed soldiers", "share of workforce (worst run)", "peasant to soldier (week)", "soldier to laborer (week)"], rows)
    rep.md("R7 flag (unemployed soldiers above 2% of the workforce in any run; unemployed = soldier pops with no workplace at all, a partly employed pop is not counted, so this can understate; total soldiers are shown for the other reading): " + (", ".join(flagged) or "none") + ".\n")
    rep.rows.append({"section": "peas", "label": "R7 unemployed soldiers > 2% of workforce", "median": len(flagged), "verdict": "FLAG" if flagged else "ok", "flagged": flagged})
    mobil = {r["name"]: [c["vars"] for s in r["samples"].values() for c in s["countries"].values() if c.get("vars")][:1] for r in R}
    rep.md("Script variables matching `cwp_demog_*`/`cwp_mobil*`/`cwp_peasant*` found in the saves: "
           + ("; ".join(f"{k}: {v}" for k, v in mobil.items() if v) or "none (the build under test has no mobility modifier yet; the engine-check group then falls back to RUS, PRC, HND and BRZ. The modifier itself is script-only and not in the save, so mobility_mult can only be read through a variable the build records)") + ".\n")

    rows = []
    for t in ("USA", "RUS", "PRC", "IND", "BRZ"):
        for y in (1965, 1980):
            ps = [((full(r, y, t) or {}).get("pops") or {}) for r in R]
            ps = [p for p in ps if p.get("pop")]
            if not ps:
                continue
            bands = {}
            for p in ps:
                for k, v in p["sol"].items():
                    bands[k] = bands.get(k, 0) + v / p["pop"] / len(ps)
            rows.append([t, str(y)] + [f"{bands.get(str(b), 0) * 100:.0f}" for b in range(0, 65, 5)] + [fx(med([p["lit"] / p["pop"] for p in ps]), "{:.2f}")])
    rep.table("Pop-weighted SoL bands (% of people by previous_quality_of_life, 5-point bands from 0; last band 60+) and pop-level literacy (num_literate / people; the country channel reads higher)",
              ["tag", "year"] + [str(b) for b in range(0, 65, 5)] + ["literacy"], rows)
    rep.md("**Basis of the population targets:** the headline population is the sum of the states' strata (`pop_statistics`); the pops table above sums workforce + dependents "
           "(US 1980: 161.7 against 162.1 M; JUDGED-2's P0 reference 162.1 is the pops basis). Targets are read on the strata basis; the two agree within 0.5%. "
           "The peasants' laborer qualification stock is 0 in every pop because the save has no entry for a profession a pop has no stock in (verified on a 1950 save: peasants list qualification indices 0-7, 9, 10, 12 and never 8), which is what `can_always_hire` on laborers predicts.\n")
    rep.md("### Targets\n")
    rep.head()
    S = "peas"
    rep.row(S, "USSR (RUS) subsistence share 1980", "pass 12-35%, fail < 8% (run 1: 5.6%)", lambda r: subs(r, "RUS", 1980), band(.12, .35, .08, 1), "{:.1%}")
    rep.row(S, "PRC subsistence share 1980", "pass 55-85%, fail < 45% (run 1: 32%)", lambda r: subs(r, "PRC", 1980), band(.55, .85, .45, 1), "{:.1%}")
    rep.row(S, "India subsistence share 1980", "pass >= 65%, fail < 60%", lambda r: subs(r, "IND", 1980), ge(.65, .60), "{:.1%}")
    rep.row(S, "Brazil subsistence share 1980", "pass 15-45%, fail < 8% (run 1: 0.1%)", lambda r: subs(r, "BRZ", 1980), band(.15, .45, .08, 1), "{:.1%}")
    rep.row(S, "Japan subsistence share 1965", "pass <= 30%, fail > 40%", lambda r: subs(r, "JAP", 1965), le(.30, .40), "{:.1%}")
    rep.row(S, "Japan subsistence share 1975", "pass <= 15% (must still drain)", lambda r: subs(r, "JAP", 1975), le(.15, INF), "{:.1%}")
    for t in ("USA", "GBR"):
        rep.row(S, f"{t} GDP 1991, ratio to control (P1)", "pass within +-3%, fail down > 5%", lambda r, t=t: gdp(r, t, 1991), band(.97, 1.03, .95, INF), "{:.3f}", rel=True)
    rep.row(S, "India GDP per head 1980, ratio to control", "pass >= 0.85, fail < 0.80",
            lambda r: (lambda c: c["gdp"] / c["population"] if c else None)(cty(r, 1980, "IND")), ge(.85, .80), "{:.3f}", rel=True)

    def radicals(r):
        c = cty(r, 1980, "IND")
        return c["radicals"] / c["population"] * 100 if c and c["population"] else None
    rv = [radicals(r) for r in R]
    rc = rep.ctrl(radicals)
    d = [None if v is None or rc is None else v - rc for v in rv]
    m = med(d)
    v = le(5, 10)(m)
    rep.md(f"| India radicals share 1980, points above control | pass <= +5, fail > +10 | {fx(m, '{:+.1f}')} | {fx(rc)}% | **{v}** | "
           f"{sum(1 for x in d if le(5, 10)(x) == 'PASS')}/{sum(1 for x in d if x is not None)} |")
    rep.rows.append({"section": S, "label": "India radicals share 1980 minus control", "median": m, "control": rc, "verdict": v, "values": d})

    def unstaffed(r):
        s = r["samples"].get(1950)
        mk = s["market"] if s else None
        return mk["unstaffed"] / mk["buildings_with_inputs"] * 100 if mk and mk.get("buildings_with_inputs") else None
    uv = [unstaffed(r) for r in R]
    uc = rep.ctrl(unstaffed)
    d = [None if v is None or uc is None else v - uc for v in uv]
    m = med(d)
    v = le(3, 6)(m)
    rep.md(f"| Unstaffed share of input-buying buildings, WORLD, 1950 sample, points above control | pass <= +3, fail > +6 (plan asks South Asia and Africa 1946-50; the save has no per-region count) | {fx(m, '{:+.1f}')} | {fx(uc)}% | **{v}** | "
           f"{sum(1 for x in d if le(3, 6)(x) == 'PASS')}/{sum(1 for x in d if x is not None)} |")
    rep.rows.append({"section": S, "label": "unstaffed share world 1950", "median": m, "control": uc, "verdict": v, "values": d})
    rep.md()
    rep.md("**Engine check for arm 2b** (JUDGED-2): peasant to laborer transfers per million peasant workers, in the countries "
           "with mobility <= -0.5, must fall to <= 50% of control by the 1950-55 saves, and the peasants' laborer qualification stock must sit "
           "below workforce. Run against a control, ratio per country (1.00 means no change):\n")
    rep.head()
    rep.row(S, "Mobility group (countries with mobility <= -0.5; the four poor peasant economies when no variable shows it) peasant to laborer transfers 1950-55, ratio to control",
            "engine check: <= 0.50", group_flow, le(.5, INF), "{:.2f}", rel=True)
    for t in ("RUS", "PRC", "IND", "BRZ"):
        rep.row(S, f"{t} peasant to laborer transfers 1950-55, ratio to control", "engine check (per country): <= 0.50",
                lambda r, t=t: peasant_flows(r, t)["to_laborer"], le(.5, INF), "{:.2f}", rel=True)
        rep.row(S, f"{t} peasant to non-peasant transfers 1950-55, ratio to control", "context",
                lambda r, t=t: peasant_flows(r, t)["exit"], info, "{:.2f}", rel=True)
        rep.row(S, f"{t} share of peasants with laborer qualification stock below workforce 1950-55", "engine check: gate binds when near 1",
                lambda r, t=t: peasant_flows(r, t)["below"], info, "{:.2f}")
    rep.md()


def sec_automation(rep):
    R = rep.runs
    rep.md("## 3. Lever 3: automation and the service economy (`econ/automation-v3`, `econ/service-demand`)\n")
    rep.md("A rung is in an automation PM group (`pmg_automation_*`, rung 0 = no automation). A PM's era is the era of the earliest "
           "technology that unlocks it (`era_3` = the 1950s). **Era >= 3 adoption** = levels running an era >= 3 automation PM / levels of the "
           "buildings whose automation group has such a rung (the 'eligible' levels, whether or not the country has the technology). "
           "The era >= 3 measure leaves out rungs that pay at zero wage: the oil-refinery group (4 kept rungs), extraction (mining and oil) buildings, "
           "and the 6 capped v3 rungs (`longterm.CAPPED_RUNGS`); counting them read PRC and India adoption high. "
           "**Adoption** = levels above rung 0 / tech-gated automation levels. **Mean rung score** = level-weighted rung/(n-1) over the same "
           "groups (the DATA-B 6.1 metric; run 1's US value is 0.44). Employment shares count `previous_staffing` of wage buildings in the "
           "primary, secondary and tertiary building groups (subsistence farms, government, military and construction left out).\n")
    ys = [1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990]
    for k, nm, f, sc in (("era3", "Era >= 3 automation adoption (%)", "{:.0f}", 100), ("adopt", "Automation adoption, any rung (%)", "{:.0f}", 100),
                         ("rung", "Mean automation rung score (0-1)", "{:.2f}", 1)):
        series_table(rep, nm, ["USA", "PRC", "IND", "RUS", "JAP", "GBR"], ys, lambda r, t, y, k=k: (auto(r, t, y) or {}).get(k), f, sc)
    series_table(rep, "Employment share, primary (%)", ["USA", "PRC", "RUS", "JAP", "GBR"], ys, lambda r, t, y: emp_share(r, t, y, "primary"), "{:.1f}", 100)
    series_table(rep, "Employment share, secondary (%)", ["USA", "PRC", "RUS", "JAP", "GBR"], ys, lambda r, t, y: emp_share(r, t, y, "secondary"), "{:.1f}", 100)
    series_table(rep, "Employment share, tertiary (%)", ["USA", "PRC", "RUS", "JAP", "GBR"], ys, lambda r, t, y: emp_share(r, t, y, "tertiary"), "{:.1f}", 100)
    series_table(rep, "Value-added share, tertiary (%)", ["USA", "PRC", "RUS", "JAP", "GBR"], ys, lambda r, t, y: va_share(r, t, y, "tertiary"), "{:.1f}", 100)
    series_table(rep, "Manufacturing value added per worker (base prices, game units a week)", ["USA", "PRC", "RUS"], ys, mfg_per_worker, "{:.1f}")
    rows = []
    for t in ("USA", "GBR", "JAP", "PRC", "RUS"):
        for y in (1960, 1970, 1980):
            p = [pool(r, t, y) for r in R]
            g = lambda k, f="{:.2f}": fx(med([(x or {}).get(k) for x in p]), f)
            rows.append([t, str(y), g("pool_gdp"), g("inflow", "{:,.0f}"), g("spend", "{:,.0f}"), g("spend_in", "{:.0%}")])
    rep.table("Investment pool: balance / GDP, weekly inflow (sum of `budget.investment`), weekly spend (pool change from construction), spend / inflow",
              ["tag", "year", "pool / GDP", "inflow", "spend", "spend / inflow"], rows)
    series_table(rep, "Unemployment (%), run median", ["USA", "GBR", "FRA", "JAP", "RUS"], [1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990], unemployment, "{:.1f}", 100)

    rep.md("### Targets\n")
    rep.head()
    S = "auto"
    ge_ = lambda t, y, k: (lambda r: (auto(r, t, y) or {}).get(k))
    rep.row(S, "US era >= 3 adoption 1975", "pass >= 60%, fail < 40%", ge_("USA", 1975, "era3"), ge(.60, .40), "{:.1%}")
    rep.row(S, "US mean rung score 1985", "pass >= 0.55, fail <= 0.47 (run 1: 0.44)", ge_("USA", 1985, "rung"), ge(.55, .4700001), "{:.3f}")
    rep.row(S, "PRC era >= 3 adoption 1980", "pass <= 20%, fail > 40%", ge_("PRC", 1980, "era3"), le(.20, .40), "{:.1%}")
    rep.row(S, "India era >= 3 adoption 1980", "pass <= 15%", ge_("IND", 1980, "era3"), le(.15, INF), "{:.1%}")

    def mfg_ratio(r):
        a, b = mfg_per_worker(r, "USA", 1955), mfg_per_worker(r, "USA", 1985)
        return b / a if a and b else None
    rep.row(S, "US manufacturing output per worker 1985 / 1955", "pass >= x1.6, fail < x1.3 (VA per worker at base prices)", mfg_ratio, ge(1.6, 1.3), "{:.2f}")

    def sec_fall(r):
        a, b = emp_share(r, "USA", 1960, "secondary"), emp_share(r, "USA", 1990, "secondary")
        return (a - b) * 100 if a is not None and b is not None else None
    rep.row(S, "US secondary employment share fall 1960-90 (points)", "pass >= 8, fail < 3", sec_fall, ge(8, 3), "{:.1f}")
    rep.row(S, "US tertiary value-added share 1990", "pass >= 50%, fail < 45% (run 1: 40-43%)", lambda r: va_share(r, "USA", 1990, "tertiary"), ge(.50, .45), "{:.1%}")
    rep.row(S, "US investment pool / GDP 1980", "pass <= 1.5, fail > 2.5 (run 1: 3.2)", lambda r: (pool(r, "USA", 1980) or {}).get("pool_gdp"), le(1.5, 2.5), "{:.2f}")
    rep.row(S, "US investment pool spend / inflow 1980", "context (run 1: 0.16)", lambda r: (pool(r, "USA", 1980) or {}).get("spend_in"), info, "{:.2f}")

    def un_max(r):
        v = [unemployment(r, "USA", y) for y in r["samples"]]
        v = [x for x in v if x is not None]
        return max(v) * 100 if v else None
    rep.row(S, "US unemployment, highest sample (%)", "pass < 6% in every sample, fail >= 8% in 2+ samples (next row)", un_max, le(6, INF), "{:.1f}")

    def un_n(r):
        v = [unemployment(r, "USA", y) for y in r["samples"]]
        v = [x for x in v if x is not None]
        return sum(1 for x in v if x >= .08) if v else None
    rep.row(S, "US samples with unemployment >= 8%", "fail >= 2", un_n, band(0, 1, 0, 1), "{:.0f}")
    rep.row(S, "US GDP 1991, ratio to control (P1+P2)", "pass >= 1.05, fail < 1.00", lambda r: gdp(r, "USA", 1991), ge(1.05, 1.0), "{:.3f}", rel=True)
    rep.md()


def sec_command(rep):
    R = rep.runs
    rep.md("## 4. Lever 4: command-economy bureaucracy (`econ/command-bureaucracy`)\n")
    rep.md("Bureaucracy produced and used are the AI `spending_variables` `bureaucracy_income` and `bureaucracy_expenses` (weekly). "
           "Government levels = levels whose ownership identity is the country itself (`building_ownership_manager`); administration "
           "employment = `previous_staffing` of `building_government_administration`.\n")
    ys = [1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990]
    series_table(rep, "Bureaucracy used / produced", ["RUS", "PRC", "USA", "GBR", "FRA", "HND"], ys,
                 lambda r, t, y: (lambda c: c["bureaucracy_used"] / c["bureaucracy_produced"] if c and c.get("bureaucracy_produced") else None)(cty(r, y, t)), "{:.2f}")
    series_table(rep, "Government-owned levels (share of owned levels, %)", ["RUS", "PRC", "USA", "GBR", "FRA"], ys,
                 lambda r, t, y: (lambda c: c["gov_levels"] / c["owned_levels"] if c and c.get("owned_levels") else None)(full(r, y, t)), "{:.0f}", 100)
    series_table(rep, "Administration employment (thousand)", ["RUS", "PRC", "USA", "GBR", "FRA"], ys,
                 lambda r, t, y: (lambda c: c["admin_jobs"] / 1e3 if c else None)(full(r, y, t)), "{:.0f}")
    series_table(rep, "Institution levels, sum over the 16 institutions", ["RUS", "PRC", "USA", "GBR", "FRA"], ys,
                 lambda r, t, y: (lambda c: c.get("institution_sum") if c else None)(cty(r, y, t)), "{:.0f}")
    rows = []
    for t in ("RUS", "USA", "PRC"):
        for y in (1960, 1970, 1980):
            c = [cty(r, y, t) for r in R]
            rows.append([t, str(y), fx(med([x and x.get("bureaucracy_produced") for x in c]), "{:,.0f}"), fx(med([x and x.get("bureaucracy_used") for x in c]), "{:,.0f}")])
    rep.table("Bureaucracy produced and used, weekly (absolute)", ["tag", "year", "produced", "used"], rows)
    ce = [sorted(command_economies(r)) for r in R]
    rep.md(f"Countries on `law_command_economy` in any sample, per run: {'; '.join(', '.join(x) or 'none' for x in ce)}.\n")
    cd = [command_defaults(r) for r in R]
    rep.md("Command-economy defaults (tag: years), per run: " + "; ".join(
        (", ".join(f"{t}: {ys_}" for t, ys_ in d.items()) or "none") for d in cd) + ".\n")
    rep.md("### Targets\n")
    rep.head()
    S = "cmd"
    rep.row(S, "USSR bureaucracy used / produced, median of 1955-85 samples", "pass 0.85-1.05, fail < 0.70 (run 1: 0.33-0.80)", lambda r: bur_ratio(r, "RUS"), band(.85, 1.05, .70, INF), "{:.2f}")
    nd = [len(d) for d in cd]
    runs_def = sum(1 for d in cd if d)
    v = "PASS" if sum(1 for d in cd if not d) >= min(3, len(cd)) else ("FAIL" if runs_def >= 2 else "between")
    rep.md(f"| Runs with a command economy in default | pass: none in >= 3 of 4 runs; fail: any in 2 or more runs (step down to +5) | {runs_def}/{len(cd)} runs | n/a | **{v}** | {len(cd) - runs_def}/{len(cd)} |")
    rep.rows.append({"section": S, "label": "command-economy defaults", "median": runs_def, "verdict": v, "runs": len(cd)})
    rep.row(S, "USSR administration employment 1980, ratio to control", "pass >= 1.5", lambda r: (lambda c: c["admin_jobs"] if c else None)(full(r, 1980, "RUS")), ge(1.5, 0), "{:.2f}", rel=True)
    rep.row(S, "USSR institution levels, sum 1980", "pass >= 55, fail < 40 (run 1: 78)", lambda r: (cty(r, 1980, "RUS") or {}).get("institution_sum"), ge(55, 40), "{:.0f}")

    def ratio_usa(r, y):
        a, b = gdp(r, "RUS", y), gdp(r, "USA", y)
        return a / b if a and b else None
    rv = [ratio_usa(r, 1980) for r in R]
    rc = rep.ctrl(lambda r: ratio_usa(r, 1980))
    d = [None if v is None or rc is None else v - rc for v in rv]
    m = med(d)
    v = "n/a" if m is None else ("PASS" if m >= -0.05 else "FAIL")
    rep.md(f"| USSR/USA GDP 1980, change against control | JUDGED-2 says '>= 0.05 below P1-P3'; read as 'drop of at most 0.05' | {fx(m, '{:+.3f}')} | {fx(rc, '{:.3f}')} | **{v}** | "
           f"{sum(1 for x in d if x is not None and x >= -0.05)}/{sum(1 for x in d if x is not None)} |")
    rep.rows.append({"section": S, "label": "USSR/USA GDP 1980 vs control", "median": m, "control": rc, "verdict": v, "values": d})

    def growth(r):
        a, b = gdp(r, "RUS", 1950), gdp(r, "RUS", 1980)
        return b / a if a and b else None
    rep.row(S, "USSR GDP 1980 / 1950 (over-brake guard)", "pass >= x3.0, fail < x3.0 (nominal game GDP)", growth, ge(3.0, 3.0), "{:.2f}")
    for t in ("USA", "GBR", "FRA"):
        rv = [bur_surplus(r, t) for r in R]
        rc = rep.ctrl(lambda r, t=t: bur_surplus(r, t))
        d = [None if v is None or rc is None else (v - rc) * 100 for v in rv]
        m = med(d)
        v = "n/a" if m is None else ("PASS" if abs(m) <= 5 else "between")
        rep.md(f"| {t} bureaucracy surplus, (produced - used) / produced, 1955-85 median, points against control | within +-5 (read as points of produced) | {fx(m, '{:+.1f}')} | {fx(rc, '{:.1%}')} | **{v}** | "
               f"{sum(1 for x in d if x is not None and abs(x) <= 5)}/{sum(1 for x in d if x is not None)} |")
        rep.rows.append({"section": S, "label": f"{t} bureaucracy balance vs control", "median": m, "control": rc, "verdict": v, "values": d})
    rep.md()
    rep.md(f"Institution-level drops between consecutive samples (cuts), USSR: {[inst_cuts(r, 'RUS') for r in R]}; PRC: {[inst_cuts(r, 'PRC') for r in R]}.\n")


def sec_migration(rep):
    R = rep.runs
    rep.md("## 5. Lever 5: migration (`econ/migration`)\n")
    rep.md("The save stores a `mass_migration={culture country}` marker on a state while a mass migration is in progress; it has no size, "
           "date or count. An **episode** is a (state, culture, origin) marker counted once at the first save that shows it (every save is "
           "scanned, not only the samples). Its **size** is a proxy: that culture's population in the state at that save (an upper bound; "
           "it includes people who were there before). Episodes shorter than the gap between saves (5-10 months) are never seen. "
           "Foreign culture share = population outside english, scottish, welsh and irish (`heritage_british` also holds australian and kiwi, "
           "so the heritage group is not the test).\n")
    ys = [1946, 1950, 1960, 1970, 1980, 1990, 1991]
    series_table(rep, "GBR population (M)", ["GBR"], ys, pop, "{:.1f}")
    series_table(rep, "GBR share outside the British Isles cultures (%)", ["GBR"], ys, lambda r, t, y: foreign_share(r, t, y), "{:.1f}", 100)
    series_table(rep, "Population outside the primary cultures (M)", ["USA", "GBR", "CAN", "AST"], ys, lambda r, t, y: (lambda m: m["nonprimary"] / 1e6 if m else None)(culture_mix(r, t, y)), "{:.1f}")
    series_table(rep, "Brazil population (M)", ["BRZ"], ys, pop, "{:.1f}")
    eps = [episodes(r) for r in R]
    rows = []
    for t in ("GBR", "USA", "CAN", "AST", "HND", "PRC"):
        rows.append([t, fx(med([sum(1 for e in ep if e["target"] == t) for ep in eps]), "{:.0f}"),
                     fx(med([max([e["culture_pop"] for e in ep if e["target"] == t] or [0]) / 1e6 for ep in eps]), "{:.2f}")])
    rep.table("Mass-migration episodes by target country (count; largest culture population in the target state, M)", ["target", "episodes", "largest upper bound"], rows)
    rep.md("**Episodes into GBR, per run** (date, state, culture, origin, state pop M, culture pop M):\n")
    for r, ep in zip(R, eps):
        g = [e for e in ep if e["target"] == "GBR"]
        rep.md(f"- {r['name']}: {len(g)} episodes. " + "; ".join(f"{e['date']} {e['state']} {e['culture']} from {e['origin']}" for e in g[:30]))
    rep.md()
    rep.md("Note on the run-1 reference: JUDGED-2 quotes a GBR foreign share of 'about 20% in 1980'. By the definition used here (everything outside the four British Isles cultures) the 1980.1 save gives the value in the table above; "
           "the four immigrant groups plan-B named (Brazilian, Italian, Mexican, Andean) add up to about 21%, which is probably where the 20% comes from.\n")
    rep.md("### Targets\n")
    rep.head()
    S = "mig"
    rep.row(S, "GBR population 1990 (M)", "pass <= 64, fail > 70", lambda r: pop(r, "GBR", 1990), le(64, 70), "{:.1f}")
    rep.row(S, "GBR share outside the British Isles cultures 1990", "pass <= 10%, fail > 15% (run 1: about 20% in 1980)",
            lambda r: foreign_share(r, "GBR", 1990), le(.10, .15), "{:.1%}")

    def us_gain(r, gross=True):
        ys_ = sorted(r["samples"])
        a, b = (r["samples"][ys_[0]]["countries"].get("USA", {}).get("culture_pop"), r["samples"][ys_[-1]]["countries"].get("USA", {}).get("culture_pop"))
        prim = set(r["samples"][ys_[-1]]["countries"].get("USA", {}).get("primary", []))
        if not a or not b:
            return None
        ks = [k for k in set(a) | set(b) if k not in prim]
        d = [b.get(k, 0) - a.get(k, 0) for k in ks]
        return (sum(x for x in d if x > 0) if gross else sum(d)) / 1e6
    rep.row(S, "US gain in non-primary-culture population, gross (sum of the per-culture increases), first to last sample (M)", "pass +6 to +22, fail < +3 (1946 to the run's last sample; 1946-91 for a full run)", us_gain, band(6, 22, 3, INF), "{:+.1f}")
    rep.row(S, "US change in non-primary-culture population, net (assimilation of existing cultures included) (M)", "context", lambda r: us_gain(r, False), info, "{:+.1f}")
    rep.row(S, "Largest mass-migration episode, upper bound (culture population in the target state at first sighting) (M)", "pass <= 1.0; an upper bound, so a miss is not proof",
            lambda r: max([e["culture_pop"] for e in episodes(r)] or [0]) / 1e6, le(1.0, INF), "{:.2f}")
    rep.row(S, "Largest mass-migration episode, lower bound (growth of that culture in the state while the marker shows) (M)", "pass <= 1.0; a lower bound, so a pass is not proof",
            lambda r: max([e["growth"] for e in episodes(r)] or [0]) / 1e6, le(1.0, INF), "{:.2f}")
    rep.row(S, "Episodes into states under 1M population", "pass 0, fail >= 3 (state population at first sighting)",
            lambda r: sum(1 for e in episodes(r) if e["state_pop"] < 1e6), band(0, 0, -INF, 2.5), "{:.0f}")
    rep.row(S, "Brazil population 1980, ratio to control", "pass >= 1.00", lambda r: pop(r, "BRZ", 1980), ge(1.0, 0), "{:.3f}", rel=True)
    rep.row(S, "US population 1990 (M), with lever 1", "pass <= 270; if > 262 trim K by 5", lambda r: pop(r, "USA", 1990), le(262, 270), "{:.1f}")
    rep.row(S, "GBR mass-migration episodes (count; run-1 reproduction: 21)", "context", lambda r: sum(1 for e in episodes(r) if e["target"] == "GBR"), info, "{:.0f}")
    rep.md()


def sec_guards(rep):
    R = rep.runs
    rep.md("## 6. Guards (any breach reverts the arm, no iteration)\n")
    rep.md("| guard | reading | breached |\n|---|---|---|")
    g = []
    for t, nm in (("IND", "India"), ("PRC", "PRC")):
        vals = [pop(r, t, 1990) or pop(r, t, last_year(r)) for r in R]
        c = rep.ctrl(lambda r, t=t: pop(r, t, 1990) or pop(r, t, last_year(r)))
        rat = [_ratio(v, c) for v in vals]
        m = med(rat)
        b = m is not None and not (0.92 <= m <= 1.08)
        used = [1990 if pop(r, t, 1990) else last_year(r) for r in R]
        rep.md(f"| {nm} population out of band (outside +-8% of control) | ratio {fx(m, '{:.3f}')} (year used: {sorted(set(used))}; a run that ends before 1990 is read at its last sample, so this is not the 1990 test) | {'**BREACH**' if b else 'no' if m is not None else 'n/a'} |")
        g.append(b)
    fr = med([_ratio(v, rep.ctrl(famine_total)) for v in rep.per(famine_total)])
    rep.md(f"| Famine deaths over 1.5x control | ratio {fx(fr, '{:.2f}')} | {'**BREACH**' if fr is not None and fr > 1.5 else 'no' if fr is not None else 'n/a'} |")
    cd = [command_defaults(r) for r in R]
    nrun = sum(1 for d in cd if d)
    rep.md(f"| A command economy in default in 2 or more runs | {nrun} of {len(R)} runs | {'**BREACH**' if nrun >= 2 else 'no'} |")
    un = [max([x for x in (unemployment(r, 'USA', y) for y in r['samples']) if x is not None] or [0]) for r in R]
    nb = sum(1 for x in un if x >= .08)
    n2 = [sum(1 for x in (unemployment(r, 'USA', y) for y in r['samples']) if x is not None and x >= .08) for r in R]
    br = any(n >= 2 for n in n2)
    rep.md(f"| US unemployment at or above 8% | highest sample per run: {', '.join(f'{x:.1%}' for x in un)}; samples at or above 8% per run: {n2}; runs with any sample at or above 8%: {nb} of {len(R)} (breach read as: any run with 2 or more such samples, lever 3's fail line; a single spike is shown, not a breach) | {'**BREACH**' if br else ('single spike' if nb else 'no')} |")
    rep.md()


NOT_MEASURABLE = """\
## Not measurable from the save (and the proxy used)

- **Birth and death rates.** The save keeps no births, deaths or age structure for ordinary pops (only workforce and dependents, a literacy count, and `num_births`/`num_deaths` inside the famine records). Proxy: annualised net population growth by decade (migration and births not separable). The weekly net-immigration line is one week's flow, so it is an indicator, not a rate.
- **Famine deaths.** `famine_manager` holds a famine's `num_deaths` so far, and the entry disappears when the famine ends. The report sums each famine (state, start date) at its largest reading across the samples: a lower bound, which misses famines that begin and end between saves and the tail after the last save before an end.
- **Mass-migration size, date and count.** The state marker `mass_migration={culture country}` has no size or date. An episode is counted at the first save showing it; its size is the culture's population in the target state (an upper bound); episodes shorter than the gap between saves are missed. Mass-migration events do not leave a log in the save.
- **Peasant to laborer flow over time.** Only the last week's `employee_transfers` per building survive, so the exit rate is a one-week reading per sample, medianed over the 1950, 1953 and 1955 samples. Peasant-type pops are used as the denominator.
- **`country_peasant_mobility_mult`** (and the `cwp_demog_*` variables) exist only in builds that carry the levers; the report reads country variables named `cwp_demog_*`, `cwp_mobil*`, `cwp_peasant*` and prints "n/a" when absent. A script-only modifier type (not a variable) cannot be read from the save at all.
- **Unstaffed share by region.** The save counts unstaffed buildings only in total (`market.unstaffed`), so the South Asia and Africa 1946-50 target is read for the world at the 1950 sample.
- **Tertiary employment.** The sector map has no government, military or construction group, so those jobs are outside the three shares; the game's tertiary value added also runs low by design (`sectors.py`).
- **'Eligible' automation levels** include buildings in countries that lack the technology, so era >= 3 adoption in a poor country is a share of what the country could have, not of what it could run today.
- **Era >= 3 exclusions.** The era >= 3 numerator and denominator drop the oil-refinery rungs, extraction buildings and the 6 capped v3 rungs (zero-wage or no wage term, see `longterm.py` `EXCLUDED_AUTOMATION_*`, `CAPPED_RUNGS`). `adopt` and the rung score still count every rung. Reports made before this change (SCHEMA 2) read higher for PRC and India.
- **Literacy** is the country channel; the pop-level `num_literate` over people is stored in `pops.lit` for the focus countries (JUDGED-2 notes the two readings differ, 0.59 against 0.95).
- **Real wages, hours, consumption.** Not stored.
"""


def build_report(runs, controls, meta) -> str:
    rep = Report(runs, controls)
    rep.md("# Long-term economy: measurement report (P0)\n")
    rep.md(f"Runs ({len(runs)}): " + ", ".join(r["name"] for r in runs) + ".  ")
    rep.md(f"Control ({len(controls)}): " + ", ".join(r["name"] for r in controls) + ".  ")
    rep.md(f"Samples per run: " + ", ".join(f"{r['name'][:24]}: {len(r['samples'])} ({sum(1 for s in r['samples'].values() if s['full'])} full), {len(r['markers'])} marker scans" for r in runs) + ".  ")
    rep.md(f"Mod root for ladders, eras and sectors: `{meta['mod_root_label']}`.  ")
    rep.md("Sample for a year = the save nearest 1 January (labels: 1950 = 1949.11, 1991 = the last save of 1990). "
           "Verdicts are on the median over the runs; 'runs passing' counts runs that pass on their own (a lever 'holds' at 3 of 4). "
           "A target needing a year the run does not reach reads n/a. When the run and the control are the same run, every ratio is 1.000 by construction.\n")
    sec_population(rep)
    sec_peasants(rep)
    sec_automation(rep)
    sec_command(rep)
    sec_migration(rep)
    sec_guards(rep)
    rep.md(NOT_MEASURABLE)
    return "\n".join(rep.out), rep.rows
