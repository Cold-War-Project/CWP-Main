"""Start jobs that fit the workforce (docs/agents/areas/workforce.md).

  python3 -m tools.start_history workforce --measure SAVE [--table TSV]
  python3 -m tools.start_history workforce [--table TSV] [--slack 0.03] [--undo] [--write] [--report OUT.md]

The share of people in the workforce comes from the rights-of-women law and the health institution. Where the 1946
buildings ask for more workers than a state has, they would stand part empty from the first day. This pass takes the
excess levels off.

1. --measure reads a save of 1 January 1946 and writes one row per state and owner: people, workforce, law, health
   levels, the bonuses that the save ran on (read from the mod files at --save-rev), the filled jobs in buildings that
   the history does not place (urban centers, owner buildings) or that stand above what its methods ask for (hospital
   staff in the offices, which script adds on the first day), the soldiers and such staff among them, all filled jobs
   outside subsistence, and the infrastructure to spare.
2. The pass predicts each state's workforce with the bonuses the tree has now: people x (workforce / people + the
   change in the law's and the institution's bonus). Peasants are the buffer, so only the other jobs count.
3. Where the jobs pass (1 - slack) x that workforce, the movable blocks of the state shrink: manufacturing, extraction,
   agriculture, plantations, fossil fuels and services. All ordinary blocks lose the same share. SPARED blocks lose a
   third of that share and never more than half: mines, oil and gas, military goods, explosives, medicines, and
   services that a state cannot buy elsewhere. They free few workers, and the rest of the country needs them. A block
   also keeps the levels of a start company, one for each other owner, and, if it is the country's largest of its
   type, the level that a generic company type asks for, and the five that the engine needs to found any company.
   Never moved: power plants, government, military, ports, railways, trade centers, construction, banks, company
   buildings, monuments, and blocks under an explicit lock (locks.tsv). As with the shares rule, the blame rule does
   not apply. Jobs that the history does not place shrink by the ordinary share, because the game sizes them to the
   rest; soldiers and added staff do not.
4. Where a country would lose more than KEEP_LOSS of its levels of a building type, levels go to its other states that
   have the same building, workers to spare, infrastructure and map capacity (at most GROW of the block). Otherwise the loss stays.
5. A changed block carries the note `workforce -n from b` or `workforce +n from b`. A rerun starts again
   from b, so the pass is idempotent and gives levels back when the bonuses rise. It refuses a block whose levels do not match.

Run it last: after balance, refill, funding and start-admin. Before one of them runs again, take this pass off with
--undo --write (refill refuses blocks whose levels do not match its own note), and put it back afterwards; levels can
then sit one apart between the owners of a shared block. It does not edit specs/ or overrides.tsv.
"""
from __future__ import annotations

import collections
import csv
import glob
import os
import re
import subprocess

from . import emit as E
from . import gamedata as GD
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
           "bg_urban_facilities", "bg_service"}
