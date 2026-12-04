"""Start-capacity rule: every traded industrial good's 1946 world supply covers its demand (P1-9 / P1-10b,
econ audit 3 Dec 2026).

  python3 -m tools.start_history balance --save SAVE --save-rev REV [--clamp-rev REF] [--base REF] [--band 0.9,1.1]
         [--goods g1,g2] [--write] [--report OUT.md] [--json OUT.json]
  python3 -m tools.start_history balance --measure SAVE [--report OUT.md]     # read a save only

SAVE is a debug-mode save from early in a new 1946 game (plain text; the load checks' 1946.10.1 autosave, nine
months in, so prices already include the AI's first construction), made from commit REV. The rule:

1. Demand at base price, from the save. The producer price p of a good is building sales / output over the
   buildings that make only that good (econ_bench's proxy; review-2: this, not the world-hub price, is what
   producers earn). Vanilla's price rule (PRICE_RANGE 0.75, BUY_SELL_DIFF_AT_MAX_FACTOR 2, both unchanged in
   the mod) gives p = 1 + 0.75 (B - S) / min(B, S), so the save's demand/supply ratio at base is
   r = 1 + (p - 1) / 0.75 for p >= 1 and 1 / (1 + (1 - p) / 0.75) below. Total demand D = max(r x output,
   building orders): where inputs are short, the buildings' orders exceed what the averaged producer price
   implies, and the flows (as in the audit's "steel 0.67") are the better reading. The part that is not building
   input (pops, government, exports) is P = D - building input. A good whose building input is under half of D is
   a pop-needs good and only measured.
2. What the history in the tree changes since REV, by the static model: supply and building demand of every
   good from every create_building block x its production methods' recipes (full staffing, no throughput).
   New output = save output x static supply (tree) / static supply (REV); new building demand likewise from
   building input, so PM changes (construction tools, arc furnaces, gas) carry into demand.
3. Rule: a good whose new supply/demand falls outside the band gets ONE world factor that moves it to the
   nearest edge of the band (the smallest change that meets the rule; clamped so the good's supply stays within 0.5-2x of --clamp-rev's: a fixed
   reference such as the CWP2 commit before shares and balance, so a rerun on a newer save cannot re-open the range; a
   good with no supply there, like gas before the shares rule, is clamped against --base) on the levels of every block whose main output (by base value) is that good. Inputs of
   the rescaled producers feed back (steel takes iron and coal), so the factors are solved together by
   fixed-point iteration. Levels move per country by largest remainder; capped resource buildings stop at
   the map cap; explicit locks (locks.tsv) apply.

Goods in scope: the industrial category plus wood (construction input), traded (not local), with a producer
price in the save, excluding goods that have no 1946 consumer by design (P1-8: computers, semiconductors,
uranium, rare earths, lithium), fixed-price goods and untraded goods (`tradeable = no`: deposits, sized per market by
`funding`). Staple, luxury and military goods are measured and
reported only: their imbalance is a pop-needs / recipe question (P1-1, P1-2, P1-12), not start capacity.
"""
from __future__ import annotations

import collections
import json
import math
import os
import re

from . import parse as P
from . import emit as E
from . import locks as L
from . import gamedata as GD
from .shares import _locked, _largest_remainder

PRICE_RANGE = 0.75
NO_CONSUMER = {"computers", "semiconductors", "uranium", "rare_earth_elements", "lithium"}
# a service sold to buildings, sized by the services rules (P1-3, P1-14), not a start-capacity good
SERVICES = {"professional_services"}
MIN_BUILDING_SHARE = 0.5
EXTRA = {"wood"}
CLAMP = (0.5, 2.0)


def goods_table(root):
    s = open(os.path.join(root, "common/goods/00_goods.txt"), encoding="utf-8-sig").read()
    out = []
    for m in re.finditer(r"^(\w+) = \{(.*?)^\}", s, re.M | re.S):
        b = m.group(2)
        out.append({"good": m.group(1), "cost": float(re.search(r"cost = ([\d.]+)", b).group(1)),
                    "category": (re.search(r"category = (\w+)", b) or [None, None])[1],
                    "local": bool(re.search(r"local = yes", b)), "fixed": "fixed_price" in b,
                    "tradeable": not re.search(r"tradeable\s*=\s*no", b)})
    return out


