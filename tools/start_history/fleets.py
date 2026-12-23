"""Slice S3: 1946 fleets and coastal naval administration (judge plan 2.2 "Navy").

Inputs (start-audit notes, gen/):
  navies.tsv       tag, fleet, hq_region, class, real_count, source, game_type, game_count
                   (one row per fleet and real ship class; the last two columns are written by this tool)
  naval_bases.tsv  tag, state, weight, base: the real main bases that get the naval administration
  fleet_names.tsv  tag, fleet, name: loc for cwp_mf_<tag>_<fleet>

Rules:
  eligible   ships in commission on 1 Jan 1946 and still active on 1 Jul 1947 (applied in navies.tsv)
  ratio      game:real 1:1 carriers, battleships, cruisers; 1:2 destroyers, submarines; 1:4 frigates/sloops/DEs and
             corvettes/minesweepers/small craft; 1:10 landing ships, troopships, replenishment ships. Per country and
             class, round half up; then split over the country's fleets by largest remainder of real counts.
  upkeep     0.006 x construction goods per week at base prices (docked: half), times the military cost tier
             (x2.5 GDP rank 1, x1.5 ranks 2-5, x0.6 GDP per head rank > 90; cwp_military_effects.txt)
  cap        at-sea upkeep <= 1.5% of GDP (1946.10 save) and <= 50% of the weekly surplus left after S1's
             construction; escorts and corvettes are trimmed first, then submarines, then cruisers, then the other
             types, destroyers last
  sailors    naval administration = ceil(1.1 x crew / 1,000), only at the tag's bases in naval_bases.tsv (coastal
             states), split by weight with a labour cap of 5% of the state's population per 1,000 jobs; every other
             movable naval administration row of the tag goes. Tags without a fleet keep none.

Writes common/history/military_formations/cwp_1946_fleets_<group>.txt, the fleet-name loc and the naval
administration rows (through parse/emit, keeping locks and the blame rule).
"""
from __future__ import annotations

import csv
import glob
import json
import math
import os
import re

from .parse import parse_tree, unq
from . import emit as E
from . import locks as L
from . import rules as R

NA = "building_naval_administration"
NA_PM = "pm_simple_sailor_recruitment"
FACTOR = 0.006            # SHIP_UPKEEP_GOODS_TO_CONSTRUCTION_GOODS_FACTOR (common/defines/cwp_NMilitary.txt)
DOCKED = 0.5              # 1 + SHIP_UPKEEP_GOODS_DOCKED_MULT (-0.5)
GDP_SHARE, SURPLUS_SHARE = 0.015, 0.50
CREW_SLACK = 1.1
NA_LABOUR_SHARE = 0.05
CONSTR_MAINT = 0.0003     # vanilla SHIP_CONSTRUCTION_MAINTENANCE_FRACTION (not overridden by the mod)

# class -> (CWP ship type, real ships per game ship)
CLASSES = {
    "CV": ("ship_type_fleet_carrier", 1), "CVL": ("ship_type_escort_carrier", 1),
    "CVE": ("ship_type_escort_carrier", 1), "BB": ("ship_type_battleship", 1),
    "BC": ("ship_type_battlecruiser", 1), "CA": ("ship_type_cruiser", 1),
    "DD": ("ship_type_destroyer", 2), "SS": ("ship_type_diesel_electric_submarine", 2),
    "DE": ("ship_type_frigate", 4), "PC": ("ship_type_corvette", 4),
    "LST": ("ship_type_landing_ship", 10), "AP": ("ship_type_troopship", 10),
    "AO": ("ship_type_underway_replenishment_ship", 10),
}
TYPE_ORDER = ["ship_type_fleet_carrier", "ship_type_escort_carrier", "ship_type_battleship",
              "ship_type_battlecruiser", "ship_type_cruiser", "ship_type_destroyer", "ship_type_frigate",
              "ship_type_corvette", "ship_type_diesel_electric_submarine", "ship_type_landing_ship",
              "ship_type_troopship", "ship_type_underway_replenishment_ship"]
