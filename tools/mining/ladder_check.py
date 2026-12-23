#!/usr/bin/env python3
"""Static balance calculator for production methods (Cold War Project).

Reads goods, buildings, building groups, production method groups, production
methods and the start-date building history straight from the script files,
then reports per building and PM combination, at full staffing and per level:

  * inputs, outputs, employment by pop type, headcount (negative types flagged)
  * value added (VA = output value - input value) at base prices, with input
    prices x1.25 and x1.5, and with machine goods at x1.75
  * output per 1,000 workers and input cost per unit of main output
  * labour-replacing rungs and their break-even machine/output price ratio
  * 1946 world supply / industrial demand per good from history x PMs
  * a diff against a saved snapshot (--baseline)

Standard library only. Run from the mod root (or pass --root):

  python3 -I tools/mining/ladder_check.py --out snap.json --report snap.md
  python3 -I tools/mining/ladder_check.py --ref CWP2 --out base.json
  python3 -I tools/mining/ladder_check.py --baseline base.json --report diff.md

See tools/mining/README.md for the definitions behind each number.
"""

import argparse
import itertools
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path

COMBO_CAP = 5000
DEFAULT_MACHINE_GOODS = ("computers", "electronics")
DIFF_THRESHOLD = 0.05
MINING_ROOT_GROUPS = ("bg_mining", "bg_fossil_fuels")
READ_DIRS = (
    "common/goods",
    "common/buildings",
    "common/building_groups",
    "common/production_method_groups",
    "common/production_methods",
    "common/history/buildings",
)

# --------------------------------------------------------------------------
# Paradox script parser
# --------------------------------------------------------------------------

_TOKEN = re.compile(
    r'\s+|#[^\n]*|"(?:[^"\\]|\\.)*"|\?=|<=|>=|!=|==|[{}=<>]|[^\s{}=<>#"!?]+|[!?]'
)
_OPS = {"=", "?=", "<=", ">=", "!=", "==", "<", ">"}


def tokenize(text):
    out = []
    for m in _TOKEN.finditer(text):
        t = m.group(0)
        if t[0].isspace() or t[0] == "#":
            continue
        out.append(t)
    return out


class Block(list):
    """A braced block: a list of (key, op, value) triples or bare values."""

    def get(self, key, default=None):
        for e in self:
            if isinstance(e, tuple) and e[0] == key:
                return e[2]
        return default

    def all(self, key):
        return [e[2] for e in self if isinstance(e, tuple) and e[0] == key]

    def pairs(self):
        return [e for e in self if isinstance(e, tuple)]

    def bare(self):
        return [e for e in self if not isinstance(e, tuple)]


def _unq(t):
    return t[1:-1] if len(t) >= 2 and t[0] == '"' and t[-1] == '"' else t


def parse(text, problems=None, where=""):
    text = text.lstrip("﻿")
    toks = tokenize(text)
    pos = 0
    n = len(toks)

    def block(top):
        nonlocal pos
        b = Block()
        while pos < n:
            t = toks[pos]
            if t == "}":
                pos += 1
                if top and problems is not None:
                    problems.append(f"{where}: unbalanced '}}' at top level")
                    continue
                return b
            if t == "{":
                pos += 1
                b.append(block(False))
                continue
            if pos + 1 < n and toks[pos + 1] in _OPS:
                op = toks[pos + 1]
                pos += 2
                if pos < n and toks[pos] == "{":
                    pos += 1
                    val = block(False)
                elif pos < n:
                    val = _unq(toks[pos])
                    pos += 1
                    # rgb{..} / hsv{..} style values
                    if pos < n and toks[pos] == "{" and val in ("rgb", "hsv", "hsv360"):
                        pos += 1
                        val = block(False)
                else:
                    val = ""
                b.append((_unq(t), op, val))
                continue
            pos += 1
            b.append(_unq(t))
        if not top and problems is not None:
            problems.append(f"{where}: missing '}}' at end of file")
        return b

    return block(True)


def read_dir(root, rel, problems):
    """Parse every .txt file in a folder; returns list of (file, Block)."""
    d = Path(root) / rel
    res = []
    if not d.is_dir():
        problems.append(f"{rel}: folder missing")
        return res
    for f in sorted(d.glob("*.txt")):
        txt = f.read_text(encoding="utf-8-sig", errors="replace")
        res.append((f"{rel}/{f.name}", parse(txt, problems, f"{rel}/{f.name}")))
    return res


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


# --------------------------------------------------------------------------
# Database loading
# --------------------------------------------------------------------------

_GOODS_KEY = re.compile(r"^goods_(input|output)_(.+)_add$")
_EMP_KEY = re.compile(r"^building_employment_(.+)_add$")


