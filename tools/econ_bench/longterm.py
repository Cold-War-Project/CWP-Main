"""Long-term economy measurement (P0 of the long-term economy program, 4 Dec 2026).

  python3 -m tools.econ_bench longterm --run <run dir> [--run <run dir> ...] --control <run dir> [--out DIR]

A run dir is a cwp-observe run (it holds `saves/`) or a folder of `.v3` / `.v3.zst` saves. The report takes the
**median over the runs** and compares every lever's measures with the control (one or more run dirs of the base
build). It writes REPORT-longterm.md (one section per lever, one pass/fail line per target of JUDGED-2 section 2,
plus the guards) and longterm.json.

Extraction (this file, `extract_sample`) is two-tier, because a full extract of a late save takes about 90 s:
  - light: every year's nearest-to-1 January save (country population, GDP, SoL, workforce split, famine, institutions,
    bureaucracy, laws, arable land, culture mix, migration flow; about 15 s);
  - full: the `--full-years` saves (default every five years, plus 1953), which add the building-level measures:
    automation rungs, sector jobs and value added, manufacturing output per worker, urban centres, administration
    jobs, government-owned levels, peasant to non-peasant transfers, and the pop-level qualification and SoL bands.
  - mass-migration markers are read from every save (`scan_markers`, about 6 s each), not only the sampled ones.
Extracts are cached next to the report (`cache/<run>/`), so a rerun reads no saves.

What the save cannot give is listed in the report footer ("Not measurable") and in
docs/agents/areas/economy-benchmarks.md.
"""
from __future__ import annotations

import bisect
import json
import math
import re
import statistics
import sys
from functools import lru_cache
from pathlib import Path

from .save import (db_entries, field, fnum, match_brace, read_text, signed_identity, sub_block, top_section,
                   extract)
from .sectors import ROOT_SECTOR, EXCLUDED, law_groups

# Countries the building-level (full) pass and the culture mix keep. HND is India; SOK is Nigeria in this mod.
FOCUS = ["USA", "GBR", "FRA", "GER", "ITA", "JAP", "RUS", "PRC", "HND", "BRZ", "SOK", "IDS", "CAN", "AST", "ROC"]
INDIA_TAGS = ["HND", "IND"]
PROFESSIONS = ["academics", "aristocrats", "bureaucrats", "capitalists", "clergymen", "clerks", "engineers", "farmers",
               "laborers", "machinists", "officers", "peasants", "shopkeepers", "slaves", "soldiers"]
LABORERS, PEASANTS = PROFESSIONS.index("laborers"), PROFESSIONS.index("peasants")
# British Isles cultures for the GBR foreign-culture share (JUDGED-2 lever 5: "non-British-isles culture share").
# heritage_british also holds australian and kiwi, so the heritage group is the wrong test.
BRITISH_ISLES = {"english", "scottish", "welsh", "irish"}
DEFAULT_FULL_YEARS = [1950, 1953, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990]
SCHEMA = 3      # bump when a full sample gains fields; older cached full samples are re-read
# Rungs the era >= 3 adoption metric leaves out (econ/automation-wage, docs/agents/areas/automation.md and
# breakeven-per-rung.md). They do not pay at a wage, so counting them reads PRC and India adoption high:
#  - the refinery owner's rungs: every PM of building_oil_refineries (4 kept rungs, all at zero wage);
#  - extraction (mining/oil) buildings: the mining ladders pay at zero wage (break-even 1.5, tools/mining);
#  - the 6 rungs the rule v3 caps (no extra jobs over the rung below, so no wage term).
EXCLUDED_AUTOMATION_BUILDINGS = {"building_oil_refineries"}
EXCLUDED_AUTOMATION_ROOTS = {"bg_extraction", "bg_fossil_fuels"}
CAPPED_RUNGS = {
    "pm_advanced_process_control_for_aircraft_manufactories",
    "pm_advanced_process_control_for_consumer_electronics_manufactories",
    "pm_programmable_robotic_automation_industry_for_paper_manufactories",
    "pm_autonomous_robotic_automation_for_paper_manufactories",
    "pm_autonomous_robotic_automation_for_tool_manufactories",
    "pm_autonomous_robotic_automation",  # computer_manufactories
}
MAX_GAP_DAYS = 160  # a year's sample is the save nearest 1 January, at most this far from it (saves are 5-10 months apart)
FIRST_YEAR_GAP_DAYS = 300  # 1946: the first save is 1946.10


