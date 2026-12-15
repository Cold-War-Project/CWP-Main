"""Funding metrics: the `deposits` good between urban centers and banks (docs/agents/areas/deposits.md).

  python3 -m tools.econ_bench funding <out dir | save.v3> [--markets 20]

`deposits` is bank funding: made only by building_urban_center, bought only by building_banks, not traded, and its
price floats. Called by save.extract, which stores the result as the sample's "funding" block:

    funding = {
        "deposits_base": the good's base price (common/goods),
        "market_source": where market membership came from ("state field", "country field", or "none": one market
            a country), "market_owner_source": the save section the market owners came from, or None (the label is
            then the tag of the market's largest member by GDP),
        "pops_read": True when the pops pass found workers of urban centers or banks,
        "markets": {label: market block}, "world": world block, "gates": [gate rows], "notes": [text],
    }

Market block (the world block has the same keys, summed):
    "market": the save's market id, "tags": member countries, "gdp": their GDP,
    "uc" / "banks": {"levels", "buildings", "employed" (pops whose workplace is the building), "capacity" (levels x
        the active methods' building_employment_*_add), "staffing" (employed / capacity; the save's own staffing
        field over levels when pops or methods are missing), "staffing_save" (the save's field over levels),
        "buildings_understaffed" (buildings under UC_STAFFING_MIN)},
    uc also: "deposits_out" (weekly), "nominal_out" (levels x the active methods' deposits amount),
        "output_over_nominal", "transport_out",
    banks also: "deposits_in" (weekly), "profit", "profit_per_level", "loss_levels", "loss_share" (share of bank
        levels in buildings with profit_after_reserves <= 0),
    "supply_demand": uc deposits_out / banks deposits_in,
    "price_ratio": implied deposits price / base: goods_sales / deposits output over the urban centers whose only
        goods output is deposits (no transportation), "price_quantity": the output that reading rests on,
    "band": floor / cheap / normal / dear / very dear / cap (BANDS), "no supply" for a market with a bank and no
        urban-center output, None without a reading,
    "deposits_out_other", "deposits_in_other": deposits made or bought by any other building type (0 by design),
    "transport": {"urban_center", "other", "urban_center_share"}: weekly transportation output.
World block also:
    "building_sales": goods_sales of every building, "fixed_price": {"share", "share_ex_gold", "by_good"}: output
        of fixed-price goods (common/goods `fixed_price = yes`) x base price over building_sales,
    "transport_by_type": {building type: weekly transportation output},
    "uc_pop_types": {pop type: workers employed in urban centers} (clergymen and clerks are the ones to watch),
    "bank_profit_per_level_median_market": median over the markets with a bank.

The save stores no market price and no order book (reports/deposits-bank-funding/save-counts.md), so the price is
implied from sales and quantities. Every metric a save cannot give is None; nothing here raises on a missing field.

Gates (GATES; judged at each run's first sample by parsed date; `funding` exits 1 when one fails):
  - world supply / demand inside 0.9-1.1;
  - every one of the 20 largest markets by GDP that has a bank reads a price inside 0.75-1.25;
  - no market with a bank at the floor or the cap (or with no supply at all);
  - urban-center staffing >= 0.9;
  - bank levels at a loss < 15%;
  - fixed-price goods other than gold < 1% of building sales.
"""
from __future__ import annotations

import collections
import glob
import os
import re
import statistics
from functools import lru_cache
from pathlib import Path

from .save import db_entries, field, sub_block, top_section

MOD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

DEPOSITS, TRANSPORT, GOLD = "deposits", "transportation", "gold"
UC, BANK = "building_urban_center", "building_banks"

# Price over base. The engine clamps a price to base x (1 +- 0.75).
FLOOR_MAX, CHEAP_MAX, DEAR_MIN, VERY_DEAR_MIN, CAP_MIN = 0.26, 0.75, 1.25, 1.5, 1.74
BANDS = ("floor", "cheap", "normal", "dear", "very dear", "cap")
CLAMPED = ("floor", "cap", "no supply")