def in_scope(g):
    # an untraded good (deposits: bank funding, sized per market by funding.py) has no world balance to set
    return ((g["category"] == "industrial" or g["good"] in EXTRA) and not g["local"] and not g["fixed"]
            and g.get("tradeable", True) and g["good"] not in NO_CONSUMER and g["good"] not in SERVICES)


# ---------------------------------------------------------------- save

def read_save(path, goods):
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum, sub_block
    text = read_text(path)
    G = [g["good"] for g in goods]
    cost = {g["good"]: g["cost"] for g in goods}
    out, inp = collections.Counter(), collections.Counter()
    sales, sq = collections.Counter(), collections.Counter()
    inb = collections.defaultdict(collections.Counter)
    date = None
    m = re.search(r"^\s*game_date=([\d.]+)", text[:5000], re.M)
    if m:
        date = m.group(1)
    for _, b in db_entries(top_section(text, "building_manager")):
        bt = field(b, "building")
        if not bt:
            continue
        outs = [(G[int(g)], float(v)) for g, v in re.findall(r"(\d+)=\{\s*value=([\d.eE+-]+)", sub_block(b, "output_goods"))]
        for g, v in re.findall(r"(\d+)=\{\s*value=([\d.eE+-]+)", sub_block(b, "input_goods")):
            inp[G[int(g)]] += float(v)
            inb[G[int(g)]][bt] += float(v)
        for g, v in outs:
            out[g] += v
        s = fnum(b, "goods_sales")
        pos = [(g, v) for g, v in outs if v > 0]
        if len(pos) == 1 and s > 0:
            sales[pos[0][0]] += s
            sq[pos[0][0]] += pos[0][1]
    price = {g: sales[g] / sq[g] / cost[g] for g in sq if sq[g] > 0}
    market = {}
    for _, b in db_entries(top_section(text, "country_manager")):
        tag, mk = field(b, "definition"), field(b, "market")
        if tag and mk is not None:
            market[tag] = mk
    return {"date": date, "out": dict(out), "inp": dict(inp), "price": price, "single_qty": dict(sq),
            "inp_by": {g: dict(c) for g, c in inb.items()}, "market": market}


def implied_ratio(p):
    """Demand/supply at base price implied by a producer price (vanilla's linear price rule)."""
    if p >= 1:
        return 1 + (p - 1) / PRICE_RANGE
    return 1 / (1 + (1 - p) / PRICE_RANGE)


# ---------------------------------------------------------------- static model

class Model:
    def __init__(self, root, files):
        self.pms, self.groups, self.blds = GD.production_methods(root)
        self.files = files
        self.cost = {g["good"]: g["cost"] for g in goods_table(root)}

    def eff(self, row_building, pms):
        out = []
        for g in self.blds.get(row_building, []):
            gp = self.groups.get(g, [])
            sel = [p for p in pms if p in gp]
            out += sel[:1] or gp[:1]
        return out

    def recipe(self, building, pms):
        ins, outs = collections.Counter(), collections.Counter()
        for p in self.eff(building, pms):
            d = self.pms.get(p)
            if d:
                ins.update(d["inputs"])
                outs.update(d["outputs"])
        return ins, outs

    def main_good(self, building, pms):
        _, outs = self.recipe(building, pms)
        if not outs:
            return None
        return max(outs, key=lambda g: outs[g] * self.cost.get(g, 0))

    def flows(self, levels=None):
        """(supply, demand) Counters; levels: optional {row.id: levels} overriding history levels."""
        S, D = collections.Counter(), collections.Counter()
        for bf in self.files:
            for r in bf.rows:
                lv = levels.get(r.id, r.levels) if levels else r.levels
                if lv <= 0 or not r.building:
                    continue
                ins, outs = self.recipe(r.building, r.pms)
                for g, a in ins.items():
                    D[g] += a * lv
                for g, a in outs.items():
                    S[g] += a * lv
        return S, D


