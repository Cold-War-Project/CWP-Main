"""Subsistence and farm-labour metrics (subsistence income ceiling, P1-1; docs/agents/areas/subsistence.md).

Called by save.extract; adds per country:

    subs = {
        "market": market key (the country's `market` field; the country's own id if the save has none),
        "land_law": active land-reform law, "units": its subsistence income units (4 homesteading / peasant
        proprietorship, else 3),
        "w_low_script", "p_script", "mkt_step_script": the controller's own view (market owner variables
        cwp_subs_w_low, cwp_subs_p, cwp_subs_mkt_step), copied to every member of the market,
        "step_mean": subsisting-workforce-weighted mean of the states' cwp_subs_step,
        "subsisting": subsisting workforce, "farm_employees": employees of non-subsistence farms, ranches and
        plantations, "workforce": subsisting + salaried + unemployed,
        "w_low_save": the market's W_low measured from the save's pops (workforce-weighted wealth of employed
        laborers and machinists in wage jobs), "p_save": the same for its subsistence peasants,
        "ceiling_gap": P - (W_low - margin) in wealth levels from the save (> 0: peasants closer to the lowest wage
        than the rule allows), "ceiling_gap_script": the same from the controller's variables,
        "at_guard": the market sits at the 14-step famine guard (the rule cannot cut further),
        "peasant_wealth": the country's subsistence peasants' workforce-weighted wealth,
    }

The rule is the script's (cwp_subsistence_wage_pop / cwp_subsistence_peasant_pop). The save does not record a pop's
strata, so the save measure leaves out farmers (lower strata only under the Edo hierarchy, where the script counts
them).
"""
from __future__ import annotations

import glob
import os
import re
from functools import lru_cache

from .save import db_entries, field, fnum, sub_block, top_section

MOD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

MARGIN = 1.0            # cwp_subsistence_margin_levels (common/script_values/cwp_subsistence_values.txt)
MAX_STEPS = 14          # cwp_subsistence_max_steps
MIN_WAGE_WORKFORCE = 20000  # cwp_subsistence_min_wage_workforce (x 1000 workers)
FOUR_UNIT_LAWS = {"law_homesteading", "law_peasant_proprietorship"}
WAGE_POP_TYPES = {"laborers", "machinists"}
# Groups that are not wage jobs (with their child groups): as cwp_subsistence_wage_job_building.
EXCLUDED_GROUPS = {"bg_government", "bg_research_institutes", "bg_public_infrastructure", "bg_construction",
                   "bg_military", "bg_wmd", "bg_monuments", "bg_monuments_hidden", "bg_canals", "bg_owner_buildings"}
FARM_GROUPS = {"bg_agriculture", "bg_ranching", "bg_plantations"}
# Wealth levels above the target (P - (W_low - margin) = 0) the gates tolerate: the rule's one-level deadband
# plus the lag of pop wealth behind income.
GAP_TOLERANCE = 1.0

_VAR = re.compile(r"flag=(cwp_subs_\w+)\s*data=\{\s*type=value\s*identity=(-?\d+)")


@lru_cache(maxsize=None)
def building_groups(mod_root: str = MOD_ROOT) -> dict:
    """{building type: set of its group and every ancestor group}."""
    parent = {}
    for f in glob.glob(os.path.join(mod_root, "common/building_groups/*.txt")):
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"^(bg_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
            p = re.search(r"parent_group\s*=\s*(\w+)", m.group(2))
            parent[m.group(1)] = p.group(1) if p else None
    out = {}
    for f in glob.glob(os.path.join(mod_root, "common/buildings/*.txt")):
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"^(building_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
            g = re.search(r"building_group\s*=\s*(\w+)", m.group(2))
            chain, x = set(), g.group(1) if g else None
            while x and x not in chain:
                chain.add(x)
                x = parent.get(x)
            out[m.group(1)] = chain
    return out


def _vars(body: str) -> dict:
    return {k: int(v) / 100000 for k, v in _VAR.findall(sub_block(body, "variables"))}


def _gap(p, w_low):
    return p - (w_low - MARGIN) if p is not None and w_low else None


