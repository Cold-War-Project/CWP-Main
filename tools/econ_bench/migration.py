"""Migration measures from a run's saves (shared: popmon uses it, the AAR tool can import it).

Two measures, both per country tag, summed over the save-to-save intervals of a run:

(c) PRIMARY, stock-based (`stock_flows`, `window`): the change in the stock of people living outside their culture's home, with
    the host's natural growth taken out. Between two consecutive saves, over the states whose owner tag is the same in both
    saves (annexation, secession and border changes move stock without migration, so those states are left out of every figure):
      - foreign stock of host D: pops in D's states whose culture heritage is not one of D's primary heritages, and whose
        culture is not a HOMELAND culture of that state (the save's `cultures[].core_states`; a long-resident minority is not an
        immigrant). Moves between cultures of one heritage group are invisible by design (inside Latin America, Arab states to
        the Gulf, German-speaking states);
      - natural growth follows LOCATION, not culture: each foreign culture's opening stock grows at the growth of the host's own
        (primary-heritage) stock in the same states (Cantonese in Indonesia grew 32% while Cantonese worldwide grew 9%; a
        culture's home rate would also contain the origin's own emigration, charging it twice). Fallbacks: the host's own-heritage
        growth over the whole host (when that stock is at least 100,000 and a fifth of the host), then the host's total
        growth, then the world's. The save has no births or deaths per country, state or pop (only a pop's
        `partial_growth_wa`/`partial_growth_dn` accumulators). popmon's derived birth and death rates are NOT used: their residual
        against observed change is +-15-37M a decade for the PRC, which has no migration;
      - flow(D)[k] = foreign_stock_1[k] - foreign_stock_0[k] * (1 + host rate). A flow above a noise floor (1,000 people) is an INFLOW; a flow below minus the floor is ASSIMILATION/RETURN (the foreign stock shrank
        against the host's growth: conversion into the host culture, or people leaving). Assimilation is reported per host (`assim`)
        and is NOT netted into the host's immigration nor into any origin's emigration: arrived people who convert have still
        arrived, and a shrinking stock cannot be told apart from conversion. Flows inside the floor are noise and net in as they are.
        The floor matters (b722 arrivals 1946-91, 1,000 vs 10,000 people: USA 11.2/9.6, FRA 14.2/11.8, RUS 6.5/1.75, HND -0.1/-1.5M);
      - moves inside a culture's HOMELAND are not arrivals: per (host, culture), arrivals = min(change outside the homeland states,
        max(that change + change inside the homeland states, 0)), both grown at the same rate (Uighurs moving inside China, Japanese
        from Ryukyu, Puerto Ricans). Colony-to-metropole moves inside one tag disappear under this rule too;
      - immigration(D) = inflows + noise, by culture (the origin culture -> destination table, exact);
      - emigration: the inflows of culture k into all hosts are attributed to the countries that hold k as a PRIMARY culture,
        split by their home stock of k; if no country holds k, to the countries holding its heritage as primary (split by home
        stock of the heritage); if a country holds k but has no stable states in the gap, the flow is unattributed (no heritage
        fallback). A holder is charged at most 25% of its home stock of the culture per gap (never binds on b722); the excess,
        and everything with no holder, goes to `_unattributed`. Attributing by culture (not heritage) keeps Brazil out of a Mexican
        outflow although every Latin American country shares one heritage group;
      - the figure = arrivals(C) - attributed departures(C): assimilation and returns are NOT netted, so it is not net migration.
        popmon flags a window above 30% of the country's people (`big`; a single decade rarely is real, a long run can be).
    Confounds that remain, in the figures: return migration reads as assimilation and is missing from the net; a change of the
    country's primary cultures between two saves (`primary_changed`; the opening set is used at both ends); a minority that is
    not a recorded homeland and converts or grows differently from the host's own stock; a decline inside a homeland that is not an
    internal move (the homeland rule cuts it anyway: Japanese in the USA fall in Ryukyu, which can be returns to Japan, and the cut
    removes the matching rise elsewhere in the host); a culture with no home holder (its emigration is
    unattributed); stock held in states that changed owner twice inside a gap. A pop id can be merged or split, so only
    culture-by-state totals are compared, never single pops. Validation on b722 is in docs/agents/areas/population-monitor.md.

(b) CROSS-CHECK ONLY (`weekly_flows`): weekly net rate (in - out, from `last_week_pop_migration_statistics`) at the two ends of
    each interval, averaged, times the weeks in the interval. A save keeps one week; bursts shorter than the gap between saves
    (about 3-6 months here) are invisible, and a burst week caught at one end is multiplied across the whole gap. It overshoots
    (b722 1970-90: ITA +27.8M against +15.3M stock-based, MEX -31M against -9.6M). Never read it as truth.

WHICH BLOCK IS THE LAST WEEK (checked on b722, 101 saves):
  `last_week_pop_migration_statistics` is the completed previous week: present in ~70% of states in every save (500-555 of ~760;
  the states that had flow), same layout, immigration and emigration totals equal world-wide, totals vary smoothly (120-200k a
  week, waves of 400-800k).
  `pop_migration_statistics` (no prefix) is the CURRENT week as far as the game has got: it looks like a subset of states, each
  holding a full week's figure, and the subset grows during the week. Its coverage swings between 0 and nearly all states from
  save to save (0 states in 1959.5, 1965.8, 1988.1; 46-62 in 1972.11, 1984.7, 1986.2, 1989.5; 440-480 in 1967.7, 1974.9, 1976.6,
  1991.3), its world total is a fraction of the last-week total when coverage is low and about the same when it is high (it can
  exceed it, e.g. 1977.10.1), and the two blocks are almost never identical in a state. So the unprefixed block cannot give a national
  weekly flow; the old popmon read it and missed the waves. Read `last_week_pop_migration_statistics`. The exact reset rule was not
  found; there is no date or tick field in either block.

USING IT FROM ANOTHER TOOL (the AAR tool):
  - scan_run() spawns worker processes: call it from a `if __name__ == "__main__":` guard.
  - Homelands come from the saves themselves (`cultures[].core_states`, stored by scan_save). Culture HERITAGE is not in the save: it
    comes from `load_game_data()`, which reads common/cultures and raises when it is missing or empty. Pass `sha=<the run's build
    commit>` and `repo=<a git checkout>` to read it with `git show` (the right data for that build), or `culture_dir=<common/cultures>`,
    or export common/cultures next to tools/econ_bench (the AAR tool's popmon_tree() exports only tools/econ_bench, so it must pass
    one of these). With nothing passed it reads the checkout that holds this module. Call it BEFORE the slow scan.
  - `window()` and `stock_series()` rebuild the per-gap series each call; compute `stock_series(scans, gd)` and `weekly_flows(scans)` once
    and pass them as `series=` and `weekly=`.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from .save import db_entries, field, fnum, read_text, sub_block, top_section

SCHEMA = 3
LAST_WEEK_BLOCK = "last_week_pop_migration_statistics"   # the completed previous week; NOT "pop_migration_statistics" (current partial week)
REPO_ROOT = Path(__file__).resolve().parents[2]
CULTURE_SUBDIR, HOMELAND_SUBDIR = "common/cultures", "common/history/states"
DAYS_PER_YEAR = 365.25
MIN_OWN_STOCK = 100_000       # a host's own-heritage growth needs at least this many people (and a fifth of the host), else its total growth
MIN_LOCAL_STOCK = 50_000      # the own-heritage stock in a culture's own states needs at least this many people, else the host-wide rate
FLOOR = 1000.0               # a culture's flow inside this many people (and NOISE_SHARE of the host) is noise and nets in as it is
NOISE_SHARE = 0.0             # flows inside max(1,000, this share of the host's people) are noise and net in as they are. 0: a share above
                              # 0.0001 lets many small, systematic shrinkages (older minorities assimilating) net in and drive hosts negative
CHARGE_CAP = 0.25             # a holder is charged at most this share of its home stock of a culture per gap


# ----------------------------------------------------------------------------------------------------------------
# game data: heritage and homelands
# ----------------------------------------------------------------------------------------------------------------

def _parse_heritage(text: str, out: dict) -> None:
    cur = None
    for line in text.splitlines():
        m = re.match(r"^(\w+)\s*=\s*\{", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^\s+heritage\s*=\s*(\w+)", line)
        if m and cur:
            out[cur] = m.group(1)


def _parse_homelands(text: str, out: dict) -> None:
    cur = None
    for line in text.splitlines():
        m = re.match(r"^\s*s:(\w+)\s*=\s*\{", line)
        if m:
            cur = m.group(1)
            continue
        m = re.search(r"add_homeland\s*=\s*cu:(\w+)", line)
        if m and cur:
            out.setdefault(cur, set()).add(m.group(1))


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if r.returncode:
        raise RuntimeError(f"migration: git {' '.join(args)} failed in {repo}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8-sig", "replace")


def load_game_data(repo: Path | str | None = None, sha: str | None = None, culture_dir: Path | str | None = None) -> dict:
    """-> {"her": {culture: heritage}, "homelands": {state region: {cultures}}}. Raises when the heritage data is missing or empty.

    Heritage is needed (the save does not carry it). Homelands are only a fallback for scans without `core` (the saves' own
    `cultures[].core_states` are used first), so an empty homeland map is not an error.
    sha (with repo, default: the checkout holding this module; a subdirectory of a repo is fine): read common/cultures and
    common/history/states of that commit with `git show`. culture_dir: a folder of culture files (common/cultures); the sibling
    ../history/states is read for homelands if present. Neither: the checkout holding this module."""
    her, homelands = {}, {}
    if sha:
        top = Path(_git(Path(repo) if repo else REPO_ROOT, "rev-parse", "--show-toplevel").strip())
        for n in filter(None, _git(top, "ls-tree", "-r", "--name-only", sha, "--", CULTURE_SUBDIR, HOMELAND_SUBDIR).split("\n")):
            if n.endswith(".txt"):
                txt = _git(top, "show", f"{sha}:{n}")
                if n.startswith(CULTURE_SUBDIR):
                    _parse_heritage(txt, her)
                else:
                    _parse_homelands(txt, homelands)
    else:
        cdir = Path(culture_dir) if culture_dir else Path(repo or REPO_ROOT) / CULTURE_SUBDIR
        hdir = cdir.parent / "history" / "states"
        if not cdir.is_dir():
            raise FileNotFoundError(f"migration: culture folder {cdir} not found (pass sha=, culture_dir= or export common/cultures)")
        for f in sorted(cdir.glob("*.txt")):
            _parse_heritage(f.read_text(encoding="utf-8-sig", errors="replace"), her)
        for f in sorted(hdir.glob("*.txt")) if hdir.is_dir() else []:
            _parse_homelands(f.read_text(encoding="utf-8-sig", errors="replace"), homelands)
    if not her:
        raise ValueError("migration: no culture heritage data found (common/cultures empty or unreadable)")
    return {"her": her, "homelands": homelands}


def heritage_map(culture_dir: Path | str | None = None) -> dict:
    """{culture: heritage} only (see load_game_data)."""
    return load_game_data(culture_dir=culture_dir)["her"]


# ----------------------------------------------------------------------------------------------------------------
# reading saves
# ----------------------------------------------------------------------------------------------------------------

def scan_save(path: str, text: str | None = None) -> dict:
    """Compact migration scan of one save: owner and region by state, pops by (state, culture), primary cultures, weekly blocks per tag.
    A tag that exists twice in a save (a split country keeps its tag) gets the union of its primary cultures."""
    text = text if text is not None else read_text(path)
    date = re.search(r"^date=([\d.]+)", text, re.M).group(1)
    cname = {i: field(b, "type") for i, b in db_entries(top_section(text, "cultures")) if field(b, "type")}
    tag_of = {}
    primary = {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        tag = field(b, "definition")
        if not tag:
            continue
        tag_of[cid] = tag
        cul = re.search(r"\n\tcultures=\{([^}]*)\}", b)
        names = [cname.get(x, x) for x in (cul.group(1).split() if cul else [])]
        primary[tag] = sorted(set(primary.get(tag, [])) | set(names))
    core = {}        # culture -> its homeland state regions (`cultures[].core_states`; script-added homelands included)
    for _, b in db_entries(top_section(text, "cultures")):
        t, cs = field(b, "type"), re.search(r"\n\tcore_states=\{([^}]*)\}", b)
        if t and cs:
            core[t] = sorted(cs.group(1).split())
    owner, region = {}, {}
    weekly = {}      # tag -> [in, out] of the last completed week
    partial = {}     # tag -> [in, out] of the current (partial) week, kept only to document the block difference
    for sid, b in db_entries(top_section(text, "states")):
        tag = tag_of.get(field(b, "country"))
        if not tag:
            continue
        owner[sid] = tag
        region[sid] = field(b, "region") or ""
        for blk, dst in ((LAST_WEEK_BLOCK, weekly), ("pop_migration_statistics", partial)):
            x = sub_block(b, blk)
            if x:
                v = dst.setdefault(tag, [0.0, 0.0])
                v[0] += fnum(x, "weekly_immigration", 2)
                v[1] += fnum(x, "weekly_emigration", 2)
    p0 = text.index("\npops={")
    p1 = text.index("\ncountry_manager={", p0)
    stock = {}
    loc, wf, dp = None, 0, 0
    for line in text[p0:p1].split("\n"):
        c0 = line[:1]
        if c0 == "\t":
            if line[1:2] == "\t":
                continue
            if line.startswith("\tworkforce="):
                wf = int(line[11:])
            elif line.startswith("\tdependents="):
                dp = int(line[12:])
            elif line.startswith("\tlocation="):
                loc = line[10:]
            elif line.startswith("\tculture="):
                d = stock.setdefault(loc, {})
                k = cname.get(line[9:], line[9:])
                d[k] = d.get(k, 0) + wf + dp
        elif c0.isdigit() and line.endswith("={"):
            wf = dp = 0
    return {"schema": SCHEMA, "date": date, "owner": owner, "region": region, "core": core, "stock": stock, "primary": primary,
            "weekly": weekly, "partial": partial}


def _src_info(p: Path) -> dict:
    st = p.stat()
    return {"path": str(p), "size": st.st_size, "mtime": int(st.st_mtime)}


def _work(args):
    path, dest = args
    try:
        d = scan_save(path)
        d["src"] = _src_info(Path(path))
    except Exception as e:  # one bad save must not lose the run
        print(f"  {Path(path).name}: FAILED {type(e).__name__}: {e}", file=sys.stderr)
        return dest, None
    tmp = f"{dest}.{os.getpid()}.tmp"       # atomic: a killed run leaves no half-written cache file
    Path(tmp).write_text(json.dumps(d, separators=(",", ":")))
    os.replace(tmp, dest)
    return dest, d


def _dnum(date: str) -> float:
    y, m, d = (int(x) for x in date.split("."))
    return y * DAYS_PER_YEAR + (m - 1) * 30.4375 + d


def scan_run(saves_dir: Path, cache: Path, jobs: int = 1, log=print) -> list:
    """Scan every save of a run (cached as JSON in `cache`, one file per save file name, verified against the save's path, size and mtime);
    -> scans sorted by date. Uses worker processes when jobs > 1: call from a `__main__` guard. If both X.v3 and X.v3.zst exist, the .zst
    one is used (a save is one date)."""
    chosen = {}
    for p in sorted(Path(saves_dir).glob("*.v3*")):
        stem = p.name.split(".v3")[0]
        if stem not in chosen or p.name.endswith(".zst"):
            chosen[stem] = p
    cache.mkdir(parents=True, exist_ok=True)
    out, todo = [], []
    for stem, p in chosen.items():
        f = cache / f"{p.name}.migration.json"
        d = None
        if f.exists():
            try:
                d = json.loads(f.read_text())
            except ValueError:
                d = None
        if d and d.get("schema") == SCHEMA and d.get("src") == _src_info(p):
            out.append(d)
        else:
            todo.append((str(p), str(f)))
    log(f"migration scan: {len(chosen)} saves, {len(todo)} to read")
    if todo:
        if jobs > 1:
            import multiprocessing as mp
            with mp.get_context("spawn").Pool(jobs, maxtasksperchild=4) as pool:
                for dest, d in pool.imap_unordered(_work, todo):
                    if d:
                        out.append(d)
        else:
            for t in todo:
                dest, d = _work(t)
                if d:
                    out.append(d)
    if len(out) < len(chosen):
        got = {d["src"]["path"] for d in out}
        log(f"migration scan WARNING: {len(out)} of {len(chosen)} saves scanned. A missing save merges its two neighbouring gaps into one longer gap "
            "(the stock measure still works; the weekly cross-check loses a sample); a window loses data only when the missing save is its boundary: "
            + ", ".join(sorted(Path(p).name for p in map(str, chosen.values()) if p not in got)))
    return sorted(out, key=lambda s: _dnum(s["date"]))


# ----------------------------------------------------------------------------------------------------------------
# (c) stock-based flows
# ----------------------------------------------------------------------------------------------------------------

def stock_flows(s0: dict, s1: dict, gd: dict) -> dict:
    """Stock-based arrivals minus attributed departures per tag over one save interval (assimilation and returns not netted). -> {tag: {...}}. See the module docstring for the method."""
    her = gd["her"]
    # homelands: the saves' own core_states (both ends, so a state is exempt at both or neither); the history files only as a fallback
    hl = {}
    for sc in (s0, s1):
        for cul, regs in (sc.get("core") or {}).items():
            for r in regs:
                hl.setdefault(r, set()).add(cul)
    if not hl:
        hl = gd.get("homelands") or {}
    stable = {sid: t for sid, t in s0["owner"].items() if s1["owner"].get(sid) == t}
    prim = {t: set(c) for t, c in s0["primary"].items() if c}
    ph = {t: {her.get(c, c) for c in cs} for t, cs in prim.items()}
    by_tag = {}                 # tag -> [sid]
    for sid, t in stable.items():
        by_tag.setdefault(t, []).append(sid)
    world0 = world1 = 0
    for sc, w in ((s0, 0), (s1, 1)):
        n = sum(sum(sc["stock"].get(sid, {}).values()) for sid in stable)
        if w == 0:
            world0 = n
        else:
            world1 = n
    world = world1 / world0 - 1 if world0 else 0.0
    out = {}
    flows = {}                  # culture -> {tag: inflow above the floor}
    for tag, sids in by_tag.items():
        if tag not in prim or tag not in s1["primary"]:
            continue
        P = ph[tag]
        own0, own1, pop0, pop1 = {}, {}, 0, 0
        f0, f1 = {}, {}         # culture -> {sid: foreign stock excluding homeland of that state}
        hm0, hm1 = {}, {}       # culture -> its stock in states where it is a homeland culture (foreign heritage only)
        for sid in sids:
            reg = hl.get(s0["region"].get(sid, ""), ())
            for sc, own, f, hm in ((s0, own0, f0, hm0), (s1, own1, f1, hm1)):
                o = 0
                for cul, n in sc["stock"].get(sid, {}).items():
                    if her.get(cul, cul) in P:
                        o += n
                    elif cul not in reg:
                        f.setdefault(cul, {})[sid] = f.get(cul, {}).get(sid, 0) + n
                    else:
                        hm[cul] = hm.get(cul, 0) + n
                own[sid] = o
            pop0 += sum(s0["stock"].get(sid, {}).values())
            pop1 += sum(s1["stock"].get(sid, {}).values())
        o0, o1 = sum(own0.values()), sum(own1.values())
        if o0 >= MIN_OWN_STOCK and o0 >= 0.2 * pop0:
            host = o1 / o0 - 1
        elif pop0:
            host = pop1 / pop0 - 1
        else:
            host = world
        floor = max(FLOOR, NOISE_SHARE * pop0)
        inflow, assim, noise = {}, 0.0, 0.0
        assim_c = {}
        for cul in set(f0) | set(f1):
            a, b = f0.get(cul, {}), f1.get(cul, {})
            sset = set(a) | set(b)
            l0, l1 = sum(own0[x] for x in sset), sum(own1[x] for x in sset)
            r = l1 / l0 - 1 if l0 >= MIN_LOCAL_STOCK else host
            d = sum(b.values()) - sum(a.values()) * (1 + r)
            # internal moves: people leaving the culture's homeland states inside the host for other states of the host are not arrivals
            d_home = hm1.get(cul, 0) - hm0.get(cul, 0) * (1 + r)
            if d > 0:
                d = min(d, max(d + d_home, 0.0))
            if d > floor:
                inflow[cul] = d
                flows.setdefault(cul, {})[tag] = d
            elif d < -floor:
                assim += d
                assim_c[cul] = d
            else:
                noise += d
        out[tag] = {"imm": sum(inflow.values()) + noise, "emig": 0.0, "assim": assim, "noise": noise, "host_rate": host,
                    "pop0": pop0, "pop1": pop1, "by_culture": dict(inflow), "assim_by_culture": assim_c,
                    "primary_changed": sorted(prim[tag]) != sorted(s1["primary"].get(tag, [])), "states": len(sids)}

    def home(tag, cul):
        return sum(sc_n for sid in by_tag.get(tag, ()) for c, sc_n in s0["stock"].get(sid, {}).items() if c == cul)
    # emigration: each culture's inflows into all hosts go to the countries holding it as primary, by home stock (capped), else its heritage
    homestock = {}
    unattributed = 0.0
    why = {"no_holder": 0.0, "holder_absent": 0.0, "capped": 0.0}
    for cul, per_host in flows.items():
        total = sum(per_host.values())
        owners = {}
        for t in out:
            if cul in prim[t]:
                k = (t, cul)
                if k not in homestock:
                    homestock[k] = home(t, cul)
                owners[t] = homestock[k]
        if not sum(owners.values()) and any(cul in c for c in prim.values()):
            unattributed += total      # a country holds the culture but has no stable states in this gap: no heritage fallback
            why["holder_absent"] += total
            continue
        if not sum(owners.values()):
            h = her.get(cul, cul)
            owners = {}
            for t in out:
                if h in ph[t]:
                    owners[t] = sum(n for sid in by_tag.get(t, ()) for c, n in s0["stock"].get(sid, {}).items() if her.get(c, c) == h)
        tot = sum(owners.values())
        if not tot:
            unattributed += total
            why["no_holder"] += total
            continue
        for t, w in owners.items():
            charge = total * w / tot
            cap = CHARGE_CAP * w
            if charge > cap:
                unattributed += charge - cap
                why["capped"] += charge - cap
                charge = cap
            out[t]["emig"] += charge
    for f in out.values():
        f["net"] = f["imm"] - f["emig"]
    out["_unattributed"] = {"imm": 0.0, "emig": 0.0, "net": 0.0, "assim": 0.0, "noise": 0.0, "unattributed": unattributed, "why": why, "by_culture": {},
                            "assim_by_culture": {}, "primary_changed": False, "pop0": 0, "pop1": 0, "states": 0, "host_rate": 0.0}
    return out


def stock_series(scans: list, gd: dict) -> list:
    """[(date0, date1, years, {tag: flows})] over consecutive saves."""
    return [(a["date"], b["date"], (_dnum(b["date"]) - _dnum(a["date"])) / DAYS_PER_YEAR, stock_flows(a, b, gd))
            for a, b in zip(scans, scans[1:])]


# ----------------------------------------------------------------------------------------------------------------
# (b) weekly-rate cross-check
# ----------------------------------------------------------------------------------------------------------------

def weekly_flows(scans: list) -> list:
    """[(date0, date1, {tag: net})]: mean of the two ends' last-week net (in - out) times the weeks in the gap. CROSS-CHECK ONLY:
    one week per save, bursts shorter than the gap are invisible, a burst week at one end is multiplied across the gap."""
    out = []
    for a, b in zip(scans, scans[1:]):
        weeks = (_dnum(b["date"]) - _dnum(a["date"])) / 7.0
        res = {}
        for tag in set(a["weekly"]) | set(b["weekly"]):
            ra = a["weekly"].get(tag, [0.0, 0.0])
            rb = b["weekly"].get(tag, [0.0, 0.0])
            res[tag] = ((ra[0] - ra[1]) + (rb[0] - rb[1])) / 2 * weeks
        out.append((a["date"], b["date"], res))
    return out


# ----------------------------------------------------------------------------------------------------------------
# windows and entities
# ----------------------------------------------------------------------------------------------------------------

def window(scans: list, tags: list, date0: str, date1: str, gd: dict | None = None, series=None, weekly=None) -> dict:
    """Sum the intervals lying inside [date0, date1] for the countries `tags`. -> c_net, c_imm, c_emig, b_net (people), years,
    `origin` = immigration by culture. `series` / `weekly` are rebuilt on every call unless passed (build them once with
    stock_series(scans, gd) and weekly_flows(scans))."""
    series = series if series is not None else stock_series(scans, gd or load_game_data())
    weekly = weekly if weekly is not None else weekly_flows(scans)
    lo, hi = _dnum(date0) - 0.5, _dnum(date1) + 0.5
    r = {"c_net": 0.0, "c_imm": 0.0, "c_emig": 0.0, "c_assim": 0.0, "unattributed": 0.0, "b_net": 0.0, "years": 0.0, "origin": {}, "intervals": 0, "primary_changed": False}
    for (d0, d1, yrs, fl), (_, _, wk) in zip(series, weekly):
        if _dnum(d0) < lo or _dnum(d1) > hi:
            continue
        r["intervals"] += 1
        r["years"] += yrs
        for t in tags:
            f = fl.get(t)
            if f:
                r["c_net"] += f["net"]
                r["c_imm"] += f["imm"]
                r["c_emig"] += f["emig"]
                r["c_assim"] += f["assim"]
                r["primary_changed"] |= f["primary_changed"]
                for cul, n in f["by_culture"].items():
                    r["origin"][cul] = r["origin"].get(cul, 0.0) + n
            r["b_net"] += wk.get(t, 0.0)
        r["unattributed"] += fl.get("_unattributed", {}).get("unattributed", 0.0)
    return r


def culture_stock(scan: dict, tags: list, gd: dict, heritages: set | None = None) -> dict:
    """{culture: pop} living in the states of `tags` at one save, optionally only the given heritages."""
    her = gd["her"]
    out = {}
    for sid, cs in scan["stock"].items():
        if scan["owner"].get(sid) in tags:
            for cul, n in cs.items():
                if heritages is None or her.get(cul, cul) in heritages:
                    out[cul] = out.get(cul, 0) + n
    return out
