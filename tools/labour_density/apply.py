"""Part 1 of the labour-density rule: the static frame.

  python3 -m tools.labour_density plan [--base REF]
  python3 -m tools.labour_density apply --base REF [--write] [--report OUT.md]

Per building of classes.tsv (rules.py has the constants):

  J_def  the default headcount (each group's first PM), J_new the class headcount (free-standing) or the in-band
         headcount (resource-bound: the level's output is fixed by land or resources).
  r      = J_new / J_def: every PM of the building's groups has its building_employment_*_add x r (automation rungs too).
  v      the 1946 VA a 1,000 workers at base prices: levels-weighted over the history blocks at --base, their PMs with
         automation off (each group's first PM where a block names none); the default PMs where no history exists.
  f      free-standing: r x v' / v, v' = v moved to the nearest edge of the class band (x0.7-1.4 of the target), so
         VA a worker lands in band and VA a level is resized with the recipe; calibrated rows keep v (f = r).
         Every goods_input/goods_output of every PM of the building is x f, and each history block's levels are / f
         (output per country conserved). Resource-bound: f = 1, goods and history unchanged.
  skill  the first base PM gets the tier's profession mix at its headcount (S0: laborers 90%, the rest the PM's
         own other types in proportion; S1/S2/S2a: the shares in rules.SKILL). Later rungs keep their own mix.

A PM used by buildings with different (r, f) is reported and left alone (the run fails until it is split); a PM used
only by in-scope buildings with the same (r, f), or by one, is rewritten once.

History: per owner and building, the target total is max(1, round(sum of levels / f)) (output per country conserved),
spread by largest remainder: each block gets floor(levels / f) and the levels left go to the largest fractional parts.
A block left at 0 is removed, unless it holds a company entry (then 1, paid by the blocks rounded up least). Locked blocks (locks.tsv) are carried on their own
at max(1, round(levels / f)), as the steel recipe carve-out allows an output-preserving recipe carry
(start-situation.md). Company grants inside a block are scaled with the block (emit.scale_ownership): max(1,
round(old / f)). No levels are added for a company (no floor lifts: company levels belong to the companies step).
The company floor (cwp_company_scale, N levels) is measured on output-equivalent levels, national levels x f: a
firm that cleared N before the resize still clears it; the report lists every gated firm and its verdict.
companies.tsv levels follow the rescaled blocks' company entries, so a later `companies --write` regenerates the
same grants. `--write` also writes factors.tsv (building, class, kind, f to 4 decimals), the f the floor test and the
companies tool read.
Every rewritten block is tagged `# start_history <TAG> labour density: levels / f`.
"""
from __future__ import annotations

import collections
import copy
import math
import os
import re

from tools.start_history import parse as P
from tools.start_history import emit as E
from tools.start_history import locks as LK
from .model import Data, history, extract_at
from . import rules as R

TAG_SPEC = "labour density"


# ---------------------------------------------------------------- plan
def plan(data, rows, classes):
    out = {}
    for b, c in classes.items():
        if b not in data.bld:
            raise SystemExit(f"classes.tsv: {b} is not a building")
        cls, kind = c["class"], c["kind"]
        jdef = data.default_jobs(b)
        va_sum = jobs_sum = lv_sum = 0.0
        for owner, state, bb, lv, pms, *_ in rows:
            if bb != b or lv <= 0:
                continue
            eff = data.effective(b, [p for p in pms if p not in auto_pms(data, b)])
            va_sum += lv * data.combo_va(eff)
            jobs_sum += lv * data.combo_jobs(eff)
            lv_sum += lv
        if jobs_sum <= 0:
            eff = data.effective(b, [])
            va_sum, jobs_sum = data.combo_va(eff), data.combo_jobs(eff)
        v = va_sum / jobs_sum * 1000
        if kind == "resource":
            jnew = R.resource_headcount(jdef, v, cls)
            r = jnew / jdef
            f = 1.0
            v_new = v / r
        else:
            jnew = R.HEADCOUNT[cls]
            r = jnew / jdef
            if c["calibrated"] == "yes":
                f = r
            else:
                vp = R.into_band(v, cls)
                f = r * vp / v
                if vp > v:
                    f = math.ceil(f * 100 - 1e-9) / 100
                elif vp < v:
                    f = math.floor(f * 100 + 1e-9) / 100
                else:
                    f = r
            v_new = v * f / r
        out[b] = dict(cls=cls, kind=kind, skill=c["skill"], jdef=jdef, jnew=jnew, r=r, f=f, v=v, v_new=v_new,
                      levels=lv_sum, calibrated=c["calibrated"] == "yes")
    tie_shared(data, out)
    return out


