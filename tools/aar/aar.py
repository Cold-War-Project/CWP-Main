#!/usr/bin/env python3
"""After-action report (AAR) facts for finished long observer runs.

    python3 tools/aar/aar.py pending                 finished observer runs to >= 1985 not yet delivered
    python3 tools/aar/aar.py extract <outdir|run>    write ~/forge/runs/aar/<run>/facts.json and digest.md
    python3 tools/aar/aar.py mark <run> <url>        record the AAR for <run> as delivered (state.json)
    python3 tools/aar/aar.py skip <run> <reason>     record <run> as skipped (no AAR); `pending` leaves it out

Read-only on run outputs. Inputs, in order of preference:
  - the run's econ_bench ingest (~/forge/econ-runs/obs-<run>/run-001/*.json: economy + geo, about yearly);
  - the observer per-save dumps (<outdir>/<Y-M-D>.json from cwp-save-dump: wars, state owners, subjects,
    existing countries, cwp_ flags and variables, every save);
  - fallback when the run has no econ dir: `econ_bench` extract streamed from saves/*.v3.zst (about yearly),
    cached under /mnt/storage/aar-scratch/<run>/econ.
Names come from the mod's English localization over vanilla's (~/forge/vanilla). Stdlib only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

HOME = Path.home()
RUNS = HOME / "forge/runs"
AAR = RUNS / "aar"
STATE = AAR / "state.json"
ECON = HOME / "forge/econ-runs"
SCRATCH = Path(os.environ.get("AAR_SCRATCH", "/mnt/storage/aar-scratch"))
VANILLA_LOC = HOME / "forge/vanilla/game/localization/english"
MIN_YEAR = 1985
DIGEST_CAP = 55_000

# ---------------------------------------------------------------- helpers


def dkey(s: str) -> tuple:
    """'1991.3.1' / '1991-03-01' / '1991.3.1.12' -> (1991, 3, 1)."""
    p = [int(x) for x in re.split(r"[.\-]", s)[:3]]
    return tuple(p + [1] * (3 - len(p)))


def dstr(t) -> str:
    if isinstance(t, str):
        t = dkey(t)
    return f"{t[0]}.{t[1]}.{t[2]}" if t else "?"


def load_catalog() -> dict:
    rows = {}
    for line in open(RUNS / "catalog.jsonl"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        rows[r["outdir"]] = r
    return rows


def load_state() -> dict:
    try:
        return json.load(open(STATE))
    except (OSError, ValueError):
        return {"delivered": {}}


def saves_of(outdir: str) -> list:
    return sorted(glob.glob(os.path.join(outdir, "saves", "*.v3*")), key=lambda p: dkey(os.path.basename(p)))


def requests_for(run: str, outdir: str | None = None) -> list:
    """The cwp-runs requests this run served, with the role it played. Prefers the dispatcher's own record
    (started/<token>.json "serves": [[request id, role], ...]); falls back to result files naming the run."""
    out = []
    for f in glob.glob(str(RUNS / "started/*.json")):
        try:
            st = json.load(open(f))
        except (OSError, ValueError):
            continue
        if (outdir and os.path.realpath(st.get("outdir", "")) == os.path.realpath(outdir)) or run.endswith(st.get("token", "\0")):
            for sv in (st.get("step") or {}).get("serves") or []:
                rid, role = (sv + [None])[:2] if isinstance(sv, list) else (sv, None)
                out.append((rid, role))
            break
    seen = {r for r, _ in out}
    for f in glob.glob(str(RUNS / "results/*.md")):
        try:
            if run in open(f).read() and Path(f).stem not in seen:
                out.append((Path(f).stem, "served (result file)"))
        except OSError:
            pass
    reqs = []
    for rid, role in out:
        try:
            r = json.load(open(RUNS / "requests" / f"{rid}.json"))
        except (OSError, ValueError):
            r = {"id": rid}
        r["role"] = role
        reqs.append(r)
    return reqs


def request_for(run: str, outdir: str | None = None) -> dict | None:
    r = requests_for(run, outdir)
    return r[0] if r else None


# ---------------------------------------------------------------- localization

LOC_RX = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*)"\s*(?:#.*)?$')


def load_loc() -> dict:
    loc = {}
    for root in (VANILLA_LOC, REPO / "localization/english"):
        for f in sorted(glob.glob(str(root / "**/*.yml"), recursive=True)):
            try:
                for line in open(f, encoding="utf-8-sig", errors="replace"):
                    m = LOC_RX.match(line)
                    if m:
                        loc[m.group(1)] = m.group(2)
            except OSError:
                pass
    return loc


class Names:
    def __init__(self):
        self.loc = load_loc()

    def clean(self, s: str) -> str:
        s = re.sub(r"\[[^\]]*\]|\$[^$]*\$|#\w+ ?|#!|@\w+!", "", s)
        return re.sub(r"\s+", " ", s).strip()

    def tag(self, t, gov: str | None = None, laws=None) -> str:
        if not t:
            return "?"
        n = self.clean(self.loc.get(t, t)) or t
        if t == "RUS":  # base name is the post-Soviet one; the dynamic name depends on the regime
            n = "Soviet Union" if (gov and re.search(r"council|people|socialist|soviet", gov)) or \
                (laws and "council_republic" in str(laws)) else "Russia"
        return f"{n} ({t})"

    def key(self, k, strip=()) -> str:
        if not k:
            return "-"
        for p in (k, f"ig_{k}", f"ideology_{k}", f"law_{k}", f"party_{k}", f"{k}_name"):
            if p in self.loc and self.clean(self.loc[p]):
                return self.clean(self.loc[p])
        for s in strip:
            k = k.replace(s, "")
        return k.replace("_", " ")

    def person(self, raw) -> str:
        """Character name from geo.py ("<first key> <last key>"): each key resolves through the mod's loc over
        vanilla's; a key that localizes to "" (e.g. Blank_Name for mononymous people) is dropped; an unknown key
        falls back to the key with underscores as spaces."""
        out = []
        for k in (raw or "").split():
            v = self.clean(self.loc[k]) if k in self.loc else k.replace("_", " ")
            if v:
                out.append(v)
        return " ".join(out)

    def state(self, s: str) -> str:
        return self.clean(self.loc.get(s, s.replace("STATE_", "").replace("_", " ").title()))


# ---------------------------------------------------------------- loading run data


def econ_dir_for(row: dict) -> Path | None:
    cands = []
    if row.get("econ_dir"):
        cands.append(Path(row["econ_dir"]))
    cands.append(ECON / f"obs-{row['run']}" / "run-001")
    for c in cands:
        if c.is_dir() and glob.glob(str(c / "*.json")):
            return c
    return None


def fallback_econ(row: dict, saves: list) -> Path:
    """Extract about one save a year with econ_bench, cached on the HDD scratch."""
    from tools.econ_bench.save import extract
    out = SCRATCH / row["run"].replace("/", "_") / "econ"
    out.mkdir(parents=True, exist_ok=True)
    by_year = {}
    for p in saves:
        by_year.setdefault(dkey(os.path.basename(p))[0], p)
    for y, p in sorted(by_year.items()):
        j = out / (dstr(dkey(os.path.basename(p))).replace(".", "-") + ".json")
        if j.exists():
            continue
        print(f"aar: extracting {os.path.basename(p)} (fallback) ...", file=sys.stderr)
        d = extract(p)
        tmp = j.with_suffix(".tmp")
        json.dump(d, open(tmp, "w"))
        tmp.rename(j)
    last = saves[-1]
    j = out / (dstr(dkey(os.path.basename(last))).replace(".", "-") + ".json")
    if not j.exists():
        json.dump(extract(last), open(j, "w"))
    return out


def load_samples(edir: Path) -> list:
    out = []
    for f in glob.glob(str(edir / "*.json")):
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        if "countries" not in d or not d.get("geo"):
            continue
        d["_date"] = dkey(d.get("date") or Path(f).stem)
        out.append(d)
    return sorted(out, key=lambda d: d["_date"])


def load_dumps(outdir: str) -> list:
    out = []
    for f in glob.glob(os.path.join(outdir, "*.json")):
        if not re.match(r"\d{4}-\d+-\d+\.json$", os.path.basename(f)):
            continue
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        d["_date"] = dkey(d.get("date") or Path(f).stem)
        out.append(d)
    return sorted(out, key=lambda d: d["_date"])


# ---------------------------------------------------------------- analysis

# watch list in this mod's tags: HND = India, NRK/STK = the two Koreas before unification as KOR, BOZ/AOZ/FOZ =
# western occupation zones, PER = Iran, PAL/LEV = Palestine mandate and successors, DAI/VNM = Vietnam and Indochina
ALWAYS = ["USA", "RUS", "GBR", "FRA", "PRC", "ROC", "JAP", "GER", "DDR", "BOZ", "AOZ", "FOZ", "KOR", "NRK", "STK",
          "HND", "PAK", "IDS", "EGY", "PER", "PAL", "LEV", "CUB", "DAI", "VNM"]
GP_SERIES = ["USA", "RUS", "GBR", "FRA", "ITA", "GER", "DDR", "JAP", "PRC", "ROC", "HND"]
MAJOR_RANKS = {"superpower": 0, "great_power": 1, "major_power": 2, "minor_power": 3, "unrecognized_major_power": 4}
COLONIAL = {"GBR", "FRA", "POR", "NET", "BEL", "SPA", "ITA"}
EUROPE_FILES = ("00_", "01_", "02_", "15_")  # state_regions files outside the colonial world (Europe, Russia)


def state_regions() -> dict:
    """state key -> state_regions file name, from the mod's map_data."""
    out = {}
    for f in glob.glob(str(REPO / "map_data/state_regions/*.txt")):
        for k in re.findall(r"^(STATE_\w+)\s*=", open(f, encoding="utf-8-sig", errors="replace").read(), re.M):
            out[k] = os.path.basename(f)
    return out


def is_colonial_states(states, regions) -> bool:
    return bool(states) and not all(regions.get(s, "").startswith(EUROPE_FILES) for s in states)
COUP_VARS = re.compile(r"cwp_coup_(recent|caretaker|resolved|plotter|rolling|sponsor_exposed|cooldown)$|cwp_ebloc_putsch_(won|failed)_var$")
NONDEMO_DOP = {"single_party_state", "autocracy", "oligarchy", "technocracy", "council_republic"}

DIVIDED = {
    "Korea": ["STATE_SEOUL", "STATE_BUSAN", "STATE_YANGHO", "STATE_SARIWON", "STATE_PYONGYANG"],
    "Germany": ["STATE_SCHLESWIG_HOLSTEIN", "STATE_HANNOVER", "STATE_ELBE", "STATE_WESTPHALIA", "STATE_RUHR",
                "STATE_NORTH_RHINE", "STATE_RHINELAND", "STATE_HESSE", "STATE_FRANCONIA", "STATE_BAVARIA",
                "STATE_WURTTEMBERG", "STATE_BADEN", "STATE_BRUNSWICK",
                "STATE_MECKLENBURG", "STATE_POMERANIA", "STATE_BRANDENBURG", "STATE_ANHALT", "STATE_SAXONY",
                "STATE_LOWER_SILESIA", "STATE_UPPER_SILESIA", "STATE_EAST_PRUSSIA",
                "STATE_WEST_PRUSSIA", "STATE_POSEN", "STATE_AUSTRIA"],
    "Vietnam": ["STATE_TONKIN", "STATE_ANNAM", "STATE_MEKONG"],
    "Palestine/Israel": ["STATE_PALESTINE", "STATE_COASTAL_PLAIN", "STATE_SINAI", "STATE_TRANSJORDAN"],
    "India/Pakistan": ["STATE_PUNJAB", "STATE_HILL_PUNJAB", "STATE_DELHI", "STATE_SINDH", "STATE_KASHMIR",
                       "STATE_EAST_BENGAL", "STATE_WEST_BENGAL", "STATE_ASSAM", "STATE_BALUCHISTAN",
                       "STATE_QUETTA", "STATE_PASHTUNISTAN"],
    "China/Taiwan": ["STATE_FORMOSA", "STATE_BEIJING", "STATE_NANJING", "STATE_QINGHAI", "STATE_JIANGSU", "STATE_SUZHOU",
                     "STATE_ZHEJIANG", "STATE_FUJIAN", "STATE_GUANGDONG", "STATE_SHAOZHOU", "STATE_GUANGXI",
                     "STATE_HUNAN", "STATE_HENAN", "STATE_SHANDONG", "STATE_SHANXI", "STATE_SICHUAN",
                     "STATE_CHONGQING", "STATE_YUNNAN", "STATE_GUIZHOU", "STATE_JIANGXI", "STATE_EASTERN_HUBEI",
                     "STATE_WESTERN_HUBEI", "STATE_NORTHERN_ANHUI", "STATE_SOUTHERN_ANHUI", "STATE_XIAN",
                     "STATE_GANSU", "STATE_NINGXIA", "STATE_ZHILI", "STATE_SHENGJING", "STATE_SOUTHERN_MANCHURIA",
                     "STATE_NORTHERN_MANCHURIA", "STATE_HINGGAN", "STATE_DZUNGARIA",
                     "STATE_TIANSHAN", "STATE_LHASA", "STATE_URGA", "STATE_ULIASTAI", "STATE_ALXA"],
}

JE_FAMILIES = [
    ("decolonization", r"winds_of_change|decolon|colony|afr_minority|algeria|katanga|indochina|newfoundland"),
    ("intl orgs", r"^(un|nato|wp|imf|eur_communities|eur_csce)(_|$)"),
    ("nuclear", r"nuclear|atomic|arms_control"),
    ("coups", r"coup|putsch"),
    ("currency", r"currency|bretton"),
    ("divided nations", r"two_koreas|korea|german|ostpolitik|occupation|china|ccw|taiwan|vietnam|tmpl_disputed"),
    ("templates", r"^tmpl_"),
]


def je_family(t: str) -> str:
    k = t.replace("je_cwp_", "")
    for fam, rx in JE_FAMILIES:
        if re.search(rx, k):
            return fam
    pre = k.split("_")[0]
    if pre in ("eur", "ebloc", "mena", "latam", "asia", "usa", "afr"):
        return pre
    return "other"


