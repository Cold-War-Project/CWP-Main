"""GDP model for start-history changes, calibrated on one observer save.

    GDP_pred = GDP_save + sum(d_levels x VA_per_level x 52) / r_tag

- VA per level (weekly) = (goods_sales - goods_cost) / levels for each country and building type, from
  tools/econ_bench/save.py:extract. The econ_bench extract aggregates by building type, so VA is per
  country x building (the PM mix of that country), not per PM.
- Government, military and construction buildings sell nothing and are paid from the budget: their goods
  and wages are not in the building entries, and the save's GDP does not subtract them (the producing
  buildings' VA alone is ~0.91 of GDP, median over tags over 2M). So their direct VA is 0. Their demand
  effect (construction goods bought from domestic producers) is not modelled.
- r_tag = sum(VA) x 52 / GDP for the tag (the plan's 0.885 is the world value; the per-tag value is used,
  clamped to [0.6, 1.2], else the world median).
- A building type new to a country takes the world median VA per level times the country's price index
  (its VA per level over the world median, level-weighted, on the types it has).

The save is parsed once (about a minute) and cached as a pickle under ~/.cache/start_history/.
"""
from __future__ import annotations

import gzip
import hashlib
import os
import pickle
import random
import re
import statistics as st
import sys

from tools.econ_bench.save import (extract, read_text, top_section, db_entries, field, fnum, sub_block,
                                   sub_values, channel_last)
from tools.econ_bench.sectors import goods_list

CACHE = os.path.join(os.path.expanduser("~"), ".cache", "start_history")
R_CLAMP = (0.6, 1.2)


