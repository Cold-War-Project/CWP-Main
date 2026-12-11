"""Slice S2: strip and legality, paired with real supply (judge plan 2.2 "Strip and legality", slice S2).

Rules, in order:

1. Explicit rows from s2.tsv (`set`: a tag's levels of a building in a state; `keep`: exempt from 2-3). They strip
   refineries in markets with no crude, add the real 1946 oil supply (sized at the US ratio stated in s2.tsv), cut
   television plants to radio-era scale and phantom rigs, and keep the real exceptions the auditors named.
2. Phantom kit: in tags under 1,500 GK$ per head (plus the `kit` tags, minus the `nokit` tags), every block of a
   modern heavy-industry type (KIT_TYPES) with at most KIT_MAX levels goes.
3. Anachronisms: computer manufactories go except where a `set`/`keep` row says otherwise (tabulators in the USA and
   Britain). Television plants are consumer electronics, cut by explicit rows. No prefab PM is left in history.
4. CZH: the first of the two `region_state:CZH` blocks in STATE_MORAVIA is Bohemia's share of the 15db926c9 seed (its urban rows were later sized by 24c393241)
   (countries/CZH.md 3). It is merged into Bohemia: each of its buildings is added to Bohemia's block of that
   building (or copied there with its ownership region renamed), and the duplicate `s:STATE_MORAVIA` block goes.
   The save never loaded it (the second block replaced it), so the model counts the merged levels as new.
5. PM legality, on every surviving block (construction is S1's and is skipped): `pm_hauling_trucks_agro` ->
   `pm_manual_transportation_agro`, `pm_citrus_orchards` -> `pm_no_secondary`, `pm_electronic_metrology_instruments`
   -> `pm_no_precision_instruments`, and in a state/owner with no power plant after the change every PM with an
   electricity input becomes the best PM of the same group with none that the country has the technology for.
   Base PMs with no unpowered alternative (copper lines, vacuum tubes, Hall-Heroult...) are reported.

Locks and the blame rule (locks.py) apply to every block touched; a locked block is reported and left as it is.
New blocks copy the country's ownership pattern for the building (f54194144: a financial district in the same
state for market economies, the state under command economies) and its most common PM set.
Map caps (capped_resources and discovered resources of map_data/state_regions, all owners of a state region
together) clip every increase; clips are reported.
"""
from __future__ import annotations

import collections
import copy
import csv
import os

from . import emit as E
from . import gamedata as G
from . import locks as L
from .parse import Node, unq

HERE = os.path.dirname(os.path.abspath(__file__))
KIT_TYPES = {"building_" + k for k in (
    "oil_refineries small_arms_manufactories munitions_plants chemical_plants explosives_industry motor_industry "
    "steelworks pharmaceutical_industry glassworks tank_factory aircraft_manufactories computer_manufactories "
    "consumer_electronics_manufactories electronic_components_manufactories synthetics_plant plastic_refineries "
    "aluminum_refinery automobile_manufactories").split()}
KIT_GDPPC, KIT_MAX = 1500, 6
ZERO_TYPES = {"building_computer_manufactories"}
POWER = {"building_combustion_plant", "building_hydroelectric_power_plant"}
PM_SWAP = {"pm_hauling_trucks_agro": "pm_manual_transportation_agro",
           "pm_citrus_orchards": "pm_no_secondary",
           "pm_electronic_metrology_instruments": "pm_no_precision_instruments"}
# 1946 thermal power ran on coal (oil-fired steam plants were a small share; refined-fuel plants on the gas-turbine
# PM are post-war). The swap is also the fuel side of the refinery strip: it takes ~10k/wk of refined-fuel demand off
# a world market that loses the phantom refineries' output, against a coal surplus of ~24k/wk in the 1946.10 save.
POWER_SWAP = {"pm_oil_fired_plant": ("pm_coal_fired_plant", "mass_electrification")}
NO_PM_RULE = {"building_construction_sector"}     # S1's blocks stay as S1 made them
COMMAND = set("RUS YUG ALB DDR NRK MGL PRC".split())
SPECIAL_FILE = "16_special.txt"
CZH_MERGE = ("CZH", "STATE_MORAVIA", "STATE_BOHEMIA")


