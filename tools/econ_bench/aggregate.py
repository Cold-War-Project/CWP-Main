"""Turn per-run yearly samples into per-entity series, aggregate across runs, compare with benchmarks."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

from . import benchmarks as B
from . import funding as FD


def load_runs(outdir: Path) -> dict:
    """{run name: {year: sample}}; the first sample of each year (by date) is used."""
    runs = {}
    for rd in sorted(p for p in outdir.glob("run-*") if p.is_dir()):
        from .steel_route import sample_date
        years = {}
        got = [(f, json.loads(f.read_text())) for f in rd.glob("[0-9]*.json")]
        # by parsed date, not file name (an unpadded "1947-10-1" sorts before "1947-3-1" as text)
        for f, d in sorted(got, key=lambda fd: sample_date(fd[1], fd[0])):
            years.setdefault(d["year"], d)
        if years:
            runs[rd.name] = years
    return runs


def _new_tax(cs):
    """True when every country has the current tax definition. Extracts made before the slot-7 fix have
    no investment_pool_transfer field and their tax_take still includes slot 7: unknown, not comparable."""
    return all("tax_take" in c and "investment_pool_transfer" in c and "unidentified_income" in c for c in cs)


def _subsistence(cs):
    """Share of the workforce (employed, subsisting, unemployed) that subsists, over the countries."""
    sub = sum(c.get("subsisting", 0.0) for c in cs)
    wf = sub + sum(c.get("unemployed", 0.0) + c.get("salaried", 0.0) for c in cs)
    return sub / wf if wf > 0 else None


def world_subsistence(countries: dict):
    return _subsistence(list(countries.values()))


def entity_view(countries: dict, entity: str):
    """Sum the tags that stand for entity (first alternative that exists); None if none exists."""
    for tags in B.ENTITIES[entity]:
        cs = [countries[k] for k in countries for t in tags
              if (k == t or k.startswith(t + "~")) and countries[k]["population"] > 0]
        if cs:
            break
    else:
        return None
    pop = sum(c["population"] for c in cs)
    gdp = sum(c["gdp"] for c in cs)
    bld = {}
    for c in cs:
        for k, b in c["buildings"].items():
            x = bld.setdefault(k, {"levels": 0.0, "va": 0.0, "profit": 0.0, "sales": 0.0})
            x["sales"] += b["sales"] * 52
            x["ppp_va"] = x.get("ppp_va", 0.0) + (b.get("out_base", 0.0) - b.get("in_base", 0.0)) * 52
            x["levels"] += b["levels"]
            x["va"] += (b["sales"] - b["inputs"]) * 52
            x["profit"] += b["profit"] * 52
    pms = {}
    for c in cs:
        for bt, d in (c.get("production_methods") or {}).items():
            for pm, lv in d.items():
                pms.setdefault(bt, {}).setdefault(pm, 0.0)
                pms[bt][pm] += lv
    from .sectors import shares as _shares
    sec = _shares(bld)
    sol = [c["sol"] for c in cs if c["sol"] is not None]
    ppp = sum(x.get("ppp_va", 0.0) for x in bld.values())
    subs = sum(x["sales"] for k, x in bld.items() if k.startswith("building_subsistence"))
    return {
        "tags": [c["tag"] for c in cs], "gdp": gdp, "ppp_gdp": ppp, "gdp_ex_subsistence": gdp - subs, "population": pop, "gdppc": gdp / pop if pop else 0,
        "sol": sum(s * c["population"] for s, c in zip(sol, cs)) / pop if sol and pop else None,
        "debt": sum(c["debt"] for c in cs), "credit": sum(c["credit"] for c in cs),
        "money": sum(c["money"] for c in cs),
        "investment_pool_share": sum(c.get("investment_pool", 0) for c in cs) / gdp if gdp else 0,
        "debt_ratio": (sum(c["debt"] for c in cs) / sum(c["credit"] for c in cs)) if sum(c["credit"] for c in cs) else 0,
        "in_default": any(c["in_default"] for c in cs),
        "bankruptcies": sorted({c["last_bankruptcy"] for c in cs if c["last_bankruptcy"]}),
        "unemployment": (lambda u, w: u / w if w else None)(sum(c.get("unemployed", 0) for c in cs),
                                                            sum(c.get("unemployed", 0) + c.get("subsisting", 0) + c.get("salaried", 0) for c in cs)),
        "radicals_share": sum(c.get("radicals", 0) for c in cs) / pop if pop else None,
        "loyalists_share": sum(c.get("loyalists", 0) for c in cs) / pop if pop else None,
        "famine_deaths": sum(c.get("famine_deaths", 0) for c in cs),
        "military_share": sum(c["military_spend"] for c in cs) * 52 / gdp if gdp else 0,
        "rank": cs[0].get("rank"),
        # State capacity (capacity.py); None for saves extracted before these fields existed.
        "institution_sum": sum(c["institution_sum"] for c in cs) if all("institution_sum" in c for c in cs) else None,
        "authority": sum(c["authority"] for c in cs) if all("authority" in c for c in cs) else None,
        "bureaucracy_produced": sum(c.get("bureaucracy_produced", 0) for c in cs) if any("bureaucracy_produced" in c for c in cs) else None,
        "bureaucracy_used": sum(c.get("bureaucracy_used", 0) for c in cs) if any("bureaucracy_used" in c for c in cs) else None,
        "authority_balance": sum(c.get("authority_balance", c.get("authority_free", 0)) for c in cs) if all(("authority_balance" in c or "authority_free" in c) for c in cs) else None,
        "investment_pool_transfer_share": (sum(c["investment_pool_transfer"] for c in cs) * 52 / gdp) if gdp and all("investment_pool_transfer" in c for c in cs) else None,
        "tax_share": (sum(c["tax_take"] for c in cs) * 52 / gdp) if gdp and _new_tax(cs) else None,
        "tax_waste_share": (lambda w, t: w / (w + t) if w + t > 0 else None)(sum(c.get("tax_waste", 0) for c in cs), sum(c.get("tax_take", 0) for c in cs)) if _new_tax(cs) else None,
        **_subs_metrics(cs),
        "buildings": bld, "production_methods": pms,
        "primary_share": sec.get("primary"), "secondary_share": sec.get("secondary"),
        "tertiary_share": sec.get("tertiary"), "va_shares": sec.get("by_building", {}),
    }


def _subs_metrics(cs: list) -> dict:
    from .subsistence import entity_metrics
    return entity_metrics(cs)


def per_run_series(runs: dict) -> dict:
    """{run: {year: {entity: view + ratios}, "_world": {...}}}"""
    out = {}
    for rn, years in runs.items():
        out[rn] = {}
        base = {}
        for year in sorted(years):
            cs = years[year]["countries"]
            ents = {e: v for e in B.ENTITIES if (v := entity_view(cs, e))}
            usa = ents.get("USA")
            world = sum(c["gdp"] for c in cs.values())
            for e, v in ents.items():
                if usa:
                    v["gdp_vs_usa"] = v["gdp"] / usa["gdp"] if usa["gdp"] else None
                    v["gdppc_vs_usa"] = v["gdppc"] / usa["gdppc"] if usa["gdppc"] else None
                    v["ppp_vs_usa"] = v["ppp_gdp"] / usa["ppp_gdp"] if usa.get("ppp_gdp") else None
                    v["ppppc_vs_usa"] = ((v["ppp_gdp"] / v["population"]) / (usa["ppp_gdp"] / usa["population"])
                                         if usa.get("ppp_gdp") and v["population"] and usa["population"] else None)
                if year == 1950:
                    base[e] = v["gdp"]
                v["growth_since_1950"] = v["gdp"] / base[e] if base.get(e) else None
            ranking = [e for e, _ in sorted(ents.items(), key=lambda kv: -kv[1]["gdp"])]
            defaults = sorted(c["tag"] for c in cs.values() if c["in_default"])
            out[rn][year] = {"entities": ents, "world_gdp": world,
                             "world_subsistence": _subs_metrics(list(cs.values())),
                             "usa_world_share": usa["gdp"] / world if usa and world else None,
                             "ranking": ranking, "defaults": defaults,
                             "world_subsistence_share": world_subsistence(cs),
                             "funding": FD.world_view(years[year]),
                             "date": years[year]["date"]}
    return out


def q(vals, p):
    vals = sorted(vals)
    if not vals:
        return None
    k = (len(vals) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(vals) - 1)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


def summary(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {"median": statistics.median(vals), "p25": q(vals, 0.25), "p75": q(vals, 0.75),
            "min": min(vals), "max": max(vals), "n": len(vals)}


METRICS = ["gdp", "population", "gdppc", "sol", "debt_ratio", "military_share",
           "gdp_vs_usa", "gdppc_vs_usa", "growth_since_1950", "primary_share", "secondary_share", "tertiary_share", "investment_pool_share", "famine_deaths", "unemployment", "radicals_share", "loyalists_share", "ppp_gdp", "ppp_vs_usa", "ppppc_vs_usa", "gdp_ex_subsistence",
           "institution_sum", "authority", "bureaucracy_produced", "bureaucracy_used", "tax_share", "tax_waste_share",
           "subsistence_share", "farm_share", "subsistence_ceiling_gap", "subsistence_ceiling_gap_max",
           "peasants_over_floor", "subsisting_at_guard", "peasant_wealth", "wage_pop_wealth",
           "subsistence_ceiling_gap_script", "rural_folk_clout", "peasant_sol", "subsisting_at_8_steps",
           "peasant_sol_at_8_steps", "radicals_share_at_8_steps",
           "peasant_starving_share", "peasant_sol_lt5_share", "peasant_sol_ge10_share", "sol_gap", "migration_pull",
           "authority_balance", "investment_pool_transfer_share"]


def aggregate(series: dict) -> dict:
    years = sorted({y for r in series.values() for y in r})
    agg = {"years": years, "entities": {}, "usa_world_share": {}, "defaults": {}, "rank_checks": {}, "world_subsistence": {}}
    for e in B.ENTITIES:
        agg["entities"][e] = {m: {} for m in METRICS}
        agg["entities"][e]["in_default_share"] = {}
        for y in years:
            views = [r[y]["entities"].get(e) for r in series.values() if y in r]
            views = [v for v in views if v]
            for m in METRICS:
                s = summary([v.get(m) for v in views])
                if s:
                    agg["entities"][e][m][y] = s
            if views:
                agg["entities"][e]["in_default_share"][y] = sum(v["in_default"] for v in views) / len(views)
    for y in years:
        rs = [r[y] for r in series.values() if y in r]
        agg["world_subsistence"][y] = {m: s for m in ("subsistence_share", "farm_share", "subsistence_ceiling_gap",
                                                       "subsistence_ceiling_gap_max", "peasants_over_floor",
                                                       "subsisting_at_guard", "subsisting_at_8_steps",
                                                       "peasant_sol_at_8_steps", "radicals_share_at_8_steps")
                                       if (s := summary([(r.get("world_subsistence") or {}).get(m) for r in rs]))}
        s = summary([r["usa_world_share"] for r in rs])
        if s:
            agg["usa_world_share"][y] = s
        agg["defaults"][y] = {"median_count": statistics.median([len(r["defaults"]) for r in rs]),
                              "great_power_defaults": sorted({e for r in rs for e in B.GREAT_POWERS
                                                              if (v := r["entities"].get(e)) and v["in_default"]})}
        agg["rank_checks"][y] = {name: sum(1 for r in rs if fn(y, r["ranking"])) / len(rs) for name, fn in B.RANK_RULES}
    agg["funding"] = FD.aggregate(series, years, summary)
    return agg


def compare(agg: dict) -> list[dict]:
    """One row per (table, entity, year) with a benchmark band: median, band, verdict, how far off."""
    rows = []
    for key, (title, table) in B.TABLES.items():
        for e in table:
            for y, s in agg["entities"].get(e, {}).get(key, {}).items():
                bd = B.band(table, e, y)
                if not bd:
                    continue
                med = s["median"]
                verdict = "ok" if bd[0] <= med <= bd[1] else ("low" if med < bd[0] else "high")
                off = med / bd[0] if verdict == "low" else (med / bd[1] if verdict == "high" else 1.0)
                rows.append({"metric": key, "title": title, "entity": e, "year": y, "median": med,
                             "p25": s["p25"], "p75": s["p75"], "n": s["n"], "low": bd[0], "high": bd[1],
                             "verdict": verdict, "factor": off})
    rows += subsistence_gates(agg)
    rows += FD.gate_rows(agg)
    for y, s in agg["usa_world_share"].items():
        bd = B.band(B.USA_WORLD_SHARE, None, y)
        if bd:
            med = s["median"]
            verdict = "ok" if bd[0] <= med <= bd[1] else ("low" if med < bd[0] else "high")
            rows.append({"metric": "usa_world_share", "title": "USA share of world GDP", "entity": "USA",
                         "year": y, "median": med, "p25": s["p25"], "p75": s["p75"], "n": s["n"],
                         "low": bd[0], "high": bd[1], "verdict": verdict,
                         "factor": med / bd[0] if verdict == "low" else (med / bd[1] if verdict == "high" else 1.0)})
    return rows


def subsistence_gates(agg: dict) -> list[dict]:
    """Ceiling gates (P1-1, docs/agents/areas/subsistence.md) as comparison rows: subsistence share at or under its
    ceiling, max ceiling gap <= GAP_MAX wealth levels and peasants over the floor <= 5% (from 1947, save measure,
    countries at the famine guard left out)."""
    rows = []

    def row(metric, title, entity, y, s, hi):
        med = s["median"]
        ok = med <= hi
        rows.append({"metric": metric, "title": title, "entity": entity, "year": y, "median": med, "p25": s["p25"],
                     "p75": s["p75"], "n": s["n"], "low": 0.0, "high": hi, "verdict": "ok" if ok else "high",
                     "factor": 1.0 if ok else (med / hi if hi else float("inf"))})

    for e, caps in B.SUBSISTENCE_SHARE_MAX.items():
        ser = agg["world_subsistence"] if e == "World" else {y: v for y, v in agg["entities"].get(e, {}).get("subsistence_share", {}).items()}
        for y, hi in caps.items():
            s = ser.get(y, {}).get("subsistence_share") if e == "World" else ser.get(y)
            if s:
                row("subsistence_share", "Subsistence share of the workforce (ceiling)", e, y, s, hi)
    for y, ws in agg["world_subsistence"].items():
        if y < 1947:
            continue
        if ws.get("subsistence_ceiling_gap_max") is not None:
            row("subsistence_ceiling_gap_max", "Max subsistence ceiling gap, wealth levels (countries >= 100k subsisting)",
                "World", y, ws["subsistence_ceiling_gap_max"], B.SUBSISTENCE_CEILING_GAP_MAX)
        if ws.get("peasants_over_floor") is not None:
            row("peasants_over_floor", "Subsisting workforce in countries over the ceiling", "World", y,
                ws["peasants_over_floor"], B.PEASANTS_OVER_FLOOR_MAX)
    return rows


def building_drivers(series: dict, entity: str, year: int, target_ratio: float, top: int = 6) -> dict:
    """Which building types make entity's value added differ from target_ratio x the USA's.

    For each building type b: surplus_b = VA(entity, b) - target_ratio * VA(USA, b), with VA (value
    added: sales minus input costs, annualised) taken as the median over runs. The surpluses sum to
    the entity's value-added gap, so the largest ones are the buildings driving the deviation.
    """
    per_b = {}
    for r in series.values():
        if year not in r:
            continue
        ev, uv = r[year]["entities"].get(entity), r[year]["entities"].get("USA")
        if not ev or not uv:
            continue
        for b in set(ev["buildings"]) | set(uv["buildings"]):
            e_va = ev["buildings"].get(b, {}).get("va", 0.0)
            u_va = uv["buildings"].get(b, {}).get("va", 0.0)
            per_b.setdefault(b, []).append((e_va - target_ratio * u_va, e_va, u_va,
                                            ev["buildings"].get(b, {}).get("levels", 0.0),
                                            uv["buildings"].get(b, {}).get("levels", 0.0)))
    rows = []
    for b, xs in per_b.items():
        rows.append({"building": b, "surplus": statistics.median(x[0] for x in xs),
                     "va": statistics.median(x[1] for x in xs), "usa_va": statistics.median(x[2] for x in xs),
                     "levels": statistics.median(x[3] for x in xs), "usa_levels": statistics.median(x[4] for x in xs)})
    rows.sort(key=lambda r: r["surplus"])
    return {"over": [r for r in reversed(rows) if r["surplus"] > 0][:top],
            "under": [r for r in rows if r["surplus"] < 0][:top]}


def losers(series: dict, entity: str, year: int, top: int = 6) -> list[dict]:
    """Producing building types with the most negative median annual profit for entity (money-losing chains)."""
    per_b = {}
    for r in series.values():
        v = r.get(year, {}).get("entities", {}).get(entity)
        if v:
            for b, x in v["buildings"].items():
                if x.get("sales", 0) <= 0:
                    continue  # government, military and construction buildings: costs by design
                per_b.setdefault(b, []).append((x["profit"], x["levels"]))
    rows = [{"building": b, "profit": statistics.median(p for p, _ in xs), "levels": statistics.median(l for _, l in xs)}
            for b, xs in per_b.items()]
    return sorted((r for r in rows if r["profit"] < 0), key=lambda r: r["profit"])[:top]


def pm_mix(series: dict, entity: str, year: int, buildings: list[str]) -> dict:
    """{building: [(pm, share of levels)]} summed over runs."""
    out = {}
    for b in buildings:
        tot, levels = {}, 0.0
        for r in series.values():
            v = r.get(year, {}).get("entities", {}).get(entity)
            if not v or b not in v.get("production_methods", {}):
                continue
            levels += v["buildings"].get(b, {}).get("levels", 0.0)
            for pm, lv in v["production_methods"][b].items():
                tot[pm] = tot.get(pm, 0) + lv
        if tot and levels:
            # one PM per group per building, so a share is the part of the levels running that PM
            out[b] = sorted(((pm, lv / levels) for pm, lv in tot.items()), key=lambda x: -x[1])[:8]
    return out


def top_shares(series: dict, entity: str, year: int, top: int = 12) -> list:
    """[(building, median share of value added)] for the entity's biggest building types."""
    per = {}
    for r in series.values():
        v = r.get(year, {}).get("entities", {}).get(entity)
        for b, x in (v or {}).get("va_shares", {}).items():
            per.setdefault(b, []).append(x)
    rows = [(b, statistics.median(xs)) for b, xs in per.items()]
    return sorted(rows, key=lambda r: -r[1])[:top]