def clamp_level_units(root, rev, files):
    """{row.id: levels} of --clamp-rev's history in the tree's level units, or None. The clamp model reads REV's
    history with the tree's recipes, which is right for a unit change paired on both sides (crude x2.5 with its
    demand) but not for one paired with the history: labour density (tools/labour_density/factors.tsv, generated)
    multiplies a building's goods a level by f and divides its 1946 levels by f, so a REV before that rule is
    counted at levels / f (output-equivalent), not as a supply move of x f."""
    rel = os.path.join("tools", "labour_density", "factors.tsv")
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        return None
    import subprocess
    if subprocess.run(["git", "-C", root, "cat-file", "-e", f"{rev}:{rel}"], capture_output=True).returncode == 0:
        return None   # REV already carries the rule
    f = {}
    head = None
    for ln in open(path, encoding="utf-8"):
        if not ln.strip() or ln.startswith("#"):
            continue
        cols = ln.rstrip("\n").split("\t")
        if head is None:
            head = cols
            continue
        r = dict(zip(head, cols))
        f[r["building"]] = float(r["f"])
    return {r.id: r.levels / f[r.building] for bf in files for r in bf.rows if r.building in f}


# ---------------------------------------------------------------- rule

def solve(save, m0, m1, scope, band, root, base, log, mc=None):
    """Factors per good and new levels per row id (tree model m1)."""
    S0, D0 = m0.flows()
    locks = L.load_locks()
    blame = L.Blame(root, base)
    prod = collections.defaultdict(list)       # good -> [(bf, row)]
    for bf in m1.files:
        for r in bf.rows:
            if not r.building or r.levels <= 0 or not r.owner:
                continue
            g = m1.main_good(r.building, r.pms)
            if g in scope:
                prod[g].append((bf, r))
    # P: non-building demand from the save, constant through the iteration
    pop = {}
    for g in sorted(scope):
        q = save["out"].get(g, 0)
        if g not in save["price"] or q <= 0:
            continue
        d = implied_ratio(save["price"][g]) * q
        i = save["inp"].get(g, 0)
        # building orders can exceed the price-implied total where inputs are short; then pops count as 0
        if i < MIN_BUILDING_SHARE * max(d, i):
            log.append(f"{g}: buildings take {i / max(d, i):.0%} of demand; a pop-needs good, measured only")
            continue
        pop[g] = max(0.0, d - i)
    factor = {g: 1.0 for g in pop}
    # supply already moved since the clamp reference (mc: --clamp-rev's history with the tree's recipes, in the tree's
    # level units (clamp_level_units); default the
    # save's commit): the clamp is on the total, so reruns cannot compound it
    S1_pre, _ = m1.flows()
    Sc, _ = (mc or m0).flows(getattr(mc, "unit_levels", None) if mc else None)
    moved_before = {g: (S1_pre[g] / Sc[g]) if Sc[g] else 1.0 for g in pop}
    levels = {}
    caps = GD.Caps(root)
    market = save.get("market", {})
    locked_cache = {}

    def is_locked(bf, r):
        if r.id not in locked_cache:
            locked_cache[r.id] = (not r.canonical) or _locked(bf, r, blame, locks)
        return locked_cache[r.id]

    # goods whose producers draw on a map capacity: rescaled even at factor 1 when a block is over its cap
    over0 = {k for k, _, _ in caps.violations(m1.files)}
    unplaced = {}
    moves = {}      # good -> {owner: levels moved in (+) or out (-) by the excess spread across borders}

    def apply():
        lv = {}
        used = caps.usage(m1.files)
        for g, rows in prod.items():
            f = factor.get(g, 1.0)
            free = [(bf, r) for bf, r in rows if not is_locked(bf, r)]
            capped = [(bf, r) for bf, r in free if caps.key(r.state, r.owner, r.building) is not None]
            if abs(f - 1) < 1e-9 and not any(caps.key(r.state, r.owner, r.building) in over0 for _, r in capped):
                continue
            # 1. the world factor per country, largest remainder (as before)
            want = {}
            want0 = {}
            by_tag = collections.defaultdict(list)
            for bf, r in free:
                by_tag[r.owner].append((bf, r))
            for tag, rs in by_tag.items():
                tot = sum(r.levels for _, r in rs)
                new = _largest_remainder([r.levels * f for _, r in rs], int(round(tot * f)))
                for (bf, r), n in zip(rs, new):
                    want[r.id] = max(1, n)
                    want0[r.id] = (r.owner, max(1, n))
            # 2. no block above its state's map capacity (the owner's share of a split region; arable land is
            #    shared with the state's farms): the excess is collected per market
            excess = collections.Counter()
            for bf, r in free:
                n = want[r.id]
                k = caps.key(r.state, r.owner, r.building)
                if k is not None:
                    room = caps.cap(k) - (used[k] - r.levels)
                    if n > room:
                        excess[market.get(r.owner, r.owner)] += n - max(0, room)
                        n = max(0, room)
                    used[k] += n - r.levels
                lv[r.id] = n
            # 3. the excess goes to the same good's other capped blocks with spare capacity, same market first,
            #    then the world, in proportion to their spare capacity
            def spread(cands, amount):
                spare = {}
                for _, r in cands:
                    k = caps.key(r.state, r.owner, r.building)
                    sp = caps.cap(k) - used[k]
                    if sp > 0 and lv[r.id] > 0:
                        spare[r.id] = (r, k, sp)
                tot = sum(sp for _, _, sp in spare.values())
                if tot <= 0 or amount <= 0:
                    return amount
                give = min(amount, tot)
                ids = list(spare)
                alloc = _largest_remainder([give * spare[i][2] / tot for i in ids], give)
                for i, a in zip(ids, alloc):
                    r, k, sp = spare[i]
                    a = min(a, caps.cap(k) - used[k])
                    lv[i] += a
                    used[k] += a
                    give -= a
                return amount - (min(amount, tot) - give)
            left = 0
            for mk, e in sorted(excess.items(), key=lambda kv: str(kv[0])):
                left += spread([(bf, r) for bf, r in capped if market.get(r.owner, r.owner) == mk], e)
            if left:
                left = spread(capped, left)
            unplaced[g] = left
            mv = collections.Counter()
            for i, (own, n) in want0.items():
                mv[own] += lv[i] - n
            moves[g] = {o: d for o, d in sorted(mv.items()) if d}
        return lv

    rows_out, first = {}, None
    for it in range(30):
        levels = apply()
        S1, D1 = m1.flows(levels)
        new = {}
        for g in pop:
            q0 = save["out"][g]
            qn = q0 * (S1[g] / S0[g]) if S0[g] > 0 else S1[g]
            i0 = save["inp"].get(g, 0)
            dn_b = i0 * (D1[g] / D0[g]) if D0[g] > 0 else D1[g] * (q0 / S0[g] if S0[g] else 1)
            dn = pop[g] + dn_b
            new[g] = (qn, dn, dn_b)
        moved = 0.0
        for g, (qn, dn, _) in new.items():
            ratio = qn / dn if dn > 0 else float("inf")
            cur = factor[g]
            if band[0] <= ratio <= band[1] and abs(cur - 1) < 1e-9:
                continue
            # to the nearest edge of the band, not to 1.0: the smallest move that meets the rule
            edge = band[1] if ratio > band[1] else band[0] if ratio < band[0] else ratio
            lo, hi = CLAMP[0] / moved_before.get(g, 1.0), CLAMP[1] / moved_before.get(g, 1.0)
            nf = min(hi, max(lo, cur * edge / ratio)) if qn > 0 else cur
            if abs(nf - 1) < 1e-9:
                continue
            if nf not in (lo, hi):
                moved = max(moved, abs(nf - cur) / cur)
            factor[g] = nf
        rows_out = new
        if first is None:
            first = dict(new)
        if moved < 0.005:
            break
    else:
        log.append("balance: iteration did not settle in 30 rounds")
    levels = apply()
    S1, D1 = m1.flows(levels)
    for g, n in sorted(unplaced.items()):
        if n:
            log.append(f"{g}: {n} levels found no spare map capacity in the world; its supply stays below the factor")
    for g, mv in sorted(moves.items()):
        if mv:
            log.append(f"{g}: levels moved by the map-capacity spread (owner: levels vs its own world factor): "
                       + ", ".join(f"{o} {d:+d}" for o, d in mv.items()))
    return factor, levels, rows_out, pop, prod, first


