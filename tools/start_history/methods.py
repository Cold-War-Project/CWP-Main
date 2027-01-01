"""Methods in use in 1946 (methods_1946.tsv; docs/agents/areas/workforce.md, "American output").

  python3 -m tools.start_history methods [--table TSV] [--write]

Sets the production methods that a country's start buildings really ran. A method replaces the one of its own group and
leaves the other groups alone. `add` puts levels
on, for goods that ran short, or takes them off
(`x0.55`) where the better method makes as much with fewer people. The owner needs the technology in its history file; the step stops if it is missing. A block that has been through carries the
note `methods 1946` and is not touched again. Run it before `workforce`, on a tree without workforce notes.
"""
from __future__ import annotations

import copy
import csv
import os
import re

from . import emit as E
from . import gamedata as GD
from . import parse as P
from . import refill as RF

TABLE = os.path.join(os.path.dirname(__file__), "methods_1946.tsv")
NOTE = "methods 1946"


def cmd_methods(args):
    with open(args.table or TABLE, encoding="utf-8") as f:
        table = list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))
    pms, groups, blds = GD.production_methods(args.root)
    techs = GD.country_techs(args.root)
    count = 0
    for bf in P.parse_all(args.root):
        changes = {}
        for r in bf.rows:
            rows = [t for t in table if t["tag"] == r.owner and t["building"] == r.building and r.levels
                    and (t["states"] == "*" or (t["states"] == "empty" and not r.pms)
                         or r.state.replace("STATE_", "") in t["states"].split())]
            note = (r.tagged or "").strip()
            if not rows or NOTE in note:
                continue
            if "; workforce " in note:
                raise SystemExit(f"{bf.name}:{r.line}: take the workforce pass off first (git, not --undo, for exact owners)")
            new = list(r.pms or [])
            for t in rows:
                for m in t["methods"].split():
                    need = set(pms[m]["techs"]) - set(techs[r.owner])
                    if need:
                        raise SystemExit(f"{r.owner} lacks {sorted(need)} for {m}")
                    group = next(g for g in blds[r.building] if m in groups[g])
                    new = [p for p in new if p not in groups[group]] + [m]
            add = 0
            for t in rows:
                if t["add"].startswith("x"):
                    add += max(1, round(r.levels * float(t["add"][1:]))) - r.levels
                else:
                    add += int(t["add"] or 0)
            node = RF.scale_keep_companies(r, r.levels + add) if add else copy.deepcopy(r.node)
            node = E.set_pms(node, new) if new != list(r.pms or []) else node
            spec = re.sub(r"^# start_history \w+ ?", "", note) or "start jobs"
            changes[r.id] = (node, r.owner, f"{spec}; {NOTE}" + (f" {add:+d}" if add else ""))
        if changes:
            count += len(changes)
            data = E.emit_file(bf, changes)
            if args.write:
                open(bf.path, "wb").write(data)
    print(f"{count} blocks changed{'' if args.write else ' (dry run)'}")
    return 0
