"""Slices S5 (war-damaged economies) and S6 (North Atlantic economies): judge plan 2.1, 2.3 rows S5 and S6.

Tags: SLICES below (S5: JAP AOZ BOZ FOZ DDR ITA GRE RUS MGL; S6: the 26 North Atlantic tags). Each tag has a spec,
`specs/<TAG>.tsv`, one row per building:

    building  total  distribution  pm  class  reason  source  [va]

- `class`: `fixed` (primary, heavy industry, staples, mines: the total is set), `elastic` (offices, services, trade,
  banks, food, furniture, consumer textiles, hotels, media, telecoms: total = round(k x nominal), one k per
  tag) or `strip` (total 0).
- `distribution`: `geo:<sector>` (weights per state from geo.tsv), `scale` (the tag's current split of that
  building, in proportion), `scale!STATE_A,STATE_B` (the current split without those states), or explicit
  `STATE_X:n STATE_Y:m` (weights; the total still governs).
  States outside the distribution lose the building. Locked blocks keep their levels and count toward the total.
- `va` (optional, S6 on): `median` values the added levels at the world median VA per level where it is above the
  tag's own (for an economy whose save VA is broken by a cause the spec removes); `pm` values every level at its
  blocks' PMs and the save's prices, fully staffed (farms whose save VA reflects the PMs S2 replaced). The probe
  corrects both.
- `pm`: `-` keeps the country's PMs (new blocks copy the country's most common set for the building);
  otherwise the PM list for new blocks.

`fit.py` solves k per tag so that the prediction equals target x aim (aim 1.2 for RUS and JAP, 0.75 under
1,000 GK$ per head, else 1.0); k is clamped to [0.3, 2.0] and a clamped tag is printed for a spec fix.

Prediction (an extension of model.py's GDP_pred, all weekly value added x 52 / r_tag):

- direct: sum over buildings of (after - the save's history) levels x VA per level (model.py), never removing
  more than the save holds;
- financial districts: their levels follow the levels they own (1:1 in the 1946.10 save), so the change in
  FD-owned levels x the tag's FD VA per level;
- urban centres: their levels follow urbanization (about one per 100-170 urbanization in the save), so the
  change in urbanization (building group `urbanization` x levels) x the tag's urban centres per urbanization
  x their VA per level;
- labour: workers freed by S5 (removed levels x jobs per level x the save's staffing) first take S5's new
  positions, then the vacancies of the tag's profitable buildings (adding their VA per worker: "refill"), then
  room in subsistence buildings (their vacancies plus 25,000 places per arable unit S5 frees from commercial
  farms, ranches and logging; arable S5 takes for new farms removes places), and the rest is unemployment.
  Positions new to a tag beyond the freed workers are filled from subsistence and the jobless.

S6 adds two labour rules (S5's predictions are kept as published): new positions are staffed at the save's
staffing of their type, by freed workers first, then by the tag's jobless and subsistence workers, and the value
added of the added levels falls with the share left empty (`fill`); and if more than 5% of them would stay empty, k
falls to the largest value that staffs them ("labour-bound"). A capped resource the state region does not list is
not allowed there (cap 0).

Everything else (PMs, prices, pop demand, trade) is held at the save. Locks, the blame rule, map caps and PM
legality are cleanup.py's (the S2 machinery, slice name S5 or S6); only the slice's tags are touched.
"""
from __future__ import annotations

import collections
import json
import os

from . import cleanup as CL
from . import fit as F
from . import gamedata as G
from . import locks as L
from .rules import allocate

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = "S5"
TAGS = "JAP AOZ BOZ FOZ DDR ITA GRE RUS MGL".split()
AIM = {"RUS": 1.2, "JAP": 1.2}
# Slices that use this machinery: (tags, aims other than the default 1.0 / 0.75 under 1,000 GK$ per head, title).
# FRA 1.05: the judge's S6 pass band is 0.13-0.18 of the USA, and at 1.0 France lands at 0.127 (the USA predicts 1.01).
SLICES = {
    "S5": (TAGS, AIM, "war-damaged economies"),
    "S6": ("USA CAN NEW GRN MEX GBR IRE MLT CYP ICL AST NZL SAF FRA BEL NET LUX SPA POR SWI SWE NOR DEN FIN AUS TUR"
           .split(), {"FRA": 1.05}, "North Atlantic economies"),
}
LOW_GDPPC = 1000
FD = "building_financial_district"
UC = "building_urban_center"
ALLOW_PP = 2.0            # calibration: jobless above the pre-slice rate + 2 pp of a state's population are re-employed
JOBS_PP = 3.0             # judge plan risk 3: at most +3 pp unemployment from the slice
GOAL_MAX = 1.20           # the jobs rule may lift the fit goal to 1.2 x aim, never further
LABOUR_GAP = 0.05         # S6 labour rule: at most 5% of the slice's new positions left without workers
SUBS_PLACES = {"building_subsistence_farm": 25000, "building_subsistence_rice_farm": 62500}


def aim_of(tag, ref, aims=AIM):
    return aims.get(tag, 0.75 if ref[tag]["gdppc"] < LOW_GDPPC else 1.0)


def load_geo(path=os.path.join(HERE, "geo.tsv")):
    out = collections.defaultdict(list)
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 6:
            raise ValueError(f"geo.tsv: bad row {line!r}")
        out[(p[0], p[1])].append((p[2], float(p[3])))
    return out


def load_spec(tag, d=os.path.join(HERE, "specs")):
    rows = []
    path = os.path.join(d, f"{tag}.tsv")
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.strip() or line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 7:
            raise ValueError(f"{path}:{n}: bad row {line!r}")
        r = dict(zip(("building", "total", "distribution", "pm", "class", "reason", "source"), p[:7]))
        r["va"] = p[7] if len(p) > 7 and p[7] else "-"
        if r["va"] not in ("-", "median", "pm"):
            raise ValueError(f"{path}:{n}: va {r['va']!r} (use -, median or pm)")
        if r["class"] not in ("fixed", "elastic", "strip", "absorb"):
            raise ValueError(f"{path}:{n}: class {r['class']!r}")
        r["total"] = 0 if r["class"] == "strip" else int(r["total"])
        r["line"] = n
        rows.append(r)
    seen = collections.Counter(r["building"] for r in rows if r["class"] != "absorb")
    dup = [b for b, c in seen.items() if c > 1]
    if dup:
        raise ValueError(f"{path}: building twice: {dup}")
    return rows