def cap_check(root, files=None, out=print):
    """Static check: no state's buildings above its map capacity (gamedata.Caps). A violation on a building type this
    rule rescales (the main producer of an in-scope good; arable land holding logging camps) is an error; others
    (farms and plantations in CWP2's history, outside this rule) are listed as warnings. Returns the error count."""
    files = files if files is not None else P.parse_all(root)
    caps = GD.Caps(root)
    m = Model(root, files)
    scope = {g["good"] for g in goods_table(root) if in_scope(g)}
    ruled, where = set(), collections.defaultdict(set)
    for bf in files:
        for r in bf.rows:
            if not r.building or r.levels <= 0:
                continue
            k = caps.key(r.state, r.owner, r.building)
            if k is not None:
                where[k].add(r.building)
            if m.main_good(r.building, r.pms) in scope:
                ruled.add(r.building)
    bad = 0
    viol = caps.violations(files)
    for k, n, c in viol:
        err = bool(where[k] & ruled)
        bad += err
        out(f"{'ERROR' if err else 'warning'}: {k[0]} ({k[1]}) {k[2]}: {n} levels, map capacity {c}"
            f" [{', '.join(sorted(where[k]))}]")
    n_keys = len(caps.usage(files))
    out(f"caps: {n_keys} capped state/owner/resource pairs checked, {len(viol)} over capacity, {bad} on buildings "
        f"this rule scales")
    return bad