def load_pm(block, problems, key):
    """Extract the economic content of one production method."""
    pm = {
        "inputs": defaultdict(float),          # per level, full staffing
        "outputs": defaultdict(float),
        "employment": defaultdict(float),
        "throughput": 0.0,
        "unscaled_goods": defaultdict(float),  # per building, not per level
        "unlocking_technologies": [],
        "unlocking_laws": [],
        "disallowing_laws": [],
        "unlocking_production_methods": [],
        "is_default": False,
        "other_building_modifiers": [],
    }
    for field in ("unlocking_technologies", "unlocking_laws", "disallowing_laws",
                  "unlocking_production_methods"):
        v = block.get(field)
        if isinstance(v, Block):
            pm[field] = [x for x in v.bare() if isinstance(x, str)]
    pm["is_default"] = block.get("is_default") == "yes"
    bm = block.get("building_modifiers")
    if isinstance(bm, Block):
        for scale, _, sub in bm.pairs():
            if not isinstance(sub, Block):
                continue
            for k, _, v in sub.pairs():
                val = num(v)
                g = _GOODS_KEY.match(k)
                e = _EMP_KEY.match(k)
                if g:
                    if scale in ("workforce_scaled", "level_scaled", "throughput_scaled"):
                        pm["inputs" if g.group(1) == "input" else "outputs"][g.group(2)] += val
                    elif scale == "unscaled":
                        sign = -1 if g.group(1) == "input" else 1
                        pm["unscaled_goods"][g.group(2)] += sign * val
                    else:
                        problems.append(f"{key}: goods key {k} in unknown block {scale}")
                elif e:
                    if scale in ("level_scaled", "workforce_scaled"):
                        pm["employment"][e.group(1)] += val
                    else:
                        problems.append(f"{key}: employment key {k} in {scale} (ignored)")
                elif k == "building_throughput_add":
                    pm["throughput"] += val
                else:
                    pm["other_building_modifiers"].append(f"{scale}.{k}={v}")
    return pm


def group_ancestry(groups, g):
    seen = []
    while g and g not in seen:
        seen.append(g)
        g = groups.get(g, {}).get("parent_group")
    return seen


def load_db(root):
    problems = []
    db = {"goods": {}, "buildings": {}, "pmgs": {}, "pms": {}, "groups": {}}
    for f, b in read_dir(root, "common/goods", problems):
        for k, _, v in b.pairs():
            if isinstance(v, Block):
                db["goods"][k] = {"cost": num(v.get("cost")), "category": v.get("category"),
                                  "local": v.get("local") == "yes"}
    for f, b in read_dir(root, "common/building_groups", problems):
        for k, _, v in b.pairs():
            if isinstance(v, Block):
                db["groups"][k] = {"parent_group": v.get("parent_group")}
    for f, b in read_dir(root, "common/production_methods", problems):
        for k, _, v in b.pairs():
            if isinstance(v, Block):
                if k in db["pms"]:
                    problems.append(f"duplicate PM {k} ({f}); later one used")
                pm = load_pm(v, problems, k)
                pm["file"] = f
                db["pms"][k] = pm
    for f, b in read_dir(root, "common/production_method_groups", problems):
        for k, _, v in b.pairs():
            if isinstance(v, Block):
                lst = v.get("production_methods")
                pms = [x for x in lst.bare()] if isinstance(lst, Block) else []
                db["pmgs"][k] = {"pms": pms, "file": f}
    for f, b in read_dir(root, "common/buildings", problems):
        for k, _, v in b.pairs():
            if isinstance(v, Block):
                lst = v.get("production_method_groups")
                pmgs = [x for x in lst.bare()] if isinstance(lst, Block) else []
                grp = v.get("building_group")
                db["buildings"][k] = {"pmgs": pmgs, "building_group": grp, "file": f}
    # references
    for bk, bd in db["buildings"].items():
        for g in bd["pmgs"]:
            if g not in db["pmgs"]:
                problems.append(f"{bk}: PMG {g} not defined")
        anc = group_ancestry(db["groups"], bd["building_group"])
        bd["is_mining"] = any(a in MINING_ROOT_GROUPS for a in anc)
    for gk, gd in db["pmgs"].items():
        for p in gd["pms"]:
            if p not in db["pms"]:
                problems.append(f"{gk}: PM {p} not defined")
    for pk, pm in db["pms"].items():
        for side in ("inputs", "outputs"):
            for g in pm[side]:
                if g not in db["goods"]:
                    problems.append(f"{pk}: {side[:-1]} good {g} not in common/goods")
    db["problems"] = problems
    return db


def default_pm(db, pmg):
    pms = [p for p in db["pmgs"][pmg]["pms"] if p in db["pms"]]
    for p in pms:
        if db["pms"][p]["is_default"]:
            return p
    return pms[0] if pms else None


# --------------------------------------------------------------------------
# Combination maths
# --------------------------------------------------------------------------

