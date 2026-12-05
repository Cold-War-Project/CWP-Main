"""Command-economy start provision (long-term economy program, lever 4; docs/agents/areas/command-economy.md).

`law_command_economy` charges `building_level_bureaucracy_cost_add` (C, read from common/laws/00_economic_system.txt)
extra bureaucracy for every government-owned level. A country that starts under the law would open the game that much
deeper in bureaucracy deficit, and the deficit wastes taxes and government dividends (administrative_overburden) before
its AI can build offices. The rule, the same for every country:

    every country holding law_command_economy in a 1946 start save gets
    N = ceil(C x G / (B - 1 - C)) more government administration levels,

where G is its government-owned levels in that save and B the bureaucracy one level of the base administration PM
makes (`country_bureaucracy_add` of pm_filing_systems, read from common/production_methods/07_government.txt). The new
levels are government-owned too, so each pays the engine's 1 plus C; B - 1 - C is their net yield.

Affordability cap, in the spirit of the start's administration rule (486cb3771, ed40e3bd5: "start administration they
can pay for"): the new offices may cost at most the country's weekly budget surplus in the save (income less expenses),
at the save's cost per office (inputs and wages; the median over all countries where it has none). A country already
in deficit gets none; its AI builds offices as revenue allows (the administration AI weight under a command economy).

The base the levels are spread over is the current history's administration, not the save's: the save only supplies
G, the law holders and the budget. The tool warns when the save's administration differs from the history (a save of
another build): rerun it on a start save of the current build. The levels are spread over the
country's administration blocks in proportion to their size (largest remainder); a country without one gets a new
block in its largest region_state block. The lever's start cost is covered; the deficit CWP2 already has at the start
(administration still staffing up in 1946) is not touched.

Rerunnable: each touched block's tag comment records `command-admin +K`; a rerun first takes those K levels off again,
so the result depends only on the save and the current C and B. Rows locked in locks.tsv are left alone. Run after any
slice regeneration that rewrites administration blocks.

  python3 -m tools.start_history command-admin --save SAVE [--save-has-provision] [--write]

SAVE: a 1946 start save of the mod (first autosave, plain text or .zst). --save-has-provision: the save was made with
this provision already in the history, so its G includes the levels added here; they are subtracted.
"""
from __future__ import annotations

import collections
import math
import os
import re

from . import emit as E
from . import locks as L
from . import parse as P

ADMIN = "building_government_administration"
LAW_FILE = os.path.join("common", "laws", "00_economic_system.txt")
PM_FILE = os.path.join("common", "production_methods", "07_government.txt")
MARK = re.compile(r"\s*\|?\s*command-admin (?:\+(\d+)|removed)[^|\r\n]*")


def _block(text, key):
    m = re.search(r"^" + re.escape(key) + r"\s*=\s*\{", text, re.M)
    if not m:
        raise ValueError(f"{key} not found")
    i, d = m.end(), 1
    while d:
        d += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.start():i]


def _strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def lever_cost(root="."):
    t = _strip_comments(open(os.path.join(root, LAW_FILE), encoding="utf-8-sig").read())
    m = re.search(r"building_level_bureaucracy_cost_add\s*=\s*(-?[\d.]+)", _block(t, "law_command_economy"))
    return float(m.group(1)) if m else 0.0


def admin_yield(root="."):
    t = _strip_comments(open(os.path.join(root, PM_FILE), encoding="utf-8-sig").read())
    m = re.search(r"country_bureaucracy_add\s*=\s*([\d.]+)", _block(t, "pm_filing_systems"))
    return float(m.group(1))