def load_rows(path=os.path.join(HERE, "s2.tsv")):
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 8:
            raise ValueError(f"s2.tsv: bad row {line!r}")
        out.append(dict(zip(("op", "tag", "state", "building", "levels", "pm", "reason", "source"), p[:8])))
    return out


def owner_form(tag, state, levels, ownerships):
    """The owner entries of a new block: the form of the first of the owner's other blocks of this building (`ownerships`:
    each block's ownership list) whose first entry is a building or country ownership, else country ownership for a
    command economy, else the owner's financial district in the state."""
    for ownership in ownerships:
        if ownership and ownership[0]["kind"] in ("building", "country"):
            o = ownership[0]
            if o["kind"] == "building":
                return [("building", {"type": o["fields"]["type"], "country": f'"c:{tag}"',
                                      "levels": str(levels), "region": f'"{state}"'})]
            return [("country", {"country": f'"c:{tag}"', "levels": str(levels)})]
    if tag in COMMAND:
        return [("country", {"country": f'"c:{tag}"', "levels": str(levels)})]
    return [("building", {"type": '"building_financial_district"', "country": f'"c:{tag}"',
                          "levels": str(levels), "region": f'"{state}"'})]


class Unit:
    """All blocks of one (tag, state, building): the rows in place, rows moved in by the CZH merge, and the target."""

    def __init__(self, key):
        self.key = key
        self.rows = []        # [(bf, row)] in place
        self.moved = []       # [(bf, row)] from the merged duplicate block
        self.target = None
        self.rule = None
        self.reason = ""
        self.source = ""
        self.keep = False
        self.after_pms = None
        self.pm_notes = []

    @property
    def levels(self):
        return sum(r.levels for _, r in self.rows) + sum(r.levels for _, r in self.moved)

    @property
    def base_levels(self):
        """Levels the 1946.10 save loaded (the merged duplicate block never loaded)."""
        return sum(r.levels for _, r in self.rows)

    @property
    def after(self):
        return self.levels if self.target is None else self.target


