"""Slice S10: Sub-Saharan Africa (judge plan 2.1, 2.3 row S10; Jack's decisions 3.3, 3.5, 3.6).

Tags: TAGS below (29). One spec per tag, `specs/<TAG>.tsv`, in the S5 format (war_damaged.py): building, total,
distribution, pm, class (fixed / elastic / strip), reason, source. S10 writes its distributions as explicit
`STATE_X:w` weights, so it needs no geo.tsv rows. Only the buildings a spec names change; barracks, conscription
centres, naval administration, construction sectors, administration, universities and trade centres are in no spec.

Aims (Jack, 26 Nov): Maddison / 0.92, x0.75 under 1,000 GK$ per head. CNG and LZO may land up to 1.4 x aim when the
value-scale mines alone take them there (decision 3.6). Pass (judge S10 row): no tag over 1.5 x, WAU at least 0.5 of
target.

The proxy table (decision 3.5) and the mining scale are in PROXIES and MINING below and in the spec reasons.

Model, on top of war_damaged.py's prediction (save VA, financial districts, urban centres, labour):

- VA per level of a building the tag adds and holds fewer than 3 levels of in the save (or with VA <= 0 there: one
  level at low staffing measures nothing) is the region's median VA per level for that building (slice tags and SAF with
  3+ levels and VA > 0), else the world median x the tag's price index clamped to [0.7, 1.3]. Most of this slice's
  additions are types the tag holds 0-1 levels of. A removed level takes out the tag's own measured VA.
- Displaced subsistence: every new rural level takes one unit of arable land from the state's subsistence farm
  (subsistence levels = arable - rural buildings), so its VA per level is subtracted; workers that new non-rural
  levels take from subsistence take its VA per worker with them.
- Missing `region_state` blocks (WAU in Ivory Coast and Outer Hausaland: the `s:` blocks are empty) are created
  with the new rows (raw insert into the `s:` block); the state owner is checked against common/history/states.

Prices: the goods S10 adds a lot of are checked against the world market at the save's prices with the game's rule
price = base x (1 + 0.75 x (D - S) / min(D, S)): demand D is inferred from the save's price and supply, S changes by
the slice's levels x the save's output per level. Fixed demand is the pessimistic bound; a pooled bound spreads the
change over the goods of the pop need that share it (coffee with tea and wine).
"""
from __future__ import annotations

import collections
import copy
import os
import re
import statistics as st

from . import cleanup as CL
from . import emit as E
from . import locks as L
from . import fit as F
from . import war_damaged as W

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = "S10"
TAGS = ("SOK CNG KKY GLC EQA TNZ DLA OVM MKU MTB MGS WAU SLL SML LZO NAM RWD BUG BMB GAM SIL LIB TSW ZZB GNB ESW BST "
        "EWE ETH").split()
MINING_TAGS = {"CNG": 1.4, "LZO": 1.4}       # decision 3.6: accepted up to 1.4 x aim
REGION_REF = TAGS + ["SAF"]                    # for regional VA medians
OWN_MIN_LEVELS = 3
K_MAX = 1.0             # elastic k never above 1 in this slice
BUDGET_MAX = 1.25        # the budget rule may lift the fit goal to the band's edge
PI_CLAMP = (0.7, 1.3)
EXTRA_CONTAINERS = [("STATE_IVORY_COAST", "WAU"), ("STATE_OUTER_HAUSALAND", "WAU")]
INFRA_STATE_OWNED = {"building_port", "building_railway"}
OVERRIDES = os.path.join(HERE, "africa_overrides.tsv")

# Decision 3.5 (Jack, 26 Nov): proxies for goods CWP does not have, until real goods come after release.
PROXIES = {
    "cocoa": "building_coffee_plantation", "palm oil and kernels, copra": "building_banana_plantation",
    "groundnuts": "building_millet_farm", "sisal": "building_cotton_plantation",
    "rubber": "building_sugar_plantation (labelled, rubber districts only)", "diamonds": "building_gold_mine",
    "tin": "building_lead_mine",
}

