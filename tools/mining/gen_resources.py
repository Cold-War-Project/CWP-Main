#!/usr/bin/env python3
"""Mining rework map model (BUILD item 8; JUDGE 2.3.2 with REVIEW M10, m4, m5).

Rewrites ONLY the `capped_resources` entries and `resource = { }` blocks of the
families below in map_data/state_regions/*.txt. `traits` lines belong to
tools/state_traits/gen.py and are never touched.

Inputs
- tools/mining/cwp2_resources.csv: the CWP2 map before this rework (caps and
  blocks per state). Written once with `--snapshot REF`; every later run
  starts from it, so the script is idempotent and can be re-run after a rebase.
- tools/mining/deposits.csv: sourced deposit table (frontier and offshore,
  shale and oil-sands rows).
- common/history/buildings: 1946 levels per state (read with ladder_check.py).

Model
- Metal families (iron, copper, bauxite, lead, gold, ferroalloy, lithium)
  become discoverable, non-depletable resource blocks:
    F (frontier size) = sum over the state's deposit rows of
        real 2020 share x L2046(family)   (ferroalloy rows also x metal weight)
    T (total)       = max(D, max(CWP2 cap, F) x (1 + g))
    D (discovered)  = max(ceil(1.5 x 1946 levels), ceil(0.25 x CWP2 cap)) where the
                      state has mines or a producing/known deposit row,
                      + known share x the row's part of T for known-but-
                      undeveloped rows (and producing rows with no 1946 mine);
                      at least the known share of producing rows where mines stand;
                      never below the 1946 levels; 0 for unknown deposits
    discover_chance_mult = undiscovered-weighted mean of the rows' findability
        (blind 0.08, remote 0.25, known 1.0; the cap-sized rest counts as known); regenerated for
        frozen families too (TIMING, SUPPLY.md "Discovery timing")
- Coal and sulfur stay capped (Syrdarya gains sulfur for the Karatau trait).
- Oil: `building_oil_platform` blocks for the offshore rows, split out of the
  state's rig block; shale and oil-sands rows add undiscovered amounts to the
  rig or gas-well block at findability 0.1 (oil sands 0.3), blended into the
  block's discover_chance_mult by undiscovered amount (one block per group per
  region). deplete_chance_mult 2.0 on mature basins, 0.5 on Gulf super-giants. Platform blocks with a row unknown
  in 1946 get discover_chance_mult 0.01 (OFFSHORE_BASE_MULT): gen_pulse.py's gated roll finds them.

Usage (mod root):
    python3 -I tools/mining/gen_resources.py --snapshot REF   # refresh cwp2_resources.csv from a git ref
    python3 -I tools/mining/gen_resources.py                  # write the map
    python3 -I tools/mining/gen_resources.py --check          # static map check, writes nothing
    python3 -I tools/mining/gen_resources.py --report FILE    # also write a markdown summary
"""

import argparse
import csv
import glob
import math
import os
import re
import subprocess
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladder_check as L  # noqa: E402

SR_GLOB = "map_data/state_regions/[01][0-9]_*.txt"
SNAPSHOT = os.path.join(HERE, "cwp2_resources.csv")
DEPOSITS = os.path.join(HERE, "deposits.csv")

FAMILIES = {
    # family: building, growth allowance g, L2046 (levels needed ~2020)
    "iron": ("building_iron_mine", 1.0),
    "copper": ("building_copper_mine", 1.0),
    "bauxite": ("building_bauxite_mine", 2.0),
    "lead": ("building_lead_mine", 0.3),
    "gold": ("building_gold_mine", 0.3),
    "ferroalloy": ("building_ferroalloy_mine", 2.5),   # steel output grows 5-7x by 2000
    "lithium": ("building_lithium_mine", 3.0),
}
# L2046 = 1946 world levels x real output multiple 1950-2020 / ladder multiple per level.
# Ladder ~4.5 (JUDGE 2.4.1 r5-r6 with traits); gold ~2.5 (half gains, REVIEW m8).
REAL_MULTIPLE = {"iron": 9.9, "bauxite": 48.0, "copper": 8.7, "lead": 4.0, "gold": 3.4}
LADDER = {"iron": 4.5, "bauxite": 4.5, "copper": 4.5, "lead": 4.5, "gold": 2.5}
# Ferroalloys are sized from measured demand (R5, 7 Dec 2026; tools/mining/SUPPLY.md), not from a multiple of the
# 1946 start: the start doubled after the first sizing (52 -> 99 levels) and run demand reached the old 2046
# figure by about 1985. Two CWP2 observer runs to 1991 (b66e35e3d and 07fef5454, the shortage diagnosis):
# 1990 world demand 68,716 and 70,266; output per staffed mine level 26,923/442 and 30,172/449.
FERRO_DEMAND_1990 = (68716 + 70266) / 2.0
FERRO_OUTPUT_PER_LEVEL_1990 = (26923 / 442.0 + 30172 / 449.0) / 2.0
FERRO_POOL_COVER = 1.5              # the whole pool at 1990 rungs covers 1.5x the 1990 demand (H ~0.5 then)
# Rare earths: 2.5x the CWP2 pool (571 -> about 1,430), the same multiple as ferroalloys. R1 potential growth
# (gen_pulse.py, SUPPLY.md) grows full mines whenever world demand outruns supply, so the map pool need not
# cover 2046 by itself (at the measured 1980s growth of 6.4% a year that would take about 5,200 levels).
REE_POOL_MULTIPLE = 2.5
LITHIUM_L2046 = 150                 # assumption: no 1946 production to scale from; see README
# ferroalloy rows are shares of one metal's world output; weight each metal by rough 2020 value
METAL_WEIGHT = {"Ni": 0.30, "Cr": 0.15, "Mn": 0.15, "PGM": 0.13, "Mo": 0.07, "Co": 0.06,
                "Ti": 0.05, "W": 0.03, "V": 0.03, "Nb": 0.03}
