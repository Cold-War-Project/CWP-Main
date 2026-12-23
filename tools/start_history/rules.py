"""Global start-history rules. Slice S1: the construction rule (judge plan 2.2).

    points = k x min(target x aim, GDP_pred)          (on top of the free 10; 0 if the basis is under 4M)
    k      = 0.25; 0.35 for the reconstruction economies; 0.15 under 1,000 GK$ per head
             (set in points when a point cost ~2,100 a week in goods; since 2026-12-07 it costs 2,144 / 1,620,
             so k still holds; levels = points / the PM's points per level, read from 13_construction.txt)
    aim    = 1.0; 1.2 for RUS and JAP; 0.75 under 1,000 GK$ per head
    PM     = steel framing only where domestic steel, cement and glass output is >= 1.5x the sector's need and
             literacy (as the save reads it) is >= 35%; brick and wood elsewhere and in every colony or subject (puppet or protectorate pact;
             dominions and occupation zones are judged on their own economy)
    cap    = full-use weekly cost <= 30% of predicted weekly income and <= 60% of the save's surplus with current
             construction spending added back; otherwise levels are cut and the cut is reported

Levels go to the country's most populous incorporated states (history pops), in proportion (about one state
per 4 levels), capped per state by the
technology max level (modern_urbanism 15, enclosed_arcades +5, ...) and by labour (the PM's jobs a level, at most
3% of the state's population). Locked rows keep their levels and count toward the total.
"""
from __future__ import annotations

import csv
import glob
import math
import os
import re

from .parse import parse_tree, unq, BUILDINGS_DIR
from . import emit as E
from . import locks as L

SECTOR = "building_construction_sector"
BRICK, STEEL = "pm_brick_wood_construction", "pm_steel_framed_construction"
RECON = set("FRA ITA NET BEL LUX GRE AUS POL CZH HUN YUG RUS JAP AOZ BOZ FOZ DDR PHI".split())
AIM = {"RUS": 1.2, "JAP": 1.2}
K_DEFAULT, K_RECON, K_LOW = 0.25, 0.35, 0.15
LOW_GDPPC = 1000          # GK$ per head
MIN_BASIS = 4.0           # £M
STEEL_COVER, STEEL_LITERACY = 1.5, 0.35  # save literacy reads ~half of real 1946 (GBR 0.46, RUS 0.41): 0.35 ~ 70% real
INCOME_SHARE, SURPLUS_SHARE = 0.30, 0.60
LABOUR_SHARE = 0.03       # of state population, for the sector's jobs a level (read from the PM file)
AVG_STATE_LEVELS = 4      # about one state with a sector per 4 levels, the most populous first
MAX_LEVEL_TECHS = {"modern_urbanism": 15, "enclosed_arcades": 5, "modular_tower_crane": 10,
                   "prefabricated_buildings": 5, "sky_lobbies": 5}
SUBJECT_PACTS = ("puppet", "protectorate", "colony")


def _read(path):
    return open(path, encoding="utf-8-sig").read()


def construction_pms(root="."):
    """{pm: {points, inputs {good: units}, jobs}} from common/production_methods/13_construction.txt."""
    tree = parse_tree(_read(os.path.join(root, "common/production_methods/13_construction.txt")))
    out = {}

    def find(nodes, *path):
        for n in nodes:
            if n.key == path[0]:
                return n if len(path) == 1 else (find(n.value, *path[1:]) if n.kind == "block" else None)
        return None
    for pm in tree:
        if pm.kind != "block":
            continue
        pts = find(pm.value, "country_modifiers", "workforce_scaled", "country_construction_add")
        ins = find(pm.value, "building_modifiers", "workforce_scaled")
        jobs = find(pm.value, "building_modifiers", "level_scaled")
        out[pm.key] = {
            "points": float(pts.value) if pts else 0.0,
            "inputs": {re.match(r"goods_input_(\w+)_add", c.key).group(1): float(c.value)
                       for c in (ins.value if ins else []) if c.key.startswith("goods_input_")},
            "jobs": sum(float(c.value) for c in (jobs.value if jobs else []) if c.key.startswith("building_employment_")),
        }
    return out


