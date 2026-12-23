"""Slice S8: Asia (judge plan 2.1, 2.3 row S8).

Tags: HND PAK SRI MYM NEP BHU MLD THA VNM DAI MYY SGP BRU IDS PHI PPN WPP AFH STK NRK HKN MAO. Not in the slice:
JAP (S5), ROC/PRC/TIB/XIN and the CCW states (history/ccw-start: its blocks are locked by the blame rule, no
override names its commits), theatre barracks (locks.tsv), the Dutch Java enclaves and DRV Tonkin (commit locks).

The machinery is S5's (`war_damaged.WarDamaged`: specs, distributions, locks, caps, arable, fit, jobs rule, report);
this module changes only what S8 needs:

1. **Slice name** S8. Blame-rule overrides for S8 sit in `overrides_s8.tsv` (same columns as overrides.tsv), so the
   parallel slices do not edit one shared file; they are appended to the overrides at load.
2. **Pakistan.** PAK has no history: `cwp_decolonization_effects.txt` hands it the HND states PUNJAB, SINDH,
   EAST_BENGAL, BALUCHISTAN, QUETTA and PASHTUNISTAN during the run, and the 1946.10 save (the model's base) has PAK
   as its own country. S8 therefore treats HND's blocks in those states as a virtual tag PAK: spec `specs/PAK.tsv`,
   prediction on the save's PAK, baseline from the same blocks of the save's history. New blocks still go into the
   `region_state:HND` containers and are owned by `c:HND` (the decolonization effect moves them with the state).
3. **Price index for types new to a tag** (as S7): the world median VA per level times the tag's index over its
   unshort, staffed types (input shortage <= 0.05, staffing >= 0.9) when at least MIN_CLEAN types qualify, else 1.0.
   The index is clamped to [PI_LO, PI_HI]: a glutted Asian market reads ~0.3-0.5 on its few commercial types.
4. **Displaced subsistence** (as S7): a new farm, ranch, plantation or logging level takes a level of arable land
   from the subsistence farms; S8 subtracts their VA per level.
5. **Ownership and PMs of new blocks** (judge 2.1, as S7; 5b: new food and furniture blocks in tags under 1,000 GK$
   a head go to a manor house in the state, see owner_entries): the tag's pattern for the building, else f54194144's
   default (farms, ranches and plantations to a manor house in the state; power, infrastructure and trade to the
   state; everything else to a financial district in the state; the state under command economy: NRK). PMs: the
   tag's most common set for the building (PAK: HND's), else (5c) the first PM of each group the tag has the
   technology for (1930s-40s methods; the world's most common set is the US one).
6. **Saturation.** model.py prices added levels of a type the tag already has at the tag's own VA per level. In the
   thin Asian markets that VA comes from scarcity (HND tea £6.4k a level against a world median of £2.0k, tobacco
   £4.1k against £0.6k), so levels added beyond twice the save's count take min(own, world median x the clean index).
7. **Distribution `pop`**: weights are the tag's history population in each state where it has a region_state block.
8. **PM check**: a spec PM for new blocks whose technology the tag lacks is reported (the game would drop it).
9. **S1 re-run** for a tag whose construction basis min(target x aim, GDP_pred) moves by more than 25% (judge 2.1).

Aims (Jack, 26 Nov, judge 3.3-3.4): Maddison / 0.92, 0.75 of that under 1,000 GK$ a head; India and Pakistan may sit
at 0.35-0.45 of target at release, the rest of the gap being subsistence pricing in the isolated Asian markets
(hand-off E1), so S8 fits HND and PAK to 0.35 of target. DAI (DRV Tonkin, commit 50127a461 and lock e9a16ce96) and
the Java states of IDS (Dutch enclave lock) are left as they are.

Run: `python3 -m tools.start_history s8 --save SAVE --reference REF --pack DIR --save-rev REV [--base REV]
[--s2-base REV] [--tags T,..] [--write] [--report OUT.md] [--json OUT.json]`.
"""
from __future__ import annotations

import collections
import copy
import json
import os