def _extra(text: str) -> dict:
    """Per tag: construction wages and goods (weekly), output and input quantities per good (weekly),
    construction sector levels by PM."""
    names = [n for n, _ in goods_list()]
    tag_of, out = {}, {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        tg = field(b, "definition")
        if not tg:
            continue
        tg = tg.strip('"')
        tag_of[cid] = tg
        bud = sub_block(b, "budget")
        cbb = bud[bud.find("country_building_budget"):]
        out[tg] = {"cons_wages": sub_values(cbb, "government_wages").get("building_construction_sector", 0.0),
                   "cons_goods": sub_values(cbb, "construction_goods").get("building_construction_sector", 0.0),
                   "produced": {}, "consumed": {}, "cons_pms": {}}
    state_owner = {sid: field(b, "country") for sid, b in db_entries(top_section(text, "states"))}
    for _, b in db_entries(top_section(text, "building_manager")):
        tg = tag_of.get(state_owner.get(field(b, "state", default="")))
        if tg is None:
            continue
        o = out[tg]
        for g, v in re.findall(r"(\d+)=\{\s*value=([\d.]+)", sub_block(b, "output_goods")):
            n = names[int(g)] if int(g) < len(names) else g
            o["produced"][n] = o["produced"].get(n, 0.0) + float(v)
        for g, v in re.findall(r"(\d+)=\{\s*value=([\d.]+)", sub_block(b, "input_goods")):
            n = names[int(g)] if int(g) < len(names) else g
            o["consumed"][n] = o["consumed"].get(n, 0.0) + float(v)
        if field(b, "building") == "building_construction_sector":
            pm = re.search(r"^\tproduction_methods=\{([^}]*)\}", b, re.M)
            lv = fnum(b, "levels")
            for p in (pm.group(1).replace('"', "").split() if pm else ["?"]):
                o["cons_pms"][p] = o["cons_pms"].get(p, 0.0) + lv
    return out


def load_save(path: str) -> dict:
    os.makedirs(CACHE, exist_ok=True)
    st_ = os.stat(path)
    key = hashlib.sha1(f"{os.path.abspath(path)}|{st_.st_size}|{st_.st_mtime}|v2".encode()).hexdigest()[:16]
    cp = os.path.join(CACHE, f"save-{key}.pkl")
    if os.path.exists(cp):
        return pickle.load(open(cp, "rb"))
    d = extract(path, pm_top=0)
    ex = _extra(read_text(path))
    for tg, c in d["countries"].items():
        c.update(ex.get(tg.split("~")[0], {}))
    pickle.dump(d, open(cp, "wb"))
    return d


class Model:
    def __init__(self, save: dict, min_gdp=0.0):
        self.save = save
        self.c = {t: c for t, c in save["countries"].items() if "~" not in t}
        self.va = {}
        for t, c in self.c.items():
            self.va[t] = {b: (x["sales"] - x["inputs"]) / x["levels"]
                          for b, x in c["buildings"].items() if x["levels"] > 0 and x["sales"] > 0}
        per = {}
        for t, d in self.va.items():
            for b, v in d.items():
                per.setdefault(b, []).append(v)
        self.median = {b: st.median(v) for b, v in per.items()}
        rs = [self.r_raw(t) for t, c in self.c.items() if c["gdp"] > 2e6]
        self.r_world = st.median([r for r in rs if r])

    def levels(self, t, b):
        x = self.c[t]["buildings"].get(b)
        return x["levels"] if x else 0.0

    def va_sum(self, t):
        return sum(v * self.levels(t, b) for b, v in self.va[t].items())

    def r_raw(self, t):
        g = self.c[t]["gdp"]
        return self.va_sum(t) * 52 / g if g > 0 else None

    def r(self, t):
        x = self.r_raw(t)
        return x if x and R_CLAMP[0] <= x <= R_CLAMP[1] else self.r_world

    def price_index(self, t, types=None):
        num = den = 0.0
        for b, v in self.va[t].items():
            if types is not None and b not in types:
                continue
            lv = self.levels(t, b)
            m = self.median.get(b)
            if m and m > 0:
                num += v * lv
                den += m * lv
        return num / den if den > 0 else 1.0

    def va_per_level(self, t, b):
        if b in self.va.get(t, {}):
            return self.va[t][b], "own"
        if b in self.median:
            return self.median[b] * self.price_index(t), "median"
        return 0.0, "none"   # government, military, construction: not in GDP

    def predict(self, t, deltas: dict) -> float:
        g = self.c[t]["gdp"]
        add = sum(d * self.va_per_level(t, b)[0] for b, d in deltas.items())
        return g + add * 52 / self.r(t)


def gate_holdout(m: Model, splits=20, min_gdp=2e6, tol=0.15, seed=1946):
    """Fit VA on half the building types and predict the rest with world median x price index (the
    fallback for types new to a country). Per tag: GDP error = (predicted - actual held-out VA) / total VA.
    Returns (share of tags within tol per split, details of the first split)."""
    types = sorted(m.median)
    rnd = random.Random(seed)
    shares, first = [], None
    for k in range(splits):
        held = set(rnd.sample(types, len(types) // 2))
        fit = set(types) - held
        # medians from the fit half of the countries' data is not needed: types are split, not tags
        res = {}
        for t, c in m.c.items():
            if c["gdp"] < min_gdp:
                continue
            tot = m.va_sum(t)
            if tot <= 0:
                continue
            pi = m.price_index(t, fit)
            act = sum(v * m.levels(t, b) for b, v in m.va[t].items() if b in held)
            pred = sum(m.median[b] * pi * m.levels(t, b) for b in m.va[t] if b in held)
            res[t] = (pred - act) / tot
        ok = sum(1 for e in res.values() if abs(e) <= tol)
        shares.append(ok / len(res))
        if first is None:
            first = res
    return shares, first


def gdp_channel(path: str, tags) -> dict:
    """{tag: [gdp samples]} from a (possibly gzipped) save, reading only the country manager."""
    raw = gzip.open(path).read() if path.endswith(".gz") else open(path, "rb").read()
    text = raw[raw.index(b"\n") + 1:].decode("utf-8", "replace")
    out = {}
    for _, b in db_entries(top_section(text, "country_manager")):
        tg = (field(b, "definition") or "").strip('"')
        if tg in tags:
            mm = re.search(r"^\tgdp=\{.*?values=\{([^}]*)\}", b, re.M | re.S)
            out[tg] = [float(x) for x in mm.group(1).split()] if mm else None
    return out


def did(before: list, after: list, tag: str, peers: list, n_boot=4000, seed=7):
    """Difference in differences of tag GDP over the sum of its peers, between two sets of saves.
    Returns (change, low 2.5%, high 97.5%, n_before, n_after)."""
    def ratios(paths):
        out = []
        for p in paths:
            g = gdp_channel(p, set(peers) | {tag})
            if g.get(tag) and all(g.get(x) for x in peers):
                out.append(g[tag][-1] / sum(g[x][-1] for x in peers))
        return out
    b, a = ratios(before), ratios(after)
    est = st.mean(a) / st.mean(b) - 1
    rnd = random.Random(seed)
    bs = sorted(st.mean([rnd.choice(a) for _ in a]) / st.mean([rnd.choice(b) for _ in b]) - 1 for _ in range(n_boot))
    return est, bs[int(0.025 * n_boot)], bs[int(0.975 * n_boot)], len(b), len(a)


def building_goods(path: str) -> dict:
    """{tag: {building: {levels, in: {good: weekly}, out: {good: weekly}}}} summed over the save's building entries
    (input and output goods at the save's throughput and staffing). Cached like load_save."""
    os.makedirs(CACHE, exist_ok=True)
    st_ = os.stat(path)
    key = hashlib.sha1(f"{os.path.abspath(path)}|{st_.st_size}|{st_.st_mtime}|goods1".encode()).hexdigest()[:16]
    cp = os.path.join(CACHE, f"goods-{key}.pkl")
    if os.path.exists(cp):
        return pickle.load(open(cp, "rb"))
    names = [n for n, _ in goods_list()]
    text = read_text(path)
    tag_of = {cid: (field(b, "definition") or "").strip('"') for cid, b in db_entries(top_section(text, "country_manager"))}
    state_owner = {sid: field(b, "country") for sid, b in db_entries(top_section(text, "states"))}
    out = {}
    for _, b in db_entries(top_section(text, "building_manager")):
        tg = tag_of.get(state_owner.get(field(b, "state", default="")))
        bt = field(b, "building")
        if not tg or not bt:
            continue
        bt = bt.strip('"')
        x = out.setdefault(tg, {}).setdefault(bt, {"levels": 0.0, "in": {}, "out": {}})
        x["levels"] += fnum(b, "levels")
        for key_, blk in (("in", "input_goods"), ("out", "output_goods")):
            for g, v in re.findall(r"(\d+)=\{\s*value=([\d.]+)", sub_block(b, blk)):
                n = names[int(g)] if int(g) < len(names) else g
                x[key_][n] = x[key_].get(n, 0.0) + float(v)
    pickle.dump(out, open(cp, "wb"))
    return out


def state_labour(path: str) -> dict:
    """{(STATE_X, tag): {pop, salaried, subsisting, unemployed, bld: {building: [levels, employees, sales, cost]}}}
    from a save's states (pop_statistics) and building entries (previous_staffing = employees). Cached like load_save."""
    os.makedirs(CACHE, exist_ok=True)
    st_ = os.stat(path)
    key = hashlib.sha1(f"{os.path.abspath(path)}|{st_.st_size}|{st_.st_mtime}|states1".encode()).hexdigest()[:16]
    cp = os.path.join(CACHE, f"states-{key}.pkl")
    if os.path.exists(cp):
        return pickle.load(open(cp, "rb"))
    text = read_text(path)
    tag_of = {cid: (field(b, "definition") or "").strip('"') for cid, b in db_entries(top_section(text, "country_manager"))}
    by_id = {}
    for sid, b in db_entries(top_section(text, "states")):
        ps = sub_block(b, "pop_statistics")
        by_id[sid] = ((field(b, "region") or "").strip('"'), tag_of.get(field(b, "country")), {
            "pop": sum(fnum(ps, k, 2) for k in ("population_lower_strata", "population_middle_strata", "population_upper_strata")),
            "salaried": fnum(ps, "population_salaried_workforce", 2),
            "subsisting": fnum(ps, "population_subsisting_workforce", 2),
            "unemployed": fnum(ps, "population_unemployed_workforce", 2), "bld": {}})
    for _, b in db_entries(top_section(text, "building_manager")):
        sid, bt = field(b, "state", default=""), (field(b, "building") or "").strip('"')
        if sid in by_id and bt:
            x = by_id[sid][2]["bld"].setdefault(bt, [0.0, 0.0, 0.0, 0.0])
            x[0] += fnum(b, "levels")
            x[1] += fnum(b, "previous_staffing")
            x[2] += fnum(b, "goods_sales")
            x[3] += fnum(b, "goods_cost")
    out = {(r, t): d for r, t, d in by_id.values() if t}
    pickle.dump(out, open(cp, "wb"))
    return out