SUPPLY_DEMAND = (0.9, 1.1)
PRICE_OK = (0.75, 1.25)
TOP_MARKETS = 20
UC_STAFFING_MIN = 0.9
BANK_LOSS_MAX = 0.15
FIXED_EX_GOLD_MAX = 0.01

# (key, title, low, high, strict): ok when low <= value <= high (value < high when strict); None = open side.
GATES = (
    ("funding_supply_demand", "Deposits supply / demand, world", SUPPLY_DEMAND[0], SUPPLY_DEMAND[1], False),
    ("funding_top20_out_of_band", f"Top-{TOP_MARKETS} markets with a bank, deposits price outside "
                                  f"{PRICE_OK[0]}-{PRICE_OK[1]}", None, 0, False),
    ("funding_markets_clamped", "Markets with a bank, deposits price at the floor or the cap", None, 0, False),
    ("funding_uc_staffing", "Urban-center staffing, world", UC_STAFFING_MIN, None, False),
    ("funding_bank_loss_share", "Bank levels at a loss", None, BANK_LOSS_MAX, True),
    ("funding_fixed_price_ex_gold_share", "Fixed-price goods other than gold, share of building sales",
     None, FIXED_EX_GOLD_MAX, True),
)

_GV = re.compile(r"(\d+)=\{\s*value=(-?[\d.]+)")
_PMS = re.compile(r"^\tproduction_methods=\{([^}]*)\}", re.M)


def band(ratio):
    """The band of a price / base ratio, or None."""
    if ratio is None:
        return None
    if ratio <= FLOOR_MAX:
        return "floor"
    if ratio >= CAP_MIN:
        return "cap"
    if ratio >= VERY_DEAR_MIN:
        return "very dear"
    if ratio >= DEAR_MIN:
        return "dear"
    if ratio <= CHEAP_MAX:
        return "cheap"
    return "normal"


def _read(path: str) -> str:
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return re.sub(r"#[^\n]*", "", fh.read().replace("\r", ""))


@lru_cache(maxsize=None)
def pm_table(mod_root: str = MOD_ROOT) -> dict:
    """{production method: {"jobs": employees a level, "out": {good: amount}, "in": {good: amount}}} from the tree."""
    out = {}
    for f in sorted(glob.glob(os.path.join(mod_root, "common/production_methods/*.txt"))):
        for m in re.finditer(r"^(pm_\w+)\s*=\s*\{(.*?)^\}", _read(f), re.M | re.S):
            b = m.group(2)
            out[m.group(1)] = {
                "jobs": sum(float(v) for v in re.findall(r"building_employment_\w+_add\s*=\s*(-?[\d.]+)", b)),
                "out": {g: float(v) for g, v in re.findall(r"goods_output_(\w+)_add\s*=\s*(-?[\d.]+)", b)},
                "in": {g: float(v) for g, v in re.findall(r"goods_input_(\w+)_add\s*=\s*(-?[\d.]+)", b)},
            }
    return out


@lru_cache(maxsize=None)
def goods_table(mod_root: str = MOD_ROOT) -> tuple:
    """({good: (save id, base price)}, set of fixed-price goods); ids are the definition order, as sectors.goods_list."""
    ids, fixed, i = {}, set(), 0
    for f in sorted(glob.glob(os.path.join(mod_root, "common/goods/*.txt"))):
        for m in re.finditer(r"^(\w+)\s*=\s*\{(.*?)^\}", _read(f), re.M | re.S):
            c = re.search(r"\bcost\s*=\s*([\d.]+)", m.group(2))
            ids[m.group(1)] = (i, float(c.group(1)) if c else None)
            if re.search(r"\bfixed_price\s*=\s*yes\b", m.group(2)):
                fixed.add(m.group(1))
            i += 1
    return ids, fixed