SPARED = {"bg_mining", "bg_fossil_fuels"}
SPARED_GOODS = {"explosives", "pharmaceuticals"}      # small industries that mines and hospitals need
SPARED_SHARE = 1 / 3      # of the ordinary blocks' cut
SPARED_CAP = 0.5
SOLDIERS = "bg_military"
FOUNDING = 5      # levels in one state that the engine needs to found a company
KEEP_LOSS = 0.10
GROW = 1.0
NOTE = re.compile(r"; workforce ([-+]\d+) from (\d+)")
COLS = ["state", "tag", "people", "workforce", "law", "health", "law_bonus", "health_bonus", "other_jobs", "soldiers",
        "filled", "infra_room"]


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
    rec = Recipes(args.root)
    placed = collections.defaultdict(lambda: [0, 0.0])    # levels and jobs by the history's methods
    for bf in P.parse_all(args.root):
        for r in bf.rows:
            if r.building:
                x = placed[r.state, r.owner, r.building]
                x[0] += r.levels or 0
                x[1] += (r.levels or 0) * rec.jobs(r.building, r.pms)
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
    infra = {}
    for i, b in db_entries(top_section(text, "states")):
        infra[states[i]] = round(fnum(b, "infrastructure") - fnum(b, "infrastructure_usage"), 1)
    btype, levels, manned, staff = {}, *(collections.Counter() for _ in range(3))
    for i, b in db_entries(top_section(text, "building_manager")):
        btype[i] = field(b, "building")
        key = (*(states.get(field(b, "state")) or (None, None)), btype[i])
        levels[key] += fnum(b, "levels")
        manned[key] += fnum(b, "staffing")
    people, force, other, soldiers, filled = (collections.Counter() for _ in range(5))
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
            if (*key, bld) not in placed:
                other[key] += n
                soldiers[key] += n * (SOLDIERS in rec.chain(bld))
            else:
                staff[(*key, bld)] += n
    for (st, tg, bld), n in staff.items():    # more jobs a level than the history's methods have
        lv, jobs = placed[st, tg, bld]
        full = manned[st, tg, bld]
        more = int(levels[st, tg, bld] * (n / full - jobs / lv)) if lv and full > 0.1 else 0
        if more > 0.02 * levels[st, tg, bld] * jobs / max(lv, 1):
            other[st, tg] += more
            soldiers[st, tg] += more
    rows = [[st, tg, people[st, tg], force[st, tg], law.get(tg, ""), level[tg], laws.get(law.get(tg), 0.0), health,
             other[st, tg], soldiers[st, tg], filled[st, tg], infra.get((st, tg), 0.0)] for st, tg in sorted(people)]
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
    return max(1, company + sum(o["kind"] != "company" for o in row.ownership))


class Recipes(RF.Recipes):
    def eff(self, building, pms):
        """The active methods, with the game's default where the history names none. refill's own version takes the
        group's first method, the labour-intensive one, which counts 5,000 workers too many in a logging camp."""
        out = []
        for g in self.blds.get(building, []):
            gp = self.groups.get(g, [])
            out += [p for p in pms if p in gp][:1] or ([GD.default_pm(gp)] if gp else [])
        return out


def company_levels(root):
    """{building: levels that a company type asks for in one state}."""
    out = collections.defaultdict(set)
    for p in glob.glob(os.path.join(root, "common/company_types/*.txt")):
        for b, n in re.findall(r"is_building_type = (\w+)\s+level >= (\d+)", open(p, encoding="utf-8-sig").read()):
            out[b].add(int(n))
    return out


def spared(rec, row, chain):
    if SPARED & set(chain):
        return True
    good = rec.main_good(row.building, row.pms)
    return bool(good) and (good in SPARED_GOODS or rec.local(good) or rec.military(good))


def cut(blocks, want):
    """Levels off each block so that about `want` jobs go. A block is (base, least, jobs a level,
    spared). Everything shrinks together, then whole levels go by largest remainder."""
    def off_at(f):
        return [min(b * (min(SPARED_CAP, f * SPARED_SHARE) if s else min(1.0, f)), b - m) for b, m, _, s in blocks]
    lo, hi = 0.0, SPARED_CAP / SPARED_SHARE
    for _ in range(40):
        f = (lo + hi) / 2
        lo, hi = (f, hi) if sum(x * b[2] for x, b in zip(off_at(f), blocks)) < want else (lo, f)
    exact = off_at(hi)
    off = [int(x) for x in exact]
    left = want - sum(o * b[2] for o, b in zip(off, blocks))
    for i in sorted(range(len(blocks)), key=lambda i: off[i] - exact[i]):
        b, m, j, _ = blocks[i]
        if left >= j / 2 and off[i] < b - m and exact[i] > off[i]:
            off[i] += 1
            left -= j
    return off


def infra_use(root):
    """{building group: infrastructure a level uses, its own or its parent's}."""
    own, parents = {}, RF.group_parents(root)
    for p in glob.glob(os.path.join(root, "common/building_groups/*.txt")):
        for n in P.parse_tree(open(p, encoding="utf-8-sig").read()):
            if n.kind == "block":
                own.update({n.key: float(c.value) for c in n.value if c.key == "infrastructure_usage_per_level"})

    def use(g):
        while g and g not in own:
            g = parents.get(g)
        return own.get(g, 0.0)
    return use