# Decision 3.6: mines by value, not tonnage. One scale: a mine level ~ US$6M of 1946 output, anchored on the
# Copperbelt (~190 kt at ~16.5 c/lb ~ $69M -> 11) and Katanga (~155 kt + cobalt ~ $60M -> 10-11). Gold at $35/oz
# gives ~0.17 Moz a level. 1946 output: US Bureau of Mines Minerals Yearbook 1946-47 (gold, copper), estimates
# marked ~. `levels` is what the scale implies; the slices that own the tag set the history (S6: USA CAN AST SAF).
VALUE_PER_LEVEL_MUSD = 6.0
GOLD_USD_OZ = 35.0
GOLD_1946_MOZ = {   # tag: (Moz 1946, note)
    "SAF": (11.93, "Witwatersrand; all of it Transvaal (Free State field from 1951)"),
    "CAN": (2.83, "Ontario, Quebec, BC"),
    "USA": (1.58, "incl. Alaska"),
    "AST": (0.82, "Kalgoorlie"),
    "GLC": (0.58, "Obuasi, Tarkwa"),
    "MTB": (0.55, "Southern Rhodesia"),
    "MEX": (0.42, "~"),
    "CNG": (0.33, "Kilo-Moto ~"),
    "TNZ": (0.10, "Geita, Lupa ~"),
    "WAU": (0.06, "Siguiri, Poura ~"),
}
DIAMONDS_MUSD = {   # gold-mine proxy (decision 3.5), US$M of 1946 output (~ estimates)
    "CNG": (12.0, "Kasai, Forminiere/Beceka ~5-6M carats, mostly industrial"),
    "GLC": (8.0, "Akwatia ~0.8M carats"),
    "OVM": (10.0, "Lunda, Diamang ~0.8M carats, gem share high"),
    "SIL": (6.0, "Kono, SLST ~0.5M carats"),
    "NAM": (8.0, "CDM Oranjemund, restarting"),
    "TNZ": (2.0, "Williamson, Mwadui from 1940"),
}

PRICE_GOODS = ("coffee", "fabric", "tobacco", "fruit", "sugar", "meat", "grain", "tea", "copper", "lead", "iron",
               "wood", "gold")
POOLS = {"coffee": ("coffee", "tea", "wine"), "tea": ("coffee", "tea", "wine"), "tobacco": ("tobacco", "liquor"),
         "fruit": ("fruit", "grain", "meat", "sugar", "groceries"), "sugar": ("fruit", "grain", "meat", "sugar",
                                                                              "groceries"),
         "meat": ("fruit", "grain", "meat", "sugar", "groceries"), "grain": ("fruit", "grain", "meat", "sugar",
                                                                             "groceries")}
PRICE_RANGE = 0.75


def load_overrides(path=OVERRIDES):
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 4:
            raise ValueError(f"{path}: bad row {line!r}")
        out.append(dict(zip(("building", "commit", "slice", "reason"), p[:4])))
    return out


def state_owners(root):
    """{STATE_X: [owner tags]} from common/history/states (create_state country = c:TAG)."""
    out = collections.defaultdict(list)
    d = os.path.join(root, "common/history/states")
    for f in sorted(os.listdir(d)):
        if not f.endswith(".txt"):
            continue
        text = open(os.path.join(d, f), encoding="utf-8-sig").read()
        for m in re.finditer(r"s:(STATE_\w+)\s*=\s*\{(.*?)\n\t\}", text, re.S):
            for t in re.findall(r"country\s*=\s*c:(\w+)", m.group(2)):
                out[m.group(1)].append(t)
    return out


class RegionalModel:
    """model.Model with the slice's VA rule for thinly measured types (see the module docstring)."""

    def __init__(self, m, tags):
        self._m, self._tags = m, set(tags)
        per = collections.defaultdict(list)
        for t in REGION_REF:
            for b, v in m.va.get(t, {}).items():
                if v > 0 and m.levels(t, b) >= OWN_MIN_LEVELS:
                    per[b].append(v)
        self.regional = {b: st.median(v) for b, v in per.items()}
        self.source = {}

    def __getattr__(self, k):
        return getattr(self._m, k)

    def va_per_level(self, t, b):
        m = self._m
        if t not in self._tags:
            return m.va_per_level(t, b)
        own = m.va.get(t, {}).get(b)
        if own is not None and own > 0 and m.levels(t, b) >= OWN_MIN_LEVELS:
            return own, "own"
        if b in self.regional:
            return self.regional[b], "regional"
        if b in m.median:
            pi = min(PI_CLAMP[1], max(PI_CLAMP[0], m.price_index(t)))
            return m.median[b] * pi, "median"
        return 0.0, "none"