def _num(body: str, name: str):
    v = field(body, name)
    try:
        return float(v) if v is not None else None
    except ValueError:
        return None


def _goods(body: str, name: str) -> dict:
    out = {}
    for g, v in _GV.findall(sub_block(body, name)):
        try:
            out[int(g)] = out.get(int(g), 0.0) + float(v)
        except ValueError:
            pass
    return out


def _div(a, b):
    return a / b if a is not None and b else None


def _market_owners(text: str):
    """({market id: owner country id}, section name) from the save's market section, or ({}, None)."""
    for name in ("market_manager", "markets"):
        sec = top_section(text, name)
        if not sec:
            continue
        own = {mid: field(b, "owner") for mid, b in db_entries(sec)}
        own = {k: v for k, v in own.items() if v}
        if own:
            return own, name
    return {}, None


def _side(recs: list, pops_read: bool, pms_known: bool) -> dict:
    """Levels and staffing of a list of building records."""
    levels = sum(r["levels"] for r in recs)
    seen = [r for r in recs if r["staff"] is not None]
    caps = [r for r in recs if r["capacity"] is not None]
    employed = sum(r["employed"] for r in recs) if pops_read else None
    capacity = sum(r["capacity"] for r in caps) if caps and pms_known else None
    save = _div(sum(r["staff"] for r in seen), sum(r["levels"] for r in seen)) if seen else None
    own = _div(sum(r["employed"] for r in caps), capacity) if pops_read and capacity else None
    under = [r for r in recs if (x := _ratio(r, pops_read)) is not None and x < UC_STAFFING_MIN]
    return {"levels": levels, "buildings": len(recs), "employed": employed, "capacity": capacity,
            "staffing": own if own is not None else save, "staffing_save": save,
            "buildings_understaffed": len(under) if recs else 0}


def _ratio(r: dict, pops_read: bool):
    if pops_read and r["capacity"]:
        return r["employed"] / r["capacity"]
    return _div(r["staff"], r["levels"])


def _block(ucs: list, banks: list, other: dict, pops_read: bool, pms_known: bool) -> dict:
    uc, bk = _side(ucs, pops_read, pms_known), _side(banks, pops_read, pms_known)
    uc["deposits_out"] = sum(r["dep"] for r in ucs)
    nom = [r["nominal"] for r in ucs if r["nominal"] is not None]
    uc["nominal_out"] = sum(nom) if nom and len(nom) == len(ucs) else None
    uc["output_over_nominal"] = _div(uc["deposits_out"], uc["nominal_out"])
    uc["transport_out"] = sum(r["transport"] for r in ucs)
    bk["deposits_in"] = sum(r["dep"] for r in banks)
    rated = [r for r in banks if r["profit"] is not None]
    bk["profit"] = sum(r["profit"] for r in rated) if rated else None
    rl = sum(r["levels"] for r in rated)
    bk["profit_per_level"] = _div(bk["profit"], rl)
    bk["loss_levels"] = sum(r["levels"] for r in rated if r["profit"] <= 0) if rated else None
    bk["loss_share"] = _div(bk["loss_levels"], rl)
    only = [r for r in ucs if r["only_deposits"] and r["dep"] > 0 and (r["sales"] or 0) > 0]
    qty = sum(r["dep"] for r in only)
    base = goods_table()[0].get(DEPOSITS, (None, None))[1]
    ratio = _div(_div(sum(r["sales"] for r in only), qty), base)
    b = band(ratio)
    if b is None and bk["levels"] > 0 and uc["deposits_out"] <= 0:
        b = "no supply"
    tr_other = other.get("transport", 0.0)
    return {"uc": uc, "banks": bk,
            "supply_demand": _div(uc["deposits_out"], bk["deposits_in"]),
            "price_ratio": ratio, "price_quantity": qty, "band": b,
            "deposits_out_other": other.get("dep_out", 0.0), "deposits_in_other": other.get("dep_in", 0.0),
            "transport": {"urban_center": uc["transport_out"], "other": tr_other,
                          "urban_center_share": _div(uc["transport_out"], uc["transport_out"] + tr_other)}}


