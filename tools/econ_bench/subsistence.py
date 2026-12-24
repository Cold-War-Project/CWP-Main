"""Subsistence and farm-labour metrics (subsistence income ceiling, P1-1; docs/agents/areas/subsistence.md).

Called by save.extract; adds per country:

    subs = {
        "market": market key (the country's `market` field; the country's own id if the save has none),
        "land_law": active land-reform law, "units": its subsistence income units (4 homesteading / peasant
        proprietorship, else 3),
        "w_low_script", "p_script", "steps_script": the controller's own view (the country's variables
        cwp_subs_w_low, cwp_subs_p, cwp_subs_steps),
        "step_mean": subsisting-workforce-weighted mean of the states' cwp_subs_step,
        "steps": the country's steps (steps_script; step_mean on saves without it),
        "subsisting": subsisting workforce, "farm_employees": employees of non-subsistence farms, ranches and
        plantations, "workforce": subsisting + salaried + unemployed,
        "w_low_save": the country's W_low measured from the save's pops (workforce-weighted wealth of employed
        laborers and machinists in wage jobs in its own states; the whole market's when the country has fewer than
        MIN_WAGE_WORKFORCE of them, as the script), "w_low_fallback": True when the market's was used,
        "p_save": the same for the country's subsistence peasants,
        "ceiling_gap": P - (W_low - margin) in wealth levels from the save (> 0: peasants closer to the lowest wage
        than the rule allows), "ceiling_gap_script": the same from the controller's variables,
        "at_guard": the country sits at the 14-step famine guard (the rule cannot cut further),
        "peasant_wealth": the country's subsistence peasants' workforce-weighted wealth,
        "peasant_sol": their workforce-weighted standard of living (the pops' previous_quality_of_life),
        "sol_over_wealth": peasant_sol - peasant_wealth (measured own-produce SoL plus any other SoL modifiers),
        "own_produce_sol": the model's own-produce SoL at the country's steps, OWN_PRODUCE_BASE + SOL_LEVELS[steps],
        "radicals_share": radicals / population (all pops of the country's states),
    }

The rule is the script's (cwp_subsistence_wage_pop / cwp_subsistence_peasant_pop). The save does not record a pop's
strata, so the save measure leaves out farmers (lower strata only under the Edo hierarchy, where the script counts
them).

Peasant radicals are not in the save itself: a 1.15.3 save's pop record keeps only `loyalists_and_radicals` (loyalists
plus radicals summed, no split), `political_strength`, `political_movement_support` and `interest_group_support_data`.
Radicals and loyalists exist only as state/country pop_statistics totals. A yearly recorder on_action
(common/on_actions/cwp_stat_peasant_radicals_on_actions.txt, introduced on econ/subsistence-ceiling 2026-12-03) writes
country variables, read here as "peasant_radicals_share" (radicals / total size over all peasant pops) and
"subs_peasant_radicals_share" (peasants in subsistence buildings only); None (report: n/a) on saves of builds before it.
The report keeps the proxy columns (country radicals_share, peasant_sol, sol_over_wealth) beside them.
"""
from __future__ import annotations

import glob
import os
import re
from functools import lru_cache

from .save import db_entries, field, fnum, signed_identity, sub_block, top_section

MOD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

MARGIN = 1.0            # cwp_subsistence_margin_levels (common/script_values/cwp_subsistence_values.txt)
MAX_STEPS = 14          # cwp_subsistence_max_steps
MIN_WAGE_WORKFORCE = 20000  # cwp_subsistence_min_wage_workforce (x 1000 workers); per country, else the market's
# Radical counter: base_values' whole-level own-produce SoL, plus cwp_subsistence_sol_levels (the wealth levels s steps
# cost at equilibrium, round(-ln(1 - 0.05 s) / ln 1.085)) via cwp_subsistence_own_produce.
OWN_PRODUCE_BASE = 3
SOL_LEVELS = (0, 1, 1, 2, 3, 4, 4, 5, 6, 7, 8, 10, 11, 13, 15)
HIGH_STEPS = 8          # "deep cut" countries for the radical-counter metrics (peasant SoL, radicals share)
FOUR_UNIT_LAWS = {"law_homesteading", "law_peasant_proprietorship"}
WAGE_POP_TYPES = {"laborers", "machinists"}
# Groups that are not wage jobs (with their child groups): as cwp_subsistence_wage_job_building.
EXCLUDED_GROUPS = {"bg_government", "bg_research_institutes", "bg_public_infrastructure", "bg_construction",
                   "bg_military", "bg_wmd", "bg_monuments", "bg_monuments_hidden", "bg_canals", "bg_owner_buildings"}
