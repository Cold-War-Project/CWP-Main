"""Slice S13: the final re-size on the integrated start (judge plan 2.3, S13 row).

Three steps, each a subcommand of `python3 -m tools.start_history`:

  s13-pred   one predicted GDP and budget per tag, from the slice that owns it (S5-S10 reports, probe-calibrated
             where a probe of that slice exists), plus the model value of any producing level changed since those
             reports (`--since REV`: gold by value, levels the merged rules refused). Writes a TSV.
  s13-set    fixed rows (tools/start_history/s13.tsv: tag, state, building, levels, reason, source) applied to the
             buildings history: gold by value (judge decision 3.6, s10-africa.md), split-state caps, hand-pinned
             relocations. A row for a state with no block copies the tag's donor block (ownership regions renamed).
  s13        the affordability caps re-run on that prediction: S4's army (6% / 12% of basis GDP, 30% of income, cost
             tiers from the predicted GDP ranks), S1's construction (k x min(target x aim, GDP_pred); <= 30% of
             income and <= 60% of the surplus net of the new army and the navy), S3's fleets (<= 1.5% of GDP and
             <= 50% of the surplus left after construction and army), then the budget check of judge risk 1: a
             great power left in deficit loses escorts first, then construction levels.

Budget model (per tag, weekly): income = the source's income scaled with predicted GDP; expenses = the source save's
expenses less its construction (goods + wages) and its military spending (unit goods, barracks and naval
administration wages), plus S13's construction at full use, S4's army cost (with tiers), S3's at-sea upkeep and naval
administration wages (barracks wage per level). Institutions, administration and everything else stay at the source
save's level.
"""
from __future__ import annotations

import collections
import csv
import json
import math
import os
import re
import shutil

from . import emit as E
from . import locks as L
from . import model as M
from . import parse as P
from . import rules as R

GREAT_POWERS = ("USA", "RUS", "GBR", "FRA", "ITA", "JAP")
SET_FILE = os.path.join(os.path.dirname(__file__), "s13.tsv")
GOV_TYPES = ("building_construction_sector", "building_barrack", "building_naval_administration",
             "building_conscription_center", "building_government_administration", "building_university",
             "building_port", "building_railway")


# ---------- prediction ----------

