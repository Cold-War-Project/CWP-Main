"""Start bureaucracy rule (institutions area, docs/agents/areas/institutions.md, "Start bureaucracy").

A country whose institutions and population use more bureaucracy than its offices make loses taxes to the engine's
`administrative_overburden` (tax waste = used / produced - 1, all taxes gone at 2x). At the CWP2 1946 start a fifth of
all countries opened at 100% waste (Indonesia, Ethiopia, Lebanon, Bolivia, Hungary, Yugoslavia, North Korea, ...) and
collected no tax at all until their AI had built offices. The rule, the same for every country:

    at the start, effective bureaucracy produced >= used / MARGIN (MARGIN = 0.85: used at most 85% of produced),

where effective production counts what the offices really make: staffed levels x the production method's output x
(1 - input shortage), plus the base 100, times the country's bureaucracy multiplier. The AI's own bureaucracy figure
in the save (spending_variables) is not used as production: it counts offices still queued for construction and
ignores input shortages, so it reads tiny states with no office as covered. The multiplier is that figure over the
country's full office output where it has no office queued (clamped 1.0-1.6), else 1.

Levers, in order:
1. Production method: every 1946 government administration runs pm_filing_systems (150 bureaucracy a level against
   30 on pm_organic_administration, for 5 more paper and 1,000 fewer clerks). Every 1946 country knows
   economic_science except one with no office.
2. Levels: the lobbying institution is capped at the state-capacity tier like the other sixteen
   (cwp_state_capacity_effects.txt; three packages set it to 3); the tool counts that cut from the save when the
   save predates it.
3. Offices: N more filing-systems levels, N = ceil((used / MARGIN - produced) / yield), yield = multiplier x 150 x
   staffing share (at least 0.5) x (1 - shortage) - 1 (each office is a government-owned level and costs the engine's
   1). Shortage is the larger of the start save's and, with --later, a first-year save's (same build), so the margin
   holds through the first year's paper shortages. Spread over the country's administration blocks in proportion
   to their size; a country without a block gets one in its capital's region_state block (else its largest).

No affordability cap: the office pays for itself. In the CWP2 observer run the zero-tax states collected tax as soon
as their offices covered the use (North Korea 0 -> 52k a week, Uganda 0 -> 21k, Indonesia 0 -> 309k with 87
offices), far more than an office costs (650-1,000 a week). The earlier "administration sized to revenue" cuts
(486cb3771, ed40e3bd5) read revenue that the overburden itself had wiped out.

Not touched: blocks of a tag a thread owns in locks.tsv (the Chinese Civil War tags) and rows locked by building;
commit-scoped locks on every building (`*`) and the blanket administration lock (this area's) do not stop the
office count. Russia is sized like everyone else; the command-economy provision (econ/command-bureaucracy,
command_admin.py) adds its own offices for its +9 planning cost on top, and each tool keeps the other's mark.

Rerunnable: each touched block's tag comment records `start-admin +K` (kept next to other tools' marks, e.g.
`command-admin`); a rerun takes those levels off first. With --save-has-provision the save was made from a history
that already has them: the save's offices include them, so the tool starts from them and adds or takes off
(never more than it added itself).

  python3 -m tools.start_history start-admin --save SAVE [--later SAVE] [--save-has-provision] [--report OUT.tsv]
                                             [--write]

SAVE: the mod's first autosave (1946.2.1, debug text save); --later: a first-year save of the same build (1946.12.1).
"""
from __future__ import annotations

import collections
import glob
import math
import os
import re

from . import emit as E
from . import locks as L
from . import parse as P

ADMIN = "building_government_administration"
FILING = "pm_filing_systems"
ORGANIC = "pm_organic_administration"
MARGIN = 0.85
PM_OUT = {"pm_organic_administration": 30, "pm_filing_systems": 150, "pm_early_computerization": 300}
MARK = re.compile(r"\s*\|?\s*start-admin (?:\+(\d+)|filing)[^|\r\n]*")
TIERS_FILE = os.path.join("common", "history", "countries")


def _cid(x):
    return str(int(x)) if x is not None else None