def tie_shared(data, pl):
    """Buildings tied by a shared goods PM take one f: the levels-weighted mean f clamped into the intersection of
    their band intervals [r lo / v, r hi / v] (calibrated rows: exactly r), rounded to 0.01 inside it."""
    users = pm_users(data)
    parent = {b: b for b in pl}

    def find(b):
        while parent[b] != b:
            b = parent[b]
        return b
    for p, bs in users.items():
        d = data.pm.get(p)
        if not d or not (d["in"] or d["out"]):
            continue
        bs = [b for b in bs if b in pl and pl[b]["kind"] == "free"]
        for b in bs[1:]:
            parent[find(b)] = find(bs[0])
    groups = collections.defaultdict(list)
    for b in pl:
        if pl[b]["kind"] == "free":
            groups[find(b)].append(b)
    for g in groups.values():
        if len(g) < 2 or len({pl[b]["f"] for b in g}) == 1:
            continue
        lo, hi = 0.0, float("inf")
        for b in g:
            x = pl[b]
            if x["calibrated"]:
                lo, hi = max(lo, x["r"]), min(hi, x["r"])
            else:
                blo, bhi = R.band(x["cls"])
                lo, hi = max(lo, x["r"] * blo / x["v"]), min(hi, x["r"] * bhi / x["v"])
        if lo > hi:
            continue   # no common f: conflicts() reports it
        w = sum(max(pl[b]["levels"], 1) for b in g)
        f = sum(pl[b]["f"] * max(pl[b]["levels"], 1) for b in g) / w
        f = min(max(f, lo), hi)
        f = min(max(round(f, 2), math.ceil(lo * 100 - 1e-9) / 100), math.floor(hi * 100 + 1e-9) / 100)
        for b in g:
            pl[b]["f"] = f
            pl[b]["v_new"] = pl[b]["v"] * f / pl[b]["r"]
            pl[b]["tied"] = sorted(set(g) - {b})


ADDON_PREFIX = "pmg_labour_intensity_"


def auto_pms(data, b):
    s = set()
    for g, gp in data.groups(b):
        if "automation" in g:
            s.update(gp)
    return s


def pm_users(data):
    users = collections.defaultdict(set)
    for b in data.bld:
        for g, gp in data.groups(b):
            if g.startswith(ADDON_PREFIX):
                continue   # part 2's shared groups are generated for the class headcounts (addon.py), not rescaled
            for p in gp:
                users[p].add(b)
    return users


def conflicts(data, pl):
    """PMs with goods or jobs used by buildings that would rescale them differently."""
    bad = []
    users = pm_users(data)
    for p, bs in users.items():
        d = data.pm.get(p)
        if not d or not (d["in"] or d["out"] or d["emp"]):
            continue
        keys = set()
        for b in bs:
            x = pl.get(b) or {"r": 1.0, "f": 1.0}
            keys.add((round(x["r"], 6) if d["emp"] else None, round(x["f"], 6) if (d["in"] or d["out"]) else None))
        if len(keys) > 1:
            bad.append((p, sorted(bs), sorted(keys)))
    return bad


# ---------------------------------------------------------------- PM rewrite
def fmt(x):
    """Goods and jobs after scaling: 2 decimals, 4 below 10 (small add-on amounts keep their ratios to
    0.1%; the engine keeps 5 decimals, as the saves show)."""
    nd = 4 if abs(x) < 10 else 2
    x = round(x, nd)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.{nd}f}".rstrip("0").rstrip(".")


def skill_mix(emp, jobs, tier):
    """New profession numbers of the first base PM for its skill tier, summing to `jobs`."""
    if tier == "-":
        return None
    if tier == "S0":
        lab = R.S0_LABORERS * jobs
        rest = {t: v for t, v in emp.items() if t != "laborers" and v > 0}
        if not rest:
            rest = {"shopkeepers": 1.0}
        s = sum(rest.values())
        shares = {"laborers": lab}
        shares.update({t: (jobs - lab) * v / s for t, v in rest.items()})
    else:
        shares = {t: jobs * sh for t, sh in R.SKILL[tier].items()}
    out = {t: int(round(v)) for t, v in shares.items()}
    # rounding residual to laborers
    out["laborers"] = out.get("laborers", 0) + int(round(jobs)) - sum(out.values())
    return {t: v for t, v in out.items() if v}