# discover_chance_mult per findability class (TIMING, 10 Dec 2026; SUPPLY.md "Discovery timing"). The engine's own
# discovery is BASE_RESOURCE_DISCOVER_CHANCE 0.02% a day per state, about 0.073 x mult a year (measured in the two
# 1991 shared runs: 0.075 a year at mult 1.0). The class mults keep random openings rare; world shortage (R > 1.10)
# opens frontier pools through the pulse's greenfield roll instead, which is legible.
FINDABILITY = {"blind": 0.08, "remote": 0.25, "known": 1.0}
MULT_FLOOR = 0.05                   # no block below this (the blind class is the lowest row value)
# Offshore platforms are found by the pulse's technology-gated roll (gen_pulse.py OFFSHORE), not by the engine's
# random discovery: every platform block with an offshore row unknown in 1946 keeps this base mult, close to zero
# (about 3% chance of a random find by 1991).
OFFSHORE_BASE_MULT = 0.01
# 1946 discovered floor for producing/known states: max(ceil(1.5 x 1946 levels), ceil(CAP_FLOOR x CWP2 cap)),
# so world start headroom rises from ~0.6
CAP_FLOOR = 0.25

# oil and gas
OIL_L2046_MULT = 9.0 / 3.3          # world oil ~9x 1950-2020; rig ladder 55 -> ~180 per level
PLATFORM_G = 0.5
SHALE_MULT = 0.1
OIL_SANDS_MULT = 0.3
MATURE_BASINS = {"STATE_PENNSYLVANIA": 2.0, "STATE_WEST_VIRGINIA": 2.0, "STATE_OHIO": 2.0,
                 "STATE_AZERBAIJAN": 2.0, "STATE_TEXAS": 2.0, "STATE_WALLACHIA": 2.0}
SUPER_GIANTS = {"STATE_NEJD": 0.5, "STATE_BASRA": 0.5, "STATE_KHUZESTAN": 0.5,
                "STATE_ABU_DHABI": 0.5, "STATE_MOSUL": 0.5}
EXTRA_CAPS = {("STATE_SYRDARYA", "building_sulfur_mine"): 10}   # Karatau phosphorite (trait retarget, REVIEW m4)

MANAGED_BLOCKS = {b for b, _ in FAMILIES.values()} | {"building_oil_rig", "building_natural_gas_well",
                                                      "building_oil_platform"}
METAL_CAPS = {b for f, (b, _) in FAMILIES.items()}

# R5 (7 Dec 2026): only the families listed here are (re)generated. Every other managed block is carried over
# from the current map unchanged (the shortage tables show no shortage for them), and --check compares the
# 1946 start history with the levels each family's pool was sized on (sizing_basis.csv).
REGENERATED = {"ferroalloy", "rare_earth_elements"}
FROZEN_BLOCKS = {b for f, (b, _) in FAMILIES.items() if f not in REGENERATED} | {
    "building_oil_rig", "building_natural_gas_well", "building_oil_platform"}
# rare earths are not a deposit-row family: their CWP2 blocks (cwp2_resources.csv) are scaled in place
SCALED = {"rare_earth_elements": "building_rare_earth_elements_mine"}
BASIS = os.path.join(HERE, "sizing_basis.csv")
DRIFT_UP = 1.20                     # error: start history above 1.2x the levels the pool was sized on
DRIFT_DOWN = 0.80                   # note: below 0.8x (the pool is larger than sized, no shortage risk)
BASIS_BUILDINGS = {"iron": "building_iron_mine", "copper": "building_copper_mine",
                   "bauxite": "building_bauxite_mine", "lead": "building_lead_mine", "gold": "building_gold_mine",
                   "ferroalloy": "building_ferroalloy_mine", "lithium": "building_lithium_mine",
                   "rare_earth_elements": "building_rare_earth_elements_mine", "oil_rig": "building_oil_rig"}


# --------------------------------------------------------------------------
# state region text
# --------------------------------------------------------------------------

STATE_RE = re.compile(r"(?m)^(STATE_[A-Z0-9_]+) = \{")


def states_in(text):
    for m in STATE_RE.finditer(text):
        o = text.index("{", m.start())
        c = L_match(text, o)
        yield m.group(1), m.start(), c


def L_match(t, i):
    d = 0
    for j in range(i, len(t)):
        if t[j] == "{":
            d += 1
        elif t[j] == "}":
            d -= 1
            if d == 0:
                return j
    raise ValueError("unbalanced")


def parse_state(body):
    """Return caps {building: n}, blocks [ {type:..., fields...} ], naval (bool)."""
    caps, blocks = {}, []
    m = re.search(r"capped_resources = \{", body)
    if m:
        o = body.index("{", m.start())
        for k, v in re.findall(r"(building_\w+) = (\d+)", body[o:L_match(body, o)]):
            caps[k] = int(v)
    for m in re.finditer(r"(?m)^\s*resource = \{", body):
        o = body.index("{", m.start())
        inner = body[o + 1:L_match(body, o)]
        b = {}
        for k, v in re.findall(r"(\w+) = (\"[^\"]*\"|[\d.]+)", inner):
            b[k] = v.strip('"')
        blocks.append(b)
    return caps, blocks, "naval_exit_id" in body


def read_map(root, ref=None):
    out = {}
    if ref:
        files = subprocess.run(["git", "-C", root, "ls-tree", "--name-only", ref, "map_data/state_regions/"],
                               capture_output=True, text=True, check=True).stdout.split()
        files = [f for f in files if re.search(r"/[01][0-9]_[^/]*\.txt$", f)]
        texts = {f: subprocess.run(["git", "-C", root, "show", "%s:%s" % (ref, f)], capture_output=True,
                                   text=True, check=True).stdout for f in files}
    else:
        texts = {os.path.relpath(f, root): open(f, encoding="utf-8-sig").read()
                 for f in sorted(glob.glob(os.path.join(root, SR_GLOB)))}
    for f, t in texts.items():
        t = t.lstrip("﻿")
        for st, a, c in states_in(t):
            caps, blocks, naval = parse_state(t[a:c + 1])
            out[st] = {"file": f, "caps": caps, "blocks": blocks, "naval": naval}
    return out