# ----------------------------------------------------------------------------------------------------------------
# the mod's production-method ladders (read from common/, like DATA-B 6.1)
# ----------------------------------------------------------------------------------------------------------------

def _defs(root: Path, pattern: str, prefix: str) -> dict:
    out = {}
    for f in sorted(root.glob(pattern)):
        t = re.sub(r"#[^\n]*", "", f.read_text(encoding="utf-8-sig", errors="replace"))
        for m in re.finditer(r"^(%s\w*)\s*=\s*\{" % prefix, t, re.M):
            out[m.group(1)] = t[m.end():match_brace(t, m.end() - 1) - 1]
    return out


def _list(body: str, name: str) -> list:
    m = re.search(r"\b%s\s*=\s*\{([^}]*)\}" % name, body)
    return m.group(1).split() if m else []


@lru_cache(maxsize=None)
def ladders(mod_root: str) -> dict:
    """{pm: (group, rung index, group size, era, tech-gated group?)} for every PM, and building -> PM groups.
    A PM's era is the era of the earliest technology that unlocks it (0 when none does); era_3 is the 1950s."""
    root = Path(mod_root)
    if not (root / "common/production_method_groups").is_dir():
        raise SystemExit(f"--mod-root {mod_root} has no common/production_method_groups (a mod checkout, or `git archive <sha> common`)")
    era = {}
    for k, b in _defs(root, "common/technology/technologies/*.txt", "").items():
        m = re.search(r"era\s*=\s*era_(\d+)", b)
        if m:
            era[k] = int(m.group(1))
    pm_era = {}
    for k, b in _defs(root, "common/production_methods/*.txt", "pm_").items():
        es = [era[t] for t in _list(b, "unlocking_technologies") if t in era]
        pm_era[k] = min(es) if es else 0
    groups = {k: _list(b, "production_methods") for k, b in _defs(root, "common/production_method_groups/*.txt", "pmg_").items()}
    pm_pos = {}
    for g, pms in groups.items():
        # the labour-intensive rung (rung -1, first PM of an automation group) is not a rung of the ladder: the group's
        # rungs count from pm_no_automation, and a level running the labour PM counts as rung 0
        lab = [p for p in pms if p.startswith("pm_labour_intensive_")]
        pms = [p for p in pms if p not in lab]
        groups[g] = pms
        gated = any(pm_era.get(p, 0) > 0 for p in pms)
        for i, p in enumerate(pms):
            pm_pos.setdefault(p, []).append((g, i, len(pms), pm_era.get(p, 0), gated))
        for p in lab:
            pm_pos.setdefault(p, []).append((g, 0, len(pms), 0, gated))
    b_pmgs = {k: _list(b, "production_method_groups") for k, b in _defs(root, "common/buildings/*.txt", "building_").items()}
    roots = building_roots(str(root))
    no_era3 = {b for b in b_pmgs if b in EXCLUDED_AUTOMATION_BUILDINGS or roots.get(b) in EXCLUDED_AUTOMATION_ROOTS}
    return {"pm_pos": pm_pos, "b_pmgs": b_pmgs, "groups": groups, "pm_era": pm_era, "no_era3_buildings": no_era3}


def automation_stats(pms: dict, lad: dict) -> dict:
    """Ladder measures from `production_methods` {building: {pm: levels}} for one country, by level.

    automation PMGs are the groups whose name contains "automation" (rung 0 = pm_no_automation; the labour-intensive rung before it counts as rung 0).
      auto_levels   levels in tech-gated automation groups; auto_on: of those, levels above rung 0
      elig3         levels of the groups that have at least one era >= 3 rung (the "eligible" levels), leaving out the
                    rungs of EXCLUDED_AUTOMATION_* and CAPPED_RUNGS (zero-wage or capped: they pay at no wage)
      era3          of those, levels running an era >= 3 PM
      rung_sum      sum of levels x rung/(n-1) over auto_levels (mean automation rung score = rung_sum / auto_levels)
      all_levels, all_rung_sum   the same over every tech-gated group with 2+ PMs (DATA-B's all-PMG ladder score)
    """
    r = dict.fromkeys(("auto_levels", "auto_on", "elig3", "era3", "rung_sum", "all_levels", "all_rung_sum"), 0.0)
    g3 = {g for g, pm in lad["groups"].items() if any(lad["pm_era"].get(p, 0) >= 3 and p not in CAPPED_RUNGS for p in pm)}
    for bt, d in pms.items():
        for pm, lv in d.items():
            for g, i, n, e, gated in lad["pm_pos"].get(pm, ()):
                if g not in lad["b_pmgs"].get(bt, ()) or n < 2 or not gated:
                    continue
                score = i / (n - 1)
                r["all_levels"] += lv
                r["all_rung_sum"] += lv * score
                if "automation" in g:
                    r["auto_levels"] += lv
                    r["auto_on"] += lv if i > 0 else 0
                    r["rung_sum"] += lv * score
                    if g in g3 and bt not in lad["no_era3_buildings"] and pm not in CAPPED_RUNGS:
                        r["elig3"] += lv
                        r["era3"] += lv if e >= 3 else 0
    return r