def combine(db, pms):
    inputs, outputs, emp = defaultdict(float), defaultdict(float), defaultdict(float)
    tp = 0.0
    unscaled = defaultdict(float)
    for p in pms:
        d = db["pms"][p]
        for g, v in d["inputs"].items():
            inputs[g] += v
        for g, v in d["outputs"].items():
            outputs[g] += v
        for t, v in d["employment"].items():
            emp[t] += v
        for g, v in d["unscaled_goods"].items():
            unscaled[g] += v
        tp += d["throughput"]
    mult = 1.0 + tp
    # an input and an output of the same good net out in the game's ledger;
    # keep both sides as written, VA handles it.
    inputs = {g: v * mult for g, v in inputs.items() if v}
    outputs = {g: v * mult for g, v in outputs.items() if v}
    return inputs, outputs, {t: v for t, v in emp.items() if v}, tp, dict(unscaled)


def value(goods, db, scale=None):
    tot = 0.0
    for g, v in goods.items():
        c = db["goods"].get(g, {}).get("cost", 0.0)
        tot += v * c * (scale(g) if scale else 1.0)
    return tot


def metrics(db, pms, machine):
    inputs, outputs, emp, tp, unscaled = combine(db, pms)
    vin = value(inputs, db)
    vout = value(outputs, db)
    head = sum(emp.values())
    main = None
    if outputs:
        main = max(outputs, key=lambda g: (outputs[g] * db["goods"].get(g, {}).get("cost", 0), g))
    vin_m = value(inputs, db, lambda g: 1.75 if g in machine else 1.0)
    m = {
        "pms": list(pms),
        "inputs": {g: round(v, 4) for g, v in sorted(inputs.items())},
        "outputs": {g: round(v, 4) for g, v in sorted(outputs.items())},
        "employment": {t: round(v, 4) for t, v in sorted(emp.items())},
        "headcount": round(head, 4),
        "negative_types": sorted(t for t, v in emp.items() if v < 0),
        "throughput_add": round(tp, 4),
        "input_value": round(vin, 4),
        "output_value": round(vout, 4),
        "va_base": round(vout - vin, 4),
        "va_in125": round(vout - 1.25 * vin, 4),
        "va_in150": round(vout - 1.5 * vin, 4),
        "va_machine175": round(vout - vin_m, 4),
        "machine_value": round(value(inputs, db, lambda g: 1.0 if g in machine else 0.0), 4),
        "main_output": main,
        "main_output_units": round(outputs.get(main, 0.0), 4) if main else 0.0,
        "output_units_per_1000_workers": round(1000 * outputs.get(main, 0.0) / head, 4) if main and head > 0 else None,
        "output_value_per_1000_workers": round(1000 * vout / head, 4) if head > 0 else None,
        "input_cost_per_unit": round(vin / outputs[main], 4) if main and outputs.get(main) else None,
    }
    if unscaled:
        m["unscaled_goods_per_building"] = unscaled
    return m


def enumerate_building(db, bk, machine, cap):
    bd = db["buildings"][bk]
    groups = [g for g in bd["pmgs"] if g in db["pmgs"]]
    choices = [[p for p in db["pmgs"][g]["pms"] if p in db["pms"]] for g in groups]
    choices = [c for c in choices if c]
    total = 1
    for c in choices:
        total *= len(c)
    combos = []
    for i, combo in enumerate(itertools.product(*choices)):
        if i >= cap:
            break
        combos.append(metrics(db, combo, machine))
    default = [default_pm(db, g) for g in groups if default_pm(db, g)]
    top = [c[-1] for c in choices]
    if total <= cap:
        best = max(combos, key=lambda m: (m["va_base"], -m["headcount"])) if combos else None
        best_method = "exhaustive"
    else:
        # coordinate ascent from the default (VA is nearly additive per group)
        cur = list(default)
        for _ in range(5):
            changed = False
            for gi, c in enumerate(choices):
                scores = []
                for p in c:
                    trial = cur[:gi] + [p] + cur[gi + 1:]
                    scores.append((metrics(db, trial, machine)["va_base"], p))
                bp = max(scores)[1]
                if bp != cur[gi]:
                    cur[gi] = bp
                    changed = True
            if not changed:
                break
        best = metrics(db, cur, machine)
        best_method = "coordinate-ascent (combos capped)"
    neg_head = [m for m in combos if m["negative_types"] or m["headcount"] < 0]
    return {
        "file": bd["file"],
        "building_group": bd["building_group"],
        "is_mining": bd["is_mining"],
        "pmgs": groups,
        "combo_count": total,
        "capped": total > cap,
        "default": metrics(db, default, machine) if default else None,
        "best": best,
        "best_method": best_method,
        "top": metrics(db, top, machine) if top else None,
        "combos": combos,
        "combo_va": {"|".join(m["pms"]): m["va_base"] for m in combos},
        "negative_headcount_combos": len(neg_head),
        "negative_va_combos": sum(1 for m in combos if m["va_base"] < 0),
    }


