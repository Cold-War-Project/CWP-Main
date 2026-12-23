"""devastation.py: war damage at the 1946 start as vanilla state devastation (Jack, 28 Nov 2026).

"For war damaged economies can we use state devastation to temporarily depress GDP to be restored as it clears?"
Two rules from Jack: one criterion for every country (no case-by-case picks), and no forced outcomes (devastation
decays by the engine's own rule, never by a date).

Criterion. devastation of a state = min(CAP, SCALE x damage) for every state of an exposed region, where
- damage is the state owner's war damage index, max(0, 1 - GDP 1946 / GDP 1938) from Maddison (war_damage.tsv);
  an owner with no index (or 0) gets none, so neutral co-owners of a split region are not devastated;
- a region is exposed when it held a land front or battle in 1939-45 or was a sustained strategic-bombing target
  (war_theatres.tsv, one source per row).
SCALE 200 means the start throughput loss (0.25 x devastation / 100) is half the 1938-46 output loss: half the gap
is read as idle capacity that returns as devastation clears, the other half as capacity S5 and the regional slices
removed. CAP 60: see the notes (infrastructure and mortality).

Engine (vanilla 1.15.2, not overridden by the mod): the static modifier state_region_devastation scales linearly with
devastation (at 100: building_throughput_add -0.25, state_infrastructure_mult -0.75, state_construction_mult -0.5,
state_mortality_mult +1.0, state_migration_pull_mult -2, state_devastation_decay_mult +3), and devastation decays
by DEVASTATION_DECAY_RATE 0.04 a day x (1 + 3 x devastation / 100) when no battle was fought in the state for 180
days. So dD/dt = -0.04 (1 + 0.03 D): D(t) = ((1 + 0.03 D0) e^(-0.0012 t) - 1) / 0.03, zero after
833 ln(1 + 0.03 D0) days. Checked on the integrated probe: Japan's history 100 / 85 / 60 read 66.3 / 55.1 / 36.4 on
1946.9.1 (243 days), as the formula gives.

Where: `region_state:TAG = { add_devastation = N }` in the region's block of common/history/states/00_states.txt,
after its create_state lines (add_devastation takes state and state-region scope; the probe shows devastation is
held per state: PRC and ROC halves of Shandong, Suzhou and Northern Anhui differ). The history already set Japan's and
Austria's devastation in these blocks (region scope), which the probe shows working.
The old case-by-case `effect_*_devastation` lines there are replaced by the rule.

Restore. In every applied region, light industry and services cut by the slices (RESTORE: the pre-slice level at
--pre-ref minus today's) come back on existing blocks, so that the probe-date GDP (1946.9, the model's calibration)
stays where the probe measured it while the restored capacity returns as devastation clears:
  V = the state's producing VA in the probe, c_old its devastation throughput loss there, c9 that of the new value on
  1946.9; restored VA (undevastated) = V / (1 - c9) - V / (1 - c_old), at the state's own VA per level of each type,
  limited to LABOUR_SHARE of the state's subsisting and unemployed workforce.
Not applied (computed and listed for the owning threads): regions owned in part by a tag at war at start whose
buildings another thread holds (ROC PRC TIB XIN: Chinese Civil War; IDS: Indonesian revolution; DAI VNM: Indochina)
and the RUS Manchurian states locked to the China thread.
"""
from __future__ import annotations

import json
import math
import os
import pickle
import re

from . import emit as E
from . import locks as L
from . import model as M
from . import parse as P

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 200.0
CAP = 60
DECAY = 0.04          # DEVASTATION_DECAY_RATE (per day, absolute value)
DECAY_MULT = 3.0      # state_devastation_decay_mult at devastation 100
THROUGHPUT = 0.25     # building_throughput_add at devastation 100
INFRA = 0.75
PROBE_DAYS = 243      # 1946.1.1 -> 1946.9.1
LABOUR_SHARE = 0.5
NOT_APPLIED = {"ROC": "Chinese Civil War thread", "PRC": "Chinese Civil War thread",
               "TIB": "Chinese Civil War thread", "XIN": "Chinese Civil War thread",
               "IDS": "Indonesian revolution (decolonization thread; at war at start)",
               "DAI": "Indochina war (theatre tag)", "VNM": "Indochina war (theatre tag)"}