class Block:
    """A movable block: b levels before the pass, n after it, m at least."""

    def __init__(self, bf, row, b, jobs, m, spare):
        self.bf, self.row, self.b, self.n, self.jobs, self.m, self.spare = bf, row, b, b, jobs, m, spare


def move(states, rec, caps, files, use):
    """Give a country's hard-hit building types back levels in its states with spare workers. states: [dict]."""
    levels = {k.row.id: k.n for st in states for k in st["blocks"]}
    used = collections.Counter()
    for bf in files:
        for r in bf.rows:
            key = caps.key(r.state, r.owner, r.building)
            if key is not None:
                used[key] += levels.get(r.id, r.levels)
    kinds = collections.defaultdict(list)
    for st in states:
        for k in st["blocks"]:
            kinds[st["tag"], k.row.building].append((st, k))
    # the hardest-hit types first
    for (_, building), blocks in sorted(kinds.items(), key=lambda x: (sum(k.n for _, k in x[1])
                                                                      / sum(k.b for _, k in x[1]), x[0])):
        before = sum(k.b for _, k in blocks)
        short = int(before * (1 - KEEP_LOSS)) - sum(k.n for _, k in blocks)
        infra = use((rec.info.get(building) or {}).get("group"))
        while short > 0:
            best = None
            for st, k in blocks:
                key = caps.key(k.row.state, k.row.owner, building)
                if (k.n < k.b or k.n + 1 > k.b * (1 + GROW) or st["spare"] < k.jobs or infra > max(0.0, st["infra_room"])
                        or (key is not None and used[key] >= caps.cap(key))):
                    continue
                if best is None or st["spare"] > best[0]["spare"]:
                    best = (st, k, key)
            if best is None:
                break
            st, k, key = best
            k.n += 1
            st["spare"] -= k.jobs
            st["infra_room"] -= infra
            used[key] += 1
            short -= 1