LINE = re.compile(r"^(\s*)(goods_(?:input|output)_\w+_add|building_employment_(\w+)_add)(\s*=\s*)(-?[\d.]+)(.*)$")


def rewrite_pm_lines(lines, s, e, r, f, mix, note):
    """Scale goods by f and jobs by r inside lines[s..e] (one PM block); mix replaces the employment lines."""
    out = lines[:s]
    block = lines[s:e + 1]
    emp_done = False
    new = []
    # employment lines: scaled by r and rounded to whole jobs, the rounding residual on the largest line, so each
    # building_modifiers block's total is round(total x r)
    emp_lines = []
    for i, ln in enumerate(block):
        m = LINE.match(ln.decode("utf-8").rstrip("\r\n"))
        if m and m.group(2).startswith("building_employment_"):
            emp_lines.append((i, float(m.group(5)) * r))
    emp_int = {}
    if emp_lines and mix is None:
        for sign in (1, -1):
            grp = [(i, v) for i, v in emp_lines if (v > 0) == (sign > 0) and v != 0]
            if not grp:
                continue
            ints = {i: int(math.floor(abs(v) + 0.5)) for i, v in grp}
            want = int(math.floor(sum(abs(v) for _, v in grp) + 0.5))
            big = max(grp, key=lambda t: abs(t[1]))[0]
            ints[big] += want - sum(ints.values())
            emp_int.update({i: sign * n for i, n in ints.items()})
    for idx, ln in enumerate(block):
        raw = ln.decode("utf-8")
        body = raw.rstrip("\r\n")
        nl = raw[len(body):]
        m = LINE.match(body)
        if m:
            ind, key, ptype, eq, val, rest = m.groups()
            x = float(val)
            if key.startswith("goods_"):
                new.append(f"{ind}{key}{eq}{fmt(x * f)}{rest}{nl}".encode())
                continue
            if mix is not None:
                if not emp_done:
                    for t, n in mix.items():
                        new.append(f"{ind}building_employment_{t}_add{eq}{n}{nl}".encode())
                    emp_done = True
                continue
            new.append(f"{ind}{key}{eq}{emp_int.get(idx, fmt(x * r))}{rest}{nl}".encode())
            continue
        new.append(ln)
    # the note goes on the line after the PM's opening line
    first = new[0].decode("utf-8")
    nl = first[len(first.rstrip("\r\n")):]
    ind = re.match(r"^(\s*)", first).group(1) + "\t"
    new.insert(1, f"{ind}# {note}{nl}".encode())
    return out + new + lines[e + 1:]


def find_block(lines, key):
    pat = re.compile(rb"^" + re.escape(key.encode()) + rb"\s*=\s*\{")
    for i, l in enumerate(lines):
        if pat.match(l[3:] if l.startswith(b"\xef\xbb\xbf") else l):
            depth = 0
            for j in range(i, len(lines)):
                t = lines[j].split(b"#")[0]
                depth += t.count(b"{") - t.count(b"}")
                if depth == 0:
                    return i, j
    raise ValueError(f"no block {key}")


def rewrite_pms(root, data, pl, src):
    users = pm_users(data)
    todo = {}   # pm -> (r, f, mix, note)
    for b, x in pl.items():
        if abs(x["r"] - 1) < 1e-9 and abs(x["f"] - 1) < 1e-9 and x["skill"] in ("-",):
            continue
        groups = data.groups(b)
        first_base = groups[0][1][0] if groups and groups[0][1] else None
        for g, gp in groups:
            if g.startswith(ADDON_PREFIX):
                continue
            for p in gp:
                d = data.pm.get(p)
                if d is None:
                    continue
                if not (d["in"] or d["out"] or d["emp"]):
                    continue
                if any(u not in pl for u in users[p]) and len(users[p]) > 1:
                    continue   # shared with out-of-scope buildings: reported by conflicts()
                mix = None
                if p == first_base and x["skill"] != "-":
                    jobs = sum(d["emp"].values()) * x["r"]
                    mix = skill_mix(d["emp"], jobs, x["skill"])
                note = (f"labour density: class {x['cls']} {x['kind']}, jobs x{x['r']:.4g} ({x['jdef']:g} -> {x['jnew']:g}), "
                        f"goods x{x['f']:.4g} (1946 VA {x['v']:.0f} -> {x['v_new']:.0f} a 1,000 workers)"
                        + (f", skill {x['skill']}" if mix else ""))
                todo[p] = (x["r"], x["f"], mix, note)
    files = collections.defaultdict(list)
    for p, t in todo.items():
        files[data.pm_file[p]].append((p, t))
    for f, items in files.items():
        lines = open(os.path.join(src, f), "rb").read().splitlines(keepends=True)
        for p, (r, fac, mix, note) in items:
            s, e = find_block(lines, p)
            lines = rewrite_pm_lines(lines, s, e, r, fac, mix, note)
        open(os.path.join(root, f), "wb").write(b"".join(lines))
    return todo