from . import cleanup as CL
from . import locks as L
from . import model as M
from . import war_damaged as W

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = "S8"
TAGS = "HND PAK SRI MYM NEP BHU MLD THA VNM DAI MYY SGP BRU IDS PHI PPN WPP AFH STK NRK HKN MAO".split()
PAK_STATES = {"STATE_" + s for s in "PUNJAB SINDH EAST_BENGAL BALUCHISTAN QUETTA PASHTUNISTAN".split()}
MIN_CLEAN = 4
PI_LO, PI_HI = 0.5, 1.0
STATE_OWNED = {"building_" + b for b in (
    "combustion_plant hydroelectric_power_plant railway port trade_center government_administration university "
    "construction_sector naval_administration barrack conscription_center").split()}
AIM = {"HND": 0.35, "PAK": 0.35}
HOUSEHOLD = {"building_food_industry", "building_furniture_manufactories"}
# STK: Japanese enterprises were vested in the US military government (no landlord-financed household industry);
# command economies (CL.COMMAND, e.g. NRK) keep state ownership.
NO_HOUSEHOLD = {"STK"}
S1_RERUN = 0.25
SATURATE = 2.0     # added levels beyond SATURATE x the save's levels take min(own VA, median x clean index)


def load_overrides_s8(path=os.path.join(HERE, "overrides_s8.tsv")):
    rows = []
    if not os.path.exists(path):
        return rows
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 4:
            raise ValueError(f"overrides_s8.tsv: bad row {line!r}")
        rows.append(dict(zip(("building", "commit", "slice", "reason"), p[:4])))
    return rows


def real_tag(tag):
    return "HND" if tag == "PAK" else tag


def virtual_owner(owner, state):
    return "PAK" if owner == "HND" and state in PAK_STATES else owner


class ModelS8(M.Model):
    """model.Model with new types at the world median x the tag's clean price index (clamped)."""

    def __init__(self, save, pack):
        super().__init__(save)
        self.pi_new = {}
        for t, pk in pack.items():
            clean = {b for b, x in pk.get("buildings", {}).items()
                     if (x.get("shortage_median") or 0) <= 0.05 and (x.get("staffing_ratio") or 0) >= 0.9}
            n = len(clean & set(self.va.get(t, {})))
            pi = self.price_index(t, clean) if n >= MIN_CLEAN else 1.0
            self.pi_new[t] = min(PI_HI, max(PI_LO, pi))

    def va_per_level(self, t, b):
        if t in self.pi_new and b not in self.va.get(t, {}) and b in self.median:
            return self.median[b] * self.pi_new[t], "median"
        return super().va_per_level(t, b)