def extract_funding(text: str, countries: dict, state_owner: dict, country_market: dict) -> dict:
    """The sample's "funding" block. Never raises: a failure comes back as {"error": ...}."""
    try:
        return _extract(text, countries, state_owner, country_market)
    except Exception as e:  # runs inside every extract: a save this module cannot read must not stop the others
        return {"error": f"{type(e).__name__}: {e}"}


def _extract(text: str, countries: dict, state_owner: dict, country_market: dict) -> dict:
    notes = []
    ids, fixed = goods_table()
    dep_id, tr_id = ids.get(DEPOSITS, (None,))[0], ids.get(TRANSPORT, (None,))[0]
    if dep_id is None:
        return {"error": "no `deposits` good in common/goods"}
    fixed_ids = {ids[g][0]: g for g in fixed}
    pms = pm_table()

    # Market of each state and country.
    state_mk = {}
    for sid, body in db_entries(top_section(text, "states")):
        mk = field(body, "market")
        if mk:
            state_mk[sid] = mk
    owners, owner_src = _market_owners(text)
    by_country = collections.defaultdict(collections.Counter)
    for sid, mk in state_mk.items():
        by_country[state_owner.get(sid)][mk] += 1
    cmk = {}
    for cid in countries:
        cmk[cid] = (country_market.get(cid) or (by_country[cid].most_common(1)[0][0] if by_country.get(cid) else None)
                    or f"c{cid}")
    source = "state field" if state_mk else "country field" if any(country_market.get(c) for c in countries) else "none"
    if source == "none":
        notes.append("no market field on states or countries: every country is read as its own market")

    def market_of(sid, cid):
        return state_mk.get(sid) or cmk.get(cid) or f"c{cid}"

    # Buildings.
    recs = {}            # building id -> record (urban centers and banks)
    other = collections.defaultdict(lambda: collections.Counter())   # market -> {transport, dep_out, dep_in}
    tr_type = collections.Counter()
    fixed_out = collections.Counter()
    sales_total = 0.0
    pms_known = True
    for bid, body in db_entries(top_section(text, "building_manager")):
        bt = field(body, "building")
        if not bt:
            continue
        sales = _num(body, "goods_sales")
        sales_total += sales or 0.0
        outs = _goods(body, "output_goods")
        for g, q in outs.items():
            if g in fixed_ids:
                fixed_out[fixed_ids[g]] += q
        tr = outs.get(tr_id, 0.0) if tr_id is not None else 0.0
        if tr:
            tr_type[bt] += tr
        sid = field(body, "state", default="")
        cid = state_owner.get(sid)
        if cid not in countries:
            continue
        mk = market_of(sid, cid)
        if bt not in (UC, BANK):
            o = other[mk]
            o["transport"] += tr
            o["dep_out"] += outs.get(dep_id, 0.0)
            if "input_goods" in body:
                o["dep_in"] += _goods(body, "input_goods").get(dep_id, 0.0)
            continue
        lv = _num(body, "levels") or 0.0
        pm = _PMS.search(body)
        active = pm.group(1).replace('"', "").split() if pm else []
        known = bool(active) and all(p in pms for p in active)
        pms_known = pms_known and known
        dep = outs.get(dep_id, 0.0) if bt == UC else _goods(body, "input_goods").get(dep_id, 0.0)
        recs[bid] = {
            "type": bt, "market": mk, "levels": lv, "staff": _num(body, "staffing"), "employed": 0.0,
            "capacity": lv * max(0.0, sum(pms[p]["jobs"] for p in active)) if known else None,
            "nominal": lv * sum(pms[p]["out"].get(DEPOSITS, 0.0) for p in active) if known else None,
            "dep": dep, "sales": sales, "profit": _num(body, "profit_after_reserves"), "transport": tr,
            "only_deposits": bt == UC and not any(q > 0 for g, q in outs.items() if g != dep_id),
        }
    if recs and not pms_known:
        notes.append("a building's production methods are missing or unknown to this tree: capacity and nominal "
                     "output are partial, staffing falls back to the save's field")

    # Pops: workers by workplace.
    pop_types = collections.Counter()
    pops_read = False
    for _, body in db_entries(top_section(text, "pops")):
        r = recs.get(field(body, "workplace"))
        if r is None:
            continue
        try:
            wf = float(field(body, "workforce") or 0.0)
        except ValueError:
            continue
        if wf <= 0:
            continue
        pops_read = True
        r["employed"] += wf
        if r["type"] == UC:
            pop_types[field(body, "type") or "unknown"] += wf
    if recs and not pops_read:
        notes.append("no pop names an urban center or a bank as its workplace: employed is None, staffing is the "
                     "save's field")

    # Markets.
    members = collections.defaultdict(list)
    for cid, c in countries.items():
        members[cmk[cid]].append(cid)
    keys = set(members) | {r["market"] for r in recs.values()} | set(other)
    markets = {}
    for mk in sorted(keys, key=lambda k: (-sum(countries[c].get("gdp") or 0.0 for c in members.get(k, [])), k)):
        ms = sorted(members.get(mk, []), key=lambda c: -(countries[c].get("gdp") or 0.0))
        owner = owners.get(mk)
        label = countries[owner]["tag"] if owner in countries else (countries[ms[0]]["tag"] if ms else f"market {mk}")
        if label in markets:
            label = f"{label}~{mk}"
        b = _block([r for r in recs.values() if r["market"] == mk and r["type"] == UC],
                   [r for r in recs.values() if r["market"] == mk and r["type"] == BANK],
                   other.get(mk, {}), pops_read, pms_known)
        markets[label] = {"market": mk, "tags": [countries[c]["tag"] for c in ms],
                          "gdp": sum(countries[c].get("gdp") or 0.0 for c in ms), **b}

    tot = collections.Counter()
    for o in other.values():
        tot.update(o)
    world = _block([r for r in recs.values() if r["type"] == UC], [r for r in recs.values() if r["type"] == BANK],
                   tot, pops_read, pms_known)
    world["gdp"] = sum(c.get("gdp") or 0.0 for c in countries.values())
    by_good = {g: _div(q * (ids[g][1] or 0.0), sales_total) for g, q in sorted(fixed_out.items())}
    known = [v for v in by_good.values() if v is not None]
    world["building_sales"] = sales_total
    world["fixed_price"] = {
        "share": sum(known) if sales_total else None,
        "share_ex_gold": sum(v for g, v in by_good.items() if g != GOLD and v is not None) if sales_total else None,
        "by_good": by_good, "goods": sorted(fixed)}
    world["transport_by_type"] = dict(sorted(tr_type.items(), key=lambda kv: -kv[1]))
    world["uc_pop_types"] = dict(sorted(pop_types.items(), key=lambda kv: -kv[1])) if pops_read else None
    ppl = [m["banks"]["profit_per_level"] for m in markets.values() if m["banks"]["profit_per_level"] is not None]
    world["bank_profit_per_level_median_market"] = statistics.median(ppl) if ppl else None
    if world["deposits_out_other"] or world["deposits_in_other"]:
        notes.append("deposits are made or bought outside urban centers and banks (a build before the funding rule?)")
    if DEPOSITS in fixed:
        notes.append("this tree has deposits at a fixed price: the price reading says nothing about the balance")

    out = {"deposits_base": ids[DEPOSITS][1], "market_source": source, "market_owner_source": owner_src,
           "pops_read": pops_read, "markets": markets, "world": world, "notes": notes}
    out["gates"] = gates(out)
    return out


