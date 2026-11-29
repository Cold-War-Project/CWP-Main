"""Slice S9: Latin America and the Middle East / North Africa (judge plan 2.1, 2.3 row S9).

Tags: BRZ ARG CHL CLM PEU VNZ CUB GUA HAI DCR URU HON PRG ELS ECU NIC PNM BOL COS (Latin America; MEX is S6) and
EGY SYR IRQ PER NEJ ADE YEM KUW ABU OMA BHN QAT LEB PAL EOT KUR TUN MOR LBY FEZ SDN ERI DJI.

The machinery is S5's (`war_damaged.py`): one spec per tag in `specs/<TAG>.tsv` (fixed / elastic / strip rows),
`fit.py` solves one k per tag on the elastic rows so that the prediction equals target x aim, the jobs rule lifts
the goal in 5% steps up to 1.2 x aim when cuts free more workers than the economy re-employs. Aims (Jack, 26 Nov):
Maddison / 0.92, 0.75 under 1,000 GK$ per head; VNZ at Maddison (0.6 accepted).

What S9 adds to the S5 machinery:

- **Targets after the Libya split.** reference.tsv assumed FEZ = Tripolitania + Fezzan (70% of Libya) and LBY =
  Cyrenaica. Since the decolonization thread's split (LBY holds Tripolitania and Cyrenaica, FEZ only the Fezzan,
  ~50k people), the Libyan total (0.74B GK$) is re-divided: FEZ ~0.03B, LBY the rest (`TARGET_OVERRIDE`).
- **VA for types new or nearly new to a tag.** The S0 fallback is the world median x the tag's price index. In
  the small S9 economies that index rests on a handful of 1-level blocks and reads nonsense (PRG 0.03, NEJ -0.09,
  OMA -0.28, LBY -0.27), and the tag's own VA from one or two unstaffed blocks is no better. S9 uses the tag's own
  VA only where the save holds at least `OWN_MIN_LEVELS` levels of the building at `OWN_MIN_STAFF` staffing or more
  with positive VA; otherwise the world median x the price index clamped to `PI_CLAMP`.
- **Labour pool.** Growth slices draw workers from subsistence. The report gives net new positions against the
  pool (the pack's subsisting + unemployed workers) and flags a tag above `POOL_SHARE`.
- **S1 re-run.** Where the construction basis min(target x aim, GDP_pred) moves by more than 25%, the S1 rule is
  re-run for that tag on the predicted GDP (judge plan 2.2) and its blocks are rewritten with the S1 comment.
- **Oil.** The world balance is S2's after state (`--s2-base`) plus what landed after S2 (S5, the Libya re-apply:
  the level change from `--s2-head` to the working tree) plus S9's change.

Overrides of the blame rule for S9 live in `overrides_s9.tsv` (this slice's own file), added to `overrides.tsv`.
"""
from __future__ import annotations

import collections
import copy
import os

from . import cleanup as CL
from . import locks as L
from . import rules as R
from . import war_damaged as W

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = "S9"
LATAM = "BRZ ARG CHL CLM PEU VNZ CUB GUA HAI DCR URU HON PRG ELS ECU NIC PNM BOL COS".split()
MENA = "EGY SYR IRQ PER NEJ ADE YEM KUW ABU OMA BHN QAT LEB PAL EOT KUR TUN MOR LBY FEZ SDN ERI DJI".split()
TAGS = LATAM + MENA
# Libya after the split (fix/libya-split): Maddison Libya 0.74B GK$ (reference.tsv FEZ 0.52 + LBY 0.22); the Fezzan
# ~50k people at ~600 GK$ a head = 0.03B. Target = GK$ / 0.92.
TARGET_OVERRIDE = {"FEZ": (0.03 / 0.92, "Fezzan only (~50k people) after the Libya split"),
                   "LBY": (0.71 / 0.92, "Tripolitania and Cyrenaica after the Libya split")}