class Africa(W.WarDamaged):
    def __init__(self, root, files, model, ref, pack_dir, base_files, specs, tags=TAGS, blame_rev=None):
        super().__init__(root, files, RegionalModel(model, tags), ref, pack_dir, base_files, specs, {}, tags=tags,
                         blame_rev=blame_rev)
        self.slice = SLICE
        self.overrides = list(self.overrides) + load_overrides()
        self.owners = state_owners(root)
        self.new_containers = {}
        for s, t in EXTRA_CONTAINERS:
            if (s, t) in self.containers:
                continue
            if t not in self.owners.get(s, []):
                raise ValueError(f"{t} does not own {s} in common/history/states")
            for bf in files:
                sc = [c for c in bf.states if c.state == s]
                if sc:
                    self.new_containers[(s, t)] = (bf, sc[0])
                    self.containers[(s, t)] = (bf, ("new", s, t))
                    break

    # a created container has no rows and no locks beyond the tag/state rules
    def container_ok(self, tag, state):
        if (state, tag) in self.new_containers:
            okc, _, why = L.check_container(state, tag, self.locks)
            return okc, why or ""
        return super().container_ok(tag, state)

    def map_room(self, tag, state, b):
        """As S5, but a resource building (one some state caps) has no room where the state has no cap for it."""
        room = super().map_room(tag, state, b)
        if room is None and b in self.capped_types:
            return 0
        return room

    @property
    def capped_types(self):
        if not hasattr(self, "_capped"):
            self._capped = {b for d in self.regions.values() for b in list(d["capped"]) + list(d["resource"]) if b}
        return self._capped

    def owner_entries(self, tag, building, state, levels):
        """New blocks copy the tag's pattern for the building; ports and railways without one are country-owned, as
        every port and railway block in the history is (the review's finding), not the financial-district default."""
        has = any(r.ownership for (t, s, b), u in self.units.items() if t == tag and b == building for _, r in u.rows)
        if not has and building in INFRA_STATE_OWNED:
            return [("country", {"country": f'"c:{tag}"', "levels": str(levels)})]
        return super().owner_entries(tag, building, state, levels)

    def subs_va(self, tag):
        """(VA per level, VA per worker) of the tag's main subsistence building in the save."""
        c = self.m.c[tag]
        best = None
        for b, x in c["buildings"].items():
            if self.bi.get(b, {}).get("subsistence") and (best is None or x["levels"] > c["buildings"][best]["levels"]):
                best = b
        if best is None:
            return 0.0, 0.0
        va = self.m.va.get(tag, {}).get(best) or 0.0
        stf = self.pack[tag].get("buildings", {}).get(best, {}).get("staffing_ratio") or 0.0
        places = W.SUBS_PLACES.get(best, 25000)
        return va, (va / (places * stf) if stf > 0 else 0.0)

    def predict(self, tag):
        p = super().predict(tag)
        # a removed level takes out what the save measured for it (the tag's own VA where it has the type); the
        # regional rule above applies to levels added
        own = self.m._m.va.get(tag, {})
        fix = sum(dv * (own[b] - self.m.va_per_level(tag, b)[0]) for b, dv in p["d_levels"].items()
                  if dv < 0 and b in own)
        p["direct"] += fix * 52 / self.m.r(tag)
        p["gdp"] += fix * 52 / self.m.r(tag)
        va_l, va_w = self.subs_va(tag)
        land = max(0, p["d_rural"])
        nonrural_new = sum(v for b, v in p["new_by"].items()
                           if not (self.bi.get(b, {}).get("land_usage") == "rural"))
        taken = max(0.0, min(nonrural_new, p["new"] - p["freed"]))
        loss = (land * va_l + taken * va_w) * 52 / self.m.r(tag)
        p["displaced"] = -loss
        p["gdp"] -= loss
        return p

    def expenses_with_s1(self, tag):
        """The save's weekly expenses with construction replaced by S1's sector at full use (as analyse_all)."""
        if not hasattr(self, "_cons"):
            from . import rules as R
            self._cons = R.Construction(self.root, self.files, self.m, self.ref)
        p = self._cons.plan(tag)
        c = self.m.c[tag]
        return c["weekly_expenses"] - (p.get("cons_now") or 0) + p.get("levels", 0) * p.get("cost_level", 0)

    def surplus(self, tag, gdp):
        c = self.m.c[tag]
        return c["weekly_income"] * gdp / c["gdp"] - self.expenses_with_s1(tag)

    def fit_tag(self, tag):
        """S5's fit (with its jobs rule), then a budget rule: if the tag ends in deficit at its fitted GDP (income
        scaled with GDP), the goal rises in 5% steps up to BUDGET_MAX x aim (the band's edge) while that helps, (CNG and LZO: 1.4, decision 3.6), with k
        no higher than max(1, the fitted k): the rule keeps existing elastic levels, it never adds generic ones."""
        orig = F.fit
        # S10 never grows the generic package: elastic k is capped at 1 (the review's finding: k > 1 added tool,
        # textile and furniture levels in LIB, MKU and MGS)
        F.fit = lambda predict, goal, lo=F.K_LO, hi=K_MAX, iters=40: orig(predict, goal, lo, min(hi, K_MAX), iters)
        try:
            fi = super().fit_tag(tag)
        finally:
            F.fit = orig
        has_elastic = any(r["class"] == "elastic" for r in self.specs[tag])
        if not has_elastic or fi["clamped"] == "hi":
            return fi
        step = fi["step"]
        k, p = fi["k"], fi["pred"]
        top = MINING_TAGS.get(tag, BUDGET_MAX)
        while self.surplus(tag, p) < 0 and step < top - 1e-9:
            step = round(step + 0.05, 2)

            def pred(kk):
                self.plan_tag(tag, kk)
                return self.predict(tag)["gdp"]
            # never grow the generic package to pay for the budget: k stays at or below max(1, the fitted k)
            k, p, clamped = F.fit(pred, fi["aim"] * step, hi=K_MAX)
            fi.update(k=k, pred=p, goal=fi["aim"] * step, step=step, clamped=clamped, budget_rule=True)
            if clamped == "hi":
                break
        self.plan_tag(tag, fi["k"])
        return fi

    def changes(self):
        ch, ins, raw = super().changes()
        for (s, t), (bf, sc) in self.new_containers.items():
            items = ins.get(bf.name, {}).pop(("new", s, t), None)
            if not items:
                continue
            nl = bf.newline
            ind = sc.indent + "\t"
            body = "".join(E.tag_line(ind + "\t", tg, sp, nl) + E.render_block(n, ind + "\t", nl) for n, tg, sp in items)
            text = f"{ind}region_state:{t}={{{nl}{body}{ind}}}{nl}"
            if bf.text[sc.close_line_start:sc.close].strip() != "":
                raise ValueError(f"{bf.name}: closing brace of {sc.key} shares its line")
            raw.setdefault(bf.name, []).append((sc.close_line_start, sc.close_line_start, text))
        return ch, ins, raw