def _judge(value, low, high, strict):
    if value is None:
        return None
    if low is not None and value < low:
        return False
    if high is not None and (value >= high if strict else value > high):
        return False
    return True


def gates(block: dict) -> list:
    """One row per GATES entry: {"key", "title", "value", "low", "high", "ok" (None: not evaluated), "detail"}."""
    world, markets = block.get("world") or {}, block.get("markets") or {}
    with_bank = {k: m for k, m in markets.items() if (m.get("banks") or {}).get("levels", 0) > 0}
    # the 20 largest markets by GDP among those that have a bank
    top_bank = sorted(with_bank, key=lambda k: -(markets[k].get("gdp") or 0.0))[:TOP_MARKETS]

    def price_of(k):
        """Sales-implied price, else the price vanilla's rule gives the market's supply/demand (flows only)."""
        m = markets[k]
        if m.get("price_ratio") is not None:
            return m["price_ratio"]
        sd = m.get("supply_demand")
        if not sd or sd <= 0:
            return None
        ratio = 1 + 0.75 * ((1 / sd - 1) if sd <= 1 else -(sd - 1))    # (B - S) / min(B, S)
        return max(0.25, min(1.75, ratio))
    read = [k for k in top_bank if price_of(k) is not None or markets[k].get("band") == "no supply"]
    # strict, as band(): 0.75 is already "cheap" and 1.25 already "dear"
    out_band = [k for k in read if markets[k].get("band") == "no supply"
                or not PRICE_OK[0] < price_of(k) < PRICE_OK[1]]
    unread = [k for k in top_bank if k not in read]
    clamped = [k for k, m in with_bank.items() if m.get("band") in CLAMPED]
    any_read = any(m.get("band") is not None for m in with_bank.values())

    def tell(keys):
        return ", ".join(f"{k} {markets[k]['price_ratio']:.2f}" if markets[k].get("price_ratio") is not None
                         else (f"{k} {price_of(k):.2f} (from flows)" if k in with_bank and price_of(k) is not None
                               else f"{k} {markets[k].get('band') or 'no reading'}") for k in keys)
    val = {
        "funding_supply_demand": (world.get("supply_demand"), ""),
        "funding_top20_out_of_band": (len(out_band) if read else None,
                                      "; ".join(x for x in (tell(out_band), f"no reading: {', '.join(unread)}"
                                                            if unread else "") if x)),
        "funding_markets_clamped": (len(clamped) if any_read else None, tell(clamped)),
        "funding_uc_staffing": ((world.get("uc") or {}).get("staffing"), ""),
        "funding_bank_loss_share": ((world.get("banks") or {}).get("loss_share"), ""),
        "funding_fixed_price_ex_gold_share": ((world.get("fixed_price") or {}).get("share_ex_gold"), ""),
    }
    return [{"key": k, "title": t, "value": val[k][0], "low": lo, "high": hi, "strict": st,
             "ok": _judge(val[k][0], lo, hi, st), "detail": val[k][1]} for k, t, lo, hi, st in GATES]