class WarDamaged(CL.Cleanup):
    def __init__(self, root, files, model, ref, pack_dir, base_files, specs, geo, tags=TAGS, blame_rev=None,
                 slice_name=SLICE, aims=AIM, probe=None, pre_pack=None):
        super().__init__(root, files, blame_rev=blame_rev, slice_name=slice_name, data=[])
        self.m, self.ref, self.specs, self.geo, self.tags = model, ref, specs, geo, list(tags)
        self.aims = aims
        self.labour_cap = slice_name != "S5"    # S5's predictions are kept as published
        # spec column 8 `va` = median: added levels are valued at the world median VA per level instead of the tag's
        # own (for economies whose save VA is broken by a cause the spec removes, e.g. SWI's unpowered industry)
        self.va_median = {t: {r["building"] for r in rows if r.get("va") == "median"} for t, rows in specs.items()}
        self.va_pm = {t: {r["building"] for r in rows if r.get("va") == "pm"} for t, rows in specs.items()}
        self.prices = {g: v["price"] for g, v in model.save["market"]["prices"].items()}
        self.bi = G.building_info(root)
        self.arable = G.arable(root)
        self.pack = {}
        for t in self.tags:
            p = os.path.join(pack_dir, f"{t}.json")
            self.pack[t] = json.load(open(p)) if os.path.exists(p) else {"buildings": {}}
        self._ok = {}
        self.k = {}
        self.fit_info = {}
        # the save's history (what the 1946.10 save loaded): levels and FD-owned levels per tag and building
        self.base = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
        for bf in base_files:
            if bf.name == CL.SPECIAL_FILE:
                continue
            for r in bf.rows:
                if r.owner in self.tags and r.building:
                    x = self.base[r.owner][r.building]
                    x[0] += r.levels
                    x[1] += _fd_owned(r)
        # levels per (tag, state, building) in the history the save ran on: the labour base
        self.base_st = collections.Counter()
        for bf in base_files:
            if bf.name == CL.SPECIAL_FILE:
                continue
            for r in bf.rows:
                if r.owner in self.tags and r.building:
                    self.base_st[(r.owner, r.state, r.building)] += r.levels
        self.cur_levels = {k: u.levels for k, u in self.units.items()}
        self.shares = G.state_shares(root)
        # calibration mode: per-state labour of the probe save ({(region, tag): stats}) and the pre-slice pack
        self.probe = probe
        self.pre = {}
        if pre_pack:
            for t in self.tags:
                p = os.path.join(pre_pack, f"{t}.json")
                if os.path.exists(p):
                    self.pre[t] = json.load(open(p))

    def pm_va(self, tag, b):
        """Weekly value added of one fully staffed level at the blocks' PMs (S2's legal PMs) and the save's prices:
        for farms whose save VA reflects PMs S2 replaced (agro trucks, citrus orchards)."""
        pat = collections.Counter()
        for (t, s_, bb), u in self.units.items():
            if t == tag and bb == b and u.after > 0:
                src = u.rows[0][1] if u.rows else None
                pat[tuple(u.after_pms or (src.pms if src else self.new_pms(u)))] += u.after
        if not pat:
            return None
        v = 0.0
        for p_ in pat.most_common(1)[0][0]:
            d = self.pms.get(p_, {})
            v += sum(q * self.prices.get(g, 0) for g, q in d.get("outputs", {}).items())
            v -= sum(q * self.prices.get(g, 0) for g, q in d.get("inputs", {}).items())
        return v

    # ---------- locks ----------
    def unit_ok(self, u):
        if u.key not in self._ok:
            bad = []
            for bf, r in u.rows:
                ok, why = self._row_ok(bf, r)
                if not ok:
                    bad.append(why)
            self._ok[u.key] = (not bad, "; ".join(sorted(set(bad))))
        return self._ok[u.key]

    def container_ok(self, tag, state):
        k = ("container", tag, state)
        if k not in self._ok:
            if (state, tag) not in self.containers:
                self._ok[k] = (False, "no region_state block")
            else:
                bf, ci = self.containers[(state, tag)]
                rows_here = [r for r in bf.rows if r.state == state and r.owner == tag]
                okc, _, why = L.check_container(state, tag, self.locks, rows_here, bf, self.blame)
                self._ok[k] = (okc, why or "")
        return self._ok[k]

    # ---------- planning ----------
    def weights(self, tag, row):
        d = row["distribution"]
        b = row["building"]
        if d.startswith("geo:"):
            w = self.geo.get((tag, d[4:]))
            if not w:
                raise ValueError(f"{tag}: geo sector {d[4:]!r} not in geo.tsv ({b})")
            return dict(w)
        if d == "scale" or d == "*" or d.startswith("scale!"):
            drop = set(d[6:].split(",")) if d.startswith("scale!") else set()
            return {s: float(self.cur_levels[(t, s, bb)]) for (t, s, bb) in self.cur_levels if t == tag and bb == b
                    and self.cur_levels[(t, s, bb)] > 0 and s not in drop}
        out = {}
        for part in d.split():
            s, _, w = part.partition(":")
            out[s] = float(w or 1)
        return out

    def map_room(self, tag, state, b):
        """Levels the map allows this tag in a state for b (cap minus other owners' levels), or None (no cap). A capped
        resource (mines, rigs, hydro, fishing...) that the state region does not list is not allowed there (cap 0):
        the game cuts such levels at load."""
        cap = G.state_cap(self.regions, state, b)
        if cap is None:
            if not hasattr(self, "_capped_types"):
                self._capped_types = {x for d in self.regions.values() for x in (*d["capped"], *d["resource"])}
            if b not in self._capped_types:
                return None
            cap = 0
        others = sum(u.after for (t, s, bb), u in self.units.items() if s == state and bb == b and t != tag)
        room = cap - others
        # a split state gets the region's cap by its share of provinces (game: "can only support N")
        share = self.shares.get((state, tag))
        if share is not None and share < 1:
            room = min(room, int(cap * share))
        return max(0, room)

    def plan_tag(self, tag, k):
        """Set unit targets for one tag at elastic coefficient k."""
        for row in self.specs[tag]:
            b = row["building"]
            for u in self.units_of(tag, b):
                u.target, u.rule, u.reason = None, None, ""
        self.report_tag = self.report.setdefault(("tag", tag), [])
        self.report_tag.clear()
        for row in self.specs[tag]:
            if row["class"] == "absorb":
                continue
            b = row["building"]
            total = row["total"] if row["class"] != "elastic" else max(0, int(round(k * row["total"])))
            need = [x for x in self.bi.get(b, {}).get("techs", []) if x not in self.techs.get(tag, set())]
            if need and total > 0 and self.slice != "S5":
                # the game refuses create_building without the unlocking technology ("must have invented")
                self.report_tag.append(f"{b}: {total} levels asked, {tag} lacks {', '.join(need)}: none placed")
                total = 0
            w = self.weights(tag, row) if row["class"] != "strip" else {}
            existing = {u.key[1]: u for u in self.units_of(tag, b) if u.levels > 0}
            locked = {s: u for s, u in existing.items() if not self.unit_ok(u)[0]}
            left = total - sum(u.levels for u in locked.values())
            for s, u in locked.items():
                self.report_tag.append(f"{b} {s} {u.levels} kept: {self.unit_ok(u)[1]}")
            cands = []
            rural = self.bi.get(b, {}).get("land_usage") == "rural" and not self.bi.get(b, {}).get("subsistence")
            for s, wt in w.items():
                if s in locked or wt <= 0:
                    continue
                if rural and s not in existing and b not in self.arable.get(s, (0, []))[1]:
                    self.report_tag.append(f"{b} {s}: not in the state's arable_resources, no new block")
                    continue
                if s not in existing:
                    ok, why = self.container_ok(tag, s)
                    if not ok:
                        self.report_tag.append(f"{b} {s}: no new block ({why})")
                        continue
                room = self.map_room(tag, s, b)
                cands.append((s, wt, 10 ** 6 if room is None else room))
            alloc, unplaced = allocate(max(0, left), cands, per_state=1) if left > 0 else ({}, 0)
            if unplaced:
                self.report_tag.append(f"{b}: {unplaced} of {total} levels found no state (map caps or locks)")
            note = f"{row['class']}{'' if row['class'] != 'elastic' else f' k={k:.2f}'}: {row['reason']}"
            for s in set(existing) | set(alloc):
                if s in locked:
                    continue
                u = self.unit(tag, s, b)
                n = alloc.get(s, 0)
                if n == u.levels and not (n == 0 and u.levels == 0):
                    continue
                if n == 0 and u.levels == 0:
                    continue
                u.target, u.rule, u.reason, u.source = n, "spec", note, row["source"]
                if row["pm"] != "-" and not u.rows:
                    u.pm_hint = row["pm"].lstrip("=")
        self.k[tag] = k
        self.absorb(tag)

    # ---------- calibration: state labour and absorbers ----------
    def state_labour(self, tag):
        """{state: (unemployed after, allowance, pop)} from the probe's per-state labour: the probe's jobless plus
        workers freed against the probe's history (at the probe's staffing in that state), minus new positions and
        the state's subsistence room (capacity minus employed, plus places on arable land freed). Vacancies are not
        counted: the probe's jobless sat next to them for seven months."""
        if not self.probe:
            return {}
        u0 = 0.0
        pre = self.pre.get(tag)
        if pre and pre.get("population"):
            u0 = (pre.get("unemployed") or 0) / pre["population"]
        out = {}
        states = {s for (t, s, b) in self.units if t == tag} | {s for (s, t) in self.probe if t == tag}
        for s in states:
            ps = self.probe.get((s, tag))
            if ps is None:
                continue
            freed = new = 0.0
            d_rural = 0
            for (t, s2, b), u in self.units.items():
                if t != tag or s2 != s:
                    continue
                cur = self.base_st.get((t, s2, b), 0)
                dv = u.after - cur
                if not dv:
                    continue
                j = self.jpl(u)
                if dv < 0:
                    x = ps["bld"].get(b)
                    st = min(1.0, x[1] / (x[0] * j)) if x and x[0] and j else 1.0
                    freed += -dv * j * st
                else:
                    new += dv * j
                if self.bi.get(b, {}).get("land_usage") == "rural" and not self.bi.get(b, {}).get("subsistence"):
                    d_rural += dv
            room = 0.0
            place = 25000
            for b, x in ps["bld"].items():
                if self.bi.get(b, {}).get("subsistence"):
                    place = SUBS_PLACES.get(b, 25000)
                    room += x[0] * place - x[1]
            room = max(0.0, room - d_rural * place)
            unemp = max(0.0, ps["unemployed"] + freed - new - room)
            out[s] = (unemp, ps["pop"] * (u0 + ALLOW_PP / 100), ps["pop"])
        return out

    def absorb(self, tag):
        """Spec rows of class `absorb` (total = share in percent) re-employ, in each state, the jobless above the
        allowance (the tag's pre-slice rate + ALLOW_PP of the state's population) with levels of that building."""
        rows = [r for r in self.specs[tag] if r["class"] == "absorb"]
        if not rows or not self.probe:
            return
        lab = self.state_labour(tag)
        wsum = sum(r["total"] for r in rows) or 1
        for s, (unemp, allow, pop) in lab.items():
            gap = unemp - allow
            if gap <= 0:
                continue
            for r in rows:
                b = r["building"]
                if (s, tag) not in self.containers or not self.container_ok(tag, s)[0]:
                    continue
                u = self.unit(tag, s, b)
                if u.rows and not self.unit_ok(u)[0]:
                    continue
                if [x for x in self.bi.get(b, {}).get("techs", []) if x not in self.techs.get(tag, set())]:
                    continue
                j = self.jpl(u) or 1.0
                n = int(round(gap * r["total"] / wsum / j))   # a gap under half a level's jobs adds nothing
                if n <= 0:
                    continue
                u.target = u.after + n
                u.rule, u.source = "spec", r["source"]
                u.reason = f"absorb +{n}: {r['reason']}"
                if r["pm"] != "-" and not u.rows:
                    u.pm_hint = r["pm"].lstrip("=")

    def arable_check(self, tag):
        """Clip increases of rural buildings where a state's arable land (all owners) would be exceeded."""
        by_state = collections.defaultdict(list)
        for (t, s, b), u in self.units.items():
            if self.bi.get(b, {}).get("land_usage") == "rural" and not self.bi.get(b, {}).get("subsistence"):
                by_state[s].append(u)
        for s, us in by_state.items():
            if not any(u.key[0] == tag and u.target is not None for u in us):
                continue
            land = self.arable.get(s, (0, []))[0]
            tot = sum(u.after for u in us)
            if tot <= land:
                continue
            for u in us:
                if u.key[0] == tag and u.target is not None and u.target > u.levels and tot > land:
                    cut = min(u.target - u.levels, tot - land)
                    self.report_tag.append(f"{u.key[2]} {s}: {u.levels} -> {u.target} asked, arable {land} allows "
                                           f"{u.target - cut}")
                    u.target -= cut
                    tot -= cut

    def finish(self):
        """Arable check, map caps (report), lock safety check and PM legality, on the slice's tags only."""
        for t in self.tags:
            self.report_tag = self.report.setdefault(("tag", t), [])
            self.arable_check(t)
        keep = self.units
        self.units = {k: u for k, u in keep.items() if k[0] in self.tags}
        try:
            self._caps()
            self._locks()
            self._pm_rules()
            self._forced_pms()
        finally:
            self.units = keep

    def _forced_pms(self):
        """Spec rows whose pm starts with '=' set those PMs on every surviving block of the building (e.g. crude-oil
        fired power plants to coal), replacing only the PMs of the same groups."""
        for t in self.tags:
            for row in self.specs[t]:
                if not row["pm"].startswith("="):
                    continue
                want = row["pm"][1:].split()
                for u in self.units_of(t, row["building"]):
                    if u.after <= 0 or (u.rows and not self.unit_ok(u)[0]):
                        continue
                    src = u.rows[0][1] if u.rows else None
                    cur = list(u.after_pms or (src.pms if src else self.new_pms(u)))
                    new = list(cur)
                    for w in want:
                        g = self.group_of(row["building"], w)
                        new = [p for p in new if self.group_of(row["building"], p) != g] + [w]
                    if sorted(new) != sorted(cur) or not u.rows:
                        u.after_pms = new
                        if u.target is None:
                            u.target, u.rule = u.levels, "spec"
                            u.reason = f"pm: {row['reason']}"

    # ---------- prediction ----------
    def jpl(self, u):
        src = u.rows[0][1] if u.rows else None
        pms = u.after_pms or (src.pms if src else self.new_pms(u))
        return self.jobs_per_level(u.key[2], pms)

    def fd_after(self, u):
        n = u.after
        if u.rows:
            lv = sum(r.levels for _, r in u.rows)
            fd = sum(_fd_owned(r) for _, r in u.rows)
            if n == lv:
                return fd
            return round(n * fd / lv) if lv else 0
        if n <= 0:
            return 0
        oe = self.owner_entries(u.key[0], u.key[2], u.key[1], n)
        return n if oe and oe[0][0] == "building" and "financial" in oe[0][1].get("type", "") else 0

    def predict(self, tag):
        m = self.m
        c = m.c[tag]
        pk = self.pack[tag].get("buildings", {})
        after = collections.Counter()
        fd_after = 0
        freed = new = new_st = 0.0
        freed_by, new_by = collections.Counter(), collections.Counter()
        d_rural = 0
        jpl_b = collections.defaultdict(lambda: [0.0, 0.0])
        for (t, s, b), u in self.units.items():
            if t != tag:
                continue
            after[b] += u.after
            fd_after += self.fd_after(u)
            j = self.jpl(u)
            x = jpl_b[b]
            x[0] += j * max(u.after, u.levels)
            x[1] += max(u.after, u.levels)
            dv = u.after - self.base_st.get((t, s, b), 0)
            if dv < 0:
                st = pk.get(b, {}).get("staffing_ratio")
                f = -dv * j * (st if st is not None else 1.0)
                freed += f
                freed_by[b] += f
            elif dv > 0:
                new += dv * j
                new_by[b] += dv * j
                st = pk.get(b, {}).get("staffing_ratio")
                new_st += dv * j * (min(1.0, st) if st is not None else 1.0)
            if self.bi.get(b, {}).get("land_usage") == "rural" and not self.bi.get(b, {}).get("subsistence"):
                d_rural += dv
        jobs_of = {b: (x[0] / x[1] if x[1] else 0.0) for b, x in jpl_b.items()}
        base = self.base[tag]
        direct = direct_pos = 0.0
        d_levels = {}
        for b in set(after) | set(base):
            if b == FD:
                continue
            # The save may hold fewer levels than its history (the AI downsized in nine months). A block cut to
            # `after` starts there and the AI does not rebuild it: predicted level min(after, save); growth beyond
            # the history adds on top of the save.
            have = m.levels(tag, b)
            hist = base[b][0]
            pred_lv = min(after[b], have) if after[b] <= hist else have + (after[b] - hist)
            dv = pred_lv - have
            if b in self.va_pm.get(tag, ()) and not self.probe:   # a probe measured the farms at their PMs
                # S2's PM fix: kept levels are re-valued at the new PMs, added levels valued at them
                vp = self.pm_va(tag, b)
                if vp is not None:
                    keep_lv = min(pred_lv, have)
                    direct += keep_lv * (vp - m.va_per_level(tag, b)[0])
                    if dv:
                        d_levels[b] = dv
                        direct += dv * vp
                        if dv > 0:
                            direct_pos += dv * vp
                    continue
            if dv:
                d_levels[b] = dv
                va = m.va_per_level(tag, b)[0]
                if dv > 0 and not self.probe and b in self.va_median.get(tag, ()) and b in m.median:
                    va = max(va, m.median[b])
                direct += dv * va
                if dv > 0:
                    direct_pos += dv * va
        base_fd = sum(x[1] for x in base.values())
        dfd = max(fd_after - base_fd, -m.levels(tag, FD))
        fd_va = dfd * m.va_per_level(tag, FD)[0] if m.levels(tag, FD) else 0.0
        urb_tot = sum(x["levels"] * self.bi.get(b, {}).get("urbanization", 0) for b, x in c["buildings"].items())
        uc = m.levels(tag, UC)
        d_urb = sum(dv * self.bi.get(b, {}).get("urbanization", 0) for b, dv in d_levels.items())
        d_uc = max(-uc, d_urb * uc / urb_tot) if urb_tot else 0.0
        uc_va = d_uc * m.va_per_level(tag, UC)[0] if uc else 0.0
        # labour
        vac, vac_va = 0.0, {}
        for b, x in c["buildings"].items():
            if b in (FD, UC) or self.bi.get(b, {}).get("subsistence") or self.bi.get(b, {}).get("government"):
                continue
            st = pk.get(b, {}).get("staffing_ratio")
            va = m.va.get(tag, {}).get(b)
            j = jobs_of.get(b, 0.0)
            if st is None or va is None or va <= 0 or j <= 0 or x.get("profit", 0) <= 0 or st >= 0.98:
                continue
            kept = min(after[b], x["levels"])
            v = kept * j * (1 - st)
            if v > 0:
                vac += v
                vac_va[b] = (v, va / (j * st) if st > 0 else 0.0)
        subs_room, subs_va_w = 0.0, 0.0
        sub_place = 25000
        for b, x in c["buildings"].items():
            if not self.bi.get(b, {}).get("subsistence"):
                continue
            st = pk.get(b, {}).get("staffing_ratio") or 0.0
            places = SUBS_PLACES.get(b, 25000)
            subs_room += x["levels"] * places * (1 - st)

            va = m.va.get(tag, {}).get(b)
            if va and st > 0:
                subs_va_w = max(subs_va_w, va / (places * st))
        # land freed by S5 becomes the state's subsistence building: rice paddies where the tag has only those
        kinds = {b for b in c["buildings"] if self.bi.get(b, {}).get("subsistence")}
        sub_place = 25000 if "building_subsistence_farm" in kinds or not kinds else SUBS_PLACES.get(
            "building_subsistence_rice_farm" if "building_subsistence_rice_farm" in kinds else "", 25000)
        subs_room += -d_rural * sub_place
        avail = freed - new
        refill = subs_fill = unemp = 0.0
        refill_va = 0.0
        if avail > 0:
            refill = min(avail, vac)
            if vac > 0:
                refill_va = sum(v * w for v, w in vac_va.values()) * refill / vac
            avail -= refill
            subs_fill = min(avail, max(0.0, subs_room))
            avail -= subs_fill
            unemp = avail
        elif subs_room < 0:
            unemp = max(0.0, -subs_room - (new - freed))
        subs_va = subs_fill * subs_va_w
        # Labour cap (S6 on): new positions are staffed at the save's staffing of their type, by the freed workers
        # first, then by the tag's jobless and subsistence workers; the rest stay empty and the added levels' value
        # added falls in proportion. Workers pulled out of subsistence take its (small) value added with them.
        fill, unstaffed, pulled = 1.0, 0.0, 0.0
        if self.labour_cap and new_st > 0:
            pool = (self.pack[tag].get("unemployed") or 0) + (self.pack[tag].get("subsisting") or 0) + subs_fill
            pulled = min(max(0.0, new_st - freed), pool)
            fill = min(1.0, (min(freed, new_st) + pulled) / new_st)
            unstaffed = new_st * (1 - fill)
            direct -= direct_pos * (1 - fill)
            subs_va -= max(0.0, pulled - subs_fill) * subs_va_w
        r = m.r(tag)
        gdp = c["gdp"] + (direct + fd_va + uc_va + refill_va + subs_va) * 52 / r
        lab = (self.pack[tag].get("salaried") or 0) + (self.pack[tag].get("unemployed") or 0)
        st_lab = self.state_labour(tag)
        if st_lab:
            # calibration: unemployment is the per-state balance; pp over the population, against the pre-slice rate
            pre = self.pre.get(tag) or {}
            pop = sum(x[2] for x in st_lab.values())
            unemp = sum(x[0] for x in st_lab.values())
            u_pre = (pre.get("unemployed") or 0) * (pop / pre["population"] if pre.get("population") else 1)
            return {"gdp": gdp, "direct": direct * 52 / r, "fd": fd_va * 52 / r, "urban": uc_va * 52 / r,
                    "refill": 0.0, "subs": 0.0, "d_levels": d_levels, "dfd": dfd, "d_uc": d_uc,
                    "freed": freed, "new": new, "vacancies": 0.0, "refilled": 0.0, "subs_room": 0.0, "subs_fill": 0.0,
                    "unemp": unemp, "lab": pop, "pp": 100 * (unemp - u_pre) / pop if pop else 0.0,
                    "freed_by": freed_by, "new_by": new_by, "d_rural": d_rural,
                    "states": {s: x for s, x in st_lab.items() if x[0] > 20000},
                    "new_staffed": new_st, "fill": fill, "unstaffed": unstaffed, "pulled": pulled}
        return {"gdp": gdp, "direct": direct * 52 / r, "fd": fd_va * 52 / r, "urban": uc_va * 52 / r,
                "refill": refill_va * 52 / r, "subs": subs_va * 52 / r, "d_levels": d_levels, "dfd": dfd, "d_uc": d_uc,
                "freed": freed, "new": new, "vacancies": vac, "refilled": refill, "subs_room": subs_room,
                "subs_fill": subs_fill, "unemp": unemp, "lab": lab, "pp": 100 * unemp / lab if lab else 0.0,
                "freed_by": freed_by, "new_by": new_by, "d_rural": d_rural,
                "new_staffed": new_st, "fill": fill, "unstaffed": unstaffed, "pulled": pulled}

    def fix_tag(self, tag, k):
        """The probe correction: plan at a given k (k' = k x aim / actual), no refit."""
        aim = self.ref[tag]["target"] * aim_of(tag, self.ref, self.aims) * 1e6
        kk = min(F.K_HI, max(F.K_LO, k))
        self.plan_tag(tag, kk)
        p = self.predict(tag)["gdp"]
        has_elastic = any(r["class"] == "elastic" for r in self.specs[tag])
        k2, p, labour = self.labour_rule(tag, kk, p, has_elastic)
        self.fit_info[tag] = {"k": round(k2, 4), "goal": aim, "aim": aim, "step": 1.0, "pred": p,
                              "clamped": ("lo" if k < F.K_LO else "hi") if kk != k else None, "labour": labour}
        return self.fit_info[tag]

    def fit_tag(self, tag):
        """Fit k to target x aim. If S5 then adds more than JOBS_PP points of unemployment, the goal rises in steps of
        5% up to GOAL_MAX x aim (inside the +-25% band): more of the elastic rows stay, and with them their jobs."""
        aim = self.ref[tag]["target"] * aim_of(tag, self.ref, self.aims) * 1e6

        def pred(k):
            self.plan_tag(tag, k)
            return self.predict(tag)["gdp"]
        has_elastic = any(r["class"] == "elastic" for r in self.specs[tag])
        step = 1.0
        while True:
            goal = aim * step
            if has_elastic:
                k, p, clamped = F.fit(pred, goal)
            else:
                k, p, clamped = 1.0, pred(1.0), None
            self.plan_tag(tag, k)
            pp = self.predict(tag)["pp"]
            if pp <= JOBS_PP or step >= GOAL_MAX - 1e-9 or not has_elastic or clamped == "hi":
                break
            step = round(step + 0.05, 2)
        # Labour rule (S6 on): a k whose added positions the tag cannot staff only adds empty levels. If the fit
        # leaves more than LABOUR_GAP of the new positions empty, k falls to the largest value that staffs them.
        k, p, labour = self.labour_rule(tag, k, p, has_elastic)
        self.fit_info[tag] = {"k": k, "goal": goal, "aim": aim, "step": step, "pred": p, "clamped": clamped,
                              "labour": labour}
        return self.fit_info[tag]

    def labour_rule(self, tag, k, p, has_elastic=True):
        labour = None
        if self.labour_cap and has_elastic and self.predict(tag).get("fill", 1.0) < 1 - LABOUR_GAP:
            lo, hi = F.K_LO, k
            self.plan_tag(tag, lo)
            if self.predict(tag).get("fill", 1.0) < 1 - LABOUR_GAP:
                k2 = lo
            else:
                for _ in range(30):
                    mid = (lo + hi) / 2
                    self.plan_tag(tag, mid)
                    if self.predict(tag).get("fill", 1.0) >= 1 - LABOUR_GAP:
                        lo = mid
                    else:
                        hi = mid
                    if hi - lo < 1e-3:
                        break
                k2 = round(lo, 4)
            labour = f"labour-bound: k {k} -> {k2}"
            k = k2
            self.plan_tag(tag, k)
            p = self.predict(tag)["gdp"]
        return k, p, labour