def extract_subsistence(text: str, countries: dict, state_owner: dict, country_market: dict) -> dict:
    """Fill countries[cid]["subs"]; return market-level notes for save["market"]."""
    groups = building_groups()
    subs = {cid: {"market": country_market.get(cid) or f"c{cid}", "land_law": None, "units": 3,
                  "subsisting": c.get("subsisting", 0.0), "farm_employees": 0.0,
                  "workforce": c.get("subsisting", 0.0) + c.get("salaried", 0.0) + c.get("unemployed", 0.0),
                  "_step_w": 0.0, "_pw": 0.0, "_pn": 0.0, "rural_folk_clout": None}
            for cid, c in countries.items()}

    for _, b in db_entries(top_section(text, "laws")):
        if "active=yes" not in b:
            continue
        cid, law = field(b, "country"), field(b, "law")
        if cid in subs and law and "lawgroup_land_reform" == _law_group(law):
            subs[cid]["land_law"] = law
            subs[cid]["units"] = 4 if law in FOUR_UNIT_LAWS else 3

    # The controller's view: variables on the market owner (market_manager's owner field). A country that owned a
    # market before joining another can carry stale variables until the new owner's next run: ignore those.
    owners = {field(b, "owner") for _, b in db_entries(top_section(text, "market_manager"))} - {None}
    script = {}
    for cid, body in db_entries(top_section(text, "country_manager")):
        if cid in subs and (cid in owners or not owners):
            v = _vars(body)
            if "cwp_subs_w_low" in v:
                script[subs[cid]["market"]] = (v.get("cwp_subs_w_low"), v.get("cwp_subs_p"),
                                               v.get("cwp_subs_mkt_step", 0.0))

    # States: the controller's step, weighted by subsisting workforce.
    for sid, body in db_entries(top_section(text, "states")):
        cid = state_owner.get(sid)
        if cid not in subs:
            continue
        step = _vars(body).get("cwp_subs_step", 0.0)
        sw = fnum(sub_block(body, "pop_statistics"), "population_subsisting_workforce", 2)
        subs[cid]["_step_w"] += step * sw

    # Buildings: farm employees; kind of each building id for the pop pass.
    kind = {}  # building id -> "subsistence" | "wage"
    for bid, body in db_entries(top_section(text, "building_manager")):
        bt = (field(body, "building") or "").strip('"')
        cid = state_owner.get(field(body, "state", default=""))
        if not bt or cid not in subs:
            continue
        g = groups.get(bt, set())
        if bt.startswith("building_subsistence"):
            kind[bid] = "subsistence"
            continue
        if g & FARM_GROUPS:
            subs[cid]["farm_employees"] += fnum(body, "previous_staffing")
        if not g & EXCLUDED_GROUPS:
            kind[bid] = "wage"

    # Pops: W_low and P per market (workforce-weighted wealth), P per country.
    mk = {}  # market -> [ww, wn, pw, pn]
    for _, body in db_entries(top_section(text, "pops")):
        ptype = field(body, "type")
        if ptype not in WAGE_POP_TYPES and ptype != "peasants":
            continue
        k = kind.get(field(body, "workplace"))
        wf = fnum(body, "workforce")
        wealth = field(body, "wealth")
        cid = state_owner.get(field(body, "location"))
        if k is None or wf <= 0 or wealth is None or cid not in subs:
            continue
        acc = mk.setdefault(subs[cid]["market"], [0.0, 0.0, 0.0, 0.0])
        if ptype == "peasants" and k == "subsistence":
            acc[2] += float(wealth) * wf
            acc[3] += wf
            subs[cid]["_pw"] += float(wealth) * wf
            subs[cid]["_pn"] += wf
        elif ptype in WAGE_POP_TYPES and k == "wage":
            acc[0] += float(wealth) * wf
            acc[1] += wf
    market_vals = {m: (a[0] / a[1] if a[1] >= MIN_WAGE_WORKFORCE else None, a[2] / a[3] if a[3] else None)
                   for m, a in mk.items()}

    # Rural Folk clout (the agrarian IG), field as geo.py reads it.
    for _, body in db_entries(top_section(text, "interest_groups")):
        cid = field(body, "country")
        if cid in subs and field(body, "definition") == "ig_rural_folk" and field(body, "dead") != "yes":
            subs[cid]["rural_folk_clout"] = fnum(body, "clout")

    for cid, s in subs.items():
        sw, pw, pn = s.pop("_step_w"), s.pop("_pw"), s.pop("_pn")
        s["step_mean"] = sw / s["subsisting"] if s["subsisting"] else 0.0
        s["w_low_save"], s["p_save"] = market_vals.get(s["market"], (None, None))
        sc = script.get(s["market"], (None, None, None))
        s["w_low_script"], s["p_script"], s["mkt_step_script"] = sc
        s["at_guard"] = s["step_mean"] >= MAX_STEPS - 0.5
        # Gate: save measure only. The script's own gap is kept apart (ceiling_gap_script), never a gate.
        s["ceiling_gap"] = _gap(s["p_save"], s["w_low_save"])
        s["ceiling_gap_script"] = _gap(s["p_script"], s["w_low_script"])
        sv = countries[cid].get("stat_vars") or {}
        for k in ("cwp_stat_peasant_starving", "cwp_stat_peasant_sol_lt5", "cwp_stat_peasant_sol_ge10",
                  "cwp_stat_sol_gap", "cwp_stat_migration_pull"):
            s[k.replace("cwp_stat_", "")] = sv.get(k)
        s["peasant_wealth"] = pw / pn if pn else None
        countries[cid]["subs"] = s
    return {"subs_markets_with_w_low": sum(1 for w, _ in market_vals.values() if w),
            "subs_country_market_field": any(country_market.values())}