class Cleanup:
    def __init__(self, root, files, blame_rev=None, slice_name="S2", data=None):
        self.root, self.files, self.slice = root, files, slice_name
        self.pms, self.groups, self.blds = G.production_methods(root)
        self.regions = G.state_regions(root)
        self.techs = G.country_techs(root)
        self.blame = L.Blame(root, blame_rev)
        self.locks = [lk for lk in L.load_locks()
                      if not (lk["mode"] == "duplicate" and (lk["tag"], lk["state"]) == CZH_MERGE[:2])]
        self.overrides = L.load_overrides()
        self.data = data if data is not None else load_rows()
        self.units = {}
        self.containers = {}
        self.report = collections.defaultdict(list)
        self._index()

    # ---------- index ----------
    def _index(self):
        self.merge_src = None   # (bf, s: container) of the duplicate block
        dup = [(bf, c) for bf in self.files for c in bf.containers if (c.owner, c.state) == CZH_MERGE[:2]]
        if len(dup) == 2:
            bf, first = min(dup, key=lambda x: x[1].node.start)
            outer = [s for s in bf.states if s.node.start <= first.node.start and first.node.end <= s.node.end]
            self.merge_src = (bf, first, outer[-1] if outer else None)
        for bf in self.files:
            for ci, c in enumerate(bf.containers):
                if bf.name == SPECIAL_FILE or (self.merge_src and c is self.merge_src[1]):
                    continue
                self.containers.setdefault((c.state, c.owner), (bf, ci))
            for r in bf.rows:
                if r.building is None or bf.name == SPECIAL_FILE:
                    continue
                moved = self.merge_src is not None and bf is self.merge_src[0] and \
                    self.merge_src[1].node.start <= r.node.start < self.merge_src[1].node.end
                st = CZH_MERGE[2] if moved else r.state
                u = self.unit(r.owner, st, r.building)
                (u.moved if moved else u.rows).append((bf, r))

    def unit(self, tag, state, building):
        k = (tag, state, building)
        if k not in self.units:
            self.units[k] = Unit(k)
        return self.units[k]

    def units_of(self, tag, building, state="*"):
        return [u for (t, s, b), u in self.units.items() if t == tag and b == building and (state == "*" or s == state)]

    # ---------- rules ----------
    def plan(self, ref):
        kit_add = {d["tag"] for d in self.data if d["op"] == "kit"}
        kit_no = {d["tag"] for d in self.data if d["op"] == "nokit"}
        self.kit_tags = {t for t, r in ref.items() if r["gdppc"] < KIT_GDPPC} - kit_no | kit_add
        for d in self.data:
            if d["op"] == "keep":
                for u in (self.units_of(d["tag"], d["building"], d["state"])):
                    u.keep, u.reason, u.source = True, d["reason"], d["source"]
        for d in self.data:
            if d["op"] != "set":
                continue
            n = int(d["levels"])
            us = self.units_of(d["tag"], d["building"]) if d["state"] == "*" else [self.unit(d["tag"], d["state"], d["building"])]
            if d["state"] == "*" and n != 0:
                raise ValueError(f"s2.tsv: state * needs levels 0: {d}")
            for u in us:
                u.target, u.rule, u.reason, u.source = n, "set", d["reason"], d["source"]
                u.pm_hint = d["pm"] if d["pm"] != "-" else None
        for u in list(self.units.values()):
            t, s, b = u.key
            if u.target is not None or u.keep or u.levels == 0:
                continue
            if b in ZERO_TYPES:
                u.target, u.rule, u.reason = 0, "anachronism", "computer manufactories did not exist in 1946 outside tabulators"
            elif b in KIT_TYPES and t in self.kit_tags and u.levels <= KIT_MAX:
                u.target, u.rule, u.reason = 0, "kit", f"phantom kit (tag under {KIT_GDPPC} GK$/head or named kit tag)"
        self._caps()
        self._locks()
        if self.report.get("merge_locked") and not getattr(self, "census", False):
            raise RuntimeError("CZH merge rows locked: " + "; ".join(self.report["merge_locked"]))
        self._pm_rules()

    def _caps(self):
        by_state = collections.defaultdict(list)
        for u in self.units.values():
            by_state[(u.key[1], u.key[2])].append(u)
        for (st, b), us in by_state.items():
            cap = G.state_cap(self.regions, st, b)
            if cap is None:
                continue
            total = sum(u.after for u in us)
            if total <= cap:
                continue
            for u in us:
                if u.target is not None and u.target > u.levels and total > cap:
                    cut = min(u.target - u.levels, total - cap)
                    self.report["caps"].append(f"{u.key[0]} {st} {b}: {u.levels} -> {u.target} asked, map cap {cap} "
                                               f"(all owners) allows {u.target - cut}")
                    u.target -= cut
                    total -= cut
            if total > cap:
                self.report["caps_existing"].append(f"{st} {b}: {total} levels over map cap {cap} (not raised by S2)")

    def _row_ok(self, bf, r):
        ok, mode, why = L.check(bf, r, self.blame, self.locks, self.overrides, self.slice)
        if mode == "floor":
            return False, f"floor: {why}"
        if not r.canonical:
            return False, "block not canonical"
        return ok, why

    def _locks(self):
        for u in self.units.values():
            if not u.moved and (u.target is None or u.target == u.levels):
                continue
            bad = []
            for bf, r in u.rows:
                ok, why = self._row_ok(bf, r)
                if not ok:
                    bad.append(why)
            for bf, r in u.moved:
                ok, mode, why = L.check(bf, r, self.blame, self.locks, self.overrides, self.slice)
                if not ok and mode != "floor":
                    bad.append(why)
            if not u.rows and not u.moved and u.target > 0:
                if (u.key[1], u.key[0]) not in self.containers:
                    self.report["no_block"].append(f"{u.key[0]} {u.key[1]} {u.key[2]} +{u.target}: no region_state block")
                    u.target = None
                    continue
                bf, ci = self.containers[(u.key[1], u.key[0])]
                rows_here = [r for r in bf.rows if r.state == u.key[1] and r.owner == u.key[0]]
                okc, _, why = L.check_container(u.key[1], u.key[0], self.locks, rows_here, bf, self.blame)
                if not okc:
                    bad.append(why)
            if bad:
                self.report["locked"].append(f"{u.key[0]} {u.key[1]} {u.key[2]} {u.levels} -> {u.target} ({u.rule}): "
                                             + "; ".join(sorted(set(bad))))
                u.target = None
                if u.moved:
                    self.report["merge_locked"].append(f"{u.key}: {bad}")

    # ---------- PMs ----------
    def group_of(self, building, pm):
        for g in self.blds.get(building, []):
            if pm in self.groups.get(g, []):
                return g
        return None

    def elec(self, pm):
        return self.pms.get(pm, {}).get("inputs", {}).get("electricity", 0) > 0

    def best_unpowered(self, tag, building, pm):
        g = self.group_of(building, pm)
        if g is None:
            return None
        order = self.groups[g]
        have = self.techs.get(tag, set())
        below = order[:order.index(pm)][::-1]
        for p in below:
            if not self.elec(p) and all(t in have for t in self.pms.get(p, {}).get("techs", [])):
                return p
        for p in order:
            if not self.elec(p) and not self.pms.get(p, {}).get("techs"):
                return p
        return None

    def powered(self):
        return {(u.key[1], u.key[0]) for u in self.units.values() if u.key[2] in POWER and u.after > 0}

    def new_pms(self, u):
        t, s, b = u.key
        if getattr(u, "pm_hint", None):
            return u.pm_hint.split()
        pat = collections.Counter()
        for (t2, s2, b2), u2 in self.units.items():
            if t2 == t and b2 == b:
                for _, r in u2.rows:
                    if r.pms:
                        pat[tuple(r.pms)] += r.levels
        if pat:
            return list(pat.most_common(1)[0][0])
        have = self.techs.get(t, set())
        if b == "building_oil_rig":
            return ["pm_rotary_drilling"] + (["pm_tanker_trucks"] if "automobiles" in have else [])
        if b == "building_oil_refineries":
            return ["pm_catalytic_conversion" if "catalytic_cracking" in have else "pm_thermal_distillates",
                    "pm_no_refinery_process_controls", "pm_no_hydrogen_processing"]
        return []

    def _pm_rules(self):
        powered = self.powered()
        for u in self.units.values():
            t, s, b = u.key
            if u.after <= 0 or b in NO_PM_RULE:
                continue
            src = u.rows[0][1] if u.rows else (u.moved[0][1] if u.moved else None)
            cur = list(src.pms) if src is not None else self.new_pms(u)
            new, notes = [], []
            for p in cur:
                q = PM_SWAP.get(p, p)
                if p in POWER_SWAP and POWER_SWAP[p][1] in self.techs.get(t, set()):
                    q = POWER_SWAP[p][0]
                if q != p:
                    notes.append(f"{p} -> {q}")
                if (s, t) not in powered and self.elec(q):
                    alt = self.best_unpowered(t, b, q)
                    if alt is None:
                        self.report["no_unpowered_pm"].append(f"{t} {s} {b} {u.after}: {q} (no unpowered PM in its group)")
                    else:
                        notes.append(f"{q} -> {alt} (no power plant)")
                        q = alt
                new.append(q)
            if new != cur or src is None or u.moved:
                u.after_pms = new
                u.pm_notes = notes
            if notes and not u.moved and (u.target is None or u.target == u.levels) and src is not None:
                # a PM-only change: the in-place blocks must be free to rewrite
                bad = [why for bf, r in u.rows for ok, why in [self._row_ok(bf, r)] if not ok]
                if bad:
                    self.report["pm_locked"].append(f"{t} {s} {b}: {'; '.join(notes)} ({'; '.join(sorted(set(bad)))})")
                    u.after_pms = None
                    u.pm_notes = []
            # a swapped power plant keeps its electricity output: levels x (old PM output / new PM output)
            swapped = [(p, POWER_SWAP[p][0]) for p in cur if p in POWER_SWAP and u.after_pms and POWER_SWAP[p][0] in u.after_pms]
            if swapped and u.target is None:
                o0 = self.pms[swapped[0][0]]["outputs"].get("electricity", 0)
                o1 = self.pms[swapped[0][1]]["outputs"].get("electricity", 0)
                if o1 > 0:
                    u.target = max(u.levels, round(u.levels * o0 / o1))
                    u.rule = "power"
                    u.reason = (f"{swapped[0][0]} -> {swapped[0][1]}, levels x {o0:g}/{o1:g} to keep the electricity; "
                                "1946 thermal power ran on coal")

    # ---------- ownership for new blocks ----------
    def owner_entries(self, tag, building, state, levels):
        return owner_form(tag, state, levels,
                          (r.ownership for (t2, _s2, b2), u2 in self.units.items() if t2 == tag and b2 == building
                           for _, r in u2.rows))

    # ---------- emit ----------
    def changes(self):
        """({file: {row.id: (node|None, tag, spec)}}, {file: {ci: [(node, tag, spec)]}}, {file: [(start, end, text)]})."""
        ch, ins, raw = {}, {}, {}
        for u in self.units.values():
            t, s, b = u.key
            if u.target is None and u.after_pms is None and not u.moved:
                continue
            n = u.after
            spec = f"{self.slice} " + (u.rule or "pm") + (f": {u.reason}" if u.reason and u.rule else "")
            if u.pm_notes and not u.rule:
                spec = f"{self.slice} pm: " + ", ".join(u.pm_notes)
            if u.moved and not u.rule:
                spec = "S2 czh-merge: Bohemia's share of the seed, moved from the duplicate STATE_MORAVIA block"
            spec = spec.replace("\n", " ")[:160]
            if u.rows:
                bf, r = u.rows[0]
                if n > 0:
                    node = E.scale_ownership(r, n) if n != r.levels else copy.deepcopy(r.node)
                    if u.after_pms:
                        E.set_pms(node, u.after_pms)
                    ch.setdefault(bf.name, {})[r.id] = (node, t, spec)
                else:
                    ch.setdefault(bf.name, {})[r.id] = (None, t, spec)
                for bf2, r2 in u.rows[1:]:
                    ch.setdefault(bf2.name, {})[r2.id] = (None, t, spec)
            elif n > 0:
                if u.moved:
                    node = E.scale_ownership(u.moved[0][1], n) if n != u.moved[0][1].levels else copy.deepcopy(u.moved[0][1].node)
                    _rename_region(node, s)
                else:
                    node = E.new_block(b, self.owner_entries(t, b, s, n), [])
                if u.after_pms:
                    E.set_pms(node, u.after_pms)
                bf, ci = self.containers[(s, t)]
                ins.setdefault(bf.name, {}).setdefault(ci, []).append((node, t, spec))
        if self.merge_src:
            bf, first, outer = self.merge_src
            node = outer if outer is not None else first
            text = bf.text
            start = text.rfind("\n", 0, node.node.start) + 1
            end = text.find("\n", node.node.end - 1)
            raw.setdefault(bf.name, []).append((start, len(text) if end < 0 else end + 1, ""))
        return ch, ins, raw

    def deltas(self):
        """{tag: {building: after - save levels}}."""
        out = collections.defaultdict(lambda: collections.defaultdict(int))
        for u in self.units.values():
            d = u.after - u.base_levels
            if d:
                out[u.key[0]][u.key[2]] += d
        return out

    def jobs_per_level(self, building, pms):
        tot = 0.0
        for g in self.blds.get(building, []):
            act = next((p for p in pms if p in self.groups.get(g, [])), None) or G.default_pm(self.groups.get(g, []))
            tot += self.pms.get(act, {}).get("jobs", 0.0)
        return tot


