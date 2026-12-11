"""Slice S7: eastern Europe (judge plan 2.1, 2.3 row S7): POL CZH HUN ROM BUL YUG ALB.

The specs (`specs/<TAG>.tsv`) replace the 15db926c9 seed ("Finland's industrial mix, government-owned, default
PMs, spread over each country's states by population") with the 1946 economies of the audit files: farms, mines,
logging, Ploiesti oil, Silesian coal and steel, Bohemia-Moravia engineering, Hungarian bauxite, Bulgarian tobacco,
Yugoslav mining. The machinery is S5's (`war_damaged.WarDamaged`: specs, distributions, locks, caps, arable, fit,
jobs rule, report); this module changes only what S7 needs:

1. **Slice name** S7 (overrides.tsv rows with slice S7; block comments `# start_history <TAG> S7 ...`).
2. **The save's history without the CZH duplicate.** The 1946.10 save loaded only the second `STATE_MORAVIA` block
   of CZH (S2 merged the first into Bohemia). The baseline (`--save-rev`) therefore skips the first block, so a
   Bohemian level S2 merged in counts as new, as S2's own model counted it.
3. **Price index for types new to a tag.** model.py prices a new type at the world median VA per level times the
   tag's price index (VA of its buildings over the world median). CZH (0.30), BUL (0.55) and HUN (0.58) read low
   because their seeded factories ran short of every input, not because their prices were low (they trade in the
   Soviet market, POL 1.20, ROM 1.01). S7 uses the index over the tag's unshort, staffed types (input shortage
   <= 0.05, staffing >= 0.9), when at least MIN_CLEAN types qualify, else 1.0.
4. **Recovery.** In the tags of RECOVER, a type that ran at an input shortage of RECOVER_SHORT or more in the save
   recovers a share of the gap between its VA per level and the median x the index of (3), on its kept and added
   levels: S7 supplies the coal, iron, wood and grain it lacked. Reported as its own part; the probe checks it.
6. **Displaced subsistence.** A new farm, ranch, plantation or logging level takes a level of arable land from the
   subsistence farms; S7 subtracts their VA per level (S5's prediction removes their places but not their output).
5. **Ownership and PMs of new blocks** (judge 2.1): copy the tag's pattern for the building; with none, f54194144's
   default: farms, ranches and plantations to a manor house in the state, power, infrastructure and trade to the
   state, everything else to a financial district in the state; the state under command economy (YUG, ALB). PMs:
   the tag's most common set for the building, else the world's most common set whose technologies the tag has.

Run: `python3 -m tools.start_history s7 ...` (see __main__.py); report as S5's plus the recovery column.
"""
from __future__ import annotations

import collections
import os

from . import cleanup as CL
from . import gamedata as G
from . import model as M
from . import war_damaged as W

SLICE = "S7"
TAGS = "POL CZH HUN ROM BUL YUG ALB".split()
MIN_CLEAN = 4
RECOVER = {"CZH": 1.0, "YUG": 0.5, "BUL": 0.5}
RECOVER_SHORT = 0.2
STATE_OWNED = {"building_" + b for b in (
    "combustion_plant hydroelectric_power_plant railway port trade_center government_administration university "
    "construction_sector naval_administration barrack conscription_center").split()}
ROM_MAX = 1.5      # Jack 26 Nov: ROM's target is uncertain; up to 1.5x accepted
# ROM is under 1,000 GK$ a head (aim 0.75 by the global rule), but its target rests on MPD2020's 1946/1950 ratio of
# 0.44 and Jack accepted it up to 1.5x. S7 aims at 1.3x (~GBP 12M), the audit's estimate from a 1946 output of 50-60%
# of 1938 (ROM.md 1), so Ploiesti oil, the grain and the light industry stay.
AIM = {"ROM": 1.3}