# ---- aggregate.py hooks: gate values across runs, as comparison rows ----

def world_view(sample: dict) -> dict:
    """{gate key: value} of one sample, for aggregate.per_run_series."""
    return {g["key"]: g.get("value") for g in ((sample.get("funding") or {}).get("gates") or [])}


def aggregate(series: dict, years: list, summary) -> dict:
    """{year: {gate key: summary across runs}} for aggregate.aggregate."""
    out = {}
    for y in years:
        rs = [r[y].get("funding") or {} for r in series.values() if y in r]
        row = {k: s for k, *_ in GATES if (s := summary([r.get(k) for r in rs]))}
        if row:
            out[y] = row
    return out


def gate_rows(agg: dict) -> list:
    """The gates at the first sampled year that has a funding block, as aggregate.compare rows."""
    fa = agg.get("funding") or {}
    if not fa:
        return []
    y = min(fa)
    rows = []
    for key, title, lo, hi, strict in GATES:
        s = fa[y].get(key)
        if not s:
            continue
        med = s["median"]
        ok = _judge(med, lo, hi, strict)
        verdict = "ok" if ok else ("low" if lo is not None and med < lo else "high")
        ref = lo if verdict == "low" else hi
        rows.append({"metric": key, "title": title, "entity": "World", "year": y, "median": med, "p25": s["p25"],
                     "p75": s["p75"], "n": s["n"], "low": lo if lo is not None else 0.0,
                     "high": hi if hi is not None else 1.0, "verdict": verdict,
                     "factor": 1.0 if ok else (med / ref if ref else float("inf"))})
    return rows


