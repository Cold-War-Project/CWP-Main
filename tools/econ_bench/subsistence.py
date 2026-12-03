"""Subsistence and farm-labour metrics (subsistence income ceiling, P1-1; docs/agents/areas/subsistence.md).

Called by save.extract; adds per country:

    subs = {
        "market": market key (the country's `market` field; the country's own id if the save has none),
        "land_law": active land-reform law,
        "units": subsistence income units under that law (4 homesteading / peasant proprietorship, else 3),
        "w_low_script": the controller's bottom-decile wage (country variable cwp_subs_w_low, market owners only),
        "step_mean": subsisting-workforce-weighted mean of the states' cwp_subs_step,
        "subsisting": subsisting workforce, "farm_employees": employees of non-subsistence farms, ranches and
        plantations, "workforce": subsisting + salaried + unemployed,
        "income": subsistence income per worker after the ceiling (model: unit value x units x (1 - 0.05 step)),
        "w_low_save": the market's level-weighted bottom-decile wage measured from the save (None until the wage
        field is confirmed: see WAGE_FIELDS), "ceiling_ratio": income / W_low (save measure, else the script's),
        "peasant_wealth": size-weighted mean wealth of peasant pops (None if the save has no `wealth` field),
    }

Market-level values (W_low) are computed here, over every country in the market, and copied to each member.
The counted-building rule copies the script trigger cwp_subsistence_counted_building.
"""
from __future__ import annotations

import glob
import os
import re
from functools import lru_cache

from .save import db_entries, field, fnum, sub_block, top_section

MOD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

UNIT_VALUE = 150.0      # cwp_subsistence_unit_value (common/script_values/cwp_subsistence_values.txt)
MARGIN = 0.9            # cwp_subsistence_margin
STEP = 0.05             # cwp_subsistence_step
DECILE = 0.10
MIN_LEVELS = 10
FOUR_UNIT_LAWS = {"law_homesteading", "law_peasant_proprietorship"}
# Groups left out of the wage ladder (with their child groups): as cwp_subsistence_counted_building.
EXCLUDED_GROUPS = {"bg_government", "bg_research_institutes", "bg_public_infrastructure", "bg_construction",
                   "bg_military", "bg_wmd", "bg_monuments", "bg_monuments_hidden", "bg_canals", "bg_owner_buildings"}
FARM_GROUPS = {"bg_agriculture", "bg_ranching", "bg_plantations"}

# Wage per employee in a building entry. NOT CONFIRMED: no 1.15.3 debug save was available when this was written
# (save.py's docstring marks wages as unparsed). Step 0: open a debug save, find the field that holds a building's
# wage, and put it first here with its kind: "rate_annual" (wage a year per employee, like the `earnings` trigger),
# "rate_weekly" (per employee per week) or "bill_weekly" (total weekly wage bill; divided by employees). The first
# field found in a building is used; the matched name is reported as market["subs_wage_field"].
WAGE_FIELDS = (("wage", "rate_weekly"), ("wages", "bill_weekly"), ("salaries", "bill_weekly"))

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


def _wage(body: str):
    """(annual wage per employee, field name) or (None, None)."""
    emp = fnum(body, "previous_staffing")
    for name, kind in WAGE_FIELDS:
        v = field(body, name)
        if v is None:
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        if kind == "rate_annual":
            return x, name
        if kind == "rate_weekly":
            return x * 52, name
        if kind == "bill_weekly" and emp > 0:
            return x * 52 / emp, name
    return None, None


def _decile(pairs):
    """Level-weighted 10th percentile of [(wage, levels)]."""
    pairs = sorted(p for p in pairs if p[1] > 0)
    total = sum(lv for _, lv in pairs)
    if total < MIN_LEVELS:
        return None
    cum = 0.0
    for w, lv in pairs:
        cum += lv
        if cum >= DECILE * total:
            return w
    return pairs[-1][0] if pairs else None