@lru_cache(maxsize=None)
def building_roots(mod_root: str) -> dict:
    """{building: root building group} (bg_manufacturing, bg_service, ...), the sector map's own chain."""
    import glob
    import os
    parent = {}
    for f in glob.glob(os.path.join(mod_root, "common/building_groups/*.txt")):
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"^(bg_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
            p = re.search(r"parent_group\s*=\s*(\w+)", m.group(2))
            parent[m.group(1)] = p.group(1) if p else None

    def root(g):
        seen = set()
        while parent.get(g) and g not in seen:
            seen.add(g)
            g = parent[g]
        return g
    out = {}
    for f in glob.glob(os.path.join(mod_root, "common/buildings/*.txt")):
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"^(building_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
            g = re.search(r"building_group\s*=\s*(\w+)", m.group(2))
            if g:
                out[m.group(1)] = root(g.group(1))
    return out


def sector_stats(buildings: dict, mod_root: str) -> dict:
    """Jobs and value added by sector, and manufacturing output per worker, from a country's `buildings`.

    Jobs are `previous_staffing` of wage buildings: subsistence farms (their peasants earn no wage) and the
    government, military and construction buildings (not in the sector map) are left out. VA = (sales - inputs) x 52,
    the same as sectors.shares, so the tertiary share matches DATA-A 1e. mfg_* are the bg_manufacturing
    buildings at base prices (out_base, in_base), jobs, levels."""
    from .sectors import building_sectors
    smap, roots = building_sectors(mod_root), building_roots(mod_root)
    jobs, va = dict.fromkeys(("primary", "secondary", "tertiary"), 0.0), dict.fromkeys(("primary", "secondary", "tertiary"), 0.0)
    mfg = {"out_base": 0.0, "in_base": 0.0, "jobs": 0.0, "levels": 0.0}
    va_pos = 0.0  # sum of the positive per-building VAs: sectors.shares divides by this, so the shares match DATA-A 1e
    for b, x in buildings.items():
        s = smap.get(b)
        if s and not b.startswith("building_subsistence_"):
            jobs[s] += x.get("jobs", 0.0)
        if s:
            va[s] += (x["sales"] - x["inputs"]) * 52
            va_pos += max((x["sales"] - x["inputs"]) * 52, 0.0)
        if roots.get(b) == "bg_manufacturing":
            mfg["out_base"] += x.get("out_base", 0.0)
            mfg["in_base"] += x.get("in_base", 0.0)
            mfg["jobs"] += x.get("jobs", 0.0)
            mfg["levels"] += x["levels"]
    return {"jobs": jobs, "va": va, "va_pos": va_pos, "mfg": mfg}


# ----------------------------------------------------------------------------------------------------------------
# one save -> one compact sample
# ----------------------------------------------------------------------------------------------------------------

def _culture_names(text: str) -> dict:
    return {i: field(b, "type") for i, b in db_entries(top_section(text, "cultures")) if field(b, "type")}


def _by_culture(ps: str) -> dict:
    m = re.search(r"\n\t\tpopulation_by_culture=\{([^}]*)\}", ps)
    return {k: int(v) for k, v in re.findall(r"(\d+)=(\d+)", m.group(1))} if m else {}