class Run:
    def __init__(self, row: dict, names: Names):
        self.row, self.N = row, names
        self.outdir = row["outdir"]
        self.saves = saves_of(self.outdir)
        self.regions = state_regions()
        edir = econ_dir_for(row)
        self.econ_source = "econ_bench ingest" if edir else "fallback extract"
        self.edir = edir or fallback_econ(row, self.saves)
        self.S = load_samples(self.edir)
        self.D = load_dumps(self.outdir)
        from tools.aar.rawscan import scan_all, labels
        self.R = scan_all(self.saves, SCRATCH / row["run"].replace("/", "_") / "raw") if self.saves else []
        for r in self.R:
            r["_date"] = dkey(r["date"])
            r["_labels"] = labels(r)
        self.fix_rebel_samples()
        self.gaps = []
        if not self.D:
            self.gaps.append("no observer per-save dumps: wars/state owners/births come from econ samples only")
        if not self.S:
            raise SystemExit(f"aar: no econ samples for {row['run']}")

    def raw_at(self, date):
        """The raw scan of the save with this date (econ samples and dumps come from the same saves)."""
        return next((r for r in self.R if r["_date"] == tuple(date)), None)

    def fix_rebel_samples(self):
        """Econ samples ingested before econ_bench 9c9938ac2 let civil-war rebels overwrite their country's entry
        (same definition). Re-extract, with the fixed parser, the samples whose save had rebels sharing a live
        tag, cached on the HDD scratch; other samples are unaffected."""
        from tools.econ_bench.save import extract
        out = SCRATCH / self.row["run"].replace("/", "_") / "econ-rebelfix"
        fixed = 0
        for i, smp in enumerate(self.S):
            if smp.get("_rebelfix"):
                continue
            r = self.raw_at(smp["_date"])
            if not r:
                continue
            tags = {c["tag"] for c in r["countries"].values() if not c["civil_war"]}
            if not any(c["civil_war"] and c["tag"] in tags for c in r["countries"].values()):
                continue
            path = next((p for p in self.saves if dkey(os.path.basename(p)) == smp["_date"]), None)
            if not path:
                continue
            out.mkdir(parents=True, exist_ok=True)
            j = out / (dstr(smp["_date"]) + ".json")
            if not j.exists():
                print(f"aar: re-extracting {os.path.basename(path)} (civil-war rebels share a tag) ...", file=sys.stderr)
                d = extract(path)
                json.dump(d, open(j.with_suffix(".tmp"), "w"))
                j.with_suffix(".tmp").rename(j)
            d = json.load(open(j))
            d["_date"], d["_rebelfix"] = smp["_date"], True
            self.S[i] = d
            fixed += 1
        self.rebel_fixed = fixed

    @staticmethod
    def base(t):
        return (t or "").split("~")[0] or None

    # -- basics
    def country(self, s, t):
        return s["countries"].get(t)

    def geo(self, s, t):
        return s["geo"].get("countries", {}).get(t)

    def sample_at(self, year):
        c = [s for s in self.S if s["_date"][0] == year] or [s for s in self.S if s["_date"][0] == year - 1]
        return c[0] if c else None

    def sample_points(self):
        pts, seen = [], set()
        for y in [1946] + list(range(1950, 1990, 5)):
            s = self.sample_at(y) if y != 1946 else self.S[0]
            if s and id(s) not in seen:
                pts.append(s)
                seen.add(id(s))
        if id(self.S[-1]) not in seen:
            pts.append(self.S[-1])
        return pts

    def name(self, t, s=None):
        g = self.geo(s, t) if s else None
        return self.N.tag(t, g and g.get("government"), g and g.get("laws"))

    @staticmethod
    def bloc_name(b):
        n = b.get("name") or "?"
        return f"{b.get('leader')}-led bloc" if n.isdigit() else n

    def bloc_subjects(self, s):
        """Bloc id/name -> subjects counted as members. In the save a core member has power_bloc_as_core=<bloc id>;
        a subject of a member has power_bloc_join_date but no power_bloc_as_core (checked on 1962.2.1: all 22 such
        countries are subjects, and subjects of non-members have no join date). geo.py keeps this as in_bloc=True
        with bloc_core=None; the bloc is the one of the overlord chain (overlords from the nearest observer dump,
        which also lists the mod's occupation_statute / soviet_control_commission pacts)."""
        geo = s["geo"].get("countries", {})
        core = {t: g.get("bloc_core") for t, g in geo.items() if g.get("bloc_core")}
        d = self.dump_near(s["_date"])
        over = {x["subject"]: x["overlord"] for x in (d or {}).get("subjects", [])}
        if not d:
            over = {t: (g.get("subject_of") or {}).get("overlord") for t, g in geo.items() if g.get("subject_of")}
        out = defaultdict(list)
        for t, g in geo.items():
            if g.get("bloc_core") or not g.get("in_bloc") or "~" in t:
                continue
            o, seen = over.get(t), 0
            while o and o not in core and seen < 5:
                o, seen = over.get(o), seen + 1
            if o in core:
                out[core[o]].append(t)
        return out

    def bloc_of(self, s):
        out = {}
        subs = self.bloc_subjects(s)
        for b in s["geo"].get("blocs", []):
            nm = self.bloc_name(b)
            if b.get("leader"):
                out[b["leader"]] = nm
            for m in b.get("members", []) + subs.get(b["name"], []):
                out[m] = nm
        return out

    # -- 1. country snapshots
    def snapshot(self, s, t, blocs):
        c, g = self.country(s, t) or {}, self.geo(s, t) or {}
        r = g.get("ruler") or {}
        so = g.get("subject_of") or {}
        d = self.dump_near(s["_date"])
        if d is not None:  # dumps list every pact type, incl. occupation_statute / soviet_control_commission
            so = next(({"overlord": x["overlord"], "type": x["type"]} for x in d.get("subjects", []) if x["subject"] == t), {})
        return {
            "tag": t, "name": self.name(t, s), "rank": c.get("rank"),
            "government": g.get("government") or c.get("government"),
            "ruler": {"name": self.N.person(r.get("name")), "ig": r.get("ig"), "ideology": r.get("ideology")} if r else None,
            "government_igs": g.get("government_igs", []), "ruling_parties": g.get("ruling_parties", []),
            "key_laws": g.get("key_laws", {}),
            "gdp": c.get("gdp"), "gdp_per_capita": c.get("gdp_per_capita"), "population": c.get("population"),
            "sol": c.get("sol"), "bloc": blocs.get(t) or g.get("bloc_core"),
            "overlord": so.get("overlord"), "subject_type": so.get("type"), "at_war": g.get("at_war"),
            "in_default": c.get("in_default"),
        }

    def snapshots(self):
        out = []
        for s in self.sample_points():
            blocs = self.bloc_of(s)
            top = sorted((t for t, c in s["countries"].items() if c.get("gdp") and "~" not in t),
                         key=lambda t: -s["countries"][t]["gdp"])[:15]
            tags = top + [t for t in ALWAYS if t in s["countries"] and t not in top]
            out.append({"date": dstr(s["_date"]), "top15": top,
                        "countries": [self.snapshot(s, t, blocs) for t in tags]})
        return out

    # -- 2. blocs
    def blocs(self):
        out = []
        for s in self.sample_points():
            subs = self.bloc_subjects(s)
            out.append({"date": dstr(s["_date"]), "blocs": [
                {"name": self.bloc_name(b), "leader": b.get("leader"), "identity": b.get("identity"),
                 "cohesion": b.get("cohesion"), "founded": b.get("founded"), "members": b.get("members", []),
                 "subject_members": sorted(subs.get(b["name"], []))}
                for b in s["geo"].get("blocs", [])]})
        return out

    def bloc_series(self):
        """Every save (raw scans): per power bloc, cohesion min/max with dates, inactive spells, member-count range, the
        cwp_ modifiers seen, founding date and founder, first/last save seen. Bloc ids are stable across saves."""
        series = {}
        for r in self.R:
            tag = {cid: c["tag"] for cid, c in r["countries"].items()}
            ncore = defaultdict(int)
            for c in r["countries"].values():
                if c.get("bloc_core"):
                    ncore[c["bloc_core"]] += 1
            for bid, b in (r.get("blocs") or {}).items():
                x = series.setdefault(bid, {"id": bid, "identity": (b.get("identity") or "").replace("identity_", ""),
                                            "founded": ".".join((b.get("founded") or "").split(".")[:3]) or None,
                                            "founder": tag.get(b.get("founder")), "saves": 0,
                                            "first_seen": dstr(r["_date"]), "modifiers": set(), "inactive": [], "leaders": []})
                d = dstr(r["_date"])
                nm = b.get("name") or (self.N.clean(self.N.loc.get(b["name_key"], b["name_key"])) if b.get("name_key") else None)
                if nm:
                    x["name"] = nm  # latest name wins (blocs can be renamed)
                x.setdefault("name", None)
                x["saves"] += 1
                x["last_seen"] = d
                x["modifiers"] |= set(b.get("modifiers") or [])
                lt = tag.get(b.get("leader"))
                if lt and (not x["leaders"] or x["leaders"][-1][0] != lt):
                    x["leaders"].append([lt, d])
                coh = b.get("cohesion")
                if coh is not None:
                    if "min" not in x or coh < x["min"][0]:
                        x["min"] = [coh, d]
                    if "max" not in x or coh > x["max"][0]:
                        x["max"] = [coh, d]
                    x["below30"] = x.get("below30", 0) + (coh < 30)
                    x["last"] = [coh, d]
                n = ncore.get(bid, 0)
                x["core_min"], x["core_max"] = min(x.get("core_min", n), n), max(x.get("core_max", n), n)
                if b.get("status") == "inactive":
                    if x["inactive"] and x["inactive"][-1][2] == x["saves"] - 1:
                        x["inactive"][-1][1], x["inactive"][-1][2] = d, x["saves"]
                    else:
                        x["inactive"].append([d, d, x["saves"]])
        out = []
        for x in series.values():
            x["modifiers"] = sorted(x["modifiers"])
            x["inactive"] = [[a, b] for a, b, _ in x["inactive"]]
            out.append(x)
        return sorted(out, key=lambda x: (-x["saves"], dkey(x["first_seen"]), x["id"]))  # longest-lived first

    # -- owners helpers (dumps)
    def owners(self, d):
        return d.get("state_owners", {}) if d else {}

    def tag_states(self, d, t):
        return [k for k, v in self.owners(d).items() if t in v]

    def dump_near(self, date):
        if not self.D:
            return None
        return min(self.D, key=lambda x: abs((dt.date(*x["_date"]) - dt.date(*date)).days))

    def dump_before(self, date):
        prev = [d for d in self.D if d["_date"] < date]
        return prev[-1] if prev else None

    def dump_after(self, date):
        nxt = [d for d in self.D if d["_date"] > date]
        return nxt[0] if nxt else None

    def geo_at_or_after(self, date):
        c = [s for s in self.S if s["_date"] >= date]
        return c[0] if c else None

    def geo_after(self, date):
        c = [s for s in self.S if s["_date"] > date]
        return c[0] if c else None

    def geo_before(self, date):
        c = [s for s in self.S if s["_date"] < date]
        return c[-1] if c else None

    # -- 3. wars
    def wars(self):
        W = {}
        for d in self.D:
            for w in d.get("wars", []):
                if not w.get("participants"):
                    continue
                e = W.setdefault(w["id"], {"id": w["id"], "start": w.get("start"), "first_seen": d["_date"],
                                           "participants": set(), "support": {}})
                e["last_seen"] = d["_date"]
                e["participants"] |= set(w["participants"])
                e["support"] = w["participants"]
                if w.get("peace_date"):
                    e["peace_date"] = w["peace_date"]
        meta = self._war_meta = {}
        for r in self.R:  # every save: play type, initiator/target (rebels as TAG~rebels), peace date, rebel ids
            L = r["_labels"]
            for wid, w in r["wars"].items():
                m = meta.setdefault(wid, {"rebel_ids": set()})
                for k in ("initiator", "target"):
                    if w.get(k):
                        m[k] = L.get(w[k], w[k])
                        m.setdefault(k + "_first", m[k])  # the play's target can change (a defender leader takes over)
                        if L.get(w[k], "").endswith("~rebels"):
                            m["rebel_ids"].add(w[k])
                if w.get("type"):
                    m["type"] = w["type"]
                if w.get("play") and w["play"] != "4294967295":
                    m["play"] = w["play"]
                if w.get("peace"):
                    m["peace"] = w["peace"]
                m.setdefault("start", w.get("start"))
                for c in w["participants"]:
                    if L.get(c, "").endswith("~rebels"):
                        m["rebel_ids"].add(c)
                        m.setdefault("rebel_tags", set()).add(L[c])
        # war goals of each war's diplomatic play, latest status per goal over every save that shows it
        by_play = {m["play"]: wid for wid, m in meta.items() if m.get("play")}
        for r in self.R:
            L = r["_labels"]
            for gid, g in (r.get("war_goals") or {}).items():
                wid = by_play.get(g.get("play"))
                if wid is None:
                    continue
                goals = meta[wid].setdefault("goals", {})
                rec = goals.setdefault(gid, {"type": g["type"], "holder": L.get(g["holder"], g["holder"]),
                                             "target": L.get(g["target"], g["target"]) if g.get("target") else None,
                                             "state": g.get("region"), "demand": g.get("demand"), "first_seen": dstr(r["_date"])})
                rec["status"], rec["method"], rec["last_seen"] = g.get("status"), g.get("method"), dstr(r["_date"])
                if g.get("status") == "executed" and "executed_by" not in rec:
                    rec["executed_by"] = dstr(r["_date"])
        for s in self.S:
            for w in s["geo"].get("wars", []):
                m = meta.setdefault(w["id"], {})
                for k in ("initiator", "target", "type"):
                    if w.get(k) and not m.get(k):
                        m[k] = w[k]
                if w.get("start") and w["id"] not in W and not self.D:
                    e = W.setdefault(w["id"], {"id": w["id"], "start": w["start"], "first_seen": s["_date"],
                                               "participants": set(), "support": {}})
                    e["last_seen"] = s["_date"]
                    e["participants"] |= set(w.get("participants", []))
        last = self.D[-1]["_date"] if self.D else self.S[-1]["_date"]
        out = []
        for wid, e in W.items():
            m = meta.get(wid, {})
            ongoing = e["last_seen"] == last
            ini, tgt, ty = m.get("initiator"), m.get("target"), m.get("type")
            parts = sorted(set(e["participants"]) | set(m.get("rebel_tags", ())))
            rec = {"id": wid, "start": e["start"], "first_seen": dstr(e["first_seen"]), "last_seen": dstr(e["last_seen"]),
                   "ongoing": ongoing, "peace_date": m.get("peace") or e.get("peace_date"), "initiator": ini, "target": tgt,
                   "type": ty, "participants": parts, "final_war_support": e["support"],
                   "rebels": sorted(m.get("rebel_tags", ())),
                   "target_first": m.get("target_first") if m.get("target_first") != tgt else None}
            rec["civil"] = bool(ty and re.search(r"revolution|civil_war|coup", ty)) or \
                bool(ini and tgt and self.base(ini) == self.base(tgt))
            if not ongoing:
                rec["rebel_result"] = self.rebel_result(m, e)
                if not rec["peace_date"]:  # the save drops long-ended wars; a won civil war leaves last_civil_war_date
                    rec["peace_date"] = next((x["end"] for x in rec["rebel_result"] or [] if x.get("end")), None)
            if m.get("goals"):
                pd = rec["peace_date"]
                for g in m["goals"].values():  # goals leave the save soon after peace: say what the last sighting means
                    if g["status"] == "active" and not ongoing:
                        g["fate"] = ("not enforced" if pd and dkey(g["last_seen"]) >= dkey(pd)
                                     else "active at the last save before peace; fate unknown")
                order = {"executed": 0, "active": 1, "discarded": 2}
                rec["war_goals"] = sorted(m["goals"].values(), key=lambda g: (order.get(g["status"], 3), g["demand"] != "primary_demand"))
            if not ongoing:
                rec["outcome"] = self.war_outcome(e, parts, ini, tgt, rec.get("war_goals") or [])
            out.append(rec)
        return sorted(out, key=lambda r: (dkey(r["start"] or "1946.1.1"), int(r["id"]) if str(r["id"]).isdigit() else 0))

    def rebel_result(self, m, e):
        """For a war fought by civil-war rebels: did a rebel country become the main country of its tag (the
        save records previous_definitions on it), or did it vanish?"""
        if not m.get("rebel_ids"):
            return None
        after = [r for r in self.R if r["_date"] > e["last_seen"]]
        if not after:
            return None
        ra = after[0]
        res = []
        for cid in sorted(m["rebel_ids"]):
            c = ra["countries"].get(cid)
            before = next((r["countries"][cid] for r in reversed(self.R) if r["_date"] <= e["last_seen"]
                           and cid in r["countries"]), None)
            tag = (before or c or {}).get("tag")
            if c and not c["civil_war"]:
                res.append({"tag": tag, "result": "rebels won", "end": c["last_cw"], "evidence":
                            f"rebel country {cid} is the main {tag} at {ra['date']}"
                            + (f" (previous_definitions {' '.join(c['prev'])}, last civil war {c['last_cw']})" if c["prev"] else "")})
            elif not c:
                won = self.secession_kept(m, e, tag)
                if won:
                    res.append({"tag": tag, "result": "rebels won (territory kept)", "end": None, "evidence":
                                f"rebel country {cid} gone by {ra['date']}, but {', '.join(won['states'][:6])} passed from "
                                f"{won['from']} to {won['to']} over the war (the rebels' land merged into an existing tag)"})
                else:
                    res.append({"tag": tag, "result": "rebels defeated", "evidence": f"rebel country {cid} gone by {ra['date']}"})
            else:
                res.append({"tag": tag, "result": "unresolved", "evidence": f"rebel country {cid} still in civil war at {ra['date']}"})
        return res

    def secession_kept(self, m, e, rebel_tag):
        """A vanished rebel country still won if its war's target lost states that ended up with the rebels' tag
        (e.g. Cape secessionists tagged BST whose states joined the existing Lesotho). Checked between the dump
        before the war and the dump after it."""
        tgt = self.base(m.get("target"))
        if not tgt or not rebel_tag or tgt == rebel_tag:
            return None
        before = self.dump_before(e["first_seen"]) or (self.D[0] if self.D else None)
        after = self.dump_after(e["last_seen"])
        if not before or not after:
            return None
        ob, oa = self.owners(before), self.owners(after)
        sts = sorted(st for st in ob if tgt in ob.get(st, []) and tgt not in oa.get(st, []) and rebel_tag in oa.get(st, []))
        return {"states": [self.N.state(x) for x in sts], "from": tgt, "to": rebel_tag} if sts else None

    def wars_between_saves(self, wars):
        """Wars the saves never show: war ids missing from every raw scan (start and end between two saves),
        and civil wars that ended between saves, from countries' last_civil_war_date changes not covered by a
        war seen in the saves."""
        # Every war stays in the save's war_manager (dead=yes after peace), so ids are known with their start;
        # wars that started and ended between two saves never had participants in a save.
        shown = {str(w["id"]) for w in wars}
        missing, first = [], {}
        for r in self.R:
            for k, w in r["wars"].items():
                if k in shown or k in first:
                    continue
                first[k] = (r["date"], w)
        for k, (d, w) in sorted(first.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
            missing.append({"id": k, "start": w.get("start"), "peace": w.get("peace"), "first_seen_dead": d,
                            "type": w.get("type"), "country": None})
        cover = defaultdict(list)
        for w in wars:
            for t in {self.base(w["initiator"]), self.base(w["target"])} | {self.base(x) for x in w.get("rebels") or []}:
                if t:
                    cover[t].append((dkey(w["start"] or "1946.1.1"), dkey(w.get("peace_date") or w["last_seen"])))
        ends, prev = [], {}
        for r in self.R:
            cur = {}
            for cid, c in r["countries"].items():
                if c.get("last_cw") and not c["civil_war"]:
                    cur[c["tag"]] = c["last_cw"]
            for t, d in cur.items():
                if prev and prev.get(t) != d:
                    dk = dkey(d)
                    if not any(a <= dk <= (b[0], b[1] + 6 if b[1] <= 6 else b[1], b[2]) or a <= dk <= (b[0] + 1, b[1], b[2])
                               for a, b in cover.get(t, [])):
                        ends.append({"tag": t, "civil_war_ended": d, "first_seen": r["date"]})
            prev = cur
        def days(d):
            y, m, dd = dkey(d)
            return y * 372 + m * 31 + dd
        # wars with a peace date first, each taking the civil-war end closest to its peace date
        for mw in sorted(missing, key=lambda x: x.get("peace") is None):
            lo, hi = dkey(mw["start"] or "1946.1.1"), dkey(mw["first_seen_dead"])
            cands = [x for x in ends if lo <= dkey(x["civil_war_ended"]) <= hi]
            ref = mw.get("peace") or mw["first_seen_dead"]
            hit = min(cands, key=lambda x: abs(days(x["civil_war_ended"]) - days(ref))) if cands else None
            if hit:
                mw["country"], mw["civil_war_ended"] = hit["tag"], hit["civil_war_ended"]
                ends.remove(hit)
        return {"missing_war_ids": missing, "civil_wars_ended": ends}

    def war_type(self, e):
        return self._war_meta.get(e["id"], {}).get("type")

    def war_outcome(self, e, parts, ini, tgt, goals=()):
        """Territory that moved to/from the war's principals (play initiator/target; with no play data, the
        participants of a small war) or to a tag born during the war; participants that ceased to exist."""
        principals = {self.base(ini), self.base(tgt)} - {None}
        # the sides of enforced war goals are principals too (a play's first target can be replaced as defender leader)
        principals |= {self.base(x) for g in goals if g["status"] == "executed" for x in (g.get("holder"), g.get("target")) if x}
        parts = sorted({self.base(p) for p in parts})
        many = not principals and len(parts) > 6
        if not principals and not many:
            principals = set(parts)
        before = self.dump_before(e["first_seen"]) or (self.D[0] if self.D else None)
        after = self.dump_after(e["last_seen"])
        notes, gone = [], []
        if before and after:
            ob, oa = self.owners(before), self.owners(after)
            eb, ea = set(before.get("existing_countries", [])), set(after.get("existing_countries", []))
            born = ea - eb
            moves, skipped = defaultdict(list), defaultdict(list)
            pset = set(parts)
            # a tag born in the window that took states from a participant that vanished is that participant's
            # successor (KOR from NRK/STK, PTG from ARG) and counts as a participant
            gone_parts = {t for t in pset if t in eb and t not in ea}
            pset |= {x for x in born if any(set(ob.get(st, [])) & gone_parts for st in oa if x in oa.get(st, []))}
            for st in set(ob) | set(oa):
                b, a = set(ob.get(st, [])), set(oa.get(st, []))
                gained, lost = a - b, b - a
                if many:  # no play data and a big coalition: territory cannot be tied to this war
                    continue
                if b != a and ((gained & principals) or ((lost & principals) and (gained & (pset | born)))):
                    key = (",".join(sorted(b)) or "-", ",".join(sorted(a)) or "-")
                    # credited only if a participant lost it and a participant gained it (rebels fold into their
                    # country's tag); moves from or to a non-participant (e.g. another country's rebels) are not
                    loser_ok = (lost & pset) or (not lost and b & pset)  # a share taken from a split state's owner
                    (moves if loser_ok and (gained & pset) else skipped)[key].append(st)
            for (b, a), sts in sorted(moves.items(), key=lambda kv: (-len(kv[1]), kv[0])):
                notes.append({"states": sorted(sts), "from": b, "to": a})
            not_credited_moves = [{"states": sorted(sts), "from": b, "to": a}
                                  for (b, a), sts in sorted(skipped.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
            vanished = sorted(t for t in parts if t in eb and t not in ea)
            # a participant that vanished counts as a war outcome only if it is a principal or its states went to a
            # principal; others (e.g. occupation zones merged by an event) are listed apart, not credited to the war
            takers = (principals | (pset - set(parts))) if not many else set(parts)  # principals and their successor tags
            gone = [t for t in vanished if t in principals or
                    any((set(oa.get(st, [])) - set(ob.get(st, []))) & takers for st in ob if t in ob.get(st, []))]
            unrelated = [t for t in vanished if t not in gone]
            if gone and many:  # territory not tied to the war, but say where the vanished tags' states went
                notes = [{"states": [], "from": ",".join(gone), "to": ",".join(sorted(
                    {o for st in set(ob) for o in oa.get(st, []) if set(ob.get(st, [])) & set(gone)} - set(gone)))}]
        res = {"state_changes": notes, "tags_gone": gone}
        if before and after and unrelated:
            res["tags_gone_not_attributed"] = unrelated
        if before and after and not_credited_moves:
            res["state_changes_not_credited"] = not_credited_moves
        if before and after:  # overlord changes among the war's participants inside its window
            pset_b = set(parts)
            # subjects a goal of this war aimed at (transfer/make/liberate subject, regime change)
            aimed = {self.base(g["target"]) for g in goals if g.get("target") and g["status"] != "discarded" and re.search(
                r"subject|make_|regime_change|puppet|dominion|protectorate", g["type"] or "")}
            s0 = {x["subject"]: (x["overlord"], x["type"]) for x in before.get("subjects", [])}
            s1 = {x["subject"]: (x["overlord"], x["type"]) for x in after.get("subjects", [])}
            def state(t, a, exists):
                return f"{a[0]} {a[1]}" if a else ("independent" if exists else "not existing")
            sub, sub_nc = [], []
            for t in sorted(set(s0) | set(s1)):
                a0, a1 = s0.get(t), s1.get(t)
                if a0 == a1:
                    continue
                if not ({t, (a0 or ("",))[0], (a1 or ("",))[0]} & pset_b):
                    continue
                row = {"subject": t, "before": state(t, a0, t in eb), "after": state(t, a1, t in ea)}
                moved_between = bool(a0 and a1 and a0[0] != a1[0] and a0[0] in pset_b and a1[0] in pset_b)
                (sub if (t in aimed or t in principals or moved_between) else sub_nc).append(row)
            if sub:
                res["subject_changes"] = sub
            if sub_nc:
                res["subject_changes_not_credited"] = sub_nc
        # regime change of the target/initiator across the war (revolutions)
        g0, g1 = self.geo_before(e["first_seen"]), self.geo_after(e["last_seen"])
        if g0 and g1 and (self.base(ini) == self.base(tgt) or re.search(r"revolution|civil_war|coup", str(self.war_type(e)))):
            ch = {}
            for t in {self.base(ini), self.base(tgt)} - {None}:
                a, b = self.geo(g0, t) or {}, self.geo(g1, t) or {}
                if a.get("government") != b.get("government") and a and b:
                    first = next((x for x in self.S if g0["_date"] < x["_date"] <= g1["_date"]
                                  and (self.geo(x, t) or {}).get("government") not in (None, a.get("government"))), g1)
                    ch[t] = [a.get("government"), b.get("government"), dstr(first["_date"])]
            if ch:
                res["government_changes"] = ch
        return res

    # -- 4. births and deaths
    def births_deaths(self):
        out = {"births": [], "deaths": [], "independence": [], "became_subject": []}
        if self.D:
            seq = [(d["_date"], set(d.get("existing_countries", [])), d) for d in self.D]
        else:
            seq = [(s["_date"], {t for t in s["countries"]}, None) for s in self.S]
        for (d0, e0, x0), (d1, e1, x1) in zip(seq, seq[1:]):
            for t in sorted(e1 - e0):
                sts = self.tag_states(x1, t) if x1 else []
                # owners that lost a share of the state (co-owners of a split state that kept theirs are not counted)
                prev = Counter(o for st in sts for o in set(self.owners(x0).get(st, [])) - set(self.owners(x1).get(st, []))
                               if o != t) if x0 else Counter()
                ov = next((s["overlord"] for s in (x1 or {}).get("subjects", []) if s["subject"] == t), None)
                rec = {"tag": t, "date": dstr(d1), "after": dstr(d0), "states": sts, "former_owners": dict(prev), "overlord": ov}
                rec["decolonization"] = bool(set(prev) & COLONIAL or (ov in COLONIAL)) and is_colonial_states(sts, self.regions)
                out["births"].append(rec)
            for t in sorted(e0 - e1):
                sts = self.tag_states(x0, t) if x0 else []
                nxt = Counter(o for st in sts for o in set(self.owners(x1).get(st, [])) - set(self.owners(x0).get(st, []))) if x1 else Counter()
                out["deaths"].append({"tag": t, "date": dstr(d1), "after": dstr(d0), "states": sts, "absorbed_by": dict(nxt)})
            if x0 and x1:
                s0 = {s["subject"]: s for s in x0.get("subjects", [])}
                s1 = {s["subject"]: s for s in x1.get("subjects", [])}
                for t in sorted(set(s0) - set(s1)):
                    if t in e1:
                        out["independence"].append({"tag": t, "date": dstr(d1), "after": dstr(d0),
                                                    "from": s0[t]["overlord"], "type": s0[t]["type"],
                                                    "decolonization": s0[t]["overlord"] in COLONIAL and s0[t]["type"] != "military_occupation"
                                                    and is_colonial_states(self.tag_states(x1, t), self.regions)})
                for t in sorted(set(s1) - set(s0)):
                    if t in e0:
                        out["became_subject"].append({"tag": t, "date": dstr(d1), "of": s1[t]["overlord"], "type": s1[t]["type"]})
        out["culture_swaps"] = self.culture_swaps()
        return out

    def culture_swaps(self):
        """Countries whose primary cultures were replaced by their overlord's (vanilla da_change_culture): between
        two raw scans the primary-culture set changes, none of the old cultures stays, and every new one is a
        primary culture of the country's overlord at that save."""
        out = []
        prev = None
        for r in self.R:
            if "cultures" not in next(iter(r["countries"].values()), {}):
                return []
            if prev:
                d = self.dump_near(r["_date"])
                over = {x["subject"]: x["overlord"] for x in (d or {}).get("subjects", [])}
                main = {c["tag"]: c for c in r["countries"].values() if not c["civil_war"]}
                pmain = {c["tag"]: c for c in prev["countries"].values() if not c["civil_war"]}
                for t, c in main.items():
                    p = pmain.get(t)
                    if not p or set(p["cultures"]) == set(c["cultures"]) or not c["cultures"]:
                        continue
                    o = over.get(t) or next((x["overlord"] for x in (self.dump_near(prev["_date"]) or {}).get("subjects", [])
                                             if x["subject"] == t), None)
                    oc = set((main.get(o) or {}).get("cultures") or [])
                    if o and oc and set(c["cultures"]) <= oc and not (set(p["cultures"]) & set(c["cultures"])):
                        out.append({"tag": t, "between": [dstr(prev["_date"]), dstr(r["_date"])], "overlord": o,
                                    "from": p["cultures"], "to": c["cultures"]})
            prev = r
        return out

    # -- 5. government changes
    def gov_changes(self, wars):
        civil = defaultdict(list)
        for w in wars:
            if w["civil"]:
                for t in {self.base(w["initiator"]), self.base(w["target"])} - {None}:
                    civil[t].append(w)
        putsch = self.var_first_seen(r"putsch_won|putsch_failed")
        out = []
        for s0, s1 in zip(self.S, self.S[1:]):
            for t, g1 in s1["geo"].get("countries", {}).items():
                g0 = self.geo(s0, t)
                if not g0 or "~" in t:
                    continue
                r0, r1 = g0.get("ruler") or {}, g1.get("ruler") or {}
                diff = {}
                if g0.get("government") != g1.get("government"):
                    diff["government"] = [g0.get("government"), g1.get("government")]
                if r0.get("ig") != r1.get("ig"):
                    diff["ruler_ig"] = [r0.get("ig"), r1.get("ig")]
                if sorted(g0.get("ruling_parties") or []) != sorted(g1.get("ruling_parties") or []):
                    diff["ruling_parties"] = [g0.get("ruling_parties"), g1.get("ruling_parties")]
                if not diff:
                    continue
                kind, why = self.classify(t, s0, s1, g0, g1, diff, civil, putsch)
                c1 = s1["countries"].get(t, {})
                out.append({"tag": t, "between": [dstr(s0["_date"]), dstr(s1["_date"])], "changes": diff,
                            "ruler": [self.N.person(r0.get("name")), self.N.person(r1.get("name"))], "kind": kind, "evidence": why,
                            "rank": c1.get("rank"), "gdp": c1.get("gdp") or 0,
                            "dop": [(g0.get("key_laws") or {}).get("distribution_of_power"),
                                    (g1.get("key_laws") or {}).get("distribution_of_power")]})
        return out

    def classify(self, t, s0, s1, g0, g1, diff, civil, putsch):
        for w in civil.get(t, []):
            ws, we = dkey(w["first_seen"]), dkey(w["last_seen"])
            if ws <= s1["_date"] and we >= s0["_date"] and (not w["ongoing"] or "government" in diff):
                return "revolution/civil war", f"war {w['id']} ({w['type']}) {w['first_seen']}..{w['last_seen']}"
        for c in self.coup_onsets:
            if c["tag"] == t and c["var"] in ("cwp_coup_recent", "cwp_coup_caretaker") and s0["_date"] < dkey(c["date"]) <= s1["_date"]:
                return "coup (coup system)", f"{c['var']} set on {t} by {c['date']}"
        for (tag, var), d in putsch.items():
            if tag == t and s0["_date"] < d <= s1["_date"]:
                return ("putsch (ebloc)" if "won" in var else "failed putsch (ebloc)"), f"{var} set by {dstr(d)}"
        succ = [j["type"] for x in self.S if s0["_date"] <= x["_date"] <= s1["_date"]
                for j in x["geo"].get("journal_entries", []) if j.get("country") == t and "succession" in j["type"]]
        dop0 = (g0.get("key_laws") or {}).get("distribution_of_power")
        dop1 = (g1.get("key_laws") or {}).get("distribution_of_power")
        r1 = (g1.get("ruler") or {}).get("ig")
        if "government" not in diff and dop1 and dop1 not in NONDEMO_DOP and dop0 == dop1:
            return "election (inferred)", f"same government type, distribution of power {dop1}"
        if succ and ("ruler_ig" in diff or "government" not in diff):
            return "succession (JE)", f"{succ[0]} active for {t} in the interval"
        if r1 == "armed_forces" and "ruler_ig" in diff and dop1 in NONDEMO_DOP | {None}:
            # an old predecessor and no coup-system flag (checked above) points to natural succession, not a coup
            born = (g0.get("ruler") or {}).get("born")
            try:  # age at the earlier sample, month precision (the change happened somewhere in the interval)
                by, bm = (int(x) for x in born.split(".")[:2])
                age = round((s0["_date"][0] * 12 + s0["_date"][1] - by * 12 - bm) / 12, 1)
            except (AttributeError, ValueError, TypeError):
                age = None
            if age is not None and age >= 75:
                return "succession/other", f"predecessor aged about {age}, no coup flag; new ruler from armed_forces"
            return "coup? (military ruler, inferred)", f"ruler IG now armed_forces, distribution of power {dop1}"
        if "government" in diff and dop0 != dop1:
            return "regime change (law)", f"distribution of power {dop0} -> {dop1}"
        return "succession/other", ""

    # -- 6. journal entries and flags
    def journal_entries(self):
        ep = {}
        last = self.S[-1]["_date"]
        for s in self.S:
            seen = set()
            for j in s["geo"].get("journal_entries", []):
                k = (j["type"], j.get("country") or "global")
                if k in seen:
                    continue
                seen.add(k)
                e = ep.get(k)
                if e and e["last_idx"] == self.S.index(s) - 1:
                    e["last"], e["last_idx"] = s["_date"], self.S.index(s)
                    e["bars"] = j.get("bars") or {}
                else:
                    ep[(k, s["_date"])] = ep.pop(k) if k in ep else None
                    ep[k] = {"type": j["type"], "country": j.get("country"), "first": s["_date"], "last": s["_date"],
                             "last_idx": self.S.index(s), "bars": j.get("bars") or {}, "involved": j.get("involved", [])}
        eps = [v for k, v in ep.items() if v and isinstance(k[0], str) and not isinstance(k[1], tuple)]
        eps += [v for k, v in ep.items() if v and isinstance(k[1], tuple)]
        fam = defaultdict(list)
        for e in eps:
            rec = {"type": e["type"], "country": e["country"], "first_seen": dstr(e["first"]),
                   "last_seen": dstr(e["last"]), "active_at_end": e["last"] == last,
                   "final_bars": {k: round(v, 1) for k, v in e["bars"].items()}}
            if not rec["active_at_end"]:
                nxt = [s for s in self.S if s["_date"] > e["last"]]
                rec["gone_by"] = dstr(nxt[0]["_date"]) if nxt else None
                rec["outcome_vars"] = self.outcome_vars(e["country"], e["type"], e["first"], nxt[0]["_date"] if nxt else last)
            fam[je_family(e["type"])].append(rec)
        for v in fam.values():
            v.sort(key=lambda r: (r["type"], dkey(r["first_seen"])))
        return dict(fam)

    def outcome_vars(self, tag, jtype, d0, d1):
        """cwp_ variables/flags first set while the JE ran or by the sample after it closed, named with the JE's own
        prefix (cwp_<family>_<word>, cwp_<word>, or the entry's initials, e.g. german_question -> cwp_gq_) and reading
        like an outcome (outcome, concluded, done, won, ...). Global JEs also list country-scoped hits (TAG:var)."""
        words = jtype.replace("je_cwp_", "").split("_")
        fam = words[0] in ("tmpl", "ebloc", "eur", "usa", "afr", "mena", "latam", "asia")
        core = words[1:] if fam else words
        pres = {"cwp_" + "_".join(words[:2] if fam else words[:1])}
        if jtype in JE_VAR_PREFIX:
            pres.add(JE_VAR_PREFIX[jtype])
        elif len(core) > 1:  # initials (german_question -> cwp_gq_), only when the entry has no variables of its own name
            base = "cwp_" + "_".join(words[:2] if fam else words[:1]) + "_"
            if not any(v.startswith(base) for _, v in self._var_first):
                ini = "".join(w[0] for w in core if w)
                pres.add("cwp_" + ("_".join([words[0], ini]) if fam else ini) + "_")
        rx = re.compile(r"(_|^)(outcome|done|won|failed|complete|completed|concluded|success|lost|ended|accepted|rejected|"
                        r"joined|admitted|signed|ratified|result|proclaimed|unification|unitary)(_|$)")
        hits = []
        for (t, v), d in self._var_first.items():
            if not (d0 <= d <= d1 and any(v.startswith(pr) for pr in pres) and rx.search(v)):
                continue
            if t == tag or (t == "global" and tag is None):
                hits.append(v)
            elif tag is None and t != "global":
                hits.append(f"{t}:{v}")
        hits = sorted(set(hits), key=lambda v: (":" in v, v))  # the entry's own (global) variables first
        return hits[:8] + ([f"+{len(hits) - 8} more"] if len(hits) > 8 else [])

    def var_first_seen(self, rx=None):
        rx = re.compile(rx) if rx else None
        return {k: d for k, d in self._var_first.items() if not rx or rx.search(k[1])}

    def build_var_index(self):
        """First-seen dates of cwp_ variables. Country scope comes from the raw scans, which keep timed variables
        (cwp-save-dump drops those, so they used to show only in its unscoped flag list); global scope from the
        dumps' global variables and from flags that no country holds. Also records coup-system onsets per country
        (variable absent in the previous save, present in this one)."""
        first, onsets, prev = {}, [], {}
        country_vars = set()
        for r in self.R:
            cur = {}
            for cid, c in r["countries"].items():
                lab = r["_labels"][cid]
                cur.setdefault(lab, set()).update(c["vars"])
            for lab, vs in cur.items():
                country_vars |= vs
                for v in vs:
                    first.setdefault((lab, v), r["_date"])
                    if COUP_VARS.match(v) and v not in prev.get(lab, set()) and prev:
                        onsets.append({"tag": lab, "var": v, "date": r["date"]})
            prev = cur
        for d in self.D:
            for v in d.get("global_cwp_variables", {}):
                first.setdefault(("global", v), d["_date"])
            for f in d.get("cwp_flags", []):
                if f not in country_vars or not self.R:
                    first.setdefault(("global", f), d["_date"])
            if not self.R:
                for t, vs in d.get("country_cwp_variables", {}).items():
                    for v in vs:
                        first.setdefault((t, v), d["_date"])
        self._var_first = first
        self.coup_onsets = onsets

    UNION_COUNT = re.compile(r"^cwp_union_count_([a-z]+)_([A-Z0-9]+)$")

    def union_counts(self):
        """Major-union run counters (cwp_union_count_<KIND>_<U>, global variables set by the major-unions branch):
        value in the last dump that has them and the date each first appeared. {} when the build has no unions."""
        out = {}
        for d in reversed(self.D):
            gv = d.get("global_cwp_variables", {}) or {}
            hits = {k: v for k, v in gv.items() if self.UNION_COUNT.match(k)}
            if hits:
                for k, v in hits.items():
                    kind, u = self.UNION_COUNT.match(k).groups()
                    try:
                        val = v["value"] if isinstance(v, dict) else v
                    except (KeyError, TypeError):
                        val = v
                    first = self._var_first.get(("global", k))
                    out.setdefault(u, {})[kind] = {"count": val, "first_seen": dstr(first) if first else None}
                break
        return out

    ENDING = re.compile(r"^cwp_end_(.+?)__(.+)$")

    def ending_counts(self):
        """Outcome ledger (cwp_record_ending, docs/agents/areas/outcome-variance.md): global counters
        cwp_end_<JE>__<END> in the last dump that has them, with first-seen dates, and the countries holding the
        matching country variable. {"ledger": False} when the build predates the ledger."""
        out, ledger = {}, False
        for d in reversed(self.D):
            gv = d.get("global_cwp_variables", {}) or {}
            hits = {k: v for k, v in gv.items() if self.ENDING.match(k)}
            if hits:
                ledger = True
                for k, v in hits.items():
                    je, end = self.ENDING.match(k).groups()
                    val = v.get("value", v) if isinstance(v, dict) else v
                    first = self._var_first.get(("global", k))
                    out.setdefault(je, {})[end] = {"count": val, "first_seen": dstr(first) if first else None, "countries": []}
                break
        for (scope, v), when in sorted(self._var_first.items(), key=lambda kv: dkey(dstr(kv[1]))):
            m = self.ENDING.match(v)
            if scope != "global" and m:
                je, end = m.groups()
                out.setdefault(je, {}).setdefault(end, {"count": None, "first_seen": None, "countries": []})["countries"].append(
                    {"tag": scope, "first_seen": dstr(when)})
        if not ledger and self.row.get("sha"):  # a ledger build that reached no ending still counts in the denominators
            try:
                ledger = subprocess.run(["git", "-C", str(REPO), "cat-file", "-e", f"{self.row['sha']}:{LEDGER_PATH}"],
                                        capture_output=True, timeout=60).returncode == 0
            except (subprocess.SubprocessError, OSError):
                pass
        return {"ledger": ledger, "endings": out, "targets": load_targets(self.row.get("sha"))}

    def notable_flags(self):
        start = self.D[0]["_date"] if self.D else None
        rx = re.compile(r"done|won|fail|complete|conclu|split|fired|released|crisis|independ|reunif|unif|founded|"
                        r"collapse|revolution|coup|putsch|treaty|accept|reject|victory|defeat|withdraw|partition|bomb|test")
        out = []
        for (t, v), d in self._var_first.items():
            if not rx.search(v) or re.search(r"cooldown|_cd$|_cd_|flavor|snapshot|_prev|recent", v):
                continue
            out.append({"scope": t, "name": v, "first_seen": dstr(d)})
        return sorted(out, key=lambda r: (dkey(r["first_seen"]), r["scope"], r["name"]))

    # -- 7. divided countries
    def divided(self):
        out = {}
        pts = self.sample_points()
        for nm, states in DIVIDED.items():
            rows = []
            states = [x for x in states if x in self.regions]
            for s in pts:
                d = min(self.D, key=lambda x: abs((dt.date(*x["_date"]) - dt.date(*s["_date"])).days)) if self.D else None
                own = self.owners(d)
                by = defaultdict(list)
                for st in states:
                    if st in own:
                        by["/".join(own[st]) or "-"].append(st)
                rows.append({"date": dstr(d["_date"]) if d else dstr(s["_date"]), "owners": dict(by)})
            out[nm] = rows
        return out

    # -- 9. population vs history
    def population(self):
        """Never raises: any failure falls back to the own-scan rows with the error recorded for section 9."""
        try:
            return self._population()
        except Exception as e:
            self.popmon_error = f"population merge failed: {type(e).__name__}: {e}"
            self.gaps.append(f"population section: {self.popmon_error}; showing this tool's own scan")
            try:
                rows = self.population_own()
            except Exception:
                return []
            for r in rows:
                r["source"] = {"pop": "aar-scan", "urban": "aar-scan", "natural": "aar-scan", "growth": "aar-scan"}
            return rows

    def _population(self):
        """Population vs history. Single source: the economy thread's popmon (`python3 -m tools.econ_bench popmon`),
        which reads the saves nearest 1 January of each decade for population, its history reference, average SoL,
        the urbanization proxy, DERIVED birth and death rates (the build's NPops curve times the recorded modifiers) and
        migration. Run from the repo if it has popmon, else from AAR_POPMON_TREE (default
        ~/forge/worktrees/econ-bench-popmon). Falls back to this tool's own scan (population_own) for anything popmon
        lacks (tags it does not track, e.g. DDR; or no popmon at all). Each row names the source of each column."""
        try:
            own = {(r["tag"], r["decade"]): r for r in self.population_own()}
        except Exception as e:  # never lose the whole extract over the population section
            own = {}
            self.own_scan_error = f"{type(e).__name__}: {e}"
            self.gaps.append(f"own population scan failed ({self.own_scan_error}): tags popmon lacks and the n column are missing")
        try:
            pm = self.popmon()
        except Exception as e:
            pm = None
            self.popmon_error = f"{type(e).__name__}: {e}"
            self.gaps.append(f"popmon unavailable ({self.popmon_error}); population section uses this tool's own scan")
        if not pm:
            for r in own.values():
                r["source"] = {"pop": "aar-scan", "urban": "aar-scan", "natural": "aar-scan"}
            return list(own.values())
        res, curve = pm
        self.mig_totals = []
        game_tag = {"IND": "HND", "IDN": "IDS", "NGA": "SOK", "IRN": "PER"}  # popmon keys -> the game tags used elsewhere
        for x in res.get("rows", []):
            if x.get("memo") or x["key"] == "INDIA_UNDIV":  # aggregates of other rows: would double count
                continue
            ys = sorted(x.get("by_year", {}).items(), key=lambda kv: int(kv[0]))
            ws = [(y, e["mig"]) for y, e in ys if e.get("mig")]
            if ws:
                missing = [y for y, e in ys[1:] if not e.get("mig")]  # a window popmon could not measure (a save failed)
                fl = "".join(sorted({c for _, m in ws for c in self.mig_fields(m)["mig_flags"]}))
                self.mig_totals.append({"entity": game_tag.get(x["key"], x["key"]), "label": x.get("label"),
                                        "total_m": round(sum(m["c_net"] for _, m in ws) / 1e6, 2), "flags": fl,
                                        "first": ys[0][1].get("date"), "last": ys[-1][1].get("date"), "missing_windows": missing,
                                        "by_window": [[y, round(m["c_net"] / 1e6, 2), self.mig_fields(m)["mig_flags"]] for y, m in ws]})
        self.mig_unattributed_m = (res.get("migration") or {}).get("unattributed_m")
        keymap = {"USA": "USA", "RUS": "RUS", "PRC": "PRC", "HND": "IND", "GBR": "GBR", "FRA": "FRA", "GER": "GER",
                  "ITA": "ITA", "JAP": "JAP", "BRZ": "BRZ", "PAK": "PAK", "IDS": "IDN", "MEX": "MEX"}
        byk = {r["key"]: r for r in res.get("rows", [])}
        out = []
        ref = json.load(open(Path(__file__).with_name("population_reference.json")))
        for i, y in enumerate(ref["years"]):
            for t in [k for k in ref if not k.startswith("_") and k != "years"]:
                o = own.get((t, y))
                e = (byk.get(keymap.get(t, "")) or {}).get("by_year", {}).get(str(y))
                if not e:
                    covered = any(t in (x.get("by_year", {}).get(str(y)) or {}).get("tags", []) for x in byk.values()
                                  if not x.get("memo"))
                    if o and not covered:
                        o["source"] = {"pop": "aar-scan", "urban": "aar-scan", "natural": "aar-scan", "growth": "aar-scan"}
                        o["own"] = True
                        out.append(o)
                    continue
                etags = sorted({x for v in byk[keymap[t]].get("by_year", {}).values() for x in (v.get("tags") or [])}) or [t]
                single = etags == [t]
                gp = e["pop"] / 1e6
                hist = e.get("hist") or ref[t][i]
                row = {"decade": y, "sample": e.get("date"), "tag": t, "entity": byk[keymap[t]].get("label"),
                       "pop": round(gp, 1), "ref": hist, "ratio": round(gp / hist, 2) if hist else None,
                       "sol": round(e["sol"], 1) if e.get("sol") is not None else None, "entity_tags": etags,
                       "urban": round(up / 100, 3) if (up := e.get("urban_proxy", e.get("urban_proxy_pct"))) is not None else None,
                       "urban_work": round(e["urban_work_pct"] / 100, 3) if e.get("urban_work_pct") is not None else None,
                       "birth_per_1000": round(e["birth_k"], 1) if e.get("birth_k") is not None else None,
                       "death_per_1000": round(e["death_k"], 1) if e.get("death_k") is not None else None,
                       "natural_per_1000": round(e["birth_k"] - e["death_k"], 1) if e.get("birth_k") is not None and e.get("death_k") is not None else None,
                       **self.mig_fields(e.get("mig")),
                       "mig_window_from": max((v.get("date") for k, v in byk[keymap[t]]["by_year"].items() if int(k) < y and v.get("date")),
                                              key=dkey, default=None) if e.get("mig") else None,
                       "growth_per_1000": round(e["obs_growth_pct"] * 10, 1) if e.get("obs_growth_pct") is not None else None,
                       "observed_natural_per_1000": (o or {}).get("natural_per_1000") if single else None,
                       "curve": curve, "popmon": res.get("_src"),
                       "source": {"pop": "popmon", "ref": "popmon population_history.tsv" if e.get("hist") else "aar reference",
                                  "sol": "popmon (avgsoltrend)", "urban": "popmon proxy (100 - peasants/farmers/slaves share)",
                                  "birth_death": f"popmon derived ({curve} curve)", "migration": "popmon/migration.py stock-based: arrivals minus attributed departures (assimilation and returns not netted) since the previous sample",
                                  "urban_work": "popmon (workplace)" if e.get("urban_work_pct") is not None else "none yet",
                                  "growth": "popmon (compound %/yr since previous decade sample, x10)",
                                  "observed_natural": "aar-scan (growth minus net migration, ~1 yr around sample)" if single
                                  else "none (entity aggregates tags)"}}
                if row["ratio"] is not None and not (0.8 <= row["ratio"] <= 1.2) and self.D:
                    d = self.dump_near(dkey(e["date"])) if e.get("date") else None
                    if d:  # states held by the entity's tags now vs in 1946 (moves between its own tags don't count)
                        o0, o1 = self.owners(self.D[0]), self.owners(d)
                        inn = lambda om, st: any(x in om.get(st, []) for x in etags)
                        row["gained"] = [self.N.state(x) for x in sorted(st for st in o1 if inn(o1, st) and not inn(o0, st))]
                        row["lost"] = [self.N.state(x) for x in sorted(st for st in o0 if inn(o0, st) and not inn(o1, st))]
                out.append(row)
        return out

    # -- automation fallback (the AI thread's check, tools/aar/automation_fallback.py)
    AUTO_YEARS = (1960, 1970, 1980, 1990)
    AUTO_FLOOR = 20  # eligible levels below which a country's share is too noisy to rank

    def mod_tables_root(self):
        """common/{production_method_groups,production_methods,buildings} of the run's build commit, exported into
        scratch (atomic rename) for automation_fallback.py. -> path or raises."""
        sha = self.row.get("sha")
        if not sha:
            raise ValueError("the catalog row has no build sha")
        full = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}"],
                              capture_output=True, text=True)
        if full.returncode != 0 or not full.stdout.strip():
            raise ValueError(f"build {sha[:9]} is not in this repo")
        sha = full.stdout.strip()[:12]
        dest = SCRATCH / "modsrc" / sha
        if (dest / ".complete").exists():
            return dest
        import shutil
        tmp = dest.with_name(f"{sha}.tmp{os.getpid()}")
        shutil.rmtree(tmp, ignore_errors=True)
        subs = ["common/production_method_groups", "common/production_methods", "common/buildings"]
        names = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", "--name-only", sha, "--", *subs],
                               capture_output=True, text=True, check=True).stdout.split("\n")
        for n in filter(None, names):
            g = subprocess.run(["git", "-C", str(REPO), "show", f"{sha}:{n}"], capture_output=True, check=True)
            (tmp / n).parent.mkdir(parents=True, exist_ok=True)
            (tmp / n).write_bytes(g.stdout)
        for sub in subs:
            (tmp / sub).mkdir(parents=True, exist_ok=True)
        (tmp / ".complete").write_text(sha)
        if dest.exists() and not (dest / ".complete").exists():
            dest.rename(dest.with_name(f"{sha}.partial{os.getpid()}"))
        try:
            tmp.rename(dest)
        except OSError:  # another extract finished the same export first
            shutil.rmtree(tmp, ignore_errors=True)
            if not (dest / ".complete").exists():
                raise
        return dest

    def automation(self):
        """Per decade (save nearest 1 January of 1960/70/80/90, within 2 years): building levels whose owner has the first
        automation rung's tech but which still run pm_no_automation. Never raises: errors go to "error"."""
        out = {"years": [], "error": None, "script": "tools/aar/automation_fallback.py"}
        def clean(msg):  # digests get posted: no local paths, bounded length
            msg = msg.replace(str(HOME), "~").replace(str(SCRATCH), "<scratch>")
            return msg if len(msg) <= 300 else msg[:297] + "..."
        try:
            root = self.mod_tables_root()
        except subprocess.CalledProcessError as e:
            out["error"] = clean(f"git {e.cmd[3] if len(e.cmd) > 3 else ''} failed (exit {e.returncode}) exporting the build's mod tables")
            self.gaps.append(f"automation check unavailable: {out['error']}")
            return out
        except Exception as e:
            out["error"] = clean(f"{type(e).__name__}: {e}")
            self.gaps.append(f"automation check unavailable: {out['error']}")
            return out
        errs = []
        try:
            script = Path(__file__).with_name("automation_fallback.py")
            import hashlib
            skey = hashlib.sha1(script.read_bytes()).hexdigest()[:10]
            cache = SCRATCH / self.row["run"].replace("/", "_") / "automation"
            cache.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            out["error"] = clean(f"{type(e).__name__}: {e}")
            self.gaps.append(f"automation check unavailable: {out['error']}")
            return out
        dated = [(dkey(os.path.basename(p)), p) for p in self.saves]
        for y in self.AUTO_YEARS:
            try:
                near = [x for x in dated if abs(x[0][0] * 12 + x[0][1] - 1 - y * 12) <= 24]
                if not near:
                    errs.append(f"{y}: no save within 2 years")
                    continue
                d, path = min(near, key=lambda x: abs(x[0][0] * 12 + x[0][1] - 1 - y * 12))
                cf = cache / f"{os.path.basename(path).split('.v3')[0]}-{root.name}-{skey}.json"
                res = None
                if cf.exists():
                    try:
                        res = json.load(open(cf))
                        if not isinstance(res, dict) or "countries" not in res:
                            res = None
                    except ValueError:
                        res = None
                if res is None:
                    print(f"aar: automation check {os.path.basename(path)} ...", file=sys.stderr)
                    try:
                        r = subprocess.run([sys.executable, "-I", str(script), str(root), path, "--json"],
                                           capture_output=True, text=True, timeout=1800)
                    except subprocess.TimeoutExpired:
                        errs.append(f"{y}: the check timed out after 30 minutes")
                        continue
                    if r.returncode != 0:
                        last = (r.stderr.strip().splitlines() or [""])[-1]
                        errs.append(f"{y}: " + clean(f"exit {r.returncode}" + (f" (signal {-r.returncode})" if r.returncode < 0 else "")
                                                     + (f": {last}" if last else "")))
                        continue
                    res = json.loads(r.stdout)
                    try:  # a failed cache write only costs a rerun next time
                        tmp = cf.with_name(f"{cf.stem}.tmp{os.getpid()}")
                        json.dump(res, open(tmp, "w"))
                        tmp.rename(cf)
                    except OSError:
                        pass
                near_s = [x for x in self.S if abs(days_between(x["_date"], d)) <= 400]
                smp = min(near_s, key=lambda x: abs(days_between(x["_date"], d))) if near_s else None
                gp = sorted(t for t, c in (smp or {}).get("countries", {}).items() if c.get("rank") in ("superpower", "great_power"))
                cs = [{"tag": c.get("tag") or "?", "fallen": round(c["fallen"], 1), "eligible": round(c["eligible"], 1),
                       "share": round(c["fallen"] / c["eligible"], 3) if c["eligible"] else None} for c in res.get("countries", [])]
                we, wf = res.get("world_eligible") or 0, res.get("world_fallen") or 0
                out["years"].append({"decade": y, "save": dstr(d), "world_eligible": round(we, 1), "world_fallen": round(wf, 1),
                                     "world_share": round(wf / we, 3) if we else None, "great_powers": gp,
                                     "rank_sample": dstr(smp["_date"]) if smp else None, "countries": cs})
            except Exception as e:  # never lose the extract over this section
                errs.append(f"{y}: " + clean(f"{type(e).__name__}: {e}"))
        if errs:
            out["error"] = "; ".join(errs)
            self.gaps.append(f"automation check failed for some saves: {out['error']}")
        return out

    @staticmethod
    def mig_fields(m):
        """popmon's stock-based migration for the window ending at this sample (tools/econ_bench/migration.py):
        arrivals (foreign-culture stock growth) minus departures attributed to this country's cultures abroad.
        Assimilation and return migration are not netted. Flags: * primary cultures changed, ! above 30% of the
        population, ~ a save failed to scan (coverage below 97%)."""
        if not m:
            return {"arr_minus_dep_m": None, "arrivals_m": None, "departures_m": None, "mig_flags": ""}
        fl = ("*" if m.get("primary_changed") else "") + ("!" if m.get("big") else "") + ("~" if (m.get("coverage") or 1) < 0.97 else "")
        return {"arr_minus_dep_m": round(m["c_net"] / 1e6, 2) + 0.0, "arrivals_m": round(m["c_imm"] / 1e6, 2) + 0.0,
                "departures_m": round(m["c_emig"] / 1e6, 2), "mig_flags": fl,
                "mig_origin_top": [[k, round(v / 1e6, 2)] for k, v in (m.get("origin_top") or [])[:4]]}

    def popmon_curve(self):
        """NPops curve preset for popmon, from the build's defines: no POP_GROWTH defines = vanilla; the stack-1 slope
        that moves the stable point to SoL 50 = collapse; other mod floors = fixed."""
        sha = self.row.get("sha") or ""
        try:
            r = subprocess.run(["git", "-C", str(REPO), "show", f"{sha}:common/defines/cwp_defines.txt"],
                               capture_output=True, text=True, timeout=30)
            txt = r.stdout if r.returncode == 0 else None
        except Exception:
            txt = None
        if txt is None:
            self.gaps.append(f"build {sha or '?'} defines not readable: popmon run with the vanilla NPops curve, may be wrong")
            return "vanilla"
        if "POP_GROWTH_MIN_BIRTHRATE" not in txt:
            return "vanilla"
        if re.search(r"^\s*POP_GROWTH_STABLE_SOL\s*=\s*50\b", txt, re.M):
            return "collapse"
        return "fixed"

    def popmon(self):
        """Run popmon (cached per popmon sha, curve and save count). Every failure is recorded in self.popmon_error,
        which section 9 prints at its head, and the section falls back to this tool's own scan."""
        def fail(msg):
            msg = msg.replace(str(HOME), "~")  # digests get posted: no home paths
            self.popmon_error = msg
            self.gaps.append(f"popmon unavailable ({msg}); population section uses this tool's own scan")
            return None
        tree, src = self.popmon_tree()
        if not tree:
            return fail("popmon not found on this checkout or branch " + os.environ.get("AAR_POPMON_BRANCH", "tools/econ-bench-popmon"))
        curve = self.popmon_curve()
        nsaves = len(glob.glob(os.path.join(self.outdir, "saves", "*.v3*")))
        tag = self.row["run"].replace("/", "_")
        out = SCRATCH / tag / f"popmon-{src}-{curve}-n{nsaves}"
        j = out / "popmon.json"
        if not j.exists():
            cmd = [sys.executable, "-m", "tools.econ_bench", "popmon", self.outdir, "--out", str(out), "--curve", curve]
            try:
                main = (Path(tree) / "tools/econ_bench/__main__.py").read_text()
            except OSError:
                main = ""
            if "--build-sha" in main:
                # popmon from ccb4b2884 reads heritage and homelands (common/cultures, common/history/states); the exported
                # tools/ tree has none, so point it at the run's build commit in this repo (git objects are shared)
                sha = self.row.get("sha")
                if not sha:
                    return fail("the catalog row has no build sha, which this popmon needs for culture data")
                cmd += ["--build-sha", sha, "--repo", str(REPO)]
            if "--mig-cache" in main:
                cmd += ["--mig-cache", str(SCRATCH / tag / "popmon-migcache")]
            print(f"aar: popmon ({curve} curve) from {tree} ...", file=sys.stderr)
            try:
                r = subprocess.run(cmd, cwd=str(tree), capture_output=True, text=True, timeout=3 * 3600)
            except subprocess.TimeoutExpired:
                return fail("timed out after 3 hours")
            except OSError as e:
                return fail(f"could not start: {e}")
            if r.returncode < 0:
                return fail(f"killed by signal {-r.returncode}")
            if r.returncode != 0 or not j.exists():
                lines = r.stderr.strip().splitlines()
                err = next((x for x in reversed(lines) if re.search(r"Error|error|Exception|failed", x)), lines[-1] if lines else "no output")
                return fail(f"exit {r.returncode}: {err[-300:]}")
        try:
            d = json.load(open(j))
        except ValueError as e:
            j.rename(j.with_suffix(".bad"))  # a truncated write must not stick: the next extract reruns popmon
            return fail(f"output unreadable ({e}); moved aside, the next extract reruns popmon")
        if d.get("source") != "save":
            return fail(f"read {d.get('source')} instead of saves (no urban, migration or levers)")
        ms = d.get("migration")
        if isinstance(ms, dict) and ms.get("status") != "ok" and not getattr(self, "_mig_retried", False):
            # migration skipped or errored: rerun popmon once, keeping this result (population is fine) as the fallback
            self._mig_retried = True
            first = (dict(d, _src=src), curve)
            j.rename(j.with_suffix(".skipped-mig"))
            again = self.popmon()
            if again is None:
                self.popmon_error = None
                self.gaps[:] = [g for g in self.gaps if not g.startswith("popmon unavailable")]
                self.migration_error = (ms.get("reason") or ms.get("status") or "unknown").replace(str(HOME), "~") + " (rerun also failed)"
                self.gaps.append(f"migration unavailable: {self.migration_error}")
                return first
            return again
        if isinstance(ms, dict) and ms.get("status") != "ok":
            self.migration_error = (ms.get("reason") or ms.get("status") or "unknown").replace(str(HOME), "~")
            self.gaps.append(f"migration unavailable: {self.migration_error}")
        elif not isinstance(ms, dict):
            self.migration_error = "this popmon version has no stock-based migration"
        d["_src"] = src
        return d, curve

    @staticmethod
    def popmon_tree():
        """Where to run popmon from: this checkout if it has it, else the COMMITTED head of branch AAR_POPMON_BRANCH
        (default tools/econ-bench-popmon), exported with git archive into scratch so another thread's uncommitted edits
        never leak in. Returns (dir, short sha or 'repo')."""
        if (REPO / "tools/econ_bench/popmon.py").exists():
            h = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=9", "HEAD:tools/econ_bench"],
                               capture_output=True, text=True).stdout.strip()
            dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "tools/econ_bench"],
                                   capture_output=True, text=True).stdout.strip()
            return REPO, "repo-" + (h or "x") + ("-dirty" if dirty else "")
        br = os.environ.get("AAR_POPMON_BRANCH", "tools/econ-bench-popmon")
        r = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=9", br], capture_output=True, text=True)
        sha = r.stdout.strip()
        if r.returncode != 0 or not sha:
            return None, None
        dest = SCRATCH / "popmon-src" / sha
        if not (dest / "tools/econ_bench/popmon.py").exists():
            # not git archive: .gitattributes marks tools/ export-ignore. Export into a temp dir and rename it into place,
            # so an interrupted export is never reused.
            tmp = dest.with_name(f"{sha}.tmp{os.getpid()}")
            ls = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", "--name-only", sha, "tools/econ_bench", "tools/__init__.py"],
                                capture_output=True, text=True).stdout.split()
            for f in ls:
                g = subprocess.run(["git", "-C", str(REPO), "show", f"{sha}:{f}"], capture_output=True)
                if g.returncode != 0:
                    return None, None
                (tmp / f).parent.mkdir(parents=True, exist_ok=True)
                (tmp / f).write_bytes(g.stdout)
            if not (tmp / "tools/econ_bench/popmon.py").exists():
                return None, None
            if dest.exists():  # an empty or partial dir from an older export
                dest.rename(dest.with_name(f"{sha}.partial{os.getpid()}"))
            tmp.rename(dest)
        return dest, sha

    def population_own(self):
        """Per decade (samples nearest 1950..1990): game population against an approximate historical reference,
        an urbanization proxy (share of pops that are not farmers or peasants, from the save's
        population_by_profession; rural laborers count as non-agrarian, so it overstates urbanization), average SoL,
        and the natural change rate (population change between the two raw scans around the sample, minus net
        migration, per 1000 a year; only when the tag's states did not change). Separate birth and death rates are
        not stored in saves."""
        ref = json.load(open(Path(__file__).with_name("population_reference.json")))
        years = ref["years"]
        rows = []
        first = self.D[0] if self.D else None
        for i, y in enumerate(years):
            s = min(self.S, key=lambda x: abs((x["_date"][0] - y) * 12 + x["_date"][1] - 1))
            if abs(s["_date"][0] - y) > 2:
                continue
            ri = min(range(len(self.R)), key=lambda k: abs(days_between(self.R[k]["_date"], s["_date"]))) if self.R else None
            for t, vals in ref.items():
                if t.startswith("_") or t == "years":
                    continue
                c = s["countries"].get(t)
                if not c or not c.get("population"):
                    continue
                gp = c["population"] / 1e6
                row = {"decade": y, "sample": dstr(s["_date"]), "tag": t, "pop": round(gp, 1), "ref": vals[i],
                       "ratio": round(gp / vals[i], 2), "sol": round(c.get("sol") or 0, 1),
                       "urban": None, "natural_per_1000": None, "growth_per_1000": None, "states_changed": None}
                if ri is not None:
                    r = self.R[ri]
                    rc = next((x for x in r["countries"].values() if x["tag"] == t and not x["civil_war"]), None)
                    if rc and rc.get("prof"):
                        tot = sum(rc["prof"].values())
                        if tot:
                            row["urban"] = round(1 - (rc["prof"].get("farmers", 0) + rc["prof"].get("peasants", 0)) / tot, 3)
                    # natural change from neighbouring scans (prefer about a year apart)
                    a = self.R[ri - 1] if ri > 0 else None
                    b = self.R[ri + 1] if ri + 1 < len(self.R) else None
                    a, b = (a or r), (b or r)
                    ca = next((x for x in a["countries"].values() if x["tag"] == t and not x["civil_war"]), None)
                    cb = next((x for x in b["countries"].values() if x["tag"] == t and not x["civil_war"]), None)
                    yrs = days_between(a["_date"], b["_date"]) / 365.0
                    if ca and cb and yrs > 0.2 and ca.get("prof") and cb.get("prof"):
                        pa, pb = sum(ca["prof"].values()), sum(cb["prof"].values())
                        avg = (pa + pb) / 2
                        row["growth_per_1000"] = round((pb - pa) / avg / yrs * 1000, 1)
                        if set(ca["states"]) == set(cb["states"]):
                            net = ((ca["mig_in"] - ca["mig_out"]) + (cb["mig_in"] - cb["mig_out"])) / 2 * 52 * yrs
                            row["natural_per_1000"] = round((pb - pa - net) / avg / yrs * 1000, 1)
                        else:
                            row["states_changed"] = "states changed between scans"
                if not (0.8 <= row["ratio"] <= 1.2) and first:
                    d = self.dump_near(s["_date"])
                    o0, o1 = self.owners(first), self.owners(d)
                    gained = sorted(st for st in o1 if t in o1[st] and t not in o0.get(st, []))
                    lost = sorted(st for st in o0 if t in o0[st] and t not in o1.get(st, []))
                    row["gained"] = [self.N.state(x) for x in gained]
                    row["lost"] = [self.N.state(x) for x in lost]
                rows.append(row)
        return rows

    # -- 8. economy series
    def economy(self):
        series = {}
        for t in GP_SERIES:
            rows = []
            for s in self.sample_points():
                c = s["countries"].get(t)
                if c:
                    rows.append({"date": dstr(s["_date"]), "gdp": c.get("gdp"), "gdp_per_capita": c.get("gdp_per_capita"),
                                 "population": c.get("population"), "sol": c.get("sol"), "rank": c.get("rank")})
            if rows:
                series[t] = rows
        ratio = []
        for s in self.sample_points():
            u, r = s["countries"].get("USA", {}).get("gdp"), s["countries"].get("RUS", {}).get("gdp")
            ratio.append({"date": dstr(s["_date"]), "usa_over_sov": round(u / r, 2) if u and r else None})
        defaults, bk = [], {}
        prev = {}
        for s in self.S:
            for t, c in s["countries"].items():
                if c.get("in_default") and not prev.get(t):
                    defaults.append({"tag": t, "seen": dstr(s["_date"]), "gdp": c.get("gdp")})
                prev[t] = c.get("in_default")
                if c.get("last_bankruptcy"):
                    bk.setdefault(t, set()).add(c["last_bankruptcy"])
        return {"series": series, "usa_sov_gdp_ratio": ratio, "default_onsets": defaults,
                "bankruptcies": {t: sorted(v, key=dkey) for t, v in bk.items()},
                "economic_system": self.economic_system()}

    def economic_system(self):
        """Economic-system law per sample for every country that is a superpower or great power in any sample,
        RUS always: the starting law and each change, dated to the sample interval."""
        tags = {"RUS"} | {t for s in self.S for t, c in s["countries"].items()
                         if "~" not in t and c.get("rank") in ("superpower", "great_power")}
        out = {}
        for t in sorted(tags):
            seq, prev = [], None
            prev_date = None
            for s in self.S:
                g = (s["geo"].get("countries") or {}).get(t)
                law = ((g or {}).get("key_laws") or {}).get("economic_system")
                if not law:
                    continue
                if law != prev:
                    seq.append({"law": law, "from": dstr(s["_date"]), "after": dstr(prev_date) if prev_date else None})
                prev, prev_date = law, s["_date"]
            if seq:
                out[t] = seq
        return out

    # -- all facts
    def facts(self):
        self.build_var_index()
        wars = self.wars()
        wbs = self.wars_between_saves(wars)
        reqs = requests_for(self.row["run"], self.outdir)
        req = reqs[0] if reqs else None
        build = {}
        try:
            for line in open(os.path.join(self.outdir, "BUILD.txt")):
                if ":" in line:
                    k, v = line.split(":", 1)
                    build[k.strip()] = v.strip()
        except OSError:
            pass
        meta = {"run": self.row["run"], "outdir": self.outdir, "sha": self.row.get("sha"),
                "branches": [m["branch"] for m in self.row.get("members", [])], "kind": self.row.get("kind"),
                "base_sha": self.row.get("base_sha"), "build": build,
                "game_versions": sorted({s.get("game_version") for s in self.S if s.get("game_version")}) or self.row.get("game_versions") or [],
                "started": self.row.get("started"), "end_date": dstr(self.S[-1]["_date"]),
                "last_save": os.path.basename(self.saves[-1]) if self.saves else None,
                "years_reached": self.row.get("years_reached"), "request": {k: req.get(k) for k in ("id", "note", "branch", "role")} if req else None,
                "requests": [{k: r.get(k) for k in ("id", "role", "kind", "branch", "sha", "note")} for r in reqs],
                "econ_source": f"{self.econ_source}: {self.edir} ({len(self.S)} samples)",
                "dumps": len(self.D), "saves": len(self.saves),
                "generated": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        gc = self.gov_changes(wars)
        if self.rebel_fixed:
            self.gaps.append(f"{self.rebel_fixed} econ samples with civil-war rebels were re-extracted with the fixed parser")
        return {"meta": meta, "snapshots": self.snapshots(), "blocs": self.blocs(), "bloc_series": self.bloc_series(), "wars": wars, "wars_between_saves": wbs,
                "births_deaths": self.births_deaths(), "government_changes": gc,
                "journal_entries": self.journal_entries(), "notable_flags": self.notable_flags(),
                "coups": self.coup_onsets, "union_counts": self.union_counts(), "ending_counts": self.ending_counts(),
                "divided": self.divided(), "economy": self.economy(), "population": self.population(), "population_error": getattr(self, "popmon_error", None),
                "population_own_error": getattr(self, "own_scan_error", None),
                "migration_error": getattr(self, "migration_error", None), "migration_totals": getattr(self, "mig_totals", []),
                "migration_unattributed_m": getattr(self, "mig_unattributed_m", None), "automation": self.automation(),
                "gaps": self.gaps + STATIC_GAPS}


STATIC_GAPS = [
    "war sides are not recorded in the dumps; wars list participants plus the diplomatic play's initiator/target",
    "war type/initiator/target and peace dates come from the raw pass over every save; a war the save has "
    "already dropped shows 'last seen' instead of a peace date",
    "war outcomes are inferred from state ownership and tags vanishing between the dump before and after the war; a colony released during a long war can still be credited to it, and tags that vanish without their states going to the war's principals are listed as not credited",
    "journal-entry completion/failure is not in the saves' JE dumps; a JE that stops being active is 'ended', with "
    "cwp_ outcome variables first set in that window as hints",
    "rulers/governments/JE owners come from the econ samples (about yearly), so changes are dated to a sample interval",
    "election/coup labels are inferred (same government type and an elective distribution of power -> election; "
    "civil war in the interval -> revolution; armed-forces ruler under a non-elective law -> coup?, unless the predecessor was 75 or older with no coup flag)",
    "war goals come from the saves (latest status per goal); a goal still active at the last save before peace has an unknown fate",
    "GDP and money are in game units (weekly-flow based), not real dollars; compare ratios, not levels",
    "coup-system and other timed country variables come from a raw pass over every save (cwp-save-dump drops "
    "timed variables); a coup is dated by the first save showing its flag",
    "country names are the base localization; dynamic names (e.g. regime-specific) are not evaluated except RUS",
]

# ---------------------------------------------------------------- digest


def days_between(a, b) -> float:
    import datetime as _d
    return (_d.date(*b) - _d.date(*a)).days


def fnum(x, scale=1.0, nd=1):
    if x is None:
        return "-"
    return f"{x / scale:,.{nd}f}"


IG_ABBR = {"trade_unions": "TU", "petty_bourgeoisie": "PB", "armed_forces": "AF", "rural_folk": "RF", "devout": "Dev",
           "landowners": "LO", "intelligentsia": "Int", "bureaucrats": "Bur", "industrialists": "Ind"}
# section budgets in bytes, chosen so the whole digest lands near 40-45 KB
BUDGET = {"auto": 2200, "pop": 8000, "snap": 11500, "blocs": 4600, "wars": 5000, "bd": 4300, "gov": 4000, "je": 5000, "div": 2800, "econ": 3200, "ends": 3000}


class Digest:
    def __init__(self, F: dict, N: Names):
        self.F, self.N = F, N
        self.tags = set()
        self.L = 0
        self.scale = 1.0

    def t(self, t):
        if t:
            self.tags.add(t)
        return t or "-"

    def ig(self, k):
        return IG_ABBR.get(k, self.N.key(k)[:10]) if k else "-"

    GOV_ABBR = (("Democratic", "Dem."), ("Constitutional", "Const."), ("Parliamentary", "Parl."), ("Presidential", "Pres."),
                ("Republic", "Rep."), ("Monarchy", "Mon."), ("Federal", "Fed."), ("Military", "Mil."), ("Occupation", "Occ."),
                ("Administration", "Admin."), ("Oligarchic", "Olig."), ("Limited", "Ltd."), ("Executive", "Exec."))

    def gov(self, g):
        if not g:
            return "-"
        n = self.N.key(g, ("gov_cwp_", "gov_"))
        for a, b in self.GOV_ABBR:
            n = n.replace(a, b)
        return n

    def build(self):
        F, m = self.F, self.F["meta"]
        head = [f"# After-action report facts: {m['run']}", ""]
        br = ", ".join(m["branches"]) or "single commit"
        head.append(f"- Build {str(m['sha'])[:9]} ({m['kind']}: {br}); game {', '.join(v for v in m['game_versions'] if v)}; "
                    f"run started {m['started']}; end date {m['end_date']} ({m['saves']} saves, {m['dumps']} dumps, {m['econ_source'].split(':')[0]})")
        for r in m.get("requests") or ([m["request"]] if m["request"] else []):
            role = f" ({r.get('role')})" if r.get("role") else ""
            br = f" [{r.get('branch')}]" if r.get("branch") else ""
            head.append(f"- Served request {r['id']}{role}{br}: {(r.get('note') or '')[:200]}")
        head.append("- Units: GDP in game money, millions (weekly-flow based); GDP/cap game units; pop millions; SoL game scale. "
                    "Tags are resolved in the legend at the end. IG codes: " + ", ".join(f"{v}={self.N.key(k)}" for k, v in IG_ABBR.items()) + ".")
        head.append("- Government names abbreviated: Dem.=Democratic, Const.=Constitutional, Parl.=Parliamentary, Pres.=Presidential, "
                    "Rep.=Republic, Mon.=Monarchy, Fed.=Federal, Mil.=Military, Occ.=Occupation, Olig.=Oligarchic, Ltd.=Limited, Exec.=Executive.")
        head.append("- Labels marked (inferred) are derived by the extractor, not read from the save.")
        head.append("")
        secs = []
        for name, fn in (("snap", self.sec_snap), ("blocs", self.sec_blocs), ("wars", self.sec_wars), ("bd", self.sec_bd),
                         ("gov", self.sec_gov), ("je", self.sec_je), ("ends", self.sec_ends), ("div", self.sec_div), ("econ", self.sec_econ),
                         ("pop", self.sec_pop), ("auto", self.sec_auto)):
            top = 8 if name in ("snap", "blocs") else 6  # these two have extra levels 6-7
            for lvl in range(top):
                self.L, self.out = lvl, []
                fn()
                txt = "\n".join(self.out) + "\n"
                if len(txt.encode()) <= BUDGET[name] * self.scale or lvl == top - 1:
                    break
            secs.append(txt)
        legend = ["## Tag legend", "; ".join(f"{t}={self.N.clean(self.N.loc.get(t, t)) if t != 'RUS' else 'Soviet Union / Russia'}"
                                              for t in sorted({x.rstrip("*") for x in self.tags}) if "~" not in t), "(TAG~rebels = that country's civil-war rebels.)", ""]
        gaps = ["## Data gaps"] + [f"- {g}" for g in F["gaps"]]
        return "\n".join(head) + "\n" + "".join(secs) + "\n".join(gaps) + "\n\n" + "\n".join(legend) + "\n"

    def w(self, s=""):
        self.out.append(s)

    # 1
    def sec_snap(self):
        """Levels: 0 all samples full; 1 laws on 3 samples; 2 the 5-yearly in-between samples shrink to a GDP ranking
        line; 3 laws only at the end; 4 full rows top 10 + watch list; 5 as 4 with key laws for 8 countries."""
        L = self.L
        snaps = self.F["snapshots"]
        n = len(snaps)
        full = set(range(n)) if L < 2 else {i for i, s in enumerate(snaps) if i in (0, n - 1) or s["date"][:4] in (
            ("1955", "1965", "1975", "1985") if L < 6 else ("1965",) if L < 7 else ())}
        law_idx = set(range(n)) if L == 0 else ({0, n // 2, n - 1} if L < 3 else {n - 1})
        self.w(f"## 1. Country snapshots (top {15 if L < 4 else 10} by GDP + watch list; in-between years as a ranking line)")
        for i, sn in enumerate(snaps):
            rows = [r for r in sn["countries"] if not (r["gdp"] is None and r["government"] is None)]
            if i not in full:
                self.w(f"### {sn['date']} (ranking only)")
                self.w("GDP M: " + ", ".join(f"{self.t(r['tag'])} {fnum(r['gdp'], 1e6, 0)}" for r in rows if r["tag"] in sn["top15"]))
                if L >= 4:
                    self.w()
                    continue
                self.w("Watch list: " + "; ".join(
                    f"{self.t(r['tag'])} {self.gov(r['government'])}, {(r['ruler'] or {}).get('name') or '-'} ({self.ig((r['ruler'] or {}).get('ig'))})"
                    for r in rows if r["tag"] not in sn["top15"]))
                self.w()
                continue
            self.w(f"### {sn['date']}")
            self.w("|tag|rank|government|ruler (IG, ideology)|gov IGs|party|GDP|/cap|pop|SoL|bloc|overlord|war|")
            self.w("|-|-|-|-|-|-|-|-|-|-|-|-|-|")
            if L >= 4:
                rows = [r for r in rows if r["tag"] in sn["top15"][:10] or r["tag"] in ALWAYS]
            if L >= 7:
                rows = [r for r in rows if r["tag"] in sn["top15"][:8] or r["tag"] in ALWAYS[:16]]
            for r in rows:
                ru = r["ruler"] or {}
                rk = {"superpower": "SP", "great_power": "GP", "major_power": "major", "minor_power": "minor",
                      "insignificant_power": "insig"}.get(r["rank"], (r["rank"] or "-")[:8])
                rul = f"{ru.get('name') or '-'} ({self.ig(ru.get('ig'))}, {self.N.key(ru.get('ideology'))})" if ru else "-"
                ov = f"{self.t(r['overlord'])} {(r['subject_type'] or '').replace('_', ' ')}" if r["overlord"] else ""
                bl = (r["bloc"] or "").replace("_BLOC", "").replace("_", " ").title()
                self.w(f"|{self.t(r['tag'])}|{rk}|{self.gov(r['government'])}|{rul}|{','.join(self.ig(x) for x in r['government_igs'])}|"
                       f"{','.join(self.N.key(p) for p in r['ruling_parties'][:2])}|{fnum(r['gdp'], 1e6, 0)}|{fnum(r['gdp_per_capita'])}|"
                       f"{fnum(r['population'], 1e6, 0)}|{fnum(r['sol'], nd=0)}|{bl}|{ov}|{'war' if r['at_war'] else ''}{' DEFAULT' if r['in_default'] else ''}|")
            if i in law_idx:
                self.w("Key laws: " + "; ".join(f"{r['tag']}: " + ", ".join(v.replace('_', ' ') for v in r["key_laws"].values())
                                                for r in rows[: (30 if L < 3 else 18 if L < 5 else 8)] if r["key_laws"]))
            self.w()

    # 2
    def sec_blocs(self):
        self.w("## 2. Power blocs (members include subjects of members, marked *; '+X -Y' = change since the previous sample)")
        bl = self.F["blocs"]
        prev = None
        for b in bl:
            parts = []
            for x in b["blocs"]:
                subs = x.get("subject_members", [])
                allm = list(x["members"]) + [f"{t}*" for t in subs]
                mem = ", ".join(self.t(t.rstrip("*")) and t for t in allm)
                if self.L >= 6 and not (prev and x["name"] in prev):
                    mem = ", ".join(self.t(t) for t in allm[:6]) + (f" +{len(allm) - 6}" if len(allm) > 6 else "")
                if self.L >= 2 and prev and x["name"] in prev:
                    old, new = set(prev[x["name"]]), set(allm)
                    mem = (f"+{','.join(sorted(new - old))} " if new - old else "") + (f"-{','.join(sorted(old - new))}" if old - new else "") or "same members"
                parts.append(f"**{x['name']}** ({self.t(x['leader'])}, {(x['identity'] or '').replace('identity_', '')}, "
                             f"coh {fnum(x['cohesion'], nd=0)}, {len(allm)} members (incl. {len(subs)} subjects)): {mem}")
            prev = {x["name"]: list(x["members"]) + [f"{t}*" for t in x.get("subject_members", [])] for x in b["blocs"]}
            self.w(f"- {b['date']}: " + (" | ".join(parts) if parts else "no blocs"))
        bs = self.F.get("bloc_series") or []
        if bs:
            nsv = max(x["saves"] for x in bs)
            last = max((x["last_seen"] for x in bs), key=dkey)
            items = []
            for x in bs:
                lead = "/".join(self.t(l) for l, _ in x["leaders"]) or "?"
                nm = x["name"] or f"{lead}-led bloc"
                if "$" in nm or "[" in nm:  # unresolved loc template
                    nm = f"{lead}-led bloc"
                elif re.fullmatch(r"[a-z0-9_]+", nm):  # a name key with no localization on this branch
                    nm = f"{lead}-led bloc ({nm})"
                bits = [f"{x['identity']}, founded {x['founded']} by {self.t(x['founder']) if x['founder'] else '?'}",
                        f"seen {x['first_seen']}..{x['last_seen']}" + ("" if x["last_seen"] == last else " (then gone)")]
                if "min" in x:
                    bits.append(f"cohesion min {x['min'][0]:.0f} ({x['min'][1]}), max {x['max'][0]:.0f} ({x['max'][1]}), "
                                f"end {x['last'][0]:.0f}" + (f", below 30 in {x['below30']} saves" if x.get("below30") else ""))
                bits.append(f"core members {x['core_min']}-{x['core_max']}")
                if x["inactive"]:
                    bits.append("INACTIVE " + ", ".join(a if a == b2 else f"{a}..{b2}" for a, b2 in x["inactive"][:4])
                                + (f" +{len(x['inactive']) - 4} more spells" if len(x["inactive"]) > 4 else ""))
                if x["modifiers"]:
                    bits.append("cwp: " + ", ".join(m.replace("cwp_", "") for m in x["modifiers"]))
                items.append(f"**{nm}** ({'; '.join(bits)})")
            cap = [20, 16, 14, 12, 10, 10, 9, 9][self.L]
            self.w(f"Every save ({nsv} at most): " + " | ".join(items[:cap])
                   + (f" | +{len(items) - cap} more blocs" if len(items) > cap else ""))
            if any(x["inactive"] for x in bs):
                self.w("INACTIVE = the game's status=inactive (a bloc below its minimum member count exists but does nothing).")
        self.w()

    # 3
    def sec_wars(self):
        wars = self.F["wars"]
        L = self.L
        wbs = self.F.get("wars_between_saves") or {}
        nm = len(wbs.get("missing_war_ids") or [])
        self.w(f"## 3. Wars ({len(wars)} seen in saves; {sum(1 for w in wars if w['civil'])} of them revolutions/civil wars"
               + (f"; plus {nm} between saves" if nm else "") + ")")
        minor = []
        for w in wars:
            parts = w["participants"]
            lim = [99, 12, 8, 6, 4, 3][L]
            o = w.get("outcome") or {}
            quiet = not w["ongoing"] and not o.get("state_changes") and not o.get("tags_gone") and not o.get("government_changes") \
                and not o.get("subject_changes") and not any(g["status"] == "executed" for g in w.get("war_goals") or []) \
                and not any(rr["result"] == "rebels won" for rr in w.get("rebel_result") or [])
            if L >= 2 and quiet:
                who = f"rev {Run.base(w['initiator'])}" if w["civil"] and Run.base(w["initiator"]) == Run.base(w["target"]) else (
                    f"{w['initiator']}-{w['target']}" if w["initiator"] else "/".join(parts[:3]))
                for x in parts[:3]:
                    self.t(x)
                minor.append(f"#{w['id']} {w['start'][:4]} {who}" + (f" [{(w['type'] or '').replace('dp_', '')}]" if L < 4 and w["type"] else ""))
                continue
            ps = ", ".join(self.t(p) for p in parts[:lim]) + (f" +{len(parts) - lim}" if len(parts) > lim else "")
            ini, tgt = w["initiator"], w["target"]
            if ini and ini.endswith("~rebels") and Run.base(ini) == Run.base(tgt):
                kind = f"rebels in {self.t(Run.base(ini))} vs its government"
            elif w["civil"] and ini == tgt:
                kind = f"revolution/civil war in {self.t(ini)}"
            elif ini and ini.endswith("~rebels"):
                kind = f"rebels in {self.t(Run.base(ini))} vs {self.t(Run.base(tgt))}"
            elif not ini:
                kind = "sides not recorded"
            else:
                kind = f"{self.t(w['initiator'])} vs {self.t(w['target'])}" + (
                    f" (play first aimed at {self.t(w['target_first'])})" if w.get("target_first") else "")
            end = "ONGOING at end" if w["ongoing"] else (f"peace {w['peace_date']}" if w["peace_date"] else f"last seen {w['last_seen']}")
            line = f"- #{w['id']} {w['start']} {end}: {kind} [{(w['type'] or '?').replace('dp_', '')}]; in: {ps}"
            wg = [g for g in w.get("war_goals") or [] if g["status"] != "discarded"]
            if L >= 3:  # tight budget: enforced goals only
                wg = [g for g in wg if g["status"] == "executed"]
            if wg:
                def gtxt(g):
                    st = {"executed": f"enforced by {g.get('executed_by')}"}.get(g["status"]) or g.get("fate") or \
                        {"active": "open at last save"}.get(g["status"], g["status"] or "?")
                    where = f" {self.N.state(g['state'].strip(chr(34)))}" if g.get("state") and g["type"] in (
                        "conquer_state", "return_state", "cwp_ccw_liberation", "liberate_country", "transfer_subject") else ""
                    h = self.t(g["holder"]) if g.get("holder") else "?"
                    tg = self.t(g["target"]) if g.get("target") else "?"
                    return f"{g['type']} {h}->{tg}{where} ({st})"
                cap = [8, 6, 5, 3, 3, 2][L]
                line += "; goals: " + "; ".join(gtxt(g) for g in wg[:cap]) + (f" +{len(wg) - cap} more" if len(wg) > cap else "")
            o = w.get("outcome")
            if o:
                bits = []
                for c in o["state_changes"][: [6, 4, 3, 2, 2, 1][L]]:
                    n = 4 if L < 3 else 2
                    sts = ", ".join(self.N.state(s) for s in c["states"][:n]) + (f" +{len(c['states']) - n}" if len(c["states"]) > n else "")
                    bits.append(f"{sts}: {c['from']}->{c['to']}" if sts else f"states of {c['from']} went to {c['to'] or '-'}")
                if len(o["state_changes"]) > [6, 4, 3, 2, 2, 1][L]:
                    bits.append(f"+{len(o['state_changes']) - [6, 4, 3, 2, 2, 1][L]} more transfers")
                if o["tags_gone"]:
                    bits.append("gone: " + ", ".join(self.t(x) for x in o["tags_gone"]))
                if o.get("subject_changes") and L < 3:
                    sc = o["subject_changes"]
                    bits.append("subjects: " + "; ".join(f"{self.t(c['subject'])} {c['before']} -> {c['after']}" for c in sc[:4])
                                + (f" +{len(sc) - 4} more" if len(sc) > 4 else ""))
                if o.get("subject_changes_not_credited") and L < 2:
                    sn = o["subject_changes_not_credited"]
                    bits.append("subject changes in the window, not credited: " + ", ".join(self.t(c["subject"]) for c in sn[:6])
                                + (f" +{len(sn) - 6}" if len(sn) > 6 else ""))
                if o.get("state_changes_not_credited"):
                    nc = o["state_changes_not_credited"]
                    def grp(c):
                        more = f" +{len(c['states']) - 3}" if len(c["states"]) > 3 else ""
                        return f"{', '.join(self.N.state(x) for x in c['states'][:3])}{more}: {c['from']}->{c['to']}"
                    bits.append("not credited (a non-participant lost or gained it): " + "; ".join(grp(c) for c in nc[:3])
                                + (f" +{len(nc) - 3} more" if len(nc) > 3 else ""))
                if o.get("tags_gone_not_attributed"):
                    bits.append(("also gone during the war, not credited to it: " if L < 3 else "not credited: ")
                                + ", ".join(self.t(x) for x in o["tags_gone_not_attributed"]))
                for t, ch in (o.get("government_changes") or {}).items():
                    bits.append(f"{t} {self.gov(ch[0])} -> {self.gov(ch[1])}" + (f" (by {ch[2]})" if len(ch) > 2 else ""))
                if o.get("note"):
                    bits.append(o["note"])
            else:
                bits = []
            for rr in w.get("rebel_result") or []:
                bits.insert(0, f"{rr['result']} ({rr['tag']})")
            if o or bits:
                line += ". Outcome (inferred): " + ("; ".join(bits) if bits else "no territorial change")
            self.w(line)
        if minor:
            self.w(f"- Wars with no inferred territorial or regime change ({len(minor)}): " + "; ".join(minor))
        if nm:
            self.w(f"- Between saves ({nm} wars that start and end between two saves; no type or sides recorded; country from a "
                   f"civil war ending inside the window): " + "; ".join(
                       f"#{x['id']} {x['start']}" + (f"-{x['peace']}" if x.get("peace") else f" (over by {x['first_seen_dead']})")
                       + (f" civil war in {self.t(x['country'])}, ended {x['civil_war_ended']}" if x.get("country") else "")
                       for x in wbs["missing_war_ids"]))
        ce = wbs.get("civil_wars_ended") or []
        if ce:
            self.w(f"- Civil wars ended between saves (last_civil_war_date, not covered by a war above; {len(ce)}): "
                   + "; ".join(f"{self.t(c['tag'])} {c['civil_war_ended']}" for c in ce))
        self.w()

    # 4
    def sec_bd(self):
        bd, L = self.F["births_deaths"], self.L
        self.w("## 4. Country births, deaths, independence")
        self.w(f"New tags ({len(bd['births'])}; decolonization-linked {sum(b['decolonization'] for b in bd['births'])}):")
        for b in bd["births"]:
            fo = ",".join(self.t(t) for t in b["former_owners"]) or "-"
            n = [4, 3, 2, 0, 0, 0][L]
            sts = ", ".join(self.N.state(s) for s in b["states"][:n]) + (f" +{len(b['states']) - n}" if n and len(b["states"]) > n else "")
            self.w(f"- {b['date']} {self.t(b['tag'])} from {fo}{' (subject of ' + self.t(b['overlord']) + ')' if b['overlord'] else ''}"
                   f"{' [decol]' if b['decolonization'] else ''}{': ' + sts if sts and n else ''}")
        self.w(f"Tags gone ({len(bd['deaths'])}): " + "; ".join(
            f"{d['date']} {self.t(d['tag'])}->{','.join(self.t(x) for x in d['absorbed_by']) or '-'}" for d in bd["deaths"]))
        ind = bd["independence"]
        self.w(f"Subjects released ({len(ind)}; from colonial powers {sum(i['decolonization'] for i in ind)}): " + "; ".join(
            f"{i['date']} {self.t(i['tag'])} from {self.t(i['from'])}" + (f" ({i['type']})" if L < 2 else "") for i in ind))
        cs = bd.get("culture_swaps") or []
        if cs:
            self.w(f"Primary cultures replaced by the overlord's (da_change_culture; {len(cs)}): " + "; ".join(
                f"{c['between'][0]}..{c['between'][1]} {self.t(c['tag'])} by {self.t(c['overlord'])}: "
                f"{','.join(c['from'][:3])} -> {','.join(c['to'][:3])}" for c in cs[: [60, 40, 30, 20, 15, 10][L]])
                + (f" +{len(cs) - [60, 40, 30, 20, 15, 10][L]} more" if len(cs) > [60, 40, 30, 20, 15, 10][L] else ""))
        bs = bd["became_subject"]
        lim = [200, 80, 50, 30, 20, 10][L]
        self.w(f"Became subjects ({len(bs)}): " + "; ".join(f"{i['date']} {self.t(i['tag'])} of {self.t(i['of'])} ({i['type']})" for i in bs[:lim])
               + (f" +{len(bs) - lim} more" if len(bs) > lim else ""))
        self.w()

    # 5
    def sec_gov(self):
        gc = self.F["government_changes"]
        cap = [80, 70, 60, 50, 40, 30][self.L]

        def score(r):  # regime changes before routine elections; great powers first
            routine = r["kind"].startswith("election") or (r["kind"] == "succession/other" and "government" not in r["changes"])
            return (MAJOR_RANKS.get(r["rank"], 6) + (4 if routine else 0), 0 if r["tag"] in ALWAYS else 1, -(r["gdp"] or 0))
        kinds = Counter(r["kind"] for r in gc)
        self.w(f"## 5. Government changes ({len(gc)} between consecutive samples, 6-16 months apart: " + ", ".join(f"{k} {v}" for k, v in kinds.most_common()) + ")")
        top = sorted(gc, key=score)[:cap]
        for r in sorted(top, key=lambda r: (dkey(r["between"][1]), r["tag"])):
            ch = []
            if "government" in r["changes"]:
                a, b = r["changes"]["government"]
                ch.append(f"{self.gov(a)} -> {self.gov(b)}")
            if "ruler_ig" in r["changes"]:
                a, b = r["changes"]["ruler_ig"]
                ch.append(f"ruler IG {self.ig(a)}->{self.ig(b)}")
            if "ruling_parties" in r["changes"]:
                a, b = r["changes"]["ruling_parties"]
                ch.append(f"party {','.join(self.N.key(x) for x in a or []) or '-'}->{','.join(self.N.key(x) for x in b or []) or '-'}")
            ru = f" ({r['ruler'][0]} -> {r['ruler'][1]})" if r["ruler"][0] != r["ruler"][1] and self.L < 4 else ""
            self.w(f"- {r['between'][0]}..{r['between'][1]} {self.t(r['tag'])}: {'; '.join(ch)}{ru} [{r['kind']}]")
        co = self.F.get("coups") or []
        main = [c for c in co if c["var"] in ("cwp_coup_recent", "cwp_coup_caretaker", "cwp_ebloc_putsch_won_var", "cwp_ebloc_putsch_failed_var")]
        other = Counter(c["var"].replace("cwp_coup_", "") for c in co if c not in main)
        self.w(f"- Coup-system flags per country ({len(co)} onsets): " + ("; ".join(
            f"{c['date']} {self.t(Run.base(c['tag']))} {c['var'].replace('cwp_', '')}" for c in main) or "no coups")
            + (f". Other coup flags: " + ", ".join(f"{k} {v}" for k, v in other.most_common()) if other else ""))
        rest = [r for r in gc if r not in top]
        if rest:
            self.w(f"- Not listed: {len(rest)} more in {len({r['tag'] for r in rest})} countries ("
                   + ", ".join(f"{k} {v}" for k, v in Counter(r["kind"] for r in rest).most_common()) + ")")
        self.w()

    # 6
    def sec_je(self):
        je, L = self.F["journal_entries"], self.L
        self.w("## 6. Journal entries (active spells from yearly samples; first-last year, 'end' = still active)")
        for fam in sorted(je):
            recs = je[fam]
            self.w(f"### {fam} ({len(recs)} spells)")
            by = defaultdict(list)
            for r in recs:
                by[r["type"]].append(r)
            for t, rs in sorted(by.items()):
                lim = [20, 14, 10, 8, 6, 3][L]
                items = []
                for r in rs[:lim]:
                    end = "end" if r["active_at_end"] else r["last_seen"][:4]
                    hint = f" {{{', '.join(v.replace('cwp_', '') for v in r['outcome_vars'])}}}" if r.get("outcome_vars") and (L < 2 or r["type"] in GLOBAL_JE_SHOW) else ""
                    items.append(f"{self.t(r['country']) if r['country'] else 'global'} {r['first_seen'][:4]}-{end}{hint}")
                more = f" +{len(rs) - lim} more" if len(rs) > lim else ""
                self.w(f"- {t.replace('je_cwp_', '')} ({len(rs)}): " + "; ".join(items) + more)
        uc = self.F.get("union_counts") or {}
        if uc:
            self.w("### Major unions (run counters: awake/lead/proclaimed/fade/accession, with first date)")
            for u, ks in sorted(uc.items()):
                self.w(f"- {u}: " + "; ".join(f"{k} {v['count']}" + (f" (from {v['first_seen']})" if v.get("first_seen") else "")
                                              for k, v in sorted(ks.items())))
        fl = self.F["notable_flags"]
        start = fl[0]["first_seen"] if fl else None
        agg = {}
        for f in fl:  # per name: first date and the scopes that had it then (later adopters only counted)
            e = agg.setdefault(f["name"], {"first": f["first_seen"], "scopes": [], "later": 0})
            if f["first_seen"] == e["first"]:
                e["scopes"].append(f["scope"])
            else:
                e["later"] += 1
        per_decade = [24, 18, 14, 10, 7, 5][L]
        dec = defaultdict(list)
        for n, e in sorted(agg.items(), key=lambda kv: dkey(kv[1]["first"])):
            dec[e["first"][:3]].append((n, e))
        self.w(f"### Notable cwp_ flags/variables by first appearance ({len(agg)} names; up to {per_decade} per decade; "
               f"{start} = already in the first dump)")

        def sc(e):
            tags = [x for x in e["scopes"] if x != "global"]
            g = ["global"] if "global" in e["scopes"] else []
            return ",".join(g + tags[:4]) + (f" +{len(tags) - 4}" if len(tags) > 4 else "") + (f"; {e['later']} more later" if e["later"] else "")
        for d3 in sorted(dec):
            lst = dec[d3]
            self.w(f"- {d3}0s ({len(lst)}): " + "; ".join(f"{e['first']} {n.replace('cwp_', '')} [{sc(e)}]" for n, e in lst[:per_decade])
                   + (f" +{len(lst) - per_decade} more" if len(lst) > per_decade else ""))
        self.w()

    # 7
    def sec_div(self):
        self.w("## 7. Divided countries (owners of the core states; X/Y = split state)")
        for nm, rows in self.F["divided"].items():
            self.w(f"### {nm}")
            prev = None
            for r in rows:
                sig = json.dumps(r["owners"], sort_keys=True)
                if sig == prev:
                    continue
                prev = sig
                parts = []
                for o, sts in sorted(r["owners"].items(), key=lambda kv: -len(kv[1])):
                    for x in o.split("/"):
                        self.t(x)
                    parts.append(f"{o}: {len(sts)} states" if len(sts) > (6 if self.L < 2 else 3) else f"{o}: " + ", ".join(self.N.state(s) for s in sts))
                self.w(f"- {r['date']}: " + " | ".join(parts))
            self.w("- (dates not listed are unchanged)")
        self.w()

    # 9
    def sec_pop(self):
        rows = self.F.get("population") or []
        L = self.L
        pm = next((r for r in rows if r.get("curve")), None)
        self.w("## 9. Population vs history (reference: approximate UN WPP / Maddison, millions)")
        if pm:
            self.w(f"Source: the economy thread's popmon ({pm.get('popmon')}, NPops curve `{pm['curve']}` matching this build's defines) "
                   "for population, history reference, SoL, urban proxy, birth/death and migration; popmon entities aggregate tags "
                   "(GER = all German tags incl. DDR, so no separate DDR row; PRC = all Chinese tags). Cells marked * come from this "
                   "tool's own scan (tags popmon lacks). b/d = DERIVED births/deaths per 1000/yr (curve x recorded modifiers, not "
                   "counted by the game); a = arrivals minus attributed departures (assimilation and returns not netted) since the "
                   "previous sample, M (see the migration lines below). n (own-scan cells only) = growth minus a single week's net "
                   "migration x 52, a rough weekly-based figure. Border notes count states held by the entity's tags.")
        elif rows:
            err = self.F.get("population_error")
            self.w(f"**popmon unavailable: {err}.** Showing this tool's own scan instead. n = natural change per 1000/yr "
                   "(growth minus net migration)." if err else
                   "Source: this tool's own scan. n = natural change per 1000/yr (growth minus net migration).")
        if self.F.get("population_own_error"):
            self.w(f"**This tool's own population scan failed ({self.F['population_own_error']}):** tags popmon lacks and the n column are missing.")
        if not rows:
            errs = "; ".join(x for x in (self.F.get("population_error"), self.F.get("population_own_error")) if x) or "no population rows"
            self.w(f"**Population section unavailable: {errs}.**")
            self.w()
            return
        self.w("Ratios outside 0.8-1.2 are flagged (!) with states gained/lost since 1946. Urban = share of pops not "
               "farmers/peasants (popmon also excludes slaves; proxy, rural laborers count as urban).")
        dec = sorted({r["decade"] for r in rows})
        tags = []
        for r in rows:
            if r["tag"] not in tags:
                tags.append(r["tag"])
        self.w("|tag|" + "|".join(str(d) for d in dec) + "|")
        self.w("|-|" + "-|" * len(dec))
        by = {(r["tag"], r["decade"]): r for r in rows}
        for t in tags:
            cells = []
            for d in dec:
                r = by.get((t, d))
                if not r:
                    cells.append("-")
                    continue
                flag = "!" if not (0.8 <= r["ratio"] <= 1.2) else ""
                c = ("*" if r.get("own") and pm else "") + f"{r['pop']:g}/{r['ref']:g}={r['ratio']}{flag}"
                if L < 3:
                    c += f" u{round(r['urban'] * 100) if r['urban'] is not None else '-'} s{'-' if r['sol'] is None else format(r['sol'], 'g')}"
                    if r.get("curve"):
                        a = r.get("arr_minus_dep_m")
                        c += f" a{'-' if a is None else format(round(a, 1) + 0.0, '+.1f') + r.get('mig_flags', '')}"
                if L < 2:
                    if r.get("birth_per_1000") is not None:
                        c += f" b{r['birth_per_1000']:g} d{r['death_per_1000']:g}"
                    else:
                        nat = r.get("natural_per_1000")
                        c += f" n{nat if nat is not None else '-'}"
                cells.append(c)
            self.w(f"|{self.t(t)}|" + "|".join(cells) + "|")
        me = self.F.get("migration_error")
        mt = self.F.get("migration_totals") or []
        if me:
            self.w(f"**Migration unavailable: {me}.**")
        elif mt:
            big = sorted((x for x in mt if abs(x["total_m"]) >= 0.5), key=lambda x: -abs(x["total_m"]))
            small = [self.t(x["entity"]) + x.get("flags", "") for x in mt if abs(x["total_m"]) < 0.5]
            self.w("Migration, arrivals minus attributed departures (assimilation and returns not netted), M, "
                   f"{mt[0]['first']} to {mt[0]['last']}, from popmon's stock-based measure (tools/econ_bench/migration.py): "
                   + "; ".join(f"{self.t(x['entity'])} {x['total_m']:+.1f}{x.get('flags', '')}"
                               + (f" [windows ending {', '.join(f'{y} {v:+.1f}{fl}' for y, v, fl in x['by_window'] if abs(v) >= 0.2 or fl)}]" if L < 3 else "")
                               + (f" (windows not measured, ending {', '.join(x['missing_windows'])})" if x.get("missing_windows") else "")
                               for x in big[: [30, 24, 18, 12, 10, 8][L]])
                   + (f"; under 0.5M: {', '.join(small)}" if small else "") + ".")
            miss = [f"{self.t(x['entity'])} ({', '.join(x['missing_windows'])})" for x in mt if x.get("missing_windows") and abs(x["total_m"]) < 0.5]
            if miss:
                self.w("Windows popmon could not measure (a save failed to scan; totals leave them out): " + "; ".join(miss) + ".")
            ua = self.F.get("migration_unattributed_m")
            self.w("Caveats: moves from a colony to its metropole inside one tag (GBR from the Caribbean, SPA from the Maghreb, USA from "
                   "Puerto Rico) and moves inside one heritage group are invisible by design. The RUS and HND figures depend on the stock "
                   "floor (economy thread: RUS 6.5M with a 1,000 floor, 1.75M with 10,000). Departures are charged by home stock where "
                   "several countries share a culture, and are a lower bound: "
                   + (f"{ua:.2f}M worldwide left cultures no country holds (unattributed). " if ua is not None else "cultures no country holds are unattributed. ")
                   + "Return migration reads as assimilation. Flags: * primary cultures changed in the window, ! above 30% of the "
                   "population (check the cause), ~ a save failed to scan. Each window runs from the previous sample to this one (the "
                   "first is 1946-50, the last runs from the last decade sample to the final save and appears only in the totals). "
                   "The weekly migration rate is not shown: a save holds one week and misses bursts.")
        notes = []
        for r in rows:
            if r.get("gained") or r.get("lost"):
                g, lo = r.get("gained") or [], r.get("lost") or []
                notes.append(f"{r['tag']} {r['decade']} ratio {r['ratio']}: +{len(g)} states" + (f" ({', '.join(g[:4])})" if g else "")
                             + f", -{len(lo)}" + (f" ({', '.join(lo[:4])})" if lo else ""))
        if notes:
            self.w("Flagged border changes since 1946: " + "; ".join(notes[: [40, 30, 20, 15, 10, 8][L]]))
        self.w()

    # 11
    def sec_ends(self):
        """Ending counts vs targets (outcome ledger). Levels: 0 every mainline JE with its targets; 1 drop the notes;
        2 only JEs this run reached plus targets the cross-run share misses; 3+ the cross-run misses only."""
        E = self.F.get("ending_counts") or {}
        L = self.L
        self.w("## 11. Ending counts vs targets (outcome ledger; targets from docs/agents/areas/outcome-targets.tsv)")
        tg = E.get("targets") or {}
        if not E.get("ledger"):
            self.w("**No ledger in this build (cwp_record_ending landed after it); endings are inferred in section 6 only.**")
            self.w()
            return
        ends = E.get("endings") or {}
        rows = tg.get("rows") or []
        if not rows:
            self.w("**Targets file not found (neither at the build commit nor in the tools checkout); counts only.**")
        by_je = defaultdict(list)
        for r in rows:
            if r["kind"] == "je":
                by_je[r["key"]].append(r)
        cross = ending_shares(tg if tg.get("rows") else None)
        if L < 3:
            self.w("This run (count; countries with first year). Target = share of runs, or of concluded cases where marked 'cases'.")
            for je in sorted(set(by_je) | set(ends)):
                got = ends.get(je, {})
                if L >= 2 and not got:
                    continue
                parts = []
                for r in [x for x in by_je.get(je, []) if x["end_id"] != "open"] or [{"end_id": e, "lo": "?", "hi": "?", "unit": "?", "historical": "0", "note": ""} for e in got]:
                    e = got.get(r["end_id"])
                    if not e and L >= 1:
                        continue
                    h = "*" if r.get("historical") == "1" else ""
                    cs = ", ".join(f"{self.t(c['tag'])} {c['first_seen'][:4]}" for c in (e or {}).get("countries", [])[:6])
                    cnt = (e or {}).get("count")
                    parts.append(f"{r['end_id']}{h} {cnt if cnt is not None else 0}" + (f" [{cs}]" if cs else "")
                                 + f" (target {r['lo']}-{r['hi']}% {r['unit']})")
                extra = [e for e in got if e not in {r["end_id"] for r in by_je.get(je, [])}]
                if extra:
                    parts.append("not in targets: " + ", ".join(f"{e} {got[e]['count']}" for e in extra))
                if parts:
                    self.w(f"- {je}: " + "; ".join(parts))
            self.w("(* = historical ending.)")
        if cross:
            miss = [c for c in cross if c["flag"] != "ok"]
            self.w(f"### Running shares across {cross[0]['runs']} ledger runs (flag when beyond 1.64 standard errors of the range)")
            for c in (miss if L >= 1 else cross)[: [60, 40, 25, 20, 15, 10][L]]:
                self.w(f"- {c['je']}.{c['end']}: {c['share']:.0%} of {c['n']} {c['unit']} vs {c['lo']}-{c['hi']}% -> {c['flag']}")
            if L >= 1:
                self.w(f"({len(cross) - len(miss)} endings within range not listed.)")
        sysrows = [r for r in rows if r["kind"] == "sys"]
        if sysrows and L < 2:
            self.w("### World-state checks for the narrative (measure from the sections above; not computed here)")
            self.w("; ".join(f"{r['key']} {r['lo']}-{r['hi']}%" for r in sysrows))
        self.w()

    # 10
    def sec_auto(self):
        A = self.F.get("automation") or {}
        L = self.L
        self.w("## 10. Automation fallback (AI thread's check: building levels whose owner has the first automation rung's "
               "technology but which still run pm_no_automation; share = those levels / all such eligible levels)")
        ys = A.get("years") or []
        if not ys:
            self.w(f"**Automation check unavailable: {A.get('error') or 'no saves near 1960-1990'}.**")
            self.w()
            return
        if A.get("error"):
            self.w(f"**Automation check incomplete: {A['error']}.**")
        top = [8, 8, 6, 5, 4, 3][L]
        for y in ys:
            by = {c["tag"]: c for c in y["countries"]}
            gp = ", ".join(f"{self.t(t)} {round(100 * by[t]['share'])}%" if t in by and by[t]["share"] is not None
                           else f"{self.t(t)} -" for t in y["great_powers"])
            big = sorted((c for c in y["countries"] if c["eligible"] >= Run.AUTO_FLOOR and c["share"] is not None),
                         key=lambda c: (-c["share"], -c["eligible"]))[:top]
            ws = f"{round(100 * y['world_share'])}%" if y["world_share"] is not None else "-"
            self.w(f"- {y['save']}: world {ws} ({y['world_fallen']:,.0f} of {y['world_eligible']:,.0f} levels); "
                   f"great powers: {gp or '-'}; highest shares (eligible >= {Run.AUTO_FLOOR} levels): "
                   + (", ".join(f"{self.t(c['tag'])} {round(100 * c['share'])}% of {c['eligible']:,.0f}" for c in big) or "-"))
        self.w("'-' = no eligible levels (rung 1 not researched, or no such buildings).")
        self.w()

    # 8
    def sec_econ(self):
        E = self.F["economy"]
        self.w("## 8. Great-power economy")
        dates = [r["date"] for r in E["usa_sov_gdp_ratio"]]
        self.w("|tag|metric|" + "|".join(d[:4] if i < len(dates) - 1 else d for i, d in enumerate(dates)) + "|")
        self.w("|-|-|" + "-|" * len(dates))
        for t, rows in E["series"].items():
            by = {r["date"]: r for r in rows}
            for key, lab, sc, nd in (("gdp", "GDP M", 1e6, 0), ("gdp_per_capita", "GDP/cap", 1, 1),
                                     ("population", "pop M", 1e6, 0), ("sol", "SoL", 1, 1)):
                self.w(f"|{self.t(t)}|{lab}|" + "|".join(fnum(by[d][key], sc, nd) if d in by else "-" for d in dates) + "|")
        self.w("|USA/RUS|GDP ratio|" + "|".join(str(r["usa_over_sov"] or "-") for r in E["usa_sov_gdp_ratio"]) + "|")
        self.w()
        do = E["default_onsets"]
        lim = [150, 100, 60, 40, 30, 20][self.L]
        self.w(f"Default onsets seen in samples ({len(do)}): " + "; ".join(f"{d['seen'][:-2] if d['seen'].endswith('.1') else d['seen']} {d['tag']}" for d in do[:lim])
               + (f" +{len(do) - lim} more" if len(do) > lim else ""))
        bk = E["bankruptcies"]
        gp = {t: v for t, v in bk.items() if t in GP_SERIES}
        self.w(f"Bankruptcy dates on record ({len(bk)} countries); watch list: " + ("; ".join(f"{t} {', '.join(v)}" for t, v in gp.items()) or "none"))
        es = E.get("economic_system") or {}
        if es:
            def fmt(seq):
                head = f"{seq[0]['law'].replace('_', ' ')}"
                return head + "".join(f" -> {x['law'].replace('_', ' ')} ({x['after']}..{x['from']})" for x in seq[1:])
            order = ["RUS"] + [t for t in sorted(es) if t != "RUS"]
            self.w("Economic-system law (great powers at any sample + RUS; changes dated to the sample interval): "
                   + "; ".join(f"{self.t(t)}: {fmt(es[t])}" for t in order if t in es))
        self.w()


def make_digest(F, N):
    for scale in (1.0, 0.9, 0.8, 0.7, 0.6):  # tighten every section before cutting the digest (gaps and legend come last)
        D = Digest(F, N)
        D.scale = scale
        txt = D.build()
        if len(txt.encode()) <= DIGEST_CAP:
            break
    if len(txt.encode()) > DIGEST_CAP:
        b = txt.encode()[: DIGEST_CAP - 200].decode("utf-8", "ignore")
        txt = b[: b.rfind("\n")] + "\n\n[digest truncated at the 55 KB cap; see facts.json]\n"
    return txt, "per-section"


# ---------------------------------------------------------------- commands


def jsonable(o):
    if isinstance(o, set):
        return sorted(o)
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(type(o))


# global JEs whose outcome hints stay in the digest at every budget level (structural outcomes worth reading)
GLOBAL_JE_SHOW = {"je_cwp_german_question", "je_cwp_divided_peninsula", "je_cwp_two_koreas", "je_cwp_chinese_civil_war",
                  "je_cwp_partition", "je_cwp_partition_mandate", "je_cwp_two_germanies", "je_cwp_cold_war", "je_cwp_die_wende",
                  "je_cwp_winds_of_change"}
# entries whose variables use a prefix that neither the name nor its initials give
JE_VAR_PREFIX = {"je_cwp_divided_peninsula": "cwp_korea_", "je_cwp_two_koreas": "cwp_tkor_"}

POP_CSV = AAR / "population-monitor.csv"
POP_COLS = ["run", "build", "decade", "sample", "tag", "entity", "game_pop_m", "reference_m", "ratio", "urban_share_proxy",
            "urban_share_workplace", "sol", "birth_per_1000_derived", "death_per_1000_derived", "natural_per_1000_derived",
            "natural_per_1000_observed_weekly_based", "arrivals_minus_attributed_departures_m", "foreign_stock_change_m",
            "attributed_departures_m", "migration_flags", "migration_window_from", "total_growth_per_1000", "curve", "popmon",
            "src_pop", "src_ref", "src_urban", "src_birth_death", "src_migration", "src_observed", "src_growth"]


TARGETS_PATH = "docs/agents/areas/outcome-targets.tsv"
LEDGER_PATH = "common/scripted_effects/cwp_outcome_ledger.txt"


def load_targets(sha):
    """Target shares from the run's build commit (falls back to this checkout's copy). Columns: kind key end_id lo hi
    unit historical horizon note."""
    txt, src = None, None
    if sha:
        try:
            txt = subprocess.run(["git", "-C", str(REPO), "show", f"{sha}:{TARGETS_PATH}"], capture_output=True, text=True,
                                 timeout=60, check=True).stdout
            src = f"build {str(sha)[:9]}"
        except (subprocess.SubprocessError, OSError):
            txt = None
    if txt is None and (REPO / TARGETS_PATH).exists():
        txt, src = (REPO / TARGETS_PATH).read_text(encoding="utf-8-sig"), "tools checkout"
    if not txt:
        return {"source": None, "rows": []}
    lines = [ln.split("\t") for ln in txt.splitlines() if ln.strip()]
    head = lines[0]
    return {"source": src, "rows": [dict(zip(head, ln)) for ln in lines[1:] if len(ln) >= len(head) - 1]}


ENDS_CSV = AAR / "ending-counts.csv"
ENDS_COLS = ["run", "build", "kind", "je", "end", "count", "countries", "first_seen"]


def write_endings_csv(F):
    """Cross-run ending monitor: one row per (run, JE, ending) reached; a ledger run with no endings still gets a
    marker row (kind=run) so it counts in the denominators. Re-extracting a run replaces its rows."""
    import csv
    E = F.get("ending_counts") or {}
    if not E.get("ledger"):
        return
    run, build = F["meta"]["run"], str(F["meta"].get("sha") or "")[:9]
    rows = []
    if ENDS_CSV.exists():
        rows = [{k: r.get(k, "") for k in ENDS_COLS} for r in csv.DictReader(open(ENDS_CSV)) if r["run"] != run]
    rows.append({k: "" for k in ENDS_COLS} | {"run": run, "build": build, "kind": "run"})
    for je, es in sorted((E.get("endings") or {}).items()):
        for end, e in sorted(es.items()):
            rows.append({"run": run, "build": build, "kind": "je", "je": je, "end": end, "count": e.get("count") or len(e.get("countries") or []),
                         "countries": " ".join(c["tag"] for c in e.get("countries") or []), "first_seen": e.get("first_seen") or ""})
    AAR.mkdir(parents=True, exist_ok=True)
    tmp = ENDS_CSV.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ENDS_COLS)
        w.writeheader()
        w.writerows(rows)
    tmp.rename(ENDS_CSV)


def ending_shares(targets=None):
    """Running shares per target ending over every ledger run in ending-counts.csv (the current run included once
    write_endings_csv has run). Unit 'runs': runs reaching the ending / ledger runs. Unit 'cases': the ending's count
    / all endings counted for that JE. Flag: 'low' or 'high' when the share is beyond 1.64 * sqrt(p(1-p)/n) of the
    nearest edge p, else 'ok'. Targets come from this checkout unless given."""
    import csv
    import math
    if not ENDS_CSV.exists():
        return []
    rs = list(csv.DictReader(open(ENDS_CSV)))
    runs = sorted({r["run"] for r in rs if r["kind"] == "run"})
    if not runs:
        return []
    reach = defaultdict(set)
    cnt, tot = Counter(), Counter()
    for r in rs:
        if r["kind"] != "je":
            continue
        reach[(r["je"], r["end"])].add(r["run"])
        cnt[(r["je"], r["end"])] += int(float(r["count"] or 0))
    trs = [t for t in (targets or load_targets(None))["rows"] if t["kind"] == "je" and t["end_id"] != "open" and not t["end_id"].startswith("(")]
    for t in trs:  # case denominators: every concluded case of the JE, i.e. the sum over its target endings
        tot[t["key"]] += cnt[(t["key"], t["end_id"])]
    out = []
    for t in trs:
        k = (t["key"], t["end_id"])
        if t["unit"] == "cases":
            n = tot[t["key"]]
            share = cnt[k] / n if n else None
        else:
            n = len(runs)
            share = len(reach[k]) / n
        if share is None:
            continue
        try:
            lo, hi = float(t["lo"]) / 100, float(t["hi"]) / 100
        except ValueError:
            continue
        flag = "ok"
        if share < lo and lo - share > 1.64 * math.sqrt(max(lo * (1 - lo), 1e-4) / n):
            flag = "low"
        elif share > hi and share - hi > 1.64 * math.sqrt(max(hi * (1 - hi), 1e-4) / n):
            flag = "high"
        out.append({"je": t["key"], "end": t["end_id"], "share": share, "n": n, "unit": t["unit"], "lo": t["lo"], "hi": t["hi"],
                    "flag": flag, "runs": len(runs)})
    return out


AUTO_CSV = AAR / "automation-fallback.csv"
AUTO_COLS = ["run", "build", "decade", "save", "tag", "great_power", "fallen_levels", "eligible_levels", "share", "error"]


def write_automation_csv(F):
    """Cross-run automation-fallback monitor: per run, decade and country (tag WORLD for the total); re-extracting a run
    replaces its rows. A run whose check failed gets one row with the error."""
    import csv
    run, build = F["meta"]["run"], str(F["meta"].get("sha") or "")[:9]
    rows = []
    if AUTO_CSV.exists():
        rows = [{k: r.get(k, "") for k in AUTO_COLS} for r in csv.DictReader(open(AUTO_CSV)) if r["run"] != run]
    A = F.get("automation") or {}
    for y in A.get("years") or []:
        rows.append({"run": run, "build": build, "decade": y["decade"], "save": y["save"], "tag": "WORLD", "great_power": "",
                     "fallen_levels": y["world_fallen"], "eligible_levels": y["world_eligible"],
                     "share": "" if y["world_share"] is None else y["world_share"], "error": ""})
        for c in y["countries"]:
            rows.append({"run": run, "build": build, "decade": y["decade"], "save": y["save"], "tag": c["tag"],
                         "great_power": "yes" if c["tag"] in y["great_powers"] else "", "fallen_levels": c["fallen"],
                         "eligible_levels": c["eligible"], "share": "" if c["share"] is None else c["share"], "error": ""})
    if A.get("error"):
        rows.append({k: "" for k in AUTO_COLS} | {"run": run, "build": build, "error": A["error"]})
    tmp = AUTO_CSV.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=AUTO_COLS)
        w.writeheader()
        w.writerows(rows)
    tmp.rename(AUTO_CSV)


def write_population_csv(F):
    """Cross-run population monitor: one row per run, tag and decade; re-extracting a run replaces its rows."""
    import csv
    run, build = F["meta"]["run"], str(F["meta"].get("sha") or "")[:9]
    rows = []
    if POP_CSV.exists():
        rows = [{k: r.get(k, "") for k in POP_COLS} for r in csv.DictReader(open(POP_CSV)) if r["run"] != run]
    for r in F.get("population") or []:
        v = lambda k: "" if r.get(k) is None else r[k]
        src = r.get("source") or {}
        pmrow = "birth_death" in src
        rows.append({"run": run, "build": build, "decade": r["decade"], "sample": r["sample"], "tag": r["tag"],
                     "entity": v("entity") or r["tag"], "game_pop_m": r["pop"], "reference_m": r["ref"], "ratio": r["ratio"],
                     "urban_share_proxy": v("urban"), "urban_share_workplace": v("urban_work"), "sol": r["sol"],
                     "birth_per_1000_derived": v("birth_per_1000"), "death_per_1000_derived": v("death_per_1000"),
                     "natural_per_1000_derived": v("natural_per_1000") if pmrow else "",
                     "natural_per_1000_observed_weekly_based": "" if pmrow else v("natural_per_1000"),
                     "arrivals_minus_attributed_departures_m": v("arr_minus_dep_m"), "foreign_stock_change_m": v("arrivals_m"),
                     "attributed_departures_m": v("departures_m"), "migration_flags": v("mig_flags"),
                     "migration_window_from": v("mig_window_from"),
                     "total_growth_per_1000": v("growth_per_1000"), "curve": v("curve"), "popmon": v("popmon"),
                     "src_pop": src.get("pop", ""), "src_ref": src.get("ref", "aar reference" if not pmrow else ""),
                     "src_urban": src.get("urban", ""), "src_birth_death": src.get("birth_death", "none"),
                     "src_migration": src.get("migration", "none"),
                     "src_observed": src.get("observed_natural", src.get("natural", "")),
                     "src_growth": src.get("growth", "aar-scan" if not pmrow else "")})
    tmp = POP_CSV.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=POP_COLS)
        w.writeheader()
        w.writerows(rows)
    tmp.rename(POP_CSV)