def machine_goods(db, extra):
    """Computers and electronics, plus every good an automation PMG consumes
    that is also consumed by a robotic/automation PM (the automation bundle)."""
    found = set(g for g in DEFAULT_MACHINE_GOODS if g in db["goods"])
    for gk, gd in db["pmgs"].items():
        if "automation" not in gk:
            continue
        for p in gd["pms"]:
            pm = db["pms"].get(p)
            if not pm:
                continue
            for g in pm["inputs"]:
                if g in ("computers", "electronics", "semiconductors"):
                    found.add(g)
    found.update(extra or [])
    return sorted(found)


def pm_alone(db, p, machine):
    return metrics(db, [p], machine)


def labour_rungs(db, machine):
    """PMs that add machine goods over the PM before them in a group.

    kind "labour-replacing": fewer jobs than the PM before it; "machine bundle": same or more jobs.
    Break-even is measured against the PM before it. Jack's rule at machine goods x1.75: the rung must
    not beat the best lower rung that uses less machine goods (the alternative a country short of
    computers falls back to); `beats_best_lower_at_machine_175` is that test. The older per-rung list
    (`beats_lower_rungs_at_machine_175`, every lower rung with no machine goods that it beats) is kept
    for information: a rung built on a better method rung always beats the methods below that one.
    """
    res = []
    for gk, gd in sorted(db["pmgs"].items()):
        pms = [p for p in gd["pms"] if p in db["pms"]]
        for i in range(1, len(pms)):
            lo, hi = db["pms"][pms[i - 1]], db["pms"][pms[i]]
            djobs = sum(hi["employment"].values()) - sum(lo["employment"].values())
            dm = {g: hi["inputs"].get(g, 0) - lo["inputs"].get(g, 0) for g in machine}
            dm = {g: v for g, v in dm.items() if v > 0}
            if not dm:
                continue
            a = pm_alone(db, pms[i], machine)
            b = pm_alone(db, pms[i - 1], machine)
            mval = sum(v * db["goods"][g]["cost"] for g, v in
                       ((g, hi["inputs"].get(g, 0) - lo["inputs"].get(g, 0)) for g in machine))
            if mval <= 0:
                continue
            d_out = a["output_value"] - b["output_value"]
            d_nonm = (a["input_value"] - b["input_value"]) - mval
            ratio = (d_out - d_nonm) / mval if mval > 0 else None
            beats = []
            best = None
            for j in range(i):
                lower = pm_alone(db, pms[j], machine)
                if not any(db["pms"][pms[j]]["inputs"].get(g, 0) > 0 for g in machine):
                    if a["va_machine175"] > lower["va_machine175"] + 1e-9:
                        beats.append(pms[j])
                if lower["machine_value"] < a["machine_value"] - 1e-9:
                    if best is None or lower["va_machine175"] > best[1]:
                        best = (pms[j], lower["va_machine175"])
            res.append({
                "pmg": gk, "pm": pms[i], "below": pms[i - 1],
                "kind": "labour-replacing" if djobs < 0 else "machine bundle",
                "delta_jobs": round(djobs, 2),
                "delta_machine_units": dm,
                "delta_output_value": round(d_out, 2),
                "delta_other_input_value": round(d_nonm, 2),
                "delta_machine_value": round(mval, 2),
                "break_even_ratio": round(ratio, 4) if ratio is not None else None,
                "best_lower_at_machine_175": best[0] if best else None,
                "beats_best_lower_at_machine_175": bool(best and a["va_machine175"] > best[1] + 1e-9),
                "beats_lower_rungs_at_machine_175": beats,
            })
    return res


# --------------------------------------------------------------------------
# Start-date history
# --------------------------------------------------------------------------

def _sum_levels(b):
    tot = 0.0
    for k, _, v in b.pairs():
        if k == "levels":
            tot += num(v)
        elif isinstance(v, Block):
            tot += _sum_levels(v)
    return tot


def start_buildings(root, db, problems):
    found = []
    notes = []

    def walk(b, ctx, f):
        for k, _, v in b.pairs():
            if not isinstance(v, Block):
                continue
            if k == "create_building":
                bk = v.get("building")
                lv = num(v.get("level"), 0.0)
                own = v.get("add_ownership")
                if isinstance(own, Block):
                    lv += _sum_levels(own)
                apm = v.get("activate_production_methods")
                pms = [x for x in apm.bare()] if isinstance(apm, Block) else []
                found.append({"building": bk, "levels": lv, "pms": pms, "file": f,
                              "state": ctx.get("state"), "owner": ctx.get("owner"),
                              "conditional": ctx.get("cond", False)})
            else:
                c = dict(ctx)
                if k.startswith("s:"):
                    c["state"] = k[2:]
                elif k.startswith("region_state:"):
                    c["owner"] = k[13:]
                elif k in ("if", "else_if", "else"):
                    c["cond"] = True
                walk(v, c, f)

    for f, b in read_dir(root, "common/history/buildings", problems):
        walk(b, {}, f)
    if any(x["conditional"] for x in found):
        notes.append("%d create_building inside if/else blocks counted as if true"
                     % sum(1 for x in found if x["conditional"]))
    return found, notes