class Asia(W.WarDamaged):
    def __init__(self, root, files, model, ref, pack_dir, base_files, specs, geo, tags=TAGS, blame_rev=None,
                 probe=None, pre_pack=None):
        super().__init__(root, files, model, ref, pack_dir, base_files, specs, geo, tags=tags, blame_rev=blame_rev,
                         probe=probe, pre_pack=pre_pack)
        self.slice = SLICE
        self.overrides = self.overrides + load_overrides_s8()
        # (2) Pakistan: HND's units in the PAK states become PAK's
        if "PAK" in self.tags:
            units = {}
            for (t, s, b), u in self.units.items():
                t2 = virtual_owner(t, s)
                u.key = (t2, s, b)
                units[u.key] = u
            self.units = units
            for (s, t), v in list(self.containers.items()):
                if t == "HND" and s in PAK_STATES:
                    self.containers[(s, "PAK")] = v
            self.techs["PAK"] = self.techs.get("HND", set())
            self.base = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
            for bf in base_files:
                if bf.name == CL.SPECIAL_FILE:
                    continue
                for r in bf.rows:
                    o = virtual_owner(r.owner, r.state)
                    if o in self.tags and r.building:
                        x = self.base[o][r.building]
                        x[0] += r.levels
                        x[1] += W._fd_owned(r)
            self.base_st = collections.Counter()
            for bf in base_files:
                if bf.name == CL.SPECIAL_FILE:
                    continue
                for r in bf.rows:
                    o = virtual_owner(r.owner, r.state)
                    if o in self.tags and r.building:
                        self.base_st[(o, r.state, r.building)] += r.levels
            self.cur_levels = {k: u.levels for k, u in self.units.items()}
        self.world_pms = collections.defaultdict(collections.Counter)
        for bf in files:
            for r in bf.rows:
                if r.building and r.pms:
                    self.world_pms[r.building][tuple(r.pms)] += r.levels

    # ---------- map caps ----------
    def map_room(self, tag, state, b):
        """S5's province-share rule for split states is not applied: the S8 probe ran the Maldives' fishing wharf in
        its sliver of CEYLON without an error, which the rule would forbid, and the one S8 cap error (Brunei's oil rig
        and fishing wharf in NORTH_BORNEO, "can only support 0") is handled in BRU's spec."""
        from . import gamedata as G
        cap = G.state_cap(self.regions, state, b)
        if cap is None:
            return None
        others = sum(u.after for (t, s, bb), u in self.units.items() if s == state and bb == b and t != tag)
        return max(0, cap - others)

    # ---------- distribution ----------
    def weights(self, tag, row):
        if row["distribution"] != "pop":
            return super().weights(tag, row)
        rt = real_tag(tag)
        out = {}
        for (s, t) in self.containers:
            if t == rt and virtual_owner(rt, s) == tag:
                n = self.pops.get((s, rt), 0)
                if n > 0:
                    out[s] = float(n)
        return out

    @property
    def pops(self):
        if not hasattr(self, "_pops"):
            from . import rules as R
            self._pops = R.state_pops(self.root)
        return self._pops

    # ---------- locks ----------
    def container_ok(self, tag, state):
        k = ("container", tag, state)
        if k not in self._ok:
            rt = real_tag(tag)
            if (state, rt) not in self.containers:
                self._ok[k] = (False, "no region_state block")
            else:
                bf, ci = self.containers[(state, rt)]
                rows_here = [r for r in bf.rows if r.state == state and r.owner == rt]
                okc, _, why = L.check_container(state, rt, self.locks, rows_here, bf, self.blame)
                self._ok[k] = (okc, why or "")
        return self._ok[k]

    # ---------- (5) ownership and PMs of new blocks ----------
    def owner_entries(self, tag, building, state, levels):
        rt = real_tag(tag)
        if (building in HOUSEHOLD and self.ref.get(tag, {}).get("gdppc", 1e9) < W.LOW_GDPPC
                and rt not in CL.COMMAND and tag not in NO_HOUSEHOLD):
            # (5b) household and bazaar industry in the agrarian tags: rice husking, flour, oil and gur mills and
            # carpentry were financed by landlords and traders, not joint-stock capital. A financial district owner
            # would add one district level per level owned (1:1 in the save), and the Asian districts run at a loss
            # for want of professional services (region note R6).
            return [("building", {"type": '"building_manor_house"', "country": f'"c:{rt}"',
                                  "levels": str(levels), "region": f'"{state}"'})]
        for (t2, s2, b2), u2 in self.units.items():
            if t2 == tag and b2 == building:
                for _, r in u2.rows:
                    if r.ownership and r.ownership[0]["kind"] in ("building", "country"):
                        o = r.ownership[0]
                        if o["kind"] == "building":
                            return [("building", {"type": o["fields"]["type"], "country": f'"c:{rt}"',
                                                  "levels": str(levels), "region": f'"{state}"'})]
                        return [("country", {"country": f'"c:{rt}"', "levels": str(levels)})]
        info = self.bi.get(building, {})
        if rt in CL.COMMAND or building in STATE_OWNED or info.get("government"):
            return [("country", {"country": f'"c:{rt}"', "levels": str(levels)})]
        if info.get("land_usage") == "rural" and info.get("group") != "bg_logging":
            return [("building", {"type": '"building_manor_house"', "country": f'"c:{rt}"',
                                  "levels": str(levels), "region": f'"{state}"'})]
        return [("building", {"type": '"building_financial_district"', "country": f'"c:{rt}"',
                              "levels": str(levels), "region": f'"{state}"'})]

    def new_pms(self, u):
        t, s, b = u.key
        if getattr(u, "pm_hint", None):
            return super().new_pms(u)
        own = any(r.pms for (t2, _, b2), u2 in self.units.items() if t2 == t and b2 == b for _, r in u2.rows)
        if own or b in ("building_oil_rig", "building_oil_refineries"):
            return super().new_pms(u)
        if t == "PAK":
            # Pakistan's states are HND's in history: HND's pattern
            for (t2, _, b2), u2 in self.units.items():
                if t2 == "HND" and b2 == b:
                    for _, r in u2.rows:
                        if r.pms:
                            return list(r.pms)
        # (5c) no pattern in the tag: the base PM of every group (1930s-40s methods, as history/ccw-start), not the
        # world's most common set, which is the US one (irrigation, trucks, assembly lines)
        have = self.techs.get(t, set())
        out = []
        for g in self.blds.get(b, []):
            grp = self.groups.get(g, [])
            pm = next((p for p in grp if all(x in have for x in self.pms.get(p, {}).get("techs", []))), None)
            if pm:
                out.append(pm)
        return out

    # ---------- (4) displaced subsistence ----------
    def displaced(self, tag, d_rural):
        if d_rural <= 0:
            return 0.0
        m = self.m
        best = 0.0
        for b, x in m.c[tag]["buildings"].items():
            if self.bi.get(b, {}).get("subsistence") and x["levels"] > 0:
                best = max(best, m.va.get(tag, {}).get(b, 0.0))
        return d_rural * best

    # ---------- (6) saturation ----------
    def saturation(self, tag, d_levels):
        m = self.m
        pi = m.pi_new.get(tag, 1.0)
        corr = 0.0
        for b, dv in d_levels.items():
            own = m.va.get(tag, {}).get(b)
            have = m.levels(tag, b)
            med = m.median.get(b)
            if own is None or med is None or dv <= 0:
                continue
            excess = dv - (SATURATE - 1) * have
            if excess > 0 and med * pi < own:
                corr += excess * (med * pi - own)
        return corr

    def predict(self, tag):
        p = super().predict(tag)
        r = self.m.r(tag)
        disp = self.displaced(tag, p["d_rural"]) * 52 / r
        sat = self.saturation(tag, p["d_levels"]) * 52 / r
        p["displaced"] = -disp
        p["saturation"] = sat
        p["gdp"] += sat - disp
        return p

    # ---------- (8) PM check ----------
    def pm_check(self):
        out = []
        for t in self.tags:
            have = self.techs.get(t, set())
            for row in self.specs[t]:
                if row["pm"] in ("-", ""):
                    continue
                for pm in row["pm"].lstrip("=").split():
                    if pm not in self.pms:
                        out.append(f"{t} {row['building']}: unknown PM {pm}")
                        continue
                    miss = [x for x in self.pms[pm].get("techs", []) if x not in have]
                    if miss:
                        out.append(f"{t} {row['building']}: {pm} needs {', '.join(miss)}")
        return out