RESTORE = ("building_food_industry", "building_textile_manufactories", "building_furniture_manufactories",
           "building_tool_manufactories", "building_paper_manufactories", "building_glassworks",
           "building_beverage_industries", "building_service_sectors")
STATES_FILE = os.path.join("common", "history", "states", "00_states.txt")
MARK = "# start_history devastation"
OLD_EFFECT = re.compile(r"^\t\teffect_(low|medium|high|immense|total)_devastation = yes[ \t]*$")
GEN_LINE = re.compile(r"^\t\t(region_state:\w+ = \{ )?add_devastation = \d+( \})?[ \t]*" + re.escape(MARK) + r".*$")
SLICE = "DEV"


# ---------- engine arithmetic ----------

def d_at(d0, days):
    if d0 <= 0:
        return 0.0
    v = ((1 + DECAY_MULT / 100 * d0) * math.exp(-DECAY * DECAY_MULT / 100 * days) - 1) / (DECAY_MULT / 100)
    return max(0.0, v)


def clear_days(d0):
    return 0.0 if d0 <= 0 else math.log(1 + DECAY_MULT / 100 * d0) / (DECAY * DECAY_MULT / 100)


def mean_d(d0, days=365):
    """Mean devastation over the first `days` days."""
    return sum(d_at(d0, t + 0.5) for t in range(days)) / days


# ---------- tables ----------

def _rows(name):
    out = []
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            out.append(line.rstrip("\n").split("\t"))
    return out


def damage_index():
    """{tag: (damage, row)}"""
    out = {}
    for tags, yr, pre, y46, src in _rows("war_damage.tsv"):
        d = max(0.0, 1 - float(y46) / float(pre))
        for t in tags.split():
            out[t] = (d, {"prewar_year": int(yr), "y_prewar": float(pre), "y1946": float(y46), "source": src})
    return out


def theatres():
    return {r[0]: (r[1], r[2]) for r in _rows("war_theatres.tsv")}


def locked_regions():
    return {lk["state"]: lk["reason"] for lk in L.load_locks()
            if lk["state"] != "*" and lk["building"] == "*" and lk["commit"] == "*"}


# ---------- probe ----------

def probe_states(path):
    """{(STATE, tag): {infra, use, dev}} from the probe save's states (cached)."""
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum
    import hashlib
    os.makedirs(M.CACHE, exist_ok=True)
    st_ = os.stat(path)
    key = hashlib.sha1(f"{os.path.abspath(path)}|{st_.st_size}|{st_.st_mtime}|dev1".encode()).hexdigest()[:16]
    cp = os.path.join(M.CACHE, f"dev-{key}.pkl")
    if os.path.exists(cp):
        return pickle.load(open(cp, "rb"))
    text = read_text(path)
    tag_of = {cid: (field(b, "definition") or "").strip('"') for cid, b in db_entries(top_section(text, "country_manager"))}
    out = {}
    for _, b in db_entries(top_section(text, "states")):
        r, tg = (field(b, "region") or "").strip('"'), tag_of.get(field(b, "country"))
        if not tg:
            continue
        m = re.search(r"^\tdevastation=([\d.]+)", b, re.M)
        out[(r, tg)] = {"infra": fnum(b, "infrastructure"), "use": fnum(b, "infrastructure_usage"),
                        "dev": float(m.group(1)) if m else 0.0}
    pickle.dump(out, open(cp, "wb"))
    return out


# ---------- the plan ----------