def write_snapshot(root, ref):
    m = read_map(root, ref)
    with open(SNAPSHOT, "w", encoding="utf-8", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["state", "kind", "building", "amount", "discovered", "undiscovered", "discover_chance_mult",
                    "deplete_chance_mult"])
        for st in sorted(m):
            for b, n in m[st]["caps"].items():
                w.writerow([st, "cap", b, n, "", "", "", ""])
            for b in m[st]["blocks"]:
                w.writerow([st, "block", b.get("type"), b.get("amount", ""), b.get("discovered_amount", ""),
                            b.get("undiscovered_amount", ""), b.get("discover_chance_mult", ""),
                            b.get("deplete_chance_mult", "")])
    print("snapshot of %s: %d states -> %s" % (ref, len(m), os.path.relpath(SNAPSHOT, root)))


def read_snapshot():
    caps, blocks = defaultdict(dict), defaultdict(dict)
    for r in csv.DictReader(open(SNAPSHOT, encoding="utf-8")):
        if r["kind"] == "cap":
            caps[r["state"]][r["building"]] = int(r["amount"])
        else:
            blocks[r["state"]][r["building"]] = {k: float(r[k]) if r[k] else 0.0 for k in
                                                 ("amount", "discovered", "undiscovered", "discover_chance_mult",
                                                  "deplete_chance_mult")}
    return caps, blocks


# --------------------------------------------------------------------------
# model
# --------------------------------------------------------------------------

def start_levels(root):
    found, _ = L.start_buildings(root, None, [])
    lv = defaultdict(float)
    for e in found:
        lv[(e["state"], e["building"])] += e["levels"]
    return lv


def l2046(levels, ferro_l2046=None, basis=None):
    """L2046 per family. Frozen families use the world 1946 levels their pool was sized on (sizing_basis.csv),
    so the frozen blocks and their 2020-share check keep the numbers they were generated with."""
    tot = defaultdict(float)
    for (st, b), n in levels.items():
        tot[b] += n
    live = dict(tot)
    tot = defaultdict(float, live)
    for f, row in (basis or {}).items():
        if f not in REGENERATED and row.get("building"):
            tot[row["building"]] = row["levels"]
    out = {}
    for f, (b, _) in FAMILIES.items():
        if f in REAL_MULTIPLE:
            out[f] = tot[b] * REAL_MULTIPLE[f] / LADDER[f]
        elif f == "ferroalloy":
            out[f] = ferro_l2046 if ferro_l2046 is not None else tot[b] * 4.0
        else:
            out[f] = LITHIUM_L2046
    out["oil"] = tot["building_oil_rig"] * OIL_L2046_MULT
    return out, live


GAS_TO_OIL = 0.8   # world gas output ~0.8 of oil in energy terms (2020: ~3.4 against ~4.2 Gtoe)


def gas_l2046(oil_l2046):
    """Gas has no 1946 history to scale from: size it on oil (well and rig ladders are similar per level)."""
    return oil_l2046 * GAS_TO_OIL


def share(r):
    """Real 2020 share of world output; `sizing_share_pct` overrides it for giants not yet mined in 2020."""
    try:
        return float(r.get("sizing_share_pct") or r["real_share_2020_pct"] or 0) / 100.0
    except ValueError:
        return 0.0


def known(r):
    try:
        return float(r["suggested_known_share_1946"] or 0)
    except ValueError:
        return 0.0


def read_basis():
    """family -> {"building", "levels" (world 1946 levels the pool was sized on), "pool", "note"}."""
    if not os.path.exists(BASIS):
        return {}
    out = {}
    for r in csv.DictReader(open(BASIS, encoding="utf-8")):
        out[r["family"]] = {"building": r["building"], "levels": float(r["sized_on_1946_levels"]),
                            "pool": int(r["pool_levels"]), "note": r["note"]}
    return out


def write_basis(basis):
    with open(BASIS, "w", encoding="utf-8", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["family", "building", "sized_on_1946_levels", "pool_levels", "note"])
        for f in sorted(basis):
            r = basis[f]
            w.writerow([f, r["building"], fmt_num(r["levels"]), r["pool"], r["note"]])


def carried(b):
    """A block parsed from the current map, in model form."""
    num = lambda k: float(b.get(k, 0) or 0)
    return {"amount": num("amount"), "discovered": num("discovered_amount"),
            "undiscovered": num("undiscovered_amount"), "discover_chance_mult": num("discover_chance_mult"),
            "deplete_chance_mult": num("deplete_chance_mult")}


def ferro_target():
    return math.ceil(FERRO_POOL_COVER * FERRO_DEMAND_1990 / FERRO_OUTPUT_PER_LEVEL_1990)


def ree_target():
    snap = read_snapshot()[1]
    base = sum(b[SCALED["rare_earth_elements"]]["discovered"] + b[SCALED["rare_earth_elements"]]["undiscovered"]
               for b in snap.values() if SCALED["rare_earth_elements"] in b)
    return math.ceil(REE_POOL_MULTIPLE * base)


def solve_ferro_l2046(root, basis):
    """Smallest L2046 (integer) whose ferroalloy pool total reaches ferro_target()."""
    target = ferro_target()

    def total(L):
        _, detail, *_ = build_model(root, L, basis)
        return sum(d["T"] for d in detail if d["family"] == "ferroalloy")
    lo, hi = 1, 1
    while total(hi) < target:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if total(mid) >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo


def build_model(root, ferro_l2046=None, basis=None):
    snap_caps, snap_blocks = read_snapshot()
    levels = start_levels(root)
    L2046, world_start = l2046(levels, ferro_l2046, basis)
    L2046["gas"] = gas_l2046(L2046["oil"])
    rows = list(csv.DictReader(open(DEPOSITS, encoding="utf-8")))
    by_sf = defaultdict(list)
    for r in rows:
        by_sf[(r["state_key"], r["family"])].append(r)
    cur = read_map(root)
    model = {}      # state -> {"caps": {...}, "blocks": {type: {...}}}
    detail = []     # per (state, family) rows for the report/check
    problems = []
    for st in cur:
        caps = dict(snap_caps.get(st, {}))
        blocks = {k: dict(v) for k, v in snap_blocks.get(st, {}).items()}
        newblocks = {}
        # --- metal families ---
        for fam, (bld, g) in FAMILIES.items():
            B = levels.get((st, bld), 0.0)
            C = caps.pop(bld, 0)
            if bld in blocks:          # the ferroalloy/lithium builder may have left a block
                C = max(C, int(blocks[bld]["discovered"] + blocks[bld]["undiscovered"]))
                del blocks[bld]
            rs = by_sf.get((st, fam), [])
            parts = []
            for r in rs:
                w = METAL_WEIGHT.get(r["metal"], 0.0) if fam == "ferroalloy" else 1.0
                parts.append((r, share(r) * w * L2046[fam]))
            F = sum(p for _, p in parts)
            if not (B or C or F or rs):
                continue
            base = max(C, F) * (1 + g)
            D = math.ceil(1.5 * B - 1e-9) if B else 0
            # start headroom floor for producing/known states only: a 1946 mine or a producing
            # or known-undeveloped deposit row. A CWP2 cap alone stays frontier (BUILD 8: no cap floor there);
            # counting those too would put iron at H 2.6 and bauxite at 3.7.
            known_state = B > 0 or any(r["status_1946"] in ("producing", "known_undeveloped") for r in rs)
            if known_state and C:
                D = max(D, math.ceil(CAP_FLOOR * C - 1e-9))
            # row parts of the total
            tparts = [(r, (p / F) * base if F > 0 else 0.0) for r, p in parts]
            for r, tp in tparts:
                st1946 = r["status_1946"]
                if st1946 == "known_undeveloped" or (st1946 == "producing" and B == 0):
                    D += round(known(r) * tp / (1 + g))     # known share of the deposit, not of the growth allowance
            # a producing district's known share is discovered too, not only the 1.5 x 1946 levels around the mines
            if B > 0:
                kp = sum(known(r) * tp / (1 + g) for r, tp in tparts if r["status_1946"] == "producing")
                D = max(D, round(kp))
            D = max(D, int(math.ceil(B)))
            T = max(D, int(round(base)))
            if T == 0 and F > 0:
                T = 1       # a real deposit too small to round to a level still gets one
            if T == 0:
                problems.append("%s %s: deposit rows give a zero pool (share 0); left out" % (st, fam))
                continue
            U = T - D
            # findability: undiscovered-weighted mean over rows; cap-sized rest counts as known
            num = den = 0.0
            rest = U
            for r, tp in tparts:
                if r["status_1946"] == "unknown":
                    u = tp
                elif r["status_1946"] == "known_undeveloped" or B == 0:
                    u = tp * (1 - known(r) / (1 + g))
                else:
                    u = tp * max(0.0, 1 - D / T)
                u = min(u, rest)
                rest -= u
                num += u * FINDABILITY.get(r["findability"], 1.0)
                den += u
            num += rest * 1.0
            den += rest
            mult = round(num / den, 2) if den > 0 else 1.0
            mult = max(mult, MULT_FLOOR)
            newblocks[bld] = {"discovered": D, "undiscovered": U, "discover_chance_mult": mult,
                              "deplete_chance_mult": 0.0}
            detail.append({"state": st, "family": fam, "built": B, "cap": C, "F": F, "T": T, "D": D, "U": U,
                           "mult": mult, "rows": [r["deposit_name"] for r in rs],
                           "share": sum(share(r) * (METAL_WEIGHT.get(r["metal"], 0) if fam == "ferroalloy" else 1)
                                        for r in rs)})
        # --- oil, gas, platforms ---
        rig = blocks.get("building_oil_rig")
        gas = blocks.get("building_natural_gas_well")
        for r in by_sf.get((st, "oil_platform"), []):
            if not cur[st]["naval"]:
                problems.append("%s: offshore row %r but the state has no naval exit; skipped" % (st, r["deposit_name"]))
                continue
            T = max(1, round(share(r) * L2046["oil"] * (1 + PLATFORM_G)))
            D = round(known(r) * T)
            p = newblocks.setdefault("building_oil_platform", {"discovered": 0, "undiscovered": 0,
                                                              "num": 0.0, "deplete_chance_mult": 0.0})
            p["discovered"] += D
            p["undiscovered"] += T - D
            p["num"] += (T - D) * FINDABILITY.get(r["findability"], 1.0)
            if rig and rig["undiscovered"] > 0:     # split out of the rig block, keeping half of it onshore
                take = min(T - D, rig["undiscovered"] * 0.5)
                rig["undiscovered"] -= round(take)
        if "building_oil_platform" in newblocks:
            p = newblocks["building_oil_platform"]
            p["discover_chance_mult"] = round(p.pop("num") / p["undiscovered"], 2) if p["undiscovered"] else 1.0
        for fam, key, mult in (("shale_oil", "oil", SHALE_MULT), ("oil_sands", "oil", OIL_SANDS_MULT),
                               ("shale_gas", "gas", SHALE_MULT)):
            for r in by_sf.get((st, fam), []):
                blk_type = "building_natural_gas_well" if key == "gas" else "building_oil_rig"
                blk = blocks.setdefault(blk_type, {"amount": 0.0, "discovered": 0.0, "undiscovered": 0.0,
                                                   "discover_chance_mult": 0.0, "deplete_chance_mult": 0.0})
                extra = max(1, round(share(r) * L2046[key]))
                d = round(known(r) * extra)
                old_u = blk["undiscovered"]
                old_m = blk["discover_chance_mult"] or 1.0
                blk["discovered"] += d
                blk["undiscovered"] = old_u + extra - d
                blk["discover_chance_mult"] = round((old_u * old_m + (extra - d) * mult) / blk["undiscovered"], 2) \
                    if blk["undiscovered"] else old_m
                blk["unconventional"] = blk.get("unconventional", 0) + extra
        if rig is None:
            rig = blocks.get("building_oil_rig")
        if rig is not None:
            if st in MATURE_BASINS:
                rig["deplete_chance_mult"] = MATURE_BASINS[st]
            if st in SUPER_GIANTS:
                rig["deplete_chance_mult"] = SUPER_GIANTS[st]
        for (s2, b2), n in EXTRA_CAPS.items():
            if s2 == st:
                caps[b2] = max(caps.get(b2, 0), n)
        for k, v in newblocks.items():
            blocks[k] = v
        # frozen families and the oil/gas blocks: amounts carried over from the current map unchanged. Discovery
        # timing is not frozen: a frozen metal block with deposit rows takes the model's findability mult, and
        # every platform block with an offshore row unknown in 1946 the offshore base mult (TIMING).
        curb = {b.get("type"): b for b in cur[st]["blocks"]}
        timed = {FAMILIES[f][0]: f for f in FAMILIES if f not in REGENERATED}
        for t in FROZEN_BLOCKS:
            if t in curb:
                blocks[t] = carried(curb[t])
                if t in timed and by_sf.get((st, timed[t])) and t in newblocks:
                    blocks[t]["discover_chance_mult"] = newblocks[t]["discover_chance_mult"]
                elif t == "building_oil_platform" and any(r["status_1946"] == "unknown"
                                                          for r in by_sf.get((st, "oil_platform"), [])):
                    blocks[t]["discover_chance_mult"] = OFFSHORE_BASE_MULT
            else:
                blocks.pop(t, None)
        caps = {k: v for k, v in cur[st]["caps"].items() if k not in METAL_CAPS}
        model[st] = {"caps": caps, "blocks": blocks, "scaled": {}}
    # frozen families: the report and the share check read the map's numbers
    for d in detail:
        if d["family"] in REGENERATED:
            continue
        b = next((x for x in cur[d["state"]]["blocks"] if x.get("type") == FAMILIES[d["family"]][0]), None)
        c = carried(b) if b else {"discovered": 0, "undiscovered": 0, "discover_chance_mult": 0}
        d["D"], d["U"] = int(c["discovered"]), int(c["undiscovered"])
        d["T"] = d["D"] + d["U"]
        if not d["rows"]:
            d["mult"] = c["discover_chance_mult"] or 1.0
    seen = {(d["state"], d["family"]) for d in detail}
    for st in sorted(cur):
        for fam, (bt, _) in FAMILIES.items():
            if fam in REGENERATED or (st, fam) in seen:
                continue
            b = next((x for x in cur[st]["blocks"] if x.get("type") == bt), None)
            if b:
                c = carried(b)
                detail.append({"state": st, "family": fam, "built": levels.get((st, bt), 0.0), "cap": 0, "F": 0.0,
                               "T": int(c["discovered"] + c["undiscovered"]), "D": int(c["discovered"]),
                               "U": int(c["undiscovered"]), "mult": c["discover_chance_mult"] or 1.0, "rows": [],
                               "share": 0.0})
    # scaled families (rare earths): every CWP2 block x one factor, discovered amounts kept
    for fam, bt in SCALED.items():
        rows = {st: b[bt] for st, b in snap_blocks.items() if bt in b}
        base = sum(r["discovered"] + r["undiscovered"] for r in rows.values())
        L2046[fam] = ree_target() if fam == "rare_earth_elements" else base
        def scaled_total(f):
            return {st: max(int(r["discovered"]), 1, int(math.floor((r["discovered"] + r["undiscovered"]) * f + 0.5)))
                    for st, r in rows.items()}
        # the smallest factor (steps of 0.01) whose rounded blocks reach the target; every block keeps >= 1 level
        factor = 0.01
        while base and sum(scaled_total(factor).values()) < L2046[fam]:
            factor = round(factor + 0.01, 2)
        totals = scaled_total(factor)
        for st, r in sorted(rows.items()):
            if st not in model:
                problems.append("%s: %s block in the CWP2 snapshot but the state is not on the map" % (st, fam))
                continue
            D = int(r["discovered"])
            T = totals[st]
            model[st]["scaled"][bt] = {"discovered": D, "undiscovered": T - D}
            detail.append({"state": st, "family": fam, "built": levels.get((st, bt), 0.0), "cap": 0, "F": 0.0,
                           "T": T, "D": D, "U": T - D, "mult": r["discover_chance_mult"] or 1.0, "rows": [],
                           "share": 0.0})
    return model, detail, levels, L2046, world_start, problems, cur