REBASE = {"FEZ": "LBY"}
OWN_MIN_LEVELS = 3
OWN_MIN_STAFF = 0.5
PI_CLAMP = (0.5, 1.5)
POOL_SHARE = 0.5          # net new positions above half the subsisting + unemployed workers: flagged
POOL_MAX = 0.7            # ... and the fit never takes more than 70% of that pool (labour-bound tags stop there)
S1_RERUN = 0.25
BAND = {"low": (0.5, 1.0), "mid": (0.75, 1.25)}   # brief: industrial/middle +-25% of target, low income 50-100%


def reference(path):
    ref = copy.deepcopy(R.reference(path))
    for t, (v, why) in TARGET_OVERRIDE.items():
        ref[t]["target"] = v
        ref[t]["target_note"] = why
    return ref


def band_of(tag, ref):
    lo, hi = BAND["low" if ref[tag]["gdppc"] < W.LOW_GDPPC else "mid"]
    if tag == "VNZ":
        lo = 0.6          # Jack: VNZ aims at Maddison, 0.6 accepted
    return lo, hi


def load_overrides_s9(path=os.path.join(HERE, "overrides_s9.tsv")):
    if not os.path.exists(path):
        return []
    return [dict(zip(("building", "commit", "slice", "reason"), r)) for r in L._read_tsv(os.path.basename(path), 4)]


class S9Model:
    """model.Model with S9's VA rule for types new or nearly new to a tag (see the module docstring)."""

    def __init__(self, m, pack_dir):
        self._m, self._pack_dir, self._staff = m, pack_dir, {}

    def __getattr__(self, k):
        return getattr(self._m, k)

    def staffing(self, t, b):
        if t not in self._staff:
            import json
            p = os.path.join(self._pack_dir, f"{t}.json")
            self._staff[t] = json.load(open(p)).get("buildings", {}) if os.path.exists(p) else {}
        return self._staff[t].get(b, {}).get("staffing_ratio")

    def va_per_level(self, t, b):
        m = self._m
        x = m.c[t]["buildings"].get(b)
        own = m.va.get(t, {}).get(b)
        st = self.staffing(t, b)
        if own is not None and own > 0 and x and x["levels"] >= OWN_MIN_LEVELS and (st is None or st >= OWN_MIN_STAFF):
            return own, "own"
        if b in m.median:
            pi = min(PI_CLAMP[1], max(PI_CLAMP[0], m.price_index(t)))
            return m.median[b] * pi, "median"
        if own is not None:
            return own, "own"
        return 0.0, "none"

    def predict(self, t, deltas):
        g = self._m.c[t]["gdp"]
        add = sum(d * self.va_per_level(t, b)[0] for b, d in deltas.items())
        return g + add * 52 / self._m.r(t)


class _AggUnit(CL.Unit):
    """One building's total over a tag's states (for netting jobs per building in the prediction)."""
    _lv = 0

    @property
    def levels(self):
        return self._lv