def plan(probe, files, pre_files, exclude=frozenset()):
    dmg, th, lockr = damage_index(), theatres(), locked_regions()
    lab = M.state_labour(probe)
    pst = probe_states(probe)
    mdl = M.Model(M.load_save(probe))
    owners = {}
    for (s, t), d in lab.items():
        owners.setdefault(s, {})[t] = d
    regions = {}
    for s, (basis, src) in th.items():
        own = owners.get(s, {})
        by = {t: min(CAP, int(round(SCALE * dmg[t][0]))) for t in own if t in dmg}
        by = {t: v for t, v in by.items() if v > 0}
        dm = max((dmg[t][0] for t in by), default=0.0)
        d0 = max(by.values(), default=0)
        why = [NOT_APPLIED[t] for t in own if t in NOT_APPLIED]
        if s in lockr:
            why.append(lockr[s])
        regions[s] = {"owners": sorted(own), "damage": dm, "d0": d0, "by": by, "basis": basis, "source": src,
                      "no_index": sorted(t for t in own if t not in dmg),
                      "applied": d0 > 0 and not why, "held": sorted(set(why)) if d0 > 0 else []}
    # levels now and before the slices
    def levels(fs):
        out = {}
        for bf in fs:
            for r in bf.rows:
                k = (r.owner, r.state, r.building)
                out[k] = out.get(k, 0) + r.levels
        return out
    now, pre = levels(files), levels(pre_files)
    per_state = []
    for s, R in regions.items():
        for t, d0 in sorted(R["by"].items()):
            c9 = THROUGHPUT * d_at(d0, PROBE_DAYS) / 100
            c0 = THROUGHPUT * d0 / 100
            d = owners[s][t]
            V = sum(x[2] - x[3] for x in d["bld"].values() if x[2] > 0)
            cold = THROUGHPUT * pst.get((s, t), {}).get("dev", 0.0) / 100
            Vu = V / (1 - cold) if V > 0 else 0.0
            need = max(0.0, V / (1 - c9) - Vu) if V > 0 else 0.0
            cands = []
            for b in RESTORE:
                x = d["bld"].get(b)
                room = pre.get((t, s, b), 0) - now.get((t, s, b), 0)
                if not x or x[0] <= 0 or room <= 0 or now.get((t, s, b), 0) <= 0 or (t, s, b) in exclude:
                    continue
                va = (x[2] - x[3]) / x[0] / (1 - cold)
                if va <= 0:
                    continue
                cands.append((b, room, va, x[1] / x[0]))
            labour = LABOUR_SHARE * (d["subsisting"] + d["unemployed"])
            add, gain, jobs = {}, 0.0, 0.0
            if R["applied"] and need > 0 and cands:
                def at(f):
                    a = {b: int(f * room + 0.5) for b, room, _, _ in cands}
                    g = sum(a[b] * va for b, _, va, _ in cands)
                    j = sum(a[b] * e for b, _, _, e in cands)
                    return a, g, j
                lo, hi = 0.0, 1.0
                for _ in range(40):
                    m = (lo + hi) / 2
                    _, g, j = at(m)
                    if g <= need and j <= labour:
                        lo = m
                    else:
                        hi = m
                add, gain, jobs = at(lo)
                add = {b: n for b, n in add.items() if n > 0}
            r = mdl.r(t) if t in mdl.c else mdl.r_world
            per_state.append({"state": s, "tag": t, "d0": d0, "d9": d_at(d0, PROBE_DAYS),
                              "d_probe": pst.get((s, t), {}).get("dev", 0.0), "c0": c0, "c9": c9, "c_old": cold,
                              "V": V, "Vu": Vu, "need": need, "gain": gain, "jobs": jobs, "labour": labour,
                              "add": add, "room": {b: room for b, room, _, _ in cands}, "r": r,
                              "applied": R["applied"], "pop": d["pop"],
                              "infra0": pst.get((s, t), {}).get("infra", 0.0) / (1 - INFRA * pst.get((s, t), {}).get("dev", 0.0) / 100),
                              "use": pst.get((s, t), {}).get("use", 0.0)})
    tags = {}
    for x in per_state:
        T = tags.setdefault(x["tag"], {"tag": x["tag"], "gdp": mdl.c[x["tag"]]["gdp"] if x["tag"] in mdl.c else 0.0,
                                       "d9": 0.0, "d0": 0.0, "rec": 0.0, "s": [], "held": True,
                                       "income": (mdl.c.get(x["tag"]) or {}).get("weekly_income", 0.0),
                                       "expenses": (mdl.c.get(x["tag"]) or {}).get("weekly_expenses", 0.0)})
        k = 52 / x["r"]
        U = x["Vu"] + (x["gain"] if x["applied"] else 0.0)
        c0, c9 = (x["c0"], x["c9"]) if x["applied"] else (0.0, 0.0)
        if not x["applied"]:      # listed only: what it would do, with no restore
            c0, c9 = x["c0"], x["c9"]
            T.setdefault("would9", 0.0)
            T["would9"] += (x["Vu"] * (1 - c9) - x["V"]) * k
        else:
            T["d9"] += (U * (1 - c9) - x["V"]) * k
            T["d0"] += (U * (1 - c0) - x["V"]) * k
            T["rec"] += (U - x["V"]) * k
        T["s"].append(x)
        T["held"] = T["held"] and not x["applied"]
    return regions, per_state, tags


