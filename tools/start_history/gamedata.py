"""Game data the S2 rules need: production methods (inputs, outputs, jobs, techs), production method groups,
building groups, the state regions' resource caps, and each country's starting technologies.

All read with parse.parse_tree from the mod's own files (stdlib only).
"""
from __future__ import annotations

import glob
import os
import re

from .parse import parse_tree, unq


def _read(path):
    return open(path, encoding="utf-8-sig").read()


def production_methods(root="."):
    """({pm: {inputs, outputs, jobs, techs}}, {pmg: [pm, ...]}, {building: [pmg, ...]})."""
    pms, groups, blds = {}, {}, {}
    for p in sorted(glob.glob(os.path.join(root, "common/production_methods/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind != "block":
                continue
            info = {"inputs": {}, "outputs": {}, "jobs": 0.0, "techs": []}

            def walk(nodes, path):
                for c in nodes:
                    if c.kind == "block":
                        walk(c.value, path + [c.key])
                    elif c.kind == "scalar":
                        m = re.match(r"goods_(input|output)_(\w+)_add$", c.key)
                        if m and "workforce_scaled" in path:
                            info["inputs" if m.group(1) == "input" else "outputs"][m.group(2)] = float(c.value)
                        elif c.key.startswith("building_employment_") and "level_scaled" in path:
                            info["jobs"] += float(c.value)
            walk(n.value, [])
            for c in n.value:
                if c.key == "unlocking_technologies" and c.kind == "list":
                    info["techs"] = list(c.value)
            pms[n.key] = info
    for p in sorted(glob.glob(os.path.join(root, "common/production_method_groups/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind == "block":
                for c in n.value:
                    if c.key == "production_methods" and c.kind == "list":
                        groups[n.key] = list(c.value)
    for p in sorted(glob.glob(os.path.join(root, "common/buildings/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind == "block":
                for c in n.value:
                    if c.key == "production_method_groups" and c.kind == "list":
                        blds[n.key] = list(c.value)
    return pms, groups, blds


def state_regions(root="."):
    """{STATE_X: {capped: {building: n}, resource: {building: discovered}, coastal}} from map_data/state_regions."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "map_data/state_regions/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind != "block" or not n.key.startswith("STATE_"):
                continue
            d = {"capped": {}, "resource": {}, "coastal": False}
            for c in n.value:
                if c.key == "capped_resources" and c.kind == "block":
                    d["capped"] = {x.key: int(x.value) for x in c.value if x.kind == "scalar"}
                elif c.key == "resource" and c.kind == "block":
                    f = {x.key: unq(x.value) for x in c.value if x.kind == "scalar"}
                    d["resource"][f.get("type")] = int(f.get("discovered_amount", 0) or 0)
                elif c.key == "naval_exit_id":
                    d["coastal"] = True
            out[n.key] = d
    return out


def state_cap(regions, state, building):
    """Map cap for `building` in a state region (all owners together), or None when the map sets none."""
    d = regions.get(state)
    if d is None:
        return None
    if building in d["capped"]:
        return d["capped"][building]
    if building in d["resource"]:
        return d["resource"][building]
    return None


def country_techs(root="."):
    """{tag: set of technologies} from common/history/countries: the starting tier effects plus single techs."""
    eff = _read(os.path.join(root, "common/scripted_effects/00_starting_inventions.txt"))
    tiers = {}
    for m in re.finditer(r"^(effect_starting_\w+_tier_\d)\s*=\s*\{(.*?)^\}", eff, re.M | re.S):
        tiers[m.group(1)] = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", m.group(2)))
    out = {}
    for p in glob.glob(os.path.join(root, "common/history/countries/*.txt")):
        tag = os.path.basename(p).split(" ")[0]
        t = re.sub(r"#[^\n]*", "", _read(p))
        techs = set(re.findall(r"add_technology_researched\s*=\s*(\w+)", t))
        for n in re.findall(r"(effect_starting_\w+_tier_\d)\s*=\s*yes", t):
            techs |= tiers.get(n, set())
        out[tag] = techs
    return out


def building_info(root="."):
    """{building: {group, urbanization, land_usage, subsistence, government, techs}} with the building group's properties
    inherited along parent_group (common/building_groups, common/buildings)."""
    groups = {}
    for p in sorted(glob.glob(os.path.join(root, "common/building_groups/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind == "block":
                groups[n.key] = {c.key: unq(c.value) for c in n.value if c.kind == "scalar"}

    def prop(g, key, seen=()):
        while g and g not in seen:
            d = groups.get(g, {})
            if key in d:
                return d[key]
            seen = seen + (g,)
            g = d.get("parent_group")
        return None
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "common/buildings/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind != "block":
                continue
            g = next((unq(c.value) for c in n.value if c.key == "building_group" and c.kind == "scalar"), None)
            if g is None:
                continue
            techs = next((list(map(unq, c.value)) for c in n.value if c.key == "unlocking_technologies"
                          and c.kind == "list"), [])
            out[n.key] = {"group": g, "urbanization": float(prop(g, "urbanization") or 0),
                          "land_usage": prop(g, "land_usage"), "subsistence": prop(g, "is_subsistence") == "yes",
                          "government": prop(g, "is_government_funded") == "yes", "techs": techs}
    return out


def arable(root="."):
    """{STATE_X: (arable_land, [arable resource buildings])} from map_data/state_regions."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "map_data/state_regions/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind != "block" or not n.key.startswith("STATE_"):
                continue
            land = next((int(c.value) for c in n.value if c.key == "arable_land" and c.kind == "scalar"), 0)
            res = next((list(map(unq, c.value)) for c in n.value if c.key == "arable_resources" and c.kind == "list"), [])
            out[n.key] = (land, res)
    return out


def start_provinces(root="."):
    """{STATE_X: {tag: provinces}}: who owns each state region at the 1946.1.1 start and with how many provinces,
    from the create_state blocks of common/history/states (a state without owned_provinces counts 0)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "common/history/states/*.txt"))):
        for top in parse_tree(_read(p)):
            for s in (top.value if top.kind == "block" else []):
                if s.kind != "block" or not s.key.startswith("s:"):
                    continue
                for cs in s.value:
                    if cs.key != "create_state" or cs.kind != "block":
                        continue
                    f = {c.key: c for c in cs.value}
                    tag = unq(f["country"].value).split(":")[-1] if "country" in f else None
                    op = f.get("owned_provinces")
                    if tag:
                        d = out.setdefault(s.key[2:], {})
                        d[tag] = d.get(tag, 0) + (len(op.value) if op is not None and op.kind == "list" else 0)
    return out


def state_shares(root="."):
    """{(STATE_X, tag): share of the state region's provinces} for split states, from common/history/states. The
    game splits a region's resource caps between split states by this share ("can only support N")."""
    total = {}
    for p in sorted(glob.glob(os.path.join(root, "map_data/state_regions/*.txt"))):
        for n in parse_tree(_read(p)):
            if n.kind == "block" and n.key.startswith("STATE_"):
                pr = next((c.value for c in n.value if c.key == "provinces" and c.kind == "list"), [])
                total[n.key] = len(pr)
    own = {}
    for p in glob.glob(os.path.join(root, "common/history/states/*.txt")):
        for top in parse_tree(_read(p)):
            for s in (top.value if top.kind == "block" else []):
                if s.kind != "block" or not s.key.startswith("s:"):
                    continue
                for cs in s.value:
                    if cs.key != "create_state" or cs.kind != "block":
                        continue
                    f = {c.key: c for c in cs.value}
                    tag = unq(f["country"].value).split(":")[-1] if "country" in f else None
                    op = f.get("owned_provinces")
                    if tag and op is not None and op.kind == "list" and total.get(s.key[2:]):
                        own[(s.key[2:], tag)] = len(op.value) / total[s.key[2:]]
    return own


ARABLE = "arable_land"


class Caps:
    """Map capacity per (state region, owner, resource) for the buildings the game caps (econ audit follow-up,
    3 Dec 2026): capped_resources and discovered `resource` deposits per building type, and arable land shared by
    the buildings whose group uses rural land (farms, ranches, plantations, logging camps; subsistence
    buildings excluded, the game sizes them to what is left). A split state region gets its owner's share of the
    region's amount by provinces (state_shares), rounded to the nearest level: what the game logs as "can only
    support N" for split states (Luxembourg 2 of Wallonia's 15, Spanish Inner Morocco 1 of 9, North Rhine 4 of 6).
    """

    def __init__(self, root="."):
        self.regions = state_regions(root)
        self.arable = arable(root)
        self.shares = state_shares(root)
        info = building_info(root)
        self.rural = {b for b, d in info.items() if d["land_usage"] == "rural" and not d["subsistence"]}

    def key(self, state, owner, building):
        """The capacity this building draws on in (state, owner): (state, owner, resource), or None if uncapped."""
        if not state or not building:
            return None
        d = self.regions.get(state)
        if d is None:
            return None
        if building in d["capped"] or building in d["resource"]:
            return (state, owner, building)
        if building in self.rural:
            return (state, owner, ARABLE)
        return None

    def cap(self, key):
        state, owner, res = key
        d = self.regions[state]
        if res == ARABLE:
            total = self.arable.get(state, (0, []))[0]
        elif res in d["capped"]:
            total = d["capped"][res]
        else:
            total = d["resource"].get(res, 0)
        share = self.shares.get((state, owner))
        return total if share is None else int(total * share + 0.5)

    def usage(self, files, levels=None):
        """Counter {key: levels} over every create_building row (levels: optional {row.id: n} overrides)."""
        import collections
        used = collections.Counter()
        for bf in files:
            for r in bf.rows:
                k = self.key(r.state, r.owner, r.building)
                if k is not None:
                    used[k] += levels.get(r.id, r.levels) if levels else r.levels
        return used

    def violations(self, files, levels=None):
        """[(key, used, cap)] where a state's buildings exceed its map capacity."""
        used = self.usage(files, levels)
        return sorted((k, n, self.cap(k)) for k, n in used.items() if n > self.cap(k))


def default_pm(gp):
    """The PM a group runs on when history names none: the group's first PM, skipping the labour-intensive rung
    (pm_labour_intensive_*), which is listed first in the automation and staffing groups but is never their default
    (pm_no_automation and pm_standard_staffing carry is_default = yes). None for an empty group."""
    for p in gp:
        if not p.startswith("pm_labour_intensive_"):
            return p
    return gp[0] if gp else None