def _states_pass(text: str, cname: dict) -> dict:
    """Per state: owner, region, arable land, population, culture mix, weekly migration, mass-migration marker."""
    out = {}
    for sid, b in db_entries(top_section(text, "states")):
        cid = field(b, "country")
        if not cid:
            continue
        ps = sub_block(b, "pop_statistics")
        pm = sub_block(b, "pop_migration_statistics")
        mm = re.search(r"\n\tmass_migration=\{\s*culture=(\d+)\s*country=(\d+)", b)
        reg = re.search(r'\n\tregion="?(\w+)', b)
        out[sid] = {
            "cid": cid, "region": reg.group(1) if reg else None, "arable": fnum(b, "arable_land"),
            "pop": sum(fnum(ps, k, 2) for k in ("population_lower_strata", "population_middle_strata", "population_upper_strata")),
            "cult": _by_culture(ps),
            "imm": fnum(pm, "weekly_immigration", 2), "emi": fnum(pm, "weekly_emigration", 2),
            "mm": (cname.get(mm.group(1), mm.group(1)), mm.group(2)) if mm else None,
        }
    return out


def _building_pass(text: str, state_cid: dict) -> dict:
    """One regex sweep of building_manager: peasant and soldier -> other pop-type transfers (the R7 route peasant ->
    soldier -> unemployed soldier -> laborer), and bid -> (type, state) for ownership.

    Returns {"peasant": {cid: {new_pop_type: total}}, "bstate": {bid: (type, state)}}. Transfers are the last
    week's employee_transfers of each building (the game keeps no longer history)."""
    sec = top_section(text, "building_manager")
    pat = re.compile(r'\n(\d+)=\{\n\tbuilding=(\w+)|\n\tstate=(\d+)|'
                     r'old_pop_type="(peasants|soldiers)"\s*new_pop_type="(\w+)"[^}]*?transfer_total=(\d+)')
    peasant, soldier, bstate, cur, cur_state = {}, {}, {}, None, None
    for m in pat.finditer(sec):
        if m.group(1):
            cur, cur_state = (m.group(1), m.group(2)), None
        elif m.group(3):
            cur_state = m.group(3)
            if cur:
                bstate[cur[0]] = (cur[1], cur_state)
        elif m.group(4):
            cid = state_cid.get(cur_state)
            if cid is not None:
                d = (peasant if m.group(4) == "peasants" else soldier).setdefault(cid, {})
                d[m.group(5)] = d.get(m.group(5), 0) + int(m.group(6))
    return {"peasant": peasant, "soldier": soldier, "bstate": bstate}


def _gov_levels(text: str, bstate: dict, state_cid: dict) -> dict:
    """Levels owned by the government (ownership identity = the building's own country), per country id, and
    the total levels per country that the ownership manager covers."""
    gov, tot = {}, {}
    for _, b in db_entries(top_section(text, "building_ownership_manager")):
        tb = field(b, "building")
        idm = re.search(r"identity=\{\s*(country|building)=(\d+)", b)
        if tb is None or not idm or tb not in bstate:
            continue
        cid = state_cid.get(bstate[tb][1])
        if cid is None:
            continue
        lv = fnum(b, "levels")
        tot[cid] = tot.get(cid, 0.0) + lv
        if idm.group(1) == "country" and idm.group(2) == cid:
            gov[cid] = gov.get(cid, 0.0) + lv
    return {"gov": gov, "total": tot}