# ---------- analysis ----------
def goods_balance(A, goods, tags=TAGS):
    """World supply change per good from the slice, at the save's output per level (the tag's own when it holds 3+
    levels, else the world mean), and the price after under fixed demand and pooled demand."""
    prices = A.m.save["market"]["prices"]
    sup = collections.Counter()
    for t, bs in goods.items():
        for b, x in bs.items():
            sup.update(x["out"])
            for g, v in x["in"].items():
                sup[g + "#in"] += v
    rates = {g: CL._rates(goods, g) for g in set(PRICE_GOODS) | {g for p in POOLS.values() for g in p}}
    d_out, d_in = collections.Counter(), collections.Counter()
    by_tag = collections.defaultdict(collections.Counter)
    for (t, s, b), u in A.units.items():
        if t not in tags:
            continue
        dv = u.after - u.levels
        if not dv:
            continue
        own = goods.get(t, {}).get(b, {}).get("levels", 0)
        for g, (per, fb) in rates.items():
            i, o = per.get((t, b), (0, 0)) if own >= OWN_MIN_LEVELS else fb.get(b, (0.0, 0.0))
            if own >= OWN_MIN_LEVELS and (t, b) not in per:
                i, o = fb.get(b, (0.0, 0.0))
            d_out[g] += dv * o
            d_in[g] += dv * i
            if o:
                by_tag[g][t] += dv * o

    def price_after(p_ratio, S, D_bld, dS, dD):
        # infer total demand from the price: p/base - 1 = 0.75 x (D - S) / min(D, S)
        x = (p_ratio - 1) / PRICE_RANGE
        D = S / (1 - x) if x <= 0 else S * (1 + x)
        S1, D1 = S + dS, D + dD
        if S1 <= 0 or D1 <= 0:
            return None, D
        r = (D1 - S1) / min(D1, S1)
        return 1 + max(-PRICE_RANGE, min(PRICE_RANGE, PRICE_RANGE * r)), D
    out = {}
    for g in PRICE_GOODS:
        p = prices.get(g, {})
        if not p.get("base"):
            continue
        pr = p["price"] / p["base"]
        S = sup[g]
        if g == "gold":
            out[g] = {"supply": S, "d_supply": d_out[g], "price": pr, "fixed": pr, "pooled": pr, "by_tag": by_tag[g],
                      "note": "fixed price, not traded"}
            continue
        p1, D = price_after(pr, S, sup[g + "#in"], d_out[g], d_in[g])
        pool = POOLS.get(g)
        pp = None
        if pool:
            Sv = sum(sup[x] * prices.get(x, {}).get("price", 0) for x in pool)
            Dv = 0.0
            for x in pool:
                q = prices.get(x, {})
                if q.get("base"):
                    _, Dx = price_after(q["price"] / q["base"], sup[x], 0, 0, 0)
                    Dv += Dx * q["price"]
                else:
                    Dv += sup[x] * q.get("price", 0)
            dSv = sum(d_out[x] * prices.get(x, {}).get("price", 0) for x in pool)
            dDv = sum(d_in[x] * prices.get(x, {}).get("price", 0) for x in pool)
            r0 = (Dv - Sv) / min(Dv, Sv)
            r1 = (Dv + dDv - Sv - dSv) / min(Dv + dDv, Sv + dSv)
            pp = pr * (1 + max(-PRICE_RANGE, min(PRICE_RANGE, PRICE_RANGE * r1))) / (1 + max(-PRICE_RANGE, min(PRICE_RANGE, PRICE_RANGE * r0)))
            pp = max(1 - PRICE_RANGE, min(1 + PRICE_RANGE, pp))
        out[g] = {"supply": S, "demand": D, "d_supply": d_out[g], "d_demand": d_in[g], "price": pr, "fixed": p1,
                  "pooled": pp, "by_tag": by_tag[g]}
    return out


