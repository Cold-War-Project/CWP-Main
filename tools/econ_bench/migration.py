"""Migration measures from a run's saves (shared: popmon uses it, the AAR tool can import it).

Two measures, both per country tag, summed over the save-to-save intervals of a run:

(c) PRIMARY, stock-based (`stock_flows`, `window`): the change in the stock of people living outside their culture's home, with
    each culture's own natural growth taken out. Between two consecutive saves, over the states whose owner tag is the same
    in both saves (annexation, secession and border changes move stock without migration, so those states are left out of
    every figure):
      - foreign stock of host D: pops in D's states whose culture heritage is not one of D's primary heritages, and whose
        culture is not a HOMELAND culture of that state (common/history/states `add_homeland`; a long-resident minority is not
        an immigrant);
      - natural growth is taken out PER CULTURE: each culture's opening stock grows at that culture's own rate r_k, the growth of
        the stock of k in the countries where k is a primary culture (that is the best available natural rate, it contains
        the culture's own assimilation and emigration, and it removes the differential growth between a minority and its host).
        Fallbacks when the culture's home countries hold under 100,000 people or under half of the culture's stock: the culture's
        growth over all hosts together (it shows only movement between hosts), then its heritage's home growth, then the world's growth. The save
        has no births or deaths per country, state or pop (only a pop's `partial_growth_wa`/`partial_growth_dn`
        accumulators). popmon's derived birth and death rates are NOT used: their residual against observed change is
        +-15-37M a decade for the PRC, which has no migration;
      - immigration(D)[k] = foreign_stock_1[k] - foreign_stock_0[k] * (1 + r_k);   this is the origin culture -> destination
        table, exact per culture;
      - emigration: the immigration of culture k into all hosts is attributed to the countries that hold k as a PRIMARY culture,
        split by their home stock of k; if no country holds k, to the countries holding its heritage as primary, split by
        their home stock of the heritage; if none, it is counted as unattributed. Attributing by culture (not heritage) keeps
        Brazil out of a Mexican outflow although every Latin American country shares one heritage group;
      - net(C) = immigration(C) - emigration(C).
    Confounds that remain, in the figures: assimilation and culture conversion (a foreign pop converting to the host culture
    shrinks the foreign stock, so immigration is understated; r_k contains the origin's own conversions); a change of the
    country's primary cultures between two saves (`primary_changed`; the opening set is used at both ends); a minority that is
    not a recorded homeland of its state and grows or converts differently from its home stock; a culture with no home stock
    (its r_k falls back to the heritage or the world); stock held in states that were annexed and lost again in the same gap.
    A pop id can be merged or split, so only culture-by-state totals are compared, never single pops.
    Validation on b722 is in docs/agents/areas/population-monitor.md.

(b) CROSS-CHECK ONLY (`weekly_flows`): weekly net rate (in - out, from `last_week_pop_migration_statistics`) at the two ends of
    each interval, averaged, times the weeks in the interval. A save keeps one week; bursts shorter than the gap between saves
    (about 3-6 months here) are invisible, and a burst week caught at one end is multiplied across the whole gap. It overshoots
    (b722 1970-90: ITA +27.8M against +14-17M, MEX -31M against about -8M). Never read it as truth.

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
  - Culture heritage and homelands come from `load_game_data()`, which reads common/cultures and common/history/states. It raises
    when the data is missing or empty. Pass `sha=<the run's build commit>` and `repo=<a git checkout>` to read them with `git show` (the
    right data for that build), or `culture_dir=<common/cultures>` (with `common/history/states` as its sibling `../history/states`), or
    export those two folders next to tools/econ_bench. With nothing passed it reads the checkout that holds this module.
  - `window()` and `stock_series()` rebuild the per-gap series each call; compute `stock_series(scans, gd)` and `weekly_flows(scans)` once
    and pass them as `series=` and `weekly=`.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from .save import db_entries, field, fnum, read_text, sub_block, top_section

SCHEMA = 2
LAST_WEEK_BLOCK = "last_week_pop_migration_statistics"   # the completed previous week; NOT "pop_migration_statistics" (current partial week)
REPO_ROOT = Path(__file__).resolve().parents[2]
CULTURE_SUBDIR, HOMELAND_SUBDIR = "common/cultures", "common/history/states"
DAYS_PER_YEAR = 365.25
MIN_HOME_STOCK = 100_000      # a culture's own growth needs at least this many people at home, else the heritage or the world rate is used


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


def load_game_data(repo: Path | str | None = None, sha: str | None = None, culture_dir: Path | str | None = None) -> dict:
    """-> {"her": {culture: heritage}, "homelands": {state region: {cultures}}}. Raises when either is empty.

    sha (with repo, default: the checkout holding this module): read common/cultures and common/history/states of that commit with `git show`.
    culture_dir: a folder of culture files (common/cultures); homelands are read from the sibling ../history/states.
    Neither: the checkout holding this module."""
    her, homelands = {}, {}
    if sha:
        repo = Path(repo) if repo else REPO_ROOT
        names = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", sha, "--", CULTURE_SUBDIR, HOMELAND_SUBDIR],
                               capture_output=True, text=True, check=True).stdout.split("\n")
        for n in filter(None, names):
            if not n.endswith(".txt"):
                continue
            txt = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:{n}"], capture_output=True, text=True, check=True).stdout.lstrip("\ufeff")
            (_parse_heritage if n.startswith(CULTURE_SUBDIR) else _parse_homelands)(txt, her if n.startswith(CULTURE_SUBDIR) else homelands)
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
    if not homelands:
        raise ValueError("migration: no state homeland data found (common/history/states `add_homeland` missing)")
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
    return {"schema": SCHEMA, "date": date, "owner": owner, "region": region, "stock": stock, "primary": primary,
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
    Path(dest).write_text(json.dumps(d, separators=(",", ":")))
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
    return sorted(out, key=lambda s: _dnum(s["date"]))


# ----------------------------------------------------------------------------------------------------------------
# (c) stock-based flows
# ----------------------------------------------------------------------------------------------------------------

def stock_flows(s0: dict, s1: dict, gd: dict) -> dict:
    """Stock-based net migration per tag over one save interval. -> {tag: {...}}. See the module docstring for the method."""
    her, homelands = gd["her"], gd["homelands"]
    stable = {sid: t for sid, t in s0["owner"].items() if s1["owner"].get(sid) == t}
    prim = {t: set(c) for t, c in s0["primary"].items() if c}

    def stocks(s):
        tot, nat, pop = {}, {}, {}      # tag -> {culture: n}: all, and the part that is homeland of its state; tag -> total
        for sid, cs in s["stock"].items():
            tag = stable.get(sid)
            if tag is None:
                continue
            hl = homelands.get(s0["region"].get(sid, ""), ())
            a, b = tot.setdefault(tag, {}), nat.setdefault(tag, {})
            for cul, n in cs.items():
                a[cul] = a.get(cul, 0) + n
                pop[tag] = pop.get(tag, 0) + n
                if cul in hl:
                    b[cul] = b.get(cul, 0) + n
        return tot, nat, pop
    t0, n0, p0 = stocks(s0)
    t1, n1, p1 = stocks(s1)
    world = sum(p1.values()) / sum(p0.values()) - 1 if sum(p0.values()) else 0.0
    # each culture's own growth: its stock in the countries that hold it as a primary culture
    home0, home1, her0, her1 = {}, {}, {}, {}
    for tag, cs in prim.items():
        for cul in cs:
            a, b = t0.get(tag, {}).get(cul, 0), t1.get(tag, {}).get(cul, 0)
            home0[cul] = home0.get(cul, 0) + a
            home1[cul] = home1.get(cul, 0) + b
            h = her.get(cul, cul)
            her0[h] = her0.get(h, 0) + a
            her1[h] = her1.get(h, 0) + b

    cw0, cw1 = {}, {}       # the culture's stock over all stable states of the world
    for tag, cs in t0.items():
        for cul, n in cs.items():
            cw0[cul] = cw0.get(cul, 0) + n
    for tag, cs in t1.items():
        for cul, n in cs.items():
            cw1[cul] = cw1.get(cul, 0) + n

    def rate(cul):
        """(growth, source). Home growth when the home countries hold at least half of the culture's people (a tiny home next to a large
        diaspora, e.g. Liberia and the Afro-Americans of the USA, says nothing about the diaspora); else the culture's growth over
        every host together (it can only show movement between hosts, never into or out of the world); else its heritage's home growth;
        else the growth of the whole world's population."""
        if home0.get(cul, 0) >= MIN_HOME_STOCK and home0[cul] >= 0.5 * cw0.get(cul, 0):
            return home1[cul] / home0[cul] - 1, "home"
        if cw0.get(cul, 0) >= MIN_HOME_STOCK:
            return cw1.get(cul, 0) / cw0[cul] - 1, "culture-world"
        h = her.get(cul, cul)
        if her0.get(h, 0) >= MIN_HOME_STOCK:
            return her1[h] / her0[h] - 1, "heritage"
        return world, "world"
    rates = {}
    out = {}
    for tag, cs in prim.items():
        if tag not in t0 or tag not in s1["primary"]:
            continue
        ph = {her.get(c, c) for c in cs}
        by_cult, fb = {}, 0
        a0, a1, na0, na1 = t0[tag], t1.get(tag, {}), n0.get(tag, {}), n1.get(tag, {})
        for cul in set(a0) | set(a1):
            if her.get(cul, cul) in ph:
                continue
            r = rates.get(cul)
            if r is None:
                r = rates[cul] = rate(cul)
            f0, f1 = a0.get(cul, 0) - na0.get(cul, 0), a1.get(cul, 0) - na1.get(cul, 0)
            d = f1 - f0 * (1 + r[0])
            if d:
                by_cult[cul] = d
        home_p0 = sum(n for c, n in a0.items() if her.get(c, c) in ph)
        out[tag] = {"imm": sum(by_cult.values()), "emig": 0.0, "pop0": p0.get(tag, 0), "pop1": p1.get(tag, 0), "home0": home_p0,
                    "by_culture": by_cult, "primary_changed": sorted(cs) != sorted(s1["primary"].get(tag, [])),
                    "states": sum(1 for t in stable.values() if t == tag)}
    # emigration: each culture's net inflow into all hosts goes to the countries holding it as primary (by home stock), else its heritage
    flow = {}
    for f in out.values():
        for cul, d in f["by_culture"].items():
            flow[cul] = flow.get(cul, 0.0) + d
    unattributed = 0.0
    for cul, d in flow.items():
        owners = {t: t0.get(t, {}).get(cul, 0) for t in out if cul in prim[t]}
        if not sum(owners.values()):
            h = her.get(cul, cul)
            owners = {t: sum(n for c, n in t0.get(t, {}).items() if her.get(c, c) == h) for t in out if any(her.get(c, c) == h for c in prim[t])}
        tot = sum(owners.values())
        if not tot:
            unattributed += d
            continue
        for t, w in owners.items():
            out[t]["emig"] += d * w / tot
    for f in out.values():
        f["net"] = f["imm"] - f["emig"]
    out["_unattributed"] = {"imm": 0.0, "emig": 0.0, "net": 0.0, "unattributed": unattributed, "by_culture": {}, "primary_changed": False,
                            "pop0": 0, "pop1": 0, "home0": 0, "states": 0}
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
    r = {"c_net": 0.0, "c_imm": 0.0, "c_emig": 0.0, "b_net": 0.0, "years": 0.0, "origin": {}, "intervals": 0, "primary_changed": False}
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
                r["primary_changed"] |= f["primary_changed"]
                for cul, n in f["by_culture"].items():
                    r["origin"][cul] = r["origin"].get(cul, 0.0) + n
            r["b_net"] += wk.get(t, 0.0)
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