def cmd_workforce(args):
    if args.measure:
        return cmd_measure(args)
    laws, health = bonuses(reader(args.root))
    files = P.parse_all(args.root)
    rec, locks, blame = Recipes(args.root), L.load_locks(), L.Blame(args.root)
    at, base, largest = collections.defaultdict(list), {}, {}
    for bf in files:
        for r in bf.rows:
            if not r.building or not r.levels:
                continue
            at[r.state, r.owner].append((bf, r))
            note = NOTE.search(r.tagged or "")
            b = base[r.id] = int(note.group(2)) if note else r.levels
            if note and r.levels != b + int(note.group(1)):
                raise SystemExit(f"{bf.name}:{r.line}: {r.levels} levels, but its note says {note.group(0)[2:]}")
            if b > largest.get((r.owner, r.building), (0,))[0]:
                largest[r.owner, r.building] = (b, r.id)
    asks, changes = company_levels(args.root), collections.defaultdict(dict)

    def put(bf, r, n):
        if r.levels == n:
            return
        spec = NOTE.sub("", (r.tagged or "").strip())
        spec = re.sub(r"^# start_history \w+ ?", "", spec) or "start jobs"
        if n != base[r.id]:
            spec += f"; workforce {n - base[r.id]:+d} from {base[r.id]}"
        changes[bf.name][r.id] = (RF.scale_keep_companies(r, n), r.owner, spec)

    states = []
    for t in load(args.table or TABLE):
        work = new_workforce(t, laws, health)
        room = (1 - args.slack) * work
        fixed, blocks = t["soldiers"], []
        for bf, r in at[t["state"], t["tag"]]:
            b, jobs = base[r.id], rec.jobs(r.building, r.pms)
            info, chain = rec.info.get(r.building) or {}, rec.chain(r.building)
            if (r.canonical and jobs > 0 and chain and chain[-1] in MOVABLE and not info.get("government")
                    and not info.get("subsistence") and RF.OWNER_GROUP not in chain
                    and not r.building.startswith(RF.COMPANY_PREFIX) and r.building not in RF.NEVER
                    and not rec.touches_deposits(r.building) and not S._locked(bf, r, blame, locks)):
                keep = least(r)
                if largest[r.owner, r.building][1] == r.id:
                    keep = max([keep, min(b, FOUNDING)] + [n for n in asks[r.building] if n <= b])
                spare = spared(rec, r, chain)
                if spare:
                    keep = max(keep, b - int(b * SPARED_CAP))
                blocks.append(Block(bf, r, b, jobs, min(b, keep), spare))
            else:
                fixed += b * jobs
                put(bf, r, b)    # an older rule may have changed it
        other = t["other_jobs"] - t["soldiers"]
        jobs0 = fixed + other + sum(k.b * k.jobs for k in blocks)
        if jobs0 > room and not args.undo:
            # the unplaced jobs count as one more ordinary block, in units of one job
            off = cut([(k.b, k.m, k.jobs, k.spare) for k in blocks] + [(other, 0, 1.0, False)], jobs0 - room)
            other -= off.pop()
            for k, n in zip(blocks, off):
                k.n -= n
        states.append({**t, "work": work, "room": room, "blocks": blocks, "jobs0": jobs0, "still": fixed + other,
                       "spare": room - jobs0})
    if not args.undo:
        move(states, rec, GD.Caps(args.root), files, infra_use(args.root))

    by_tag = collections.defaultdict(lambda: [0.0] * 7)
    value = collections.defaultdict(lambda: [0.0, 0.0])
    goods0, goods1 = collections.Counter(), collections.Counter()
    tight = []
    for t in states:
        jobs0, work = t["jobs0"], t["work"]
        jobs1 = t["still"] + sum(k.n * k.jobs for k in t["blocks"])
        staffed = min(1.0, t["filled"] / jobs0) if jobs0 else 1.0
        filled = min(jobs1 * (1.0 if jobs0 > t["room"] else staffed), max(t["room"], 0.0))
        now = filled / jobs1 if jobs1 else 1.0
        for k in t["blocks"]:
            put(k.bf, k.row, k.n)
            ins, outs = rec.recipe(k.row.building, k.row.pms)
            for sign, goods in ((1, outs), (-1, ins)):
                for g, v in goods.items():
                    price = sign * rec.goods.get(g, {}).get("cost", 0.0)
                    value[t["tag"]][0] += v * k.b * staffed * price
                    value[t["tag"]][1] += v * k.n * now * price
            for g, v in outs.items():
                goods0[g] += v * k.b * staffed
                goods1[g] += v * k.n * now
        for i, v in enumerate((t["people"], t["workforce"], work, jobs0, t["filled"], jobs1, filled)):
            by_tag[t["tag"]][i] += v
        if jobs1 > work * 1.005 and jobs1 - work > 2000:
            tight.append((jobs1 - work, t["tag"], t["state"]))
    out = [f"# Start jobs against the workforce (slack {args.slack:.0%})", "",
           "| Country | People, M | Workforce before | now | Jobs before, k | filled, k | jobs now, k | filled now, k | "
           "filled, change | value added of the movable blocks |",
           "|---|---|---|---|---|---|---|---|---|"]
    total = [sum(v[i] for v in by_tag.values()) for i in range(7)]
    value["World"] = [sum(v[i] for v in value.values()) for i in (0, 1)]
    for tg, v in [("World", total)] + sorted((x for x in by_tag.items() if x[1][3] - x[1][5] > 5000),
                                             key=lambda x: x[1][5] - x[1][3]):
        out.append(f"| {tg} | {v[0] / 1e6:.1f} | {v[1] / v[0]:.1%} | {v[2] / v[0]:.1%} | {v[3] / 1e3:,.0f} | "
                   f"{v[4] / 1e3:,.0f} | {v[5] / 1e3:,.0f} | {v[6] / 1e3:,.0f} | {v[6] / v[4] - 1:+.1%} | "
                   f"{value[tg][1] / value[tg][0] - 1 if value[tg][0] else 0:+.1%} |")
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