# ---- report ----

def _f(v, pct=False, nd=2):
    if v is None:
        return "-"
    if pct:
        return f"{v * 100:.1f}%"
    return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:.{nd}f}"


def _bounds(g: dict) -> str:
    lo, hi = g["low"], g["high"]
    if lo is not None and hi is not None:
        return f"{lo:g} to {hi:g}"
    if lo is not None:
        return f">= {lo:g}"
    return f"{'<' if g.get('strict') else '<='} {hi:g}"


def market_table(block: dict, top: int = TOP_MARKETS) -> list:
    md = ["| market | GDP | urban-center levels | staffing | deposits out | bank levels | staffing | deposits in | "
          "supply / demand | price / base | band | bank profit a level | bank levels at a loss | "
          "transport: urban centers / rest |", "|" + "---|" * 14]
    for label, m in [("World", block["world"])] + list(block["markets"].items())[:top]:
        uc, bk, tr = m["uc"], m["banks"], m["transport"]
        md.append(f"| {label} | {_f(m.get('gdp'))} | {_f(uc['levels'], nd=0)} | {_f(uc['staffing'])} | "
                  f"{_f(uc['deposits_out'], nd=1)} | {_f(bk['levels'], nd=0)} | {_f(bk['staffing'])} | "
                  f"{_f(bk['deposits_in'], nd=1)} | {_f(m['supply_demand'])} | {_f(m['price_ratio'])} | "
                  f"{m['band'] or '-'} | {_f(bk['profit_per_level'], nd=0)} | {_f(bk['loss_share'], True)} | "
                  f"{_f(tr['urban_center'], nd=1)} / {_f(tr['other'], nd=1)} |")
    return md


def gate_lines(run: str, date: str, block: dict) -> tuple:
    """Verdict lines for one sample and the number of failed gates."""
    md, bad = [], 0
    for g in block.get("gates") or []:
        pct = g["key"].endswith("_share")
        v = f"{g['value']:g}" if g["high"] == 0 and g["value"] is not None else _f(g["value"], pct)
        rng = _bounds(g) if not pct else _bounds(g).replace(f"{g['high']:g}", f"{g['high'] * 100:g}%")
        det = f" ({g['detail']})" if g.get("detail") else ""
        if g["ok"] is None:
            md.append(f"- {run}, {date}: {g['title']}: no reading{det}: the gate is not evaluated.")
        elif g["ok"]:
            md.append(f"- {run}, {date}: {g['title']}: {v}, PASS ({rng}){det}.")
        else:
            bad += 1
            md.append(f"- **FAIL {run}, {date}: {g['title']}: {v}, gate {rng}{det}.**")
    return md, bad


