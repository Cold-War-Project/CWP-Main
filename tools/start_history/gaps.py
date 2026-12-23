"""Start gaps (docs/agents/areas/start-situation.md, "Start gaps: cut-off states, railways and offices").

Applies `gaps_1946.tsv`: per tag, state and building a signed change of levels, each with its reason. The table holds
the decisions (measured on the 1946.2.1 to 1946.7.1 saves of an observer run); this command only writes them, so it needs
no save. It covers:
- ports for coastal states with no port and no land route to their market capital (every input good was missing there);
- railways for states whose use is above their undamaged infrastructure;
- government offices, moved to the states that lack tax capacity or taken off where they are far above need;
- trade centres for a trading country without one, or with too few to buy what it lacks;
- the two paper mills of Java, whose lack left the Republic's offices without paper;
- universities and railways taken off colonies that had none and could not pay for them.

  python3 -m tools.start_history gaps [--write]

Rerunnable: a touched block's tag comment records `start-gaps OLD>NEW`; a block whose level is already NEW is left alone,
one that another tool has since resized is reported and skipped. A block at 0 levels is removed. Locks: rows of the
Chinese Civil War tags are refused. The table goes against the area locks on administration, universities and railways
and the commit locks on the Java and Iceland blocks on purpose; each row states its reason.
"""
from __future__ import annotations

import collections
import csv
import os
import re

from . import emit as E
from . import parse as P
from .start_admin import MARK as ADMIN_MARK

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gaps_1946.tsv")
MARK = re.compile(r"\s*\|?\s*start-gaps (\d+)>(\d+)")
REFUSED = {"ROC", "PRC"}
# The buildings the table may change, with the methods of a new block (every 1946 country can run them; universities
# are only taken away).
NEW_PMS = {
    "building_port": ["pm_anchorage"],
    "building_railway": ["pm_steam_trains", "pm_basic_rolling_stock"],
    "building_trade_center": ["pm_trade_center", "pm_regular_trading"],
    "building_university": [],
    "building_paper_manufactories": ["pm_pre_war_paper", "pm_no_automation"],
    "building_government_administration": ["pm_filing_systems", "pm_mail_couriers", "pm_no_administration_outsourcing"],
}


def load(path=TABLE):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader((x for x in f if not x.startswith("##")), delimiter="\t"))
    seen = set()
    for r in rows:
        key = (r["tag"], r["state"], r["building"])
        if key in seen:
            raise ValueError(f"gaps_1946.tsv: {key} listed twice")
        if r["building"] not in NEW_PMS or r["tag"] in REFUSED:
            raise ValueError(f"gaps_1946.tsv: {key} is not this table's to change")
        seen.add(key)
        r["old"], r["new"] = int(r["old"]), int(r["new"])
    return rows


def _spec(row, mark):
    old = ""
    if row.tagged:
        s = row.tagged.strip()[len(P.TAG_COMMENT):].strip()
        # a start-admin +N mark no longer describes the new size, and that tool would take N levels off again
        old = ADMIN_MARK.sub("", MARK.sub("", s.split(" ", 1)[1] if " " in s else "")).strip()
    return (old + " | " if old else "") + mark


def cmd_gaps(args):
    files = P.parse_all(args.root)
    blocks, containers = collections.defaultdict(list), {}
    for bf in files:
        for ci, c in enumerate(bf.containers):
            containers.setdefault((c.owner, c.state), (bf, ci))
        for r in bf.rows:
            blocks[(r.owner, r.state, r.building)].append((bf, r))
    changes, inserts = collections.defaultdict(dict), collections.defaultdict(dict)
    bad, done, net = 0, 0, collections.Counter()
    for row in load(args.table or TABLE):
        tag, state, building, old, new = (row[k] for k in ("tag", "state", "building", "old", "new"))
        here = blocks.get((tag, state, building), [])
        level = sum(r.levels for _, r in here)
        if level == new:
            done += 1
            continue
        if level != old or any(not r.canonical for _, r in here):
            print(f"  {tag} {state} {building}: found {level} levels, the table expects {old}; skipped")
            bad += 1
            continue
        mark = f"start-gaps {old}>{new}"
        net[building] += new - old
        if not here:
            if (tag, state) not in containers:
                print(f"  {tag} {state}: no region_state block; skipped")
                bad += 1
                continue
            bf, ci = containers[(tag, state)]
            node = E.new_block(building, [("country", {"country": f'"c:{tag}"', "levels": str(new)})], NEW_PMS[building])
            inserts[bf.name].setdefault(ci, []).append((node, tag, mark))
            continue
        # several blocks of one building in a state: the first takes the change, down to 0, then the next
        left = new - old
        for bf, r in here:
            to = max(0, r.levels + left)
            left -= to - r.levels
            if to != r.levels:
                node = E.scale_ownership(r, to) if to else None
                changes[bf.name][r.id] = (node, tag, _spec(r, mark))
            if not left:
                break
    for bf in files:
        if bf.name in changes or bf.name in inserts:
            data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
            if args.write:
                with open(bf.path, "wb") as f:
                    f.write(data)
            print(f"  {'wrote' if args.write else 'would write'} {bf.name}")
    print(f"levels changed: {dict(net)}; rows already in place: {done}; problems: {bad}")
    return 1 if bad else 0
