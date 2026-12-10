"""Read the economy out of a Victoria 3 debug-mode (plain-text) save.

Only the stdlib is used. A save is 80-300 MB of tab-indented Clausewitz text; instead of a full
parse we cut out the few top-level sections we need and read fields with regexes, which keeps one
save to a few seconds.

Per country (every country that owns a state):
    tag, rank, population, gdp, gdp_per_capita, sol (average standard of living), literacy,
    money, debt (budget principal), credit (debt ceiling), in_default, last_bankruptcy,
    weekly_income, weekly_expenses, military_spend (weekly goods + wages of military buildings),
    construction (weekly construction-sector goods), buildings {type: {levels, sales, inputs, wages_paid?}},
    subs (subsistence ceiling metrics, see subsistence.py),
    production_methods {building type: {pm: levels}} (only for the countries named in `pm_tags`
    and the top GDPs, to keep the JSON small; building_steelworks for every country, for the steel-route gate).

Money values are the game's own units (weekly flows, stock values at the save date).
"""
from __future__ import annotations

import re

NUM = r"(-?[\d.]+)"


class SaveError(Exception):
    pass


def read_text(path: str) -> str:
    raw = open(path, "rb").read()
    if path.endswith(".zst"):
        try:
            from compression import zstd  # Python 3.14+
        except ImportError:
            raise SaveError(f"{path}: reading .zst saves needs Python 3.14 (compression.zstd); decompress first")
        raw = zstd.decompress(raw)
    if not raw.startswith(b"SAV"):
        raise SaveError(f"{path}: not a Victoria 3 save")
    text = raw[raw.index(b"\n") + 1:].decode("utf-8", errors="replace")
    if "\x00" in text[:2000]:
        raise SaveError(f"{path}: binary save; launch with -debug_mode so saves are plain text")
    return text


_BR = re.compile(r'[{}"]')


def match_brace(text: str, i: int) -> int:
    """Index just past the `}` matching the `{` at text[i]. Quoted strings are skipped.
    (Indentation in saves is not reliable: some nested blocks start at column 0.)"""
    depth = 0
    pos = i
    while True:
        m = _BR.search(text, pos)
        if not m:
            return len(text)
        c = m.group(0)
        if c == '"':
            pos = text.find('"', m.end()) + 1
            if pos == 0:
                return len(text)
            continue
        depth += 1 if c == "{" else -1
        pos = m.end()
        if depth == 0:
            return pos


def top_section(text: str, name: str) -> str:
    """Body (between the braces) of the top-level block `name={ ... }`."""
    m = re.search(r"^%s=\{" % re.escape(name), text, re.M)
    if not m:
        return ""
    end = match_brace(text, m.end() - 1)
    return text[m.end():end - 1]


def sub_block(body: str, name: str) -> str:
    """Body of the first `name={ ... }` inside body (any depth), or ''."""
    m = re.search(r"(?<![\w.])%s=\{" % re.escape(name), body)
    if not m:
        return ""
    return body[m.end():match_brace(body, m.end() - 1) - 1]


_ENTRY = re.compile(r"(?<![\w.])(\d+)=(\{|none)")


def db_entries(section: str):
    """Yield (id, body) for each `N={ ... }` entry of the section's `database={ }`."""
    db = sub_block(section, "database")
    pos = 0
    while True:
        m = _ENTRY.search(db, pos)
        if not m:
            return
        if m.group(2) == "none":
            pos = m.end()
            continue
        end = match_brace(db, m.end() - 1)
        yield m.group(1), db[m.end():end - 1]
        pos = end


def field(body: str, name: str, tabs: int = 1, default=None):
    m = re.search(r"^\t{%d}%s=\"?([^\s\"{]+)" % (tabs, re.escape(name)), body, re.M)
    return m.group(1) if m else default


def signed_identity(v: str) -> float:
    """A script variable's fixed-point value in the save: written as unsigned 64-bit (negatives as 2^64 - x)."""
    i = int(v)
    return (i - (1 << 64) if i >= 1 << 63 else i) / 100000


def fnum(body: str, name: str, tabs: int = 1, default=0.0) -> float:
    v = field(body, name, tabs)
    try:
        return float(v) if v is not None else default
    except ValueError:
        return default