class LatamMena(W.WarDamaged):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.slice = SLICE
        self.overrides = self.overrides + load_overrides_s9()

    def new_pms(self, u):
        """The country's own PM set for the building (S2/S5 rule); a type new to the tag takes, per group, the first
        PM in the group's order that the tag has the technology for (the basic method: no tractors, trucks or
        electric plant for an isolated poor economy), so a new block never gets an empty PM list. S2's legality
        pass then runs on it."""
        pms = super().new_pms(u)
        if pms:
            return pms
        t, b = u.key[0], u.key[2]
        have = self.techs.get(t, set())
        out = []
        for g in self.blds.get(b, []):
            for p in self.groups.get(g, []):
                if all(x in have for x in self.pms.get(p, {}).get("techs", [])):
                    out.append(p)
                    break
        return out

    def _s5_predict_netted(self, tag):
        """S5's prediction (war_damaged.WarDamaged.predict) with one change: jobs are netted per building over the
        tag's states, so that a relocation (levels moved between states at the same total) frees and adds no
        workers. S5 counted a moved level as freed (x the save's staffing) in one state and as new positions (fully
        staffed) in the other, which in a labour-short economy (ARG staffs ~43% of its manufacturing) let the
        relocations absorb the workers that cuts free. Everything else is S5's code path."""
        saved = {}
        agg = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])     # building: [levels, after, jobs x max, max]
        for (t, s_, b), u in self.units.items():
            if t != tag:
                continue
            j = self.jpl(u)
            a = agg[b]
            a[0] += u.levels
            a[1] += u.after
            a[2] += j * max(u.after, u.levels)
            a[3] += max(u.after, u.levels)
        # stand-in units: one per building at the tag's total, so S5's loop nets the jobs per building
        real = self.units
        fake = {}
        for (t, s_, b), u in real.items():
            if t != tag:
                fake[(t, s_, b)] = u
        for b, (lv, af, jx, mx) in agg.items():
            fu = _AggUnit((tag, "*", b))
            fu.target = af
            fu._lv = lv
            fu._jpl = jx / mx if mx else 0.0
            fake[(tag, "*", b)] = fu
        self.units = fake
        # S5's correction counts jobs against the history the save ran on (base_st, per state); the stand-in units
        # sit in state "*", so give them the levels S9 nets against (the base's, as S9 was generated)
        base_st = self.base_st
        self.base_st = collections.Counter(base_st)
        for b, (lv, af, jx, mx) in agg.items():
            self.base_st[(tag, "*", b)] = lv
        try:
            return W.WarDamaged.predict(self, tag)
        finally:
            self.units = real
            self.base_st = base_st

    def jpl(self, u):
        if getattr(u, "_jpl", None) is not None:
            return u._jpl
        return super().jpl(u)

    def fd_after(self, u):
        if getattr(u, "_jpl", None) is not None:
            return sum(self.fd_after(x) for (t, s_, b), x in self._real_units().items() if t == u.key[0] and b == u.key[2])
        return super().fd_after(u)

    def _real_units(self):
        return self._units_real if getattr(self, "_units_real", None) is not None else self.units

    def _predict(self, tag):
        """S5's prediction (jobs netted per building) with S9's VA rule for added levels; removed levels are valued
        at the tag's own measured VA where the save has one (what they really produced), else the S9 rule."""
        self._units_real = self.units
        try:
            p = self._s5_predict_netted(tag)
        finally:
            self._units_real = None
        raw = self.m._m
        corr = 0.0
        for b, dv in p["d_levels"].items():
            if dv < 0 and b in raw.va.get(tag, {}):
                corr += dv * (raw.va[tag][b] - self.m.va_per_level(tag, b)[0])
        if corr:
            r = raw.r(tag)
            p["gdp"] += corr * 52 / r
            p["direct"] += corr * 52 / r
        return p

    def predict(self, tag):
        if tag in REBASE or tag in REBASE.values():
            p = self._predict_rebased(tag)
        else:
            p = self._predict(tag)
        pk = self.pack[tag]
        pool = (pk.get("subsisting") or 0) + (pk.get("unemployed") or 0)
        p["pool"] = pool
        p["net_new"] = p["new"] - p["freed"]
        p["pool_share"] = p["net_new"] / pool if pool else None
        return p


    def fit_tag(self, tag):
        """S5's fit (goal = target x aim, jobs rule), then the labour bound: if the net new positions exceed
        POOL_MAX of the subsisting + unemployed workers, k falls (bisection) until they fit; the tag is reported as
        labour-bound. A k at the lower clamp that still does not fit is reported too."""
        fi = super().fit_tag(tag)
        if not any(r["class"] == "elastic" for r in self.specs[tag]):
            return fi

        def share(k):
            self.plan_tag(tag, k)
            p = self.predict(tag)
            return p["pool_share"] if p["pool_share"] is not None else 0.0
        k = fi["k"]
        if share(k) <= POOL_MAX:
            self.plan_tag(tag, k)
            return fi
        lo, hi = W.F.K_LO, k
        if share(lo) > POOL_MAX:
            k2, why = lo, "lo"
        else:
            for _ in range(30):
                mid = (lo + hi) / 2
                if share(mid) <= POOL_MAX:
                    lo = mid
                else:
                    hi = mid
                if hi - lo < 1e-3:
                    break
            k2, why = round(lo, 4), None
        self.plan_tag(tag, k2)
        fi.update(k=k2, pred=self.predict(tag)["gdp"], labour=f"labour-bound (k {k} -> {k2})",
                  clamped=fi["clamped"] if why is None else "lo")
        return fi


    def bottom_up(self, tag):
        """GDP from the tag's own blocks: levels x VA per level (S9 rule) x 52 / r. For a tag whose save GDP no
        longer describes its land (FEZ after the Libya split)."""
        tot = 0.0
        for (t, s_, b), u in self.units.items():
            if t == tag and u.after > 0:
                tot += u.after * self.m.va_per_level(tag, b)[0]
        return tot * 52 / self.m._m.r(tag)

    def _predict_rebased(self, tag):
        """REBASE = {small: big}: the small tag's land changed hands since the save (FEZ's Tripolitania went to LBY).
        The pair's joint prediction is kept (moved levels leave the small tag at its VA and join the big one at
        the big one's); the small tag is valued bottom-up and the big one gets the rest."""
        small = tag if tag in REBASE else next(k for k, v in REBASE.items() if v == tag)
        big = REBASE[small]
        ps, pb = self._predict(small), self._predict(big)
        bu = self.bottom_up(small)
        if tag == small:
            ps = dict(ps)
            ps["gdp"] = bu
            return ps
        pb = dict(pb)
        pb["gdp"] = pb["gdp"] + ps["gdp"] - bu
        return pb


