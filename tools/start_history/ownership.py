"""1946 ownership: split every industry's levels between the state, private owners and the workers.

  python3 -m tools.start_history ownership [--only industry|land] [--save SAVE] [--report OUT.tsv] [--write]

ownership_1946.tsv gives the state's and the workers' share per country and sector; SECTORS says which buildings a
sector holds; a sector without a row takes DEFAULT_STATE. No building gains or loses a level: only `add_ownership`
changes. For each country and building the shares are turned into whole levels, then spread over the country's blocks
in proportion to their size (largest remainder).

- State: `country = { }`. Private: the block's own private owners, scaled; a block that had none gets a financial
  district (a manor house on the land) in the same state. Workers: `building = { type = <the building itself> }`,
  which is what the game's own window calls worker-owned.
- Start companies keep their levels (companies.py). A firm of category `bureaucrat_owned` (National Coal Board,
  Renault, Pemex...) counts towards the state's share, every other firm towards the private one.
- Not touched: ROC and PRC, the Manchurian blocks held by RUS (locks.tsv, no commit), offices, universities, military
  buildings, construction, monuments, canals, trade centers (the start budgets rest on their customs revenue; the AI sells
  them within a few years) and skyscrapers.

Rerunnable, and safe after any slice that resizes blocks: it reads the levels it finds. RUN IT LAST, after `companies`.
After a merge conflict in common/history/buildings take the other side's blocks and run it again.

A state-owned level costs the engine's 1 bureaucracy (BUILDING_LEVEL_BUREAUCRACY_COST). With --save (a first-year debug
save) the report lists each country's change against its spare bureaucracy, and its change in weekly state dividends
at the save's profits.
"""
from __future__ import annotations

import collections
import copy
import glob
import os
import re

from . import emit as E
from . import locks as L
from . import parse as P

TABLE = os.path.join(os.path.dirname(__file__), "ownership_1946.tsv")

SECTORS = {
    "power": "combustion_plant hydroelectric_power_plant",
    "rail": "railway",
    "telecom": "telecommunications",
    "ports": "port",
    "airports": "airport",
    "coal": "coal_mine",
    "oil": "oil_rig natural_gas_well",
    "refining": "oil_refineries",
    "metals": "iron_mine copper_mine lead_mine gold_mine bauxite_mine ferroalloy_mine uranium_mine",
    "steel": "steelworks aluminum_refinery",
    "shipyards": "shipyard",
    "arms": "small_arms_manufactories munitions_plants tank_factory",
    "aircraft": "aircraft_manufactories",
    "vehicles": "automobile_manufactories",
    "chemicals": "chemical_plants explosives_industry sulfur_mine plastic_refineries synthetics_plant pharmaceutical_industry",
    "heavy": "motor_industry tool_manufactories glassworks cement_plants electronic_components_manufactories "
             "consumer_electronics_manufactories computer_manufactories",
    "light": "textile_manufactories furniture_manufactories paper_manufactories",
    "food": "food_industry beverage_industries",
    "forestry": "logging_camp",
    "fishing": "fishing_wharf",
    "banks": "banks",
    "media": "media_industry",
    "services": "service_sectors hotels",
    "farms": "wheat_farm rye_farm maize_farm rice_farm millet_farm livestock_ranch vineyard",
    "plantations": "sugar_plantation tobacco_plantation cotton_plantation coffee_plantation banana_plantation tea_plantation",
}
SECTOR_OF = {"building_" + b: s for s, bs in SECTORS.items() for b in bs.split()}
DEFAULT_STATE = {"rail": 100, "telecom": 100, "ports": 100, "airports": 100}
LAND = {"farms", "plantations"}
SKIP_TAGS = {"ROC", "PRC"}
# The land of the Soviet Union stays as it was: the state set the plan and took the surplus of the collective farms.
SKIP = {("RUS", "farms"), ("RUS", "plantations")}


def load_table(path=TABLE):
    out, head = {}, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            cols = line.rstrip("\n").split("\t")
            if head is None:
                head = cols
                continue
            r = dict(zip(head, cols))
            k = (r["tag"], r["sector"])
            s, w = int(r["state"]), int(r["worker"])
            if k in out or r["sector"] not in SECTORS or not 0 <= s + w <= 100 or min(s, w) < 0:
                raise ValueError(f"{path}: bad or repeated row {k}")
            out[k] = (s, w)
    return out