def channel_last(body: str, name: str):
    """Latest sample of a `name={ sample_rate ... channels={ 0={ index=N values={...} } } }` series."""
    m = re.search(r"^\t%s=\{.*?index=(\d+)\s*values=\{([^}]*)\}" % re.escape(name), body, re.M | re.S)
    if not m:
        return None
    vals = m.group(2).split()
    if not vals:
        return None
    idx = int(m.group(1))
    return float(vals[(idx - 1) % len(vals)])


def sub_values(block: str, name: str) -> dict:
    """{building: value} from `name={ values={ building_x=1.0 ... } }` inside a budget block."""
    m = re.search(r"\b%s=\{\s*values=\{(.*?)\}" % re.escape(name), block, re.S)
    if not m:
        return {}
    return {k: float(v) for k, v in re.findall(r"(\w+)=" + NUM, m.group(1))}


def goods_base() -> dict:
    from .sectors import goods_list
    return {i: c for i, (_, c) in enumerate(goods_list())}


# weekly_income slots that are taxes: 1 income tax, 2 poll tax, 3 an unidentified pop-paid tax (pop
# weekly_budget[12]), 4 dividends tax (1, 2, 4 match the per-state state_building_budget.incomes exactly;
# decree-numbers audit, 2026-12). Slots 0, 5 and 6 are unidentified and kept out of tax_take, reported as
# unidentified_income: slot 5 is large for overlord and colonial powers (GBR 41%, POR 34%, RUS 22%, FRA 20%
# of the old tax_take in 1960), probably subject or treaty payments.
# Slot 7 is NOT a tax: it is the investment-pool transfer that funds private construction (it matched
# the pool outflow in 60 of 60 countries; economy audit 2026-12-03, investment-ai.md M2, M3), so it is
# reported on its own as investment_pool_transfer. 8 (minting), 9 (tariffs) and 10 (government share
# dividends) are left out too. Slot meanings other than 1, 2, 3, 4, 7 are inferred, not documented.
TAX_SLOTS = (1, 2, 3, 4)
UNIDENTIFIED_SLOTS = (0, 5, 6)
INVESTMENT_POOL_SLOT = 7


def extract_capacity(text: str, countries: dict) -> None:
    """State-capacity fields per country (institutions-as-state-capacity thread, 2026-11-19):
    institutions {key: level} and institution_sum, authority (total) and authority_free,
    bureaucracy_produced / bureaucracy_used (weekly), tax_take (weekly taxes), tax_waste (tax lost
    over tax capacity, weekly) and tax_waste_share. Tax capacity itself isn't in the save; the
    waste share is its observable: a state taxing past its capacity loses the excess."""
    for _, b in db_entries(top_section(text, "institutions")):
        cid, key = field(b, "country"), field(b, "institution")
        if cid in countries and key:
            lv = fnum(b, "investment")
            c = countries[cid]
            c.setdefault("institutions", {})[key.replace("institution_", "")] = lv
            c["institution_sum"] = c.get("institution_sum", 0.0) + lv
    # The AI's spending_variables carry authority and bureaucracy. The country id there is the plain
    # country_manager id. Ids at or above 16777216 are real countries (dynamic and split-off ones,
    # e.g. PAK or LAO), so the id must never be masked: `& 0xFFFFFF` turned 16777526 into 310 and
    # attached that country's authority to the wrong one (or dropped it).
    ai = top_section(text, "ai")
    for m in re.finditer(r"spending_variables=\{", ai):
        sv = ai[m.end():match_brace(ai, m.end() - 1) - 1]
        cid = field(sv, "country", 2)
        if cid is None:
            continue
        cid = str(int(cid))
        if cid not in countries:
            continue
        c = countries[cid]
        c["authority"] = fnum(sv, "authority", 2)
        c["authority_free"] = fnum(sv, "authority_balance", 2)
        c["authority_balance"] = c["authority_free"]
        c["bureaucracy_produced"] = fnum(sv, "bureaucracy_income", 2)
        c["bureaucracy_used"] = fnum(sv, "bureaucracy_expenses", 2)
        c["population_incorporated_share"] = (fnum(sv, "population_incorporated", 2) / fnum(sv, "population_total", 2)
                                              if fnum(sv, "population_total", 2) else None)


def _tax_fields(budget: str) -> dict:
    wi = re.search(r"weekly_income=\{([^}]*)\}", budget)
    vals = [float(x.split("=")[-1]) for x in wi.group(1).split()] if wi else []
    take = sum(v for i, v in enumerate(vals) if i in TAX_SLOTS)
    unid = sum(v for i, v in enumerate(vals) if i in UNIDENTIFIED_SLOTS)
    pool = vals[INVESTMENT_POOL_SLOT] if len(vals) > INVESTMENT_POOL_SLOT else 0.0
    waste = fnum(budget, "building_tax_waste", 2)
    return {"tax_take": take, "investment_pool_transfer": pool, "unidentified_income": unid, "tax_waste": waste,
            "tax_waste_share": waste / (take + waste) if take + waste > 0 else None}