def measure(path):
    """Per tag: produced (AI figure), used, pop_inc, admin {lv, full, eff, staffed, sh_w, org_eff}, queued offices,
    institutions {key: level}, laws, office cost. Plus the median office cost."""
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum, match_brace, sub_block, sub_values
    t = read_text(path)
    tag, cost, queued, capital = {}, {}, collections.Counter(), {}
    for cid, b in db_entries(top_section(t, "country_manager")):
        tg = field(b, "definition")
        if not tg:
            continue
        tag[cid] = tg
        capital[tg] = field(b, "capital")
        bud = sub_block(b, "budget")
        cbb = bud[bud.find("country_building_budget"):]
        cost[tg] = (sub_values(cbb, "government_goods").get(ADMIN, 0.0) + sub_values(cbb, "government_wages").get(ADMIN, 0.0))
        for qn in ("government_queue", "private_queue"):
            queued[tg] += len(re.findall(r"(?<![\w_])type=" + ADMIN + r"\b", sub_block(b, qn)))
    c = collections.defaultdict(lambda: {"admin": collections.Counter(), "inst": {}, "laws": set()})
    ai = top_section(t, "ai")
    for m in re.finditer(r"spending_variables=\{", ai):
        sv = ai[m.end():match_brace(ai, m.end() - 1) - 1]
        tg = tag.get(_cid(field(sv, "country", 2)))
        if tg:
            c[tg].update(produced=fnum(sv, "bureaucracy_income", 2), used=fnum(sv, "bureaucracy_expenses", 2),
                         pop_inc=fnum(sv, "population_incorporated", 2))
    owner, region = {}, {}
    for sid, b in db_entries(top_section(t, "states")):
        owner[sid] = tag.get(field(b, "country"))
        region[sid] = (field(b, "region") or "").strip('"')
    for _, b in db_entries(top_section(t, "building_manager")):
        if field(b, "building") != ADMIN:
            continue
        tg = owner.get(field(b, "state"))
        if not tg:
            continue
        pm = re.search(r"^\tproduction_methods=\{([^}]*)\}", b, re.M)
        pms = pm.group(1) if pm else ""
        out = next((v for k, v in PM_OUT.items() if k in pms), 0)
        lv, st = fnum(b, "levels"), fnum(b, "staffing")
        sh = float(field(b, "input_goods_shortage") or 0.0)
        # econ_bench readings: 0.05 is the floor every input-buying building shows; 0.75 also marks an unstaffed
        # building, which is no shortage (a staffed one at 0.75 or more is a real one and counts)
        if sh <= 0.05 or (sh >= 0.75 and st < 0.1 * lv):
            sh = 0.0
        a = c[tg]["admin"]
        a["lv"] += lv
        a["full"] += lv * out
        a["eff"] += st * out * (1 - sh)
        a["staffed"] += st
        a["sh_w"] += sh * st
        if out == PM_OUT[ORGANIC]:
            a["org_eff"] += st * (1 - sh)
    for _, b in db_entries(top_section(t, "institutions")):
        tg = tag.get(field(b, "country"))
        key = field(b, "institution")
        if tg and key:
            c[tg]["inst"][key.replace("institution_", "")] = fnum(b, "investment")
    for _, b in db_entries(top_section(t, "laws")):
        tg = tag.get(field(b, "country"))
        if tg and re.search(r"\n\tactive=yes", b):
            c[tg]["laws"].add(field(b, "law"))
    per = sorted(cost[tg] / c[tg]["admin"]["lv"] for tg in c if c[tg]["admin"]["lv"] and cost.get(tg))
    median = per[len(per) // 2] if per else 650.0
    for tg, x in c.items():
        x["queued"] = queued[tg]
        x["capital"] = region.get(capital.get(tg))
        lv = x["admin"]["lv"]
        x["office_cost"] = cost.get(tg, 0.0) / lv if lv and cost.get(tg) else median
    return dict(c), median


def tiers(root="."):
    out = {}
    for f in glob.glob(os.path.join(root, TIERS_FILE, "*.txt")):
        s = re.sub(r"#[^\n]*", "", open(f, encoding="utf-8-sig").read())
        for m in re.finditer(r"\bc:(\w+)\s*\??=\s*\{", s):
            i, d = m.end(), 1
            while d and i < len(s):
                d += {"{": 1, "}": -1}.get(s[i], 0)
                i += 1
            tm = re.search(r"effect_starting_state_capacity_tier_(\d)", s[m.end():i])
            if tm:
                out[m.group(1)] = int(tm.group(1))
    return out


def plan(start, later, tier_of):
    """Per tag: the numbers of the rule. need is signed: below 0, the save has that many offices to spare (only
    offices this tool added are ever taken off again)."""
    rows = {}
    for tg, x in start.items():
        if "used" not in x:
            continue
        a = x["admin"]
        m = 1.0 if x["queued"] else min(1.6, max(1.0, x["produced"] / (100 + a["full"])))
        p0 = m * (100 + a["eff"])
        p1 = p0 + m * (PM_OUT[FILING] - PM_OUT[ORGANIC]) * a["org_eff"]
        inst, laws = x["inst"], x["laws"]
        k = (1 + 0.5 * ("law_autocracy" in laws) + 0.25 * ("law_oligarchy" in laws)
             - 0.1 * inst.get("administration", 0) * ("law_elected_bureaucrats" in laws))
        per_level = max(10.0, k * x.get("pop_inc", 0.0) / 1e5)
        tier = tier_of.get(tg)
        lob = max(0.0, inst.get("lobbying", 0) - tier) if tier and tier < 5 else 0.0
        used = x["used"] - lob * per_level
        share = a["staffed"] / a["lv"] if a["lv"] else 1.0
        sh = a["sh_w"] / a["staffed"] if a["staffed"] else 0.0
        if later and tg in later:
            la = later[tg]["admin"]
            if la["staffed"]:
                sh = max(sh, la["sh_w"] / la["staffed"])
        yld = m * PM_OUT[FILING] * max(share, 0.5) * (1 - sh) - 1
        need = math.ceil((used / MARGIN - p1) / yld) if yld > 0 else 0
        rows[tg] = dict(m=m, produced0=p0, used0=x["used"], ratio0=x["used"] / p0 if p0 else 0.0,
                        organic_eff=a["org_eff"], produced1=p1, lobbying_cut=lob, used1=used, ratio1=used / p1 if p1 else 0.0,
                        offices0=a["lv"], need=need, yld=yld, shortage=sh, staffing=share, tier=tier,
                        office_cost=x["office_cost"], queued=x["queued"])
    return rows


def _prev_added(row):
    m = MARK.search(row.tagged or "")
    return int(m.group(1)) if m and m.group(1) else 0


def _old_spec(row):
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


def cmd_start_admin(args):
    root = args.root
    start, median = measure(args.save)
    later = measure(args.later)[0] if args.later else None
    files = P.parse_all(root)
    blame = L.Blame(root)
    # Locks that hold: a thread owning a whole tag (the Chinese Civil War tags) or a row naming this building. Not
    # the blanket administration lock (it exists for this area), nor commit-scoped locks on any building (`*`
    # building + commit, e.g. the Dutch enclaves on Java): those protect what that commit did to a theatre or a
    # split state, and the office count of a state is this area's (the commit's admin rows are only resized here).
    locks = [lk for lk in L.load_locks() if lk["mode"] == "lock"
             and not (lk["tag"] == "*" and lk["state"] == "*" and lk["building"] == ADMIN)
             and not (lk["building"] == "*" and lk["commit"] != "*")]

    def locked(bf, r):
        for lk in locks:
            if not (L._match(lk["tag"], r.owner) and L._match(lk["state"], r.state) and L._match(lk["building"], r.building)):
                continue
            if lk["commit"] == "*" or L._has(blame.row_commits(bf, r), lk["commit"]):
                return True
        return False

    admin = collections.defaultdict(list)
    for bf in files:
        for r in bf.rows:
            if r.building == ADMIN and r.owner:
                admin[r.owner].append((bf, r))
    prev = {tg: sum(_prev_added(r) for _, r in rs) for tg, rs in admin.items()}
    rows = plan(start, later, tiers(root))
    changes, inserts, bad = collections.defaultdict(dict), collections.defaultdict(dict), 0
    print(f"margin: used <= {MARGIN:g} x effective produced; median office cost {median:,.0f}/wk")
    report = []
    for tg in sorted(rows, key=lambda t: -rows[t]["ratio0"]):
        x = rows[tg]
        blocks = admin.get(tg, [])
        lk = [(bf, r) for bf, r in blocks if locked(bf, r)]
        hand = [(bf, r) for bf, r in blocks if not r.canonical and (bf, r) not in lk]
        free = [(bf, r) for bf, r in blocks if r.canonical and (bf, r) not in lk]
        p = prev.get(tg, 0)
        # with the provision in the save, its offices are counted already: keep them, add or take off from there
        n = max(0, x["need"] + (p if args.save_has_provision else 0))
        note = "; ".join(s for s in ((f"{len(lk)} locked block(s)" if lk else ""),
                                     (f"{len(hand)} hand-formatted block(s)" if hand else "")) if s)
        if blocks and not free:
            n = 0
        mark = f"start-admin +{{k}} (used/produced <= {MARGIN:g}, filing systems)"
        bases = [r.levels - _prev_added(r) for _, r in free]
        add = _spread([max(b, 1) for b in bases], n) if free and n else [0] * len(free)
        for (bf, r), base, k in zip(free, bases, add):
            organic = ORGANIC in r.pms
            if not k and not organic and not _prev_added(r):
                continue
            if base + k <= 0:
                changes[bf.name][r.id] = (None, tg, "")   # a block this tool inserted, no longer needed
                continue
            node = E.scale_ownership(r, base + k)
            if organic:
                node = E.set_pms(node, [FILING if pm == ORGANIC else pm for pm in r.pms])
            spec = _old_spec(r)
            mk = mark.format(k=k) if k else "start-admin filing"
            text = (spec + " | " if spec else "") + mk
            changes[bf.name][r.id] = (node, tg, text)
        if n and not free:
            size = collections.Counter()
            for bf in files:
                for ci, ct in enumerate(bf.containers):
                    if ct.owner == tg:
                        size[(bf.name, ci)] = sum(r.levels for r in bf.rows if r.owner == tg and r.state == ct.state)
            if not size:
                print(f"  {tg}: no region_state block in the buildings history; skipped")
                note, n = "no region_state block", 0
                bad += 1
            else:
                # the capital's region_state block if the history has one, else the largest
                cap = start[tg].get("capital")
                at_cap = [k for k in size if next(f for f in files if f.name == k[0]).containers[k[1]].state == cap]
                key = at_cap[0] if at_cap else max(size, key=lambda k: size[k])
                node = E.new_block(ADMIN, [("country", {"country": f'"c:{tg}"', "levels": str(n)})],
                                   [FILING, "pm_mail_couriers", "pm_no_administration_outsourcing"])
                inserts[key[0]].setdefault(key[1], []).append((node, tg, mark.format(k=n)))
                note = f"new block in {next(f for f in files if f.name == key[0]).containers[key[1]].state}"
        produced2 = x["produced1"] + (n - (p if args.save_has_provision else 0)) * x["yld"]
        ratio2 = x["used1"] / produced2 if produced2 else 0.0
        report.append((tg, x, n, produced2, ratio2, note))
        if x["ratio0"] > MARGIN or n:
            print(f"  {tg}: used/produced {x['ratio0']:.2f} -> filing {x['ratio1']:.2f} -> +{n} offices "
                  f"({x['offices0']:.0f} -> {x['offices0'] + n:.0f}) {ratio2:.2f}{'  ' + note if note else ''}")
    for bf in files:
        if bf.name in changes or bf.name in inserts:
            data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
            if args.write:
                open(bf.path, "wb").write(data)
            print(f"  {'wrote' if args.write else 'would write'} {bf.name}")
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write("tag\ttier\tm\toffices\tqueued\tshortage\tstaffing\tproduced\tused\tratio\twaste\tfiling_produced\t"
                    "lobbying_cut\tused_after\tratio_filing\tadded\tproduced_after\tratio_after\twaste_after\t"
                    "office_cost\tadded_cost\tnote\n")
            for tg, x, n, p2, r2, note in report:
                f.write("\t".join(map(str, [
                    tg, x["tier"], f"{x['m']:.2f}", f"{x['offices0']:.0f}", x["queued"], f"{x['shortage']:.2f}",
                    f"{x['staffing']:.2f}", f"{x['produced0']:.0f}", f"{x['used0']:.0f}", f"{x['ratio0']:.2f}",
                    f"{min(1.0, max(0.0, x['ratio0'] - 1)):.2f}", f"{x['produced1']:.0f}", f"{x['lobbying_cut']:.0f}",
                    f"{x['used1']:.0f}", f"{x['ratio1']:.2f}", n, f"{p2:.0f}", f"{r2:.2f}",
                    f"{min(1.0, max(0.0, r2 - 1)):.2f}", f"{x['office_cost']:.0f}", f"{n * x['office_cost']:.0f}", note])) + "\n")
    return 1 if bad else 0
