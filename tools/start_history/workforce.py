"""Start jobs that fit the workforce (docs/agents/areas/workforce.md).

  python3 -m tools.start_history workforce --measure SAVE [--table TSV]
  python3 -m tools.start_history workforce [--table TSV] [--slack 0.03] [--undo] [--write] [--report OUT.md]

The share of people in the workforce comes from the rights-of-women law and the health institution. Where the 1946
buildings ask for more workers than a state has, they would stand part empty from the first day. This pass takes the
excess levels off.

1. --measure reads a save of 1 January 1946 and writes one row per state and owner: people, workforce, law, health
   levels, the bonuses that the save ran on (read from the mod files at --save-rev), the filled jobs in buildings that
   the history does not place (urban centers, owner buildings), and all filled jobs outside subsistence.
2. The pass predicts each state's workforce with the bonuses the tree has now: people x (workforce / people + the
   change in the law's and the institution's bonus). Peasants are the buffer, so only the other jobs count.
3. Where the jobs pass (1 - slack) x that workforce, every movable block of the state shrinks by the same factor
   (largest remainder on whole levels). A block keeps the levels of a start company and one for each other owner.
   Movable: manufacturing, extraction, agriculture,
   plantations, fossil fuels, services and power. Never: government, military, ports, railways, trade centers,
   construction, banks, company buildings, monuments, and blocks under an explicit lock (locks.tsv). As with the shares
   rule, the blame rule does not apply. Jobs that the history does not place shrink by the same factor, because the
   game sizes them to the rest.
4. A changed block carries the note `workforce -n from b`. A rerun starts again from b, so the pass is idempotent and
   gives levels back when the bonuses rise. It refuses a block whose levels are not b - n.

Run it last: after balance, refill, funding and start-admin. Before one of them runs again, take this pass off with
--undo --write (refill refuses blocks whose levels do not match its own note), and put it back afterwards; levels can then sit one apart between the owners of a shared block. It does not edit specs/ or overrides.tsv.
"""
from __future__ import annotations

import collections
import csv
import os
import re
import subprocess

from . import emit as E
from . import locks as L
from . import parse as P
from . import refill as RF
from . import shares as S

TABLE = os.path.join(os.path.dirname(__file__), "workforce_1946.tsv")
LAW_FILE = "common/laws/00_rights_of_women.txt"
INST_FILE = "common/institutions/00_institutions.txt"
HEALTH = "institution_health_system"
KEY = "state_working_adult_ratio_add"
MOVABLE = {"bg_manufacturing", "bg_extraction", "bg_agriculture", "bg_plantations", "bg_fossil_fuels",
           "bg_urban_facilities", "bg_service", "bg_power"}
NOTE = re.compile(r"; workforce -(\d+) from (\d+)")
COLS = ["state", "tag", "people", "workforce", "law", "health", "law_bonus", "health_bonus", "other_jobs", "filled"]


def bonuses(read):
    """({law: workforce bonus}, the health institution's bonus a level)."""
    def find(nodes):
        for n in nodes:
            if n.key == KEY:
                return float(n.value)
            if n.kind == "block":
                v = find(n.value)
                if v is not None:
                    return v
        return None
    laws = {n.key: find(n.value) or 0.0 for n in P.parse_tree(read(LAW_FILE)) if n.kind == "block"}
    health = next(find(n.value) or 0.0 for n in P.parse_tree(read(INST_FILE)) if n.key == HEALTH)
    return laws, health


def reader(root, rev=None):
    def read(path):
        if rev is None:
            return open(os.path.join(root, path), encoding="utf-8-sig").read()
        return subprocess.run(["git", "-C", root, "show", f"{rev}:{path}"], capture_output=True, check=True
                              ).stdout.decode("utf-8-sig")
    return read