FARM_GROUPS = {"bg_agriculture", "bg_ranching", "bg_plantations"}
# Wealth levels above the target (P - (W_low - margin) = 0) the gates tolerate: the lag of pop wealth behind income
# (the controller tightens only after P settles; the deadband is below the target).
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
    return {k: signed_identity(v) for k, v in _VAR.findall(sub_block(body, "variables"))}


def _gap(p, w_low):
    return p - (w_low - MARGIN) if p is not None and w_low else None


def extract_subsistence(text: str, countries: dict, state_owner: dict, country_market: dict) -> dict:
    """Fill countries[cid]["subs"]; return market-level notes for save["market"]."""
    groups = building_groups()
    subs = {cid: {"market": country_market.get(cid) or f"c{cid}", "land_law": None, "units": 3,
                  "subsisting": c.get("subsisting", 0.0), "farm_employees": 0.0,
                  "workforce": c.get("subsisting", 0.0) + c.get("salaried", 0.0) + c.get("unemployed", 0.0),
                  "_step_w": 0.0, "_pw": 0.0, "_pn": 0.0, "_ww": 0.0, "_wn": 0.0, "_sw": 0.0, "_sn": 0.0,
                  "rural_folk_clout": None,
                  "radicals_share": (c.get("radicals", 0.0) / c["population"]) if c.get("population") else None}
            for cid, c in countries.items()}

    for _, b in db_entries(top_section(text, "laws")):
        if "active=yes" not in b:
            continue
        cid, law = field(b, "country"), field(b, "law")
        if cid in subs and law and "lawgroup_land_reform" == _law_group(law):
            subs[cid]["land_law"] = law
            subs[cid]["units"] = 4 if law in FOUR_UNIT_LAWS else 2.7 if law == "law_collectivized_agriculture" else 3

    # The controller's view: the country's own variables (per-country rule).
    script = {}
    for cid, body in db_entries(top_section(text, "country_manager")):
        if cid in subs:
            v = _vars(body)
            if "cwp_subs_w_low" in v:
                script[cid] = (v.get("cwp_subs_w_low"), v.get("cwp_subs_p"), v.get("cwp_subs_steps"))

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

    # Pops: W_low and P per country (workforce-weighted wealth), the wage pool per market for the fallback.
    mk = {}  # market -> [ww, wn]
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
        s = subs[cid]
        if ptype == "peasants" and k == "subsistence":
            s["_pw"] += float(wealth) * wf
            s["_pn"] += wf
            sol = field(body, "previous_quality_of_life")
            if sol is not None:
                s["_sw"] += float(sol) * wf
                s["_sn"] += wf
        elif ptype in WAGE_POP_TYPES and k == "wage":
            acc = mk.setdefault(s["market"], [0.0, 0.0])
            acc[0] += float(wealth) * wf
            acc[1] += wf
            s["_ww"] += float(wealth) * wf
            s["_wn"] += wf
    market_w_low = {m: a[0] / a[1] for m, a in mk.items() if a[1] >= MIN_WAGE_WORKFORCE}

    # Rural Folk clout (the agrarian IG), field as geo.py reads it.
    for _, body in db_entries(top_section(text, "interest_groups")):
        cid = field(body, "country")
        if cid in subs and field(body, "definition") == "ig_rural_folk" and field(body, "dead") != "yes":
            subs[cid]["rural_folk_clout"] = fnum(body, "clout")

    for cid, s in subs.items():
        sw, pw, pn = s.pop("_step_w"), s.pop("_pw"), s.pop("_pn")
        ww, wn, solw, soln = s.pop("_ww"), s.pop("_wn"), s.pop("_sw"), s.pop("_sn")
        s["step_mean"] = sw / s["subsisting"] if s["subsisting"] else 0.0
        s["w_low_fallback"] = wn < MIN_WAGE_WORKFORCE
        s["w_low_save"] = ww / wn if not s["w_low_fallback"] else market_w_low.get(s["market"])
        s["p_save"] = pw / pn if pn else None
        sc = script.get(cid, (None, None, None))
        s["w_low_script"], s["p_script"], s["steps_script"] = sc
        s["steps"] = s["steps_script"] if s["steps_script"] is not None else s["step_mean"]
        s["at_guard"] = s["steps"] >= MAX_STEPS - 0.5
        # Gate: save measure only. The script's own gap is kept apart (ceiling_gap_script), never a gate.
        s["ceiling_gap"] = _gap(s["p_save"], s["w_low_save"])
        s["ceiling_gap_script"] = _gap(s["p_script"], s["w_low_script"])
        sv = countries[cid].get("stat_vars") or {}
        for k in ("cwp_stat_peasant_starving", "cwp_stat_peasant_sol_lt5", "cwp_stat_peasant_sol_ge10",
                  "cwp_stat_sol_gap", "cwp_stat_migration_pull"):
            s[k.replace("cwp_stat_", "")] = sv.get(k)
        # Peasant radicals recorder (common/on_actions/cwp_stat_peasant_radicals_on_actions.txt, from econ/subsistence-
        # ceiling 2026-12-03): radicals per 1000 peasants -> share. None (n/a) on saves of builds without it.
        for k, name in (("cwp_stat_peasant_radicals_permille", "peasant_radicals_share"),
                        ("cwp_stat_subs_peasant_radicals_permille", "subs_peasant_radicals_share")):
            s[name] = sv[k] / 1000 if sv.get(k) is not None else None
        s["peasant_wealth"] = pw / pn if pn else None
        s["peasant_sol"] = solw / soln if soln else None
        s["sol_over_wealth"] = (s["peasant_sol"] - s["peasant_wealth"]
                                if s["peasant_sol"] is not None and s["peasant_wealth"] is not None else None)
        s["own_produce_sol"] = OWN_PRODUCE_BASE + SOL_LEVELS[max(0, min(MAX_STEPS, int(round(s["steps"] or 0))))]
        countries[cid]["subs"] = s
    return {"subs_markets_with_w_low": len(market_w_low),
            "subs_country_market_field": any(country_market.values())}