# --------------------------------------------------------------------------
# writing
# --------------------------------------------------------------------------

BLOCK_ORDER = ["building_oil_rig", "building_oil_platform", "building_natural_gas_well",
               "building_iron_mine", "building_copper_mine", "building_bauxite_mine", "building_lead_mine",
               "building_gold_mine", "building_ferroalloy_mine", "building_lithium_mine"]


def fmt_num(v):
    v = float(v)
    return str(int(v)) if v == int(v) else ("%.2f" % v).rstrip("0").rstrip(".")


def render_block(ind, typ, b):
    lines = [ind + "resource = {", ind + '    type = "%s"' % typ]
    if b.get("amount"):
        lines.append(ind + "    amount = %s" % fmt_num(b["amount"]))
    if b.get("undiscovered"):
        lines.append(ind + "    undiscovered_amount = %s" % fmt_num(b["undiscovered"]))
    if b.get("discovered") or not b.get("undiscovered"):
        lines.append(ind + "    discovered_amount = %s" % fmt_num(b.get("discovered", 0)))
    m = b.get("discover_chance_mult") or 1.0
    if m != 1.0 and b.get("undiscovered"):
        lines.append(ind + "    discover_chance_mult = %s" % fmt_num(m))
    dm = b.get("deplete_chance_mult") or 1.0
    if dm != 1.0:
        lines.append(ind + "    deplete_chance_mult = %s" % fmt_num(dm))
    lines.append(ind + "}")
    return "\n".join(lines) + "\n"