def cmd_pending(a):
    state = load_state()
    st, skipped = state.get("delivered", {}), state.get("skipped", {})
    n = 0
    for r in sorted(load_catalog().values(), key=lambda r: r.get("started") or ""):
        if r.get("source") != "observer" or r.get("status") != "ok" or (r.get("years_reached") or 0) < a.min_year:
            continue
        if r["run"] in st or r["run"] in skipped or not saves_of(r["outdir"]):
            continue
        ed = econ_dir_for(r)  # econ_bench may still be ingesting after the run is catalogued
        if ed:
            yrs = [dkey(Path(f).stem)[0] for f in glob.glob(str(ed / "*.json")) if re.match(r"\d{4}-", Path(f).stem)]
            if yrs and max(yrs) < (r.get("years_reached") or 0):
                print(f"{r['run']}: econ ingest still at {max(yrs)} of {r['years_reached']}; not ready", file=sys.stderr)
                continue
        req = request_for(r["run"])
        br = ",".join(m["branch"] for m in r.get("members", [])) or "-"
        print(f"{r['run']}\t{r['outdir']}\t{(r.get('sha') or '')[:9]}\t{br}\t{r['years_reached']}\t"
              f"{(req or {}).get('id', '')} {((req or {}).get('note') or '')[:100]}")
        n += 1
    if not n:
        print("no pending runs", file=sys.stderr)