# ---------- writing ----------

def write_states(root, regions, write):
    path = os.path.join(root, STATES_FILE)
    raw = open(path, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    lines = text.split("\n")
    out, cur, removed, added = [], None, 0, 0
    want = {s: R for s, R in regions.items() if R["applied"]}
    dmg = damage_index()
    for ln in lines:
        m = re.match(r"^\ts:(STATE_\w+) = \{", ln)
        if m:
            cur = m.group(1)
        if cur and (OLD_EFFECT.match(ln) or GEN_LINE.match(ln)):
            removed += 1
            continue
        if cur and ln.rstrip() == "\t}":
            R = want.get(cur)
            for t, d0 in sorted((R or {}).get("by", {}).items()):
                out.append(f"\t\tregion_state:{t} = {{ add_devastation = {d0} }} {MARK}: war damage "
                           f"{dmg[t][0]:.2f}, {R['basis']}")
                added += 1
            cur = None
        out.append(ln)
    missing = [s for s in want if not re.search(rf"^\ts:{s} = \{{", text, re.M)]
    data = "\n".join(out).encode("utf-8")
    if write:
        open(path, "wb").write((b"\xef\xbb\xbf" if bom else b"") + data)
    return removed, added, missing


def write_buildings(root, base, per_state, write):
    files = P.parse_all_at(root, base) if base else P.parse_all(root)
    blame = L.Blame(root, base)
    locks, overrides = L.load_locks(), L.load_overrides()
    want = {}
    for x in per_state:
        for b, n in x["add"].items():
            want[(x["tag"], x["state"], b)] = n
    changes, done, refused, seen = {}, [], [], set()
    for bf in files:
        for r in bf.rows:
            k = (r.owner, r.state, r.building)
            if k not in want or k in seen:
                continue
            ok, mode, why = L.check(bf, r, blame, locks, overrides, SLICE)
            if not ok:
                refused.append((k, why))
                continue
            seen.add(k)
            changes.setdefault(bf.name, {})[r.id] = (E.scale_ownership(r, r.levels + want[k]), r.owner,
                                                    "DEV restore: idle war-damaged capacity, returns as devastation clears")
            done.append((k, r.levels, r.levels + want[k]))
    for bf in files:
        if bf.name in changes:
            data = E.emit_file(bf, changes[bf.name], {})
            if write:
                open(bf.path, "wb").write(data)
    return done, refused, [k for k in want if k not in seen]


# ---------- report ----------

def report(regions, per_state, tags, ref):
    dmg = damage_index()
    mad = {r["tag"]: r for r in ref}
    L_ = ["# Devastation at start (generated by `python3 -m tools.start_history devastation`)", "",
          f"Rule: devastation = min({CAP}, {SCALE:.0f} x damage) on exposed regions; decay 0.04/day x (1 + 3 D/100); "
          f"probe date {PROBE_DAYS} days after start.", ""]
    L_ += ["## Per tag (applied)", "",
           "| tag | damage | states | mean D at start | D on 1946.9 | clears (days, max) | GDP probe £M | 1946.9 with devastation | at start (1946.1) | recovered | recovered / 1946.9 | levels restored | jobs | income £k/wk probe -> start | surplus probe -> start |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, T in sorted(tags.items(), key=lambda kv: -kv[1]["gdp"]):
        if T["held"]:
            continue
        S = [x for x in T["s"] if x["applied"]]
        if not S:
            continue
        g = T["gdp"] / 1e6
        g9, g0, gr = g + T["d9"] / 1e6, g + T["d0"] / 1e6, g + T["rec"] / 1e6
        md0 = sum(x["d0"] for x in S) / len(S)
        md9 = sum(x["d9"] for x in S) / len(S)
        cl = max(clear_days(x["d0"]) for x in S)
        lv = sum(sum(x["add"].values()) for x in S)
        jobs = sum(x["jobs"] for x in S)
        inc0 = T["income"] * (g0 / g) if g else 0
        L_.append(f"| {t} | {dmg.get(t, (0,))[0]:.3f} | {len(S)} | {md0:.0f} | {md9:.0f} | {cl:.0f} | {g:.1f} | {g9:.1f} | "
                  f"{g0:.1f} | {gr:.1f} | {gr / g9:.3f} | {lv} | {jobs / 1e3:.0f}k | {T['income'] / 1e3:.0f} -> {inc0 / 1e3:.0f} | "
                  f"{(T['income'] - T['expenses']) / 1e3:+.0f} -> {(inc0 - T['expenses']) / 1e3:+.0f} |")
    L_ += ["", "## Not applied: listed for the owning threads", "",
           "| region | owners | damage | devastation by the rule | held by | basis |", "|---|---|---|---|---|---|"]
    for s, R in sorted(regions.items()):
        if R["held"]:
            L_.append(f"| {s} | {' '.join(R['owners'])} | {R['damage']:.3f} | {R['d0']} | {'; '.join(R['held'])} | {R['basis']} |")
    L_ += ["", "## Theatre regions with no devastation (index 0 or no index)", "",
           "| region | owners | damage | owners without an index |", "|---|---|---|---|"]
    for s, R in sorted(regions.items()):
        if R["d0"] <= 0:
            L_.append(f"| {s} | {' '.join(R['owners'])} | {R['damage']:.3f} | {' '.join(R['no_index'])} |")
    L_ += ["", "## Per state", "",
           "| state | tag | D start | D probe before | D 1946.9 | infra0 / usage | infra at start / usage | VA £k/wk | restore needed | restored | levels |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in sorted(per_state, key=lambda x: (x["tag"], x["state"])):
        if not x["applied"]:
            continue
        i0 = x["infra0"] / x["use"] if x["use"] else 0
        is_ = x["infra0"] * (1 - INFRA * x["d0"] / 100) / x["use"] if x["use"] else 0
        L_.append(f"| {x['state']} | {x['tag']} | {x['d0']} | {x['d_probe']:.0f} | {x['d9']:.0f} | {i0:.2f} | {is_:.2f} | "
                  f"{x['V'] / 1e3:.1f} | {x['need'] / 1e3:.1f} | {x['gain'] / 1e3:.1f} | "
                  f"{', '.join(f'{b[9:]} +{n}' for b, n in sorted(x['add'].items())) or '-'} |")
    return "\n".join(L_) + "\n"


def cmd_devastation(args):
    root = args.root
    files = P.parse_all_at(root, args.base) if args.base else P.parse_all(root)
    pre_files = P.parse_all_at(root, args.pre_ref)
    regions, per_state, tags = plan(args.probe, files, pre_files)
    _, refused, _ = write_buildings(root, args.base, per_state, False)
    if refused:     # locked blocks: plan again without them, so the restore and the GDP figures only count what is written
        regions, per_state, tags = plan(args.probe, files, pre_files, frozenset(k for k, _ in refused))
    removed, added, missing = write_states(root, regions, args.write)
    done, refused2, unplaced = write_buildings(root, args.base, per_state, args.write)
    refused += refused2
    print(f"states: {removed} old lines removed, {added} add_devastation lines; missing regions: {missing}")
    print(f"buildings: {len(done)} blocks raised, {sum(b - a for _, a, b in done)} levels; refused {len(refused)}; unplaced {len(unplaced)}")
    for k, why in refused[:40]:
        print("  refused", k, why)
    md = report(regions, per_state, tags, [])
    if args.report:
        open(args.report, "w").write(md)
    if args.json:
        json.dump({"regions": regions, "states": per_state,
                   "tags": {t: {k: v for k, v in T.items() if k != "s"} for t, T in tags.items()},
                   "done": [[list(k), a, b] for k, a, b in done], "refused": [[list(k), w] for k, w in refused]},
                  open(args.json, "w"), indent=1)
    print(md[:6000])
    return 0