class ModelS7(M.Model):
    """model.Model with (3): new types at the world median x the tag's clean price index."""

    def __init__(self, save, pack):
        super().__init__(save)
        self.pi_new = {}
        for t, pk in pack.items():
            clean = {b for b, x in pk.get("buildings", {}).items()
                     if (x.get("shortage_median") or 0) <= 0.05 and (x.get("staffing_ratio") or 0) >= 0.9}
            n = len(clean & set(self.va.get(t, {})))
            self.pi_new[t] = self.price_index(t, clean) if n >= MIN_CLEAN else 1.0
        # (4) types that ran short of inputs in the RECOVER tags: added levels take the recovered VA per level
        self.short = {t: {b for b, x in pk.get("buildings", {}).items()
                          if (x.get("shortage_median") or 0) >= RECOVER_SHORT and b not in (W.FD, W.UC)}
                      for t, pk in pack.items() if t in RECOVER}

    def recovered_gap(self, t, b):
        """Per-level VA gap S7 assumes recovered: share x (median x clean index - own), or 0."""
        own, med = self.va.get(t, {}).get(b), self.median.get(b)
        if b not in self.short.get(t, ()) or own is None or not med:
            return 0.0
        return max(0.0, RECOVER[t] * (med * self.pi_new[t] - own))

    def va_per_level(self, t, b):
        if t in self.pi_new and b not in self.va.get(t, {}) and b in self.median:
            return self.median[b] * self.pi_new[t], "median"
        v, src = super().va_per_level(t, b)
        if self.recovery_on:
            v += self.recovered_gap(t, b)
        return v, src

    recovery_on = False


class EastEurope(W.WarDamaged):
    def __init__(self, root, files, model, ref, pack_dir, base_files, specs, geo, tags=TAGS, blame_rev=None):
        super().__init__(root, files, model, ref, pack_dir, base_files, specs, geo, tags=tags, blame_rev=blame_rev)
        self.slice = SLICE
        # (2) the save's history without the duplicate CZH Moravia block (the game loaded only the second)
        dup = [(bf, c) for bf in base_files for c in bf.containers if (c.owner, c.state) == CL.CZH_MERGE[:2]]
        if len(dup) == 2:
            bf0, first = min(dup, key=lambda x: x[1].node.start)
            lo, hi = first.node.start, first.node.end
            for r in bf0.rows:
                if r.owner in self.tags and r.building and lo <= r.node.start < hi:
                    x = self.base[r.owner][r.building]
                    x[0] -= r.levels
                    x[1] -= W._fd_owned(r)
        self.world_pms = collections.defaultdict(collections.Counter)
        for bf in files:
            for r in bf.rows:
                if r.building and r.pms:
                    self.world_pms[r.building][tuple(r.pms)] += r.levels

    # ---------- (5) ownership and PMs of new blocks ----------
    def owner_entries(self, tag, building, state, levels):
        for (t2, s2, b2), u2 in self.units.items():
            if t2 == tag and b2 == building and u2.rows:
                return super().owner_entries(tag, building, state, levels)
        info = self.bi.get(building, {})
        if tag in CL.COMMAND or building in STATE_OWNED or info.get("government"):
            return [("country", {"country": f'"c:{tag}"', "levels": str(levels)})]
        if info.get("land_usage") == "rural" and info.get("group") != "bg_logging":
            return [("building", {"type": '"building_manor_house"', "country": f'"c:{tag}"',
                                  "levels": str(levels), "region": f'"{state}"'})]
        return [("building", {"type": '"building_financial_district"', "country": f'"c:{tag}"',
                              "levels": str(levels), "region": f'"{state}"'})]

    def new_pms(self, u):
        t, s, b = u.key
        if getattr(u, "pm_hint", None):
            return super().new_pms(u)
        own = any(r.pms for (t2, _, b2), u2 in self.units.items() if t2 == t and b2 == b for _, r in u2.rows)
        if own or b in ("building_oil_rig", "building_oil_refineries"):
            return super().new_pms(u)
        have = self.techs.get(t, set())
        for pms, _ in self.world_pms.get(b, collections.Counter()).most_common():
            if all(all(x in have for x in self.pms.get(p, {}).get("techs", [])) for p in pms):
                return list(pms)
        return []

    # ---------- (4) recovery ----------
    recover_on = True

    def recovery(self, tag):
        share = RECOVER.get(tag)
        if not share or not self.recover_on:
            return 0.0
        # direct VA prices every level change at the recovered VA (ModelS7.va_per_level), so a removed level is
        # taken off at own + gap; adding the gap back on all the save's levels leaves kept levels recovered and
        # removed ones lost at their own VA
        m = self.m
        rec = 0.0
        for b in m.short.get(tag, ()):
            info = self.bi.get(b, {})
            if info.get("subsistence") or info.get("government"):
                continue
            rec += m.recovered_gap(tag, b) * m.levels(tag, b)
        return rec

    def displaced(self, tag, d_rural):
        """(6) Subsistence value added lost to new rural levels: each takes one level of arable land from the
        subsistence farms (S5's predict takes away their places but not their output)."""
        if d_rural <= 0:
            return 0.0
        m = self.m
        best = 0.0
        for b, x in m.c[tag]["buildings"].items():
            if self.bi.get(b, {}).get("subsistence") and x["levels"] > 0:
                best = max(best, m.va.get(tag, {}).get(b, 0.0))
        return d_rural * best

    def predict(self, tag):
        self.m.recovery_on = self.recover_on
        p = super().predict(tag)
        r = self.m.r(tag)
        rec = self.recovery(tag) * 52 / r
        disp = self.displaced(tag, p["d_rural"]) * 52 / r
        p["recover"] = rec
        p["displaced"] = -disp
        p["gdp"] += rec - disp
        return p