def state_firms(root="."):
    """Company types of category bureaucrat_owned."""
    out = set()
    for p in glob.glob(os.path.join(root, "common", "company_types", "*.txt")):
        cur = None
        for line in open(p, encoding="utf-8-sig"):
            m = re.match(r"(company_\w+)\s*=\s*\{", line)
            if m:
                cur = m.group(1)
            if cur and re.match(r"\s*category\s*=\s*bureaucrat_owned", line):
                out.add(cur)
    return out


def spread(total: int, room: list) -> list:
    """`total` whole levels over blocks in proportion to `room`, never above it (largest remainder)."""
    cap = sum(room)
    total = min(total, cap)
    if not total:
        return [0] * len(room)
    raw = [total * r / cap for r in room]
    out = [int(x) for x in raw]
    for i in sorted(range(len(room)), key=lambda i: (-(raw[i] - out[i]), -room[i], i))[:total - sum(out)]:
        out[i] += 1
    return out


def _get(node, key):
    return next((c for c in node.value if c.key == key), None)


def _val(node, key):
    c = _get(node, key)
    return None if c is None else c.value.strip('"')


def _owner(kind, fields):
    return P.Node(kind, "=", [P.Node(k, "=", v, 0, 0, "scalar") for k, v in fields], 0, 0, "block")


def _fixed(row, firms):
    """Levels of the block's companies: (state firms, other firms)."""
    s = p = 0
    for c in _get(row.node, "add_ownership").value:
        if c.key == "company":
            n = int(_val(c, "levels"))
            if _val(c, "type") in firms:
                s += n
            else:
                p += n
    return s, p


def _rewrite(row, state: int, worker: int, land: bool):
    """The block with `state` levels to its country, `worker` to its workers, the rest private; companies kept."""
    nd = copy.deepcopy(row.node)
    own = _get(nd, "add_ownership")
    firms = [c for c in own.value if c.key == "company"]
    priv = [c for c in own.value if c.key == "building" and _val(c, "type") != row.building]
    free = row.levels - sum(int(_val(c, "levels")) for c in firms)
    left = free - state - worker
    entries = []
    if state:
        entries.append(_owner("country", [("country", f'"c:{row.owner}"'), ("levels", str(state))]))
    if left:
        if priv:
            for c, n in zip(priv, spread_any(left, [int(_val(c, "levels")) for c in priv])):
                if n:
                    _get(c, "levels").value = str(n)
                    entries.append(c)
        else:
            kind = "building_manor_house" if land else "building_financial_district"
            entries.append(_owner("building", [("type", f'"{kind}"'), ("country", f'"c:{row.owner}"'), ("levels", str(left)),
                                               ("region", f'"{row.state}"')]))
    if worker:
        entries.append(_owner("building", [("type", f'"{row.building}"'), ("country", f'"c:{row.owner}"'), ("levels", str(worker)),
                                           ("region", f'"{row.state}"')]))
    own.value = entries + firms
    return nd


def spread_any(total: int, weight: list) -> list:
    """Largest-remainder split of `total` by weight, without a ceiling."""
    cap = sum(weight)
    raw = [total * w / cap for w in weight]
    out = [int(x) for x in raw]
    for i in sorted(range(len(weight)), key=lambda i: (-(raw[i] - out[i]), i))[:total - sum(out)]:
        out[i] += 1
    return out


def _now(row, firms):
    s, _ = _fixed(row, firms)
    w = 0
    for o in row.ownership:
        t = str(o["fields"].get("type", "")).strip('"')
        if o["kind"] == "country":
            s += o["levels"]
        elif t == row.building:
            w += o["levels"]
    return s, w


def _spec(row, note):
    prior = (row.tagged or "").strip()
    if prior.startswith(P.TAG_COMMENT):
        prior = prior[len(P.TAG_COMMENT):].strip()
        if prior.startswith(row.owner + " "):
            prior = prior[len(row.owner) + 1:]
        segs = [x for x in prior.split("; ") if x and not x.startswith("ownership: ")]
        return "; ".join(segs + [note])
    return note