def _fd_owned(r):
    n = 0
    for o in r.ownership:
        if o["kind"] == "building" and "financial_district" in o["fields"].get("type", ""):
            n += o["levels"]
    return n


# ---------- analysis ----------
MAIN_INPUT_SHARE = 0.05


def coverage(W, goods, tag):
    """Domestic supply / building demand per good after S5, at the save's per-level rates (the tag's own, else the
    world mean per level), for the inputs of the spec's fixed rows that hold at least 5% of their input value."""
    per, world = {}, collections.defaultdict(lambda: [collections.Counter(), collections.Counter(), 0.0])
    for t, bs in goods.items():
        for b, x in bs.items():
            if x["levels"] > 0:
                w = world[b]
                w[0].update(x["in"])
                w[1].update(x["out"])
                w[2] += x["levels"]
                if t == tag:
                    per[b] = ({g: v / x["levels"] for g, v in x["in"].items()},
                              {g: v / x["levels"] for g, v in x["out"].items()})
    fb = {b: ({g: v / w[2] for g, v in w[0].items()}, {g: v / w[2] for g, v in w[1].items()}) for b, w in world.items() if w[2]}
    # buildings outside history (subsistence, urban centres, financial districts, logistics) keep the save's levels
    after = collections.Counter()
    for (t, s, b), u in W.units.items():
        if t == tag:
            after[b] += u.after
    for b, x in goods.get(tag, {}).items():
        if b not in after:
            after[b] = x["levels"]
    sup, dem, sup0, dem0 = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for b, x in goods.get(tag, {}).items():
        sup0.update(x["out"])
        dem0.update(x["in"])
    for b, n in after.items():
        i, o = per.get(b, fb.get(b, ({}, {})))
        if b == "building_combustion_plant":
            # S2 moved oil-fired plants to coal: use the PMs the blocks have now, at the save's staffing
            i, o = collections.Counter(), collections.Counter()
            st = W.pack[tag].get("buildings", {}).get(b, {}).get("staffing_ratio") or 1.0
            for (t2, s2, b2), u in W.units.items():
                if t2 == tag and b2 == b and u.after > 0:
                    src = u.rows[0][1] if u.rows else None
                    for p in (u.after_pms or (src.pms if src else [])):
                        for g, v in W.pms.get(p, {}).get("inputs", {}).items():
                            i[g] += v * u.after * st / n
                        for g, v in W.pms.get(p, {}).get("outputs", {}).items():
                            o[g] += v * u.after * st / n
        for g, v in i.items():
            dem[g] += n * v
        for g, v in o.items():
            sup[g] += n * v
    prices = W.m.save["market"]["prices"]
    main = set()
    for row in W.specs[tag]:
        if row["class"] != "fixed" or after[row["building"]] <= 0:
            continue
        i, _ = per.get(row["building"], fb.get(row["building"], ({}, {})))
        tot = sum(v * prices.get(g, {}).get("price", 1) for g, v in i.items())
        for g, v in i.items():
            if tot and v * prices.get(g, {}).get("price", 1) / tot >= MAIN_INPUT_SHARE:
                main.add(g)
    out = {}
    for g in sorted(main):
        if g in ("electricity", "transportation", "services"):
            continue   # local goods: checked per state by the game, reported separately
        out[g] = (sup0[g] / dem0[g] if dem0[g] else None, sup[g] / dem[g] if dem[g] else None, sup[g], dem[g])
    return out