def rewrite_state(body, caps, blocks):
    ind = "    "
    # capped_resources: drop metal family lines, keep the order of the others, add new caps at the end
    m = re.search(r"(?m)^( *)capped_resources = \{", body)
    keep_caps = dict(caps)
    if m:
        o = body.index("{", m.start())
        c = L_match(body, o)
        inner = body[o + 1:c]
        out_lines = []
        seen = set()
        for line in inner.split("\n"):
            mm = re.match(r"\s*(building_\w+) = (\d+)", line)
            if mm:
                bk = mm.group(1)
                seen.add(bk)
                if bk in METAL_CAPS or bk not in keep_caps:
                    continue
                line = re.sub(r"= \d+", "= %d" % keep_caps[bk], line)
            out_lines.append(line)
        for bk, n in keep_caps.items():
            if bk not in seen:
                out_lines.insert(len(out_lines) - 1, ind * 2 + "%s = %d" % (bk, n))
        new_inner = "\n".join(out_lines)
        if re.search(r"building_\w+", new_inner):
            body = body[:o + 1] + new_inner + body[c:]
        else:   # empty: remove the whole block and its line
            ls = body.rfind("\n", 0, m.start()) + 1
            le = body.index("\n", c) + 1
            body = body[:ls] + body[le:]
    elif keep_caps:
        a = re.search(r"(?m)^ *arable_resources = .*\n", body)
        lines = ind + "capped_resources = {\n" + "".join(ind * 2 + "%s = %d\n" % kv for kv in keep_caps.items()) \
            + ind + "}\n"
        body = body[:a.end()] + lines + body[a.end():]
    # resource blocks: remove managed ones, then insert generated ones where the first managed one was
    insert_at = None
    while True:
        found = None
        for mm in re.finditer(r"(?m)^ *resource = \{", body):
            o = body.index("{", mm.start())
            c = L_match(body, o)
            t = re.search(r'type = "([^"]+)"', body[o:c])
            if t and t.group(1) in MANAGED_BLOCKS:
                found = (mm.start(), c)
                break
        if not found:
            break
        a, c = found
        le = body.index("\n", c) + 1
        body = body[:a] + body[le:]
        insert_at = a if insert_at is None else min(insert_at, a)
    gen = "".join(render_block(ind, t, blocks[t]) for t in BLOCK_ORDER if t in blocks)
    if insert_at is None:
        # after the last resource block, else after capped_resources, else after arable_resources
        last = None
        for mm in re.finditer(r"(?m)^ *resource = \{", body):
            last = body.index("\n", L_match(body, body.index("{", mm.start()))) + 1
        if last is None:
            mm = re.search(r"(?m)^ *capped_resources = \{", body)
            if mm:
                last = body.index("\n", L_match(body, body.index("{", mm.start()))) + 1
            else:
                last = re.search(r"(?m)^ *arable_resources = .*\n", body).end()
        insert_at = last
    return body[:insert_at] + gen + body[insert_at:]


def scale_block(body, bt, U):
    """Set undiscovered_amount of the `bt` resource block in place (the rest of the block and its position stay)."""
    for mm in re.finditer(r"(?m)^( *)resource = \{", body):
        o = body.index("{", mm.start())
        c = L_match(body, o)
        blk = body[o:c]
        if 'type = "%s"' % bt not in blk:
            continue
        if re.search(r"undiscovered_amount = [\d.]+", blk):
            blk = re.sub(r"undiscovered_amount = [\d.]+", "undiscovered_amount = %d" % U, blk)
        else:
            t = re.search(r'(?m)^( *)type = "[^"]+"\n', blk)
            blk = blk[:t.end()] + t.group(1) + "undiscovered_amount = %d\n" % U + blk[t.end():]
        return body[:o] + blk + body[c:]
    raise ValueError("no %s block" % bt)


def write_map(root, model):
    changed = 0
    for f in sorted(glob.glob(os.path.join(root, SR_GLOB))):
        raw = open(f, encoding="utf-8-sig", newline="").read()
        t = raw
        parts = []
        pos = 0
        for st, a, c in list(states_in(t)):
            parts.append(t[pos:a])
            body = t[a:c + 1]
            if st in model:
                body = rewrite_state(body, model[st]["caps"], model[st]["blocks"])
                for bt, v in model[st]["scaled"].items():
                    body = scale_block(body, bt, v["undiscovered"])
            parts.append(body)
            pos = c + 1
        parts.append(t[pos:])
        new = "".join(parts)
        if new != raw:
            with open(f, "w", encoding="utf-8-sig", newline="") as h:
                h.write(new)
            changed += 1
    return changed


# --------------------------------------------------------------------------
# check and report
# --------------------------------------------------------------------------

def building_groups_of(root):
    """building key -> building_group, from common/buildings."""
    out = {}
    for f in glob.glob(os.path.join(root, "common/buildings/*.txt")):
        t = open(f, encoding="utf-8-sig").read()
        for m in re.finditer(r"(?m)^(building_\w+) = \{", t):
            body = t[m.end():L_match(t, t.index("{", m.start()))]
            g = re.search(r"(?m)^\s*building_group = (\w+)", body)
            if g:
                out[m.group(1)] = g.group(1)
    return out


def group_flags(root):
    """bg key -> {flag: value} with parent_group inheritance, for the resource flags."""
    t = open(os.path.join(root, "common/building_groups/00_building_groups.txt"), encoding="utf-8-sig").read()
    raw = {}
    for m in re.finditer(r"(?m)^(bg_\w+) = \{", t):
        body = t[m.end():L_match(t, t.index("{", m.start()))]
        raw[m.group(1)] = dict(re.findall(r"(?m)^\t(parent_group|discoverable_resource|depletable_resource|"
                                          r"capped_by_resources) = (\w+)", body))

    def resolve(g, seen=()):
        own = raw.get(g, {})
        p = own.get("parent_group")
        base = resolve(p, seen + (g,)) if p and p not in seen else {}
        return {**base, **own}
    return {g: resolve(g) for g in raw}