def plan(files, table, firms, locks, only=None):
    """{file name: {row.id: (node, tag, spec)}} and [(tag, sector, building, levels, state before, after, worker before, after)]."""
    groups, skipped = collections.defaultdict(list), []
    for bf in files:
        for r in bf.rows:
            sec = SECTOR_OF.get(r.building)
            if not sec or r.owner in SKIP_TAGS or (r.owner, sec) in SKIP or (only and (sec in LAND) != (only == "land")):
                continue
            if any(o["kind"] == "none" for o in r.ownership) or not r.canonical:
                skipped.append(r)
                continue
            if any(lk["commit"] == "*" and lk["mode"] == "lock" and lk["state"] != "*" and L._match(lk["tag"], r.owner)
                   and L._match(lk["state"], r.state) and L._match(lk["building"], r.building) for lk in locks):
                continue
            # a level held by another country's government stays there
            if any(o["kind"] == "country" and str(o["fields"].get("country")).strip('"') != f"c:{r.owner}" for o in r.ownership):
                skipped.append(r)
                continue
            groups[(r.owner, sec, r.building)].append((bf, r))
    changes, out = collections.defaultdict(dict), []
    for (tag, sec, bld), rows in sorted(groups.items()):
        ps, pw = table.get((tag, sec), (DEFAULT_STATE.get(sec, 0), 0))
        fixed = [_fixed(r, firms) for _, r in rows]
        free = [r.levels - sum(f) for (_, r), f in zip(rows, fixed)]
        n = sum(r.levels for _, r in rows)
        want_s = max(0, int(n * ps / 100 + 0.5) - sum(f[0] for f in fixed))
        s = spread(want_s, free)
        w = spread(int(n * pw / 100 + 0.5), [a - b for a, b in zip(free, s)])
        before = [_now(r, firms) for _, r in rows]
        for (bf, r), a, b, f, old in zip(rows, s, w, fixed, before):
            if (a + f[0], b) == old:
                continue
            changes[bf.name][r.id] = (_rewrite(r, a, b, sec in LAND), tag,
                                      _spec(r, f"ownership: state {a + f[0]}, workers {b} of {r.levels}"))
        out.append((tag, sec, bld, n, sum(b[0] for b in before), sum(s) + sum(f[0] for f in fixed), sum(b[1] for b in before), sum(w)))
    return changes, out, skipped


def _save_effects(path, rows):
    """{tag: (levels moved to the state, spare bureaucracy, weekly change in state dividends, weekly income)}."""
    from ..econ_bench import ownership as O, save as S
    text = S.read_text(path)
    own = O.owners(text)
    eco = S.extract(path)["countries"]
    out = {}
    for tag in sorted({r[0] for r in rows}):
        d = div = 0.0
        for t, _, b, n, s0, s1, _, _ in rows:
            if t != tag:
                continue
            d += s1 - s0
            x = own.get(tag, {}).get("sectors", {}).get(b)
            if x:
                lv = sum(x["levels"].values())
                div += (s1 - s0) * x["profit"] / lv if lv else 0
        c = eco.get(tag, {})
        out[tag] = (d, (c.get("bureaucracy_produced") or 0) - (c.get("bureaucracy_used") or 0), div, c.get("weekly_income") or 0)
    return out


def cmd_ownership(args) -> int:
    root = "."
    files = P.parse_all(root)
    changes, rows, skipped = plan(files, load_table(), state_firms(root), L.load_locks(), args.only)
    for r in skipped:
        print(f"  not touched: {r.owner} {r.state} {r.building} ({r.file}:{r.line})")
    print(f"ownership: {sum(len(v) for v in changes.values())} blocks change owner")
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write("tag\tsector\tbuilding\tlevels\tstate_before\tstate_after\tworker_before\tworker_after\n")
            f.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    if args.save:
        for tag, (d, spare, div, inc) in sorted(_save_effects(args.save, rows).items(), key=lambda i: -abs(i[1][0])):
            if d:
                print(f"  {tag}: state levels {d:+.0f}, spare bureaucracy {spare:.0f}, state dividends {div:+.0f}/week on an income of {inc:.0f}")
    if args.write:
        for bf in files:
            if changes.get(bf.name):
                data = E.emit_file(bf, changes[bf.name])
                open(os.path.join(root, P.BUILDINGS_DIR, bf.name), "wb").write(data)
        print("written")
    return 0
