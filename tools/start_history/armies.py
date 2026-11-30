"""Slice S4: 1946 armies (judge plan 2.2 "Army").

Inputs (start-audit notes):
  gen/armies.tsv   tag, real_1946_jan, real_1947_jul, persisted, source, target_levels, garrison, mix, units
                   (persisted: ground personnel in service on 1 Jan 1946 and still in service on 1 Jul 1947,
                   marines included, SWI/SWE standing force only; garrison: state:weight, the real deployment
                   inside the country's own territory; mix: tier, irregular or locked. target_levels and units
                   are written by this tool with --update-armies)
  data/            the 1946.10 observer save's data pack (summary.tsv, <TAG>.json, market.json)
  data/reference.tsv  Maddison targets (S1's basis)

Rules:
  ratio      1 barracks level per 5,000 persisted personnel, rounded up; a force of 2,500 or more gets at least
             1 level, a smaller one none (the cap below wins over that minimum)
  mix        by starting military tech tier: tier 1 60% infantry, 10% armored, 10% mechanized, 15% wartime
             artillery, 5% wartime aircraft; tier 2 70/5/5/15/5; tier 3 85% infantry, 15% artillery; tiers 4-5 all
             infantry; irregulars asymmetrical forces (largest remainder, infantry first)
  cost       per level: unit upkeep goods at the save's prices (base price for untraded goods) times the military
             cost tier (x2.5 GDP rank 1, x1.5 ranks 2-5, x0.6 GDP per head rank > 90; cwp_military_effects.txt),
             plus the barracks wages per level measured in the save (the median wage / GDP per head ratio for a
             tag without barracks). The save's military spending is exactly this sum (logistics centres carry the
             unit goods, barracks the wages).
  cap        start army cost <= 6% of the basis GDP (12% under law_mass_conscription or at war at start) and
             <= 30% of weekly income; basis = min(target x aim, game GDP) as in S1. Levels are cut and reported.
  floor cap  (--floor-data, the integrated probe's data pack) the start-force floor's own test must hold with a 10%
             margin: cwp_military_force_cost_estimate = (barracks battalions x 1,000 + ships x 800) x the cost tier
             factor (1 +1.5 GDP rank 1, +0.5 ranks 2-5, -0.4 GDP per head rank > 90, ranked in that pack) <= 0.9 x 30%
             of the pack's weekly income (cwp_military_start_floor_valid lapses above 30%). Battalions count the
             tag's locked and theatre rows, ships its fleets in common/history/military_formations. Only the tag's
             new levels are cut; a locked army that fails alone is reported (floor_ok False), not changed.
  exempt     CAP_EXEMPT tags (patron-funded, e.g. NRK) skip both caps; the floor may lapse for them at start.
  placement  garrison states by weight, capped per state by the army law's barracks max level (levies 25,
             professional and mass conscription 100, militia 50, disarmed 0) and by labour (5% of the state's
             population per 1,000 jobs, at least 1 level). Locked rows keep their levels and count toward the
             target, except theatre rows (the Dutch Indies garrisons), which are on top.
  formations one army per strategic region holding the tag's new levels (split at 40 units), hq_region that region.
             History combat units create their own barracks levels, so the tag's movable barracks rows in
             common/history/buildings are removed: the formations alone give the planned levels (vanilla never
             gives a country both). Locked rows stay; no unit is placed in a state holding a locked row.

Locked (never changed): IDS DAI VNM GRE (theatre armies), ARG (military thread), ROC PRC and every state where
they own land (Chinese Civil War thread), TIB and XIN (CCW), rows the blame rule locks (theatre garrisons,
Java enclaves). Writes common/history/military_formations/cwp_1946_armies_<group>.txt and removes the sized tags'
movable barracks rows from common/history/buildings.
"""
from __future__ import annotations

import csv
import glob
import json
import math
import os
import re
import statistics

from .parse import parse_tree
from . import locks as L
from . import rules as R

