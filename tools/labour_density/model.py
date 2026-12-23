"""Game data for the labour-density rule: production methods, groups, buildings, goods and the 1946 history.

Stdlib only; run from the mod root (`python3 -m tools.labour_density ...`). Values are per level at base prices
(common/goods `cost`): goods in `workforce_scaled`, jobs in `level_scaled`, throughput in `unscaled`, as the
engine and tools/start_history/gamedata.py read them.
"""
from __future__ import annotations

import collections
import glob
import os
import re

from tools.start_history import parse as P
from tools.start_history.parse import parse_tree

WAGE_WEIGHT_DEFAULT = 1.0


def _read(path):
    return open(path, encoding="utf-8-sig").read()


def _blocks(folder, root):
    for path in sorted(glob.glob(os.path.join(root, "common", folder, "*.txt"))):
        for n in parse_tree(_read(path)):
            if n.kind == "block":
                yield os.path.relpath(path, root), n


def _get(node, key):
    for c in node.value if node.kind == "block" else []:
        if c.key == key:
            return c
    return None


class Data:
    def __init__(self, root="."):
        self.root = root
        self.goods = {}
        for _, n in _blocks("goods", root):
            c = _get(n, "cost")
            if c is not None and c.kind == "scalar":
                self.goods[n.key] = float(c.value)
        self.pm, self.pm_file = {}, {}
        for f, n in _blocks("production_methods", root):
            d = {"in": collections.Counter(), "out": collections.Counter(), "emp": collections.Counter(),
                 "thr": 0.0, "techs": [], "other": [],
                 "default": _get(n, "is_default") is not None and _get(n, "is_default").value == "yes"}

            def walk(nodes, path):
                for c in nodes:
                    if c.kind == "block":
                        walk(c.value, path + [c.key])
                    elif c.kind == "scalar":
                        try:
                            x = float(c.value)
                        except ValueError:
                            continue
                        m = re.match(r"goods_(input|output)_(\w+)_add$", c.key)
                        e = re.match(r"building_employment_(\w+)_add$", c.key)
                        if m and "workforce_scaled" in path:
                            d["in" if m.group(1) == "input" else "out"][m.group(2)] += x
                        elif e and "level_scaled" in path:
                            d["emp"][e.group(1)] += x
                        elif c.key == "building_throughput_add" and "building_modifiers" in path:
                            d["thr"] += x
                        elif "building_modifiers" in path:
                            d["other"].append((tuple(path), c.key, x))
            walk(n.value, [])
            t = _get(n, "unlocking_technologies")
            d["techs"] = list(t.value) if t is not None and t.kind == "list" else []
            self.pm[n.key] = d
            self.pm_file[n.key] = f
        self.pmg, self.pmg_ai = {}, {}
        for _, n in _blocks("production_method_groups", root):
            c = _get(n, "production_methods")
            self.pmg[n.key] = list(c.value) if c is not None and c.kind == "list" else []
            a = _get(n, "ai_selection")
            self.pmg_ai[n.key] = a.value if a is not None else None
        self.bld, self.bld_file = {}, {}
        for f, n in _blocks("buildings", root):
            c = _get(n, "production_method_groups")
            g = _get(n, "building_group")
            self.bld[n.key] = {"pmgs": list(c.value) if c is not None and c.kind == "list" else [],
                               "bg": g.value if g is not None else None,
                               "construction": (_get(n, "required_construction").value
                                                if _get(n, "required_construction") is not None else None)}
            self.bld_file[n.key] = f
        self.bg_parent = {}
        for _, n in _blocks("building_groups", root):
            p = _get(n, "parent_group")
            self.bg_parent[n.key] = p.value if p is not None else None
        self.ww = {}
        for f, n in _blocks("pop_types", root):
            w = _get(n, "wage_weight")
            if w is not None:
                self.ww[n.key] = float(w.value)

    # ---------- per PM ----------
    def va(self, pm):
        d = self.pm.get(pm)
        if d is None:
            return 0.0
        return (sum(q * self.goods.get(g, 0) for g, q in d["out"].items())
                - sum(q * self.goods.get(g, 0) for g, q in d["in"].items()))

    def jobs(self, pm):
        return sum(self.pm[pm]["emp"].values()) if pm in self.pm else 0.0

    def bg_chain(self, bg):
        out = []
        while bg:
            out.append(bg)
            bg = self.bg_parent.get(bg)
        return out

    # ---------- per building ----------
    def groups(self, b):
        return [(g, self.pmg.get(g, [])) for g in self.bld[b]["pmgs"]]

    def default_pm(self, gp):
        """The group's default PM: the one with is_default = yes, else the first. Honoured only where part 2 puts a
        PM ahead of the default (the automation and staffing groups): the rule's checks were sized on the first PM of
        every other group, and some base groups carry an is_default PM the rule never counted (military aircraft)."""
        if any(p.startswith("pm_labour_intensive_") for p in gp):
            for p in gp:
                if self.pm.get(p, {}).get("default"):
                    return p
        return gp[0]

    def effective(self, b, pms):
        """The PM of each group: the first of `pms` in the group, else the group's default PM."""
        out = []
        for g, gp in self.groups(b):
            sel = [p for p in pms if p in gp]
            out += sel[:1] or ([self.default_pm(gp)] if gp else [])
        return out

    def combo_va(self, pms):
        """Value added per level of a PM set: goods VA plus throughput x the set's goods VA (as check_ladders)."""
        base = sum(self.va(p) for p in pms)
        thr = sum(self.pm[p]["thr"] for p in pms if p in self.pm)
        return base * (1 + thr)

    def combo_jobs(self, pms):
        return sum(self.jobs(p) for p in pms)

    def combo_emp(self, pms):
        e = collections.Counter()
        for p in pms:
            if p in self.pm:
                e.update(self.pm[p]["emp"])
        return e

    def default_jobs(self, b):
        return self.combo_jobs(self.effective(b, []))