def _rename_region(node: Node, state: str):
    def walk(n):
        if n.kind == "block":
            for c in n.value:
                if c.key == "region" and c.kind == "scalar":
                    c.value = f'"{state}"'
                walk(c)
    walk(node)


# ---------- prediction and report ----------
OIL_PRICE_BASE = 40.0


def _rates(goods, good):
    """Per-level weekly input and output of `good` by (tag, building) from the save, and world fallbacks."""
    per, world = {}, collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for t, bs in goods.items():
        for b, x in bs.items():
            if x["levels"] <= 0:
                continue
            i, o = x["in"].get(good, 0.0), x["out"].get(good, 0.0)
            per[(t, b)] = (i / x["levels"], o / x["levels"])
            w = world[b]
            w[0] += i
            w[1] += o
            w[2] += x["levels"]
    fb = {b: (w[0] / w[2], w[1] / w[2]) for b, w in world.items() if w[2]}
    return per, fb


def analyse(C, model, goods, ref, pack=None, regions=None):
    deltas = C.deltas()
    # the save may hold fewer levels than history (the AI downsized); a removal cannot take out more than the save has
    for t, d in deltas.items():
        for b, v in list(d.items()):
            have = goods.get(t, {}).get(b, {}).get("levels", 0.0)
            if v < 0 and -v > have:
                d[b] = -have
    res = {"tags": {}, "types": collections.Counter(), "types_region": collections.defaultdict(collections.Counter)}
    reg_of = {}
    if regions:
        for line in open(regions, encoding="utf-8"):
            if ":" in line:
                r, tags = line.split(":", 1)
                for t in tags.split():
                    reg_of[t] = r.strip()
    packd = {}
    if pack:
        import json
        for t in set(deltas) | set(ref):
            p = os.path.join(pack, f"{t}.json")
            if os.path.exists(p):
                packd[t] = json.load(open(p))
    for t, d in C.deltas().items():
        for b, v in d.items():
            res["types"][(b, "removed" if v < 0 else "added")] += abs(v)
            res["types_region"][reg_of.get(t, "other")][(b, "removed" if v < 0 else "added")] += abs(v)
    # jobs per unit, before (current PMs) and after
    jobs = collections.defaultdict(lambda: [0.0, 0.0, 0.0])   # positions removed, added, employed freed
    for u in C.units.values():
        t, s, b = u.key
        d = u.after - u.base_levels
        if not d:
            continue
        src = u.rows[0][1] if u.rows else (u.moved[0][1] if u.moved else None)
        jpl = C.jobs_per_level(b, u.after_pms or (src.pms if src else []))
        if d < 0:
            jobs[t][0] += -d * jpl
            staff = packd.get(t, {}).get("buildings", {}).get(b, {}).get("staffing_ratio")
            jobs[t][2] += -d * jpl * (staff if staff is not None else 1.0)
        else:
            jobs[t][1] += d * jpl
    oil = _rates(goods, "oil")
    fuel = _rates(goods, "refined_fuel")

    def flow(rates, t, b, n):
        per, fb = rates
        i, o = per.get((t, b), fb.get(b, (0.0, 0.0)))
        return n * i, n * o
    tot = {"oil": [0.0, 0.0, 0.0, 0.0], "refined_fuel": [0.0, 0.0, 0.0, 0.0]}   # demand0, supply0, demand1, supply1
    for g, rates in (("oil", oil), ("refined_fuel", fuel)):
        for t, bs in goods.items():
            if "~" in t:
                continue
            for b, x in bs.items():
                tot[g][0] += x["in"].get(g, 0.0)
                tot[g][1] += x["out"].get(g, 0.0)
        tot[g][2], tot[g][3] = tot[g][0], tot[g][1]
    for t in set(goods) | set(deltas):
        c = res["tags"].setdefault(t, {})
        for g, rates in (("oil", oil), ("refined_fuel", fuel)):
            dem = sum(x["in"].get(g, 0.0) for x in goods.get(t, {}).values())
            sup = sum(x["out"].get(g, 0.0) for x in goods.get(t, {}).values())
            dd = ds = 0.0
            for b, v in deltas.get(t, {}).items():
                if b == "building_combustion_plant":
                    # power-plant level changes come from the coal swap (counted below) or the CZH merge (coal-fired)
                    continue
                i, o = flow(rates, t, b, v)
                dd += i
                ds += o
            c[g] = (dem, sup, dem + dd, sup + ds)
            tot[g][2] += dd
            tot[g][3] += ds
    # the power-plant PM swap: refined fuel out of the demand, coal into it (at the tag's measured fuel per level)
    swap = collections.defaultdict(lambda: [0.0, 0.0, 0.0])    # tag: [oil-fired levels before, swapped, swapped after]
    for u in C.units.values():
        t, s, b = u.key
        if b != "building_combustion_plant" or not u.rows:
            continue
        pms0 = u.rows[0][1].pms
        if "pm_oil_fired_plant" in pms0:
            swap[t][0] += u.base_levels
            if u.after_pms and "pm_oil_fired_plant" not in u.after_pms:
                swap[t][1] += u.base_levels
                swap[t][2] += u.after
    res["power_swap"] = {}
    coal_add = 0.0
    for t, (n0, n1, n2) in swap.items():
        if not n1:
            continue
        fin = goods.get(t, {}).get("building_combustion_plant", {}).get("in", {}).get("refined_fuel", 0.0)
        dfuel = fin * n1 / n0 if n0 else 0.0
        dcoal = dfuel * 30.0 / 35.0 * n2 / n1      # coal per level / fuel per level, on the scaled levels
        c = res["tags"].setdefault(t, {})
        f = c.get("refined_fuel")
        if f:
            c["refined_fuel"] = (f[0], f[1], f[2] - dfuel, f[3])
        tot["refined_fuel"][2] -= dfuel
        coal_add += dcoal
        res["power_swap"][t] = (n2, dfuel, dcoal)
    coal = [sum(x["in"].get("coal", 0.0) for bs in goods.values() for x in bs.values()),
            sum(x["out"].get("coal", 0.0) for bs in goods.values() for x in bs.values())]
    res["coal"] = (coal[0], coal[1], coal[0] + coal_add)
    for t in list(res["tags"]):
        c = res["tags"][t]
        m = model.c.get(t)
        if m is None:
            continue
        c["gdp0"] = m["gdp"] / 1e6
        c["gdp1"] = model.predict(t, dict(deltas.get(t, {}))) / 1e6
        c["target"] = ref.get(t, {}).get("target")
        c["low"] = ref.get(t, {}).get("gdppc", 9999) < 1000
        c["jobs"] = jobs.get(t, [0.0, 0.0, 0.0])
        pk = packd.get(t)
        if pk:
            lab = (pk.get("salaried") or 0) + (pk.get("unemployed") or 0)
            freed, new = c["jobs"][2], c["jobs"][1]
            c["unemp_pp"] = 100 * (freed - new) / lab if lab else None
            c["unemp0"] = 100 * (pk.get("unemployed") or 0) / lab if lab else None
    # base throughput: rigs and refineries at their PMs' nominal oil
    base = [0.0, 0.0, 0.0, 0.0]   # rig supply 0, refinery demand 0, rig supply 1, refinery demand 1
    for u in C.units.values():
        t, s, b = u.key
        if b not in ("building_oil_rig", "building_oil_refineries"):
            continue
        src = u.rows[0][1] if u.rows else (u.moved[0][1] if u.moved else None)
        for k, (n, pms) in enumerate(((u.base_levels, src.pms if src else []), (u.after, u.after_pms or (src.pms if src else C.new_pms(u))))):
            g = C.blds[b][0]
            act = next((p for p in pms if p in C.groups[g]), G.default_pm(C.groups[g]))
            io = C.pms[act]
            if b == "building_oil_rig":
                base[2 * k] += n * io["outputs"].get("oil", 0)
            else:
                base[2 * k + 1] += n * io["inputs"].get("oil", 0)
    p0 = model.save["market"]["prices"].get("oil", {}).get("price", OIL_PRICE_BASE)
    ex0 = (tot["oil"][0] - tot["oil"][1]) / tot["oil"][1]
    k = (p0 / OIL_PRICE_BASE - 1) / ex0 if ex0 else 0
    ex1 = (tot["oil"][2] - tot["oil"][3]) / tot["oil"][3]
    p1 = OIL_PRICE_BASE * min(1.75, max(0.25, 1 + k * ex1))
    res.update(world=tot, base=base, price=(p0, p1, k))
    return res