def cmd_measure(args):
    from ..econ_bench.save import db_entries, field, fnum, read_text, top_section
    laws, health = bonuses(reader(args.root, args.save_rev))
    placed = {(r.state, r.owner, r.building) for bf in P.parse_all(args.root) for r in bf.rows}
    text = read_text(args.measure)
    tag = {i: field(b, "definition") for i, b in db_entries(top_section(text, "country_manager"))}
    law, level = {}, collections.Counter()
    for _, b in db_entries(top_section(text, "laws")):
        if field(b, "law") in laws and field(b, "active") == "yes":
            law[tag.get(field(b, "country"))] = field(b, "law")
    for _, b in db_entries(top_section(text, "institutions")):
        if field(b, "institution") == HEALTH:
            level[tag.get(field(b, "country"))] = int(fnum(b, "investment"))
    states = {i: (field(b, "region"), tag.get(field(b, "country")))
              for i, b in db_entries(top_section(text, "states"))}
    btype = {i: field(b, "building") for i, b in db_entries(top_section(text, "building_manager"))}
    people, force, other, filled = (collections.Counter() for _ in range(4))
    p0 = text.index("\npops={")
    for pop in re.split(r"\n\d+=\{\n", text[p0:text.index("\ncountry_manager={", p0)])[1:]:
        m = re.search(r"^\tlocation=(\d+)", pop, re.M)
        key = states.get(m.group(1)) if m else None
        if not key or not key[1]:
            continue
        n = int(fnum(pop, "workforce"))
        people[key] += n + int(fnum(pop, "dependents"))
        force[key] += n
        bld = btype.get(field(pop, "workplace"))
        if bld and "subsistence" not in bld:
            filled[key] += n
            other[key] += n * ((*key, bld) not in placed)
    rows = [[st, tg, people[st, tg], force[st, tg], law.get(tg, ""), level[tg], laws.get(law.get(tg), 0.0), health,
             other[st, tg], filled[st, tg]] for st, tg in sorted(people)]
    with open(args.table or TABLE, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Written by `python3 -m tools.start_history workforce --measure` from a save of 1 January 1946.\n")
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(COLS)
        w.writerows(rows)
    print(f"{len(rows)} states and owners, {sum(people.values()) / 1e6:.0f}M people, "
          f"{sum(force.values()) / sum(people.values()):.1%} in the workforce")
    return 0


def load(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))
    for r in rows:
        for c in COLS:
            if c not in ("state", "tag", "law"):
                r[c] = float(r[c])
    return rows


def new_workforce(r, laws, health):
    change = laws.get(r["law"], 0.0) - r["law_bonus"] + r["health"] * (health - r["health_bonus"])
    return max(0.0, r["workforce"] + change * r["people"])


def least(row):
    """Levels a block keeps: a start company's own levels (its founding floor), and one for every other owner."""
    company = sum(o["levels"] for o in row.ownership if o["kind"] == "company")
    return max(1, company + sum(o["kind"] != "company" for o in row.ownership)) if company else 1