GAME_DATA = ("common/production_methods", "common/production_method_groups", "common/buildings",
             "common/building_groups", "common/goods", "common/pop_types")


def extract_at(root, ref, paths=GAME_DATA):
    """A TemporaryDirectory holding `paths` as they are at git `ref` (git archive). LD_TMP picks its parent folder."""
    import io
    import subprocess
    import tarfile
    import tempfile
    blob = subprocess.run(["git", "-C", root, "archive", ref, *paths], capture_output=True, check=True).stdout
    td = tempfile.TemporaryDirectory(dir=os.environ.get("LD_TMP"))
    tarfile.open(fileobj=io.BytesIO(blob)).extractall(td.name, filter="data")
    return td


def history(root=".", ref=None):
    """[(owner, state, building, levels, pms, row, bf)] for every create_building block."""
    files = P.parse_all_at(root, ref) if ref else P.parse_all(root)
    out = []
    for bf in files:
        for r in bf.rows:
            if r.building and r.owner:
                out.append((r.owner, r.state, r.building, r.levels, list(r.pms), r, bf))
    return files, out


def reference_pms(data, rows, building, skip_automation=True):
    """The building's 1946 reference PM set: per group, the PM with the most history levels (the group's first PM
    where history names none of it), automation groups at their default PM (no rung)."""
    count = collections.defaultdict(collections.Counter)
    for owner, state, b, lv, pms, *_ in rows:
        if b != building:
            continue
        for g, p in zip(data.bld[building]["pmgs"], data.effective(building, pms)):
            count[g][p] += lv
    out = []
    for g, gp in data.groups(building):
        if not gp:
            continue
        if skip_automation and "automation" in g:
            out.append(data.default_pm(gp))
            continue
        c = count.get(g)
        if c:
            best = max(gp, key=lambda p: (c.get(p, 0), -gp.index(p)))
            out.append(best)
        else:
            out.append(data.default_pm(gp))
    return out