def find_row(x: str) -> dict:
    cat = load_catalog()
    if x in cat:
        return cat[x]
    rx = os.path.realpath(x)
    for r in cat.values():
        if r["run"] == x or os.path.basename(r["outdir"].rstrip("/")) == x or os.path.realpath(r["outdir"]) == rx:
            return r
    raise SystemExit(f"aar: {x} is not in the catalog")


def cmd_extract(a):
    row = find_row(a.run)
    N = Names()
    R = Run(row, N)
    F = R.facts()
    out = AAR / row["run"].replace("/", "_")
    out.mkdir(parents=True, exist_ok=True)
    fj = out / "facts.json"
    json.dump(F, open(fj, "w"), default=jsonable, indent=1)
    F = json.load(open(fj))
    write_endings_csv(F)
    txt, level = make_digest(F, N)
    write_population_csv(F)
    write_automation_csv(F)
    names = [c["ruler"]["name"] for sn in F["snapshots"] for c in sn["countries"] if c.get("ruler")] + \
            [n for g in F["government_changes"] for n in g["ruler"]]
    bad = sorted({n for n in names if n and "Blank" in n})
    if bad:
        raise SystemExit(f"aar: self-check failed, unresolved name keys in output: {bad[:10]}")
    (out / "digest.md").write_text(txt)
    print(f"{fj}\t{fj.stat().st_size} bytes")
    print(f"{out / 'digest.md'}\t{len(txt.encode())} bytes ({level})")


def save_state(s):
    AAR.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    json.dump(s, open(tmp, "w"), indent=1)
    tmp.rename(STATE)


def cmd_skip(a):
    s = load_state()
    run = find_row(a.run)["run"]
    s.setdefault("skipped", {})[run] = {"reason": a.reason, "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    save_state(s)
    print(f"skipped {run}: {a.reason}")


def cmd_mark(a):
    s = load_state()
    run = find_row(a.run)["run"]
    s.setdefault("delivered", {})[run] = {"url": a.url, "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    save_state(s)
    print(f"marked {run} delivered: {a.url}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("pending")
    pp.add_argument("--min-year", type=int, default=MIN_YEAR)
    e = sub.add_parser("extract")
    e.add_argument("run", help="run id or outdir")
    m = sub.add_parser("mark")
    m.add_argument("run")
    m.add_argument("url")
    k = sub.add_parser("skip")
    k.add_argument("run")
    k.add_argument("reason")
    a = p.parse_args()
    {"pending": cmd_pending, "extract": cmd_extract, "mark": cmd_mark, "skip": cmd_skip}[a.cmd](a)


if __name__ == "__main__":
    main()