def cut(blocks, want):
    """Levels off each (base, least, jobs a level) so that about `want` jobs go: the same share of every block, down
    to its least, then whole levels by largest remainder."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        f = (lo + hi) / 2
        lo, hi = (f, hi) if sum(min(b * f, b - m) * j for b, m, j in blocks) < want else (lo, f)
    exact = [min(b * hi, b - m) for b, m, _ in blocks]
    off = [int(x) for x in exact]
    left = want - sum(o * j for o, (_, _, j) in zip(off, blocks))
    for i in sorted(range(len(blocks)), key=lambda i: off[i] - exact[i]):
        b, m, j = blocks[i]
        if left >= j / 2 and off[i] < b - m and exact[i] > off[i]:
            off[i] += 1
            left -= j
    return off


def cmd_workforce(args):
    if args.measure:
        return cmd_measure(args)
    laws, health = bonuses(reader(args.root))
    files = P.parse_all(args.root)
    rec, locks, blame = RF.Recipes(args.root), L.load_locks(), L.Blame(args.root)
    at = collections.defaultdict(list)
    for bf in files:
        for r in bf.rows:
            if r.building and r.levels:
                at[r.state, r.owner].append((bf, r))
    changes = collections.defaultdict(dict)
    by_tag = collections.defaultdict(lambda: [0.0] * 6)
    goods0, goods1 = collections.Counter(), collections.Counter()
    tight = []
    for t in load(args.table or TABLE):
        room = (1 - args.slack) * new_workforce(t, laws, health)
        fixed, blocks = 0.0, []
        for bf, r in at[t["state"], t["tag"]]:
            note = NOTE.search(r.tagged or "")
            base = int(note.group(2)) if note else r.levels
            if note and r.levels != base - int(note.group(1)):
                raise SystemExit(f"{bf.name}:{r.line}: {r.levels} levels, but its note says {note.group(0)[2:]}")
            jobs = rec.jobs(r.building, r.pms)
            info, chain = rec.info.get(r.building) or {}, rec.chain(r.building)
            movable = (r.canonical and jobs > 0 and chain and chain[-1] in MOVABLE and not info.get("government")
                       and not info.get("subsistence") and RF.OWNER_GROUP not in chain
                       and not r.building.startswith(RF.COMPANY_PREFIX) and r.building not in RF.NEVER
                       and not rec.touches_deposits(r.building) and not S._locked(bf, r, blame, locks))
            if movable:
                blocks.append((bf, r, base, jobs, note))
            else:
                fixed += base * jobs
        moving = sum(b * j for _, _, b, j, _ in blocks)
        other = t["other_jobs"]
        factor = min(1.0, max(0.0, (room - fixed) / (moving + other))) if moving + other and not args.undo else 1.0
        off = cut([(b, min(b, least(r)), j) for _, r, b, j, _ in blocks], moving * (1 - factor)) if factor < 1 else [0] * len(blocks)
        after = 0.0
        jobs0 = fixed + moving + other
        staffed = min(1.0, t["filled"] / jobs0) if jobs0 else 1.0
        for (bf, r, base, jobs, note), n in zip(blocks, off):
            after += (base - n) * jobs
            outs = rec.recipe(r.building, r.pms)[1]
            for g, v in outs.items():
                goods0[g] += v * base * staffed
                goods1[g] += v * (base - n) * max(staffed, 1.0 if n else 0.0)
            if r.levels == base - n:
                continue
            spec = NOTE.sub("", (r.tagged or "").strip())
            spec = re.sub(r"^# start_history \w+ ?", "", spec) or "start jobs"
            if n:
                spec += f"; workforce -{n} from {base}"
            changes[bf.name][r.id] = (RF.scale_keep_companies(r, base - n), r.owner, spec)
        jobs1 = fixed + after + other * factor
        for i, v in enumerate((t["people"], t["workforce"], room / (1 - args.slack), jobs0, t["filled"], jobs1)):
            by_tag[t["tag"]][i] += v
        if jobs1 > room / (1 - args.slack) * 1.005 and jobs1 - room > 2000:
            tight.append((jobs1 - room / (1 - args.slack), t["tag"], t["state"]))
    out = [f"# Start jobs against the workforce (slack {args.slack:.0%})", "",
           "| Country | People, M | Workforce before | now | Jobs before, k | filled, k | jobs now, k | now against filled |", "|---|---|---|---|---|---|---|---|"]
    total = [sum(v[i] for v in by_tag.values()) for i in range(6)]
    for tg, v in [("World", total)] + sorted((x for x in by_tag.items() if x[1][3] - x[1][5] > 5000),
                                             key=lambda x: x[1][5] - x[1][3]):
        out.append(f"| {tg} | {v[0] / 1e6:.1f} | {v[1] / v[0]:.1%} | {v[2] / v[0]:.1%} | {v[3] / 1e3:,.0f} | "
                   f"{v[4] / 1e3:,.0f} | {v[5] / 1e3:,.0f} | {v[5] / v[4] - 1:+.1%} |")
    out += ["", "Real output of the movable blocks (vacancies before counted), world, change over 1%:", ""]
    out += [f"- {g}: {goods1[g] / goods0[g] - 1:+.1%}" for g in sorted(goods0, key=lambda g: goods1[g] / goods0[g])
            if abs(goods1[g] / goods0[g] - 1) > 0.01]
    out += ["", "Still more jobs than workers (locked or fixed buildings):", ""]
    out += [f"- {tg} {st}: {x / 1e3:.0f}k" for x, tg, st in sorted(tight, reverse=True)] or ["- none"]
    text = "\n".join(out)
    if args.report:
        open(args.report, "w", encoding="utf-8", newline="\n").write(text + "\n")
    print(text)
    n = 0
    for bf in files:
        if changes[bf.name]:
            n += len(changes[bf.name])
            data = E.emit_file(bf, changes[bf.name])
            data = re.sub(rb"[ \t]*# start_history \w+ start jobs\r?\n", b"", data)    # a note taken off a plain block
            if args.write:
                open(bf.path, "wb").write(data)
    print(f"\n{n} blocks changed{'' if args.write else ' (dry run)'}")
    return 0