def start_balance(db, found, machine, problems):
    supply, demand = defaultdict(float), defaultdict(float)
    per_building = defaultdict(lambda: {"levels": 0.0, "entries": 0})
    unknown = defaultdict(int)
    for e in found:
        bk = e["building"]
        bd = db["buildings"].get(bk)
        if not bd:
            unknown[f"building {bk}"] += 1
            continue
        chosen = []
        for g in bd["pmgs"]:
            if g not in db["pmgs"]:
                continue
            pick = [p for p in e["pms"] if p in db["pmgs"][g]["pms"]]
            chosen.append(pick[0] if pick else default_pm(db, g))
        for p in e["pms"]:
            if not any(p in db["pmgs"][g]["pms"] for g in bd["pmgs"] if g in db["pmgs"]):
                unknown[f"PM {p} not in a PMG of {bk}"] += 1
        chosen = [p for p in chosen if p]
        inputs, outputs, _, _, _ = combine(db, chosen)
        for g, v in inputs.items():
            demand[g] += v * e["levels"]
        for g, v in outputs.items():
            supply[g] += v * e["levels"]
        per_building[bk]["levels"] += e["levels"]
        per_building[bk]["entries"] += 1
    goods = {}
    for g in sorted(set(supply) | set(demand) | set(db["goods"])):
        s, d = supply.get(g, 0.0), demand.get(g, 0.0)
        goods[g] = {"supply": round(s, 2), "industrial_demand": round(d, 2),
                    "ratio": round(s / d, 4) if d > 0 else None}
    return {"goods": goods,
            "buildings": {k: v for k, v in sorted(per_building.items())},
            "unresolved": dict(unknown)}


# --------------------------------------------------------------------------
# Snapshot, diff, report
# --------------------------------------------------------------------------

def git_ref_tree(repo, ref, tmp):
    """Extract the folders this tool reads at `ref` into tmp; returns the path."""
    out = Path(tmp) / "tree"
    out.mkdir()
    sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", ref],
                         check=True, capture_output=True, text=True).stdout.strip()
    present = []
    for d in READ_DIRS:
        r = subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{ref}:{d}"],
                           capture_output=True)
        if r.returncode == 0:
            present.append(d)
    tar = Path(tmp) / "t.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", ref] + present,
                       check=True, stdout=fh)
    with tarfile.open(tar) as tf:
        for m in tf.getmembers():
            if m.name.startswith("/") or ".." in Path(m.name).parts or not (m.isfile() or m.isdir()):
                continue
            tf.extract(m, out)
    return out, sha


def source_label(root, ref, sha):
    if ref:
        return f"git ref {ref} ({sha})"
    try:
        s = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True)
        dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--"] + list(READ_DIRS),
                               capture_output=True, text=True).stdout.strip()
        if s.returncode == 0:
            return "working tree at %s%s" % (s.stdout.strip(), " (+uncommitted changes)" if dirty else "")
    except OSError:
        pass
    return "working tree (not a git checkout)"


def build_snapshot(root, label, cap, extra_machine, keep_combos):
    db = load_db(root)
    machine = machine_goods(db, extra_machine)
    buildings = {}
    for bk in sorted(db["buildings"]):
        r = enumerate_building(db, bk, machine, cap)
        if not keep_combos:
            r["combos"] = [c for c in r["combos"] if c["negative_types"] or c["headcount"] < 0
                           or c["va_base"] < 0]
            r["combos_kept"] = "negative headcount or VA only"
        buildings[bk] = r
    problems = db["problems"]
    found, notes = start_buildings(root, db, problems)
    start = start_balance(db, found, machine, problems)
    start["notes"] = notes + [
        "Full staffing assumed for every start building.",
        "Industrial demand only: pop consumption (pop_needs / buy_packages) is not modelled.",
    ]
    pms_alone = {}
    for pk in sorted(db["pms"]):
        m = pm_alone(db, pk, machine)
        pms_alone[pk] = {k: m[k] for k in ("inputs", "outputs", "employment", "headcount",
                                           "input_value", "output_value", "va_base",
                                           "throughput_add")}
        pms_alone[pk]["file"] = db["pms"][pk]["file"]
        pms_alone[pk]["other_building_modifiers"] = db["pms"][pk]["other_building_modifiers"]
    mined = set()
    for bk, bd in db["buildings"].items():
        if bd["is_mining"]:
            for g in bd["pmgs"]:
                for p in db["pmgs"].get(g, {}).get("pms", []):
                    if p in db["pms"]:
                        mined.update(db["pms"][p]["outputs"])
    return {
        "tool": "tools/mining/ladder_check.py",
        "mined_goods": sorted(mined),
        "schema": 1,
        "source": label,
        "combo_cap": cap,
        "machine_goods": machine,
        "goods": db["goods"],
        "pmgs": {k: v["pms"] for k, v in sorted(db["pmgs"].items())},
        "pms": pms_alone,
        "buildings": buildings,
        "labour_replacing_rungs": labour_rungs(db, machine),
        "start": start,
        "parse_problems": problems,
    }