def check(root, model, detail, levels, L2046, world_start, problems, basis=None):
    errs, warns = [], list(problems)
    cur = read_map(root)
    basis = basis if basis is not None else read_basis()
    live = defaultdict(float)
    for (st, bk), n in levels.items():
        live[bk] += n
    # 5. start history against the levels each pool was sized on (R5: the ferroalloy start doubled after sizing)
    for fam, bk in sorted(BASIS_BUILDINGS.items()):
        r = basis.get(fam)
        if r is None:
            errs.append("%s: no row in sizing_basis.csv" % fam)
            continue
        n = live.get(bk, 0.0)
        if r["levels"] > 0 and n > DRIFT_UP * r["levels"]:
            errs.append("%s: 1946 history has %d levels, %.0f%% above the %s the pool was sized on; re-size the "
                        "family (REGENERATED) and re-run" % (fam, n, 100 * (n / r["levels"] - 1), fmt_num(r["levels"])))
        elif r["levels"] > 0 and n < DRIFT_DOWN * r["levels"]:
            warns.append("%s: 1946 history has %d levels, %.0f%% below the %s the pool was sized on (pool is roomier)"
                         % (fam, n, 100 * (1 - n / r["levels"]), fmt_num(r["levels"])))
        elif r["levels"] == 0 and n > 0:
            errs.append("%s: 1946 history has %d levels; the pool was sized on none" % (fam, n))
    # 6. the map holds what the model generates for the regenerated families (stale map after a history change)
    for st, m in model.items():
        curb = {b.get("type"): carried(b) for b in cur[st]["blocks"]}
        for fam in REGENERATED:
            bt = SCALED.get(fam) or FAMILIES[fam][0]
            want = m["scaled"].get(bt) or m["blocks"].get(bt)
            got = curb.get(bt)
            if (want is None) != (got is None) or (want and any(
                    abs(float(want.get(k) or 0) - float(got.get(k) or 0)) > 1e-9 for k in ("discovered", "undiscovered"))):
                errs.append("%s %s: map block %s, generator %s; re-run gen_resources.py"
                            % (st, fam, got and "%d/%d" % (got["discovered"], got["undiscovered"]),
                               want and "%d/%d" % (want["discovered"], want["undiscovered"])))
    # 8. discovery timing (TIMING): the map's discover_chance_mult is what the model computes (findability
    #    classes, offshore base mult), and a state whose deposit rows of a family are all unknown in 1946 and that
    #    has no 1946 mine of it starts with nothing discovered (Simandou rule). Shale and oil-sands rows share the
    #    conventional rig and gas-well blocks, so they are not tested here.
    for st, m in model.items():
        curb = {b.get("type"): carried(b) for b in cur[st]["blocks"]}
        for bt, want in m["blocks"].items():
            got = curb.get(bt)
            if got is None or not got["undiscovered"]:
                continue
            w, g = float(want.get("discover_chance_mult") or 1.0), got["discover_chance_mult"] or 1.0
            if abs(w - g) > 1e-9:
                errs.append("%s %s: map discover_chance_mult %s, generator %s; re-run gen_resources.py"
                            % (st, bt, fmt_num(g), fmt_num(w)))
    rows = list(csv.DictReader(open(DEPOSITS, encoding="utf-8")))
    fam_bld = {f: b for f, (b, _) in FAMILIES.items()}
    fam_bld["oil_platform"] = "building_oil_platform"
    by_sf = defaultdict(list)
    for r in rows:
        if r["family"] in fam_bld:
            by_sf[(r["state_key"], r["family"])].append(r)
    for (st, fam), rs in sorted(by_sf.items()):
        bt = fam_bld[fam]
        if st not in cur or any(r["status_1946"] != "unknown" for r in rs) or levels.get((st, bt), 0):
            continue
        got = next((carried(b) for b in cur[st]["blocks"] if b.get("type") == bt), None)
        if got and got["discovered"] > 0:
            errs.append("%s %s: deposit rows all unknown in 1946 and no 1946 mine, but %d discovered at start (%s)"
                        % (st, fam, got["discovered"], "; ".join(r["deposit_name"] for r in rs)))
    # 7. demand-driven pool sizes
    for fam, target in (("ferroalloy", ferro_target()), ("rare_earth_elements", ree_target())):
        T = sum(d["T"] for d in detail if d["family"] == fam)
        if T < target:
            errs.append("%s: pool %d below the demand-driven target %d" % (fam, T, target))
    # 1. one block per type and per building GROUP per region (the engine keys state resources by group),
    #    and file vs model agreement
    b2g = building_groups_of(root)
    for st, s in cur.items():
        types = [b.get("type") for b in s["blocks"]]
        for t in set(types):
            if types.count(t) > 1:
                errs.append("%s: %d resource blocks of %s" % (st, types.count(t), t))
        by_group = defaultdict(list)
        for t in types:
            by_group[b2g.get(t, "?")].append(t)
        for g, ts in sorted(by_group.items()):
            if g == "?":
                errs.append("%s: resource block type(s) %s have no building group" % (st, ", ".join(ts)))
            elif len(set(ts)) > 1:
                errs.append("%s: resource blocks %s share building group %s" % (st, " and ".join(sorted(set(ts))), g))
        for b in s["blocks"]:
            if b.get("type") in METAL_CAPS and b.get("type") in s["caps"]:
                errs.append("%s: %s is both capped and a block" % (st, b["type"]))
    # 2. every history mine <= discovered amount (or cap)
    for (st, bk), n in levels.items():
        if not bk or not (bk.endswith("_mine") or bk in ("building_oil_rig", "building_natural_gas_well",
                                                           "building_oil_platform")):
            continue
        s = cur.get(st)
        if not s:
            errs.append("%s: history state not on the map" % st)
            continue
        allowed = s["caps"].get(bk)
        if allowed is None:
            for b in s["blocks"]:
                if b.get("type") == bk:
                    allowed = float(b.get("discovered_amount", 0) or 0) + float(b.get("amount", 0) or 0)
        if allowed is None:
            errs.append("%s: %d levels of %s in history but no cap or block" % (st, n, bk))
        elif n > allowed:
            errs.append("%s: %d levels of %s in history > %s allowed" % (st, n, bk, fmt_num(allowed)))
    # 3. frontier totals against 2020 shares (+-20%): the pool sized by the share must hold
    for d in detail:
        if not d["share"]:
            continue
        g = FAMILIES[d["family"]][1]
        target = d["share"] * L2046[d["family"]]
        got = d["T"] / (1 + g)
        if got < 0.8 * target and (0.8 * target - got) * (1 + g) >= 1:   # a block of 1 level cannot round closer
            errs.append("%s %s: pool/(1+g) %.0f below 80%% of the 2020 share x L2046 (%.0f)"
                        % (d["state"], d["family"], got, target))
        elif got > 1.2 * target:
            warns.append("%s %s: pool/(1+g) %.0f above 120%% of the share target %.0f (CWP2 cap or 1946 mines dominate)"
                         % (d["state"], d["family"], got, target))
    # 4. groups (flags resolved through parent_group)
    flags = group_flags(root)
    for fam in FAMILIES:
        g = "bg_%s_mining" % fam
        f = flags.get(g, {})
        if f.get("discoverable_resource") != "yes" or f.get("depletable_resource") != "no":
            errs.append("%s: not discoverable_resource = yes / depletable_resource = no" % g)
    for g in ("bg_oil_rig", "bg_oil_platform", "bg_natural_gas_well"):
        f = flags.get(g, {})
        if f.get("discoverable_resource") != "yes" or f.get("depletable_resource") != "yes":
            errs.append("%s: not discoverable_resource = yes / depletable_resource = yes" % g)
    return errs, warns