BARRACK = "building_barrack"
PER_LEVEL = 5000
MIN_FORCE = 2500
GDP_SHARE, GDP_SHARE_WAR, INCOME_SHARE = 0.06, 0.12, 0.30
# cwp_military_force_cost_estimate (common/script_values/cwp_military_values.txt) and the 30% of total_income at which
# cwp_military_start_floor_valid lapses; S4 keeps 10% under it
FLOOR_BATTALION, FLOOR_SHIP, FLOOR_SHARE, FLOOR_MARGIN = 1000, 800, 0.30, 0.9
# tags whose start army is paid by a patron, not their own budget: no GDP/income cap and no floor cap (the floor
# may lapse for them at start; that is accepted)
CAP_EXEMPT = {
    "NRK": "Soviet-funded army (coordinator, 27 Nov; docs/agents/areas/korea.md): the Korea JE's Soviet aid builds it up",
}
LABOUR_SHARE = 0.05            # of the state's population, 1,000 jobs a level
LOCKED_TAGS = {"IDS", "DAI", "VNM", "GRE", "ARG", "ROC", "PRC", "TIB", "XIN"}
CCW_TAGS = ("ROC", "PRC")
# blame commits whose rows are theatre garrisons: kept on top of the tag's own target
THEATRE_COMMITS = ("1439df5bd", "06e9d5746", "6602f168b", "6139c25a1", "a9f78f4c7", "e9a16ce96")

INF, ARM, MECH = "combat_unit_type_infantry_brigade", "combat_unit_type_armored_brigade", "combat_unit_type_mechanized_brigade"
ART, AIR, ASYM = "combat_unit_type_wartime_artillery", "combat_unit_type_wartime_aircraft", "combat_unit_type_asymmetrical_forces"
TYPE_ORDER = [INF, ASYM, ARM, MECH, ART, AIR]
PRIORITY = [INF, ASYM, ART, ARM, MECH, AIR]   # largest-remainder tie-break: infantry first
MIX = {
    1: {INF: 0.60, ARM: 0.10, MECH: 0.10, ART: 0.15, AIR: 0.05},
    2: {INF: 0.70, ARM: 0.05, MECH: 0.05, ART: 0.15, AIR: 0.05},
    3: {INF: 0.85, ART: 0.15},
    4: {INF: 1.0},
    5: {INF: 1.0},
    "irregular": {ASYM: 1.0},
}
LAW_CAP = {"law_peasant_levies": 25, "law_professional_army": 100, "law_national_militia": 50,
           "law_mass_conscription": 100, "law_disarmed_nation": 0}
ARMY_LAWS = tuple(LAW_CAP)
GROUPS = {
    "europe": "western_europe southern_europe central_europe northern_europe eastern_europe balkans russia",
    "americas": "atlantic_coast pacific_coast great_plains canada central_america gran_colombia andes brazil la_plata",
    "asia_pacific": "oceania indonesia indochina northeast_asia south_china north_china south_india north_india "
                    "central_asia siberia far_east manchuria himalayas",
    "africa_middle_east": "near_east nile_basin southern_africa greater_persia north_africa east_africa west_africa "
                          "central_africa equatorial_africa sahel arabia persia",
}
GROUP_OF = {"region_" + r: g for g, rs in GROUPS.items() for r in rs.split()}
FORMATION_MAX = 40          # units per history formation: larger regions are split by state
OUT_DIR = os.path.join("common", "history", "military_formations")


def _read(p):
    return open(p, encoding="utf-8-sig").read()