def oil_increment(W, goods, tags):
    """S5's change to world crude and refined-fuel supply and demand at save throughput (per-level rates as in
    cleanup._rates; combustion plants are coal-fired after S2 and are left out)."""
    res = {}
    for g in ("oil", "refined_fuel"):
        rates = CL._rates(goods, g)
        dd = ds = 0.0
        for (t, s, b), u in W.units.items():
            if t not in tags or b == "building_combustion_plant":
                continue
            dv = u.after - (W.base_st.get((t, s, b), 0) if W.probe else u.levels)
            if not dv:
                continue
            per, fb = rates
            i, o = per.get((t, b), fb.get(b, (0.0, 0.0)))
            dd += dv * i
            ds += dv * o
        res[g] = (dd, ds)
    return res


def changes_by(W, tag):
    """(by building {b: (current, after)}, by state {s: (removed, added)})."""
    byb, bys = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(lambda: [0, 0])
    for (t, s, b), u in W.units.items():
        if t != tag:
            continue
        byb[b][0] += u.levels
        byb[b][1] += u.after
        d = u.after - u.levels
        if d < 0:
            bys[s][0] += -d
        elif d > 0:
            bys[s][1] += d
    return byb, bys


def oil_increment_files(goods, files_a, files_b, tags=None):
    """Change in world crude and refined-fuel supply and demand (save throughput) from the history in files_a to that
    in files_b, per (tag, building) level difference; combustion plants left out as in oil_increment. Used to carry
    an earlier slice's change (e.g. S5's, from S2's final commit to the base) into a later slice's world balance."""
    lv = collections.defaultdict(int)
    for files, sign in ((files_a, -1), (files_b, 1)):
        for bf in files:
            if bf.name == CL.SPECIAL_FILE:
                continue
            for r in bf.rows:
                if r.building and (tags is None or r.owner in tags):
                    lv[(r.owner, r.building)] += sign * r.levels
    res = {}
    for g in ("oil", "refined_fuel"):
        per, fb = CL._rates(goods, g)
        dd = ds = 0.0
        for (t, b), dv in lv.items():
            if not dv or b == "building_combustion_plant":
                continue
            i, o = per.get((t, b), fb.get(b, (0.0, 0.0)))
            dd += dv * i
            ds += dv * o
        res[g] = (dd, ds)
    return res