def diff(base, cur, threshold):
    rows = []
    for bk in sorted(set(base["buildings"]) | set(cur["buildings"])):
        b, c = base["buildings"].get(bk), cur["buildings"].get(bk)
        row = {"building": bk, "is_mining": (c or b)["is_mining"]}
        if not b or not c:
            row["status"] = "added" if c else "removed"
            rows.append(row)
            continue
        flag = False
        for which in ("default", "best", "top"):
            vb = (b.get(which) or {}).get("va_base")
            vc = (c.get(which) or {}).get("va_base")
            row[which] = {"before": vb, "after": vc,
                          "pms_before": (b.get(which) or {}).get("pms"),
                          "pms_after": (c.get(which) or {}).get("pms")}
            if vb is not None and vc is not None:
                ch = (vc - vb) / abs(vb) if vb else (0.0 if vc == vb else float("inf"))
                row[which]["change"] = ch
                if which in ("default", "best") and abs(ch) > threshold:
                    flag = True
        # every combination present in both snapshots
        worst = None
        cb, cc = b.get("combo_va", {}), c.get("combo_va", {})
        for key in set(cb) & set(cc):
            vb, vc = cb[key], cc[key]
            if vb == vc:
                continue
            ch = (vc - vb) / abs(vb) if vb else float("inf")
            if worst is None or abs(ch) > abs(worst["change"]):
                worst = {"pms": key.split("|"), "before": vb, "after": vc, "change": ch}
        row["worst_combo"] = worst
        row["combos_added"] = len(set(cc) - set(cb))
        row["combos_removed"] = len(set(cb) - set(cc))
        if worst and abs(worst["change"]) > threshold:
            flag = True
        row["flag"] = flag and not row["is_mining"]
        row["changed"] = bool(worst or row["combos_added"] or row["combos_removed"]
                              or any((row.get(w) or {}).get("change") not in (None, 0.0)
                                     for w in ("default", "best", "top")))
        rows.append(row)
    start = []
    for g in sorted(set(base["start"]["goods"]) | set(cur["start"]["goods"])):
        b = base["start"]["goods"].get(g, {})
        c = cur["start"]["goods"].get(g, {})
        if b != c:
            start.append({"good": g, "before": b, "after": c})
    return {"against": base.get("source"), "threshold": threshold,
            "buildings": rows, "start_goods": start}


def fmt(v, nd=0):
    if v is None:
        return "-"
    if isinstance(v, float) and v == float("inf"):
        return "inf"
    return f"{v:,.{nd}f}"


def goods_str(d):
    return ", ".join(f"{g} {v:g}" for g, v in d.items()) or "-"