def section(samples, flags=None, top: int = TOP_MARKETS, markets: bool = False):
    """Markdown lines; `flags` (a list) receives the number of failed gates. `markets`: the market table for every
    sample, not only each run's first."""
    from .steel_route import _date
    md = ["## Funding: deposits between urban centers and banks", "",
          "Supply = urban-center deposits output, demand = bank deposits input (weekly). Price / base is implied: "
          "sales / quantity over the urban centers that sell only deposits. Gates are judged at each run's first "
          "sample (tools/econ_bench/funding.py; docs/agents/areas/economy-benchmarks.md, \"Funding (deposits)\").", "",
          "| run | date | supply | demand | supply / demand | price / base | band | urban-center staffing | "
          "bank staffing | bank profit a level | bank levels at a loss | fixed-price share (ex gold) | "
          "urban-center share of transportation | clergymen / clerks in urban centers |", "|" + "---|" * 14]
    runs = collections.defaultdict(list)
    for run, s in samples:
        f = s.get("funding")
        if f and "world" in f:
            runs[run].append(s)
        elif f and f.get("error"):
            md.append(f"| {run} | {s.get('date')} | funding block failed: {f['error']} |" + " |" * 11)
    first = {}
    for run, ss in runs.items():
        ss.sort(key=lambda s: _date(s["date"]))
        first[run] = ss[0]
        for s in ss:
            w = s["funding"]["world"]
            pt = w.get("uc_pop_types")
            fp = w.get("fixed_price") or {}
            md.append(
                f"| {run} | {s['date']} | {_f(w['uc']['deposits_out'], nd=1)} | {_f(w['banks']['deposits_in'], nd=1)} | "
                f"{_f(w['supply_demand'])} | {_f(w['price_ratio'])} | {w['band'] or '-'} | {_f(w['uc']['staffing'])} | "
                f"{_f(w['banks']['staffing'])} | {_f(w['banks']['profit_per_level'], nd=0)} | "
                f"{_f(w['banks']['loss_share'], True)} | {_f(fp.get('share'), True)} ({_f(fp.get('share_ex_gold'), True)}) | "
                f"{_f(w['transport']['urban_center_share'], True)} | "
                + (f"{_f(pt.get('clergymen', 0.0), nd=0)} / {_f(pt.get('clerks', 0.0), nd=0)}" if pt is not None else "-")
                + " |")
    md.append("")
    if not runs:
        md += ["- No sample carries a funding block (extracted before tools/econ_bench/funding.py): "
               "the gates are not evaluated.", ""]
        return md
    bad = 0
    for run, s in first.items():
        g, n = gate_lines(run, s["date"], s["funding"])
        md += g
        bad += n
    md.append("")
    for run, ss in runs.items():
        for s in (ss if markets else ss[:1]):
            f = s["funding"]
            w = f["world"]
            md += [f"### {run}, {s['date']}: world and the {top} largest markets by GDP", ""] + market_table(f, top) + [""]
            fp = w.get("fixed_price") or {}
            if fp.get("by_good"):
                md.append("Fixed-price goods, share of building sales: "
                          + ", ".join(f"{g} {_f(v, True)}" for g, v in fp["by_good"].items()) + ".")
            if w.get("transport_by_type"):
                md.append("Transportation output by building type: "
                          + ", ".join(f"{b.replace('building_', '')} {_f(v, nd=1)}"
                                      for b, v in list(w["transport_by_type"].items())[:8]) + ".")
            md.append(f"Urban centers: output over nominal {_f(w['uc'].get('output_over_nominal'))}, "
                      f"{w['uc'].get('buildings_understaffed', 0)} of {w['uc']['buildings']} buildings under "
                      f"{UC_STAFFING_MIN:g} staffing. Median market bank profit a level "
                      f"{_f(w.get('bank_profit_per_level_median_market'), nd=0)}. Markets from: {f.get('market_source')}"
                      f"; owners from: {f.get('market_owner_source') or 'largest member by GDP'}.")
            md += [f"Note: {n}." for n in f.get("notes") or []] + [""]
    if flags is not None:
        flags.append(bad)
    return md


def main(src, top: int = TOP_MARKETS):
    from .steel_route import load
    flags = []
    print("\n".join(section(load(Path(src).expanduser()), flags, top, markets=True)))
    return 1 if sum(flags) else 0