def run(args):
    """The `s7` command (mirrors __main__.cmd_s5)."""
    from . import parse as P
    from . import emit as E
    from . import rules as R
    import json
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    base_files = P.parse_all_at(args.root, args.save_rev)
    save = os.path.expanduser(args.save)
    tags = args.tags.split(",") if args.tags else TAGS
    W.AIM.update(AIM)
    pack_dir = os.path.expanduser(args.pack)
    pack = {t: json.load(open(os.path.join(pack_dir, f"{t}.json"))) for t in tags
            if os.path.exists(os.path.join(pack_dir, f"{t}.json"))}
    m = ModelS7(M.load_save(save), pack)
    goods = M.building_goods(save)
    ref = R.reference(os.path.expanduser(args.reference))
    specs = {t: W.load_spec(t) for t in tags}
    ee = EastEurope(args.root, files, m, ref, pack_dir, base_files, specs, W.load_geo(), tags=tags,
                    blame_rev=args.base)
    ee.recover_on = False        # the branch before S7: no recovery (S7 supplies the inputs)
    before = {t: ee.predict(t) for t in tags}
    ee.recover_on = True
    for t in tags:
        ee.fit_tag(t)
    ee.finish()
    after = {t: ee.predict(t) for t in tags}
    ch, ins, raw = ee.changes()
    s1 = rerun_s1(args.root, files, m, ref, tags, after, blame_rev=args.base)
    for t, x in s1.items():
        for f, v in x["changes"].items():
            ch.setdefault(f, {}).update(v)
        for f, v in x["inserts"].items():
            for ci, items in v.items():
                ins.setdefault(f, {}).setdefault(ci, []).extend(items)
    touched = 0
    for bf in files:
        if bf.name not in ch and bf.name not in ins:
            continue
        data = E.emit_file(bf, ch.get(bf.name, {}), ins.get(bf.name, {}))
        touched += len(ch.get(bf.name, {})) + sum(len(v) for v in ins.get(bf.name, {}).values())
        if args.write:
            open(bf.path, "wb").write(data)
    print(f"{touched} blocks changed, inserted or removed in {len(set(ch) | set(ins))} files"
          f"{'' if args.write else ' (dry run)'}")
    for t in tags:
        fi, a, b = ee.fit_info[t], after[t], before[t]
        lim = f" (accepted to x{ROM_MAX})" if t == "ROM" else ""
        print(f"  {t}: GDP {m.c[t]['gdp'] / 1e6:.1f} (save) -> {b['gdp'] / 1e6:.1f} (before S7) -> {a['gdp'] / 1e6:.1f} "
              f"(aim {fi['aim'] / 1e6:.1f}, ratio {a['gdp'] / fi['aim']:.2f}{lim}, goal x{fi['step']}); k {fi['k']}"
              f"{' CLAMPED ' + fi['clamped'] if fi['clamped'] else ''}; pi_new {m.pi_new.get(t, 1):.2f} recovery "
              f"{a['recover'] / 1e6:+.1f}; jobs freed {a['freed'] / 1e3:.0f}k new {a['new'] / 1e3:.0f}k refill "
              f"{a['refilled'] / 1e3:.0f}k subsistence {a['subs_fill'] / 1e3:.0f}k unemployed {a['unemp'] / 1e3:.0f}k "
              f"({a['pp']:+.1f} pp)")
    s2 = None
    if args.s2_base:
        s2files = P.parse_all_at(args.root, args.s2_base)
        C2 = CL.Cleanup(args.root, s2files, blame_rev=args.s2_base)
        C2.plan(ref)
        s2 = CL.analyse(C2, m, goods, ref)
    res = W.analyse_all(ee, goods, before, after, s2)
    for t in tags:
        res["tags"][t]["recover"] = after[t]["recover"] / 1e6
        res["tags"][t]["displaced"] = after[t]["displaced"] / 1e6
        res["tags"][t]["pi_new"] = m.pi_new.get(t, 1.0)
        res["tags"][t]["coverage7"] = coverage7(ee, goods, t)
        res["tags"][t]["s1_rerun"] = {k: v for k, v in s1.get(t, {}).items() if k not in ("changes", "inserts")}
        if t in s1:
            # the budget with the re-run S1 sector instead of the old one
            b, p1 = res["tags"][t]["budget"], s1[t]["plan"]
            b["expenses"] += p1["levels"] * p1["cost_level"] - b["s1_cost"]
            b["s1_cost"] = p1["levels"] * p1["cost_level"]
    if args.report:
        open(os.path.expanduser(args.report), "w").write(markdown(ee, res, f"S7 eastern Europe (save {m.save['save']}).\n"))
    if args.json:
        json.dump(res, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    w = res.get("world")
    if w:
        print(f"  world crude D/S {w['crude'][0]:.2f} -> {w['crude'][1]:.2f}; fuel S/D (buildings + ~15k pops) "
              f"{w['fuel'][0]:.2f} -> {w['fuel'][1]:.2f}; oil price ~{w['price'][0]:.1f} -> ~{w['price'][1]:.1f}")
    return 0


MARKET = {t: "Soviet market" for t in "POL CZH HUN ROM BUL RUS DDR MGL".split()}   # market 29 in the 1946.10 save
LOCAL_GOODS = ("electricity", "transportation", "services")


def _rates_from_pms(ee, u):
    """Per-level weekly (inputs, outputs) of a block from its PMs at full staffing."""
    src = u.rows[0][1] if u.rows else None
    pms = u.after_pms or (src.pms if src else ee.new_pms(u))
    have = set(pms)
    i, o = collections.Counter(), collections.Counter()
    for g in ee.blds.get(u.key[2], []):
        act = next((p for p in self_groups(ee, g) if p in have), None) or G.default_pm(self_groups(ee, g))
        for gd, v in ee.pms.get(act, {}).get("inputs", {}).items():
            i[gd] += v
        for gd, v in ee.pms.get(act, {}).get("outputs", {}).items():
            o[gd] += v
    return i, o


def _healthy(x):
    """The save's per-level rates stand for the block only where it was staffed and supplied (staffing >= 0.7,
    input shortage < RECOVER_SHORT); otherwise its PMs at full staffing do."""
    return (x.get("staffing_ratio") or 0) >= 0.7 and (x.get("shortage_median") or 0) < RECOVER_SHORT


def self_groups(ee, g):
    return ee.groups.get(g, [])


def coverage7(ee, goods, tag):
    """Domestic and market supply / building demand after S7 for the inputs of the spec's fixed rows (>= 5% of their
    input value). Rates: the tag's own per-level rates in the save where it has the building, else the block's PMs at
    full staffing (S5's coverage uses the world mean, which counts tractors and trucks the new blocks do not have).
    The save's rates are used only where the block was healthy (`_healthy`). Market: the save's goods of the other
    members, scaled per building by current history levels over the save's."""
    prices = ee.m.save["market"]["prices"]
    pk = ee.pack.get(tag, {}).get("buildings", {})
    own = {b: ({g: v / x["levels"] for g, v in x["in"].items()}, {g: v / x["levels"] for g, v in x["out"].items()})
           for b, x in goods.get(tag, {}).items() if x["levels"] > 0 and _healthy(pk.get(b, {}))}

    def tag_flows(t):
        sup, dem = collections.Counter(), collections.Counter()
        seen = set()
        lv = collections.Counter()
        units = [u for (t2, s, b), u in ee.units.items() if t2 == t]
        for u in units:
            lv[u.key[2]] += u.after
        pk = ee.pack.get(t, {}).get("buildings", {})
        rates = {b: ({g: v / x["levels"] for g, v in x["in"].items()}, {g: v / x["levels"] for g, v in x["out"].items()})
                 for b, x in goods.get(t, {}).items() if x["levels"] > 0 and _healthy(pk.get(b, {}))}
        for u in units:
            b = u.key[2]
            if u.after <= 0:
                continue
            i, o = rates[b] if b in rates else _rates_from_pms(ee, u)
            for g, v in i.items():
                dem[g] += u.after * v
            for g, v in o.items():
                sup[g] += u.after * v
            seen.add(b)
        for b, x in goods.get(t, {}).items():
            if b in seen or b in lv:
                continue          # in history and cut to 0, or counted above
            sup.update(x["out"])
            dem.update(x["in"])
        return sup, dem

    sup, dem = tag_flows(tag)
    sup0, dem0 = collections.Counter(), collections.Counter()
    for b, x in goods.get(tag, {}).items():
        sup0.update(x["out"])
        dem0.update(x["in"])
    msup, mdem = collections.Counter(sup), collections.Counter(dem)
    if tag in MARKET:
        for t2 in MARKET:
            if t2 == tag:
                continue
            if t2 in ee.tags:
                s2, d2 = tag_flows(t2)
            else:
                s2, d2 = collections.Counter(), collections.Counter()
                hist = collections.Counter()
                for (t3, s, b), u in ee.units.items():
                    if t3 == t2:
                        hist[b] += u.after
                for b, x in goods.get(t2, {}).items():
                    f = hist[b] / x["levels"] if b in hist and x["levels"] > 0 else 1.0
                    for g, v in x["out"].items():
                        s2[g] += v * f
                    for g, v in x["in"].items():
                        d2[g] += v * f
            msup.update(s2)
            mdem.update(d2)
    main = set()
    for row in ee.specs[tag]:
        if row["class"] != "fixed":
            continue
        for u in ee.units_of(tag, row["building"]):
            if u.after <= 0:
                continue
            i, _ = own[row["building"]] if row["building"] in own else _rates_from_pms(ee, u)
            tot = sum(v * prices.get(g, {}).get("price", 1) for g, v in i.items())
            for g, v in i.items():
                if tot and v * prices.get(g, {}).get("price", 1) / tot >= W.MAIN_INPUT_SHARE and g not in LOCAL_GOODS:
                    main.add(g)
            break
    out = {}
    for g in sorted(main):
        out[g] = {"save": sup0[g] / dem0[g] if dem0[g] else None, "tag": sup[g] / dem[g] if dem[g] else None,
                  "market": msup[g] / mdem[g] if mdem[g] and tag in MARKET else None, "supply": sup[g], "demand": dem[g]}
    return out


S1_RERUN = 0.25    # judge 2.1 / S5: re-run the S1 rule for a tag whose basis moves by more than 25%


def rerun_s1(root, files, m, ref, tags, after, blame_rev=None):
    """S1's construction rule again for the slice's tags whose basis min(target x aim, GDP_pred) moves by more than
    S1_RERUN, with GDP_pred and income from S7's prediction (rules.Construction on a model whose predict returns it)."""
    import copy
    from . import rules as R
    C0 = R.Construction(root, files, m, ref, blame_rev=blame_rev)
    m1 = copy.copy(m)
    m1.predict = lambda t, d: after[t]["gdp"] if t in after else m.predict(t, d)
    C1 = R.Construction(root, files, m1, ref, blame_rev=blame_rev)
    out = {}
    saved = dict(R.AIM)
    for t in tags:
        p0 = C0.plan(t)                    # S1 as it ran (its own aims)
        if p0.get("skip") or not p0.get("basis"):
            continue
        R.AIM.update(AIM)                  # the re-run uses S7's aim (ROM 1.3)
        try:
            p1 = C1.plan(t)
        finally:
            R.AIM.clear()
            R.AIM.update(saved)
        move = p1["basis"] / p0["basis"] - 1
        if abs(move) <= S1_RERUN:
            continue
        chg, ins, info = C1.apply(t, p1)
        out[t] = {"move": move, "before": p0.get("levels"), "plan": {k: p1.get(k) for k in (
            "basis", "points", "pm", "pm_why", "want_levels", "levels", "cut", "cost_level", "weekly_cost",
            "pct_income", "income", "surplus_adj")}, "info": info, "changes": chg, "inserts": ins}
    return out


def markdown(ee, res, header):
    """S5's report with the slice named S7, the world oil line against the S5 after state, and the recovery part."""
    body = W.markdown(ee, res, "")
    body = (body.replace("before S5", "before S7").replace("after S5", "after S7").replace("S5 adds", "S7 adds")
            .replace("S5 change", "S7 change").replace("(S5 only)", "(S7 only)").replace("plus S5", "plus S7")
            .replace("S5 does", "S7 does"))
    lines = ["", "## Recovery and the price index for new types", "",
             "| tag | clean price index (new types) | recovery £M | displaced subsistence £M |", "|---|---|---|---|"]
    for t, r in res["tags"].items():
        lines.append(f"| {t} | {r['pi_new']:.2f} | {r['recover']:+.1f} | {r['displaced']:+.2f} |")
    lines += ["", "## Input coverage (S7 rates)", "",
              "Supply / building demand for the inputs of each spec's fixed rows, at the tag's own per-level rates "
              "where it had the building, else the new block's PMs at full staffing. Market: the Soviet market (POL CZH "
              "HUN ROM BUL with RUS DDR MGL at their current history levels); YUG and ALB are alone in theirs.", "",
              "| tag | good | save (domestic) | after (domestic) | after (market) |", "|---|---|---|---|---|"]
    f = lambda v: "-" if v is None else f"{v:.2f}"
    for t, r in res["tags"].items():
        for g, c in r.get("coverage7", {}).items():
            lines.append(f"| {t} | {g} | {f(c['save'])} | {f(c['tag'])} | {f(c['market'])} |")
    lines += ["", "## S1 construction re-run (basis moved by more than 25%)", "",
              "| tag | basis move | S1 levels before -> after | PM | cut | weekly cost £k | share of income |",
              "|---|---|---|---|---|---|---|"]
    for t, r in res["tags"].items():
        x = r.get("s1_rerun")
        if not x:
            continue
        p = x["plan"]
        lines.append(f"| {t} | {100 * x['move']:+.0f}% | {x['before']} -> {p['levels']} (wanted {p['want_levels']}) | "
                     f"{p['pm'].replace('pm_', '')} | {p.get('cut') or ''} | {(p['weekly_cost'] or 0) / 1e3:.1f} | "
                     f"{100 * (p['pct_income'] or 0):.0f}% |")
    return header + body + "\n".join(lines) + "\n"