def report(save, scope_goods, factor, rows_out, pop, prod, levels, goods, title, first=None, m1=None):
    out = [f"# {title}", "", f"Save: {save.get('date')}. Producer price = sales / output over single-output buildings, "
           "r = implied demand/supply at base (vanilla price rule). 'tree' = the save's supply/demand moved by the "
           "history and recipe changes since the save's commit, before this rule.", "",
           "| good | producer price | supply/demand (save) | supply/demand (tree) | factor | supply/demand after | levels before | levels after | jobs change |",
           "|---|---|---|---|---|---|---|---|---|"]
    for g in goods:
        gg = g["good"]
        if gg not in save["price"]:
            continue
        p = save["price"][gg]
        r = implied_ratio(p)
        if gg in rows_out:
            qn, dn, _ = rows_out[gg]
            rows = prod.get(gg, [])
            lb = sum(r_.levels for _, r_ in rows)
            la = sum(levels.get(r_.id, r_.levels) for _, r_ in rows)
            q1, d1, _ = first[gg] if first and gg in first else (qn, dn, 0)
            jobs = 0.0
            if m1 is not None:
                for _, r_ in rows:
                    dl = levels.get(r_.id, r_.levels) - r_.levels
                    if dl:
                        jobs += dl * sum(m1.pms[x]["jobs"] for x in m1.eff(r_.building, r_.pms) if x in m1.pms)
            q0, i0 = save["out"].get(gg, 0), save["inp"].get(gg, 0)
            out.append(f"| {gg} | {p:.2f} | {q0 / max(r * q0, i0):.2f} | {q1 / d1 if d1 else 0:.2f} | {factor.get(gg, 1):.2f} | "
                       f"{qn / dn if dn else 0:.2f} | {lb} | {la} | {jobs / 1000:+.0f}k |")
        else:
            out.append(f"| {gg} ({g['category']}, measured only) | {p:.2f} | {1 / r:.2f} | - | - | - | - | - | - |")
    return "\n".join(out) + "\n"