def extract(path: str, pm_tags=(), pm_top: int = 15, text: str | None = None, light: bool = False) -> dict:
    """`text` lets a caller that already read the save (longterm.py) skip a second read. `light` skips the
    building pass, the subsistence-ceiling metrics and the geopolitics block (about 8x faster; per-country buildings and `subs` are
    empty), for annual population-style series."""
    if text is None:
        text = read_text(path)
    date = re.search(r"^date=([\d.]+)", text, re.M).group(1)

    countries, tag_of, country_market, rebels = {}, {}, {}, set()
    for cid, body in db_entries(top_section(text, "country_manager")):
        tag = field(body, "definition")
        if not tag:
            continue
        tag_of[cid] = tag
        if re.search(r"^\tcivil_war=yes", body, re.M):
            rebels.add(cid)
        country_market[cid] = field(body, "market")  # field name not confirmed in a 1.15.3 save (subsistence.py)
        pop = sum(fnum(body, k, 2) for k in ("population_lower_strata", "population_middle_strata",
                                             "population_upper_strata"))
        budget = sub_block(body, "budget")
        wi = re.search(r"weekly_income=\{([^}]*)\}", budget)
        we = re.search(r"weekly_expenses=\{([^}]*)\}", budget)
        cbb = budget[budget.find("country_building_budget"):]
        mil = sum(sum(sub_values(cbb, k).values()) for k in ("military_goods", "military_wages"))
        cons = sum(sub_values(cbb, "construction_goods").values())
        gdp = channel_last(body, "gdp") or 0.0
        countries[cid] = {
            "tag": tag,
            "cid": cid,
            "population": pop,
            "gdp": gdp,
            "gdp_per_capita": gdp / pop if pop else None,
            "sol": channel_last(body, "avgsoltrend"),
            "literacy": channel_last(body, "literacy"),
            "money": fnum(budget, "money", 2),
            "debt": fnum(budget, "principal", 2),
            "credit": fnum(budget, "credit", 2),
            "investment_pool": fnum(budget, "investment_pool", 2),
            "in_default": field(body, "in_default") is not None,
            "last_bankruptcy": field(body, "last_bankruptcy_date"),
            "weekly_income": sum(float(x.split("=")[-1]) for x in wi.group(1).split()) if wi else 0.0,
            "weekly_expenses": sum(float(x.split("=")[-1]) for x in we.group(1).split()) if we else 0.0,
            "military_spend": mil,
            "construction": cons,
            "government": field(body, "government"),
            # Recorder variables from a probe on_action (cwp_stat_sol, cwp_stat_exp_sol, ...), if the build has one.
            "stat_vars": {k: signed_identity(v) for k, v in re.findall(
                r"flag=(cwp_stat_\w+)\s*data=\{\s*type=value\s*identity=(-?\d+)", sub_block(body, "variables"))},
            "buildings": {},
            **_tax_fields(budget),
        }

    extract_capacity(text, countries)
    if not light:  # longterm's light samples skip planner construction too (construction.py)
        from .construction import extract_construction  # planner (government queue) construction, construction.py
        extract_construction(text, countries)

    for entry in re.findall(r"\{([^{}]*)\}", top_section(text, "country_rankings")):
        rk, cid = re.search(r"\brank=(\w+)", entry), re.search(r"\bcountry=(\d+)", entry)
        if rk and cid and cid.group(1) in countries:
            countries[cid.group(1)]["rank"] = rk.group(1)

    state_owner = {}
    over_infra = states_n = 0
    for sid, body in db_entries(top_section(text, "states")):
        c = field(body, "country")
        inf, use = field(body, "infrastructure"), field(body, "infrastructure_usage")
        if inf is not None and use is not None:
            states_n += 1
            over_infra += float(use) > float(inf)
        if c:
            state_owner[sid] = c
            # Population from the states: the country-level pop_statistics can lag badly (India read
            # 126M against 315M in its states in a 1950 save), so the states are the reliable count.
            ps = sub_block(body, "pop_statistics")
            if c in countries:
                countries[c]["_state_pop"] = countries[c].get("_state_pop", 0.0) + sum(
                    fnum(ps, k, 2) for k in ("population_lower_strata", "population_middle_strata", "population_upper_strata"))
                for k, name in (("population_radicals", "radicals"), ("population_loyalists", "loyalists"),
                                ("population_unemployed_workforce", "unemployed"),
                                ("population_subsisting_workforce", "subsisting"),
                                ("population_salaried_workforce", "salaried")):
                    countries[c][name] = countries[c].get(name, 0.0) + fnum(ps, k, 2)

    # Famines in progress: deaths so far per country (the famine manager keeps one entry per state).
    for _, b in db_entries(top_section(text, "famine_manager")):
        cid = state_owner.get(field(b, "state", default=""))
        if cid in countries:
            c = countries[cid]
            c["famine_deaths"] = c.get("famine_deaths", 0.0) + fnum(b, "num_deaths")
            c["famine_states"] = c.get("famine_states", 0) + 1

    for c in countries.values():
        # Share of the workforce that subsists (works in subsistence buildings, paid no wage).
        wf = c.get("unemployed", 0.0) + c.get("subsisting", 0.0) + c.get("salaried", 0.0)
        c["subsistence_share"] = c.get("subsisting", 0.0) / wf if wf > 0 else None
        sp = c.pop("_state_pop", 0.0)
        if sp > 0:
            c["population"] = sp
            c["gdp_per_capita"] = c["gdp"] / sp

    owned = set(state_owner.values())
    countries = {cid: c for cid, c in countries.items() if cid in owned}
    by_gdp = sorted(countries, key=lambda k: -countries[k]["gdp"])
    want_pm = {cid for cid in by_gdp[:pm_top]} | {cid for cid, c in countries.items() if c["tag"] in set(pm_tags)}

    # World market proxies: a good's price from every single-output building (sales / quantity, weighted
    # by quantity), and how many buildings are short of inputs. The save stores no price per good.
    price_num, price_qty = {}, {}
    shortage_n = shortage_total = 0
    shortage_vals, real_vals = [], []
    by_type = {}
    unstaffed_n = 0
    for _, body in (() if light else db_entries(top_section(text, "building_manager"))):
        btype = field(body, "building")
        sh_v = field(body, "input_goods_shortage")
        if sh_v is not None:  # the field is only written for buildings that buy inputs
            shortage_total += 1
            x = float(sh_v)
            lv = fnum(body, "levels")
            staffed = lv > 0 and fnum(body, "staffing") / lv > 0.5
            # 0.05 is a floor (the building buys 100-120% of its inputs); 0.75 means unstaffed
            # (economy thread, 2026-11-18). Real shortage: in between, at a staffed building.
            if x >= 0.75:
                unstaffed_n += 1
            elif x > 0.05 and staffed:
                real_vals.append(x)
                # Which inputs: the save keeps no shortage per good, only the building's input
                # demand by good, so record what short buildings of each type buy (and how short).
                bt = by_type.setdefault(btype, {"n": 0, "short": [], "inputs": {}})
                bt["n"] += 1
                bt["short"].append(x)
                for g, v in re.findall(r"(\d+)=\{\s*value=([\d.]+)", sub_block(body, "input_goods")):
                    bt["inputs"][g] = bt["inputs"].get(g, 0.0) + float(v)
            shortage_vals.append(x)
            if float(sh_v) > 0.05:
                shortage_n += 1
        og = sub_block(body, "output_goods")
        outs = re.findall(r"(\d+)=\{\s*value=([\d.]+)", og)
        sales = fnum(body, "goods_sales")
        if len(outs) == 1 and sales > 0 and float(outs[0][1]) > 0:
            g, q = outs[0][0], float(outs[0][1])
            price_num[g] = price_num.get(g, 0.0) + sales
            price_qty[g] = price_qty.get(g, 0.0) + q
        cid = state_owner.get(field(body, "state", default=""))
        if not btype or cid not in countries:
            continue
        lv = fnum(body, "levels")
        b = countries[cid]["buildings"].setdefault(btype, {"levels": 0.0, "sales": 0.0, "inputs": 0.0,
                                                           "wages": 0.0, "profit": 0.0, "count": 0})
        b["levels"] += lv
        b["count"] += 1
        # labour density (tools/econ_bench/labour.py): employed workers, staff-weighted wage rate (salary_rate /
        # 10,000 = a laborer's weekly wage), and the levels running a labor-intensive methods PM
        staff = fnum(body, "previous_staffing")
        b["jobs"] = b.get("jobs", 0.0) + staff
        b["salary_staff"] = b.get("salary_staff", 0.0) + fnum(body, "salary_rate") * staff
        if "pm_labour_intensive_methods_" in body:
            pml = re.search(r"^\tproduction_methods=\{([^}]*)\}", body, re.M)
            if pml and "pm_labour_intensive_methods_" in pml.group(1):
                b["labour_addon_levels"] = b.get("labour_addon_levels", 0.0) + lv
        b["sales"] += fnum(body, "goods_sales")
        b["inputs"] += fnum(body, "goods_cost")
        b["profit"] += fnum(body, "profit_after_reserves")
        # PPP-style value added: output minus inputs, both at base prices (common/goods cost), for
        # producing buildings. Market prices make cheap subsistence food read low against Maddison.
        if outs or og.strip():
            base = goods_base()
            ob = sum(float(q) * (base.get(int(g)) or 0) for g, q in re.findall(r"(\d+)=\{\s*value=([\d.]+)", og))
            ib = sum(float(q) * (base.get(int(g)) or 0) for g, q in
                     re.findall(r"(\d+)=\{\s*value=([\d.]+)", sub_block(body, "input_goods")))
            if ob > 0:
                b["out_base"] = b.get("out_base", 0.0) + ob
                b["in_base"] = b.get("in_base", 0.0) + ib
        # steelworks PMs for every country: the steel-route gate (steel_route.py) needs the world arc share
        if cid in want_pm or btype == "building_steelworks":
            pms = re.search(r"^\tproduction_methods=\{([^}]*)\}", body, re.M)
            if pms:
                d = countries[cid].setdefault("production_methods", {}).setdefault(btype, {})
                for pm in pms.group(1).replace('"', "").split():
                    d[pm] = d.get(pm, 0) + lv

    # Subsistence ceiling metrics (P1-1): subsistence/farm shares, wage ladder, controller variables.
    from .subsistence import extract_subsistence
    subs_notes = {} if light else extract_subsistence(text, countries, state_owner, country_market)

    out = {}
    for cid, c in countries.items():
        tag = c["tag"]
        # Two live countries with one tag are the two sides of a civil war (seen: India 1950). Keep
        # both: the main country (no civil_war=yes) under the tag, the rebels as "TAG~<id>"; entity views add
        # them up. Without a civil_war flag on either, the bigger one is taken as the main country.
        c["civil_war"] = cid in rebels
        if tag in out:
            prev = out[tag]
            if prev.get("civil_war") != c["civil_war"]:
                main, other = (c, prev) if prev["civil_war"] else (prev, c)
            else:
                other, main = sorted((prev, c), key=lambda x: x["gdp"])
            out[tag] = main
            out[f"{tag}~{cid if other is c else 'x'}"] = other
            continue
        out[tag] = c
    from .sectors import goods_list
    names = goods_list()
    sv = sorted(shortage_vals)
    market = {"shortage_buildings": shortage_n, "buildings_with_inputs": shortage_total,
              "shortage_median": sv[len(sv) // 2] if sv else None,
              "shortage_over_half": sum(1 for x in sv if x > 0.5),
              "real_shortage": len(real_vals),
              "real_shortage_median": sorted(real_vals)[len(real_vals) // 2] if real_vals else None,
              "unstaffed": unstaffed_n,
              "short_at_half": sum(1 for x in real_vals if abs(x - 0.5) < 1e-6),
              "states_over_infrastructure": over_infra, "states": states_n, **subs_notes,
              "short_by_type": {
                  bt: {"n": v["n"], "median_shortage": sorted(v["short"])[len(v["short"]) // 2],
                       "inputs": {(names[int(g)][0] if int(g) < len(names) else g): round(q, 2)
                                  for g, q in sorted(v["inputs"].items(), key=lambda kv: -kv[1])}}
                  for bt, v in sorted(by_type.items(), key=lambda kv: -kv[1]["n"])[:25]},
              "prices": {(names[int(g)][0] if int(g) < len(names) else g):
                         {"price": price_num[g] / price_qty[g],
                          "base": names[int(g)][1] if int(g) < len(names) else None}
                         for g in price_num}}
    from .geo import extract_geo
    return {"save": path.rsplit("/", 1)[-1], "date": date, "year": int(date.split(".")[0]), "countries": out, "market": market,
            "geo": {} if light else extract_geo(text, tag_of, owned)}
