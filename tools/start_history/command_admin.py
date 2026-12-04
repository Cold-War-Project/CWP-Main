"""Command-economy start provision (long-term economy program, lever 4; docs/agents/areas/command-economy.md).

`law_command_economy` charges `building_level_bureaucracy_cost_add` (C, read from common/laws/00_economic_system.txt)
extra bureaucracy for every government-owned level. A country that starts under the law would open the game that much
deeper in bureaucracy deficit, and the deficit wastes taxes and government dividends (administrative_overburden) before
its AI can build offices. The rule, the same for every country:

    every country holding law_command_economy in a 1946 start save gets
    N = ceil(C x G / (B - C)) more government administration levels,

where G is its government-owned levels in that save and B the bureaucracy one level of the base administration PM
makes (`country_bureaucracy_add` of pm_filing_systems, read from common/production_methods/07_government.txt). The new
levels are government-owned too, so they pay C each; B - C is their net yield.

Affordability cap, the start's existing administration rule (486cb3771, ed40e3bd5: "start administration they can pay
for", about half of revenue): N is cut so that administration spending (the save's cost per level, inputs and wages,
times levels) stays within ADMIN_REVENUE_SHARE of weekly income. A country whose offices already cost more than that
gets none; its AI builds them as revenue allows (the administration AI weight under a command economy). The levels are spread over the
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
ADMIN_REVENUE_SHARE = 0.5
MARK = re.compile(r"\s*\|?\s*command-admin \+(\d+)[^|\r\n]*")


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
    """{tag: government-owned levels} for every country with law_command_economy active in the save, and
    {tag: (weekly income, administration levels, administration weekly cost)} for those countries."""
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
    budget = {}
    for tg in out:
        e = ex.get(tg) or {}
        a = (e.get("buildings") or {}).get(ADMIN) or {}
        budget[tg] = (e.get("weekly_income") or 0.0, a.get("levels") or 0.0, -(a.get("profit") or 0.0))
    return out, budget


def _prev_added(row):
    m = MARK.search(row.tagged or "")
    return int(m.group(1)) if m else 0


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


def cmd_command_admin(args):
    root = args.root
    c, b = lever_cost(root), admin_yield(root)
    ce, budget = save_command_economies(args.save)
    files = P.parse_all(root)
    # Tag and state locks hold (e.g. Manchuria, the Chinese Civil War tags). The blanket administration lock
    # ("administration sized to revenue") keeps the slice generators off these blocks; this rule is the one that
    # sizes them for the command-economy cost, under that same revenue cap, so it does not apply here.
    locks = [lk for lk in L.load_locks() if lk["mode"] == "lock" and lk["commit"] == "*"
             and not (lk["tag"] == "*" and lk["state"] == "*" and lk["building"] == ADMIN)]

    def locked(r):
        return any(L._match(lk["tag"], r.owner) and L._match(lk["state"], r.state) and L._match(lk["building"], r.building)
                   for lk in locks)

    admin = collections.defaultdict(list)          # tag -> [(bf, row)]
    for bf in files:
        for r in bf.rows:
            if r.building == ADMIN and r.owner:
                admin[r.owner].append((bf, r))
    changes, inserts, bad = collections.defaultdict(dict), collections.defaultdict(dict), 0
    print(f"lever cost C = {c:g} per government-owned level; base administration yield B = {b:g} per level")
    # undo earlier marks on every tag (also tags that no longer hold the law in this save)
    for tg, rows in admin.items():
        for bf, r in rows:
            k = _prev_added(r)
            if k and tg not in ce:
                base = r.levels - k
                node = E.scale_ownership(r, base) if base > 0 else None
                changes[bf.name][r.id] = (node, tg, _old_spec(r) or "command-admin removed")
                print(f"  {tg} {r.state}: -{k} (no command economy in the save)")
    for tg, g in sorted(ce.items(), key=lambda kv: -kv[1]):
        rows = [(bf, r) for bf, r in admin.get(tg, []) if r.canonical and not locked(r)]
        prev = sum(_prev_added(r) for _, r in rows)
        g0 = g - prev if args.save_has_provision else g
        if c <= 0:
            n = 0
        elif b <= c:
            print(f"  {tg}: B {b:g} <= C {c:g}, no number of offices covers the cost; skipped")
            bad += 1
            continue
        else:
            n = math.ceil(c * g0 / (b - c))
        inc, alv, acost = budget.get(tg, (0.0, 0.0, 0.0))
        alv0 = alv - (prev if args.save_has_provision else 0)
        per = acost / alv if alv else 0.0
        if per > 0:
            room = math.floor((ADMIN_REVENUE_SHARE * inc - per * alv0) / per)
            if room < n:
                print(f"  {tg}: affordability cap {max(room, 0)} of {n} (income {inc:,.0f}/wk, {alv0:.0f} offices at "
                      f"{per:,.0f}/wk each)")
                n = max(room, 0)
        if rows:
            bases = [r.levels - _prev_added(r) for _, r in rows]
            add = _spread([max(x, 1) for x in bases], n)
            for (bf, r), base, k in zip(rows, bases, add):
                if k == _prev_added(r):
                    continue
                spec = _old_spec(r)
                mark = f"command-admin +{k} (C {c:g} x G {g0:.0f} / (B {b:g} - C))"
                if k == 0:
                    changes[bf.name][r.id] = (E.scale_ownership(r, base), tg, spec or "command-admin removed")
                else:
                    changes[bf.name][r.id] = (E.scale_ownership(r, base + k), tg, (spec + " | " if spec else "") + mark)
            print(f"  {tg}: G {g0:.0f} -> +{n} administration levels over {len(rows)} blocks "
                  f"(history {sum(bases)} -> {sum(bases) + n})")
        elif n:
            # no administration block: a new one in the country's largest region_state block
            size = collections.Counter()
            where = {}
            for bf in files:
                for ci, ct in enumerate(bf.containers):
                    if ct.owner == tg:
                        lv = sum(r.levels for r in bf.rows if r.owner == tg and r.state == ct.state)
                        size[(bf.name, ci)] = lv
                        where[(bf.name, ci)] = bf
            if not size:
                print(f"  {tg}: no region_state block in the buildings history; skipped")
                bad += 1
                continue
            key = max(size, key=lambda k: size[k])
            pms = collections.Counter(tuple(r.pms) for rs in admin.values() for _, r in rs if r.pms).most_common(1)
            node = E.new_block(ADMIN, [("country", {"country": f'"c:{tg}"', "levels": str(n)})],
                               list(pms[0][0]) if pms else [])
            inserts[key[0]].setdefault(key[1], []).append(
                (node, tg, f"command-admin +{n} (C {c:g} x G {g0:.0f} / (B {b:g} - C))"))
            print(f"  {tg}: G {g0:.0f} -> +{n} administration levels in a new block "
                  f"({where[key].containers[key[1]].state})")
        else:
            print(f"  {tg}: G {g0:.0f} -> nothing to add")
    for bf in files:
        if bf.name in changes or bf.name in inserts:
            data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
            if args.write:
                open(bf.path, "wb").write(data)
            print(f"  {'wrote' if args.write else 'would write'} {bf.name}")
    return 1 if bad else 0