def save_command_economies(path):
    """({tag: government-owned levels} for every country with law_command_economy active in the save,
    {tag: (weekly surplus, administration levels, administration weekly cost per level)},
    median administration cost per level over all countries)."""
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum, extract
    ex = extract(path)["countries"]
    t = read_text(path)
    tag = {cid: field(b, "definition") for cid, b in db_entries(top_section(t, "country_manager"))}
    ce = set()
    for _, b in db_entries(top_section(t, "laws")):
        if field(b, "law") == "law_command_economy" and re.search(r"\n\tactive=yes", b):
            ce.add(field(b, "country"))
    gov = collections.Counter()
    for _, b in db_entries(top_section(t, "building_ownership_manager")):
        m = re.search(r"identity=\{\s*country=(\d+)", b)
        if m and m.group(1) in ce:
            gov[m.group(1)] += fnum(b, "levels")
    out = {tag[c]: gov[c] for c in ce if tag.get(c)}

    def admin(e):
        a = (e.get("buildings") or {}).get(ADMIN) or {}
        lv, cost = a.get("levels") or 0.0, -(a.get("profit") or 0.0)
        return lv, (cost / lv if lv and cost > 0 else 0.0)

    per_all = sorted(p for p in (admin(e)[1] for e in ex.values()) if p > 0)
    median = per_all[len(per_all) // 2] if per_all else 0.0
    budget = {}
    for tg in out:
        e = ex.get(tg) or {}
        lv, per = admin(e)
        budget[tg] = ((e.get("weekly_income") or 0.0) - (e.get("weekly_expenses") or 0.0), lv, per or median)
    return out, budget, median


def _prev_added(row):
    m = MARK.search(row.tagged or "")
    return int(m.group(1)) if m and m.group(1) else 0


def _old_spec(row):
    """The row's existing tag comment text after `# start_history <TAG> `, without a previous command-admin mark."""
    if not row.tagged:
        return ""
    s = row.tagged.strip()[len(P.TAG_COMMENT):].strip()
    s = s.split(" ", 1)[1] if " " in s else ""
    return MARK.sub("", s).strip()


def _spread(sizes, n):
    s = sum(sizes)
    raw = [n * x / s for x in sizes]
    out = [int(r) for r in raw]
    for i in sorted(range(len(sizes)), key=lambda i: -(raw[i] - int(raw[i])))[:n - sum(out)]:
        out[i] += 1
    return out


def _set(changes, raws, bf, r, tg, base, k, mark):
    """Queue block r at base + k levels with tag comment (old spec | mark); a block at 0 levels is deleted.
    Skipped when the block already has those levels and that comment."""
    if k == 0 and _prev_added(r) == 0:
        return
    spec = _old_spec(r)
    text = (spec + " | " if spec else "") + mark if k else (spec or "command-admin removed")
    cur = (r.tagged or "").strip()[len(P.TAG_COMMENT):].strip().split(" ", 1)
    if r.levels == base + k and len(cur) == 2 and cur[1].strip() == text:
        return
    node = E.scale_ownership(r, base + k) if base + k > 0 else None
    if not k and not spec:
        # back to an untagged block (or none): drop the tag comment line too
        raws.setdefault(bf.name, []).append((r.span[0], r.span[1],
                                             "" if node is None else P.render_block(node, r.indent, bf.newline)))
        return
    changes[bf.name][r.id] = (node, tg, text)


def cmd_command_admin(args):
    root = args.root
    c, b = lever_cost(root), admin_yield(root)
    ce, budget, median = save_command_economies(args.save)
    files = P.parse_all(root)
    blame = L.Blame(root)
    # locks.tsv rows hold (Manchuria, the Chinese Civil War tags, commit-scoped locks), except the blanket
    # administration lock ("administration sized to revenue"): it keeps the slice generators off these blocks, and
    # this rule is the one that sizes them for the command-economy cost, under its own affordability cap.
    locks = [lk for lk in L.load_locks() if lk["mode"] == "lock"
             and not (lk["tag"] == "*" and lk["state"] == "*" and lk["building"] == ADMIN)]

    def locked(bf, r):
        for lk in locks:
            if not (L._match(lk["tag"], r.owner) and L._match(lk["state"], r.state) and L._match(lk["building"], r.building)):
                continue
            if lk["commit"] == "*" or L._has(blame.row_commits(bf, r), lk["commit"]):
                return True
        return False

    admin = collections.defaultdict(list)          # tag -> [(bf, row)]
    for bf in files:
        for r in bf.rows:
            if r.building == ADMIN and r.owner:
                admin[r.owner].append((bf, r))
    changes, inserts, bad = collections.defaultdict(dict), collections.defaultdict(dict), 0
    raws = {}
    print(f"lever cost C = {c:g} per government-owned level; base administration yield B = {b:g} per level; "
          f"median office cost {median:,.0f}/wk")
    # undo earlier marks on tags that no longer hold the law in this save
    for tg, rows in admin.items():
        if tg in ce:
            continue
        for bf, r in rows:
            k = _prev_added(r)
            if k:
                if not r.canonical or locked(bf, r):
                    print(f"  {tg} {r.state}: +{k} from an earlier run is locked or hand-formatted; left as is")
                    bad += 1
                    continue
                _set(changes, raws, bf, r, tg, r.levels - k, 0, "")
                print(f"  {tg} {r.state}: -{k} (no command economy in the save)")
    for tg, g in sorted(ce.items(), key=lambda kv: -kv[1]):
        rows = [(bf, r) for bf, r in admin.get(tg, []) if r.canonical and not locked(bf, r)]
        prev = sum(_prev_added(r) for _, r in admin.get(tg, []))
        hist_base = sum(r.levels for _, r in admin.get(tg, [])) - prev
        g0 = g - prev if args.save_has_provision else g
        surplus, alv, per = budget.get(tg, (0.0, 0.0, median))
        save_base = alv - (prev if args.save_has_provision else 0)
        if abs(save_base - hist_base) > max(2, 0.02 * hist_base):
            print(f"  WARNING {tg}: the save has {save_base:.0f} administration levels, the history {hist_base}: "
                  f"the save is from another build; rerun on a start save of this one")
        net = b - 1 - c
        if c <= 0:
            n = 0
        elif net <= 0:
            print(f"  {tg}: B {b:g} <= 1 + C {c:g}, no number of offices covers the cost; skipped")
            bad += 1
            continue
        else:
            n = math.ceil(c * g0 / net)
        if per > 0:
            room = math.floor((surplus + (per * prev if args.save_has_provision else 0.0)) / per)
            if room < n:
                print(f"  {tg}: affordability cap {max(room, 0)} of {n} (weekly surplus {surplus:,.0f}, "
                      f"{per:,.0f}/wk an office)")
                n = max(room, 0)
        mark = f"command-admin +{{k}} (C {c:g} x G {g0:.0f} / (B {b:g} - 1 - C), surplus cap)"
        if rows:
            bases = [r.levels - _prev_added(r) for _, r in rows]
            add = _spread([max(x, 1) for x in bases], n)
            for (bf, r), base, k in zip(rows, bases, add):
                _set(changes, raws, bf, r, tg, base, k, mark.format(k=k))
            print(f"  {tg}: G {g0:.0f} -> +{n} administration levels over {len(rows)} blocks "
                  f"(history {sum(bases)} -> {sum(bases) + n})")
        elif n:
            # no administration block: a new one in the country's largest region_state block
            size = collections.Counter()
            for bf in files:
                for ci, ct in enumerate(bf.containers):
                    if ct.owner == tg:
                        size[(bf.name, ci)] = sum(r.levels for r in bf.rows if r.owner == tg and r.state == ct.state)
            if not size:
                print(f"  {tg}: no region_state block in the buildings history; skipped")
                bad += 1
                continue
            key = max(size, key=lambda k: size[k])
            bf = next(f for f in files if f.name == key[0])
            pms = collections.Counter(tuple(r.pms) for rs in admin.values() for _, r in rs if r.pms).most_common(1)
            node = E.new_block(ADMIN, [("country", {"country": f'"c:{tg}"', "levels": str(n)})],
                               list(pms[0][0]) if pms else [])
            inserts[key[0]].setdefault(key[1], []).append((node, tg, mark.format(k=n)))
            print(f"  {tg}: G {g0:.0f} -> +{n} administration levels in a new block ({bf.containers[key[1]].state})")
        else:
            print(f"  {tg}: G {g0:.0f} -> nothing to add")
    for bf in files:
        if bf.name in changes or bf.name in inserts or bf.name in raws:
            data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}), raws.get(bf.name))
            if args.write:
                open(bf.path, "wb").write(data)
            print(f"  {'wrote' if args.write else 'would write'} {bf.name}")
    return 1 if bad else 0