def _tsv(path):
    with open(os.path.expanduser(path), encoding="utf-8") as f:
        lines = [l for l in f if l.strip() and not l.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t"))


def _find(nodes, key):
    for n in nodes:
        if n.key == key:
            return n
    return None


# ---- mod and vanilla databases ----

def unit_types(root="."):
    """{key: {group, techs, goods {good: n}}} from common/combat_unit_types."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "common/combat_unit_types/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind != "block" or not n.key.startswith("combat_unit_type_"):
                continue
            g = _find(n.value, "group")
            ut = _find(n.value, "unlocking_technologies")
            up = _find(n.value, "upkeep_modifier")
            goods = {}
            for c in (up.value if up and up.kind == "block" else []):
                m = re.match(r"goods_input_(\w+)_add", c.key)
                if m:
                    goods[m.group(1)] = float(c.value)
            out[n.key] = {"group": g.value if g else None,
                          "techs": list(ut.value) if ut and ut.kind == "list" else [], "goods": goods}
    return out


def formation_counts(root="."):
    """({tag: ships}, {tag: army units outside S4's own cwp_1946_armies files}) from common/history/military_formations."""
    ships, units = {}, {}
    for p in sorted(glob.glob(os.path.join(root, OUT_DIR, "*.txt"))):
        own = os.path.basename(p).startswith("cwp_1946_armies_")
        for top in parse_tree(_read(p)):
            for c in (top.value if top.kind == "block" else []):
                if c.kind != "block" or not c.key.startswith("c:"):
                    continue
                for f in c.value:
                    if f.key != "create_military_formation" or f.kind != "block":
                        continue
                    for x in f.value:
                        if x.key not in ("ship", "combat_unit") or x.kind != "block":
                            continue
                        cnt = _find(x.value, "count")
                        n = int(cnt.value) if cnt else 1
                        if x.key == "ship":
                            ships[c.key[2:]] = ships.get(c.key[2:], 0) + n
                        elif not own:
                            units[c.key[2:]] = units.get(c.key[2:], 0) + n
    return ships, units


def strategic_regions(root=".", vanilla=None):
    """{state: region} and the set of region keys; mod files override vanilla's by file name."""
    files = {}
    if vanilla:
        for p in glob.glob(os.path.join(vanilla, "common/strategic_regions/*.txt")):
            files[os.path.basename(p)] = p
    for p in glob.glob(os.path.join(root, "common/strategic_regions/*.txt")):
        files[os.path.basename(p)] = p
    st, regions = {}, set()
    for p in files.values():
        for n in parse_tree(_read(p)):
            if n.kind != "block":
                continue
            regions.add(n.key)
            s = _find(n.value, "states")
            for x in (s.value if s and s.kind == "list" else []):
                st[x] = n.key
    return st, regions


def country_setup(root="."):
    """{tag: {tier, techs, law}}: the military tier effect, single techs and the army law (package or explicit)."""
    eff = _read(os.path.join(root, "common/scripted_effects/00_starting_inventions.txt"))
    tiers = {}
    for m in re.finditer(r"^(effect_starting_\w+_technologies_tier_\d)\s*=\s*\{(.*?)^\}", eff, re.M | re.S):
        tiers[m.group(1)] = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", m.group(2)))
    pk = _read(os.path.join(root, "common/scripted_effects/00_starting_law_packages.txt"))
    pkg_law = {}
    for m in re.finditer(r"^(effect_starting_laws_\w+)\s*=\s*\{(.*?)^\}", pk, re.M | re.S):
        laws = [l for l in re.findall(r"activate_law\s*=\s*law_type:(\w+)", m.group(2)) if l in ARMY_LAWS]
        if laws:
            pkg_law[m.group(1)] = laws[-1]
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/countries/*.txt")):
        t = _read(p)
        tag = os.path.basename(p).split(" ")[0]
        techs = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", t))
        tier = None
        for e in re.findall(r"(effect_starting_\w+_technologies_tier_\d)\s*=\s*yes", t):
            techs |= tiers.get(e, set())
            if "military" in e:
                tier = int(e[-1])
        law = None
        # package first, then explicit activate_law lines in file order (a later line overrides)
        for m in re.finditer(r"(effect_starting_laws_\w+)\s*=\s*yes|activate_law\s*=\s*law_type:(\w+)", t):
            if m.group(1) and m.group(1) in pkg_law:
                law = pkg_law[m.group(1)]
            elif m.group(2) in ARMY_LAWS:
                law = m.group(2)
        out[tag] = {"tier": tier, "techs": techs, "law": law}
    return out


def wars_at_start(root="."):
    """Tags in a history diplomatic play with war = yes (initiator, target country or target state owner)."""
    out = set()
    for p in glob.glob(os.path.join(root, "common/history/diplomatic_plays/*.txt")):
        for top in parse_tree(_read(p)):
            for c in (top.value if top.kind == "block" else []):
                if c.kind != "block" or not c.key.startswith("c:"):
                    continue
                for play in c.value:
                    if play.key != "create_diplomatic_play" or play.kind != "block":
                        continue
                    f = {x.key: x.value for x in play.value if x.kind == "scalar"}
                    if f.get("war") != "yes":
                        continue
                    out.add(c.key[2:])
                    if "target_country" in f:
                        out.add(f["target_country"].split(":")[-1])
                    m = re.search(r"region_state:(\w+)", f.get("target_state", ""))
                    if m:
                        out.add(m.group(1))
    return out


# ---- the plan ----

def largest_remainder(n, shares, order=PRIORITY):
    raw = {k: n * v for k, v in shares.items()}
    base = {k: int(math.floor(v + 1e-9)) for k, v in raw.items()}
    left = n - sum(base.values())
    for k in sorted(raw, key=lambda k: (-round(raw[k] - base[k], 9), order.index(k)))[:left]:
        base[k] += 1
    return {k: v for k, v in base.items() if v}


def interleave(counts):
    """A sequence of unit types with each type spread evenly (so every region gets a share of the mix)."""
    n = sum(counts.values())
    keyed = []
    for t, c in counts.items():
        for i in range(c):
            keyed.append(((i + 0.5) / c, TYPE_ORDER.index(t), t))
    return [t for _, _, t in sorted(keyed)][:n]


class Armies:
    def __init__(self, root, files, armies, data_dir, reference, vanilla=None, blame_rev=None, floor_data=None):
        self.root, self.files, self.rows_in = root, files, armies
        self.data_dir = os.path.expanduser(data_dir)
        self.ref = reference
        self.ut = unit_types(root)
        self.sr, self.regions = strategic_regions(root, vanilla)
        self.setup = country_setup(root)
        self.war = wars_at_start(root)
        self.owners = R.state_types(root)
        self.pops = R.state_pops(root)
        self.blame = L.Blame(root, blame_rev)
        self.locks, self.overrides = L.load_locks(), L.load_overrides()
        self.summary = {r["tag"]: r for r in _tsv(os.path.join(self.data_dir, "summary.tsv"))}
        gdp = sorted(self.summary.values(), key=lambda r: -float(r["gdp_M"]))
        self.gdp_rank = {r["tag"]: i + 1 for i, r in enumerate(gdp)}
        pc = sorted(self.summary.values(), key=lambda r: -float(r["gdp_pc"]))
        self.pc_rank = {r["tag"]: i + 1 for i, r in enumerate(pc)}
        mk = json.load(open(os.path.join(self.data_dir, "market.json")))
        self.price = {g: v["price"] for g, v in mk["prices"].items()}
        from tools.econ_bench.sectors import goods_list
        for g, base in goods_list(root):
            if base is not None:
                self.price.setdefault(g, base)
        self.packs = {}
        for t in self.summary:
            p = os.path.join(self.data_dir, f"{t}.json")
            if os.path.exists(p):
                self.packs[t] = json.load(open(p))
        self.ccw_states = {s for (s, t) in self.owners if t in CCW_TAGS}
        self.wage_ratio = self._wage_ratio()
        self.errors, self.warnings = [], []
        # the start-force floor's test, on the integrated probe's income and ranks
        self.floor = None
        if floor_data:
            fs = {r["tag"]: r for r in _tsv(os.path.join(os.path.expanduser(floor_data), "summary.tsv"))}
            g = sorted(fs.values(), key=lambda r: -float(r["gdp_M"]))
            pc = sorted(fs.values(), key=lambda r: -float(r["gdp_pc"]))
            self.floor = {"income": {t: float(r["income_wk"]) for t, r in fs.items()},
                          "gdp_rank": {r["tag"]: i + 1 for i, r in enumerate(g)},
                          "pc_rank": {r["tag"]: i + 1 for i, r in enumerate(pc)}}
        self.ships, self.extra_units = formation_counts(root)

    # ---- costs ----

    def tier(self, tag):
        r = self.gdp_rank.get(tag)
        if r == 1:
            return 2.5, "rank 1"
        if r is not None and r <= 5:
            return 1.5, f"rank {r}"
        if self.pc_rank.get(tag, 0) > 90:
            return 0.6, f"per-head rank {self.pc_rank[tag]}"
        return 1.0, f"rank {r}"

    def floor_factor(self, tag):
        """cwp_military_cost_tier_factor at game start (cwp_military_cost_tier_update), on the floor pack's ranks."""
        r = self.floor["gdp_rank"].get(tag)
        if r == 1:
            return 2.5
        if r is not None and r <= 5:
            return 1.5
        if self.floor["pc_rank"].get(tag, 0) > 90:
            return 0.6
        return 1.0

    def floor_cost(self, tag, battalions):
        """cwp_military_force_cost_estimate with this many barracks battalions and the tag's fleet."""
        return (battalions * FLOOR_BATTALION + self.ships.get(tag, 0) * FLOOR_SHIP) * self.floor_factor(tag)

    def floor_test(self, p):
        """Fill p's floor fields for its final levels: estimate, income share, ok at the 10% margin."""
        tag = p["tag"]
        if not self.floor or tag not in self.floor["income"]:
            p["floor_ok"] = None
            return
        inc = self.floor["income"][tag]
        est = self.floor_cost(tag, p.get("battalions", p["levels"]))
        p.update(floor_income=inc, floor_factor=self.floor_factor(tag), floor_ships=self.ships.get(tag, 0),
                 floor_est=est, floor_pct=est / inc if inc > 0 else None,
                 floor_ok=est <= FLOOR_MARGIN * FLOOR_SHARE * inc)

    def goods(self, utype):
        return sum(q * self.price.get(g, 0.0) for g, q in self.ut[utype]["goods"].items())

    def _measured_wage(self, tag):
        b = self.packs.get(tag, {}).get("buildings", {}).get(BARRACK)
        if b and b.get("levels", 0) >= 3 and b.get("profit_weekly", 0) < 0:
            return -b["profit_weekly"] / b["levels"]
        return None

    def _wage_ratio(self):
        xs = []
        for t, p in self.packs.items():
            w = self._measured_wage(t)
            if w and p.get("gdp_per_capita"):
                xs.append(w / p["gdp_per_capita"])
        return statistics.median(xs) if xs else 0.0

    def wage(self, tag):
        w = self._measured_wage(tag)
        if w is not None:
            return w, "measured"
        return self.wage_ratio * (self.packs.get(tag, {}).get("gdp_per_capita") or 0.0), "estimated"

    def cost(self, tag, counts):
        mult, _ = self.tier(tag)
        w, _ = self.wage(tag)
        return sum(n * (mult * self.goods(t) + w) for t, n in counts.items())

    # ---- per tag ----

    def mix(self, tag, row, n):
        if n <= 0:
            return {}
        key = "irregular" if row["mix"] == "irregular" else (self.setup.get(tag, {}).get("tier") or 5)
        return largest_remainder(n, MIX[key])

    def default_type(self, tag):
        """The type the engine gives a barracks level without a history unit: the last unlocked type of the
        default frontline group (infantry for every 1946 tier)."""
        techs = self.setup.get(tag, {}).get("techs", set())
        last = None
        for k, v in self.ut.items():
            if v["group"] == "combat_unit_group_frontline_brigades" and (not v["techs"] or set(v["techs"]) & techs):
                last = k
        return last or INF

    def rows_for(self, tag):
        return [(bf, r) for bf in self.files for r in bf.rows if r.building == BARRACK and r.owner == tag]

    def classify(self, tag):
        """(locked [(bf, r, why, theatre)], movable [(bf, r)])."""
        locked, movable = [], []
        for bf, r in self.rows_for(tag):
            if tag in LOCKED_TAGS:
                locked.append((bf, r, "tag locked", False))
                continue
            if r.state in self.ccw_states:
                locked.append((bf, r, "CCW state", False))
                continue
            ok, mode, why = L.check(bf, r, self.blame, self.locks, self.overrides, "S4")
            if mode == "floor":
                ok, why = False, f"floor: {why}"
            if not ok or not r.canonical:
                commits = self.blame.row_commits(bf, r)
                theatre = any(c.startswith(x) for c in commits for x in THEATRE_COMMITS)
                locked.append((bf, r, why or "not canonical", theatre))
                continue
            movable.append((bf, r))
        return locked, movable

    def plan(self):
        out = {}
        for row in self.rows_in:
            tag = row["tag"]
            p = {"tag": tag, "row": row, "notes": []}
            out[tag] = p
            if row["mix"] == "locked" or tag in LOCKED_TAGS:
                p["locked_tag"] = True
                p["before"] = sum(r.levels for _, r in self.rows_for(tag))
                p["levels"] = p["before"]
                # battalions at start: its barracks rows plus the units of other threads' formation files (CCW)
                p["battalions"] = p["before"] + self.extra_units.get(tag, 0)
                self.floor_test(p)
                continue
            pers = int(row["persisted"])
            p["target"] = 0 if pers < MIN_FORCE else math.ceil(pers / PER_LEVEL)
            locked, movable = self.classify(tag)
            p["before"] = sum(r.levels for _, r in self.rows_for(tag))
            p["before_states"] = {}
            for _, r in self.rows_for(tag):
                p["before_states"][r.state] = p["before_states"].get(r.state, 0) + r.levels
            p["locked"] = [(r.state, r.levels, why, th) for _, r, why, th in locked]
            lk_count = sum(r.levels for _, r, _, th in locked if not th)
            lk_theatre = sum(r.levels for _, r, _, th in locked if th)
            p["locked_levels"], p["theatre_levels"] = lk_count, lk_theatre
            want = max(0, p["target"] - lk_count)
            s = self.summary.get(tag)
            ref = self.ref.get(tag)
            setup = self.setup.get(tag, {})
            p["tier_mil"] = setup.get("tier")
            p["law"] = setup.get("law")
            p["at_war"] = tag in self.war
            mult, why = self.tier(tag)
            p["cost_mult"], p["cost_tier"] = mult, why
            p["wage"], p["wage_src"] = self.wage(tag)
            if s is None or ref is None:
                p["notes"].append("not in the 1946.10 save or reference: no cap applied")
                gdp_game, income, basis = None, None, None
            else:
                gdp_game = float(s["gdp_M"])
                income = float(s["income_wk"])
                low = ref["gdppc"] < R.LOW_GDPPC
                aim = R.AIM.get(tag, 0.75 if low else 1.0)
                basis = min(ref["target"] * aim, gdp_game)
            p.update(gdp_game=gdp_game, income=income, basis=basis)
            share = GDP_SHARE_WAR if (p["law"] == "law_mass_conscription" or p["at_war"]) else GDP_SHARE
            p["gdp_share"] = share
            lk_units = {self.default_type(tag): lk_count + lk_theatre} if lk_count + lk_theatre else {}
            p["locked_cost"] = self.cost(tag, lk_units)
            n = want
            exempt = CAP_EXEMPT.get(tag)
            if exempt:
                p["notes"].append(f"cap exempt: {exempt}")
            if basis is not None and not exempt:
                cap = min(share * basis * 1e6 / 52, INCOME_SHARE * income)
                p["cap"] = cap
                p["cap_by"] = "GDP" if share * basis * 1e6 / 52 <= INCOME_SHARE * income else "income"
                while n > 0 and self.cost(tag, self.mix(tag, row, n)) + p["locked_cost"] > cap:
                    n -= 1
                if n < want:
                    p["cut"] = f"{want} -> {n} ({p['cap_by']} cap)"
            if self.floor and exempt:
                pass
            elif self.floor and tag in self.floor["income"]:
                fcap = FLOOR_MARGIN * FLOOR_SHARE * self.floor["income"][tag]
                n0 = n
                extra = self.extra_units.get(tag, 0)      # units of other threads' formation files
                while n > 0 and self.floor_cost(tag, n + lk_count + lk_theatre + extra) > fcap:
                    n -= 1
                if n < n0:
                    p["cut"] = (p["cut"] + "; " if p.get("cut") else "") + f"{n0} -> {n} (floor cap)"
                    p["cap_by"] = "floor"
            elif self.floor:
                p["notes"].append("not in the floor pack: no floor cap applied")
            if setup.get("law") == "law_disarmed_nation" and n:
                p["notes"].append("law_disarmed_nation: barracks max level 0, no levels placed")
                n = 0
            p["want"], p["new"] = want, n
            p["units"] = self.mix(tag, row, n)
            total_units = dict(p["units"])
            for k, v in lk_units.items():
                total_units[k] = total_units.get(k, 0) + v
            p["weekly_cost"] = self.cost(tag, p["units"]) + p["locked_cost"]
            p["pct_gdp"] = p["weekly_cost"] * 52 / (basis * 1e6) if basis else None
            p["pct_income"] = p["weekly_cost"] / income if income else None
            p["levels"] = n + lk_count + lk_theatre
            self.place(p, locked, movable)
            p["battalions"] = p["levels"] + self.extra_units.get(tag, 0)
            self.floor_test(p)
        return out

    def place(self, p, locked, movable):
        tag, row = p["tag"], p["row"]
        n = p["new"]
        law_cap = LAW_CAP.get(p["law"], 100)
        locked_here = {}
        for _, r, _, _ in locked:
            locked_here[r.state] = locked_here.get(r.state, 0) + r.levels
        weights = {}
        for part in filter(None, row["garrison"].split(",")):
            st, w = part.split(":")
            weights["STATE_" + st.strip()] = float(w)
        caps = {}
        for s in list(weights):
            if (s, tag) not in self.owners:
                self.errors.append(f"{tag}: garrison {s} is not owned by {tag}")
                del weights[s]
                continue
            if s in self.ccw_states:
                self.errors.append(f"{tag}: garrison {s} is a CCW state")
                del weights[s]
                continue
            lab = max(1, int(self.pops.get((s, tag), 0) * LABOUR_SHARE / 1000))
            if locked_here.get(s):
                # formation units there would sit on top of a locked buildings barracks row: keep them apart
                self.warnings.append(f"{tag}: garrison {s} holds a locked barracks row; no formation units placed there")
                caps[s] = 0
                continue
            caps[s] = max(0, min(law_cap, lab))
        if n and not weights:
            self.errors.append(f"{tag}: {n} levels and no garrison states")
        alloc = {s: 0 for s in weights}
        left = n
        active = {s: w for s, w in weights.items() if caps[s] > 0}
        while left > 0 and active:
            ws = sum(active.values())
            raw = {s: left * w / ws for s, w in active.items()}
            full = [s for s in active if alloc[s] + raw[s] >= caps[s]]
            if full:
                for s in full:
                    left -= caps[s] - alloc[s]
                    alloc[s] = caps[s]
                    del active[s]
                continue
            base = {s: int(v) for s, v in raw.items()}
            for s in sorted(raw, key=lambda s: (-(raw[s] - base[s]), -weights[s]))[:left - sum(base.values())]:
                base[s] += 1
            for s, v in base.items():
                alloc[s] += v
            left = 0
        if left > 0:
            self.warnings.append(f"{tag}: {left} levels unplaced (law or labour caps in its garrison states)")
            p["new"] -= left
            p["levels"] -= left
            p["units"] = self.mix(tag, row, p["new"])
            p["weekly_cost"] = self.cost(tag, p["units"]) + p["locked_cost"]
            p["pct_gdp"] = p["weekly_cost"] * 52 / (p["basis"] * 1e6) if p["basis"] else None
            p["pct_income"] = p["weekly_cost"] / p["income"] if p["income"] else None
        p["alloc"] = {s: v for s, v in alloc.items() if v}
        # typed units per state: deal the interleaved mix over the states, grouped by strategic region
        slots = []
        for s in sorted(p["alloc"], key=lambda s: (self.sr.get(s, ""), -p["alloc"][s], s)):
            slots += [s] * p["alloc"][s]
        seq = interleave(p["units"])
        per = {}
        for s, t in zip(slots, seq):
            per.setdefault(s, {}).setdefault(t, 0)
            per[s][t] += 1
        p["per_state"] = per
        by_reg = {}
        for s, d in per.items():
            reg = self.sr.get(s)
            if reg is None:
                self.errors.append(f"{tag}: {s} has no strategic region")
                continue
            by_reg.setdefault(reg, {})[s] = d
        # one army per strategic region, split by state into armies of at most FORMATION_MAX units
        forms = []
        for reg in sorted(by_reg, key=lambda r: -sum(sum(d.values()) for d in by_reg[r].values())):
            cur, n = {}, 0
            for s in sorted(by_reg[reg], key=lambda s: (-sum(by_reg[reg][s].values()), s)):
                k = sum(by_reg[reg][s].values())
                if cur and n + k > FORMATION_MAX:
                    forms.append((reg, cur))
                    cur, n = {}, 0
                cur[s] = by_reg[reg][s]
                n += k
            if cur:
                forms.append((reg, cur))
        p["formations"] = forms
        p["movable"] = movable

    # ---- validation ----

    def validate(self, plans):
        for tag, p in plans.items():
            if p.get("locked_tag"):
                continue
            techs = self.setup.get(tag, {}).get("techs", set())
            for t in p["units"]:
                if t not in self.ut:
                    self.errors.append(f"{tag}: unit type {t} not in common/combat_unit_types")
                    continue
                need = self.ut[t]["techs"]
                if need and not (set(need) & techs):
                    self.errors.append(f"{tag}: {t} needs {need}, not in its starting techs")
            for reg, _ in p["formations"]:
                if reg not in self.regions:
                    self.errors.append(f"{tag}: {reg} is not a strategic region")
            for s, n in p["alloc"].items():
                if sum(p["per_state"].get(s, {}).values()) != n:
                    self.errors.append(f"{tag}: {s} units {sum(p['per_state'].get(s, {}).values())} != levels {n}")
        return not self.errors

    # ---- edits ----

    def changes(self, plans):
        """Barracks rows to remove. History combat units in military_formations create their own barracks levels
        (vanilla gives a country barracks from buildings history or from formations, never both; a 2026-11-26 smoke
        run of the first S4 build started RUS at 1,119 levels for 560 planned). So every movable barracks row of a
        sized tag goes, and the formations alone produce its levels. Locked rows stay as they are."""
        changes = {}
        for tag, p in sorted(plans.items()):
            if p.get("locked_tag"):
                continue
            spec = f"S4 army persisted={p['row']['persisted']} target={p['target']} levels={p['levels']}"
            for bf, r in p["movable"]:
                changes.setdefault(bf.name, {})[r.id] = (None, tag, spec)
        return changes, {}

    def formations(self, plans):
        groups = {}
        for tag in sorted(plans):
            p = plans[tag]
            if p.get("locked_tag") or not p.get("formations"):
                continue
            first = p["formations"][0][0]
            groups.setdefault(GROUP_OF.get(first, "other"), []).append(p)
        out = {}
        for g, ps in sorted(groups.items()):
            L_ = ["# Cold War Project: 1946 armies (start-situation slice S4), generated by tools/start_history s4.",
                  "# One barracks level per 5,000 ground personnel of the force in service on 1 Jan 1946 and still in",
                  "# service on 1 Jul 1947, within each country's affordability cap; the unit mix follows the starting",
                  "# military tech tier (docs/agents/areas/start-situation.md, \"Armies\"). Each unit creates its own",
                  "# barracks level, so these countries have no barracks in common/history/buildings except locked rows.",
                  "# Edit the start-audit armies.tsv and regenerate instead of editing this file.", "", "MILITARY_FORMATIONS = {"]
            for p in ps:
                L_.append(f"\tc:{p['tag']} ?= {{")
                for i, (reg, sts) in enumerate(p["formations"]):
                    if i:
                        L_.append("")
                    L_ += ["\t\tcreate_military_formation = {", "\t\t\ttype = army", f"\t\t\thq_region = sr:{reg}"]
                    for s in sts:
                        for t in TYPE_ORDER:
                            c = sts[s].get(t)
                            if c:
                                L_ += ["", "\t\t\tcombat_unit = {", f"\t\t\t\ttype = unit_type:{t}",
                                       f"\t\t\t\tstate_region = s:{s}", f"\t\t\t\tcount = {c}", "\t\t\t}"]
                    L_.append("\t\t}")
                L_.append("\t}")
                L_.append("")
            if L_[-1] == "":
                L_.pop()
            L_.append("}")
            out[f"cwp_1946_armies_{g}.txt"] = "\n".join(L_) + "\n"
        return out

    def update_rows(self, plans):
        out = []
        short = {INF: "inf", ARM: "armd", MECH: "mech", ART: "art", AIR: "air", ASYM: "irr"}
        for r in self.rows_in:
            rr = dict(r)
            p = plans[r["tag"]]
            if p.get("locked_tag"):
                rr["target_levels"] = "locked"
                rr["units"] = f"{p['levels']} (locked)"
            else:
                rr["target_levels"] = str(p["target"])
                u = " ".join(f"{short[t]} {p['units'][t]}" for t in TYPE_ORDER if p["units"].get(t))
                extra = ""
                if p["locked_levels"] or p["theatre_levels"]:
                    extra = f" + {p['locked_levels'] + p['theatre_levels']} locked"
                rr["units"] = (u or "0") + extra
            out.append(rr)
        return out


COLS = ["tag", "real_1946_jan", "real_1947_jul", "persisted", "source", "target_levels", "garrison", "mix", "units"]


def write_armies(path, rows):
    path = os.path.expanduser(path)
    head = [l for l in open(path, encoding="utf-8") if l.startswith("#")]
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(head)
        f.write("\t".join(COLS) + "\n")
        for r in rows:
            f.write("\t".join(r.get(c, "") or "" for c in COLS) + "\n")


def write_bom(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(b"\xef\xbb\xbf" + text.encode("utf-8"))