def _tsv(path):
    with open(os.path.expanduser(path), encoding="utf-8") as f:
        return list(csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t"))


def _budget_ex(mc):
    """(income, expenses without construction and military, construction, military) of a save's country entry."""
    cons = (mc.get("cons_goods") or 0.0) + (mc.get("cons_wages") or 0.0)
    mil = mc.get("military_spend") or 0.0
    return mc["weekly_income"], mc["weekly_expenses"] - cons - mil, cons, mil


def _first_pass_after(md_path):
    """{tag: after £M} from the first 'Per tag' table of a slice report (s10-africa.md before its probe fixes)."""
    out = {}
    head = None
    for line in open(os.path.expanduser(md_path), encoding="utf-8"):
        if line.startswith("| tag | target | aim | save | before | after |"):
            head = [c.strip() for c in line.strip().strip("|").split("|")]
            continue
        if head and line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == len(head):
                try:
                    out.setdefault(cells[0], float(cells[head.index("after")]))
                except ValueError:
                    pass
        elif head and out and not line.startswith("|"):
            break
    return out


def build_pred(args):
    """Assemble the final per-tag prediction. Sources (in --sources, SLICE=json[@probe_save]):
    a slice report JSON gives gdp_after (£M) and budget{income, expenses_save}; the save it was predicted on (the
    probe for a calibrated slice, else --save) gives the construction and military spending to net out.
    --measured SAVE:TAGS takes GDP and budget straight from a probe of the same history (S5's tags in the S6 probe,
    the CCW tags in the S8 probe). --s10-probe PACK_SUMMARY:REPORT_MD scales S10's tags by probe / first-pass
    prediction (S10's probe saw its first pass; its fixes are small)."""
    ref = R.reference(os.path.expanduser(args.reference))
    base = M.Model(M.load_save(os.path.expanduser(args.save)))
    models = {}

    def model(path):
        path = os.path.expanduser(path)
        if path not in models:
            models[path] = M.Model(M.load_save(path))
        return models[path]

    rows = {}
    for item in args.sources.split(","):
        sl, _, rest = item.partition("=")
        jpath, _, probe = rest.partition("@")
        d = json.load(open(os.path.expanduser(jpath)))
        src = model(probe) if probe else base
        for t, x in d["tags"].items():
            mc = src.c.get(t)
            if mc is None:
                continue
            inc_s, ex_s, cons_s, mil_s = _budget_ex(mc)
            b = x.get("budget") or {}
            g_src = mc["gdp"] / 1e6
            gdp = x["gdp_after"]
            gdp = gdp / 1e6 if gdp > 1e5 else gdp
            income = b.get("income") or inc_s * (gdp / g_src if g_src else 1.0)
            rows[t] = {"tag": t, "source": sl + (" (probe-calibrated)" if probe else ""), "gdp_M": gdp,
                       "income_wk": income, "exp_ex_wk": ex_s, "cons_src_wk": cons_s, "mil_src_wk": mil_s,
                       "pop_M": mc["population"] / 1e6}
    for item in (args.measured or "").split(","):
        if not item:
            continue
        path, _, tags = item.partition(":")
        src = model(path)
        for t in tags.split("+"):
            mc = src.c.get(t)
            if mc is None:
                continue
            inc_s, ex_s, cons_s, mil_s = _budget_ex(mc)
            rows[t] = {"tag": t, "source": f"measured ({os.path.basename(os.path.dirname(os.path.dirname(path)))})",
                       "gdp_M": mc["gdp"] / 1e6, "income_wk": inc_s, "exp_ex_wk": ex_s, "cons_src_wk": cons_s,
                       "mil_src_wk": mil_s, "pop_M": mc["population"] / 1e6}
    if args.s10_probe:
        summ, _, md = args.s10_probe.partition(":")
        probe = {r["tag"]: float(r["gdp_M"]) for r in _tsv(summ)}
        first = _first_pass_after(md)
        for t, fa in first.items():
            if t in rows and t in probe and fa > 0:
                c = probe[t] / fa
                r = rows[t]
                r["calib"] = c
                r["gdp_model_M"] = r["gdp_M"]
                r["gdp_M"] *= c
                r["income_wk"] *= c
                r["source"] += f" x probe {c:.2f}"
    # producing levels changed after the slice reports (gold by value, rules the merge applied), at the base save's VA
    if args.since:
        fa = P.parse_all_at(args.root, args.since)
        fb = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
        lv = collections.Counter()
        for files, sign in ((fa, -1), (fb, 1)):
            for bf in files:
                for r in bf.rows:
                    if r.building and r.building not in GOV_TYPES and r.building != "building_financial_district":
                        lv[(r.owner, r.building)] += sign * r.levels
        for (t, b), dv in lv.items():
            if dv and t in rows and t in base.c:
                dg = dv * base.va_per_level(t, b)[0] * 52 / base.r(t) / 1e6
                r = rows[t]
                r["gdp_M"] += dg
                r["income_wk"] += dg / max(r["gdp_M"] - dg, 1e-6) * r["income_wk"] if r["gdp_M"] - dg > 0 else 0.0
                r.setdefault("late", []).append(f"{b.replace('building_', '')} {dv:+d} ({dg:+.2f})")
    for t in ref:
        if t not in rows and t in base.c:
            inc_s, ex_s, cons_s, mil_s = _budget_ex(base.c[t])
            rows[t] = {"tag": t, "source": "1946.10 save (no slice)", "gdp_M": base.c[t]["gdp"] / 1e6,
                       "income_wk": inc_s, "exp_ex_wk": ex_s, "cons_src_wk": cons_s, "mil_src_wk": mil_s,
                       "pop_M": base.c[t]["population"] / 1e6}
    cols = ["tag", "source", "gdp_M", "target_M", "income_wk", "exp_ex_wk", "cons_src_wk", "mil_src_wk", "pop_M",
            "calib", "gdp_model_M", "late"]
    with open(os.path.expanduser(args.out), "w", encoding="utf-8") as f:
        f.write("# S13 final prediction per tag (python3 -m tools.start_history s13-pred). £M a year, £ a week.\n")
        f.write("\t".join(cols) + "\n")
        for t in sorted(rows, key=lambda t: -rows[t]["gdp_M"]):
            r = rows[t]
            r["target_M"] = ref[t]["target"] if t in ref else ""
            r["late"] = "; ".join(r.get("late", []))
            f.write("\t".join(f"{r.get(c):.4f}" if isinstance(r.get(c), float) else str(r.get(c, "") or "")
                              for c in cols) + "\n")
    print(f"{len(rows)} tags written to {args.out}")
    return 0


def load_pred(path):
    out = {}
    for r in _tsv(path):
        for k in ("gdp_M", "income_wk", "exp_ex_wk", "cons_src_wk", "mil_src_wk", "pop_M"):
            r[k] = float(r[k]) if r.get(k) else 0.0
        out[r["tag"]] = r
    return out


# ---------- fixed rows (gold by value) ----------

def load_set(path=SET_FILE):
    return [r for r in _tsv(path)]


def cmd_set(args):
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    blame = L.Blame(args.root, args.base)
    locks, overrides = L.load_locks(), L.load_overrides()
    changes, done = {}, []
    want = {(r["tag"], r["state"], r["building"]): (int(r["levels"]), r["reason"]) for r in load_set(args.set)}
    seen, locked_keys = set(), set()
    for bf in files:
        for r in bf.rows:
            k = (r.owner, r.state, r.building)
            if k not in want:
                continue
            n, why = want[k]
            if k in seen:
                n = 0          # a second block of the same building: the first carries the level
            seen.add(k)
            ok, mode, lk = L.check(bf, r, blame, locks, overrides, "S13")
            if not ok:
                print(f"  locked: {k} ({lk})")
                if n < r.levels:
                    locked_keys.add(k)   # a cut refused
                continue
            spec = f"S13 {why}"
            node = None if n == 0 else E.scale_ownership(r, n)
            changes.setdefault(bf.name, {})[r.id] = (node, r.owner, spec)
            done.append((k, r.levels, n))
    # a row for a state with no block of the building: a copy of the tag's template block (the donor the set
    # lowers or removes in the same tag, else its largest block), ownership regions renamed to the new state,
    # PMs, reserves and subsidy kept; appended to the state's region_state block
    inserts, missing = {}, []
    for k in [k for k in want if k not in seen and want[k][0] > 0]:
        tag, state, building = k
        if any((lk[0], lk[2]) == (tag, building) for lk in locked_keys):
            missing.append(k)   # a donor of the same building was locked: inserting would raise the total
            print(f"  no existing block for {k}: not created (a donor row of the same building is locked)")
            continue
        cands = [(bf, r) for bf in files for r in bf.rows if (r.owner, r.building) == (tag, building) and r.canonical]
        donors = [c for c in cands if (tag, c[1].state, building) in want and want[(tag, c[1].state, building)][0] < c[1].levels]
        pool = donors or cands
        cont = [(bf, ci) for bf in files for ci, c in enumerate(bf.containers) if (c.state, c.owner) == (state, tag)]
        okc = L.check_container(state, tag, locks, [r for bf, _ in cont[:1] for r in bf.rows
                                                    if (r.state, r.owner) == (state, tag)],
                                cont[0][0] if cont else None, blame)[0] if cont else False
        if not pool or not cont or not okc:
            missing.append(k)
            print(f"  no existing block for {k} and no {'template' if not pool else 'open region_state block'}: not created")
            continue
        tbf, tr = max(pool, key=lambda c: c[1].levels)
        node = E.scale_ownership(tr, want[k][0])
        own = E._get(node, "add_ownership")
        for e in (E._children(own) if own is not None else []):
            reg = E._get(e, "region")
            if reg is not None and reg.value.strip('"') == tr.state:
                reg.value = f'"{state}"'
        bf, ci = cont[0]
        inserts.setdefault(bf.name, {}).setdefault(ci, []).append((node, tag, f"S13 {want[k][1]}"))
        done.append((k, 0, want[k][0]))
    for bf in files:
        if bf.name in changes or bf.name in inserts:
            data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
            if args.write:
                open(bf.path, "wb").write(data)
    for k, a, b in done:
        print(f"  {k[0]} {k[1]} {k[2]}: {a} -> {b}")
    print(f"{len(done)} blocks set{'' if args.write else ' (dry run)'}")
    return 1 if missing else 0


# ---------- the re-size ----------

class _PredModel:
    def __init__(self, m, gdp):
        self._m, self._gdp = m, gdp

    def __getattr__(self, k):
        return getattr(self._m, k)

    def predict(self, t, deltas):
        return self._gdp.get(t, self._m.predict(t, deltas))


def pred_data_dir(src, pred, out):
    """A copy of the start-audit data pack whose summary.tsv carries the predicted GDP, income and expenses."""
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith(".json"):
            dst = os.path.join(out, f)
            if not os.path.exists(dst):
                os.symlink(os.path.join(os.path.abspath(src), f), dst)
    rows = _tsv(os.path.join(src, "summary.tsv"))
    cols = list(rows[0].keys())
    with open(os.path.join(out, "summary.tsv"), "w", encoding="utf-8") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            p = pred.get(r["tag"])
            if p:
                r = dict(r)
                r["gdp_M"] = f"{p['gdp_M']:.2f}"
                r["gdp_pc"] = f"{p['gdp_M'] / p['pop_M']:.2f}" if p["pop_M"] else r["gdp_pc"]
                r["income_wk"] = f"{p['income_wk']:.0f}"
                r["expense_wk"] = f"{p['exp_ex_wk'] + p['cons_src_wk'] + p['mil_src_wk']:.0f}"
            f.write("\t".join(str(r[c]) for c in cols) + "\n")
    return out


def _merge(dst, src):
    ch, ins = dst
    c2, i2 = src
    for f, v in c2.items():
        ch.setdefault(f, {}).update(v)
    for f, v in i2.items():
        for ci, items in v.items():
            ins.setdefault(f, {}).setdefault(ci, []).extend(items)


def cmd_resize(args):
    from . import armies as A
    from . import fleets as FL
    root = args.root
    files = P.parse_all_at(root, args.base) if args.base else P.parse_all(root)
    pred = load_pred(args.pred)
    ref = R.reference(os.path.expanduser(args.reference))
    data = pred_data_dir(os.path.expanduser(args.data), pred, os.path.expanduser(args.pred_data))
    # 1. army (S4) on the predicted GDP, income and ranks
    arm = A.Armies(root, files, A._tsv(os.path.expanduser(args.armies)), data, ref, os.path.expanduser(args.vanilla),
                   blame_rev=args.base, floor_data=getattr(args, "floor_data", None))
    aplans = arm.plan()
    arm.validate(aplans)
    army = {t: p.get("weekly_cost") or 0.0 for t, p in aplans.items()}
    wage = {t: arm.wage(t)[0] for t in pred if t in arm.summary}
    # 2. the navy S3 wants at the 1.5% GDP cap alone (an unbounded surplus), for the construction surplus
    nav, bas, nam = FL.load_inputs(os.path.expanduser(args.navies), os.path.expanduser(args.bases),
                                   os.path.expanduser(args.names))
    summary = A._tsv(os.path.join(data, "summary.tsv"))
    fl = FL.Fleets(root, files, nav, bas, nam, summary, {}, os.path.expanduser(args.vanilla), blame_rev=args.base)
    fl.validate()
    big = {t: {"tag": t, "surplus_adj": 1e12, "weekly_cost": 0.0} for t in pred}
    fl.s1 = big
    fwant = fl.plan()

    na_actual = {}          # naval administration levels the files hold, once the changes are known

    def navy_cost(fp, t):
        p = fp.get(t)
        na = na_actual.get(t, (p.get("na_target") or 0) if p else 0)
        return (p["upkeep_sea"] if p else 0.0), na

    # 3. construction (S1) on the predicted basis, net of army and the wanted navy
    m = M.Model(M.load_save(os.path.expanduser(args.save)))
    gdp = {t: p["gdp_M"] for t, p in pred.items()}
    C = R.Construction(root, files, _PredModel(m, gdp), ref, blame_rev=args.base)
    cplans = {}
    for t in sorted(ref):
        p = C.plan(t, gdp_pred=gdp.get(t))
        if p.get("skip") or t not in pred:
            cplans[t] = p
            continue
        q = pred[t]
        up, na = navy_cost(fwant, t)
        inc = q["income_wk"]
        other = q["exp_ex_wk"] + army.get(t, 0.0) + up + na * wage.get(t, 0.0)
        surplus = inc - other
        cap = min(R.INCOME_SHARE * inc, R.SURPLUS_SHARE * surplus)
        want, cost = p["want_levels"], p["cost_level"]
        lv = want
        p.pop("cut", None)
        if want > 0 and want * cost > cap:
            lv = max(0, int(cap // cost)) if cost > 0 else 0
            p["cut"] = f"{want} -> {lv} ({'income' if R.INCOME_SHARE * inc <= R.SURPLUS_SHARE * surplus else 'surplus'} cap)"
        p.update(income=inc, expenses=other, surplus_adj=surplus, cap=cap, levels=lv, weekly_cost=lv * cost,
                 pct_income=lv * cost / inc if inc > 0 else None)
        cplans[t] = p
    # 4. fleets (S3) on the surplus left after construction and army
    s1fake = {}
    for t, q in pred.items():
        cp = cplans.get(t) or {}
        s1fake[t] = {"tag": t, "surplus_adj": q["income_wk"] - q["exp_ex_wk"] - army.get(t, 0.0),
                     "weekly_cost": cp.get("weekly_cost") or 0.0}
    fl.s1 = s1fake
    fplans = fl.plan()

    # 5. budget check (judge risk 1): a great power in deficit loses escorts, then construction
    def budget(t):
        q = pred[t]
        cp = cplans.get(t) or {}
        up, na = navy_cost(fplans, t)
        cons = cp.get("weekly_cost") or 0.0
        exp = q["exp_ex_wk"] + cons + army.get(t, 0.0) + up + na * wage.get(t, 0.0)
        return q["income_wk"], exp, cons, up, na
    trims = {}
    for t in GREAT_POWERS:
        if t not in pred:
            continue
        inc, exp, cons, up, na = budget(t)
        if inc - exp >= 0:
            continue
        # escorts first: lower this tag's surplus share for the fleet until the deficit closes or escorts are gone
        gap = exp - inc
        s1fake[t]["surplus_adj"] -= gap / FL.SURPLUS_SHARE
        fplans2 = fl.plan()
        if fplans2[t]["upkeep_sea"] < fplans[t]["upkeep_sea"]:
            trims.setdefault(t, []).append(f"fleet upkeep {fplans[t]['upkeep_sea'] / 1e3:.1f} -> "
                                           f"{fplans2[t]['upkeep_sea'] / 1e3:.1f} £k/wk")
            fplans[t] = fplans2[t]
        inc, exp, cons, up, na = budget(t)
        if inc - exp < 0:
            cp = cplans[t]
            cost = cp["cost_level"]
            need = math.ceil((exp - inc) / cost) if cost else 0
            new = max(0, cp["levels"] - need)
            trims.setdefault(t, []).append(f"construction {cp['levels']} -> {new}")
            cp["cut"] = (cp.get("cut") or "") + f"; budget trim {cp['levels']} -> {new}"
            cp["levels"], cp["weekly_cost"] = new, new * cost
    # apply
    changes, inserts = {}, {}
    cinfo = {}
    for t, p in cplans.items():
        if p.get("skip") or t not in pred:
            continue
        if p["levels"] == p["before_levels"] and p["before_pms"].get(p["pm"], 0) == p["before_levels"]:
            continue
        ch, ins, info = C.apply(t, p)
        cinfo[t] = info
        _merge((changes, inserts), (ch, ins))
    _merge((changes, inserts), arm.changes(aplans))
    fc, fi, finfo = fl.na_changes(fplans)
    _merge((changes, inserts), (fc, fi))
    # what the files will hold: locked construction and naval administration rows stay and are paid for too
    for t, p in cplans.items():
        if p.get("skip") or t not in pred:
            continue
        if t in cinfo and cinfo[t].get("after_levels") is not None and cinfo[t]["after_levels"] != p["levels"]:
            p["locked_note"] = f"plan {p['levels']}, files {cinfo[t]['after_levels']} (locked rows kept)"
            p["levels"] = cinfo[t]["after_levels"]
            p["weekly_cost"] = p["levels"] * p["cost_level"]
    na_files = {t: sum(i["after"].values()) for t, i in finfo.items()}
    for t, p in fplans.items():
        if t in na_files and na_files[t] != (p.get("na_target") or 0):
            p["na_note"] = f"target {p.get('na_target')}, files {na_files[t]} (locked rows kept)"
            p["na_target"] = na_files[t]
    na_actual.update(na_files)
    for e in arm.errors + fl.errors:
        print("ERROR:", e)
    if arm.errors or fl.errors:
        return 1
    touched = 0
    for bf in files:
        if bf.name not in changes and bf.name not in inserts:
            continue
        out = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
        touched += len(changes.get(bf.name, {})) + sum(len(v) for v in inserts.get(bf.name, {}).values())
        if args.write:
            open(bf.path, "wb").write(out)
    if args.write:
        for name, text in arm.formations(aplans).items():
            A.write_bom(os.path.join(root, A.OUT_DIR, name), text)
        for name, text in fl.formations(fplans).items():
            FL.write_bom(os.path.join(root, FL.OUT_DIR, name), text)
        FL.write_bom(os.path.join(root, FL.LOC), fl.loc(fplans))
    print(f"{touched} blocks changed, inserted or removed{'' if args.write else ' (dry run)'}")
    res = {"pred": pred, "construction": cplans, "army": aplans, "fleets": fplans, "trims": trims, "wage": wage,
           "budget": {t: dict(zip(("income", "expenses", "construction", "navy", "na_levels"), budget(t)))
                      for t in pred}}
    if args.json:
        json.dump(res, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    for t in GREAT_POWERS:
        if t in pred:
            inc, exp, cons, up, na = budget(t)
            print(f"  {t}: GDP {pred[t]['gdp_M']:.1f}; income {inc / 1e3:.0f} expenses {exp / 1e3:.0f} -> "
                  f"{(inc - exp) / 1e3:+.0f} £k/wk; construction {cplans[t]['levels']} ({cons / 1e3:.0f}), army "
                  f"{aplans.get(t, {}).get('levels')} ({army.get(t, 0) / 1e3:.0f}), navy {sum(fplans.get(t, {}).get('game', {}).values())} ships "
                  f"({up / 1e3:.0f}) + {na} naval admin; {'; '.join(trims.get(t, []))}")
    return 0
