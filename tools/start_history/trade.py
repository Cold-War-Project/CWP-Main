"""Trade capacity at the 1946 start (start audit round 2, issue 5): one rule that sizes every country's trade centres
from its trade need, and the vanilla transit-rights route for countries with no world-market hub.

  python3 -m tools.start_history trade --save SAVE [--base REF] [--write] [--report OUT.md] [--json OUT.json]

Why. Trade capacity is generated only by trade centre levels (`pm_trade_center`: +10 per staffed level, in the state
that holds them) and is used up at about one level per `traded_quantity` units of a good traded a week. In the CWP2
start 409 of 778 states have none and 247 are full, so a country with a world surplus to draw on still starves
(169 country-goods in the shortage sweep). A state also trades only through a world-market hub, which the engine puts
in a coastal state of its market area: 35 states in 11 landlocked countries have none, so their trade centres
(SWI 42 levels, AUS 26, ...) give zero capacity.

The rule (every country, no exceptions but locked rows):

  need   N = O + U
         O  trade the country already does: sum over its states and goods of |net trade| / traded_quantity, read
            from the save's per-state trade block (imports and exports of goods in the 1946.12 save). Capacity is
            full in most countries, so O is a floor: what the capacity let through.
         U  trade the capacity did not let through: for each input good a building of the country is short of
            (input_goods_shortage > 0.05), the units short (input demand x shortage) / traded_quantity, counted
            only where the world's buildings make at least as much of the good as they use (otherwise trade
            cannot help). Goods with no traded_quantity (electricity, services, transportation) are not traded.
  (One trade centre level carries about one volume unit: measured on the save, sum |net trade|/traded_quantity is 4280
  against 4408 levels while capacity use is ~10 per level. The levels L come from the save; the base history holds ~2%
  fewer, so a country can land a few levels off its target.)
  target T = max(L, ceil(1.1 x N)), L the country's trade centre levels in the save. 10% margin over the need so
         the capacity is not exactly the volume (the AI's own expansion rule needs `trade_capacity_delta <= 0`
         before it builds). Nothing is ever cut.
  place  the extra levels go to the country's states that have a world-market hub (all states for a country with
         none: the transit route below gives them one), in proportion to trade centre levels + 2 x port levels +
         0.1 per million people, limited so the state's trade centre jobs (500 a level) stay within 0.8% of its
         people (the 90th percentile of fully staffed trade centres in the save) and skipping states whose trade
         centres run under half staffed. An existing block grows (its owner share scaled); a state with none
         gets a new block on pm_trade_center + pm_regular_trading, owned by the country as the others are.
  hub    a country with no hub in the save gets transit rights from the coastal neighbour in
         tools/start_history/trade_transit.tsv, written to common/history/treaties/cwp_transit_rights.txt. Vanilla's
         `00_historical_treaties.txt` does this for Switzerland, Luxembourg and Montenegro with the same article
         ("Landlocked countries can get Transit Rights from other countries to secure access to the world market",
         concept_world_market); the mod's history/treaties path is replaced, so none of vanilla's applies.

Locked blocks (locks.tsv: tag, state or commit locks, e.g. the Chinese Civil War's ROC and PRC) are never changed; their
need is reported. The slices that sized trade centres (S2, S5-S8) cut them on a GDP model that gives them no value
added; their own probes showed capacity full at the cut sizes (docs/agents/areas/start-situation.md), so this rule
supersedes their sizes, apart from the explicit locks.

The command reads the buildings history at --base (the history before this rule) and writes every file it parsed, so
a rerun from the same base gives the same tree. It touches only `building_trade_center` rows and the treaties file.
"""
from __future__ import annotations

import collections
import copy
import csv
import glob
import json
import math
import os
import re
import statistics

from . import parse as P
from . import emit as E
from . import locks as L
from . import shares as SH

TC = "building_trade_center"
PORT = "building_port"
PMS = ["pm_trade_center", "pm_regular_trading"]
TAG = "trade:"
HEADROOM = 1.10
JOBS_PER_LEVEL = 500
JOBS_SHARE = 0.008
SCORE_POP = 0.1            # score per million people
UNDERSTAFFED = 0.5         # existing trade centres under this staffing do not get more
HERE = os.path.dirname(os.path.abspath(__file__))
TRANSIT = os.path.join(HERE, "trade_transit.tsv")
TREATIES = os.path.join("common", "history", "treaties", "cwp_transit_rights.txt")


