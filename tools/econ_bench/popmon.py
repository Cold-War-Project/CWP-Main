"""popmon: population against history, per decade, for the 20 countries Jack tracks plus successor and memo rows (Cold War Project).

  python3 -m tools.econ_bench popmon <run dir> [--out DIR] [--curve h|g|fixed|vanilla|collapse] [--section]

A run dir is a finished observer run (`<run>/saves/*.v3[.zst]`, or a folder of saves), or an AAR `facts.json` (a file, a folder
holding one, or a run name under ~/forge/runs/aar/). Saves are read in memory only (`.zst` through Python 3.14
compression.zstd, never decompressed to disk). The save nearest 1 January of 1946, 1950, 1960, 1970, 1980, 1990 and 1991 is used.

Per country (some are sums of tags, see ENTITIES) and decade it reports:
  - population against tools/econ_bench/data/population_history.tsv, with the drift in % and a flag past +-15% (1970 and earlier)
    or +-20% (after 1970);
  - the average standard of living (the game's `avgsoltrend`, and the pop-weighted pop-level SoL);
  - urbanization, two measures (the save has no urbanization number for a country, so neither is the game's):
      urban_proxy_pct = 100 - the share of people in the agrarian pop types (peasants, farmers, slaves); overstates;
      urban_work_pct  = the share of people (workforce + dependents) whose pop works in a non-rural building (anything but
                        subsistence, farms, plantations, ranches, logging, fishing, vineyards, manor houses, rubber). Pops with
                        no workplace count as not urban, so it reads low where many are unemployed (POP-POOR.md section 3);
  - effective birth and death rates, DERIVED, not read: every pop's SoL (`previous_quality_of_life`) goes through the NPops
    curve, the base rates are scaled by the modifiers the save records (cwp_demog_room, cwp_demog_urban, cwp_demog_birth, the
    literacy penalty, the health-capacity mortality modifier `cwp_stat_hc_mortmod`) and summed over the pops;
  - migration: own-culture pops living abroad, foreign-culture pops at home, and STOCK-BASED arrivals minus attributed departures
    between samples (assimilation and returns not netted; tools/econ_bench/migration.py: the change in the stock of each foreign
    culture living in a country, minus the growth of the host's own people in the same states, charged as departures to the
    countries that hold the culture as primary; states that changed owner, homeland cultures and moves inside a culture's
    homeland are left out). That needs every save of the run, not only the decade ones. A second table shows the weekly-rate
    cross-check (last week's net, averaged over the two ends of each save gap, times the gap: overshoots, never truth) and the
    old last-week x52 figure. popmon.json carries `migration: {status, reason, unattributed_m, intervals}` (status ok, skipped
    or error, with the reason or exception text) so a tool can tell a skipped or failed migration from a measured one;
  - the lever values that are present (room, urban, birth, mortmod and the three static modifiers' multipliers).

Outputs, in --out (default ~/forge/econ-runs/popmon-<run name>): POPMON.md, popmon.json and cache/<save>.popmon.json (the extract
of each save, so a rerun reads no saves). `--section` prints only the markdown section (the grader hook reads it).
Documented in docs/agents/areas/population-monitor.md.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from . import migration
from .save import channel_last, db_entries, field, fnum, read_text, signed_identity, sub_block, top_section

YEARS = [1946, 1950, 1960, 1970, 1980, 1990, 1991]
SCHEMA = 5   # 5: pops without `workforce=` or `dependents=` lines are counted (they were skipped)
HIST_FILE = Path(__file__).parent / "data" / "population_history.tsv"
URBAN_HIST_FILE = Path(__file__).parent / "data" / "urbanization_history.tsv"
DRIFT_EARLY, DRIFT_LATE = 0.15, 0.20      # beyond +-15% at or before 1970, beyond +-20% after
MAX_GAP_DAYS, FIRST_YEAR_GAP_DAYS = 160, 330
AGRARIAN = ("peasants", "farmers", "slaves")

CHINA = ["PRC", "ROC", "TIB", "XIN", "MAN", "MCH", "YUN", "SHX", "GXI", "SIK", "GAN", "NXA", "QIN"]
GERMANY = ["GER", "DDR", "WGR", "AOZ", "BOZ", "FOZ", "SOZ", "SAA"]
# key, label, game tags, history key, memo (memo rows are shown but never flagged)
ENTITIES = [
    ("USA", "USA", ["USA"], "USA", False),
    ("RUS", "RUS (USSR)", ["RUS"], "RUS", False),
    ("PRC", "PRC (all China tags)", CHINA, "PRC", False),
    ("IND", "IND (game HND)", ["HND"], "IND", False),
    ("PAK", "PAK", ["PAK"], "PAK", False),
    ("BAN", "BAN", ["BAN", "BGD"], "BAN", False),
    ("INDIA_UNDIV", "Undivided India (HND+PAK+BAN)", ["HND", "PAK", "BAN", "BGD"], "INDIA_UNDIV", False),
    ("JAP", "JAP", ["JAP"], "JAP", False),
    ("GER", "GER (all German tags)", GERMANY, "GER", False),
    ("GBR", "GBR", ["GBR"], "GBR", False),
    ("FRA", "FRA", ["FRA"], "FRA", False),
    ("ITA", "ITA", ["ITA"], "ITA", False),
    ("BRZ", "BRZ", ["BRZ"], "BRZ", False),
    ("MEX", "MEX", ["MEX"], "MEX", False),
    ("IDN", "IDN (game IDS)", ["IDS"], "IDN", False),
    ("NGA", "NGA (game SOK)", ["SOK", "NGA"], "NGA", False),
    ("EGY", "EGY", ["EGY"], "EGY", False),
    ("TUR", "TUR", ["TUR"], "TUR", False),
    ("IRN", "IRN (game PER)", ["PER"], "IRN", False),
    ("CAN", "CAN", ["CAN"], "CAN", False),
    ("AST", "AST", ["AST"], "AST", False),
    ("ARG", "ARG", ["ARG"], "ARG", False),
    ("m_PRCtag", "memo: PRC tag only", ["PRC"], None, True),
    ("m_ROC", "memo: ROC tag", ["ROC"], None, True),
]

# NPops curve (monthly rates, per head). The engine runs vanilla's own segment lines, so the presets differ in the
# floors, the stable point and the fixed terms on births and deaths (bmod, mmod): `h` = the current mod ("Curve H",
# 28 Dec 2026; its cut in deaths is the country variable cwp_demog_med), `g` = "Curve G" (24 Dec 2026), `fixed` = the build of 11 Dec 2026 before the transition term, `vanilla` = the base game,
# `collapse` = the build that extended vanilla's lines to STABLE_SOL 50 (births below zero above SoL 27).
CURVES = {
    "h": dict(min_b=0.00242, min_m=0.000919, stable=18, floor_line=True, lit=0.1, bmod=-0.20),
    "g": dict(min_b=0.00242, min_m=0.000919, stable=18, floor_line=True, lit=0.1, bmod=-0.18, mmod=-0.20),
    "fixed": dict(min_b=0.0010, min_m=0.00075, stable=25, floor_line=True, lit=0.2),
    "vanilla": dict(min_b=0.0006, min_m=0.00045, stable=25, floor_line=True, lit=0.1),
    "collapse": dict(min_b=0.0010, min_m=0.00075, stable=50, floor_line=False, lit=0.2),
}


# Workplace buildings that count as rural for urban_work_pct (the regex of POP-POOR's extract_urban.py).
RURAL_BUILDING = re.compile(r"subsistence|(?<!solar)(?<!wind)_farm$|plantation|livestock_ranch|logging_camp|fishing|vineyard|manor_house")   # solar/wind farms are power plants (urban); mines and oil/gas count as urban, in the UN sense


def birth_per_k(s: float, c: dict) -> float:
    """Base births per 1,000 people a year at pop SoL s."""
    if s <= 10:
        m = 0.0045
    else:
        m = 0.0071 - 0.00026 * s
        if s >= c["stable"]:
            m = c["min_b"]
        elif c["floor_line"]:
            m = max(m, c["min_b"])
    return m * 12000


def death_per_k(s: float, c: dict) -> float:
    """Base deaths per 1,000 people a year at pop SoL s."""
    if s < 5:
        m = 0.0055 - 0.0002 * s
    elif s < 15:
        m = 0.00619 - 0.000338 * s
    else:
        m = 0.002125 - 0.000067 * s
        if s >= c["stable"]:
            m = c["min_m"]
        elif c["floor_line"]:
            m = max(m, c["min_m"])
    return m * 12000


# ----------------------------------------------------------------------------------------------------------------
# history table
# ----------------------------------------------------------------------------------------------------------------

def load_history(path: Path = HIST_FILE) -> dict:  # also reads urbanization_history.tsv (same layout, percent)
    """{key: {year: millions}} from the TSV (comment lines start with #, first other line is the header)."""
    out, header = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        if header is None:
            header = [int(x) for x in cells[1:]]
            continue
        out[cells[0]] = {y: float(v) for y, v in zip(header, cells[1:]) if v.strip()}
    return out


# ----------------------------------------------------------------------------------------------------------------
# one save -> one sample
# ----------------------------------------------------------------------------------------------------------------

def _var_values(body: str) -> dict:
    out = {}
    for k, v in re.findall(r"flag=(cwp_(?:demog|stat_hc_mortmod|stat_hc_mortwealth|hc_mult)\w*)\s*data=\{\s*type=value\s*identity=(-?\d+)",
                           sub_block(body, "variables")):
        out[k] = signed_identity(v)
    return out


def _mods(body: str) -> dict:
    """{cwp_demog_* static modifier: multiplier} on the country (the lever terms)."""
    out = {}
    for name, mult in re.findall(r"modifier=(cwp_demog_\w+)\s*(?:multiplier=(-?[\d.]+))?", sub_block(body, "timed_modifiers")):
        out[name] = float(mult) if mult else 1.0
    return out


def extract_save(path: str) -> dict:
    """Light, one-pass population extract of one save: per country record (see the keys below)."""
    text = read_text(path)
    date = re.search(r"^date=([\d.]+)", text, re.M).group(1)
    cname = {i: field(b, "type") for i, b in db_entries(top_section(text, "cultures")) if field(b, "type")}
    btype = {bid: field(b, "building") for bid, b in db_entries(top_section(text, "building_manager"))}
    owner, mig_in, mig_out = {}, {}, {}
    for sid, b in db_entries(top_section(text, "states")):
        cid = field(b, "country")
        if not cid:
            continue
        owner[sid] = cid
        # `last_week_pop_migration_statistics` is the completed previous week. The unprefixed `pop_migration_statistics` is the
        # CURRENT week, still accumulating (its coverage swings from 0 to all states between saves), so it undercounts: reading it
        # made this column miss the mass-migration waves. Evidence in tools/econ_bench/migration.py's docstring.
        pm = sub_block(b, "last_week_pop_migration_statistics")
        mig_in[cid] = mig_in.get(cid, 0.0) + fnum(pm, "weekly_immigration", 2)
        mig_out[cid] = mig_out.get(cid, 0.0) + fnum(pm, "weekly_emigration", 2)
    countries = {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        tag = field(b, "definition")
        if not tag or cid not in mig_in:
            continue
        cul = re.search(r"\n\tcultures=\{([^}]*)\}", b)
        countries[cid] = {
            "tag": tag, "sol": channel_last(b, "avgsoltrend"), "literacy": channel_last(b, "literacy"),
            "primary": [cname.get(x, x) for x in (cul.group(1).split() if cul else [])],
            "vars": _var_values(b), "mods": _mods(b),
            "mig_in_week": mig_in[cid], "mig_out_week": mig_out[cid],
            "pop": 0, "wp_urban": 0, "wp_rural": 0, "wp_none": 0, "hist": {}, "ptype": {}, "cult": {}, "sol_sum": 0.0, "sol_n": 0,
        }
    # pops: size, SoL band, literacy, type, culture, by owner
    p0 = text.index("\npops={")
    p1 = text.index("\ncountry_manager={", p0)
    sec = text[p0:p1]
    hdr = list(re.finditer(r"\n\d+=\{\n\ttype=(\w+)(?:\n\tworkforce=(\d+))?(?:\n\tdependents=(\d+))?\n\tlocation=(\d+)", sec))
    for i, m in enumerate(hdr):
        cid = owner.get(m.group(4))
        c = countries.get(cid)
        if c is None:
            continue
        end = hdr[i + 1].start() if i + 1 < len(hdr) else len(sec)
        body = sec[m.end():end]
        wf = int(m.group(2) or 0)    # a pop with no workforce or no dependents has no such line
        n = wf + int(m.group(3) or 0)
        c["pop"] += n
        c["ptype"][m.group(1)] = c["ptype"].get(m.group(1), 0) + n
        wp = re.search(r"\n\tworkplace=(\d+)", body)
        if not wp:
            c["wp_none"] += n
        elif RURAL_BUILDING.search(btype.get(wp.group(1)) or "x"):
            c["wp_rural"] += n
        else:
            c["wp_urban"] += n
        cu = re.search(r"\n\tculture=(\d+)", body)
        if cu:
            k = cname.get(cu.group(1), cu.group(1))
            c["cult"][k] = c["cult"].get(k, 0) + n
        q = re.search(r"\n\tprevious_quality_of_life=(-?[\d.]+)", body)
        if q:
            band = str(min(max(int(float(q.group(1))), 0), 80))
            lit = re.search(r"\n\tnum_literate=(\d+)", body)
            h = c["hist"].setdefault(band, [0, 0, 0])
            h[0] += n
            h[1] += int(lit.group(1)) if lit else 0
            h[2] += wf
            c["sol_sum"] += n * float(q.group(1))
            c["sol_n"] += n
    return {"schema": SCHEMA, "source": "save", "save": Path(path).name, "date": date, "countries": countries}


def sample_from_facts(snap: dict) -> dict:
    """A popmon sample from an AAR facts.json snapshot: population and average SoL only (no pops, cultures, variables)."""
    cs = {}
    for i, c in enumerate(snap.get("countries", [])):
        pop, sol = c.get("population") or 0, c.get("sol")
        cs[str(i)] = {"tag": c["tag"], "sol": sol, "literacy": None, "primary": [], "vars": {}, "mods": {}, "mig_in_week": None,
                      "mig_out_week": None, "pop": pop, "ptype": {}, "cult": {}, "sol_sum": (sol or 0) * pop, "sol_n": pop if sol else 0,
                      "hist": {str(min(max(int(sol), 0), 80)): [pop, 0, 0]} if sol is not None else {}}
    return {"schema": SCHEMA, "source": "facts", "save": None, "date": snap["date"], "countries": cs}


# ----------------------------------------------------------------------------------------------------------------
# run -> samples (cached)
# ----------------------------------------------------------------------------------------------------------------

def _dkey(date: str):
    parts = [int(x) for x in date.split(".")]
    return parts[0] * 365.25 + (parts[1] - 1) * 30.4 + (parts[2] if len(parts) > 2 else 1)


def _target(y: int) -> float:
    return y * 365.25 + 1


def _work(args):
    path, dest = args
    try:
        d = extract_save(path)
        st = Path(path).stat()
        d["src"] = {"path": str(path), "size": st.st_size, "mtime": int(st.st_mtime)}
    except Exception as e:  # one bad save must not lose the run
        print(f"  {Path(path).name}: FAILED {type(e).__name__}: {e}", file=sys.stderr)
        return dest, None
    tmp = f"{dest}.{os.getpid()}.tmp"       # atomic: a killed run leaves no half-written cache file
    Path(tmp).write_text(json.dumps(d, separators=(",", ":")))
    os.replace(tmp, dest)
    return dest, d


def resolve_source(arg: str):
    """-> ("saves", saves dir, run name) or ("facts", facts.json path, run name)."""
    p = Path(arg).expanduser()
    if p.is_file() and p.suffix == ".json":
        return "facts", p, p.parent.name
    if not p.exists():
        a = Path.home() / "forge/runs/aar" / arg
        if (a / "facts.json").exists():
            return "facts", a / "facts.json", arg
        raise SystemExit(f"popmon: {arg} is not a run folder, a facts.json, or an AAR run name")
    sd = p / "saves" if (p / "saves").is_dir() else p
    if any(sd.glob("*.v3*")):
        return "saves", sd, (p.parent.name if p.name == "saves" else p.name)
    if (p / "facts.json").exists():
        return "facts", p / "facts.json", p.name
    a = Path.home() / "forge/runs/aar" / p.name / "facts.json"
    if a.exists():
        return "facts", a, p.name
    raise SystemExit(f"popmon: {arg} has no saves and no facts.json (also not under ~/forge/runs/aar/{p.name})")


def load_samples(arg: str, cache: Path, years=YEARS, jobs: int = 1, log=print):
    """-> (kind, run name, {year: sample})."""
    kind, src, name = resolve_source(arg)
    out = {}
    if kind == "facts":
        snaps = json.loads(src.read_text())["snapshots"]
        used = set()
        for y in years:
            best = min(snaps, key=lambda s: abs(_dkey(s["date"]) - _target(y)))
            gap = FIRST_YEAR_GAP_DAYS if y == 1946 else 250
            if abs(_dkey(best["date"]) - _target(y)) <= gap and best["date"] not in used:
                out[y] = sample_from_facts(best)
                used.add(best["date"])
        return kind, name, out
    from .longterm import _date
    saves = [(d, p) for p in src.glob("*.v3*") if (d := _date(p.name))]

    def pick_saves(_src, ys):
        res, used = {}, set()
        for y in ys:
            best = min(saves, key=lambda dp: abs(_dkey(".".join(map(str, dp[0]))) - _target(y)), default=None)
            gap = FIRST_YEAR_GAP_DAYS if y == 1946 else MAX_GAP_DAYS
            if best and abs(_dkey(".".join(map(str, best[0]))) - _target(y)) <= gap and best[1] not in used:
                res[y] = best[1]
                used.add(best[1])
        return res
    cache.mkdir(parents=True, exist_ok=True)
    picks = pick_saves(src, years)
    todo = []
    for y, p in picks.items():
        f = cache / f"{p.name.split('.v3')[0]}.popmon.json"
        if f.exists():
            try:
                d = json.loads(f.read_text())
            except ValueError:      # a truncated cache file (an interrupted write): read the save again
                d = {}
            st = p.stat()
            if d.get("schema") == SCHEMA and d.get("src") == {"path": str(p), "size": st.st_size, "mtime": int(st.st_mtime)}:
                out[y] = d
                continue
        todo.append((str(p), str(f)))
    log(f"{name}: {len(picks)} saves picked, {len(todo)} to read")
    if todo:
        if jobs > 1:
            import multiprocessing as mp
            with mp.get_context("spawn").Pool(jobs, maxtasksperchild=1) as pool:
                for dest, d in pool.imap_unordered(_work, todo):
                    log(f"  {Path(dest).name} {'ok' if d else 'FAILED'}")
        else:
            for t in todo:
                dest, d = _work(t)
                log(f"  {Path(dest).name} {'ok' if d else 'FAILED'}")
        for y, p in picks.items():
            f = cache / f"{p.name.split('.v3')[0]}.popmon.json"
            if y not in out and f.exists():
                try:
                    d = json.loads(f.read_text())
                except ValueError:
                    continue
                st = p.stat()
                if d.get("schema") == SCHEMA and d.get("src") == {"path": str(p), "size": st.st_size, "mtime": int(st.st_mtime)}:
                    out[y] = d
    return kind, name, dict(sorted(out.items()))


# ----------------------------------------------------------------------------------------------------------------
# analysis
# ----------------------------------------------------------------------------------------------------------------

def _lever(c: dict) -> dict:
    """Lever values of one country record: variable first, else the static modifier's multiplier."""
    v, m = c["vars"], c["mods"]
    room = v.get("cwp_demog_room", m.get("cwp_demog_land_room"))
    urban = v.get("cwp_demog_urban", m.get("cwp_demog_urban_density"))
    birth = v.get("cwp_demog_birth", m.get("cwp_demog_birth_lever"))
    return {"room": room, "urban": urban, "birth": birth, "trans": v.get("cwp_demog_trans"), "mortmod": v.get("cwp_stat_hc_mortmod"),
            "med": v.get("cwp_demog_med"),
            "birth_lever_modifier": m.get("cwp_demog_birth_lever")}


def entity_year(sample: dict, tags: list, curve: dict) -> dict | None:
    recs = [c for c in sample["countries"].values() if c["tag"] in tags]
    recs = [c for c in recs if c["pop"] > 0]
    if not recs:
        return None
    pop = sum(c["pop"] for c in recs)
    has_pops = sample["source"] == "save"
    sol_w = sum((c["sol"] or 0) * c["pop"] for c in recs if c["sol"] is not None)
    sol_n = sum(c["pop"] for c in recs if c["sol"] is not None)
    pol_n = sum(c["sol_n"] for c in recs)
    agr = sum(sum(c["ptype"].get(t, 0) for t in AGRARIAN) for c in recs)
    births = deaths = base_b = base_d = 0.0
    for c in recs:
        lv = _lever(c)
        bm0 = 1 + ((lv["room"] or 0) - (lv["urban"] or 0) + (lv["birth"] or 0) + (lv["trans"] or 0)) / 100.0
        bm0 += curve.get("bmod", 0.0)
        mm = max(0.0, 1 + (lv["mortmod"] or 0) - (lv["med"] or 0) / 100.0 + curve.get("mmod", 0.0))
        for band, (n, lit, wf) in c["hist"].items():
            s = float(band)
            b, d = birth_per_k(s, curve), death_per_k(s, curve)
            bm = max(0.0, bm0 - curve["lit"] * (lit / wf if wf else 0.0))
            births += n * b * bm
            deaths += n * d * mm
            base_b += n * b
            base_d += n * d
    hn = sum(n for c in recs for n, _, _ in c["hist"].values()) or 1
    wk_in = sum(c["mig_in_week"] or 0 for c in recs) if has_pops else None
    wk_out = sum(c["mig_out_week"] or 0 for c in recs) if has_pops else None
    out = {
        "pop": pop, "sol": sol_w / sol_n if sol_n else None, "sol_pops": sum(c["sol_sum"] for c in recs) / pol_n if pol_n else None,
        "urban_proxy_pct": 100 * (1 - agr / pop) if has_pops else None,
        "urban_work_pct": 100 * sum(c.get("wp_urban", 0) for c in recs) / pop if has_pops else None,
        "no_workplace_pct": 100 * sum(c.get("wp_none", 0) for c in recs) / pop if has_pops else None,
        "birth_k": births / hn, "death_k": deaths / hn, "base_birth_k": base_b / hn, "base_death_k": base_d / hn,
        "net_pct": (births - deaths) / hn / 10, "levers_applied": has_pops,
        "mig_in_k": wk_in * 52 / pop * 1000 if wk_in is not None else None,
        "mig_out_k": wk_out * 52 / pop * 1000 if wk_out is not None else None,
        "n_countries": len(recs), "tags": sorted({c["tag"] for c in recs}),
    }
    if has_pops:
        # lever values: pop-weighted over the member countries (a sum entity mixes rows; the largest member reads true)
        for k in ("room", "urban", "birth", "med", "mortmod", "birth_lever_modifier"):
            vals = [(_lever(c)[k], c["pop"]) for c in recs if _lever(c)[k] is not None]
            out["lv_" + k] = sum(v * n for v, n in vals) / sum(n for _, n in vals) if vals else None
        prim = {p for c in recs for p in c["primary"]}
        # no primary culture listed (a save quirk for some tags): the culture counts are unusable, leave them out
        out["foreign_pop"] = sum(n for c in recs for k, n in c["cult"].items() if k not in prim) if prim else None
        out["abroad_pop"] = sum(n for c in sample["countries"].values() if c["tag"] not in tags
                                for k, n in c["cult"].items() if k in prim) if prim else None
    return out


def _urban_hist(key: str, uh: dict, hist: dict, have_ban: bool) -> dict:
    """{year: UN urban share %} for an entity key; the undivided-India and PAK-with-East-Bengal rows are population-weighted."""
    parts = {"INDIA_UNDIV": ("IND", "PAK", "BAN"), "PAK": () if have_ban else ("PAK", "BAN")}.get(key)
    if not parts:
        return uh.get(key, {})
    out = {}
    for y in uh.get("IND", {}):
        w = [(uh[k][y], hist[k][y]) for k in parts if y in uh.get(k, {}) and y in hist.get(k, {})]
        if len(w) == len(parts):
            out[y] = sum(u * n for u, n in w) / sum(n for _, n in w)
    return out


def analyse(samples: dict, hist: dict, curve_name: str = "h", uhist: dict | None = None, scans: list | None = None,
            gamedata: dict | None = None) -> dict:
    """`scans`: migration.scan_run() of every save of the run (None for a facts.json source: no migration measures);
    `gamedata`: migration.load_game_data() (heritage and homelands of the run's build)."""
    curve = CURVES[curve_name]
    uhist = uhist or {}
    years = sorted(samples)
    have_ban = any(c["tag"] in ("BAN", "BGD") for s in samples.values() for c in s["countries"].values())
    rows = []
    mig = None
    migstat = {"status": "skipped", "unattributed_m": None, "intervals": 0,
               "reason": "no saves (facts.json source)" if scans is None else f"only {len(scans)} save(s) scanned: no interval to measure"}
    if scans and len(scans) > 1:
        if gamedata is None:
            raise ValueError("popmon.analyse: scans were passed without gamedata (migration.load_game_data()): refusing to use this checkout's cultures")
        gd = gamedata
        mig = {"series": migration.stock_series(scans, gd), "weekly": migration.weekly_flows(scans)}
        migstat = {"status": "ok", "reason": "", "intervals": len(mig["series"]),
                   "unattributed_m": sum(fl.get("_unattributed", {}).get("unattributed", 0.0) for *_, fl in mig["series"]) / 1e6}
    for key, label, tags, hkey, memo in ENTITIES:
        if key in ("BAN",) and not have_ban:
            continue
        r = {"key": key, "label": label, "memo": memo, "by_year": {}, "flags": []}
        h = hist.get(hkey, {}) if hkey else {}
        if key == "PAK" and not have_ban:
            h = {y: hist["PAK"][y] + hist["BAN"][y] for y in hist["PAK"] if y in hist["BAN"]}
            r["label"] = "PAK (incl. East Bengal: no BAN tag in game)"
        if key == "INDIA_UNDIV" and not have_ban:
            r["note"] = "no BAN tag in the game: Bangladesh is inside PAK"
        prev = None
        for y in years:
            e = entity_year(samples[y], tags, curve)
            if e is None:
                continue
            e["date"] = samples[y]["date"]
            hv = h.get(y)
            e["hist"] = hv
            e["urban_hist_pct"] = _urban_hist(key, uhist, hist, have_ban).get(y)
            e["drift"] = e["pop"] / 1e6 / hv - 1 if hv else None
            if prev is not None and mig is not None:
                w = migration.window(scans, tags, prev["date"], e["date"], series=mig["series"], weekly=mig["weekly"])
                span = (_dkey(e["date"]) - _dkey(prev["date"])) / 365.25
                if w["intervals"] and w["years"] < 0.97 * span:
                    print(f"popmon: WARNING {key} {prev['date']}-{e['date']}: migration covers {w['years']:.2f} of {span:.2f} years (a save failed to scan)", file=sys.stderr)
                if not w["intervals"]:
                    print(f"popmon: WARNING {key} {prev['date']}-{e['date']}: no migration interval inside the window (a boundary save failed to scan)", file=sys.stderr)
                if w["intervals"]:
                    mp = (prev["pop"] + e["pop"]) / 2
                    e["mig"] = {"c_net": w["c_net"], "c_imm": w["c_imm"], "c_emig": w["c_emig"], "b_net": w["b_net"], "years": w["years"],
                                "c_assim": w["c_assim"], "big": abs(w["c_net"]) > 0.3 * mp, "coverage": w["years"] / span if span else 1.0,
                                "c_per_k": w["c_net"] / w["years"] / mp * 1000, "b_per_k": w["b_net"] / w["years"] / mp * 1000,
                                "primary_changed": w["primary_changed"],
                                "origin_top": sorted(w["origin"].items(), key=lambda kv: -kv[1])[:8]}
            if prev is not None:
                dy = (_dkey(e["date"]) - _dkey(prev["date"])) / 365.25
                e["obs_growth_pct"] = ((e["pop"] / prev["pop"]) ** (1 / dy) - 1) * 100 if dy > 0 and prev["pop"] else None
            if e["drift"] is not None and not memo:
                lim = DRIFT_EARLY if y <= 1970 else DRIFT_LATE
                if abs(e["drift"]) > lim:
                    r["flags"].append(y)
            r["by_year"][y] = e
            prev = e
        rows.append(r)
    return {"migration": migstat, "curve": curve_name, "years": years, "rows": rows, "dates": {y: samples[y]["date"] for y in years},
            "source": next(iter(samples.values()))["source"] if samples else None}


# ----------------------------------------------------------------------------------------------------------------
# markdown
# ----------------------------------------------------------------------------------------------------------------

def _f(v, fmt="{:.1f}", dash="-"):
    return dash if v is None else fmt.format(v)


def render(res: dict, name: str, level: int = 2) -> str:
    ys, rows = res["years"], [r for r in res["rows"] if r["by_year"]]
    h = "#" * level
    is_save = res["source"] == "save"
    out = [f"{h} Population vs history (popmon)\n",
           f"Run `{name}`. Samples: " + ", ".join(f"{y}={res['dates'][y]}" for y in ys) + f". NPops curve for the derived rates: `{res['curve']}`. "
           "History is approximate (tools/econ_bench/data/population_history.tsv, UN WPP / Maddison, millions). "
           "Flag `!`: drift beyond 15% at or before 1970, 20% after.\n"]
    if not is_save:
        out.append("Source is an AAR facts.json: population and average SoL only. No urbanization proxy, migration or lever values; "
                   "the derived rates use each country's average SoL as if every pop sat on it, with no modifiers.\n")
    flagged = [r for r in rows if r["flags"] and not r["memo"]]
    out.append(f"**Drift flags ({len(flagged)} of {len([r for r in rows if not r['memo'] and any(e['hist'] for e in r['by_year'].values())])} rows)**: " +
               ("; ".join(f"{r['key']} {','.join(str(y) for y in r['flags'])}" for r in flagged) or "none") + "\n")
    out.append(f"{h}# Population (M), sim (history) drift\n")
    out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
    for r in rows:
        cells = []
        for y in ys:
            e = r["by_year"].get(y)
            if not e:
                cells.append("-")
            elif e["hist"]:
                cells.append(f"{e['pop'] / 1e6:.1f} ({e['hist']:g}) {e['drift'] * 100:+.0f}%" + ("!" if y in r["flags"] else ""))
            else:
                cells.append(f"{e['pop'] / 1e6:.1f}")
        out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
    out.append(f"\n{h}# Standard of living and urbanization\n")
    out.append("Average SoL (game `avgsoltrend`, pop-weighted)" + (" / `urban_proxy_pct` (100 minus the agrarian-type share: peasants, farmers, slaves; overstates)" if is_save else "") + "\n")
    out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
    for r in rows:
        cells = []
        for y in ys:
            e = r["by_year"].get(y)
            cells.append("-" if not e else f"{_f(e['sol'])}" + (f" / {_f(e['urban_proxy_pct'], '{:.0f}')}%" if is_save else ""))
        out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
    if is_save:
        out.append(f"\n{h}# Urbanization: by workplace against the proxy and UN history\n")
        out.append("`urban_work_pct` (share of people whose pop works in a non-rural building) / `urban_proxy_pct` / UN WUP urban share "
                   "(approximate, tools/econ_bench/data/urbanization_history.tsv, 1950-1990 only; history is the national definition of urban). "
                   "`nowp` = % of people whose pop has no workplace (counted as not urban in `urban_work_pct`, so it is a floor).\n")
        out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
        for r in rows:
            cells = []
            for y in ys:
                e = r["by_year"].get(y)
                if not e:
                    cells.append("-")
                else:
                    uh = e.get("urban_hist_pct")
                    cells.append(f"{_f(e['urban_work_pct'], '{:.0f}')} / {_f(e['urban_proxy_pct'], '{:.0f}')} / {_f(uh, '{:.0f}')} (nowp {_f(e['no_workplace_pct'], '{:.0f}')})")
            out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
    out.append(f"\n{h}# Birth and death rates per 1,000 a year, DERIVED (net % a year; obs = observed change since the previous sample)\n")
    out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
    for r in rows:
        cells = []
        for y in ys:
            e = r["by_year"].get(y)
            if not e:
                cells.append("-")
            else:
                obs = f", obs {e['obs_growth_pct']:+.2f}" if e.get("obs_growth_pct") is not None else ""
                cells.append(f"{e['birth_k']:.0f}/{e['death_k']:.0f} ({e['net_pct']:+.2f}{obs})")
        out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
    if is_save:
        out.append(f"\n{h}# Migration\n")
        out.append("Per sample: own-culture pops abroad M / foreign-culture pops at home as % of population (both by culture, exact at the save) / "
                   "STOCK-BASED ARRIVALS MINUS ATTRIBUTED DEPARTURES since the previous sample, M (per 1,000 a year); assimilation and returns are not netted. Method "
                   "(tools/econ_bench/migration.py): over every save gap of the run, in the states a country held at both ends, each foreign culture's stock (heritage "
                   "group different from the country's primary cultures, and not a homeland culture of the state) is compared with its opening stock grown at the "
                   "growth of the country's own people in the same states; a rise is arrivals (minus moves inside the culture's own homeland states), a fall is "
                   "assimilation or return and is not counted; each culture's arrivals into all hosts are charged as departures to the countries holding that "
                   "culture as primary, split by their home stock. States that changed owner are left out. Moves inside one heritage group (Latin America, the "
                   "Gulf, German-speaking states) and colony-to-metropole moves inside one tag are invisible by design. `*` = the country's primary cultures "
                   "changed in the window; `!` = the window's figure is above 30% of the population (check it before using it; a long window can be real, a "
                   "single decade rarely is); `~` = a save failed to scan and the window covers under 97% of its years. n/a = no scans (facts.json source or no "
                   "heritage data) or no stable states. Not for presentation as net migration: it is arrivals less attributed departures only.\n")
        out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
        for r in rows:
            cells = []
            for y in ys:
                e = r["by_year"].get(y)
                if not e:
                    cells.append("-")
                    continue
                m = e.get("mig")
                c = "n/a" if not m else f"{m['c_net'] / 1e6:+.2f}M ({m['c_per_k']:+.1f})" + ("*" if m["primary_changed"] else "") + ("!" if m["big"] else "") + ("~" if m["coverage"] < 0.97 else "")
                cells.append(f"n/a / n/a / {c}" if e["abroad_pop"] is None else f"{e['abroad_pop'] / 1e6:.1f} / {100 * e['foreign_pop'] / e['pop']:.0f}% / {c}")
            out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
        out.append(f"\n{h}# Migration cross-check: weekly rate x gap, and the single last week x52\n")
        out.append("`rate x gap` = the last completed week's net (`last_week_pop_migration_statistics`, in minus out) at the two ends of each save gap, "
                   "averaged, times the weeks in the gap, summed over the window, M (per 1,000 a year). A save holds one week, bursts shorter than the gap are "
                   "invisible and a burst week at one end is multiplied across the gap: it overshoots several-fold (b722 1970-90: ITA +27.8M against +15.3M stock-based, MEX -31M against -9.5M). "
                   "A cross-check, not a measurement. `wk x52` = that sample's own last week times 52, per 1,000 (the old column, now from the right block).\n")
        out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
        for r in rows:
            cells = []
            for y in ys:
                e = r["by_year"].get(y)
                if not e:
                    cells.append("-")
                    continue
                m = e.get("mig")
                net = e["mig_in_k"] - e["mig_out_k"] if e["mig_in_k"] is not None else None
                cells.append((f"{m['b_net'] / 1e6:+.2f}M ({m['b_per_k']:+.1f})" if m else "n/a") + f" / wk x52 {_f(net, '{:+.1f}')}")
            out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
        out.append(f"\n{h}# Active levers\n")
        out.append("`room` cwp_demog_room (+% births) / `urban` cwp_demog_urban (-% births) / `birth` cwp_demog_birth (the lever, +% births) / "
                   "`mort` cwp_stat_hc_mortmod. A dash means the variable is absent in that save (zero or the branch is not in the build); "
                   "sum entities show the pop-weighted mean.\n")
        out.append("| entity | " + " | ".join(str(y) for y in ys) + " |\n|---|" + "---|" * len(ys))
        for r in rows:
            cells = []
            for y in ys:
                e = r["by_year"].get(y)
                if not e:
                    cells.append("-")
                    continue
                if all(e.get("lv_" + k) is None for k in ("room", "urban", "birth", "med", "mortmod")):
                    cells.append("-")
                    continue
                parts = [f"{k} {e['lv_' + k]:g}" if e.get("lv_" + k) is not None else f"{k} -" for k in ("room", "urban", "birth")]
                parts.append(f"med {e['lv_med']:.0f}" if e.get("lv_med") is not None else "med -")
                parts.append(f"mort {e['lv_mortmod']:+.2f}" if e.get("lv_mortmod") is not None else "mort -")
                cells.append(" / ".join(parts))
            out.append(f"| {r['label']} | " + " | ".join(cells) + " |")
    out.append("\nDerived rates are the NPops lines at each pop's SoL times the recorded modifiers (room, urban, birth lever, literacy penalty "
               "-0.2 x literacy, health-capacity mortality). Law and technology birth terms (women's suffrage, immunosuppressants, ...) are not read, "
               "so a derived net rate is a check against the observed change, not a replacement for it; the observed column includes migration and territory changes. "
               "The derived rates are UNRELIABLE as a natural-growth estimate: observed change minus derived natural change is +-15-37M a decade for the PRC, which has "
               "no migration. That is why the migration column does not use them.\n")
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------------------------------------------
# entry points
# ----------------------------------------------------------------------------------------------------------------

def default_jobs() -> int:
    import os
    return max(1, min(4, os.cpu_count() or 1))


def build(run_arg: str, out: Path | None = None, curve: str = "h", jobs: int | None = None, log=print,
          build_sha: str | None = None, repo: str | None = None, culture_dir: str | None = None, mig_cache: str | None = None) -> dict:
    """Extract (cached), analyse, write POPMON.md and popmon.json into `out`. Returns {"out", "md", "result", "name"}."""
    kind, _, name = resolve_source(run_arg)
    out = Path(out).expanduser() if out else Path.home() / "forge/econ-runs" / f"popmon-{name}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "popmon.json").unlink(missing_ok=True)     # never leave a stale result beside a failed run
    jobs = jobs or default_jobs()
    kind, name, samples = load_samples(run_arg, out / "cache", YEARS, jobs, log)
    if not samples:
        raise SystemExit(f"popmon: no usable samples in {run_arg}")
    scans, gd, skipped, error = None, None, "", ""
    if kind == "saves":
        # one migration cache per run (not per out dir): the scan is the slow part and is verified against each save's path, size and mtime
        # heritage data is loaded first: without it the slow scan would be wasted, and the migration columns read n/a instead of failing the run
        try:
            gd = migration.load_game_data(repo=repo, sha=build_sha, culture_dir=culture_dir)
        except Exception as e:
            skipped = f"no culture heritage data: {e}"
            log(f"popmon: migration skipped, {skipped}")
        if gd is not None:
            try:
                cache = Path(mig_cache).expanduser() if mig_cache else Path.home() / "forge/econ-runs/migration-cache" / name
                scans = migration.scan_run(resolve_source(run_arg)[1], cache, jobs, log)
            except Exception as e:
                error = f"scan failed: {type(e).__name__}: {e}"
                scans = None
    hist, uh = load_history(), load_history(URBAN_HIST_FILE)
    try:
        res = analyse(samples, hist, curve, uh, scans, gd)
    except Exception as e:
        if scans is None:
            raise
        error = f"migration failed: {type(e).__name__}: {e}"
        res = analyse(samples, hist, curve, uh, None, None)      # the population report is still wanted
    res["name"], res["kind"] = name, kind
    if error:
        res["migration"] = {"status": "error", "reason": error, "unattributed_m": None, "intervals": 0}
        log(f"popmon: {error}")
    elif kind == "saves" and gd is None:
        res["migration"] = {"status": "skipped", "reason": skipped, "unattributed_m": None, "intervals": 0}
    md = f"# popmon: {name}\n\n" + render(res, name, 2)
    (out / "POPMON.md").write_text(md)
    (out / "popmon.json").write_text(json.dumps(res, indent=1, default=str))
    return {"out": out, "md": md, "result": res, "name": name}


def main(a) -> int:
    r = build(a.run, a.out, a.curve, a.jobs, log=(lambda *x: print(*x, file=sys.stderr)), build_sha=a.build_sha, repo=a.repo,
              culture_dir=a.culture_dir, mig_cache=a.mig_cache)
    if a.section:
        print(render(r["result"], r["name"], 4))
    else:
        print(r["out"] / "POPMON.md")
    return 0