def gold_scale(model, regional):
    """Levels the value scale implies for gold (and diamonds as its proxy), against what the history has."""
    rows = []
    for t, (moz, note) in sorted(GOLD_1946_MOZ.items(), key=lambda kv: -kv[1][0]):
        musd = moz * GOLD_USD_OZ
        dia = DIAMONDS_MUSD.get(t, (0.0, ""))[0]
        rows.append({"tag": t, "moz": moz, "musd": musd, "diamonds": dia,
                     "levels": round((musd + dia) / VALUE_PER_LEVEL_MUSD, 1), "save": model.levels(t, "building_gold_mine"),
                     "note": note})
    for t, (dia, note) in DIAMONDS_MUSD.items():
        if t not in GOLD_1946_MOZ:
            rows.append({"tag": t, "moz": 0.0, "musd": 0.0, "diamonds": dia,
                         "levels": round(dia / VALUE_PER_LEVEL_MUSD, 1), "save": model.levels(t, "building_gold_mine"),
                         "note": note})
    return rows


def analyse(A, goods, before, after):
    res = W.analyse_all(A, goods, before, after, None)
    for t in A.tags:
        r = res["tags"][t]
        r["displaced"] = after[t].get("displaced", 0.0) / 1e6
        r["ratio_target"] = r["gdp_after"] / r["target"]
        r["ratio_target_before"] = r["gdp_before"] / r["target"]
        src = collections.Counter()
        for (tt, s, b), u in A.units.items():
            if tt == t and u.after != u.levels:
                src[A.m.va_per_level(t, b)[1]] += abs(u.after - u.levels)
        r["va_sources"] = dict(src)
    res["goods"] = goods_balance(A, goods)
    res["gold"] = gold_scale(A.m, A.m.regional)
    return res