def cmd_balance(args):
    root = args.root
    goods = goods_table(root)
    if args.measure:
        save = read_save(args.measure, goods)
        lines = [f"# Producer prices, {args.measure}", "", f"date {save['date']}", "",
                 "| good | category | producer price | demand/supply at base (r) | supply/demand | building output | building input |",
                 "|---|---|---|---|---|---|---|"]
        for g in goods:
            p = save["price"].get(g["good"])
            if p is None:
                continue
            r = implied_ratio(p)
            lines.append(f"| {g['good']} | {g['category']}{' (in scope)' if in_scope(g) else ''} | {p:.2f} | {r:.2f} | {1 / r:.2f} | "
                         f"{save['out'].get(g['good'], 0):.0f} | {save['inp'].get(g['good'], 0):.0f} |")
        txt = "\n".join(lines) + "\n"
        if args.report:
            open(args.report, "w", encoding="utf-8").write(txt)
        if args.json:
            json.dump(save, open(args.json, "w"), indent=0)
        print(txt)
        return 0
    band = tuple(float(x) for x in args.band.split(","))
    scope = {g["good"] for g in goods if in_scope(g)}
    if args.goods:
        scope &= set(args.goods.split(","))
    save = read_save(args.save, goods)
    files0 = P.parse_all_at(root, args.save_rev)
    files1 = P.parse_all_at(root, args.base) if args.base else P.parse_all(root)
    m0, m1 = Model(root, files0), Model(root, files1)
    mc = Model(root, P.parse_all_at(root, args.clamp_rev)) if args.clamp_rev else None
    if mc:
        mc.unit_levels = clamp_level_units(root, args.clamp_rev, mc.files)
    if True:
        # the save's PM recipes (e.g. construction before tools): read them from the save's commit
        import io
        import subprocess
        import tarfile
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            data = subprocess.run(["git", "-C", root, "archive", args.save_rev, "common/production_methods",
                                   "common/production_method_groups", "common/buildings", "common/goods"],
                                  capture_output=True, check=True).stdout
            tarfile.open(fileobj=io.BytesIO(data)).extractall(td)
            m0 = Model(td, files0)
    log = []
    factor, levels, rows_out, pop, prod, first = solve(save, m0, m1, scope, band, root, args.base, log, mc)
    txt = report(save, scope, factor, rows_out, pop, prod, levels, goods,
                 "start_history balance: 1946 start capacity by one world factor per good", first, m1)
    txt += "\n" + "\n".join(f"- {x}" for x in log) + "\n"
    changes = collections.defaultdict(dict)
    n = 0
    for bf in files1:
        for r in bf.rows:
            if r.id in levels and levels[r.id] != r.levels:
                g = m1.main_good(r.building, r.pms)
                node = E.scale_ownership(r, levels[r.id]) if levels[r.id] > 0 else None
                prior = (r.tagged or "").strip()
                spec = (f"balance: 1946 {g} supply x{factor.get(g, 1.0):.2f} (world start capacity rule; "
                        "no state above its map capacity)")
                if prior.startswith(P.TAG_COMMENT):
                    prior = prior[len(P.TAG_COMMENT):].strip()
                    if prior.startswith(r.owner + " "):
                        prior = prior[len(r.owner) + 1:]
                    # a balance note already in --base's history stays: --base was balanced before (e.g. a
                    # regeneration of a later rule on balanced history), so this factor compounds on it
                    if prior:
                        spec = f"{prior}; {spec}"
                changes[bf.name][r.id] = (node, r.owner, spec)
                n += 1
    for bf in files1:
        # with --base, every file is regenerated from REF's history (files the rule leaves alone included)
        if bf.name in changes or args.base:
            data = E.emit_file(bf, changes.get(bf.name, {}), {})
            if args.write:
                open(bf.path, "wb").write(data)
    if args.report:
        open(args.report, "w", encoding="utf-8").write(txt)
    if args.json:
        json.dump({"factor": factor, "rows": rows_out, "pop": pop}, open(args.json, "w"), indent=1)
    print(txt)
    print(f"{n} blocks rescaled{'' if args.write else ' (dry run)'}")
    if args.write:
        return 1 if cap_check(root) else 0
    return 0