def extract_subsistence(text: str, countries: dict, state_owner: dict, country_market: dict) -> dict:
    """Fill countries[cid]["subs"]; return market-level notes for save["market"]."""
    groups = building_groups()
    subs = {cid: {"market": country_market.get(cid) or f"c{cid}", "land_law": None, "units": 3,
                  "w_low_script": None, "subsisting": c.get("subsisting", 0.0), "farm_employees": 0.0,
                  "workforce": c.get("subsisting", 0.0) + c.get("salaried", 0.0) + c.get("unemployed", 0.0),
                  "_step_w": 0.0, "_pw": 0.0, "_pn": 0.0}
            for cid, c in countries.items()}

    for _, b in db_entries(top_section(text, "laws")):
        if "active=yes" not in b:
            continue
        cid, law = field(b, "country"), field(b, "law")
        if cid in subs and law and "lawgroup_land_reform" == _law_group(law):
            subs[cid]["land_law"] = law
            subs[cid]["units"] = 4 if law in FOUR_UNIT_LAWS else 3

    for cid, body in db_entries(top_section(text, "country_manager")):
        if cid in subs:
            v = _vars(body).get("cwp_subs_w_low")
            subs[cid]["w_low_script"] = v

    # States: the controller's step, weighted by subsisting workforce.
    for sid, body in db_entries(top_section(text, "states")):
        cid = state_owner.get(sid)
        if cid not in subs:
            continue
        step = _vars(body).get("cwp_subs_step", 0.0)
        sw = fnum(sub_block(body, "pop_statistics"), "population_subsisting_workforce", 2)
        subs[cid]["_step_w"] += step * sw

    # Buildings: farm employees, and the wage ladder per market.
    ladder, wage_field = {}, None
    for _, body in db_entries(top_section(text, "building_manager")):
        bt = (field(body, "building") or "").strip('"')
        cid = state_owner.get(field(body, "state", default=""))
        if not bt or cid not in subs:
            continue
        g = groups.get(bt, set())
        lv = fnum(body, "levels")
        emp = fnum(body, "previous_staffing")
        subsistence = bt.startswith("building_subsistence")
        if not subsistence and g & FARM_GROUPS:
            subs[cid]["farm_employees"] += emp
        if subsistence or g & EXCLUDED_GROUPS or lv < 1:
            continue
        staffing = fnum(body, "staffing")
        if lv and staffing / lv < 0.5 and emp <= 0:   # staffing/levels > 0.5 is save.py's "staffed" test
            continue
        w, name = _wage(body)
        if w is None or w <= 0:
            continue
        wage_field = wage_field or name
        ladder.setdefault(subs[cid]["market"], []).append((w, lv))
    w_low = {m: _decile(p) for m, p in ladder.items()}

    # Peasant wealth (pops section). Field names as tools/arable/alloc_reference.py reads them.
    for _, body in db_entries(top_section(text, "pops")):
        if not re.search(r'^\ttype="?peasants"?', body, re.M):
            continue
        sid = (re.search(r"^\tlocation=(\d+)", body, re.M) or [None, None])[1]
        cid = state_owner.get(sid)
        wealth = field(body, "wealth")
        if cid not in subs or wealth is None:
            continue
        size = fnum(body, "size")
        subs[cid]["_pw"] += float(wealth) * size
        subs[cid]["_pn"] += size

    market_w_script = {}
    for cid, s in subs.items():
        if s["w_low_script"] is not None and s["w_low_script"] > 0:
            market_w_script[s["market"]] = s["w_low_script"]
    for cid, s in subs.items():
        sw, pw, pn = s.pop("_step_w"), s.pop("_pw"), s.pop("_pn")
        s["step_mean"] = sw / s["subsisting"] if s["subsisting"] else 0.0
        s["income"] = UNIT_VALUE * s["units"] * (1 - STEP * s["step_mean"])
        s["w_low_save"] = w_low.get(s["market"])
        s["w_low_market_script"] = market_w_script.get(s["market"])
        ref = s["w_low_save"] or s["w_low_market_script"]
        s["ceiling_ratio"] = s["income"] / ref if ref else None
        s["ceiling_ratio_source"] = "save" if s["w_low_save"] else ("script" if ref else None)
        s["peasant_wealth"] = pw / pn if pn else None
        countries[cid]["subs"] = s
    return {"subs_wage_field": wage_field, "subs_markets_with_w_low": sum(1 for v in w_low.values() if v),
            "subs_country_market_field": any(country_market.values())}


@lru_cache(maxsize=None)
def _law_groups() -> dict:
    from .sectors import law_groups
    return law_groups()


def _law_group(law: str):
    return _law_groups().get(law)


def entity_metrics(cs: list) -> dict:
    """subsistence_share, farm_share, ceiling ratio (max, workforce-weighted) and peasants_over_floor for the
    countries that make up an entity (or the world)."""
    xs = [c["subs"] for c in cs if c.get("subs")]
    wf = sum(s["workforce"] for s in xs)
    sub = sum(s["subsisting"] for s in xs)
    farm = sum(s["farm_employees"] for s in xs)
    rated = [s for s in xs if s["ceiling_ratio"] is not None and s["subsisting"] > 0]
    rsub = sum(s["subsisting"] for s in rated)
    over = sum(s["subsisting"] for s in rated if s["ceiling_ratio"] > 1.0)
    big = [s["ceiling_ratio"] for s in rated if s["subsisting"] >= 100000]
    pw = [(s["peasant_wealth"], s["subsisting"]) for s in xs if s["peasant_wealth"] is not None and s["subsisting"]]
    return {
        "subsistence_share": sub / wf if wf else None,
        "farm_share": (sub + farm) / wf if wf else None,
        "subsistence_ceiling_ratio": sum(s["ceiling_ratio"] * s["subsisting"] for s in rated) / rsub if rsub else None,
        "subsistence_ceiling_ratio_max": max(big) if big else None,
        "peasants_over_floor": over / rsub if rsub else None,
        "peasant_wealth": sum(w * n for w, n in pw) / sum(n for _, n in pw) if pw else None,
    }