def report(snap, d=None):
    L = []
    w = L.append
    w(f"# PM ladder check: {snap['source']}")
    w("")
    w("Per building level at full staffing, base prices from `common/goods`. VA = output value - input "
      "value (wages not deducted). `in x1.25/x1.5` scales every input price; `mach x1.75` scales machine "
      f"goods only ({', '.join(snap['machine_goods'])}). Throughput from PMs (`building_throughput_add`) "
      "multiplies inputs and outputs. Default = `is_default` or first PM per group; best = highest VA at "
      "base; top = last PM in every group.")
    w("")
    if d:
        flagged = [r for r in d["buildings"] if r.get("flag")]
        changed = [r for r in d["buildings"] if r.get("changed") or r.get("status")]
        w(f"## Diff against {d['against']}")
        w("")
        w(f"{len(changed)} buildings changed; {len(flagged)} non-mining buildings move more than "
          f"{d['threshold']:.0%} in VA per level at base prices (default, best, or any combination "
          "present in both snapshots).")
        w("")
        if changed:
            w("| Building | Mining | Default VA before -> after | Best VA before -> after | Top VA before -> after "
              "| Largest combo change | Flag |")
            w("|---|---|---|---|---|---|---|")
            for r in changed:
                if r.get("status"):
                    w(f"| {r['building']} | {'yes' if r['is_mining'] else ''} | {r['status']} | | | | |")
                    continue
                cells = []
                for wch in ("default", "best", "top"):
                    x = r[wch]
                    ch = x.get("change")
                    cells.append(f"{fmt(x['before'])} -> {fmt(x['after'])} ({'-' if ch is None else format(ch, '+.1%')})")
                wc = r.get("worst_combo")
                wtxt = (f"{format(wc['change'], '+.1%')} ({' + '.join(wc['pms'])}: {fmt(wc['before'])} -> "
                        f"{fmt(wc['after'])})" if wc else "-")
                if r.get("combos_added") or r.get("combos_removed"):
                    wtxt += f"; combos +{r['combos_added']}/-{r['combos_removed']}"
                w(f"| {r['building']} | {'yes' if r['is_mining'] else ''} | " + " | ".join(cells)
                  + f" | {wtxt} | {'**>' + format(d['threshold'], '.0%') + '**' if r['flag'] else ''} |")
            w("")
        if d["start_goods"]:
            w("Start supply / industrial demand changes:")
            w("")
            w("| Good | Ratio before | Ratio after | Supply before -> after | Demand before -> after |")
            w("|---|---|---|---|---|")
            for s in d["start_goods"]:
                b, a = s["before"], s["after"]
                w(f"| {s['good']} | {fmt(b.get('ratio'), 2)} | {fmt(a.get('ratio'), 2)} | "
                  f"{fmt(b.get('supply'))} -> {fmt(a.get('supply'))} | "
                  f"{fmt(b.get('industrial_demand'))} -> {fmt(a.get('industrial_demand'))} |")
            w("")
    B = snap["buildings"]
    neg_bld = {k: v for k, v in B.items() if v["negative_headcount_combos"]}
    w("## Headline")
    w("")
    w(f"- {len(B)} buildings, {sum(v['combo_count'] for v in B.values()):,} PM combinations "
      f"({sum(1 for v in B.values() if v['capped'])} buildings capped at {snap['combo_cap']}).")
    w(f"- Combinations with a negative pop-type headcount: "
      f"{sum(v['negative_headcount_combos'] for v in B.values())} in {len(neg_bld)} buildings.")
    w(f"- Combinations with negative VA at base prices: {sum(v['negative_va_combos'] for v in B.values())}.")
    w(f"- Parse/reference problems: {len(snap['parse_problems'])}.")
    w("")
    if neg_bld:
        w("## Negative headcount")
        w("")
        w("| Building | Combos | Example combo | Employment |")
        w("|---|---|---|---|")
        for k, v in sorted(neg_bld.items()):
            ex = next(c for c in v["combos"] if c["negative_types"] or c["headcount"] < 0)
            w(f"| {k} | {v['negative_headcount_combos']} / {v['combo_count']} | {' + '.join(ex['pms'])} | "
              f"{goods_str(ex['employment'])} |")
        w("")
    negpm = {k: v for k, v in snap["pms"].items() if v["va_base"] < 0}
    w("## PMs with negative VA on their own goods")
    w("")
    w("A PM's own inputs and outputs (the increment it adds to a combination), at base prices.")
    w("")
    w("| PM | Inputs | Outputs | Jobs | VA |")
    w("|---|---|---|---|---|")
    for k, v in sorted(negpm.items(), key=lambda kv: kv[1]["va_base"]):
        w(f"| {k} | {goods_str(v['inputs'])} | {goods_str(v['outputs'])} | {fmt(v['headcount'])} | {fmt(v['va_base'])} |")
    w("")
    w("## Labour-replacing and machine-bundle rungs")
    w("")
    w("A PM that adds machine goods over the PM before it in its group: labour-replacing when it also has "
      "fewer jobs, machine bundle otherwise. Break-even = machine-goods price multiple / output price "
      "multiple at which the rung's extra value over the PM before it equals its extra machine cost, with "
      "zero wage (other inputs move with output). Jack's rule: about 1.25, and at machine x1.75 it must "
      "not beat the best lower rung that uses less machine goods (the fallback of a country short of "
      "computers): **Rule x1.75** is that test. **Lower rungs beaten** lists, for information, every lower "
      "rung without machine goods that it beats at x1.75; a rung built on a better method rung always "
      "beats the methods below that one.")
    w("")
    w("| PMG | PM (vs below) | Kind | dJobs | dMachine | dOut value | dOther inputs | Break-even | Rule x1.75 (best lower) | Lower rungs beaten |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for r in snap["labour_replacing_rungs"]:
        rule = ("**beats**" if r.get("beats_best_lower_at_machine_175") else "ok") + \
            f" ({r.get('best_lower_at_machine_175') or '-'})"
        w(f"| {r['pmg']} | {r['pm']} (vs {r['below']}) | {r.get('kind', '')} | {fmt(r['delta_jobs'])} | "
          f"{goods_str(r['delta_machine_units'])} | {fmt(r['delta_output_value'])} | "
          f"{fmt(r['delta_other_input_value'])} | {fmt(r['break_even_ratio'], 2)} | {rule} | "
          f"{', '.join(r['beats_lower_rungs_at_machine_175']) or '-'} |")
    w("")
    w("## 1946 start: world supply / industrial demand")
    w("")
    for n in snap["start"]["notes"]:
        w(f"- {n}")
    if snap["start"]["unresolved"]:
        w("- Unresolved history references: " + "; ".join(
            f"{k} (x{v})" for k, v in sorted(snap["start"]["unresolved"].items())))
    w("")
    mined = snap.get("mined_goods", [])
    w("Mined and fossil-fuel goods (outputs of mining buildings):")
    w("")
    w("| Good | Supply | Industrial demand | Ratio |")
    w("|---|---|---|---|")
    for g in mined:
        v = snap["start"]["goods"].get(g, {})
        w(f"| {g} | {fmt(v.get('supply'))} | {fmt(v.get('industrial_demand'))} | {fmt(v.get('ratio'), 2)} |")
    w("")
    w("All goods (military goods show no demand: armies consume them through unit upkeep, not PMs):")
    w("")
    w("| Good | Category | Supply | Industrial demand | Ratio |")
    w("|---|---|---|---|---|")
    for g, v in snap["start"]["goods"].items():
        if not v["supply"] and not v["industrial_demand"]:
            continue
        cat = snap["goods"].get(g, {}).get("category", "?")
        w(f"| {g} | {cat} | {fmt(v['supply'])} | {fmt(v['industrial_demand'])} | {fmt(v['ratio'], 2)} |")
    w("")
    w("## Buildings: default, best and top combinations")
    w("")
    w("Values per level. out/1k = units of main output per 1,000 workers; in/unit = input value per unit "
      "of main output.")
    w("")
    for mining in (True, False):
        w(f"### {'Mining and fossil-fuel' if mining else 'Other'} buildings")
        w("")
        w("| Building | Combo | PMs | Jobs | In | Out | VA base | in x1.25 | in x1.5 | mach x1.75 | out/1k | in/unit |")
        w("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for bk, v in sorted(B.items()):
            if v["is_mining"] != mining:
                continue
            for which in ("default", "best", "top"):
                m = v.get(which)
                if not m:
                    continue
                if which != "default" and v["default"] and m["pms"] == v["default"]["pms"]:
                    continue
                if which == "top" and v["best"] and m["pms"] == v["best"]["pms"]:
                    continue
                name = bk if which == "default" else ""
                w(f"| {name} | {which} | {' + '.join(m['pms'])} | {fmt(m['headcount'])} | "
                  f"{fmt(m['input_value'])} | {fmt(m['output_value'])} | {fmt(m['va_base'])} | "
                  f"{fmt(m['va_in125'])} | {fmt(m['va_in150'])} | {fmt(m['va_machine175'])} | "
                  f"{fmt(m['output_units_per_1000_workers'], 2)} | {fmt(m['input_cost_per_unit'], 1)} |")
        w("")
    capped = [k for k, v in B.items() if v["capped"]]
    if capped:
        w("Capped buildings (only the first combinations enumerated; best found by coordinate ascent): "
          + ", ".join(f"{k} ({B[k]['combo_count']:,})" for k in capped))
        w("")
    if snap["parse_problems"]:
        w("## Parse and reference problems")
        w("")
        for p in snap["parse_problems"][:200]:
            w(f"- {p}")
        if len(snap["parse_problems"]) > 200:
            w(f"- ... {len(snap['parse_problems']) - 200} more")
        w("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".", help="mod root (default: current folder)")
    ap.add_argument("--ref", help="read the files at this git ref of --root instead of the working tree")
    ap.add_argument("--out", help="write the JSON snapshot here")
    ap.add_argument("--report", help="write the markdown report here")
    ap.add_argument("--baseline", help="snapshot JSON to diff against")
    ap.add_argument("--cap", type=int, default=COMBO_CAP, help="max combinations per building")
    ap.add_argument("--machine-goods", nargs="*", default=[], help="extra goods priced x1.75 as machine goods")
    ap.add_argument("--all-combos", action="store_true",
                    help="keep every combination in the JSON (default keeps flagged ones only)")
    ap.add_argument("--threshold", type=float, default=DIFF_THRESHOLD)
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        sha = None
        src = root
        if a.ref:
            src, sha = git_ref_tree(root, a.ref, tmp)
        label = source_label(root, a.ref, sha)
        snap = build_snapshot(src, label, a.cap, a.machine_goods, a.all_combos)
    d = None
    if a.baseline:
        base = json.loads(Path(a.baseline).read_text(encoding="utf-8"))
        d = diff(base, snap, a.threshold)
        snap["diff"] = d
    if a.out:
        Path(a.out).write_text(json.dumps(snap, indent=1, sort_keys=False) + "\n", encoding="utf-8")
    rep = report(snap, d)
    if a.report:
        Path(a.report).write_text(rep, encoding="utf-8")
    B = snap["buildings"]
    print(f"{snap['source']}: {len(B)} buildings, {sum(v['combo_count'] for v in B.values()):,} combos, "
          f"{sum(v['negative_headcount_combos'] for v in B.values())} with negative headcount, "
          f"{len(snap['parse_problems'])} parse/reference problems")
    if d:
        fl = [r["building"] for r in d["buildings"] if r.get("flag")]
        print(f"diff vs {d['against']}: {sum(1 for r in d['buildings'] if r.get('changed'))} buildings changed; "
              f"non-mining > {d['threshold']:.0%}: {', '.join(fl) or 'none'}")
        return 1 if fl else 0
    if not a.out and not a.report:
        sys.stdout.write(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