def reference(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            try:
                out[r["tag"]] = {"target": float(r["target_game_gdp_M"]), "gdppc": float(r["gdppc_1946"]),
                                 "name": r["name"]}
            except (ValueError, KeyError):
                continue
    return out


def state_pops(root="."):
    """{(state, tag): population} from common/history/pops."""
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/pops/*.txt")):
        def walk(nodes, st=None, tg=None):
            for n in nodes:
                if n.kind != "block":
                    continue
                s, t = st, tg
                if n.key.startswith("s:"):
                    s = n.key[2:]
                elif n.key.startswith("region_state:"):
                    t = n.key[13:]
                if n.key == "create_pop":
                    sz = next((c.value for c in n.value if c.key == "size"), "0")
                    out[(s, t)] = out.get((s, t), 0) + int(float(sz))
                else:
                    walk(n.value, s, t)
        walk(parse_tree(_read(p)))
    return out


def subjects(root="."):
    """{tag: pact type} for subjects in puppet/protectorate/colony pacts. (The country_type = colonial flag is a
    vanilla leftover here, set on CAN, AST, CLM, VNZ and others, so it is not used.)"""
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/diplomacy/*.txt")):
        for top in parse_tree(_read(p)):
            for c in (top.value if top.kind == "block" else []):
                if c.kind != "block" or not c.key.startswith("c:"):
                    continue
                for pact in c.value:
                    if pact.key != "create_diplomatic_pact" or pact.kind != "block":
                        continue
                    f = {x.key: x.value for x in pact.value if x.kind == "scalar"}
                    if f.get("type") in SUBJECT_PACTS:
                        out[f["country"].split(":")[-1]] = f"{f['type']} of {c.key[2:]}"
    return out


def state_types(root="."):
    """{(state, tag): incorporated | unincorporated | treaty_port} from common/history/states."""
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/states/*.txt")):
        for top in parse_tree(_read(p)):
            for s in (top.value if top.kind == "block" else []):
                if s.kind != "block" or not s.key.startswith("s:"):
                    continue
                for cs in s.value:
                    if cs.key == "create_state" and cs.kind == "block":
                        f = {c.key: c.value for c in cs.value if c.kind == "scalar"}
                        out[(s.key[2:], f.get("country", "").split(":")[-1])] = f.get("state_type", "incorporated")
    return out


def tech_caps(root="."):
    """{tag: construction sector max level per state} from the starting society tier and single techs."""
    eff = _read(os.path.join(root, "common/scripted_effects/00_starting_inventions.txt"))
    tiers = {}
    for m in re.finditer(r"^effect_starting_society_technologies_tier_(\d)\s*=\s*\{(.*?)^\}", eff, re.M | re.S):
        tiers[m.group(1)] = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", m.group(2)))
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/countries/*.txt")):
        tag = os.path.basename(p).split(" ")[0]
        t = _read(p)
        techs = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", t))
        for n in re.findall(r"effect_starting_society_technologies_tier_(\d)\s*=\s*yes", t):
            techs |= tiers.get(n, set())
        out[tag] = sum(v for k, v in MAX_LEVEL_TECHS.items() if k in techs)
    return out


def allocate(total, cands, per_state=AVG_STATE_LEVELS):
    """cands: [(key, weight, cap)]. The sector goes to the most populous states, about one state per `per_state`
    levels (at least one), in proportion to weight, capped per state (water-filling, largest remainder); more
    states are added in weight order while the chosen ones cannot hold the total. Returns ({key: levels}, unplaced)."""
    cands = sorted([c for c in cands if c[1] > 0 and c[2] > 0], key=lambda c: -c[1])
    n = max(1, int(total / per_state + 0.5))
    keep = cands[:n]
    for c in cands[n:]:
        if sum(x[2] for x in keep) >= total:
            break
        keep.append(c)
    cands = keep
    alloc = {k: 0 for k, _, _ in cands}
    left = total
    active = [(k, w, c) for k, w, c in cands if w > 0 and c > 0]
    while left > 0 and active:
        wsum = sum(w for _, w, _ in active)
        raw = {k: left * w / wsum for k, w, _ in active}
        capped = [(k, w, c) for k, w, c in active if alloc[k] + raw[k] >= c]
        if capped:
            for k, w, c in capped:
                left -= c - alloc[k]
                alloc[k] = c
            active = [a for a in active if a not in capped]
            continue
        base = {k: int(raw[k]) for k in raw}
        rem = left - sum(base.values())
        for k in sorted(raw, key=lambda k: -(raw[k] - base[k]))[:rem]:
            base[k] += 1
        for k, v in base.items():
            alloc[k] += v
        left = 0
    return {k: v for k, v in alloc.items() if v > 0}, left


class Construction:
    def __init__(self, root, files, model, ref, slice_name="S1", blame_rev=None):
        self.root, self.files, self.m, self.ref, self.slice = root, files, model, ref, slice_name
        self.pms = construction_pms(root)
        self.pops = state_pops(root)
        self.stypes = state_types(root)
        self.subj = subjects(root)
        self.caps = tech_caps(root)
        self.blame = L.Blame(root, blame_rev)
        self.locks, self.overrides = L.load_locks(), L.load_overrides()
        prices = model.save["market"]["prices"]
        self.price = {g: v["price"] for g, v in prices.items()}
        # base prices for goods the proxy has no reading for (local goods such as electricity)
        from tools.econ_bench.sectors import goods_list
        for n, base in goods_list():
            self.price.setdefault(n, base)
        self.wage_ratio = self._wage_ratio()

    def _wage_ratio(self):
        """Median weekly construction wage per level over GDP per head, for tags without a sector."""
        xs = []
        for t, c in self.m.c.items():
            lv = self.m.levels(t, SECTOR)
            if lv >= 3 and c.get("cons_wages") and c.get("gdp_per_capita"):
                xs.append(c["cons_wages"] / lv / c["gdp_per_capita"])
        xs.sort()
        return xs[len(xs) // 2] if xs else 0.0

    def wage_per_level(self, t):
        c = self.m.c[t]
        lv = self.m.levels(t, SECTOR)
        if lv >= 3 and c.get("cons_wages"):
            return c["cons_wages"] / lv, "measured"
        return self.wage_ratio * (c.get("gdp_per_capita") or 0), "estimated"

    def cost_per_level(self, t, pm):
        goods = sum(q * self.price.get(g, 0) for g, q in self.pms[pm]["inputs"].items())
        w, src = self.wage_per_level(t)
        return goods + w, goods, w, src

    def rows_for(self, t):
        out = []
        for bf in self.files:
            for r in bf.rows:
                if r.building == SECTOR and r.owner == t:
                    out.append((bf, r))
        return out

    def plan(self, t, gdp_pred=None):
        """gdp_pred (£M): a later slice's predicted GDP, for re-running the rule on a tag whose basis moved."""
        ref = self.ref[t]
        c = self.m.c.get(t)
        p = {"tag": t, "name": ref["name"], "target": ref["target"], "gdppc": ref["gdppc"], "notes": []}
        rows = self.rows_for(t)
        p["before_levels"] = sum(r.levels for _, r in rows)
        bpm = {}
        for _, r in rows:
            pm = next((x for x in r.pms if x in self.pms), BRICK)
            bpm[pm] = bpm.get(pm, 0) + r.levels
        p["before_pms"] = bpm
        p["before_points"] = sum(self.pms[k]["points"] * v for k, v in bpm.items())
        if c is None:
            p["notes"].append("not in the 1946.10 save: left as is")
            p["skip"] = True
            return p
        okc, _, why = L.check_container("*", t, [lk for lk in self.locks if lk["state"] == "*"])
        if not okc:
            p["notes"].append(f"tag locked: {why}")
            p["skip"] = True
            return p
        low = ref["gdppc"] < LOW_GDPPC
        p["aim"] = AIM.get(t, 0.75 if low else 1.0)
        p["k"] = K_LOW if low else (K_RECON if t in RECON else K_DEFAULT)
        p["gdp_save"] = c["gdp"] / 1e6
        p["gdp_pred"] = gdp_pred if gdp_pred is not None else self.m.predict(t, {}) / 1e6
        p["basis"] = min(ref["target"] * p["aim"], p["gdp_pred"])
        p["points"] = 0.0 if p["basis"] < MIN_BASIS else p["k"] * p["basis"]
        lit = c.get("literacy") or 0.0
        p["literacy"] = lit
        # PM
        pm, why = BRICK, ""
        lv = round(p["points"] / self.pms[STEEL]["points"])
        short = []
        for g in ("steel", "cement", "glass"):
            need = lv * self.pms[STEEL]["inputs"][g]
            have = c.get("produced", {}).get(g, 0.0)
            if have < STEEL_COVER * need:
                short.append(f"{g} {have:.0f}/{need:.0f}")
        p["goods_ok"] = lv > 0 and not short
        if t in self.subj:
            why = f"brick: {self.subj[t]}"
        elif lit < STEEL_LITERACY:
            why = f"brick: literacy {lit:.0%}" + (" (goods would pass)" if p["goods_ok"] else "")
        elif short or lv == 0:
            why = "brick: domestic " + ", ".join(short) + " (units/wk, have/need)" if short else "brick: no points"
        else:
            pm, why = STEEL, "steel: domestic steel, cement, glass >= 1.5x need, literacy >= 35%"
        p["pm"], p["pm_why"] = pm, why
        want = round(p["points"] / self.pms[pm]["points"])
        cost, goods, wage, wsrc = self.cost_per_level(t, pm)
        p["cost_level"], p["wage_src"] = cost, wsrc
        # predicted weekly income: the save's, scaled with predicted GDP (equal in S1, which leaves GDP_pred alone;
        # a re-run from a later slice passes that slice's prediction)
        income = c["weekly_income"] * (p["gdp_pred"] / p["gdp_save"] if p["gdp_save"] else 1.0)
        exp = c["weekly_expenses"]
        cur = (c.get("cons_goods") or 0) + (c.get("cons_wages") or 0)
        surplus = income - exp + cur
        p.update(income=income, expenses=exp, cons_now=cur, surplus_adj=surplus)
        cap = min(INCOME_SHARE * income, SURPLUS_SHARE * surplus)
        p["cap"] = cap
        levels = want
        if want > 0 and want * cost > cap:
            levels = max(0, int(cap // cost)) if cost > 0 else 0
            p["cut"] = f"{want} -> {levels} ({'income' if INCOME_SHARE * income <= SURPLUS_SHARE * surplus else 'surplus'} cap)"
        p["want_levels"], p["levels"] = want, levels
        p["weekly_cost"] = levels * cost
        p["pct_income"] = p["weekly_cost"] / income if income > 0 else None
        return p

    def apply(self, t, p):
        """Changes for one tag: ({file: {row.id: (node, tag, spec)}}, {file: {container index: [...]}}, info)."""
        changes, inserts = {}, {}
        info = {"locked": [], "unplaced": 0, "states": {}}
        spec = f"S1 construction k={p['k']} basis={p['basis']:.1f} pm={p['pm'].replace('pm_', '').replace('_construction', '')}"
        rows = self.rows_for(t)
        locked_levels = 0
        locked_states = set()
        movable = {}
        for bf, r in rows:
            ok, mode, why = L.check(bf, r, self.blame, self.locks, self.overrides, self.slice)
            if mode == "floor":
                # a floor row may grow but never shrink: keep it as it is and count it
                ok = False
                why = f"floor: {why}"
            if not ok or not r.canonical:
                locked_levels += r.levels
                info["locked_levels"] = info.get("locked_levels", 0) + r.levels
                pm_r = next((x for x in r.pms if x in self.pms), BRICK)
                info["locked_points"] = info.get("locked_points", 0) + r.levels * self.pms[pm_r]["points"]
                locked_states.add(r.state)
                info["locked"].append(f"{r.state} {r.levels} ({why or 'not canonical'})")
                continue
            movable.setdefault(r.state, []).append((bf, r))
        target = max(0, p["levels"] - locked_levels)
        cap = self.caps.get(t, 15)
        cands, where = [], {}
        for bf in self.files:
            if bf.name == "16_special.txt":
                continue
            for ci, cont in enumerate(bf.containers):
                if cont.owner != t or cont.state in where or cont.state in locked_states:
                    continue
                rows_here = [r for r in bf.rows if r.state == cont.state and r.owner == t]
                okc, _, _ = L.check_container(cont.state, t, self.locks, rows_here, bf, self.blame)
                if not okc:
                    continue
                pop = self.pops.get((cont.state, t), 0)
                lab = int(pop * LABOUR_SHARE / self.pms[p["pm"]]["jobs"])
                where[cont.state] = (bf, ci)
                cands.append((cont.state, pop, min(cap, lab), self.stypes.get((cont.state, t), "incorporated")))
        # incorporated states only, unless the tag has none (colonies with only unincorporated land)
        inc = [c for c in cands if c[3] == "incorporated"]
        alloc, left = allocate(target, [c[:3] for c in (inc or cands)])
        info["unplaced"] = left
        info["states"] = alloc
        new_pms = [p["pm"]]
        for st_, items in movable.items():
            n = alloc.get(st_, 0)
            first = True
            for bf, r in items:
                if first and n > 0:
                    node = E.scale_ownership(r, n)
                    E.set_pms(node, new_pms)
                    if node_changed(r, node):
                        changes.setdefault(bf.name, {})[r.id] = (node, t, spec)
                    first = False
                else:
                    changes.setdefault(bf.name, {})[r.id] = (None, t, spec)
        for st_, n in alloc.items():
            if st_ in movable:
                continue
            bf, ci = where[st_]
            node = E.new_block(SECTOR, [("country", {"country": f'"c:{t}"', "levels": str(n)})], new_pms)
            inserts.setdefault(bf.name, {}).setdefault(ci, []).append((node, t, spec))
        info["after_levels"] = sum(alloc.values()) + locked_levels
        return changes, inserts, info


def node_changed(row, node):
    from .parse import render_block
    return render_block(row.node, "", "\n") != render_block(node, "", "\n")