def markdown(C, res, header=""):
    out = [header] if header else []
    w, b, (p0, p1, k) = res["world"], res["base"], res["price"]
    out.append("## World oil balance\n")
    out.append("| | before | after |\n|---|---|---|")
    out.append(f"| crude supply, save throughput (units/wk) | {w['oil'][1]:.0f} | {w['oil'][3]:.0f} |")
    out.append(f"| crude demand, save throughput (refineries, chemical and power plants) | {w['oil'][0]:.0f} | {w['oil'][2]:.0f} |")
    out.append(f"| demand / supply | {w['oil'][0] / w['oil'][1]:.2f} | {w['oil'][2] / w['oil'][3]:.2f} |")
    out.append(f"| crude supply at base throughput (rigs x PM output) | {b[0]:.0f} | {b[2]:.0f} |")
    out.append(f"| refinery crude demand at base throughput (levels x PM input) | {b[1]:.0f} | {b[3]:.0f} |")
    out.append(f"| refinery demand / rig supply, base | {b[1] / b[0]:.2f} | {b[3] / b[2]:.2f} |")
    out.append(f"| refined fuel supply / demand, save throughput | {w['refined_fuel'][1]:.0f} / {w['refined_fuel'][0]:.0f} | "
               f"{w['refined_fuel'][3]:.0f} / {w['refined_fuel'][2]:.0f} |")
    cl = res["coal"]
    sw = res["power_swap"]
    out.append(f"| refined fuel demand moved to coal by the power-plant swap ({sum(v[0] for v in sw.values()):.0f} levels in {len(sw)} tags) | | "
               f"{sum(v[1] for v in sw.values()):.0f} |")
    out.append(f"| coal supply / demand, save throughput | {cl[1]:.0f} / {cl[0]:.0f} | {cl[1]:.0f} / {cl[2]:.0f} |")
    out.append(f"| oil price (base 40; after = calibrated guess, {k:.2f} x excess demand) | {p0:.1f} | {p1:.1f} |")
    out.append("")
    out.append("## Levels by building type\n")
    out.append("| building | removed | added |\n|---|---|---|")
    types = sorted({bb for bb, _ in res["types"]})
    for bb in sorted(types, key=lambda x: -(res["types"][(x, "removed")] + res["types"][(x, "added")])):
        out.append(f"| {bb.replace('building_', '')} | {res['types'][(bb, 'removed')]} | {res['types'][(bb, 'added')]} |")
    out.append("\n## Levels by region (removed / added)\n")
    out.append("| region | " + "oil refineries | oil rigs | other removed | other added |")
    out.append("|---|---|---|---|---|")
    for r, c in sorted(res["types_region"].items()):
        ref_ = f"-{c[('building_oil_refineries', 'removed')]} +{c[('building_oil_refineries', 'added')]}"
        rig = f"-{c[('building_oil_rig', 'removed')]} +{c[('building_oil_rig', 'added')]}"
        oth_r = sum(v for (bb, k2), v in c.items() if k2 == "removed" and bb not in ("building_oil_refineries", "building_oil_rig"))
        oth_a = sum(v for (bb, k2), v in c.items() if k2 == "added" and bb not in ("building_oil_refineries", "building_oil_rig"))
        out.append(f"| {r} | {ref_} | {rig} | {oth_r} | {oth_a} |")
    out.append("\n## Per country\n")
    out.append("GDP: model prediction (VA per level from the save; PM changes not modelled). Jobs: positions removed / "
               "added (PM employment), employed freed (removed positions x the save's staffing). Unemployment: (freed - new) "
               "over salaried + unemployed, pp. Oil and fuel: domestic supply / demand at save throughput, before -> after.\n")
    out.append("| tag | target £M | GDP £M before | after | change | ratio after | jobs removed | added | freed | unemployment now % | +pp | oil S/D before | after | fuel S/D before | after |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    rows = [(t, c) for t, c in res["tags"].items() if "gdp0" in c and (c["gdp1"] != c["gdp0"] or any(c["jobs"]))]
    for t, c in sorted(rows, key=lambda tc: -abs(tc[1]["gdp1"] - tc[1]["gdp0"])):
        o, f = c["oil"], c["refined_fuel"]
        tgt = c.get("target")
        out.append(f"| {t} | {tgt:.1f} | {c['gdp0']:.1f} | {c['gdp1']:.1f} | {c['gdp1'] - c['gdp0']:+.2f} | "
                   f"{c['gdp1'] / tgt:.2f} | {c['jobs'][0] / 1e3:.0f}k | {c['jobs'][1] / 1e3:.0f}k | {c['jobs'][2] / 1e3:.0f}k | "
                   f"{c.get('unemp0') or 0:.1f} | {c.get('unemp_pp') or 0:+.1f} | {o[1]:.0f}/{o[0]:.0f} | {o[3]:.0f}/{o[2]:.0f} | "
                   f"{f[1]:.0f}/{f[0]:.0f} | {f[3]:.0f}/{f[2]:.0f} |" if tgt else
                   f"| {t} | | {c['gdp0']:.1f} | {c['gdp1']:.1f} | {c['gdp1'] - c['gdp0']:+.2f} | | | | | | | | | | |")
    for k2, title in (("locked", "Locked (left as they are)"), ("pm_locked", "PM changes refused by a lock"),
                      ("caps", "Clipped by the map cap"), ("caps_existing", "Over the map cap already"),
                      ("no_block", "No region_state block to insert into"),
                      ("no_unpowered_pm", "Electric base PMs in unpowered states with no alternative")):
        if C.report.get(k2):
            out.append(f"\n## {title} ({len(C.report[k2])})\n")
            out.extend(f"- {x}" for x in sorted(C.report[k2]))
    return "\n".join(out) + "\n"