# ---------------------------------------------------------------- history
def _locked(bf, r, blame, locks):
    commits = None
    for lk in locks:
        if not (LK._match(lk["tag"], r.owner) and LK._match(lk["state"], r.state) and LK._match(lk["building"], r.building)):
            continue
        if lk["commit"] != "*":
            commits = commits if commits is not None else blame.row_commits(bf, r)
            if not LK._has(commits, lk["commit"]):
                continue
        return True
    return False


def scale_block(row, total, f):
    """The block's tree at `total` levels: company entries at max(1, round(levels / f)) (the same carry as the block),
    the other owners sharing the rest in proportion (emit.scale_ownership's rounding: at least one each while the
    rest allows). With no company entry this is emit.scale_ownership."""
    nd = copy.deepcopy(row.node)
    own = E._get(nd, "add_ownership")
    ents = [c for c in (own.value if own is not None else []) if c.kind == "block" and E._get(c, "levels") is not None]
    comps = [c for c in ents if c.key == "company"]
    if not comps:
        return E.scale_ownership(row, total)
    others = [c for c in ents if c.key != "company"]
    want = [max(1, half_up(int(E._get(c, "levels").value) / f)) for c in comps]
    room = total - (1 if others else 0)
    while sum(want) > room and max(want) > 1:
        want[want.index(max(want))] -= 1
    for c, w in zip(comps, want):
        E._get(c, "levels").value = str(w)
    rest = total - sum(want)
    if others:
        cur = [int(E._get(c, "levels").value) for c in others]
        s = sum(cur)
        k = len(others)
        if rest >= k:
            raw = [(rest - k) * x / s for x in cur]
            new = [1 + int(x) for x in raw]
            for i in sorted(range(k), key=lambda i: -(raw[i] - int(raw[i])))[:rest - sum(new)]:
                new[i] += 1
        else:
            keep = sorted(range(k), key=lambda i: -cur[i])[:rest]
            new = [1 if i in keep else 0 for i in range(k)]
        for c, x in zip(others, new):
            if x == 0:
                own.value.remove(c)
            else:
                E._get(c, "levels").value = str(x)
    return nd


def half_up(x):
    return int(math.floor(x + 0.5))


def has_company(row):
    return any(o["kind"] == "company" for o in row.ownership)


