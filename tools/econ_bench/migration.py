"""Migration measures from a run's saves (shared: popmon uses it, the AAR tool can import it).

Two measures, both per country tag, summed over the save-to-save intervals of a run:

(c) PRIMARY, stock-based (`stock_flows`, `window`): the change in the stocks of people living where their culture does not
    belong, with natural growth taken out. Between two consecutive saves, for each country C:
      - foreign stock at home: pops in C's states whose culture heritage is not one of C's primary heritages;
      - natural growth is taken out by growing each opening stock at the growth rate of C's own primary-heritage pops at home
        over the same interval (`g`). The save has no births or deaths per country, state or pop (only a pop's
        `partial_growth_wa`/`partial_growth_dn` accumulators), so this proxy is the natural-rate source. It is deliberately NOT
        popmon's derived birth/death rates: those are unreliable (their residual against observed change is +-15-37M a decade for
        the PRC, which has no migration);
      - immigration(C)[culture] = foreign_stock_1 - foreign_stock_0 * (1 + g_C)
        emigration(C) = the immigration, by the same formula with the HOST's g, of C's primary heritages into every other country
        that does not hold that heritage as primary (see stock_flows: shared-heritage hosts are not emigrant destinations, and
        a heritage shared by several origin countries is split by their home stock of it);
        net(C) = immigration - emigration.
    Cultures are grouped by HERITAGE (common/cultures `heritage =`), not single culture, so "own culture" and "foreign" are
    heritage groups. The per-culture detail of the foreign stock is kept, so Latin American cultures into ITA read directly.
    Confounds: states whose owner (tag) differs between the two saves are excluded from both stocks and from `g` (annexation,
    secession, border changes move stock without migration). Left in, and flagged or documented: assimilation and culture
    conversion (a foreign pop converting to the primary culture shrinks the foreign stock, so immigration is UNDERSTATED, and
    the converted pops inflate `g`); a change of the country's primary cultures between the saves (`primary_changed`, the
    opening set is used for both ends); natives of a different heritage (national minorities) count as foreign stock, only
    their change matters; `g` itself contains migration of the primary heritage (an emigrant leaves it lower); return
    migration of own-heritage people reads as emigration reversing.
    A pop id can be merged or split, so only the culture-by-state totals are compared, never single pops.

(b) CROSS-CHECK ONLY (`weekly_flows`): weekly net rate (in - out, from `last_week_pop_migration_statistics`) at the two ends of
    each interval, averaged, times the weeks in the interval. A save keeps one week; bursts shorter than the gap between saves
    (about 6 months here) are invisible, and a burst week caught at one end is multiplied across the whole gap. It overshoots
    (b722: ITA +29M against a 17M total gain, MEX -31M against -2M). Never read it as truth.

WHICH BLOCK IS THE LAST WEEK (checked on b722, 101 saves):
  `last_week_pop_migration_statistics` is the completed previous week: present in ~70% of states in every save (the states that
  had flow), same layout, immigration and emigration totals equal world-wide, totals vary smoothly (120-200k a week, waves 400-670k).
  `pop_migration_statistics` (no prefix) is the CURRENT week still being accumulated: its coverage swings between 0 and the full set
  of states from save to save (0 states in 1959.5, 1965.8, 1988.1; 46 in 1972.11, 1984.7, 1986.2, 1989.5; 440-480 in 1967.7, 1974.9,
  1976.6, 1991.3), its world total is a fraction of the last-week total when coverage is low and about equal when coverage is
  high, and the two blocks are almost never identical in a state. So the unprefixed block is a partial week and underestimates
  the weekly flow by an arbitrary factor (the old popmon read it and so missed waves). Read `last_week_pop_migration_statistics`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .save import db_entries, field, fnum, read_text, sub_block, top_section

SCHEMA = 1
LAST_WEEK_BLOCK = "last_week_pop_migration_statistics"   # the completed previous week; NOT "pop_migration_statistics" (current partial week)
CULTURE_DIR = Path(__file__).resolve().parents[2] / "common" / "cultures"
DAYS_PER_YEAR = 365.25


# ----------------------------------------------------------------------------------------------------------------
# reading
# ----------------------------------------------------------------------------------------------------------------

def heritage_map(culture_dir: Path = CULTURE_DIR) -> dict:
    """{culture type: heritage} from common/cultures (this checkout's definitions; a culture in a save but not here maps to itself)."""
    out = {}
    for f in sorted(culture_dir.glob("*.txt")):
        cur = None
        for line in f.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            m = re.match(r"^(\w+)\s*=\s*\{", line)
            if m:
                cur = m.group(1)
                continue
            m = re.match(r"^\s+heritage\s*=\s*(\w+)", line)
            if m and cur:
                out[cur] = m.group(1)
    return out


def scan_save(path: str, text: str | None = None) -> dict:
    """Compact migration scan of one save: owner by state, pops by (state, culture), primary cultures, weekly blocks per tag."""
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
        primary[tag] = sorted(cname.get(x, x) for x in (cul.group(1).split() if cul else []))
    owner = {}
    weekly = {}      # tag -> [in, out] of the last completed week
    partial = {}     # tag -> [in, out] of the current partial week (kept only to document the block difference)
    for sid, b in db_entries(top_section(text, "states")):
        tag = tag_of.get(field(b, "country"))
        if not tag:
            continue
        owner[sid] = tag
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
    return {"schema": SCHEMA, "date": date, "owner": owner, "stock": stock, "primary": primary, "weekly": weekly, "partial": partial}


def _work(args):
    path, dest = args
    try:
        d = scan_save(path)
    except Exception as e:  # one bad save must not lose the run
        print(f"  {Path(path).name}: FAILED {type(e).__name__}: {e}", file=sys.stderr)
        return dest, None
    Path(dest).write_text(json.dumps(d, separators=(",", ":")))
    return dest, d


def _dnum(date: str) -> float:
    y, m, d = (int(x) for x in date.split("."))
    return y * DAYS_PER_YEAR + (m - 1) * 30.4375 + d


def scan_run(saves_dir: Path, cache: Path, jobs: int = 1, log=print) -> list:
    """Scan every save of a run (cached as JSON in `cache`); -> scans sorted by date."""
    saves = sorted(Path(saves_dir).glob("*.v3*"))
    cache.mkdir(parents=True, exist_ok=True)
    out, todo = {}, []
    for p in saves:
        f = cache / f"{p.name.split('.v3')[0]}.migration.json"
        d = None
        if f.exists():
            try:
                d = json.loads(f.read_text())
            except ValueError:
                d = None
        if d and d.get("schema") == SCHEMA:
            out[str(f)] = d
        else:
            todo.append((str(p), str(f)))
    log(f"migration scan: {len(saves)} saves, {len(todo)} to read")
    if todo:
        if jobs > 1:
            import multiprocessing as mp
            with mp.get_context("spawn").Pool(jobs, maxtasksperchild=4) as pool:
                for dest, d in pool.imap_unordered(_work, todo):
                    if d:
                        out[dest] = d
        else:
            for t in todo:
                dest, d = _work(t)
                if d:
                    out[dest] = d
    return sorted(out.values(), key=lambda s: _dnum(s["date"]))


# ----------------------------------------------------------------------------------------------------------------
# (c) stock-based flows
# ----------------------------------------------------------------------------------------------------------------

def _heritage_stocks(s: dict, her: dict, stable: dict):
    """-> ({tag: {heritage: pop}} of stable states, {tag: {culture: pop}}, {heritage: world pop in stable states})."""
    by_h, by_c, world = {}, {}, {}
    for sid, cs in s["stock"].items():
        tag = stable.get(sid)
        if tag is None:
            continue
        hh, cc = by_h.setdefault(tag, {}), by_c.setdefault(tag, {})
        for cul, n in cs.items():
            h = her.get(cul, cul)
            hh[h] = hh.get(h, 0) + n
            cc[cul] = cc.get(cul, 0) + n
            world[h] = world.get(h, 0) + n
    return by_h, by_c, world


def stock_flows(s0: dict, s1: dict, her: dict) -> dict:
    """Stock-based net migration per tag over one save interval. -> {tag: {...}} (see the keys below).

    Immigration into D, by culture: foreign_stock_1[c] - foreign_stock_0[c] * (1 + g_D), c over cultures whose heritage is not
    one of D's primary heritages. Emigration from C: the immigration of the heritage groups of C's primary cultures into every
    OTHER country that does not itself hold that heritage as primary (a Mexican-heritage pop in Argentina is not an emigrant:
    Argentina holds the same heritage, and its growth is Argentine growth). Each host grows the opening stock at its own g
    (immigrants live under the host's conditions). Where several origin countries share a heritage (all Latin American settler
    countries share one), the heritage's emigration is split between them by their home stock of that heritage; that split is an
    allocation, not a measurement (the per-culture immigration into the host is exact)."""
    stable = {sid: t for sid, t in s0["owner"].items() if s1["owner"].get(sid) == t}
    h0, c0, _ = _heritage_stocks(s0, her, stable)
    h1, c1, _ = _heritage_stocks(s1, her, stable)
    out, hs_home = {}, {}
    for tag, prim in s0["primary"].items():
        if tag not in h0 or not prim or tag not in s1["primary"]:
            continue
        ph = {her.get(c, c) for c in prim}
        home0 = sum(n for h, n in h0[tag].items() if h in ph)
        home1 = sum(n for h, n in h1.get(tag, {}).items() if h in ph)
        g = home1 / home0 - 1 if home0 >= 1000 else 0.0
        tot0, tot1 = sum(h0[tag].values()), sum(h1.get(tag, {}).values())
        for_cult = {}
        cult0, cult1 = c0[tag], c1.get(tag, {})
        for cul in set(cult0) | set(cult1):
            if her.get(cul, cul) in ph:
                continue
            d = cult1.get(cul, 0) - cult0.get(cul, 0) * (1 + g)
            if d:
                for_cult[cul] = d
        out[tag] = {"imm": sum(for_cult.values()), "g": g, "home0": home0, "pop0": tot0, "pop1": tot1,
                    "foreign0": tot0 - home0, "foreign1": tot1 - home1, "ph": ph,
                    "by_culture": for_cult, "primary_changed": sorted(prim) != sorted(s1["primary"].get(tag, [])),
                    "states": sum(1 for t in stable.values() if t == tag)}
        for h in ph:
            hs_home.setdefault(h, {})[tag] = h0[tag].get(h, 0)
    emig_h, abroad0, abroad1 = {}, {}, {}
    for tag, f in out.items():
        for cul, d in f["by_culture"].items():
            h = her.get(cul, cul)
            emig_h[h] = emig_h.get(h, 0.0) + d
        for cc, bucket in ((c0[tag], abroad0), (c1.get(tag, {}), abroad1)):
            for cul, n in cc.items():
                h = her.get(cul, cul)
                if h not in f["ph"]:
                    bucket[h] = bucket.get(h, 0) + n
    for tag, f in out.items():
        emig = a0 = a1 = 0.0
        for h in f["ph"]:
            tot_home = sum(hs_home[h].values())
            share = hs_home[h][tag] / tot_home if tot_home else 0.0
            emig += emig_h.get(h, 0.0) * share
            a0 += abroad0.get(h, 0) * share
            a1 += abroad1.get(h, 0) * share
        f.pop("ph")
        f.update({"emig": emig, "net": f["imm"] - emig, "abroad0": a0, "abroad1": a1})
    return out


def stock_series(scans: list, her: dict | None = None) -> list:
    """[(date0, date1, years, {tag: flows})] over consecutive saves."""
    her = her or heritage_map()
    return [(a["date"], b["date"], (_dnum(b["date"]) - _dnum(a["date"])) / DAYS_PER_YEAR, stock_flows(a, b, her))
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

def window(scans: list, tags: list, date0: str, date1: str, her: dict | None = None, series=None, weekly=None) -> dict:
    """Sum the intervals lying inside [date0, date1] for the countries `tags`. -> c_net, c_imm, c_emig, b_net (people), years,
    by-culture immigration (`origin`), foreign/abroad stocks at the two ends, flags."""
    series = series if series is not None else stock_series(scans, her)
    weekly = weekly if weekly is not None else weekly_flows(scans)
    lo, hi = _dnum(date0) - 0.5, _dnum(date1) + 0.5
    r = {"c_net": 0.0, "c_imm": 0.0, "c_emig": 0.0, "b_net": 0.0, "years": 0.0, "origin": {}, "intervals": 0, "primary_changed": False, "pop_mid": 0.0}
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


def culture_stock(scan: dict, tags: list, her: dict, heritages: set | None = None) -> dict:
    """{culture: pop} living in the states of `tags` at one save, optionally only the given heritages."""
    out = {}
    for sid, cs in scan["stock"].items():
        if scan["owner"].get(sid) in tags:
            for cul, n in cs.items():
                if heritages is None or her.get(cul, cul) in heritages:
                    out[cul] = out.get(cul, 0) + n
    return out