ESCORTS = ["ship_type_frigate", "ship_type_corvette"]
GROUPS = {
    "europe": "western_europe southern_europe central_europe northern_europe eastern_europe balkans russia",
    "americas": "atlantic_coast pacific_coast great_plains canada central_america gran_colombia andes brazil la_plata",
    "asia_pacific": "oceania indonesia indochina northeast_asia south_china north_china south_india north_india",
    "africa_middle_east": "near_east nile_basin southern_africa greater_persia north_africa east_africa west_africa",
}
GROUP_OF = {"region_" + r: g for g, rs in GROUPS.items() for r in rs.split()}
OUT_DIR = os.path.join("common", "history", "military_formations")
LOC = os.path.join("localization", "english", "cwp", "military", "cwp_1946_fleet_names_l_english.yml")


def _read(p):
    return open(p, encoding="utf-8-sig").read()


def _tsv(path):
    with open(os.path.expanduser(path), encoding="utf-8") as f:
        lines = [l for l in f if l.strip() and not l.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t"))


def half_up(x):
    return int(math.floor(x + 0.5))


# ---- mod and vanilla databases ----

def _find(nodes, key):
    for n in nodes:
        if n.key == key:
            return n
    return None


def ship_types(root="."):
    """{key: {crew, goods {good: n}, techs [..], slots, mod_cost, base_cost}} from common/ship_types."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "common/ship_types/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind != "block" or not n.key.startswith("ship_type_"):
                continue
            mod = _find(n.value, "modifier")
            crew = _find(mod.value, "ship_crew_max_add") if mod and mod.kind == "block" else None
            cg = _find(n.value, "construction_goods")
            goods = {re.match(r"goods_input_(\w+)_add", c.key).group(1): float(c.value)
                     for c in (cg.value if cg and cg.kind == "block" else []) if c.key.startswith("goods_input_")}
            ut = _find(n.value, "unlocking_technologies")
            mods = _find(n.value, "modifications")
            mc, bc = _find(n.value, "modification_construction_cost"), _find(n.value, "base_construction_cost")
            out[n.key] = {"crew": float(crew.value) if crew else 0.0, "goods": goods,
                          "techs": list(ut.value) if ut and ut.kind == "list" else [],
                          "slots": len([c for c in mods.value if c.kind in ("block", "list")]) if mods and mods.kind == "block" else 0,
                          "mod_cost": float(mc.value) if mc else 0.0, "base_cost": float(bc.value) if bc else 0.0,
                          "file": os.path.basename(p)}
    return out


def strategic_regions(root=".", vanilla=None):
    """{state: region} and the set of region keys; the mod's common/strategic_regions files override vanilla's by name."""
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


def coastal_states(root="."):
    """{state: has naval_exit_id} from map_data/state_regions."""
    out = {}
    for p in glob.glob(os.path.join(root, "map_data/state_regions/*.txt")):
        for n in parse_tree(_read(p)):
            if n.kind == "block" and n.key.startswith("STATE_"):
                out[n.key] = _find(n.value, "naval_exit_id") is not None
    return out


def country_techs(root="."):
    """{tag: set of starting techs} from the military tier effect and single add_technology_researched lines."""
    eff = _read(os.path.join(root, "common/scripted_effects/00_starting_inventions.txt"))
    tiers = {}
    for m in re.finditer(r"^(effect_starting_\w+_technologies_tier_\d)\s*=\s*\{(.*?)^\}", eff, re.M | re.S):
        tiers[m.group(1)] = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", m.group(2)))
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/countries/*.txt")):
        t = _read(p)
        tag = os.path.basename(p).split(" ")[0]
        techs = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", t))
        for e in re.findall(r"(effect_starting_\w+_technologies_tier_\d)\s*=\s*yes", t):
            techs |= tiers.get(e, set())
        out[tag] = techs
    return out


def goods_prices(root="."):
    from tools.econ_bench.sectors import goods_list
    return {g: c for g, c in goods_list(root) if c is not None}


# ---- the plan ----

class Fleets:
    def __init__(self, root, files, navies, bases, names, summary, s1=None, vanilla=None, blame_rev=None):
        self.root, self.files = root, files
        self.navies, self.bases, self.names = navies, bases, names
        self.st = ship_types(root)
        self.sr, self.regions = strategic_regions(root, vanilla)
        self.coast = coastal_states(root)
        self.techs = country_techs(root)
        self.price = goods_prices(root)
        self.owners = R.state_types(root)
        self.pops = R.state_pops(root)
        self.blame = L.Blame(root, blame_rev)
        self.locks, self.overrides = L.load_locks(), L.load_overrides()
        self.summary = {r["tag"]: r for r in summary}
        self.s1 = s1 or {}
        gdp = sorted(self.summary.values(), key=lambda r: -float(r["gdp_M"]))
        self.gdp_rank = {r["tag"]: i + 1 for i, r in enumerate(gdp)}
        pc = sorted(self.summary.values(), key=lambda r: -float(r["gdp_pc"]))
        self.pc_rank = {r["tag"]: i + 1 for i, r in enumerate(pc)}
        self.errors, self.warnings = [], []

    def upkeep(self, ship_type):
        g = self.st[ship_type]["goods"]
        return FACTOR * sum(q * self.price.get(k, 0.0) for k, q in g.items())

    def tier(self, tag):
        r = self.gdp_rank.get(tag)
        if r == 1:
            return 2.5, "rank 1"
        if r is not None and r <= 5:
            return 1.5, f"rank {r}"
        if self.pc_rank.get(tag, 0) > 90:
            return 0.6, f"per-head rank {self.pc_rank[tag]}"
        return 1.0, f"rank {r}"

    def validate(self):
        tags_ok = {t for (_, t) in self.owners}
        for r in self.navies:
            tag, cls, hq = r["tag"], r["class"], r["hq_region"]
            if cls not in CLASSES:
                self.errors.append(f"{tag} {r['fleet']}: unknown class {cls}")
                continue
            stype = CLASSES[cls][0]
            if stype not in self.st:
                self.errors.append(f"{tag}: ship type {stype} not in common/ship_types")
                continue
            need = self.st[stype]["techs"]
            if need and not (set(need) & self.techs.get(tag, set())):
                self.errors.append(f"{tag}: {stype} needs one of {need}, not in its starting techs")
            if tag not in tags_ok:
                self.errors.append(f"{tag}: owns no state at start")
            if hq not in self.regions:
                self.errors.append(f"{tag} {r['fleet']}: {hq} is not a strategic region")
                continue
            mine = [s for (s, t) in self.owners if t == tag and self.sr.get(s) == hq]
            coast = [s for s in mine if self.coast.get(s)]
            if not coast:
                self.errors.append(f"{tag} {r['fleet']}: owns no coastal state in {hq}")
            if (tag, r["fleet"]) not in self.names:
                self.errors.append(f"{tag} {r['fleet']}: no name in fleet_names.tsv")
        for b in self.bases:
            if (b["state"], b["tag"]) not in self.owners:
                self.errors.append(f"base {b['tag']} {b['state']}: tag owns no state there")
            elif not self.coast.get(b["state"]):
                self.errors.append(f"base {b['tag']} {b['state']}: not coastal")
        return not self.errors

    def plan(self):
        """{tag: plan dict}: counts by fleet and type, upkeep, cuts, crew, naval administration target."""
        by_tag = {}
        for r in self.navies:
            by_tag.setdefault(r["tag"], []).append(r)
        out = {}
        for tag, rows in by_tag.items():
            fleets = []
            for r in rows:
                if r["fleet"] not in fleets:
                    fleets.append(r["fleet"])
            real = {}                       # class -> real total
            for r in rows:
                real[r["class"]] = real.get(r["class"], 0) + int(r["real_count"])
            want = {}                       # type -> game total at the ratio
            for cls, n in real.items():
                stype, ratio = CLASSES[cls]
                want[stype] = want.get(stype, 0) + n / ratio
            want = {k: half_up(v) for k, v in want.items()}
            game = dict(want)
            mult, why = self.tier(tag)
            s = self.summary.get(tag)
            gdp = float(s["gdp_M"]) * 1e6 if s else 0.0
            if tag in self.s1:
                surplus = self.s1[tag]["surplus_adj"] - self.s1[tag]["weekly_cost"]
                ssrc = "save surplus + current construction - S1 construction"
            elif s:
                surplus = float(s["income_wk"]) - float(s["expense_wk"])
                ssrc = "save income - expenses"
            else:
                surplus, ssrc = 0.0, "not in the save"
            cap = min(GDP_SHARE * gdp / 52, SURPLUS_SHARE * max(0.0, surplus))

            def cost(g):
                return mult * sum(n * self.upkeep(t) for t, n in g.items())
            cuts = []
            # escorts and corvettes, then submarines, then cruisers, then the other types (most ships first),
            # destroyers last (coordinator, 2026-11-26: a navy without destroyers is not credible)
            rest = [x for x in TYPE_ORDER if x not in ESCORTS + ["ship_type_diesel_electric_submarine",
                                                                 "ship_type_cruiser", "ship_type_destroyer"]]
            for grp in (ESCORTS, ["ship_type_diesel_electric_submarine"], ["ship_type_cruiser"], rest,
                        ["ship_type_destroyer"]):
                while cost(game) > cap and any(game.get(t, 0) > 0 for t in grp):
                    t = max(grp, key=lambda x: game.get(x, 0))
                    game[t] -= 1
                    cuts.append(t)
            cut_summary = {}
            for t in cuts:
                cut_summary[t] = cut_summary.get(t, 0) + 1
            # split each type over the fleets by largest remainder of real counts
            per_fleet = {f: {} for f in fleets}
            for stype in game:
                shares = {}
                for r in rows:
                    if CLASSES[r["class"]][0] == stype:
                        shares[r["fleet"]] = shares.get(r["fleet"], 0) + int(r["real_count"])
                tot = sum(shares.values())
                n = game[stype]
                if n <= 0 or tot == 0:
                    continue
                raw = {f: n * v / tot for f, v in shares.items()}
                base = {f: int(v) for f, v in raw.items()}
                for f in sorted(raw, key=lambda f: (-(raw[f] - base[f]), fleets.index(f)))[:n - sum(base.values())]:
                    base[f] += 1
                for f, v in base.items():
                    if v:
                        per_fleet[f][stype] = v
            crew = sum(n * self.st[t]["crew"] for t, n in game.items())
            p = {
                "tag": tag, "fleets": fleets, "hq": {r["fleet"]: r["hq_region"] for r in rows},
                "real": real, "want": want, "game": {k: v for k, v in game.items() if v}, "per_fleet": per_fleet,
                "cuts": cut_summary, "mult": mult, "tier": why, "gdp": gdp, "surplus": surplus, "surplus_src": ssrc,
                "cap": cap, "upkeep_sea": cost(game), "upkeep_docked": DOCKED * cost(game),
                "upkeep_want": cost(want),
                "pct_gdp": cost(game) * 52 / gdp if gdp else None,
                "pct_surplus": cost(game) / surplus if surplus > 0 else None,
                "crew": crew, "na_target": math.ceil(CREW_SLACK * crew / 1000 - 1e-9) if crew else 0,
                # vanilla construction-point maintenance; CWP types set no base cost, so modification cost x slots
                "constr_maint": CONSTR_MAINT * sum(n * (self.st[t]["base_cost"] + self.st[t]["mod_cost"] * self.st[t]["slots"])
                                                   for t, n in game.items()),
            }
            out[tag] = p
        return out

    # ---- naval administration ----

    def na_rows(self, tag=None):
        out = []
        for bf in self.files:
            for r in bf.rows:
                if r.building == NA and (tag is None or r.owner == tag):
                    out.append((bf, r))
        return out

    def container(self, state, tag):
        for bf in self.files:
            if bf.name == "16_special.txt":
                continue
            for ci, c in enumerate(bf.containers):
                if c.state == state and c.owner == tag:
                    return bf, ci
        return None, None

    def na_alloc(self, tag, target, locked_by_state):
        """Levels per base state: every base gets its weight's share (largest remainder), capped by labour (5% of the
        state's population, at least 1 level), with the overflow passed on; locked levels count toward the target."""
        bases = [b for b in self.bases if b["tag"] == tag]
        left = max(0, target - sum(locked_by_state.values()))
        caps = {b["state"]: max(1, int(self.pops.get((b["state"], tag), 0) * NA_LABOUR_SHARE / 1000)) for b in bases}
        w = {b["state"]: float(b["weight"]) for b in bases}
        alloc = {s: 0 for s in w}
        active = dict(w)
        while left > 0 and active:
            ws = sum(active.values())
            raw = {s: left * v / ws for s, v in active.items()}
            full = [s for s in active if alloc[s] + raw[s] >= caps[s]]
            if full:
                for s in full:
                    left -= caps[s] - alloc[s]
                    alloc[s] = caps[s]
                    del active[s]
                continue
            base = {s: int(v) for s, v in raw.items()}
            for s in sorted(raw, key=lambda s: (-(raw[s] - base[s]), -w[s]))[:left - sum(base.values())]:
                base[s] += 1
            for s, v in base.items():
                alloc[s] += v
            left = 0
        if left > 0:
            self.warnings.append(f"{tag}: {left} naval administration levels unplaced (labour caps at its bases)")
        for s, n in locked_by_state.items():
            alloc[s] = alloc.get(s, 0) + n
        return {s: n for s, n in alloc.items() if n}

    def na_changes(self, plans):
        """Edits for every tag with naval administration rows or a fleet."""
        tags = sorted({r.owner for _, r in self.na_rows()} | set(plans))
        changes, inserts, info = {}, {}, {}
        for tag in tags:
            p = plans.get(tag)
            target = p["na_target"] if p else 0
            rows = self.na_rows(tag)
            before = {}
            for _, r in rows:
                before[r.state] = before.get(r.state, 0) + r.levels
            locked, movable, notes = {}, {}, []
            for bf, r in rows:
                ok, mode, why = L.check(bf, r, self.blame, self.locks, self.overrides, "S3")
                if mode == "floor":
                    ok, why = False, f"floor: {why}"
                if not ok or not r.canonical:
                    locked[r.state] = locked.get(r.state, 0) + r.levels
                    notes.append(f"locked {r.state} {r.levels} ({why or 'not canonical'})")
                    continue
                movable.setdefault(r.state, []).append((bf, r))
            # locked rows count toward the target wherever they are
            alloc = self.na_alloc(tag, target, locked) if target or locked else dict(locked)
            spec = f"S3 naval administration crew={int(p['crew']) if p else 0} target={target}"
            for st, items in movable.items():
                n = alloc.get(st, 0) - locked.get(st, 0)
                first = True
                for bf, r in items:
                    if first and n > 0:
                        node = E.scale_ownership(r, n)
                        E.set_pms(node, [NA_PM])
                        if R.node_changed(r, node):
                            changes.setdefault(bf.name, {})[r.id] = (node, tag, spec)
                        first = False
                    else:
                        changes.setdefault(bf.name, {})[r.id] = (None, tag, spec)
            for st, n in alloc.items():
                n -= locked.get(st, 0)
                if n <= 0 or st in movable:
                    continue
                bf, ci = self.container(st, tag)
                if bf is None:
                    self.errors.append(f"{tag}: no region_state:{tag} block in {st} to hold naval administration")
                    continue
                rows_here = [r for r in bf.rows if r.state == st and r.owner == tag]
                okc, _, why = L.check_container(st, tag, self.locks, rows_here, bf, self.blame)
                if not okc:
                    self.errors.append(f"{tag}: {st} closed to new rows ({why})")
                    continue
                node = E.new_block(NA, [("country", {"country": f'"c:{tag}"', "levels": str(n)})], [NA_PM])
                inserts.setdefault(bf.name, {}).setdefault(ci, []).append((node, tag, spec))
            info[tag] = {"before": before, "after": {k: v for k, v in alloc.items() if v}, "notes": notes,
                         "target": target}
        return changes, inserts, info

    # ---- output ----

    def formations(self, plans):
        """{file name: text} for common/history/military_formations."""
        groups = {}
        for tag in sorted(plans):
            p = plans[tag]
            g = GROUP_OF.get(p["hq"][p["fleets"][0]], "other")
            groups.setdefault(g, []).append(p)
        out = {}
        for g, ps in sorted(groups.items()):
            L_ = ["# Cold War Project: 1946 fleets (start-situation slice S3), generated by tools/start_history fleets.",
                  "# Ships in commission on 1 Jan 1946 and still active on 1 Jul 1947, at game:real 1:1 for carriers,",
                  "# battleships and cruisers, 1:2 destroyers and submarines, 1:4 frigates and corvettes, 1:10 landing and",
                  "# auxiliary ships (docs/agents/areas/start-situation.md, \"Fleets\"). Edit the start-audit navies.tsv and",
                  "# regenerate instead of editing this file. Ship names are allocated in read order (ship_name_definitions).",
                  "", "MILITARY_FORMATIONS = {"]
            for p in ps:
                fl = [f for f in p["fleets"] if p["per_fleet"][f]]
                if not fl:
                    continue
                L_.append(f"\tc:{p['tag']} ?= {{")
                for i, f in enumerate(fl):
                    if i:
                        L_.append("")
                    L_ += ["\t\tcreate_military_formation = {", "\t\t\ttype = fleet",
                           f"\t\t\thq_region = sr:{p['hq'][f]}", f"\t\t\tname = {loc_key(p['tag'], f)}"]
                    for t in TYPE_ORDER:
                        n = p["per_fleet"][f].get(t)
                        if n:
                            L_ += ["", "\t\t\tship = {", f"\t\t\t\ttype = ship_type:{t}", f"\t\t\t\tcount = {n}", "\t\t\t}"]
                    L_.append("\t\t}")
                L_.append("\t}")
                L_.append("")
            if L_[-1] == "":
                L_.pop()
            L_.append("}")
            out[f"cwp_1946_fleets_{g}.txt"] = "\n".join(L_) + "\n"
        return out

    def loc(self, plans):
        lines = ["l_english:"]
        for tag in sorted(plans):
            for f in plans[tag]["fleets"]:
                if plans[tag]["per_fleet"][f]:
                    name = self.names[(tag, f)].replace('"', '\\"')
                    lines.append(f' {loc_key(tag, f)}: "{name}"')
        return "\n".join(lines) + "\n"

    def update_navies(self, plans):
        """navies.tsv rows with game_type and game_count filled (per fleet and class, after cuts)."""
        out = []
        for r in self.navies:
            p = plans[r["tag"]]
            stype = CLASSES[r["class"]][0]
            # the fleet's ships of that type, shared over the classes mapping to it (CVL and CVE)
            same = [x for x in self.navies if x["tag"] == r["tag"] and x["fleet"] == r["fleet"]
                    and CLASSES[x["class"]][0] == stype]
            n = p["per_fleet"][r["fleet"]].get(stype, 0)
            if len(same) > 1:
                tot = sum(int(x["real_count"]) for x in same)
                idx = same.index(r)
                raw = [n * int(x["real_count"]) / tot if tot else 0 for x in same]
                base = [int(v) for v in raw]
                for i in sorted(range(len(same)), key=lambda i: -(raw[i] - base[i]))[:n - sum(base)]:
                    base[i] += 1
                n = base[idx]
            rr = dict(r)
            rr["game_type"], rr["game_count"] = stype, str(n)
            out.append(rr)
        return out


def loc_key(tag, fleet):
    return f"cwp_mf_{tag.lower()}_{fleet}"


def load_inputs(navies, bases, names):
    nav = _tsv(navies)
    bas = _tsv(bases)
    nam = {(r["tag"], r["fleet"]): r["name"] for r in _tsv(names)}
    return nav, bas, nam


def load_s1(path):
    if not path:
        return {}
    d = json.load(open(os.path.expanduser(path)))
    return {p["tag"]: p for p in d["plans"] if "surplus_adj" in p}


def write_navies(path, rows):
    cols = ["tag", "fleet", "hq_region", "class", "real_count", "source", "game_type", "game_count"]
    with open(os.path.expanduser(path), "w", encoding="utf-8") as f:
        f.write("# S3 1946 navies: one row per fleet and real ship class (eligible: in commission 1 Jan 1946 and active\n"
                "# 1 Jul 1947). game_type and game_count are written by `python3 -m tools.start_history fleets --update-navies`.\n")
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(r.get(c, "") or "" for c in cols) + "\n")


def write_bom(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(b"\xef\xbb\xbf" + text.encode("utf-8"))