def rescale_history(root, base, pl, write, log):
    files = P.parse_all_at(root, base) if base else P.parse_all(root)
    locks = LK.load_locks()
    blame = LK.Blame(root, base)
    by = collections.defaultdict(list)       # (owner, building) -> [(bf, row, locked)]
    for bf in files:
        for r in bf.rows:
            if r.building in pl and r.owner and abs(pl[r.building]["f"] - 1) > 1e-9 and r.levels > 0:
                by[(r.owner, r.building)].append((bf, r, (not r.canonical) or _locked(bf, r, blame, locks)))
    new = {}
    res = {}                                 # (owner, building) -> (levels before, after)
    stats = collections.Counter()
    for (owner, b), blocks in sorted(by.items(), key=lambda kv: kv[0]):
        f = pl[b]["f"]
        free = [x for x in blocks if not x[2]]
        for bf, r, lk in blocks:
            if lk:
                if not r.canonical:
                    log.append(f"{owner} {r.state} {b}: hand-formatted block, not rewritten ({r.levels} levels)")
                    new[id(r)] = r.levels
                else:
                    new[id(r)] = max(1, half_up(r.levels / f))
                    log.append(f"{owner} {r.state} {b}: locked block, recipe carry {r.levels} -> {new[id(r)]} levels "
                               f"(output x{new[id(r)] * f / r.levels:.2f})")
        if free:
            # largest remainder per owner: the owner's total is max(1, round(sum / f)) (output conserved); each block
            # gets floor(levels / f) and the levels left go to the largest fractional parts; a block left at 0 is
            # removed, unless it holds a company entry (then 1, paid by the blocks rounded up least)
            target = max(1, half_up(sum(r.levels for _, r, _ in free) / f))
            x = {id(r): r.levels / f for _, r, _ in free}
            mins = {id(r): (1 if has_company(r) else 0) for _, r, _ in free}
            for _, r, _ in free:
                new[id(r)] = max(mins[id(r)], int(math.floor(x[id(r)])))
            left = target - sum(new[id(r)] for _, r, _ in free)
            frac = sorted(free, key=lambda t: (-(x[id(t[1])] - new[id(t[1])]), -t[1].levels, t[1].state))
            i = 0
            while left > 0:
                new[id(frac[i % len(frac)][1])] += 1
                left -= 1
                i += 1
            for _, r, _ in sorted(free, key=lambda t: (x[id(t[1])] - new[id(t[1])], t[1].levels, t[1].state)):
                if left >= 0:
                    break
                if new[id(r)] > max(mins[id(r)], 1 if new[id(r)] == sum(new[id(q)] for _, q, _ in free) else 0):
                    new[id(r)] -= 1
                    left += 1
        before = sum(r.levels for _, r, _ in blocks)
        after = sum(new[id(r)] for _, r, _ in blocks)
        res[(owner, b)] = (before, after)
        stats[(b, "before")] += before
        stats[(b, "after")] += after
    changes = collections.defaultdict(dict)
    grants = {}
    for (owner, b), blocks in by.items():
        for bf, r, lk in blocks:
            n = new[id(r)]
            if n == r.levels or not r.canonical:
                continue
            if n == 0:
                changes[bf.name][r.id] = (None, r.owner, "")
                log.append(f"{owner} {r.state} {b}: block removed ({r.levels} levels / {pl[b]['f']:.4g} = "
                           f"{r.levels / pl[b]['f']:.2f}; the owner's largest remainders took its output)")
                continue
            node = scale_block(r, n, pl[b]["f"])
            prior = (r.tagged or "").strip()
            spec = f"{TAG_SPEC}: levels / {pl[b]['f']:.4g} ({r.levels} -> {n})"
            if prior.startswith(P.TAG_COMMENT):
                p2 = prior[len(P.TAG_COMMENT):].strip()
                if p2.startswith(r.owner + " "):
                    p2 = p2[len(r.owner) + 1:]
                p2 = p2.split(f"; {TAG_SPEC}: ")[0]
                if p2 and not p2.startswith(TAG_SPEC):
                    spec = f"{p2}; {spec}"
            changes[bf.name][r.id] = (node, r.owner, spec)
            own = E._get(node, "add_ownership")
            for c in (own.value if own is not None else []):
                if c.key == "company" and E._get(c, "type") is not None and E._get(c, "levels") is not None:
                    grants[(r.owner, r.state, b, E._get(c, "type").value)] = int(E._get(c, "levels").value)
    if write:
        for bf in files:
            data = E.emit_file(bf, changes.get(bf.name, {}), {})
            open(bf.path, "wb").write(data)
    return stats, sum(len(v) for v in changes.values()), grants, res, files


# ---------------------------------------------------------------- factors.tsv and the company floor (levels x f)
FACTORS_HEAD = ("# Generated by `python3 -m tools.labour_density apply --write` (do not edit): the labour-density factor f of\n"
                "# every building in scope (docs/agents/areas/labour-density.md). f = output a level after / before the\n"
                "# rule: 1946 history levels were divided by f. levels x f = output-equivalent (pre-resize) levels, the measure\n"
                "# the company floor (cwp_company_scale) uses. The companies tool reads f from this file.\n")


def factors_text(pl):
    rows = ["building\tclass\tkind\tf"]
    for b, x in sorted(pl.items(), key=lambda kv: ("LMK".index(kv[1]["cls"]), kv[0])):
        rows.append(f"{b}\t{x['cls']}\t{x['kind']}\t{x['f']:.4f}")
    return FACTORS_HEAD + "\n".join(rows) + "\n"


