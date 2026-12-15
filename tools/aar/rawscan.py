"""One light pass over a save for what the econ samples and observer dumps miss (stdlib only).

Per save, cached as JSON:
  countries: cid -> {tag, civil_war, prev (previous_definitions), last_cw (last_civil_war_date), vars (cwp_* country
             variables, including timed ones that carry a tick= line between flag and data)}
  wars:      war id -> {start, peace, dead, play (diplomatic play id), play type, initiator, target, participants (cids)}
  war_goals: goal id -> {type, holder, target, state, region (state region key), play, demand, status, method, progress}
  blocs:     bloc id -> {status, founded, name / name_key, identity, leader, founder, cohesion, cwp_ modifiers}

Rebels (civil_war=yes) share their country's definition; labels() names them "TAG~rebels".
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.econ_bench.save import db_entries, field, read_text, sub_block, top_section  # noqa: E402


def scan(path: str) -> dict:
    text = read_text(path)
    date = re.search(r"^date=([\d.]+)", text, re.M).group(1)
    cmap = {c: field(b, "type") for c, b in db_entries(top_section(text, "cultures"))}
    countries = {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        tag = field(b, "definition")
        if not tag:
            continue
        prev = re.search(r"^\tprevious_definitions=\{([^}]*)\}", b, re.M)
        vb = sub_block(b, "variables")
        countries[cid] = {"tag": tag, "civil_war": bool(re.search(r"^\tcivil_war=yes", b, re.M)),
                          "prev": prev.group(1).split() if prev else [],
                          "last_cw": field(b, "last_civil_war_date"),
                          "vars": sorted(set(re.findall(r"flag=(cwp_\w+)", vb))),
                          "cultures": sorted(cmap.get(x, x) for x in sub_block(b, "cultures").split()),
                          "prof": _prof(sub_block(b, "pop_statistics")), "states": [], "mig_in": 0, "mig_out": 0,
                          "bloc_core": field(b, "power_bloc_as_core")}
    regions = {}
    for sid, b in db_entries(top_section(text, "states")):
        regions[sid] = field(b, "region")
        c = countries.get(field(b, "country"))
        if not c:
            continue
        c["states"].append(sid)
        m = sub_block(b, "last_week_pop_migration_statistics")
        c["mig_in"] += int(float(field(m, "weekly_immigration", 2) or 0))
        c["mig_out"] += int(float(field(m, "weekly_emigration", 2) or 0))
    plays = {pid: {"initiator": field(b, "initiator"), "target": field(b, "target"), "type": field(b, "type")}
             for pid, b in db_entries(top_section(text, "diplomatic_plays"))}
    wars = {}
    for wid, b in db_entries(top_section(text, "war_manager")):
        pl = plays.get(field(b, "diplomatic_play"), {})
        peace = field(b, "peace_date")
        wars[wid] = {"start": field(b, "start_date"), "peace": None if peace in (None, "1.1.1") else peace,
                     "play": field(b, "diplomatic_play"),
                     "dead": "dead=yes" in b, "type": pl.get("type"), "initiator": pl.get("initiator"),
                     "target": pl.get("target"),
                     "participants": sorted(set(re.findall(r"\bcountry=(\d+)\s*violator", b)))}
    blocs = {}
    for bid, b in db_entries(top_section(text, "power_bloc_manager")):
        nm = re.search(r'localized_name="([^"]+)"', b) or re.search(r'^\t\tname="([^"]+)"', b, re.M)
        gen = re.search(r"power_bloc_name=(\w+)", b)  # generated names: name={ name={ power_bloc_name=KEY } }
        coh = field(b, "cohesion")
        blocs[bid] = {"status": field(b, "status"), "founded": field(b, "founding_date"),
                      "name": nm.group(1) if nm else None, "name_key": gen.group(1) if gen else None,
                      "identity": field(b, "identity"), "leader": field(b, "leader"), "founder": field(b, "founder"),
                      "cohesion": float(coh) if coh is not None else None,
                      "modifiers": sorted(set(re.findall(r"modifier=(cwp_\w+)", b)))}
    goals = {}
    for gid, b in db_entries(top_section(text, "war_goal_manager")):
        tg = sub_block(b, "target")
        goals[gid] = {"type": field(b, "type"), "holder": field(b, "holder"), "play": field(b, "diplomatic_play"),
                      "target": (re.search(r"(?<![\w.])country=(\d+)", tg) or [None, None])[1],
                      "state": (re.search(r"(?<![\w.])state=(\d+)", tg) or [None, None])[1], "demand": field(b, "demand_type"),
                      "status": field(b, "status"), "method": field(b, "execution_method"),
                      "progress": field(b, "enforcement_progress")}
    for g in goals.values():
        g["region"] = regions.get(g["state"]) if g["state"] else None
    return {"v": 6, "date": date, "countries": countries, "wars": wars, "blocs": blocs, "war_goals": goals}


# population_by_profession indexes pop types in alphabetical order of their keys (checked on a 1991 save:
# 7=farmers, 11=peasants, 8=laborers, 9=machinists ...)
POP_TYPES = ["academics", "aristocrats", "bureaucrats", "capitalists", "clergymen", "clerks", "engineers", "farmers",
             "laborers", "machinists", "officers", "peasants", "shopkeepers", "slaves", "soldiers"]


def _prof(ps: str) -> dict:
    m = re.search(r"population_by_profession=\{\s*\d+([^}]*)\}", ps)
    out = {}
    for k, v in re.findall(r"(\d+)=(\d+)", m.group(1) if m else ""):
        i = int(k)
        out[POP_TYPES[i] if i < len(POP_TYPES) else k] = int(v)
    return out


def labels(sc: dict) -> dict:
    return {cid: c["tag"] + ("~rebels" if c["civil_war"] else "") for cid, c in sc["countries"].items()}


def _one(args):
    path, out = args
    os.nice(10)
    d = scan(path)
    tmp = out.with_suffix(".tmp")
    json.dump(d, open(tmp, "w"))
    tmp.rename(out)
    return str(out)


def scan_all(saves: list, cache_dir: Path, workers: int = 3) -> list:
    """Scan every save (cached); returns the scans sorted by save order."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    jobs = [(p, cache_dir / (os.path.basename(p).split(".v3")[0] + ".json")) for p in saves]
    def stale(o):  # v3 primary cultures; v4/v5 power blocs (cohesion, status, cwp_ modifiers) and bloc_core; v6 war goals and war play ids
        try:
            return json.load(open(o)).get("v", 1) < 6
        except (OSError, ValueError):
            return True
    todo = [j for j in jobs if not j[1].exists() or stale(j[1])]
    if todo:
        print(f"aar: raw-scanning {len(todo)} saves into {cache_dir} ...", file=sys.stderr)
        if workers > 1 and len(todo) > 1:
            from multiprocessing import Pool
            with Pool(min(workers, len(todo))) as pool:
                list(pool.imap_unordered(_one, todo))
        else:
            for j in todo:
                _one(j)
    return [json.load(open(o)) for _, o in jobs]