def _pops_pass(text: str, state_cid: dict, want: set) -> dict:
    """Pop-level measures for the countries in `want` (cids): SoL bands (previous_quality_of_life, 5-point
    bands, people), literacy (num_literate over people), and for peasants the laborer qualification stock
    (qualifications index 8) against workforce."""
    p0 = text.index("\npops={")
    p1 = text.index("\ncountry_manager={", p0)
    sec = text[p0:p1]
    hdr = list(re.finditer(r"\n\d+=\{\n\ttype=(\w+)\n\tworkforce=(\d+)\n\tdependents=(\d+)\n\tlocation=(\d+)", sec))
    out = {}
    for i, m in enumerate(hdr):
        cid = state_cid.get(m.group(4))
        if cid not in want:
            continue
        end = hdr[i + 1].start() if i + 1 < len(hdr) else len(sec)
        body = sec[m.end():end]
        wf, n = int(m.group(2)), int(m.group(2)) + int(m.group(3))
        d = out.setdefault(cid, {"sol": {}, "pop": 0, "lit": 0, "peasant_wf": 0, "peasant_q": 0.0,
                                 "peasant_wf_below": 0, "soldiers_wf": 0, "soldiers_unemployed": 0})
        q = re.search(r"\n\tprevious_quality_of_life=(-?[\d.]+)", body)
        band = str(min(max(int(float(q.group(1)) // 5) * 5, 0), 60)) if q else "?"
        d["sol"][band] = d["sol"].get(band, 0) + n
        d["pop"] += n
        lit = re.search(r"\n\tnum_literate=(\d+)", body)
        d["lit"] += int(lit.group(1)) if lit else 0
        if m.group(1) == "soldiers":
            d["soldiers_wf"] += wf
            if "\n\tworkplace=" not in body:   # a soldier pop with no job at all; a partly employed pop is not counted
                d["soldiers_unemployed"] += wf
        if m.group(1) == "peasants":
            qm = re.search(r"\n\tqualifications=\{ \d+ ([^}]*)\}", body)
            ql = 0.0
            if qm:
                v = re.search(r"(?<![\d.])%d=(-?[\d.]+)" % LABORERS, qm.group(1))
                ql = float(v.group(1)) if v else 0.0
            d["peasant_wf"] += wf
            d["peasant_q"] += ql
            d["peasant_wf_below"] += wf if ql < wf else 0
    return out


def _laws_pass(text: str, groups: dict) -> dict:
    """{cid: {"cmd": bool, "econ": the active economic-system law}}."""
    out = {}
    for _, b in db_entries(top_section(text, "laws")):
        if field(b, "active") != "yes":
            continue
        cid, law = field(b, "country"), field(b, "law") or ""
        if cid is None:
            continue
        g = out.setdefault(cid, {"cmd": False, "econ": None})
        if law == "law_command_economy":
            g["cmd"] = True
        if "economic_system" in groups.get(law, ""):
            g["econ"] = law
    return out


def _country_pass(text: str) -> dict:
    """Per country id: pool inflow (sum of budget.investment, weekly) and spend (-weekly_investment_pool_change_
    from_construction), primary culture ids, cwp_demog_/mobility script variables."""
    out = {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        if not field(b, "definition"):
            continue
        bud = sub_block(b, "budget")
        inv = sub_block(bud, "investment")
        cul = re.search(r"\n\tcultures=\{([^}]*)\}", b)
        out[cid] = {
            "pool_inflow": sum(float(v) for v in re.findall(r"=(-?[\d.]+)", inv)),
            "pool_spend": -fnum(bud, "weekly_investment_pool_change_from_construction", 2),
            "primary": cul.group(1).split() if cul else [],
            "vars": {k: signed_identity(v) for k, v in re.findall(
                r"flag=(cwp_(?:demog|mobil|peasant|pop)\w*)\s*data=\{\s*type=value\s*identity=(-?\d+)", sub_block(b, "variables"))},
        }
    return out


def extract_sample(path: str, mod_root: str, full: bool, pm_tags=FOCUS) -> dict:
    text = read_text(path)
    ex = extract(path, pm_tags=pm_tags if full else (), text=text, light=not full)
    cname = _culture_names(text)
    st = _states_pass(text, cname)
    cp = _country_pass(text)
    laws = _laws_pass(text, law_groups(mod_root))
    state_cid = {sid: s["cid"] for sid, s in st.items()}
    # famine: one entry per state, deaths so far in that famine (cumulative per famine, entries vanish when it ends)
    famine = {}
    for _, b in db_entries(top_section(text, "famine_manager")):
        cid = state_cid.get(field(b, "state", default=""))
        if cid is not None:
            famine.setdefault(cid, []).append([field(b, "state"), field(b, "start_date"), fnum(b, "num_deaths")])
    per_c = {}
    for s in st.values():
        a = per_c.setdefault(s["cid"], {"arable": 0.0, "imm": 0.0, "emi": 0.0, "cult": {}})
        a["arable"] += s["arable"]
        a["imm"] += s["imm"]
        a["emi"] += s["emi"]
        for k, v in s["cult"].items():
            a["cult"][k] = a["cult"].get(k, 0) + v
    extra = {}
    if full:
        bp = _building_pass(text, state_cid)
        gl = _gov_levels(text, bp["bstate"], state_cid)
        want = {c["cid"] for c in ex["countries"].values() if c["tag"] in set(FOCUS)}
        extra = {"peasant": bp["peasant"], "soldier": bp["soldier"], "gov": gl, "pops": _pops_pass(text, state_cid, want)}
    lad = ladders(mod_root) if full else None
    out = {}
    keep = ("tag", "cid", "population", "gdp", "sol", "literacy", "subsistence_share", "unemployed", "subsisting",
            "salaried", "radicals", "loyalists", "in_default", "investment_pool", "money", "debt", "credit",
            "bureaucracy_produced", "bureaucracy_used", "authority", "institutions", "institution_sum",
            "famine_deaths", "government", "rank", "weekly_income", "weekly_expenses")
    for key, c in ex["countries"].items():
        cid = c["cid"]
        r = {k: c.get(k) for k in keep}
        r["pop_workforce"] = (c.get("subsisting", 0.0) + c.get("salaried", 0.0) + c.get("unemployed", 0.0))
        r.update({k: v for k, v in cp.get(cid, {}).items()})
        pc = per_c.get(cid, {})
        r["arable"], r["mig_in"], r["mig_out"] = pc.get("arable", 0.0), pc.get("imm", 0.0), pc.get("emi", 0.0)
        r["cmd"], r["econ_law"] = laws.get(cid, {}).get("cmd", False), laws.get(cid, {}).get("econ")
        r["famine"] = famine.get(cid, [])
        if c["tag"] in set(FOCUS):
            r["culture_pop"] = {cname.get(k, k): v for k, v in pc.get("cult", {}).items()}
            r["primary"] = [cname.get(k, k) for k in r["primary"]]
        else:
            r.pop("primary", None)
        if full:
            b = c.get("buildings", {})
            r["sector"] = sector_stats(b, mod_root)
            r["urban_levels"] = b.get("building_urban_center", {}).get("levels", 0.0)
            r["admin_jobs"] = b.get("building_government_administration", {}).get("jobs", 0.0)
            r["gov_levels"] = extra["gov"]["gov"].get(cid, 0.0)
            r["owned_levels"] = extra["gov"]["total"].get(cid, 0.0)
            r["peasant_transfers"] = extra["peasant"].get(cid, {})
            r["soldier_transfers"] = extra["soldier"].get(cid, {})
            if cid in extra["pops"]:
                r["soldiers_wf"] = extra["pops"][cid]["soldiers_wf"]
                r["soldiers_unemployed"] = extra["pops"][cid]["soldiers_unemployed"]
            if c.get("production_methods"):
                r["auto"] = automation_stats(c["production_methods"], lad)
            if cid in extra["pops"]:
                r["pops"] = extra["pops"][cid]
        out[key] = r
    mk = {k: v for k, v in ex["market"].items() if k in ("unstaffed", "buildings_with_inputs")}
    return {"save": Path(path).name, "date": ex["date"], "full": full, "schema": SCHEMA, "countries": out, "market": mk}


def scan_markers(path: str, cname_cache: dict | None = None) -> list:
    """Mass-migration markers of one save: [(state id, region, owner tag, culture, origin tag, state pop,
    culture pop in the state)]. A marker is a (culture, origin country) pair on the target state; the save
    stores no episode size, so the culture's population in the state is the size proxy."""
    text = read_text(path)
    date = re.search(r"^date=([\d.]+)", text, re.M).group(1)
    tag = {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        d = field(b, "definition")
        if d:
            tag[cid] = d
    cname = _culture_names(text)
    st = _states_pass(text, cname)
    return {"date": date, "markers": [
        [sid, s["region"], tag.get(s["cid"]), s["mm"][0], tag.get(s["mm"][1]), s["pop"],
         s["cult"].get(next((k for k, v in cname.items() if v == s["mm"][0]), None), 0)]
        for sid, s in st.items() if s["mm"]]}


# ----------------------------------------------------------------------------------------------------------------
# runs: pick saves, extract with a cache
# ----------------------------------------------------------------------------------------------------------------

def _date(name: str):
    try:
        y, m, d = (int(x) for x in name.split(".v3")[0].split("."))
        return y, m, d
    except ValueError:
        return None


def _days(d):
    return d[0] * 365.25 + (d[1] - 1) * 30.4 + d[2]


def pick_saves(saves_dir: Path, years) -> dict:
    """{label year: save path}: the save nearest 1 January of that year (within MAX_GAP_DAYS), one year per save."""
    saves = [(d, p) for p in saves_dir.glob("*.v3*") if (d := _date(p.name))]
    out, used = {}, set()
    for y in sorted(years):
        best = min(saves, key=lambda dp: abs(_days(dp[0]) - _days((y, 1, 1))), default=None)
        gap = FIRST_YEAR_GAP_DAYS if y == 1946 else MAX_GAP_DAYS
        if best and abs(_days(best[0]) - _days((y, 1, 1))) <= gap and best[1] not in used:
            out[y] = best[1]
            used.add(best[1])
    return out


def saves_dir(run: Path) -> Path:
    return run / "saves" if (run / "saves").is_dir() else run


def _work(args):
    kind, path, mod_root, full, dest = args
    try:
        d = extract_sample(path, mod_root, full) if kind == "sample" else scan_markers(path)
    except Exception as e:  # keep going: one bad save must not lose the batch
        print(f"  {Path(path).name}: FAILED {type(e).__name__}: {e}", file=sys.stderr)
        return dest, None
    Path(dest).write_text(json.dumps(d, separators=(",", ":")))
    return dest, d


def load_run(run: Path, cache: Path, mod_root: str, years, full_years, jobs: int = 2, markers: bool = True, log=print):
    """-> {"name", "samples": {year: sample}, "markers": [(date, marker list)]}. Reads saves only for what is not cached."""
    sd = saves_dir(run)
    cache.mkdir(parents=True, exist_ok=True)
    picks = pick_saves(sd, years)
    todo, samples = [], {}
    for y, p in picks.items():
        want_full = y in full_years
        f = cache / f"{p.name.split('.v3')[0]}.sample.json"
        if f.exists():
            d = json.loads(f.read_text())
            if (d["full"] and d.get("schema") == SCHEMA) or (not want_full and d.get("schema", 1) >= 1):
                samples[y] = d
                continue
        todo.append(("sample", str(p), mod_root, want_full, str(f)))
    mk_files = {}
    if markers:
        for p in sorted((p for p in sd.glob("*.v3*") if _date(p.name)), key=lambda p: _date(p.name)):
            f = cache / f"{p.name.split('.v3')[0]}.markers.json"
            mk_files[p.name] = f
            if not f.exists():
                todo.append(("markers", str(p), mod_root, False, str(f)))
    log(f"{run.name}: {len(picks)} samples, {len(todo)} saves to read")
    if todo:
        if jobs > 1:
            import multiprocessing as mp
            with mp.get_context("spawn").Pool(jobs, maxtasksperchild=1) as pool:
                for dest, d in pool.imap_unordered(_work, todo):
                    log(f"  {Path(dest).name} {'ok' if d else 'FAILED'}")
        else:
            for t in todo:
                dest, d = _work(t)
                log(f"  {Path(dest).name} {'ok' if d else 'FAILED'}")
        for y, p in picks.items():
            f = cache / f"{p.name.split('.v3')[0]}.sample.json"
            if y not in samples and f.exists():
                samples[y] = json.loads(f.read_text())
    mks = [json.loads(f.read_text()) for f in mk_files.values() if f.exists()]
    mks.sort(key=lambda d: _days(tuple(int(x) for x in d["date"].split("."))))
    return {"name": run.name, "samples": dict(sorted(samples.items())), "markers": mks}


def main(a) -> int:
    """`longterm` subcommand: extract (cached), report medians over the runs against the control."""
    import time
    from . import longterm_report as R
    from .sectors import MOD_ROOT
    mod_root = str(Path(a.mod_root).expanduser().resolve()) if a.mod_root else MOD_ROOT
    y0, y1 = (int(x) for x in (a.years or "1946-1991").split("-"))
    years = list(range(y0, y1 + 1))
    full_years = {int(x) for x in a.full_years.split(",")} if a.full_years else set(DEFAULT_FULL_YEARS)
    out = Path(a.out).expanduser() if a.out else Path.home() / "forge/econ-runs" / f"longterm-{time.strftime('%Y%m%d-%H%M')}"
    out.mkdir(parents=True, exist_ok=True)
    cache = {}

    def load(d):
        run = Path(d).expanduser().resolve()
        key = run.name
        if key not in cache:
            cache[key] = load_run(run, out / "cache" / key, mod_root, years, full_years, a.jobs, not a.no_markers)
        return cache[key]
    runs = [load(d) for d in a.run]
    controls = [load(d) for d in (a.control or [])] or runs
    text, rows = R.build_report(runs, controls, {"mod_root_label": Path(mod_root).name if a.mod_root else "the mod this tool sits in"})
    (out / "REPORT-longterm.md").write_text(text)
    (out / "longterm.json").write_text(json.dumps(rows, indent=1, default=str))
    print(out / "REPORT-longterm.md")
    return 0