class _PredModel:
    """A model whose predict(t, {}) is S9's predicted GDP (for the S1 re-run)."""

    def __init__(self, m, gdp):
        self._m, self._gdp = m, gdp

    def __getattr__(self, k):
        return getattr(self._m, k)

    def predict(self, t, deltas):
        return self._gdp.get(t, self._m.predict(t, deltas))


def s1_rerun(wd, after, tags, blame_rev=None):
    """Re-run S1 for tags whose basis moves > 25%. Returns (changes, inserts, {tag: (plan_before, plan_after, info)})."""
    gdp = {t: after[t]["gdp"] for t in tags}
    C0 = R.Construction(wd.root, wd.files, wd.m, wd.ref, blame_rev=blame_rev)
    C1 = R.Construction(wd.root, wd.files, _PredModel(wd.m, gdp), wd.ref, blame_rev=blame_rev)
    extra = load_overrides_s9()
    C1.overrides = C1.overrides + extra
    changes, inserts, out = {}, {}, {}
    for t in tags:
        p0, p1 = C0.plan(t), C1.plan(t)
        if p0.get("skip") or p1.get("skip"):
            continue
        b0, b1 = p0["basis"], p1["basis"]
        moved = (b1 / b0 - 1) if b0 else (1.0 if b1 else 0.0)
        if abs(moved) <= S1_RERUN or p0["levels"] == p1["levels"] and p0["pm"] == p1["pm"]:
            continue
        ch, ins, info = C1.apply(t, p1)
        out[t] = (p0, p1, info, moved)
        for f, v in ch.items():
            changes.setdefault(f, {}).update(v)
        for f, v in ins.items():
            for ci, items in v.items():
                inserts.setdefault(f, {}).setdefault(ci, []).extend(items)
    return changes, inserts, out


def _levels(files):
    c = collections.Counter()
    for bf in files:
        if bf.name == CL.SPECIAL_FILE:
            continue
        for r in bf.rows:
            if r.building:
                c[(r.owner, r.building)] += r.levels
    return c