def parse_factors(text):
    """{building: f} from factors.tsv text."""
    out, head = {}, None
    for ln in text.splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        cols = ln.split("\t")
        if head is None:
            head = cols
            continue
        r = dict(zip(head, cols))
        out[r["building"]] = float(r["f"])
    return out


def load_factors(path=R.FACTORS):
    return parse_factors(open(path, encoding="utf-8").read())


COMPANY_TYPES = os.path.join("common", "company_types")
COMPANY_TRIGGERS = os.path.join("common", "scripted_triggers", "cwp_company_triggers.txt")


def _strip_comments(txt):
    return "\n".join(line.split("#", 1)[0] for line in txt.splitlines())


def _block_after(txt, pos):
    i = txt.index("{", pos) + 1
    start, depth = i, 1
    while depth:
        depth += (txt[i] == "{") - (txt[i] == "}")
        i += 1
    return txt[start:i - 1], i


def company_scale_floor(root):
    """N in the cwp_company_scale scripted trigger (`value >= N`), read from the tree."""
    txt = _strip_comments(open(os.path.join(root, COMPANY_TRIGGERS), encoding="utf-8-sig").read())
    m = re.search(r"^cwp_company_scale\s*=\s*\{", txt, re.M)
    v = re.search(r"value\s*>=\s*(\d+)", _block_after(txt, m.start())[0]) if m else None
    if not v:
        raise SystemExit(f"labour_density: no cwp_company_scale `value >= N` in {COMPANY_TRIGGERS}")
    return int(v.group(1))


def company_scale_gates(root):
    """[(company type, building, [HQ states])] for every company type whose `possible` holds cwp_company_scale."""
    out = []
    d = os.path.join(root, COMPANY_TYPES)
    for name in sorted(os.listdir(d)):
        if not name.endswith(".txt"):
            continue
        txt = _strip_comments(open(os.path.join(d, name), encoding="utf-8-sig").read())
        for m in re.finditer(r"^(\w+)\s*=\s*\{", txt, re.M):
            body, _ = _block_after(txt, m.start())
            pm = re.search(r"\bpossible\s*=\s*\{", body)
            if not pm:
                continue
            poss, _ = _block_after(body, pm.start())
            hq = re.findall(r"cwp_company_hq_state\s*=\s*\{\s*STATE\s*=\s*(\w+)", poss)
            for bld in re.findall(r"cwp_company_scale\s*=\s*\{\s*BUILDING\s*=\s*(\w+)", poss):
                out.append((m.group(1), bld, hq))
    return out


def company_floor(root, files, res, factors, log):
    """The company floor on output-equivalent levels (coordinator, 4 Dec): a firm gated by cwp_company_scale on a
    rescaled building clears the N-level floor when its HQ owner's national levels x f >= N. No levels are added or
    kept for a firm (no lifts); this reports keep / below. Returns [(company, owner, building, before, after, eq, verdict)]."""
    n = company_scale_floor(root)
    owners = collections.defaultdict(set)
    for bf in files:
        for c in bf.containers:
            if c.owner:
                owners[c.state].add(c.owner)
    out = []
    for comp, b, hqs in company_scale_gates(root):
        f = factors.get(b)
        if f is None or abs(f - 1) < 1e-9:
            continue
        for o in sorted({o for s in hqs for o in owners.get(s, ())}):
            before, after = res.get((o, b), (0, 0))
            eq = after * f
            verdict = ("keeps" if eq >= n - 1e-9 else "below (was at or above)") if before >= n else \
                      ("below (already below before)" if eq < n - 1e-9 else "clears (was below)")
            out.append((comp, o, b, before, after, eq, verdict))
            if verdict != "keeps":
                log.append(f"company floor {comp} {o} {b}: {before} -> {after} levels, x f {f:g} = {eq:.2f} "
                           f"output-equivalent, floor {n}: {verdict}")
    return n, out