@lru_cache(maxsize=None)
def _law_groups() -> dict:
    from .sectors import law_groups
    return law_groups()


def _law_group(law: str):
    return _law_groups().get(law)


def entity_metrics(cs: list) -> dict:
    """subsistence_share, farm_share, ceiling gap (max, subsisting-weighted), peasants_over_floor and the radical
    counter at >= HIGH_STEPS steps for the countries that make up an entity (or the world)."""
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
    deep = [s for s in xs if s.get("steps", 0) >= HIGH_STEPS]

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
        "peasant_sol": wmean("peasant_sol", lambda s: s["subsisting"]),
        # Radical counter (own-produce SoL 3 + SOL_LEVELS[steps]): countries at >= HIGH_STEPS steps. Share of
        # subsisting workforce there, their peasants' SoL (subsisting-weighted) and radicals share (population-weighted).
        "subsisting_at_8_steps": sum(s["subsisting"] for s in deep) / sub if sub else None,
        "peasant_sol_at_8_steps": (sum(s["peasant_sol"] * s["subsisting"] for s in deep if s.get("peasant_sol") is not None)
                                   / sum(s["subsisting"] for s in deep if s.get("peasant_sol") is not None)
                                   if any(s.get("peasant_sol") is not None and s["subsisting"] for s in deep) else None),
        "radicals_share_at_8_steps": (sum(s["radicals_share"] * pop[id(s)] for s in deep if s.get("radicals_share") is not None)
                                      / sum(pop[id(s)] for s in deep if s.get("radicals_share") is not None)
                                      if any(s.get("radicals_share") is not None and pop[id(s)] for s in deep) else None),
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