def markdown(A, res, header=""):
    md = W.markdown(A, {k: v for k, v in res.items() if k != "s1_rerun"}, header).replace("before S5", "before S10").replace("after S5", "after S10") \
        .replace("S5 adds", "S10 adds").replace("Jobs (S5 only)", "Jobs (S10 only)").replace("the S5 change", "the S10 change") \
        .replace("S5 adds net", "S10 adds net").replace("states where S5", "states where S10")
    out = [md]
    out.append("\n## GDP against target and aim\n")
    out.append("| tag | target £M | aim £M | before | after | after / aim | after / target | displaced subsistence £M | VA source of changed levels |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for t, r in res["tags"].items():
        out.append(f"| {t} | {r['target']:.2f} | {r['aim']:.2f} | {r['gdp_before']:.2f} | {r['gdp_after']:.2f} | "
                   f"{r['gdp_after'] / r['aim']:.2f} | {r['ratio_target']:.2f} | {r['displaced']:+.2f} | "
                   f"{', '.join(f'{k} {v}' for k, v in sorted(r['va_sources'].items()))} |")
    out.append("\n## World goods (S10's change)\n")
    out.append("Supply at the save's throughput (units/week). Demand is inferred from the save's price; 'fixed' keeps it, "
               "'pooled' spreads the change over the pop need's goods (luxury drinks: coffee, tea, wine; basic food; "
               "intoxicants). Price as a share of base.\n")
    out.append("| good | supply | demand (inferred) | S10 supply change | price now | after, fixed demand | after, pooled | largest changes |")
    out.append("|---|---|---|---|---|---|---|---|")
    for g, x in res["goods"].items():
        top = ", ".join(f"{t} {v:+.0f}" for t, v in sorted(x["by_tag"].items(), key=lambda kv: -abs(kv[1]))[:5])
        dem = f"{x['demand']:.0f}" if x.get("demand") else "-"
        fx = f"{x['fixed']:.2f}" if x.get("fixed") is not None else "-"
        po = f"{x['pooled']:.2f}" if x.get("pooled") is not None else "-"
        out.append(f"| {g} | {x['supply']:.0f} | {dem} | {x['d_supply']:+.0f} | {x['price']:.2f} | {fx} | {po} | {top} |")
    out.append("\n## Gold by value (decision 3.6)\n")
    out.append(f"One scale for mines: a level is ~US${VALUE_PER_LEVEL_MUSD:g}M of 1946 output (Copperbelt ~190 kt ~ $69M "
               f"-> 11; Katanga ~155 kt + cobalt -> 10-11). Gold at ${GOLD_USD_OZ:g}/oz; diamonds use the gold mine "
               "(decision 3.5). 'save' is the 1946.10 save's levels.\n")
    out.append("| tag | gold Moz | gold $M | diamonds $M | levels by value | save | note |")
    out.append("|---|---|---|---|---|---|---|")
    for r in res["gold"]:
        out.append(f"| {r['tag']} | {r['moz']:.2f} | {r['musd']:.0f} | {r['diamonds']:.0f} | {r['levels']} | {r['save']:.0f} | {r['note']} |")
    return "\n".join(out) + "\n"


# ---------- S1 re-run for tags whose construction basis moves more than 25% ----------
S1_RERUN = 0.25


class _GDP:
    """model.Model with predict(t, {}) returning S10's predicted GDP for the re-run tags (S1's GDP_pred)."""

    def __init__(self, m, gdp):
        self._m, self._gdp = m, gdp

    def __getattr__(self, k):
        return getattr(self._m, k)

    def predict(self, t, deltas):
        if t in self._gdp and not deltas:
            return self._gdp[t]
        return self._m.predict(t, deltas)


def s1_rerun(A, after):
    """Judge plan 2.1: re-run S1 for a tag whose basis min(target x aim, GDP_pred) moves more than 25% with S10.
    Returns ({file: {row.id: ...}}, {file: {ci: [...]}}, {tag: (plan, info)})."""
    from . import rules as R
    base = R.Construction(A.root, A.files, A.m._m, A.ref)
    moved = {}
    for t in A.tags:
        p0 = base.plan(t)
        if p0.get("skip"):
            continue
        b1 = min(A.ref[t]["target"] * p0["aim"], after[t]["gdp"] / 1e6)
        if p0["basis"] and abs(b1 / p0["basis"] - 1) > S1_RERUN:
            moved[t] = after[t]["gdp"]
    C = R.Construction(A.root, A.files, _GDP(A.m._m, moved), A.ref, slice_name=SLICE)
    C.overrides = list(C.overrides) + load_overrides()
    ch, ins, out = {}, {}, {}
    for t in moved:
        p = C.plan(t)
        p0 = base.plan(t)
        if p["levels"] == p0["levels"] and p["pm"] == p0["pm"]:
            out[t] = (p, {"unchanged": True})
            continue
        c, i, info = C.apply(t, p)
        out[t] = (p, info)
        for f, v in c.items():
            ch.setdefault(f, {}).update(v)
        for f, v in i.items():
            for ci, items in v.items():
                ins.setdefault(f, {}).setdefault(ci, []).extend(items)
    return ch, ins, out