# ---------- the command ----------
# S5's change to the world oil balance on top of S2's after state (s5-war-damaged.md, "World oil and fuel"): S8's base
# includes S5, so its own increment is added to these.
S5_OIL = {"crude_demand": 17470 - 17718, "crude_supply": 0.0, "fuel_supply": 48342 - 48467, "fuel_demand": 50350 - 51678}


def run(args):
    """The `s8` command (mirrors __main__.cmd_s5)."""
    from . import parse as P
    from . import emit as E
    from . import rules as R
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    base_files = P.parse_all_at(args.root, args.save_rev)
    save = os.path.expanduser(args.save)
    tags = args.tags.split(",") if args.tags else TAGS
    W.AIM.update(AIM)
    pack_dir = os.path.expanduser(args.pack)
    pack = {t: json.load(open(os.path.join(pack_dir, f"{t}.json"))) for t in tags
            if os.path.exists(os.path.join(pack_dir, f"{t}.json"))}
    m = ModelS8(M.load_save(save), pack)
    goods = M.building_goods(save)
    ref = R.reference(os.path.expanduser(args.reference))
    specs = {t: W.load_spec(t) for t in tags}
    probe = M.state_labour(save) if args.calibrate else None
    if args.calibrate:
        for t in tags:
            c = m.c.get(t)
            if c is not None and c["gdp"] <= 0:
                # PAK was created days before the probe date: no GDP sample yet; its buildings' VA stands in
                c["gdp"] = m.va_sum(t) * 52 / m.r_world
                print(f"  {t}: no GDP sample in the probe; VA-based estimate {c['gdp'] / 1e6:.2f}")
    a = Asia(args.root, files, m, ref, pack_dir, base_files, specs, W.load_geo(), tags=tags, blame_rev=args.base,
             probe=probe, pre_pack=os.path.expanduser(args.pre_pack) if args.pre_pack else None)
    before = {t: a.predict(t) for t in tags}
    if args.calibrate:
        for t in tags:   # the probe ran the slice: "before" is the probe's own GDP
            before[t]["gdp"] = m.c[t]["gdp"]
    fixed_k = dict(x.split("=") for x in args.k.split(",")) if args.k else None
    for t in tags:
        if fixed_k is not None and t in fixed_k:
            a.fix_tag(t, float(fixed_k[t]))
        else:
            a.fit_tag(t)
    a.finish()
    after = {t: a.predict(t) for t in tags}
    ch, ins, raw = a.changes()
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
        fi, x, b = a.fit_info[t], after[t], before[t]
        tg = ref[t]["target"] * 1e6
        print(f"  {t}: GDP {m.c[t]['gdp'] / 1e6:.2f} (save) -> {b['gdp'] / 1e6:.2f} (before S8) -> {x['gdp'] / 1e6:.2f} "
              f"(aim {fi['aim'] / 1e6:.2f}, /aim {x['gdp'] / fi['aim']:.2f}, /target {x['gdp'] / tg:.2f}, goal x{fi['step']}); "
              f"k {fi['k']}{' CLAMPED ' + fi['clamped'] if fi['clamped'] else ''}; sat {x['saturation'] / 1e6:+.2f}; "
              f"jobs freed {x['freed'] / 1e3:.0f}k new {x['new'] / 1e3:.0f}k subsistence {x['subs_fill'] / 1e3:.0f}k "
              f"unemployed {x['unemp'] / 1e3:.0f}k ({x['pp']:+.1f} pp)")
    s2 = None
    if args.s2_base and not args.calibrate:
        from . import cleanup as CL2
        s2files = P.parse_all_at(args.root, args.s2_base)
        C2 = CL2.Cleanup(args.root, s2files, blame_rev=args.s2_base)
        C2.plan(ref)
        s2 = CL2.analyse(C2, m, goods, ref)
        w = s2["world"]
        w["oil"][2] += S5_OIL["crude_demand"]
        w["oil"][3] += S5_OIL["crude_supply"]
        w["refined_fuel"][2] += S5_OIL["fuel_demand"]
        w["refined_fuel"][3] += S5_OIL["fuel_supply"]
    res = W.analyse_all(a, goods, before, after, s2)
    for t in tags:
        r = res["tags"][t]
        r["saturation"] = after[t]["saturation"] / 1e6
        r["displaced"] = after[t]["displaced"] / 1e6
        r["pi_new"] = m.pi_new.get(t, 1.0)
        r["ratio_target"] = after[t]["gdp"] / 1e6 / ref[t]["target"]
        r["coverage8"] = coverage8(a, goods, t)
        r["s1_rerun"] = {k: v for k, v in s1.get(t, {}).items() if k not in ("changes", "inserts")}
        if t in s1:
            bud, p1 = r["budget"], s1[t]["plan"]
            bud["expenses"] += p1["levels"] * p1["cost_level"] - bud["s1_cost"]
            bud["s1_cost"] = p1["levels"] * p1["cost_level"]
    res["pm_check"] = a.pm_check()
    if args.report:
        open(os.path.expanduser(args.report), "w").write(markdown(a, res, f"S8 Asia (save {m.save['save']}).\n"))
    if args.json:
        json.dump(res, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    w = res.get("world")
    if w:
        print(f"  world crude D/S {w['crude'][0]:.2f} -> {w['crude'][1]:.2f}; fuel S/D (buildings + ~15k pops) "
              f"{w['fuel'][0]:.2f} -> {w['fuel'][1]:.2f}; oil price ~{w['price'][0]:.1f} -> ~{w['price'][1]:.1f}")
    for x in res["pm_check"]:
        print("  PM check: " + x)
    return 0


# Markets at the 1946 start: PAK is HND's until partition and NEP trades in India's market (HND.md 1); the other S8
# tags are taken alone (colonies trade in their metropole's market, so their gaps are imports: listed in the report).
MARKET = {"HND": "India", "PAK": "India", "NEP": "India"}
LOCAL_GOODS = ("electricity", "transportation", "services")
HEALTHY_SHORT = 0.2


def _rates_from_pms(a, u):
    """Per-level weekly (inputs, outputs) of a block from its PMs at full staffing."""
    src = u.rows[0][1] if u.rows else None
    pms = u.after_pms or (src.pms if src else a.new_pms(u))
    have = set(pms)
    i, o = collections.Counter(), collections.Counter()
    for g in a.blds.get(u.key[2], []):
        grp = a.groups.get(g, [])
        act = next((p for p in grp if p in have), None) or (grp or [None])[0]
        for gd, v in a.pms.get(act, {}).get("inputs", {}).items():
            i[gd] += v
        for gd, v in a.pms.get(act, {}).get("outputs", {}).items():
            o[gd] += v
    return i, o


def _healthy(x):
    """The save's per-level rates stand for a block only where it was staffed and supplied."""
    return (x.get("staffing_ratio") or 0) >= 0.7 and (x.get("shortage_median") or 0) < HEALTHY_SHORT


def coverage8(a, goods, tag):
    """Supply / building demand after S8 for the inputs of the spec's fixed rows (>= 5% of their input value), at the
    tag's own per-level rates where the save had the building healthy, else the block's PMs at full staffing (S5's
    coverage uses the world mean per level, which counts the automation PMs new blocks do not have). Buildings outside
    the history (subsistence, urban centres, districts) keep the save's flows. Market: India (HND, PAK, NEP) together."""
    prices = a.m.save["market"]["prices"]

    def flows(t):
        pk = a.pack.get(t, {}).get("buildings", {})
        rates = {b: ({g: v / x["levels"] for g, v in x["in"].items()}, {g: v / x["levels"] for g, v in x["out"].items()})
                 for b, x in goods.get(t, {}).items() if x["levels"] > 0 and _healthy(pk.get(b, {}))}
        sup, dem, seen = collections.Counter(), collections.Counter(), set()

        def typical(u):
            # the save's per-level rates stand for a block whose PMs most of the save's levels of the type ran
            src = u.rows[0][1] if u.rows else None
            pms = u.after_pms or (src.pms if src else a.new_pms(u))
            x = pk.get(u.key[2], {})
            n = sum(x.get("pms", {}).values()) / max(1, len(a.blds.get(u.key[2], [1])))
            return n > 0 and all(x.get("pms", {}).get(p, 0) >= 0.5 * n for p in pms)
        for (t2, s, b), u in a.units.items():
            if t2 != t:
                continue
            seen.add(b)
            if u.after <= 0:
                continue
            i, o = rates[b] if b in rates and typical(u) else _rates_from_pms(a, u)
            for g, v in i.items():
                dem[g] += u.after * v
            for g, v in o.items():
                sup[g] += u.after * v
        for b, x in goods.get(t, {}).items():
            if b not in seen:
                sup.update(x["out"])
                dem.update(x["in"])
        return sup, dem, rates

    sup, dem, rates = flows(tag)
    sup0, dem0 = collections.Counter(), collections.Counter()
    for b, x in goods.get(tag, {}).items():
        sup0.update(x["out"])
        dem0.update(x["in"])
    msup, mdem = collections.Counter(sup), collections.Counter(dem)
    group = [t for t, mk in MARKET.items() if mk == MARKET.get(tag) and t != tag]
    for t2 in group:
        if t2 in a.tags:
            s2, d2, _ = flows(t2)
        else:
            s2, d2 = collections.Counter(), collections.Counter()
            for b, x in goods.get(t2, {}).items():
                s2.update(x["out"])
                d2.update(x["in"])
        msup.update(s2)
        mdem.update(d2)
    main = set()
    for row in a.specs[tag]:
        if row["class"] != "fixed":
            continue
        for u in a.units_of(tag, row["building"]):
            if u.after <= 0:
                continue
            i, _ = rates[row["building"]] if row["building"] in rates and not u.after_pms else _rates_from_pms(a, u)
            tot = sum(v * prices.get(g, {}).get("price", 1) for g, v in i.items())
            for g, v in i.items():
                if tot and v * prices.get(g, {}).get("price", 1) / tot >= W.MAIN_INPUT_SHARE and g not in LOCAL_GOODS:
                    main.add(g)
            break
    out = {}
    for g in sorted(main):
        out[g] = {"save": sup0[g] / dem0[g] if dem0[g] else None, "tag": sup[g] / dem[g] if dem[g] else None,
                  "market": msup[g] / mdem[g] if mdem[g] and group else None, "supply": sup[g], "demand": dem[g]}
    return out


def rerun_s1(root, files, m, ref, tags, after, blame_rev=None):
    """S1's construction rule again for the slice's tags whose basis min(target x aim, GDP_pred) moves by more than
    S1_RERUN, with GDP_pred and income from S8's prediction. PAK has no blocks of its own (its construction is HND's
    in the PAK states) and is not re-run."""
    from . import rules as R
    C0 = R.Construction(root, files, m, ref, blame_rev=blame_rev)
    m1 = copy.copy(m)
    m1.predict = lambda t, d: after[t]["gdp"] if t in after else m.predict(t, d)
    C1 = R.Construction(root, files, m1, ref, blame_rev=blame_rev)
    s1_rows = [o for o in load_overrides_s8() if o["slice"] == "S1"]
    C1.overrides = C1.overrides + s1_rows
    out = {}
    saved = dict(R.AIM)
    for t in tags:
        if t == "PAK":
            continue
        p0 = C0.plan(t)
        if p0.get("skip") or not p0.get("basis"):
            continue
        R.AIM.update(AIM)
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


def markdown(a, res, header):
    """S5's report with the slice named S8, plus ratio to target, saturation and the S1 re-run."""
    body = W.markdown(a, res, "")
    for x, y in (("before S5", "before S8"), ("after S5", "after S8"), ("S5 adds", "S8 adds"), ("S5 change", "S8 change"),
                 ("(S5 only)", "(S8 only)"), ("plus S5", "plus S5 and S8"), ("S5 does", "S8 does")):
        body = body.replace(x, y)
    lines = ["", "## Ratio to target, saturation, displaced subsistence", "",
             "| tag | target £M | after £M | after / target | clean price index (new types) | saturation £M | displaced subsistence £M |",
             "|---|---|---|---|---|---|---|"]
    for t, r in res["tags"].items():
        lines.append(f"| {t} | {r['target']:.2f} | {r['gdp_after']:.2f} | {r['ratio_target']:.2f} | {r['pi_new']:.2f} | "
                     f"{r['saturation']:+.2f} | {r['displaced']:+.2f} |")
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
    lines += ["", "## Input coverage (S8 rates)", "",
              "Supply / building demand for the inputs of each spec's fixed rows (>= 5% of their input value), at the tag's "
              "own per-level rates where the save had the building healthy, else the new block's PMs at full staffing. "
              "Market: India (HND, PAK, NEP: PAK is HND's until partition); the other tags alone, so a colony's gap is "
              "an import through its metropole's market. Under 0.80 is flagged.", "",
              "| tag | good | save (domestic) | after (domestic) | after (India market) |", "|---|---|---|---|---|"]
    f = lambda v: "-" if v is None else f"{v:.2f}"
    for t, r in res["tags"].items():
        for g, c in r.get("coverage8", {}).items():
            flag = " **<0.80**" if (c["market"] if c["market"] is not None else (c["tag"] if c["tag"] is not None else 1)) < 0.8 else ""
            lines.append(f"| {t} | {g} | {f(c['save'])} | {f(c['tag'])} | {f(c['market'])}{flag} |")
    if res.get("pm_check"):
        lines += ["", "## Spec PMs the tag has no technology for", ""] + [f"- {x}" for x in res["pm_check"]]
    return header + body + "\n".join(lines) + "\n"