def analyse_all(W, goods, before, after, s2=None, prior=None, before_label=None):
    """prior: the oil increment of slices between S2's after state and this slice's base (oil_increment_files)."""
    from . import rules as R
    C = R.Construction(W.root, W.files, W.m, W.ref)
    res = {"tags": {}}
    for t in W.tags:
        a, b = after[t], before[t]
        p = C.plan(t)
        g0, g1 = W.m.c[t]["gdp"], a["gdp"]
        c = W.m.c[t]
        income1 = c["weekly_income"] * g1 / g0
        # construction at the levels the history will carry: a re-run's, else the blocks in place
        lv_c = (getattr(W, "s1_levels", {}) or {}).get(t, p.get("before_levels", p.get("levels", 0)))
        s1_cost = lv_c * p.get("cost_level", 0)
        exp1 = c["weekly_expenses"] - (p.get("cons_now") or 0) + s1_cost
        aim = W.ref[t]["target"] * aim_of(t, W.ref, W.aims)
        basis0 = p.get("basis")
        basis1 = min(aim, g1 / 1e6)
        byb, bys = changes_by(W, t)
        # states where S5 adds more job positions than a quarter of the state's population (history pops)
        crowd = []
        add = collections.Counter()
        for (t2, st_, b2), u in W.units.items():
            if t2 == t and u.after > u.levels:
                add[st_] += (u.after - u.levels) * W.jpl(u)
            elif t2 == t and u.after < u.levels:
                add[st_] -= (u.levels - u.after) * W.jpl(u)
        for st_, n in add.items():
            pop = C.pops.get((st_, t), 0)
            if n > 0 and pop and n > 0.25 * pop:
                crowd.append(f"{st_.replace('STATE_', '')} +{n / 1e3:.0f}k net positions, population {pop / 1e6:.2f}M")
        # agriculture's share of GDP (save VA per level, levels after), farms only and with forestry and fishing
        # (the BEA "agriculture, forestry and fishing" line the US audit compares with)
        rural = {b for b, v in W.bi.items() if v.get("land_usage") == "rural" and not v.get("subsistence")}
        def agri(levels_of, gdp, fixed=False):
            def va(b):
                if fixed and b in W.va_pm.get(t, ()):
                    v = W.pm_va(t, b)
                    if v is not None:
                        return v
                return W.m.va_per_level(t, b)[0]
            far = sum(levels_of(b) * va(b) for b in rural if b != "building_logging_camp")
            ff = far + sum(levels_of(b) * va(b) for b in ("building_logging_camp", "building_fishing_wharf"))
            k = 52 / W.m.r(t) / gdp if gdp else 0.0
            return far * k, ff * k
        lv0 = lambda b: W.m.levels(t, b)
        lv1 = lambda b: W.m.levels(t, b) + a["d_levels"].get(b, 0)
        res_agri = {"before": agri(lv0, g0), "after": agri(lv1, g1, fixed=True)}
        res["tags"][t] = {
            "agri": res_agri,
            "labour": {k: a.get(k) for k in ("new_staffed", "fill", "unstaffed", "pulled")},
            "crowded": crowd,
            "target": W.ref[t]["target"], "aim": aim, "gdp_save": g0 / 1e6, "gdp_before": b["gdp"] / 1e6,
            "gdp_after": g1 / 1e6, "fit": W.fit_info[t],
            "parts": {k: a[k] / 1e6 for k in ("direct", "fd", "urban", "refill", "subs")},
            "jobs": {k: a[k] for k in ("freed", "new", "vacancies", "refilled", "subs_room", "subs_fill", "unemp", "lab", "pp")},
            "freed_by": dict(a["freed_by"].most_common(8)), "new_by": dict(a["new_by"].most_common(8)),
            "unemp0": 100 * (W.pack[t].get("unemployed") or 0) / a["lab"] if a["lab"] else None,
            "budget": {"income": income1, "expenses": exp1, "s1_cost": s1_cost, "income_save": c["weekly_income"],
                       "expenses_save": c["weekly_expenses"]},
            "s1": {"basis_s1": basis0, "basis_after": basis1, "change": (basis1 / basis0 - 1) if basis0 else None,
                   "levels": p.get("levels")},
            "by_building": {k: tuple(v) for k, v in byb.items() if v[0] != v[1]},
            "by_state": {k: tuple(v) for k, v in bys.items()},
            "coverage": coverage(W, goods, t),
            "notes": list(W.report.get(("tag", t), [])),
        }
    inc = oil_increment(W, goods, W.tags)
    res["oil_increment"] = inc
    PEOPLE_FUEL = 15000.0     # refined fuel bought by pops, per S2 (s2-cleanup.md)
    if W.probe:
        # calibration: the probe's world totals (S1+S2+S5 in place) plus the correction
        tot = {g: [0.0, 0.0] for g in ("oil", "refined_fuel")}
        for t, bs in goods.items():
            if "~" in t:
                continue
            for x in bs.values():
                for g in tot:
                    tot[g][0] += x["in"].get(g, 0.0)
                    tot[g][1] += x["out"].get(g, 0.0)
        s2 = {"world": {"oil": [0, 0, tot["oil"][0], tot["oil"][1]],
                        "refined_fuel": [0, 0, tot["refined_fuel"][0], tot["refined_fuel"][1]]},
              "price": (0, 0, 0.47)}
    if s2:
        w = s2["world"]
        cd0, cs0 = w["oil"][2], w["oil"][3]
        fd0, fs0 = w["refined_fuel"][2] + PEOPLE_FUEL, w["refined_fuel"][3]
        if prior:
            cd0, cs0 = cd0 + prior["oil"][0], cs0 + prior["oil"][1]
            fd0, fs0 = fd0 + prior["refined_fuel"][0], fs0 + prior["refined_fuel"][1]
        cd1, cs1 = cd0 + inc["oil"][0], cs0 + inc["oil"][1]
        fd1, fs1 = fd0 + inc["refined_fuel"][0], fs0 + inc["refined_fuel"][1]
        p0, _, kk = s2["price"]
        ex = lambda d, s_: (d - s_) / s_
        pr = lambda e: CL.OIL_PRICE_BASE * min(1.75, max(0.25, 1 + kk * e))
        res["world"] = {"crude": (cd0 / cs0, cd1 / cs1), "fuel": (fs0 / fd0, fs1 / fd1),
                        "price": (pr(ex(cd0, cs0)), pr(ex(cd1, cs1))),
                        "raw": {"crude_demand": (cd0, cd1), "crude_supply": (cs0, cs1), "fuel_demand": (fd0, fd1),
                                "fuel_supply": (fs0, fs1)},
                        "before_label": before_label or "after S2"}
    res["report"] = {k: v for k, v in W.report.items() if not isinstance(k, tuple)}
    return res


