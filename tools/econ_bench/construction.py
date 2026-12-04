"""Planner construction in command economies (docs/agents/areas/labour-density.md, "Planner-cap trade-off check").

  python3 -m tools.econ_bench construction <out dir | save.v3> [--tags RUS,PRC,...] [--all]

Per country and sample, from the save's construction queues (`government_queue` and `private_queue` of each country):
  - gov_projects: distinct (state, building type) projects in the government queue, and gov_levels: queued elements
    (each element is one level; a project of 5 levels is 5 elements), gov_active: elements with a construction_speed;
  - gov_points: sum of construction_speed of the government queue's active elements, game points a week (a month is
    about x4.35);
  - points: the same sum over both queues, the total construction points used; gov_share = gov_points / points;
  - gov_left: construction_left summed over the government queue (points still to spend).
"Planner-queued" is the government queue: the AI planner queues state-built projects there and the budget pays them
(`construction_goods`); private projects (investment pool) are the other queue.

Command economies are the countries holding `law_command_economy` at the sample. Caveat: the save has no
construction-points capacity or "used" figure. Used points are the sum of the active elements' `construction_speed`,
a snapshot of the week (the method of the capital-growth audit, scratch-a/ext.py), so it counts only projects that
were being built when the save was written, and points a country had but could not spend do not show. Treat
gov_points as an index of what the planner puts to work, not an exact budget.
"""
from __future__ import annotations

import re
from pathlib import Path

from .save import db_entries, field, sub_block, top_section

CMD_LAW = "law_command_economy"
FOCUS = ["RUS", "PRC"]


def _queue(body: str) -> dict:
    q = {"levels": 0, "active": 0, "points": 0.0, "left": 0.0}
    projects = set()
    for p in re.split(r"(?<![\w_])type=(?=building_)", body)[1:]:
        t = re.match(r"(\w+)", p).group(1)
        st = re.search(r"state=(\d+)", p)
        projects.add((t, st.group(1) if st else None))
        q["levels"] += 1
        cl = re.search(r"construction_left=([\d.]+)", p)
        sp = re.search(r"\n\s*construction_speed=([\d.]+)", p)
        q["left"] += float(cl.group(1)) if cl else 0.0
        if sp and float(sp.group(1)) > 0:
            q["active"] += 1
            q["points"] += float(sp.group(1))
    q["projects"] = len(projects)
    return q


def extract_construction(text: str, countries: dict, cids_by_tag: dict | None = None) -> None:
    """Add `command_economy` and `queue` {gov, private, points, gov_share} to each country dict (keyed by cid)."""
    cmd = set()
    for _, b in db_entries(top_section(text, "laws")):
        if "active=yes" in b and field(b, "law") == CMD_LAW:
            cmd.add(field(b, "country"))
    for cid, body in db_entries(top_section(text, "country_manager")):
        c = countries.get(cid)
        if c is None:
            continue
        gov = _queue(sub_block(body, "government_queue"))
        prv = _queue(sub_block(body, "private_queue"))
        pts = gov["points"] + prv["points"]
        c["command_economy"] = cid in cmd
        c["queue"] = {"gov": gov, "private": prv, "points": pts,
                      "gov_share": gov["points"] / pts if pts else None}


def load(src: Path):
    from .steel_route import load as L
    return L(src)


def rows(samples, tags=None, every_command=True):
    """[(run, date, tag, queue)] for the focus tags and, when every_command, every command economy."""
    from .steel_route import _date
    out = []
    for run, s in sorted(samples, key=lambda rs: (rs[0], _date(rs[1]["date"]))):
        for tag, c in sorted(s["countries"].items()):
            q = c.get("queue")
            if q is None:
                continue
            if tag in (tags or FOCUS) or (every_command and c.get("command_economy")):
                out.append((run, s["date"], tag, q, c.get("command_economy")))
    return out


def section(samples, tags=None, every_command=True):
    tags = tags or FOCUS
    md = ["## Planner construction (government queue) in command economies", "",
          "Planner-cap trade-off check (labour-density.md). Points are game points a week from the save's queues "
          "(sum of `construction_speed` of active elements; the save has no capacity figure, so this is a snapshot "
          "estimate). Levels = queued elements, projects = distinct (state, building type). "
          "Command economy = holds `law_command_economy` at the sample.", "",
          "| run | date | country | cmd | gov projects | gov levels (active) | gov points/wk | total points/wk | gov share | gov left |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    n = 0
    for run, date, tag, q, cmd in rows(samples, tags, every_command):
        g = q["gov"]
        sh = f"{q['gov_share']:.0%}" if q["gov_share"] is not None else "-"
        md.append(f"| {run} | {date} | {tag} | {'yes' if cmd else 'no'} | {g['projects']} | {g['levels']} ({g['active']}) | "
                  f"{g['points']:.0f} | {q['points']:.0f} | {sh} | {g['left']:.0f} |")
        n += 1
    if not n:
        md.append("| (no sample carries queue data: re-extract the saves) | | | | | | | | | |")
    md.append("")
    return md


def main(src, tags=None, every_command=True):
    print("\n".join(section(load(Path(src).expanduser()), tags, every_command)))
    return 0