def level_increment(goods, l0, l1):
    """World crude and fuel demand/supply change for a level change l0 -> l1 ({(tag, building): levels}), at the
    save's per-level rates; combustion plants left out (coal-fired after S2)."""
    res = {}
    for g in ("oil", "refined_fuel"):
        per, fb = CL._rates(goods, g)
        dd = ds = 0.0
        for k in set(l0) | set(l1):
            t, b = k
            if b == "building_combustion_plant":
                continue
            dv = l1.get(k, 0) - l0.get(k, 0)
            if dv:
                i, o = per.get((t, b), fb.get(b, (0.0, 0.0)))
                dd += dv * i
                ds += dv * o
        res[g] = (dd, ds)
    return res


def world(s2, inc_landed, inc_s9):
    """Crude D/S, fuel S/D (pops' ~15k included as S2/S5) and S2's oil price guess: S2 after, + landed, + S9."""
    w = s2["world"]
    PEOPLE_FUEL = 15000.0
    cd0, cs0 = w["oil"][2] + inc_landed["oil"][0], w["oil"][3] + inc_landed["oil"][1]
    fd0, fs0 = w["refined_fuel"][2] + PEOPLE_FUEL + inc_landed["refined_fuel"][0], w["refined_fuel"][3] + inc_landed["refined_fuel"][1]
    cd1, cs1 = cd0 + inc_s9["oil"][0], cs0 + inc_s9["oil"][1]
    fd1, fs1 = fd0 + inc_s9["refined_fuel"][0], fs0 + inc_s9["refined_fuel"][1]
    _, _, kk = s2["price"]
    ex = lambda d, s_: (d - s_) / s_
    pr = lambda e: CL.OIL_PRICE_BASE * min(1.75, max(0.25, 1 + kk * e))
    return {"crude": (cd0 / cs0, cd1 / cs1), "fuel": (fs0 / fd0, fs1 / fd1),
            "price": (pr(ex(cd0, cs0)), pr(ex(cd1, cs1))),
            "raw": {"crude_demand": (cd0, cd1), "crude_supply": (cs0, cs1), "fuel_demand": (fd0, fd1),
                    "fuel_supply": (fs0, fs1)}}


