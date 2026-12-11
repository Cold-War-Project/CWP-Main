"""One light pass over a save for what the econ samples and observer dumps miss (stdlib only).

Per save, cached as JSON:
  countries: cid -> {tag, civil_war, prev (previous_definitions), last_cw (last_civil_war_date), vars (cwp_* country
             variables, including timed ones that carry a tick= line between flag and data)}
  wars:      war id -> {start, peace, dead, play type, initiator, target, participants (cids)}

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
                          "cultures": sorted(cmap.get(x, x) for x in sub_block(b, "cultures").split())}
    plays = {pid: {"initiator": field(b, "initiator"), "target": field(b, "target"), "type": field(b, "type")}
             for pid, b in db_entries(top_section(text, "diplomatic_plays"))}
    wars = {}
    for wid, b in db_entries(top_section(text, "war_manager")):
        pl = plays.get(field(b, "diplomatic_play"), {})
        peace = field(b, "peace_date")
        wars[wid] = {"start": field(b, "start_date"), "peace": None if peace in (None, "1.1.1") else peace,
                     "dead": "dead=yes" in b, "type": pl.get("type"), "initiator": pl.get("initiator"),
                     "target": pl.get("target"),
                     "participants": sorted(set(re.findall(r"\bcountry=(\d+)\s*violator", b)))}
    return {"v": 2, "date": date, "countries": countries, "wars": wars}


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
    def stale(o):  # scans from before v2 lack primary cultures
        try:
            return json.load(open(o)).get("v", 1) < 2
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