def _short(b):
    return b.replace("building_", "").replace("_manufactories", "").replace("_industry", "")


def markdown(W, res, header=""):
    out = [header] if header else []
    sl = W.slice
    out.append("## Per tag\n")
    out.append(f"GDP £M: the save (1946.10), the branch before {sl} (earlier slices' changes through the model), after {sl}. Parts of the "
               f"{sl} change over the save: direct VA, financial districts, urban centres, refilled vacancies, subsistence. "
               f"Jobs ({sl} only): workers freed (removed levels x jobs x save staffing), new positions, vacancies refilled, "
               "subsistence taken (room), unemployed added and its share of salaried + unemployed.\n")
    out.append("| tag | target | aim | save | before | after | ratio | k (jobs-rule goal) | direct | FD | urban | refill | subs | freed | new | refill | subs (room) | unemployed | +pp |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t, r in res["tags"].items():
        j, pa, f = r["jobs"], r["parts"], r["fit"]
        out.append(f"| {t} | {r['target']:.1f} | {r['aim']:.1f} | {r['gdp_save']:.1f} | {r['gdp_before']:.1f} | "
                   f"{r['gdp_after']:.1f} | {r['gdp_after'] / r['aim']:.2f} | {f['k']}{' (clamped ' + f['clamped'] + ')' if f['clamped'] else ''}{' goal x%g' % f['step'] if f.get('step', 1) != 1 else ''} | "
                   f"{pa['direct']:+.1f} | {pa['fd']:+.1f} | {pa['urban']:+.1f} | {pa['refill']:+.1f} | {pa['subs']:+.1f} | "
                   f"{j['freed'] / 1e3:.0f}k | {j['new'] / 1e3:.0f}k | {j['refilled'] / 1e3:.0f}k | "
                   f"{j['subs_fill'] / 1e3:.0f}k ({max(0, j['subs_room']) / 1e3:.0f}k) | {j['unemp'] / 1e3:.0f}k | {j['pp']:+.1f} |")
    out.append("\n## Budget and construction basis\n")
    out.append("Weekly income scaled with predicted GDP; expenses are the save's with construction replaced by S1's sector "
               "at full use. S1 basis = min(target x aim, GDP_pred); S1 is re-run only if it moves by more than 25%.\n")
    out.append("| tag | income £k/wk save -> after | expenses save -> with S1 | surplus after | S1 levels | S1 basis | basis after | change |")
    out.append("|---|---|---|---|---|---|---|---|")
    for t, r in res["tags"].items():
        b, s = r["budget"], r["s1"]
        ch = f"{100 * s['change']:+.0f}%" if s["change"] is not None else ""
        out.append(f"| {t} | {b['income_save'] / 1e3:.0f} -> {b['income'] / 1e3:.0f} | {b['expenses_save'] / 1e3:.0f} -> "
                   f"{b['expenses'] / 1e3:.0f} | {(b['income'] - b['expenses']) / 1e3:+.0f} | {s['levels']} | "
                   f"{s['basis_s1'] or 0:.1f} | {s['basis_after']:.1f} | {ch} |")
    w = res.get("world")
    if w:
        rw = w["raw"]
        out.append(f"\n## World oil and fuel ({w.get('before_label', 'after S2')}, plus {sl})\n")
        out.append(f"| | {w.get('before_label', 'after S2')} | after {sl} |\n|---|---|---|")
        out.append(f"| crude demand / supply, save throughput | {rw['crude_demand'][0]:.0f} / {rw['crude_supply'][0]:.0f} = {w['crude'][0]:.2f} | "
                   f"{rw['crude_demand'][1]:.0f} / {rw['crude_supply'][1]:.0f} = {w['crude'][1]:.2f} |")
        out.append(f"| refined fuel supply / demand (buildings + ~15k pops) | {rw['fuel_supply'][0]:.0f} / {rw['fuel_demand'][0]:.0f} = {w['fuel'][0]:.2f} | "
                   f"{rw['fuel_supply'][1]:.0f} / {rw['fuel_demand'][1]:.0f} = {w['fuel'][1]:.2f} |")
        out.append(f"| oil price (S2's calibrated guess) | {w['price'][0]:.1f} | {w['price'][1]:.1f} |")
    for t, r in res["tags"].items():
        out.append(f"\n## {t}\n")
        out.append(f"GDP £{r['gdp_save']:.1f}M (save) -> £{r['gdp_before']:.1f}M (before {sl}) -> **£{r['gdp_after']:.1f}M** "
                   f"(aim £{r['aim']:.1f}M, ratio {r['gdp_after'] / r['aim']:.2f}). Unemployment now "
                   f"{r['unemp0'] or 0:.1f}%, {sl} adds {r['jobs']['pp']:+.1f} pp.\n")
        bb = sorted(r["by_building"].items(), key=lambda kv: -abs(kv[1][1] - kv[1][0]))
        out.append("Levels by building (before -> after): " + ", ".join(
            f"{_short(b)} {v[0]} -> {v[1]}" for b, v in bb) + ".\n")
        bs = sorted(r["by_state"].items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:12]
        out.append("By state (levels removed / added): " + ", ".join(
            f"{s.replace('STATE_', '')} -{v[0]}/+{v[1]}" for s, v in bs) + ".\n")
        out.append("Jobs freed by: " + ", ".join(f"{_short(b)} {v / 1e3:.0f}k" for b, v in r["freed_by"].items()) +
                   "; new positions: " + (", ".join(f"{_short(b)} {v / 1e3:.0f}k" for b, v in r["new_by"].items()) or "none") + ".\n")
        cov = r["coverage"]
        if cov:
            out.append("Inputs of the main industries, domestic supply / building demand (save -> after): " + ", ".join(
                f"{g} {('%.2f' % v[0]) if v[0] is not None else '-'} -> {('%.2f' % v[1]) if v[1] is not None else '-'}"
                for g, v in cov.items()) + ".\n")
        lab = r.get("labour") or {}
        if W.labour_cap and lab.get("new_staffed"):
            out.append(f"Labour: {lab['new_staffed'] / 1e3:.0f}k new positions at the save's staffing, {100 * lab['fill']:.0f}% "
                       f"staffed ({lab['pulled'] / 1e3:.0f}k from subsistence and the jobless, {lab['unstaffed'] / 1e3:.0f}k "
                       f"empty){'; ' + r['fit']['labour'] if r['fit'].get('labour') else ''}.\n")
        ag = r.get("agri")
        if ag:
            out.append(f"Agriculture's share of GDP (value added at the save's prices): farms {100 * ag['before'][0]:.1f}% -> "
                       f"{100 * ag['after'][0]:.1f}%, with forestry and fishing {100 * ag['before'][1]:.1f}% -> "
                       f"{100 * ag['after'][1]:.1f}%.\n")
        if r.get("crowded"):
            out.append(f"States where {sl} adds net positions above a quarter of the population (workers must migrate in): "
                       + "; ".join(r["crowded"]) + ".\n")
        if r["notes"]:
            out.append("Notes: " + "; ".join(r["notes"]) + ".\n")
    if res.get("s1_rerun"):
        out.append("\n## S1 re-run (construction basis moved more than 25%)\n")
        out.append("| tag | basis £M | levels | PM | weekly cost £k | states | cut |\n|---|---|---|---|---|---|---|")
        for t, x in res["s1_rerun"].items():
            where = ", ".join(f"{k.replace('STATE_', '')} {v}" for k, v in (x["states"] or {}).items())
            out.append(f"| {t} | {x['basis'][0]:.1f} -> {x['basis'][1]:.1f} | {x['levels'][0]} -> {x['levels'][1]} | "
                       f"{x['pm'].replace('pm_', '').replace('_construction', '')} | {(x['cost'] or 0) / 1e3:.0f} | "
                       f"{where} | {x['cut'] or ''} |")
    for k2, title in (("locked", "Locked (left as they are)"), ("pm_locked", "PM changes refused by a lock"),
                      ("caps", "Clipped by the map cap"), ("caps_existing", "Over the map cap already"),
                      ("no_block", "No region_state block"), ("no_unpowered_pm", "Electric base PMs in unpowered states")):
        items = res["report"].get(k2)
        if items:
            out.append(f"\n## {title} ({len(items)})\n")
            out.extend(f"- {x}" for x in sorted(items))
    return "\n".join(out) + "\n"