def rescale_companies(root, base, grants, write, log):
    """companies.tsv follows the company entries of the rescaled blocks (scale_ownership keeps each at 1 or more)."""
    import subprocess
    from tools.start_history import companies as C
    path = C.SET_FILE
    rel = os.path.relpath(path, root)
    text = (subprocess.run(["git", "-C", root, "show", f"{base}:{rel}"], capture_output=True, check=True, text=True).stdout
            if base else open(path, encoding="utf-8").read())
    lines = text.split("\n")
    head = None
    out = []
    for ln in lines:
        if not ln.strip() or ln.startswith("#"):
            out.append(ln)
            continue
        cols = ln.split("\t")
        if head is None:
            head = cols
            out.append(ln)
            continue
        r = dict(zip(head, cols))
        n = grants.get((r["tag"], r["state"], r["building"], r["company"]))
        if n is not None:
            if n != int(r["levels"]):
                log.append(f"companies.tsv {r['company']} {r['tag']} {r['state']} {r['building']}: {r['levels']} -> {n}")
                cols[head.index("levels")] = str(n)
        out.append("\t".join(cols))
    if write:
        open(path, "w", encoding="utf-8").write("\n".join(out))


# ---------------------------------------------------------------- run
def table(pl):
    out = ["| building | class | kind | skill | jobs default -> class | r | 1946 levels | VA a 1,000 workers | after | f |",
           "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for b, x in sorted(pl.items(), key=lambda kv: ("LMK".index(kv[1]["cls"]), kv[0])):
        out.append(f"| {b.replace('building_', '')} | {x['cls']} | {x['kind']}{' (calibrated)' if x['calibrated'] else ''} | "
                   f"{x['skill']} | {x['jdef']:g} -> {x['jnew']:g} | {x['r']:.3g} | {x['levels']:.0f} | {x['v']:.0f} | "
                   f"{x['v_new']:.0f} | {x['f']:.3g} |")
    return "\n".join(out)


def run(args):
    root = args.root
    td = extract_at(root, args.base) if args.base else None
    src = td.name if td else root
    data = Data(src)
    classes = R.load_classes()
    _, rows = history(root, args.base)
    pl = plan(data, rows, classes)
    rep = ["# Labour density: plan", "", table(pl), ""]
    bad = conflicts(data, pl)
    if bad:
        rep.append("Shared PMs that buildings would rescale differently (split them first):")
        rep += [f"- {p}: {', '.join(bs)} {keys}" for p, bs, keys in bad]
    if args.cmd == "plan":
        print("\n".join(rep))
        return 1 if bad else 0
    if bad:
        print("\n".join(rep))
        raise SystemExit("apply: shared PMs conflict; see above")
    log = []
    if args.write:
        todo = rewrite_pms(root, data, pl, src)
        rep.append(f"PMs rewritten: {len(todo)}")
    ftext = factors_text(pl)
    if args.write:
        open(R.FACTORS, "w", encoding="utf-8").write(ftext)
    factors = parse_factors(ftext)           # the floor reads f exactly as factors.tsv holds it
    stats, nblk, grants, res, files = rescale_history(root, args.base, pl, args.write, log)
    rescale_companies(root, args.base, grants, args.write, log)
    n_floor, floor = company_floor(root, files, res, factors, log)
    rep.append(f"History blocks rewritten: {nblk}")
    rep.append("")
    rep.append("| building | levels before | after |")
    rep.append("|---|---:|---:|")
    for b in sorted({k[0] for k in stats}):
        rep.append(f"| {b.replace('building_', '')} | {stats[(b, 'before')]} | {stats[(b, 'after')]} |")
    rep.append("")
    rep.append(f"Company floor (cwp_company_scale, {n_floor} levels) on output-equivalent levels (national levels x f):")
    rep.append("")
    rep.append("| company | owner | building | levels before | after | after x f | verdict |")
    rep.append("|---|---|---|---:|---:|---:|---|")
    for comp, o, b, bef, aft, eq, v in sorted(floor, key=lambda t: (t[6] == "keeps", t[2], t[0], t[1])):
        rep.append(f"| {comp} | {o} | {b.replace('building_', '')} | {bef} | {aft} | {eq:.2f} | {v} |")
    rep.append("")
    small = sorted((k, v) for k, v in grants.items() if v < n_floor)
    rep.append(f"Company grants under {n_floor} levels after the rescale (grant = max(1, round(old / f))): "
               + (", ".join(f"{c} {t} {st} {b.replace('building_', '')} {v}" for (t, st, b, c), v in small) or "none"))
    rep.append("")
    rep += [f"- {x}" for x in log]
    out = "\n".join(rep)
    if args.report:
        open(args.report, "w").write(out + "\n")
    print(out)
    return 0