@lru_cache(maxsize=None)
def _law_groups() -> dict:
    from .sectors import law_groups
    return law_groups()


def _law_group(law: str):
    return _law_groups().get(law)


def entity_metrics(cs: list) -> dict:
    """subsistence_share, farm_share, ceiling gap (max, subsisting-weighted) and peasants_over_floor for the
    countries that make up an entity (or the world)."""
    xs = [c["subs"] for c in cs if c.get("subs")]
    wf = sum(s["workforce"] for s in xs)
    sub = sum(s["subsisting"] for s in xs)
    farm = sum(s["farm_employees"] for s in xs)
    rated = [s for s in xs if s.get("ceiling_gap") is not None and s["subsisting"] > 0]
    rsub = sum(s["subsisting"] for s in rated)
    # Over the floor: more than GAP_TOLERANCE levels above the target while the controller can still cut.
    over = sum(s["subsisting"] for s in rated if s["ceiling_gap"] > GAP_TOLERANCE and not s["at_guard"])
    guard = sum(s["subsisting"] for s in xs if s.get("at_guard") and s["subsisting"] > 0)
    big = [s["ceiling_gap"] for s in rated if s["subsisting"] >= 100000 and not s["at_guard"]]
    scr = [s for s in xs if s.get("ceiling_gap_script") is not None and s["subsisting"] > 0]
    pw = [(s["peasant_wealth"], s["subsisting"]) for s in xs if s["peasant_wealth"] is not None and s["subsisting"]]
    pop = {id(s): c.get("population", 0.0) for c, s in ((c, c["subs"]) for c in cs if c.get("subs"))}

    def wmean(key, weight):
        v = [(s[key], weight(s)) for s in xs if s.get(key) is not None and weight(s) > 0]
        return sum(a * b for a, b in v) / sum(b for _, b in v) if v else None
    return {
        "subsistence_share": sub / wf if wf else None,
        "farm_share": (sub + farm) / wf if wf else None,
        "subsistence_ceiling_gap": sum(s["ceiling_gap"] * s["subsisting"] for s in rated) / rsub if rsub else None,
        "subsistence_ceiling_gap_max": max(big) if big else None,
        "peasants_over_floor": over / rsub if rsub else None,
        "subsisting_at_guard": guard / sub if sub else None,
        "peasant_wealth": sum(w * n for w, n in pw) / sum(n for _, n in pw) if pw else None,
        "wage_pop_wealth": wmean("w_low_save", lambda s: s["subsisting"]),
        # Not a gate: the controller's own view.
        "subsistence_ceiling_gap_script": (sum(s["ceiling_gap_script"] * s["subsisting"] for s in scr)
                                           / sum(s["subsisting"] for s in scr)) if scr else None,
        # A/B side effects (spec D4, review S4). Clout: population-weighted. Probe values (cwp_stat_*, only with
        # tools/subsistence/probe/cwp_subs_probe_on_actions.txt in the build): subsisting- or population-weighted.
        "rural_folk_clout": wmean("rural_folk_clout", lambda s: pop.get(id(s), 0.0)),
        "peasant_starving_share": wmean("peasant_starving", lambda s: s["subsisting"]),
        "peasant_sol_lt5_share": wmean("peasant_sol_lt5", lambda s: s["subsisting"]),
        "peasant_sol_ge10_share": wmean("peasant_sol_ge10", lambda s: s["subsisting"]),
        "sol_gap": wmean("sol_gap", lambda s: pop.get(id(s), 0.0)),
        "migration_pull": wmean("migration_pull", lambda s: pop.get(id(s), 0.0)),
    }