def headroom(detail, levels):
    out = {}
    fams = [(f, b) for f, (b, _) in FAMILIES.items()] + list(SCALED.items())
    for fam, bld in fams:
        D = sum(d["D"] for d in detail if d["family"] == fam)
        T = sum(d["T"] for d in detail if d["family"] == fam)
        B = sum(n for (st, b), n in levels.items() if b == bld)
        out[fam] = {"built": B, "discovered": D, "total": T, "H": (D - B) / B if B else None}
    return out


def report_md(path, model, detail, levels, L2046, world_start, errs, warns):
    hr = headroom(detail, levels)
    w = ["# Mining map model (tools/mining/gen_resources.py)", "",
         "## World headroom at start", "",
         "H = (discovered - built) / built, world-wide, 1 January 1946. Target 0.5-1.5.", "",
         "| Family | Built 1946 | Discovered | Total pool | H | L2046 |", "|---|---|---|---|---|---|"]
    for fam, h in hr.items():
        w.append("| %s | %d | %d | %d | %s | %.0f |" % (fam, h["built"], h["discovered"], h["total"],
                                                      "%.2f" % h["H"] if h["H"] is not None else "-", L2046[fam]))
    w += ["", "L2046 oil %.0f levels, gas %.0f levels (shale and offshore sizing)." % (L2046["oil"], L2046["gas"]), "",
          "## Per state", "", "| State | Family | Built | CWP2 cap | Frontier F | Total | Discovered | Undiscovered | Mult |",
          "|---|---|---|---|---|---|---|---|---|"]
    for d in sorted(detail, key=lambda d: (d["family"], -d["T"])):
        w.append("| %s | %s | %d | %d | %.0f | %d | %d | %d | %s |" % (d["state"], d["family"], d["built"], d["cap"],
                                                                     d["F"], d["T"], d["D"], d["U"], fmt_num(d["mult"])))
    w += ["", "## Oil, gas and platform blocks with changes", "", "| State | Block | Discovered | Undiscovered | Discover mult | Deplete mult |",
          "|---|---|---|---|---|---|"]
    snap_caps, snap_blocks = read_snapshot()
    for st in sorted(model):
        for t in ("building_oil_rig", "building_oil_platform", "building_natural_gas_well"):
            b = model[st]["blocks"].get(t)
            if not b:
                continue
            o = snap_blocks.get(st, {}).get(t)
            if o and all(abs((o.get(k) or 0) - (b.get(k) or 0)) < 1e-9 for k in
                         ("discovered", "undiscovered", "discover_chance_mult", "deplete_chance_mult")):
                continue
            w.append("| %s | %s | %s | %s | %s | %s |" % (st, t[9:], fmt_num(b["discovered"]), fmt_num(b["undiscovered"]),
                                                        fmt_num(b.get("discover_chance_mult") or 1),
                                                        fmt_num(b.get("deplete_chance_mult") or 1)))
    w += ["", "## Check", "", "Errors: %d" % len(errs)] + ["- " + e for e in errs] + \
         ["", "Notes: %d" % len(warns)] + ["- " + x for x in warns]
    open(path, "w", encoding="utf-8").write("\n".join(w) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mining rework map generator and static check")
    ap.add_argument("--root", default=".")
    ap.add_argument("--snapshot", metavar="REF", help="write cwp2_resources.csv from this git ref and stop")
    ap.add_argument("--check", action="store_true", help="static check only, write nothing")
    ap.add_argument("--report", metavar="FILE", help="write a markdown summary")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    if a.snapshot:
        write_snapshot(root, a.snapshot)
        return 0
    basis = read_basis()
    ferro_l = solve_ferro_l2046(root, basis)
    model, detail, levels, L2046, world_start, problems, _ = build_model(root, ferro_l, basis)
    print("ferroalloy pool target %d (%.1fx %d demand / %.1f per level), L2046 %d; rare earth pool target %d "
          "(%.1fx the CWP2 pool)" % (
              ferro_target(), FERRO_POOL_COVER, FERRO_DEMAND_1990, FERRO_OUTPUT_PER_LEVEL_1990, ferro_l,
              ree_target(), REE_POOL_MULTIPLE))
    if not a.check:
        n = write_map(root, model)
        print("state region files rewritten: %d" % n)
        live = defaultdict(float)
        for (st, bk), v in levels.items():
            live[bk] += v
        for fam in REGENERATED:
            bk = SCALED.get(fam) or FAMILIES[fam][0]
            basis[fam] = {"building": bk, "levels": live.get(bk, 0.0),
                          "pool": int(sum(d["T"] for d in detail if d["family"] == fam)),
                          "note": "generated by gen_resources.py (R5)"}
        write_basis(basis)
    errs, warns = check(root, model, detail, levels, L2046, world_start, problems, basis)
    for fam, h in headroom(detail, levels).items():
        print("%-10s built %5d  discovered %5d  total %6d  H %s" % (fam, h["built"], h["discovered"], h["total"],
                                                                     "%.2f" % h["H"] if h["H"] is not None else "-"))
    print("L2046: " + ", ".join("%s %.0f" % kv for kv in L2046.items()))
    if a.report:
        report_md(a.report, model, detail, levels, L2046, world_start, errs, warns)
    for e in errs:
        print("ERROR " + e)
    print("%d errors, %d notes" % (len(errs), len(warns)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