def goods_tq(root):
    """{good: traded_quantity} for the tradeable goods of the mod."""
    out = {}
    for f in glob.glob(os.path.join(root, "common/goods/*.txt")):
        t = open(f, encoding="utf-8-sig").read()
        for m in re.finditer(r"^(\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
            q = re.search(r"\btraded_quantity\s*=\s*([\d.]+)", m.group(2))
            if q:
                out[m.group(1)] = float(q.group(1))
    return out


def goods_names(root):
    out = []
    for f in sorted(glob.glob(os.path.join(root, "common/goods/*.txt"))):
        t = open(f, encoding="utf-8-sig").read()
        out += [m.group(1) for m in re.finditer(r"^(\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S)]
    return out


def measure(root, save_path):
    """The save's trade picture: states {sid: {owner, region, hub, pop, cap, use, tc, port, staff}} and countries
    {tag: {L, O, U, U_goods, cap, income, expenses, per-level stats}}."""
    from tools.econ_bench.save import (read_text, top_section, db_entries, field, fnum, sub_block, extract)
    tq = goods_tq(root)
    names = goods_names(root)
    t = read_text(os.path.expanduser(save_path))
    tag = {cid: field(b, "definition").strip('"') for cid, b in db_entries(top_section(t, "country_manager"))
           if field(b, "definition")}
    S = {}
    for sid, b in db_entries(top_section(t, "states")):
        tr = b[b.find("\ttrade={"):]
        tr = tr[:tr.find("\n\t}")]
        vol = 0.0
        for g, v in re.findall(r"\n\t\t\t(\d+)=\{\s*value=(-?[\d.]+)", tr):
            q = tq.get(names[int(g)])
            if q:
                vol += abs(float(v)) / q
        ps = sub_block(b, "pop_statistics")
        S[sid] = dict(owner=tag.get(field(b, "country")), region=(field(b, "region") or "").strip('"'),
                      hub=field(b, "active_world_market_hub") is not None, vol=vol,
                      pop=sum(fnum(ps, k, 2) for k in ("population_lower_strata", "population_middle_strata",
                                                       "population_upper_strata")),
                      cap=fnum(b, "trade_capacity"), use=fnum(b, "trade_capacity_usage"), tc=0.0, port=0.0, staff=0.0)
    bl = []
    wout, win = collections.Counter(), collections.Counter()
    per = collections.Counter()
    for _, b in db_entries(top_section(t, "building_manager")):
        typ, st = field(b, "building"), field(b, "state", default="")
        if st not in S or not typ:
            continue
        lv = fnum(b, "levels")
        if typ == TC:
            S[st]["tc"] += lv
            S[st]["staff"] += min(fnum(b, "staffing"), lv)
            for k in ("trade_revenue", "salary_rate", "goods_cost", "tariffs", "tolls", "government_dividends",
                      "income_taxes"):
                per[(S[st]["owner"], k)] += fnum(b, k)
                per[("*", k)] += fnum(b, k)
            per[("*", "levels")] += lv
        elif typ == PORT:
            S[st]["port"] += lv
        sh = field(b, "input_goods_shortage")
        ins, outs = {}, {}
        for sec, d in (("input_goods", ins), ("output_goods", outs)):
            i = b.find(sec + "={")
            if i >= 0:
                j = b.find("\n\t}", i)
                for g, v in re.findall(r"\n\t\t\t(\d+)=\{\s*value=([\d.]+)", b[i:j]):
                    d[names[int(g)]] = float(v)
        for g, v in ins.items():
            win[g] += v
        for g, v in outs.items():
            wout[g] += v
        if sh is not None and float(sh) > 0.05 and S[st]["owner"]:
            bl.append((S[st]["owner"], ins, min(1.0, float(sh))))
    C = collections.defaultdict(lambda: dict(L=0.0, O=0.0, U=0.0, U_goods=collections.Counter(), cap=0.0, states=0,
                                             hubs=0, live=0.0))
    for s in S.values():
        c = C[s["owner"]]
        c["L"] += s["tc"]
        c["O"] += s["vol"]
        c["cap"] += s["cap"]
        c["states"] += 1
        c["hubs"] += s["hub"]
        c["live"] += s["staff"] if s["hub"] else 0.0
    for own, ins, sh in bl:
        for g, v in ins.items():
            if tq.get(g) and wout[g] >= win[g]:
                C[own]["U"] += v * sh / tq[g]
                C[own]["U_goods"][g] += v * sh / tq[g]
    ex = extract(os.path.expanduser(save_path))["countries"]
    for c in ex.values():
        if c["tag"].strip('"') in C:
            x = C[c["tag"].strip('"')]
            x["income"], x["expenses"], x["gdp"] = c["weekly_income"], c["weekly_expenses"], c["gdp"]
    lv = per[("*", "levels")] or 1.0
    stats = {k: per[("*", k)] / lv for k in ("trade_revenue", "salary_rate", "goods_cost", "tariffs", "tolls",
                                             "government_dividends", "income_taxes")}
    full = [s["cap"] / s["tc"] for s in S.values() if s["tc"] and s["staff"] >= 0.95 * s["tc"] and s["cap"] > 0]
    stats["cap_per_level"] = statistics.median(full) if full else 10.0
    return S, dict(C), stats


def load_transit(path=TRANSIT):
    rows = []
    for line in open(path, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            c = line.rstrip("\n").split("\t")
            rows.append(dict(zip(("tag", "grantor", "reason"), c)))
    return rows


def transit_file(rows):
    out = ["# Cold War Project: transit rights in force on 1 January 1946 (generated by `python3 -m tools.start_history",
           "# trade`, table tools/start_history/trade_transit.tsv; docs/agents/areas/start-situation.md). Vanilla's history",
           "# gives its landlocked countries (Switzerland, Luxembourg) transit rights from a coastal neighbour: a state",
           "# trades through a world-market hub, which sits in a coastal state of its market area, and a landlocked",
           "# country has none without this article. The mod replaces the treaties path, so vanilla's file is not read.",
           "", "TREATIES = {"]
    for r in rows:
        out += [f"\t# {r['tag']}: {r['reason']}",
                "\tcreate_treaty = {",
                f"\t\tfirst_country = c:{r['tag']}",
                f"\t\tsecond_country = c:{r['grantor']}",
                "\t\tis_draft = no",
                "\t\tentered_into_force_on = 1946.1.1",
                "\t\tbinding_period = { years = 45 }",
                "\t\tarticles_to_create = {",
                "\t\t\t{",
                "\t\t\t\tarticle = transit_rights",
                f"\t\t\t\tsource_country = c:{r['grantor']}",
                f"\t\t\t\ttarget_country = c:{r['tag']}",
                "\t\t\t}",
                "\t\t}",
                "\t}"]
    out.append("}")
    return "\n".join(out) + "\n"


def plan(S, C, stats, blocks, containers, locked_tag):
    """{tag: {state: add_levels}} and per-country notes. blocks: {(region, owner): existing unlocked row or None}."""
    res, notes = {}, {}
    for tg, c in sorted(C.items()):
        if not tg:
            continue
        need = c["O"] + c["U"]
        target = max(c["L"], math.ceil(HEADROOM * need - 1e-9))
        want = int(target - c["L"])
        nohub = c["hubs"] == 0
        notes[tg] = dict(L=c["L"], O=c["O"], U=c["U"], N=need, T=target, want=want, nohub=nohub, placed=0, why="")
        if want <= 0:
            continue
        cand = []
        for sid, s in S.items():
            if s["owner"] != tg or not (s["hub"] or nohub):
                continue
            key = (s["region"], tg)
            if key not in containers or locked_tag(key[0], tg):
                continue
            if s["tc"] and s["staff"] < UNDERSTAFFED * s["tc"]:
                continue
            room = int(JOBS_SHARE * s["pop"] / JOBS_PER_LEVEL - s["tc"])
            if room <= 0:
                continue
            cand.append([key[0], s["tc"] + 2 * s["port"] + SCORE_POP * s["pop"] / 1e6, room])
        add = collections.Counter()
        left = want
        while left > 0 and cand:
            tot = sum(x[1] for x in cand)
            shares = [left * x[1] / tot for x in cand]
            part = SH._largest_remainder(shares, left)
            moved = 0
            nxt = []
            for x, p in zip(cand, part):
                give = min(p, x[2])
                if give > 0:
                    add[x[0]] += give
                moved += give
                x[2] -= give
                if x[2] > 0:
                    nxt.append(x)
            if moved == 0:
                break
            left -= moved
            cand = nxt
        notes[tg]["placed"] = want - left
        if left:
            notes[tg]["why"] = "state labour limit" if S else ""
        if add:
            res[tg] = dict(add)
    return res, notes


def cmd_trade(args):
    root = args.root
    if not args.base:
        raise SystemExit("trade: --base REF is required (the history before this rule; a rerun must start from it)")
    S, C, stats = measure(root, args.save)
    files = P.parse_all_at(root, args.base)
    locks = L.load_locks()
    blame = L.Blame(root, args.base)
    tc_rows = collections.defaultdict(list)       # (state, owner) -> [(bf, row)] unlocked
    locked_rows = collections.Counter()
    containers = {}
    for bf in files:
        for i, c in enumerate(bf.containers):
            containers.setdefault((c.state, c.owner), (bf, i))
        for r in bf.rows:
            if r.building == TC and r.owner:
                if (not r.canonical) or SH._locked(bf, r, blame, locks):
                    locked_rows[(r.state, r.owner)] += r.levels
                else:
                    tc_rows[(r.state, r.owner)].append((bf, r))
    clocks = {k: not L.check_container(k[0], k[1], locks)[0] for k in containers}

    def locked_tag(state, owner):
        return clocks.get((state, owner), True) or ((state, owner) in locked_rows and not tc_rows.get((state, owner)))

    add, notes = plan(S, C, stats, {k: (v[0][1] if v else None) for k, v in tc_rows.items()}, containers, locked_tag)
    locked_tags = {tg for tg in C if tg and all(clocks.get(k, True) for k in containers if k[1] == tg)}
    for tg in locked_tags:
        if tg in notes:
            notes[tg]["why"] = "locked (every block of the tag)"
    changes = collections.defaultdict(dict)
    inserts = collections.defaultdict(lambda: collections.defaultdict(list))
    nchg = nnew = 0
    for tg, d in sorted(add.items()):
        for region, n in sorted(d.items()):
            spec = f"{TAG} +{n} levels (need {notes[tg]['N']:.0f}, target {notes[tg]['T']})"
            rows = tc_rows.get((region, tg), [])
            if rows:
                bf, r = rows[0]
                node = E.scale_ownership(r, r.levels + n)
                changes[bf.name][r.id] = (node, tg, spec)
                nchg += 1
            else:
                bf, ci = containers[(region, tg)]
                node = E.new_block(TC, [("country", {"country": f'"c:{tg}"', "levels": str(n)})], PMS)
                inserts[bf.name][ci].append((node, tg, spec))
                nnew += 1
    for bf in files:
        data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
        if args.write:
            open(bf.path, "wb").write(data)
    trows = load_transit(args.transit or TRANSIT)
    nohub_tags = sorted(tg for tg, c in C.items() if tg and c["hubs"] == 0)
    missing = [t for t in nohub_tags if t not in {r["tag"] for r in trows}]
    ttext = transit_file(trows)
    if args.write:
        os.makedirs(os.path.join(root, os.path.dirname(TREATIES)), exist_ok=True)
        open(os.path.join(root, TREATIES), "w", encoding="utf-8-sig", newline="\n").write(ttext)
    report = render(S, C, stats, add, notes, trows, nohub_tags, missing, nchg, nnew)
    if args.report:
        open(os.path.expanduser(args.report), "w", encoding="utf-8").write(report)
    if args.json:
        json.dump(dict(add=add, notes={k: {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items()}
                                      for k, v in notes.items()}, stats=stats),
                  open(os.path.expanduser(args.json), "w"), indent=1)
    print(report)
    print(f"{nchg} blocks changed, {nnew} new{'' if args.write else ' (dry run)'}")
    return 1 if missing else 0


def render(S, C, stats, add, notes, trows, nohub_tags, missing, nchg, nnew):
    out = ["# start_history trade: trade capacity from trade need", "",
           f"Per level (save averages): revenue {stats['trade_revenue']:.0f}, wages {stats['salary_rate']:.0f}, "
           f"inputs {stats['goods_cost']:.0f}, tariffs {stats['tariffs']:.0f}, tolls {stats['tolls']:.0f}, "
           f"government dividends {stats['government_dividends']:.0f}, income tax {stats['income_taxes']:.0f}; "
           f"capacity {stats['cap_per_level']:.1f} per staffed level.", "",
           "| tag | levels | need O | unmet U | target | added | placed in | note |", "|---|---|---|---|---|---|---|---|"]
    for tg, n in sorted(notes.items(), key=lambda kv: -kv[1]["want"]):
        if n["want"] <= 0:
            continue
        d = add.get(tg, {})
        out.append(f"| {tg} | {n['L']:.0f} | {n['O']:.0f} | {n['U']:.0f} | {n['T']} | +{n['placed']} of +{n['want']} | "
                   + ", ".join(f"{k.replace('STATE_', '')} {v}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])[:5])
                   + f" | {'no hub; ' if n['nohub'] else ''}{n['why']} |")
    out += ["", f"No-hub countries: {', '.join(nohub_tags)}. Transit table rows: {len(trows)}; "
                f"{'missing: ' + ', '.join(missing) if missing else 'every no-hub country has a row'}.", ""]
    return "\n".join(out)