def markdown(wd, res, header=""):
    """S5's report plus S9's columns: band, labour pool, S1 re-runs, tags out of band."""
    body = W.markdown(wd, {k: v for k, v in res.items() if k != "s1_rerun"}, "")   # S9 prints its own S1 re-run
    for a, b in (("(S2's after state, plus S5)", "(S2's after state plus what landed since: S5, the Libya re-apply)"),
                 ("| after S2 | after S5 |", "| before S9 | after S9 |"), ("before S5", "before S9"),
                 ("S5 adds", "S9 adds"), ("S5 change", "S9 change"), ("(S5 only)", "(S9 only)"),
                 ("(S1+S2 changes through the model)", "(S1, S2, S5 and the Libya re-apply through the model)"),
                 ("through the model), after S5.", "through the model), after S9.")):
        body = body.replace(a, b)
    out = [header] if header else []
    out.append("## S9 summary\n")
    out.append("Ratio = predicted GDP / target (Maddison / 0.92; LBY/FEZ re-divided after the Libya split). Band: "
               "0.75-1.25 of target, 0.5-1.0 under 1,000 GK$ a head (VNZ from 0.6). Pool: net new positions over the "
               "pack's subsisting + unemployed workers.\n")
    out.append("| tag | target | aim | before | after | ratio | band | in band | k | +pp | net new | pool share |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    inb = 0
    for t, r in res["tags"].items():
        lo, hi = r["band"]
        ok = lo - 1e-9 <= r["gdp_after"] / r["target"] <= hi + 1e-9
        inb += ok
        f = r["fit"]
        ps = r["pool_share"]
        out.append(f"| {t} | {r['target']:.2f} | {r['aim']:.2f} | {r['gdp_before']:.2f} | {r['gdp_after']:.2f} | "
                   f"{r['gdp_after'] / r['target']:.2f} | {lo:.2f}-{hi:.2f} | {'yes' if ok else '**no**'} | "
                   f"{f['k']}{' (' + f['clamped'] + ')' if f['clamped'] else ''}{' x%g' % f['step'] if f.get('step', 1) != 1 else ''}"
                   f"{' labour-bound' if f.get('labour') else ''} | "
                   f"{r['jobs']['pp']:+.1f} | {r['net_new'] / 1e3:+.0f}k | "
                   f"{'-' if ps is None else ('%.2f' % ps) + (' **high**' if ps > POOL_SHARE else '')} |")
    out.append(f"\n{inb} of {len(res['tags'])} tags in band ({100 * inb / len(res['tags']):.0f}%).\n")
    rr = res.get("s1_rerun") or {}
    if rr:
        out.append("## S1 re-run (basis moved more than 25%)\n")
        out.append("| tag | basis before -> after | levels before -> after | PM | notes |\n|---|---|---|---|---|")
        for t, (p0, p1, info, moved) in rr.items():
            out.append(f"| {t} | {p0['basis']:.1f} -> {p1['basis']:.1f} ({100 * moved:+.0f}%) | {p0['levels']} -> "
                       f"{info.get('after_levels')} | {p1['pm'].replace('pm_', '')} | {p1.get('cut', '')} "
                       f"{'; '.join(info.get('locked', []))} |")
        out.append("")
    return "\n".join(out) + "\n" + body


def unlocking(root):
    """{building: [technologies]} from common/buildings (unlocking_technologies; any one unlocks)."""
    import glob
    import re
    out = {}
    for f in glob.glob(os.path.join(root, "common/buildings/*.txt")):
        txt = open(f, encoding="utf-8-sig").read()
        for m in re.finditer(r"^(building_\w+)\s*=\s*\{", txt, re.M):
            i = j = m.end()
            depth = 1
            while depth and j < len(txt):
                depth += txt[j] == "{"
                depth -= txt[j] == "}"
                j += 1
            u = re.search(r"unlocking_technologies\s*=\s*\{([^}]*)\}", txt[i:j])
            out[m.group(1)] = u.group(1).split() if u else []
    return out


def drop_locked_types(specs, files, root, techs):
    """A spec row for a building the tag's technologies do not unlock (tier-4 societies have no radio or telephone)
    and that the tag does not already have is dropped and reported."""
    unl = unlocking(root)
    have = collections.Counter()
    for bf in files:
        for r in bf.rows:
            if r.building:
                have[(r.owner, r.building)] += r.levels
    notes = {}
    for t, rows in specs.items():
        keep = []
        for r in rows:
            need = unl.get(r["building"], [])
            if r["class"] != "strip" and need and not any(x in techs.get(t, set()) for x in need) \
                    and not have[(t, r["building"])]:
                notes.setdefault(t, []).append(f"{r['building']}: not unlocked ({' or '.join(need)}), row dropped")
                continue
            keep.append(r)
        specs[t] = keep
    return notes


def run(args, P, E):
    from . import model as M
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    base_files = P.parse_all_at(args.root, args.save_rev)
    save = os.path.expanduser(args.save)
    m = S9Model(M.Model(M.load_save(save)), os.path.expanduser(args.pack))
    goods = M.building_goods(save)
    ref = reference(os.path.expanduser(args.reference))
    tags = args.tags.split(",") if args.tags else TAGS
    specs = {t: W.load_spec(t) for t in tags}
    from . import gamedata as G
    dropped = drop_locked_types(specs, files, args.root, G.country_techs(args.root))
    wd = LatamMena(args.root, files, m, ref, os.path.expanduser(args.pack), base_files, specs, W.load_geo(),
                   tags=tags, blame_rev=args.base)
    l0 = _levels(files)
    before = {t: wd.predict(t) for t in tags}
    for t in tags:
        wd.fit_tag(t)
    wd.finish()
    after = {t: wd.predict(t) for t in tags}
    for t, ns in dropped.items():
        wd.report.setdefault(("tag", t), []).extend(ns)
    ch, ins, raw = wd.changes()
    # S1 re-run where the basis moves by more than 25% (construction blocks are in no spec)
    sch, sins, rerun = s1_rerun(wd, after, tags, blame_rev=args.base)
    for f, v in sch.items():
        ch.setdefault(f, {}).update(v)
    for f, v in sins.items():
        for ci, items in v.items():
            ins.setdefault(f, {}).setdefault(ci, []).extend(items)
    touched = 0
    for bf in files:
        if bf.name not in ch and bf.name not in ins:
            continue
        data = E.emit_file(bf, ch.get(bf.name, {}), ins.get(bf.name, {}))
        touched += len(ch.get(bf.name, {})) + sum(len(v) for v in ins.get(bf.name, {}).values())
        if args.write:
            open(bf.path, "wb").write(data)
    print(f"{touched} blocks changed, inserted or removed in {len(set(ch) | set(ins))} files"
          f"{'' if args.write else ' (dry run)'}")
    res = W.analyse_all(wd, goods, before, after, None)
    inb = 0
    for t in tags:
        r = res["tags"][t]
        a = after[t]
        r["band"] = band_of(t, ref)
        r["net_new"], r["pool"], r["pool_share"] = a["net_new"], a["pool"], a["pool_share"]
        lo, hi = r["band"]
        ratio = a["gdp"] / 1e6 / ref[t]["target"]
        ok = lo - 1e-9 <= ratio <= hi + 1e-9
        inb += ok
        fi = wd.fit_info[t]
        print(f"  {t}: {before[t]['gdp'] / 1e6:.2f} -> {a['gdp'] / 1e6:.2f} (target {ref[t]['target']:.2f}, ratio "
              f"{ratio:.2f}{'' if ok else ' OUT'}); k {fi['k']}{' CLAMPED ' + fi['clamped'] if fi['clamped'] else ''}"
              f"{' goal x%g' % fi['step'] if fi['step'] != 1 else ''}{' ' + fi['labour'] if fi.get('labour') else ''}; +{a['pp']:.1f} pp; net new {a['net_new'] / 1e3:+.0f}k"
              f" (pool {a['pool'] / 1e3:.0f}k)")
    print(f"  in band: {inb} of {len(tags)}")
    res["s1_rerun"] = rerun
    for t, (p0, p1, info, moved) in rerun.items():
        print(f"  S1 re-run {t}: basis {p0['basis']:.1f} -> {p1['basis']:.1f}; levels {p0['levels']} -> {info.get('after_levels')}")
    if args.s2_base:
        s2files = P.parse_all_at(args.root, args.s2_base)
        C2 = CL.Cleanup(args.root, s2files, blame_rev=args.s2_base)
        C2.plan(R.reference(os.path.expanduser(args.reference)))
        s2 = CL.analyse(C2, m, goods, ref)
        landed = level_increment(goods, _levels(P.parse_all_at(args.root, args.s2_head)), l0)
        l1 = collections.Counter(l0)
        for (t, s, b), u in wd.units.items():
            if t in tags and u.after != u.levels:
                l1[(t, b)] += u.after - u.levels
        res["world"] = world(s2, landed, level_increment(goods, l0, l1))
        w = res["world"]
        print(f"  world crude D/S {w['crude'][0]:.2f} -> {w['crude'][1]:.2f}; fuel S/D {w['fuel'][0]:.2f} -> "
              f"{w['fuel'][1]:.2f}; oil price ~{w['price'][0]:.1f} -> ~{w['price'][1]:.1f}")
    if args.report:
        open(os.path.expanduser(args.report), "w").write(
            markdown(wd, res, f"S9 Latin America and MENA (save {m.save['save']}).\n"))
    if args.json:
        import json
        json.dump({k: v for k, v in res.items() if k != "s1_rerun"}, open(os.path.expanduser(args.json), "w"),
                  indent=1, default=str)
    return 0
