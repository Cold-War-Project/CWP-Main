"""start_history: rule-driven edits to the 1946 buildings history (common/history/buildings).

Run from the mod root (stdlib only):

  python3 -m tools.start_history check                      # round trip, duplicates, locks; exit 1 on failure
  python3 -m tools.start_history rows > rows.tsv            # one row per create_building
  python3 -m tools.start_history gates --save SAVE [--before LIST --after LIST]
                                                            # S0 model gates (LIST: one save path per line)
  python3 -m tools.start_history s1 --save SAVE --reference REF [--base CWP2] [--write] [--report OUT.md]
                                                            # S1 construction rule for every country
  python3 -m tools.start_history s2 --save SAVE --reference REF [--base CWP2] [--pack DIR] [--regions FILE] [--write] [--report OUT.md]
                                                            # S2 strip and legality, paired supply (rows in s2.tsv)
  python3 -m tools.start_history s5 --save SAVE --reference REF --pack DIR --save-rev REV [--base CWP2] [--tags T,..]
         [--s2-base REV] [--write] [--report OUT.md] [--json OUT.json]
                                                            # S5 war-damaged economies (specs/<TAG>.tsv, geo.tsv, fit.py)
  python3 -m tools.start_history s6 (same options as s5) [--s2-tip REV]
                                                            # S6 North Atlantic economies (same machinery); --s2-tip is
                                                            # S2's final commit: the changes from it to the base (S5's)
                                                            # are added to S2's world oil balance; S1 is re-run for any
                                                            # tag whose construction basis moves more than 25%
  python3 -m tools.start_history s7 (same arguments as s5)   # S7 eastern Europe (east_europe.py)
  python3 -m tools.start_history s8 (same arguments as s5)   # S8 Asia (asia.py)
  python3 -m tools.start_history s9 --save SAVE --reference REF --pack DIR --save-rev REV [--base CWP2] [--tags T,..]
         [--s2-base REV --s2-head REV] [--write] [--report OUT.md] [--json OUT.json]
                                                            # S9 Latin America and MENA (latam_mena.py, same specs/fit)
  python3 -m tools.start_history s10 --save SAVE --reference REF --pack DIR --save-rev REV [--base CWP2] [--tags T,..]
         [--write] [--report OUT.md] [--json OUT.json]
                                                            # S10 Sub-Saharan Africa (specs/<TAG>.tsv, africa.py)
  python3 -m tools.start_history fleets --navies TSV --bases TSV --names TSV --summary TSV [--s1-json JSON]
            [--blame-rev REF] [--write] [--update-navies] [--report OUT.md] [--json OUT.json]
                                                            # S3 1946 fleets + coastal naval administration
  python3 -m tools.start_history s4 --armies TSV --data DIR --reference REF [--floor-data DIR] [--base REF] [--write] [--update-armies] [--report OUT.md]
                                                            # S4 1946 armies: barracks levels and typed formations
  python3 -m tools.start_history s13-pred --save SAVE --reference REF --sources S6=JSON@PROBE,... [--measured PROBE:T+T]
            [--s10-probe SUMMARY:REPORT] [--since REV] --out PRED.tsv   # S13 final prediction per tag (resize.py)
  python3 -m tools.start_history s13-set [--set s13.tsv] [--base REF] [--write]   # S13 fixed rows (gold by value)
  python3 -m tools.start_history companies [--set TSV] [--base REF] [--write]   # start companies' levels (companies.py)
  python3 -m tools.start_history concessions [--set TSV] [--write]   # foreign owners of the 1946 oil (concessions.py)
  python3 -m tools.start_history gaps [--table TSV] [--write]   # missing ports and railways, misplaced offices (gaps.py)
  python3 -m tools.start_history ownership [--only industry|land] [--save SAVE] [--report TSV] [--write]
                                                            # state, private and worker shares, last slice to run (ownership.py)
  python3 -m tools.start_history methods [--table TSV] [--write]   # methods in use in 1946 (methods.py), before workforce
  python3 -m tools.start_history workforce --measure SAVE [--save-rev REV] [--table TSV]
  python3 -m tools.start_history workforce [--table TSV] [--slack 0.03] [--undo] [--write] [--report OUT.md]
                                                            # no state asks for more workers than it has (workforce.py)
  python3 -m tools.start_history start-admin --save SAVE [--later SAVE] [--save-has-provision] [--report TSV] [--write]
                                                            # start bureaucracy: offices cover use (start_admin.py)
  python3 -m tools.start_history shares --base REF [--table TSV] [--write] [--report OUT.md]
                                                            # real 1946 hydro, arc-steel and gas shares (shares.py)
  python3 -m tools.start_history balance --save SAVE --save-rev REV [--clamp-rev REF] [--base REF] [--band 0.9,1.1] [--no-fill]
                                       [--write] [--report OUT.md]
  python3 -m tools.start_history balance --measure SAVE [--report OUT.md]
                                                            # 1946 start capacity: one world factor per good (balance.py)
  python3 -m tools.start_history funding [--table TSV] [--band 0.9,1.1] [--base REF] [--force] [--write] [--report OUT.md]
  python3 -m tools.start_history funding --measure SAVE --save-rev REV [--assume-own-market] [--table TSV]
                                                            # bank levels sized to urban-center deposits per market (funding.py)
  python3 -m tools.start_history refill --measure --save SAVE --save-rev REV --control CTL --control-rev CREV
                                       [--table TSV] [--provisional] [--force]
  python3 -m tools.start_history refill [--table TSV] [--state-cap 0.25] [--block-cap 0.5] [--cap-scale 4] [--band 0.9,1.1]
                                       [--majors T,..] [--write] [--report OUT.md] [--json OUT.json]
                                                            # urban-center jobs back as industry per state (refill.py)
  python3 -m tools.start_history trade --save SAVE --base REF [--transit TSV] [--write] [--report OUT.md] [--json OUT.json]
                                                            # trade centres sized from trade need + transit rights (trade.py)
  python3 -m tools.start_history caps                       # no state above its map capacity (capped resources, arable land)
  python3 -m tools.start_history devastation --probe SAVE --pre-ref REV [--base REF] [--write] [--report OUT.md] [--json OUT.json]
  python3 -m tools.start_history s13 --pred PRED.tsv --save SAVE --reference REF --data DIR --pred-data OUTDIR
            --armies TSV --navies TSV --bases TSV --names TSV [--base REF] [--write] [--json OUT]
                                                            # S13 re-size: army, construction, fleet caps on PRED

SAVE is a debug-mode 1946.10 observer save; REF is the start audit's reference.tsv (Maddison targets).
Without --write nothing in the mod changes. See docs/agents/areas/start-situation.md.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

from . import parse as P
from . import emit as E
from . import locks as L


def cmd_check(args):
    files = P.parse_all(args.root)
    bad = 0
    for bf in files:
        ok, nc, nv = E.roundtrip(bf)
        print(f"{bf.name}: {'identical' if ok else 'DIFFERS'} ({nc} canonical, {nv} kept verbatim, "
              f"{'BOM' if bf.bom else 'no BOM'}, {'CRLF' if bf.newline == chr(13) + chr(10) else 'LF'})")
        bad += not ok
    locks = L.load_locks()
    known = {(lk["state"], lk["tag"]) for lk in locks if lk["mode"] == "duplicate"}
    # 16_special.txt holds the monuments in their own region_state blocks by design
    dups = {k: v for k, v in P.duplicates(files).items() if not all(x.startswith("16_special") for x in v[1:])}
    for (st, tg), where in sorted(dups.items(), key=lambda kv: str(kv[0])):
        tagk = "known (locked until merged)" if (st, tg) in known else "UNKNOWN"
        print(f"duplicate region_state {tg} in {st}: {', '.join(where)} [{tagk}]")
        bad += (st, tg) not in known
    for (st, tg, b), where in sorted(P.duplicate_buildings(files).items(), key=lambda kv: str(kv[0])):
        if st == "STATE_MORAVIA" and tg == "CZH":
            continue
        print(f"warning: {b} twice for {tg} in {st}: {', '.join(where)}")
    print(f"{sum(len(f.rows) for f in files)} create_building rows; {len(locks)} lock rules")
    return 1 if bad else 0


def cmd_rows(args):
    for line in P.rows_tsv(P.parse_all(args.root)):
        print(line)
    return 0


def _paths(listfile):
    return [l.strip() for l in open(os.path.expanduser(listfile)) if l.strip() and not l.startswith("#")]


def cmd_gates(args):
    from . import model as M
    m = M.Model(M.load_save(os.path.expanduser(args.save)))
    shares, first = M.gate_holdout(m, splits=args.splits)
    shares_sorted = sorted(shares)
    med = shares_sorted[len(shares) // 2]
    print(f"Gate 1 (held-out types, tags over £2M, |error| <= 15%): median {med:.0%} of {len(first)} tags over "
          f"{len(shares)} random half-splits (min {min(shares):.0%}, max {max(shares):.0%}); need >= 80%: "
          f"{'PASS' if med >= 0.8 else 'FAIL'}")
    worst = sorted(first.items(), key=lambda kv: -abs(kv[1]))[:10]
    print("  worst tags in split 1: " + ", ".join(f"{t} {e:+.0%}" for t, e in worst))
    # Gate 2: the landed ARG barracks change
    before = P.parse_all_at(args.root, "e7518392e^")
    after = P.parse_all_at(args.root, "e7518392e")
    d = {}
    for files, sign in ((before, -1), (after, 1)):
        for bf in files:
            for r in bf.rows:
                if r.owner == "ARG":
                    d[r.building] = d.get(r.building, 0) + sign * r.levels
    d = {b: v for b, v in d.items() if v}
    pred = m.predict("ARG", d) / m.c["ARG"]["gdp"] - 1
    print(f"Gate 2 (ARG 7615ff12b): history change {d}; model change {pred:+.1%} "
          f"(barracks are government-paid and sell nothing: direct VA 0)")
    if args.before and args.after:
        peers = ["BRZ", "CHL", "MEX", "URU", "PEU", "CLM", "VNZ", "BOL", "PRG"]
        est, lo, hi, nb, na = M.did(_paths(args.before), _paths(args.after), "ARG", peers)
        print(f"  observed: ARG GDP over its 9 South/Central American peers, 1946.10-11 saves, {nb} runs before vs "
              f"{na} after: {est:+.1%} (95% bootstrap {lo:+.1%} to {hi:+.1%})")
    return 0


def cmd_s1(args):
    from . import model as M
    from . import rules as R
    from .report import s1_table
    # --base REF: regenerate from the buildings files as committed at REF (blame at REF too), e.g. current CWP2
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    m = M.Model(M.load_save(os.path.expanduser(args.save)))
    ref = R.reference(os.path.expanduser(args.reference))
    C = R.Construction(args.root, files, m, ref, blame_rev=args.base)
    plans, infos = [], {}
    changes, inserts = {}, {}
    for t in sorted(ref):
        p = C.plan(t)
        plans.append(p)
        if p.get("skip"):
            continue
        ch, ins, info = C.apply(t, p)
        byid = {r.id: (bf, r) for bf in files for r in bf.rows}
        info["removed"] = [f"{byid[i][1].state} {byid[i][1].levels}" for f in ch.values() for i, v in f.items() if v[0] is None]
        infos[t] = info
        for f, v in ch.items():
            changes.setdefault(f, {}).update(v)
        for f, v in ins.items():
            for ci, items in v.items():
                inserts.setdefault(f, {}).setdefault(ci, []).extend(items)
    touched = 0
    for bf in files:
        if bf.name not in changes and bf.name not in inserts:
            continue
        data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
        touched += len(changes.get(bf.name, {})) + sum(len(v) for v in inserts.get(bf.name, {}).values())
        if args.write:
            open(bf.path, "wb").write(data)
    print(f"{touched} blocks changed, inserted or removed in {len(set(changes) | set(inserts))} files"
          f"{'' if args.write else ' (dry run)'}")
    if args.report:
        hdr = f"S1 construction rule, {len(plans)} tags (save {m.save['save']}).\n"
        open(os.path.expanduser(args.report), "w").write(s1_table(plans, infos, hdr))
    if args.json:
        import json
        json.dump({"plans": plans, "infos": infos}, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    return 0


def cmd_s2(args):
    from . import model as M
    from . import rules as R
    from . import cleanup as CL
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    save = os.path.expanduser(args.save)
    m = M.Model(M.load_save(save))
    goods = M.building_goods(save)
    ref = R.reference(os.path.expanduser(args.reference))
    C = CL.Cleanup(args.root, files, blame_rev=args.base)
    C.plan(ref)
    ch, ins, raw = C.changes()
    touched = 0
    for bf in files:
        if bf.name not in ch and bf.name not in ins and bf.name not in raw:
            continue
        data = E.emit_file(bf, ch.get(bf.name, {}), ins.get(bf.name, {}), raw.get(bf.name, []))
        touched += len(ch.get(bf.name, {})) + sum(len(v) for v in ins.get(bf.name, {}).values()) + len(raw.get(bf.name, []))
        if args.write:
            open(bf.path, "wb").write(data)
    print(f"{touched} blocks changed, inserted or removed in {len(set(ch) | set(ins) | set(raw))} files"
          f"{'' if args.write else ' (dry run)'}")
    for k, v in sorted(C.report.items()):
        print(f"  {k}: {len(v)}")
    res = CL.analyse(C, m, goods, ref, pack=os.path.expanduser(args.pack) if args.pack else None,
                     regions=os.path.expanduser(args.regions) if args.regions else None)
    w = res["world"]["oil"]
    print(f"  crude demand/supply {w[0] / w[1]:.2f} -> {w[2] / w[3]:.2f}; oil price {res['price'][0]:.1f} -> ~{res['price'][1]:.1f}")
    if args.report:
        hdr = f"S2 strip and legality (save {m.save['save']}).\n"
        open(os.path.expanduser(args.report), "w").write(CL.markdown(C, res, hdr))
    return 0


def cmd_slice(args):
    """S5 and S6: specs/<TAG>.tsv fitted by war_damaged.py (one machinery, the slice's tags and aims)."""
    from . import model as M
    from . import rules as R
    from . import war_damaged as W
    from . import cleanup as CL
    sl = args.cmd.upper()
    slice_tags, aims, title = W.SLICES[sl]
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    base_files = P.parse_all_at(args.root, args.save_rev)
    save = os.path.expanduser(args.save)
    m = M.Model(M.load_save(save))
    goods = M.building_goods(save)
    ref = R.reference(os.path.expanduser(args.reference))
    tags = args.tags.split(",") if args.tags else slice_tags
    specs = {t: W.load_spec(t) for t in tags}
    probe = M.state_labour(save) if args.calibrate else None
    wd = W.WarDamaged(args.root, files, m, ref, os.path.expanduser(args.pack), base_files, specs, W.load_geo(),
                      tags=tags, blame_rev=args.base, slice_name=sl, aims=aims, probe=probe,
                      pre_pack=os.path.expanduser(args.pre_pack) if args.pre_pack else None)
    before = {t: wd.predict(t) for t in tags}
    if args.calibrate:
        for t in tags:   # the probe ran the slice: "before" is the probe's own GDP
            before[t]["gdp"] = m.c[t]["gdp"]
    fixed_k = dict(x.split("=") for x in args.k.split(",")) if args.k else None
    for t in tags:
        if fixed_k is not None:
            wd.fix_tag(t, float(fixed_k.get(t, 1.0)))
        else:
            wd.fit_tag(t)
    wd.finish()
    after = {t: wd.predict(t) for t in tags}
    ch, ins, raw = wd.changes()
    # S1 re-run (judge plan: leave construction as S1 made it unless a tag's basis moves more than 25%)
    s1_rerun = {}
    if sl != "S5":
        C1 = R.Construction(args.root, files, m, ref, blame_rev=args.base)
        for t in tags:
            p0 = C1.plan(t)
            if p0.get("skip") or not p0.get("basis"):
                continue
            g1 = after[t]["gdp"] / 1e6
            b1 = min(ref[t]["target"] * W.aim_of(t, ref, aims), g1)
            p1 = C1.plan(t, gdp_pred=g1)
            # calibration: also re-run S1 where the probe's budget, scaled to the corrected GDP, is in deficit
            # (S1's affordability test then cuts the sector to what the country can pay)
            c = m.c[t]
            # tested at the probe's own income: the corrected GDP is a prediction, the deficit was measured
            deficit = args.calibrate and c["weekly_income"] < c["weekly_expenses"]
            basis0 = p0["basis"]
            if args.calibrate and wd.pre.get(t, {}).get("gdp"):
                # S1 sized on the 1946.10 save (the pre-pack), not on the probe
                basis0 = min(ref[t]["target"] * R.AIM.get(t, 0.75 if ref[t]["gdppc"] < R.LOW_GDPPC else 1.0),
                             wd.pre[t]["gdp"] / 1e6)
            if abs(b1 / basis0 - 1) <= 0.25 and not (deficit and p1["levels"] < p0["before_levels"]):
                continue
            c1, i1, info = C1.apply(t, p1)
            s1_rerun[t] = (p0, p1, info)
            for f, v in c1.items():
                ch.setdefault(f, {}).update(v)
            for f, v in i1.items():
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
    for t in tags:
        fi, a, b = wd.fit_info[t], after[t], before[t]
        print(f"  {t}: GDP {m.c[t]['gdp'] / 1e6:.1f} (save) -> {b['gdp'] / 1e6:.1f} ({'probe' if args.calibrate else 'before ' + sl}) -> {a['gdp'] / 1e6:.1f} "
              f"(aim {fi['aim'] / 1e6:.1f}, ratio {a['gdp'] / fi['aim']:.2f}, goal x{fi['step']}); k {fi['k']}{' CLAMPED ' + fi['clamped'] if fi['clamped'] else ''}{' ' + fi['labour'] if fi.get('labour') else ''}; "
              f"jobs freed {a['freed'] / 1e3:.0f}k new {a['new'] / 1e3:.0f}k refill {a['refilled'] / 1e3:.0f}k "
              f"subsistence {a['subs_fill'] / 1e3:.0f}k (room {a['subs_room'] / 1e3:.0f}k) unemployed {a['unemp'] / 1e3:.0f}k "
              f"({a['pp']:+.1f} pp)")
    for t, (p0, p1, info) in s1_rerun.items():
        print(f"  S1 re-run {t}: basis {p0['basis']:.1f} -> {p1['basis']:.1f}, levels {p0['levels']} -> {p1['levels']} "
              f"({p1['pm']}{', ' + p1['cut'] if p1.get('cut') else ''})")
    s2, prior, label = None, None, None
    if args.s2_base:
        s2files = P.parse_all_at(args.root, args.s2_base)
        C2 = CL.Cleanup(args.root, s2files, blame_rev=args.s2_base)
        C2.plan(ref)
        s2 = CL.analyse(C2, m, goods, ref)
        if getattr(args, "s2_tip", None) and not args.calibrate:
            prior = W.oil_increment_files(goods, P.parse_all_at(args.root, args.s2_tip), files)
            label = f"before {sl} (S2 and the slices since)"
    wd.s1_levels = {t: p1["levels"] for t, (p0, p1, info) in s1_rerun.items()}
    res = W.analyse_all(wd, goods, before, after, s2, prior=prior, before_label=label)
    res["s1_rerun"] = {t: {"basis": (p0["basis"], p1["basis"]), "levels": (p0["levels"], p1["levels"]), "pm": p1["pm"],
                           "cut": p1.get("cut"), "states": info.get("states"), "cost": p1.get("weekly_cost")}
                       for t, (p0, p1, info) in s1_rerun.items()}
    if args.report:
        open(os.path.expanduser(args.report), "w").write(W.markdown(wd, res, f"{sl} {title} (save {m.save['save']}).\n"))
    if args.json:
        import json
        json.dump(res, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    w = res.get("world")
    if w:
        print(f"  world crude D/S {w['crude'][0]:.2f} -> {w['crude'][1]:.2f}; fuel S/D (buildings + ~15k pops) "
              f"{w['fuel'][0]:.2f} -> {w['fuel'][1]:.2f}; oil price ~{w['price'][0]:.1f} -> ~{w['price'][1]:.1f}")
    return 0


def cmd_s9(args):
    from . import latam_mena as LM
    return LM.run(args, P, E)
def cmd_s10(args):
    from . import model as M
    from . import rules as R
    from . import war_damaged as W
    from . import africa as A
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    base_files = P.parse_all_at(args.root, args.save_rev)
    save = os.path.expanduser(args.save)
    m = M.Model(M.load_save(save))
    goods = M.building_goods(save)
    ref = R.reference(os.path.expanduser(args.reference))
    tags = args.tags.split(",") if args.tags else A.TAGS
    specs = {t: W.load_spec(t) for t in tags}
    af = A.Africa(args.root, files, m, ref, os.path.expanduser(args.pack), base_files, specs, tags=tags,
                  blame_rev=args.base)
    before = {t: af.predict(t) for t in tags}
    for t in tags:
        af.fit_tag(t)
    af.finish()
    after = {t: af.predict(t) for t in tags}
    ch, ins, raw = af.changes()
    ch1, ins1, s1info = A.s1_rerun(af, after)
    for f, v in ch1.items():
        ch.setdefault(f, {}).update(v)
    for f, v in ins1.items():
        for ci, items in v.items():
            ins.setdefault(f, {}).setdefault(ci, []).extend(items)
    for t, (p, info) in s1info.items():
        print(f"  S1 re-run {t}: basis {p['basis']:.1f}, {p['levels']} levels {p['pm']}"
              f"{' (unchanged)' if info.get('unchanged') else ''}")
    touched = 0
    for bf in files:
        if bf.name not in ch and bf.name not in ins and bf.name not in raw:
            continue
        data = E.emit_file(bf, ch.get(bf.name, {}), ins.get(bf.name, {}), raw.get(bf.name, []))
        touched += len(ch.get(bf.name, {})) + sum(len(v) for v in ins.get(bf.name, {}).values()) + len(raw.get(bf.name, []))
        if args.write:
            open(bf.path, "wb").write(data)
    print(f"{touched} blocks changed, inserted or removed in {len(set(ch) | set(ins) | set(raw))} files"
          f"{'' if args.write else ' (dry run)'}")
    for t in tags:
        fi, a, b = af.fit_info[t], after[t], before[t]
        print(f"  {t}: GDP {m.c[t]['gdp'] / 1e6:.2f} (save) -> {b['gdp'] / 1e6:.2f} (before) -> {a['gdp'] / 1e6:.2f} "
              f"(aim {fi['aim'] / 1e6:.2f}, ratio {a['gdp'] / fi['aim']:.2f}, target {a['gdp'] / 1e6 / ref[t]['target']:.2f}); "
              f"k {fi['k']}{' CLAMPED ' + fi['clamped'] if fi['clamped'] else ''}; jobs freed {a['freed'] / 1e3:.0f}k "
              f"new {a['new'] / 1e3:.0f}k unemployed {a['unemp'] / 1e3:.0f}k ({a['pp']:+.1f} pp)")
    res = A.analyse(af, goods, before, after)
    res["s1_rerun"] = {t: {"basis": p["basis"], "levels": p["levels"], "pm": p["pm"], "unchanged": bool(i.get("unchanged"))}
                       for t, (p, i) in s1info.items()}
    for g, x in res["goods"].items():
        if x["d_supply"]:
            print(f"  {g}: supply {x['supply']:.0f} {x['d_supply']:+.0f}; price {x['price']:.2f} -> fixed "
                  f"{x['fixed'] if x['fixed'] is None else round(x['fixed'], 2)} pooled "
                  f"{x['pooled'] if x['pooled'] is None else round(x['pooled'], 2)}")
    if args.report:
        open(os.path.expanduser(args.report), "w").write(A.markdown(af, res, f"S10 Sub-Saharan Africa (save {m.save['save']}).\n"))
    if args.json:
        import json
        json.dump(res, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
def cmd_fleets(args):
    from . import fleets as FL
    files = P.parse_all(args.root)
    nav, bas, nam = FL.load_inputs(args.navies, args.bases, args.names)
    summary = FL._tsv(args.summary)
    F = FL.Fleets(args.root, files, nav, bas, nam, summary, FL.load_s1(args.s1_json), os.path.expanduser(args.vanilla),
                  blame_rev=args.blame_rev)
    F.validate()
    plans = F.plan()
    changes, inserts, info = F.na_changes(plans)
    for e in F.errors:
        print("ERROR:", e)
    for w in F.warnings:
        print("warning:", w)
    if F.errors:
        return 1
    forms = F.formations(plans)
    touched = 0
    for bf in files:
        if bf.name not in changes and bf.name not in inserts:
            continue
        data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
        touched += len(changes.get(bf.name, {})) + sum(len(v) for v in inserts.get(bf.name, {}).values())
        if args.write:
            open(bf.path, "wb").write(data)
    if args.write:
        for name, text in forms.items():
            FL.write_bom(os.path.join(args.root, FL.OUT_DIR, name), text)
        FL.write_bom(os.path.join(args.root, FL.LOC), F.loc(plans))
    if args.update_navies:
        FL.write_navies(args.navies, F.update_navies(plans))
    ships = sum(sum(p["game"].values()) for p in plans.values())
    print(f"{len(plans)} navies, {ships} ships in {len(forms)} files; naval administration: {touched} blocks changed, "
          f"inserted or removed{'' if args.write else ' (dry run)'}")
    if args.report:
        from .report import s3_tables
        open(os.path.expanduser(args.report), "w").write(s3_tables(plans, info, F))
    if args.json:
        import json
        json.dump({"plans": plans, "na": info}, open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    return 0


def cmd_s4(args):
    from . import armies as A
    from . import rules as R
    # --base REF: regenerate from the buildings files as committed at REF (blame at REF too)
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    rows = A._tsv(args.armies)
    ref = R.reference(os.path.expanduser(args.reference))
    S = A.Armies(args.root, files, rows, args.data, ref, os.path.expanduser(args.vanilla),
                  blame_rev=args.base or args.blame_rev, floor_data=args.floor_data)
    plans = S.plan()
    S.validate(plans)
    changes, inserts = S.changes(plans)
    for e in S.errors:
        print("ERROR:", e)
    for w in S.warnings:
        print("warning:", w)
    if S.errors:
        return 1
    forms = S.formations(plans)
    touched = 0
    for bf in files:
        if bf.name not in changes and bf.name not in inserts:
            continue
        data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
        touched += len(changes.get(bf.name, {})) + sum(len(v) for v in inserts.get(bf.name, {}).values())
        if args.write:
            open(bf.path, "wb").write(data)
    if args.write:
        for name, text in forms.items():
            A.write_bom(os.path.join(args.root, A.OUT_DIR, name), text)
    if args.update_armies:
        A.write_armies(args.armies, S.update_rows(plans))
    lv = sum(p.get("levels", 0) for p in plans.values())
    print(f"{len(plans)} tags, {lv} barracks levels after S4; {touched} barracks blocks changed, inserted or removed"
          f" in {len(set(changes) | set(inserts))} files; {len(forms)} formation files"
          f"{'' if args.write else ' (dry run)'}")
    if args.report:
        from .report import s4_tables
        open(os.path.expanduser(args.report), "w").write(s4_tables(plans, S))
    if args.json:
        import json
        json.dump({t: {k: v for k, v in p.items() if k not in ("movable",)} for t, p in plans.items()},
                  open(os.path.expanduser(args.json), "w"), indent=1, default=str)
    return 0



def cmd_s13_pred(args):
    from . import resize as RZ
    return RZ.build_pred(args)


def cmd_s13_set(args):
    from . import resize as RZ
    if args.set is None:
        args.set = RZ.SET_FILE
    return RZ.cmd_set(args)


def cmd_s13(args):
    from . import resize as RZ
    return RZ.cmd_resize(args)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="start_history", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("rows")
    g = sub.add_parser("gates")
    g.add_argument("--save", required=True)
    g.add_argument("--splits", type=int, default=20)
    g.add_argument("--before")
    g.add_argument("--after")
    s = sub.add_parser("s1")
    s.add_argument("--save", required=True)
    s.add_argument("--reference", required=True)
    s.add_argument("--write", action="store_true")
    s.add_argument("--base", help="git ref to regenerate from (default: the working tree)")
    s.add_argument("--report")
    s.add_argument("--json")
    s2 = sub.add_parser("s2")
    s2.add_argument("--save", required=True)
    s2.add_argument("--reference", required=True)
    s2.add_argument("--write", action="store_true")
    s2.add_argument("--base", help="git ref to regenerate from (default: the working tree)")
    s2.add_argument("--pack", help="start-audit data pack directory (<TAG>.json: staffing, labour force)")
    s2.add_argument("--regions", help="region file: lines 'region: TAG TAG ...'")
    s2.add_argument("--report")
    s5 = sub.add_parser("s5")
    s5.add_argument("--save", required=True)
    s5.add_argument("--reference", required=True)
    s5.add_argument("--pack", required=True, help="start-audit data pack directory (<TAG>.json: staffing, labour force)")
    s5.add_argument("--save-rev", required=True, help="git ref of the buildings history the save ran on (the model's base)")
    s5.add_argument("--base", help="git ref to regenerate from (default: the working tree)")
    s5.add_argument("--s2-base", help="git ref S2 was generated from (for S2's world oil balance, S5's baseline)")
    s5.add_argument("--tags")
    s5.add_argument("--k", help="TAG=k,...: the probe correction k' = k x aim / actual, applied without refitting")
    s5.add_argument("--calibrate", action="store_true", help="SAVE is a probe of the slice: per-state labour from it, absorb rows")
    s5.add_argument("--pre-pack", help="pack of the pre-slice save (unemployment rate before the slice)")
    s5.add_argument("--write", action="store_true")
    s5.add_argument("--report")
    s5.add_argument("--json")
    s6 = sub.add_parser("s6")
    for a in s5._actions[1:]:
        s6._add_action(a)
    s6.add_argument("--s2-tip", help="S2's final commit: the history change from it to the base is added to S2's world oil balance")
    s7 = sub.add_parser("s7")
    for a in ("--save", "--reference", "--pack", "--save-rev"):
        s7.add_argument(a, required=True)
    for a in ("--base", "--s2-base", "--tags", "--report", "--json"):
        s7.add_argument(a)
    s7.add_argument("--write", action="store_true")
    s8 = sub.add_parser("s8")
    for a in ("--save", "--reference", "--pack", "--save-rev"):
        s8.add_argument(a, required=True)
    for a in ("--base", "--s2-base", "--tags", "--report", "--json", "--pre-pack"):
        s8.add_argument(a)
    s8.add_argument("--k", help="TAG=k,...: the probe correction k' = k x aim / actual, applied without refitting")
    s8.add_argument("--calibrate", action="store_true", help="SAVE is a probe of the slice")
    s8.add_argument("--write", action="store_true")
    s9 = sub.add_parser("s9")
    s9.add_argument("--save", required=True)
    s9.add_argument("--reference", required=True)
    s9.add_argument("--pack", required=True, help="start-audit data pack directory")
    s9.add_argument("--save-rev", required=True, help="git ref of the buildings history the save ran on")
    s9.add_argument("--base", help="git ref to regenerate from (default: the working tree)")
    s9.add_argument("--s2-base", help="git ref S2 was generated from (S2's world oil balance)")
    s9.add_argument("--s2-head", help="S2's own commit: what landed after it (S5...) is the level change to the tree")
    s9.add_argument("--tags")
    s9.add_argument("--write", action="store_true")
    s9.add_argument("--report")
    s9.add_argument("--json")
    s10 = sub.add_parser("s10")
    s10.add_argument("--save", required=True)
    s10.add_argument("--reference", required=True)
    s10.add_argument("--pack", required=True, help="start-audit data pack directory")
    s10.add_argument("--save-rev", required=True, help="git ref of the buildings history the save ran on")
    s10.add_argument("--base", help="git ref to regenerate from (default: the working tree)")
    s10.add_argument("--tags")
    s10.add_argument("--write", action="store_true")
    s10.add_argument("--report")
    s10.add_argument("--json")
    f = sub.add_parser("fleets")
    f.add_argument("--navies", required=True)
    f.add_argument("--bases", required=True)
    f.add_argument("--names", required=True)
    f.add_argument("--summary", required=True, help="start-audit data/summary.tsv (1946.10 save)")
    f.add_argument("--s1-json", help="s1 --json output: surplus left after S1 construction")
    f.add_argument("--vanilla", default="~/forge/vanilla/game", help="vanilla game folder (strategic regions)")
    f.add_argument("--blame-rev", help="blame the buildings files at this commit, e.g. the slice's base when the "
                   "working tree was reset to it for a regeneration")
    f.add_argument("--write", action="store_true")
    f.add_argument("--update-navies", action="store_true", help="fill game_type/game_count in the navies TSV")
    f.add_argument("--report")
    f.add_argument("--json")
    a4 = sub.add_parser("s4")
    a4.add_argument("--armies", required=True, help="start-audit gen/armies.tsv")
    a4.add_argument("--data", required=True, help="start-audit data/ (1946.10 save data pack)")
    a4.add_argument("--reference", required=True)
    a4.add_argument("--vanilla", default="~/.steam/steam/steamapps/common/Victoria 3/game",
                    help="vanilla game folder (strategic regions); default: the Steam install on Linux")
    a4.add_argument("--base", help="git ref to regenerate from (default: the working tree), e.g. the slice's base")
    a4.add_argument("--blame-rev", help="blame the buildings files at this commit (for a regeneration on a reset tree)")
    a4.add_argument("--floor-data", help="the integrated probe's data pack (summary.tsv): income and GDP ranks for the "
                    "start-force floor cap")
    a4.add_argument("--write", action="store_true")
    a4.add_argument("--update-armies", action="store_true", help="fill target_levels and units in the armies TSV")
    a4.add_argument("--report")
    a4.add_argument("--json")
    p13 = sub.add_parser("s13-pred")
    for a in ("--save", "--reference", "--sources", "--out"):
        p13.add_argument(a, required=True)
    for a in ("--measured", "--s10-probe", "--since", "--base"):
        p13.add_argument(a)
    q13 = sub.add_parser("s13-set")
    q13.add_argument("--set", default=None)
    q13.add_argument("--base")
    q13.add_argument("--write", action="store_true")
    r13 = sub.add_parser("s13")
    for a in ("--pred", "--save", "--reference", "--data", "--pred-data", "--armies", "--navies", "--bases", "--names"):
        r13.add_argument(a, required=True)
    r13.add_argument("--vanilla", default="~/.steam/steam/steamapps/common/Victoria 3/game")
    r13.add_argument("--base")
    r13.add_argument("--floor-data", help="the integrated probe's data pack, for S4's start-force floor cap")
    r13.add_argument("--write", action="store_true")
    r13.add_argument("--json")
    cn = sub.add_parser("concessions")
    cn.add_argument("--set", default=None, help="concessions_1946.tsv: host, state, building, owners, source")
    cn.add_argument("--write", action="store_true")
    cp = sub.add_parser("companies")
    cp.add_argument("--set", default=None, help="companies.tsv: tag, company, state, building, levels, source")
    cp.add_argument("--base")
    cp.add_argument("--write", action="store_true")
    gp = sub.add_parser("gaps")
    gp.add_argument("--table")
    gp.add_argument("--write", action="store_true")
    ow = sub.add_parser("ownership")
    ow.add_argument("--only", choices=("industry", "land"), help="industry, or farms and plantations; default both")
    ow.add_argument("--save", help="a first-year debug save: report bureaucracy and budget effects")
    ow.add_argument("--report")
    ow.add_argument("--write", action="store_true")
    me = sub.add_parser("methods")
    me.add_argument("--table")
    me.add_argument("--write", action="store_true")
    wk = sub.add_parser("workforce")
    wk.add_argument("--measure", metavar="SAVE", help="write the table from a save of 1 January 1946")
    wk.add_argument("--save-rev", default="HEAD", help="the commit the save was made with (its bonuses)")
    wk.add_argument("--table")
    wk.add_argument("--prices", metavar="SAVE", help="take the markets from this later save of the same start")
    wk.add_argument("--markets", help="the market table (default workforce_markets_1946.tsv)")
    wk.add_argument("--slack", type=float, default=0.03)
    wk.add_argument("--undo", action="store_true", help="give every level back")
    wk.add_argument("--write", action="store_true")
    wk.add_argument("--report")
    sa = sub.add_parser("start-admin")
    sa.add_argument("--save", required=True, help="1946 start save (first autosave, debug text)")
    sa.add_argument("--later", help="a first-year save of the same build: its admin input shortages count too")
    sa.add_argument("--save-has-provision", action="store_true",
                    help="the save was made with this rule's offices in the history: add to them")
    sa.add_argument("--report", help="per-country TSV")
    sa.add_argument("--write", action="store_true")
    dv = sub.add_parser("devastation")
    dv.add_argument("--probe", required=True, help="the integrated probe's 1946.9.1 save (decompressed)")
    dv.add_argument("--pre-ref", required=True, help="the commit before the slices (CWP2 base), for the levels the slices cut")
    for a in ("--base", "--report", "--json"):
        dv.add_argument(a)
    dv.add_argument("--write", action="store_true")
    sh = sub.add_parser("shares")
    sh.add_argument("--table", default=None, help="shares_1946.tsv: real 1946 hydro, arc-steel and gas shares")
    for a in ("--base", "--report"):
        sh.add_argument(a)
    sh.add_argument("--write", action="store_true")
    bl = sub.add_parser("balance")
    bl.add_argument("--save", help="debug-mode 1946 new-game save (plain text)")
    bl.add_argument("--save-rev", help="the commit whose history and recipes the save was made from")
    bl.add_argument("--measure", help="read this save only: producer prices and implied supply/demand")
    bl.add_argument("--band", default="0.9,1.1")
    bl.add_argument("--goods", help="limit the rule, the market fill included, to these goods (comma-separated)")
    bl.add_argument("--clamp-rev", help="the history the 0.5-2x clamp is measured from (fixed across reruns, e.g. "
                    "the CWP2 commit before shares and balance); default --save-rev")
    for a in ("--base", "--report", "--json"):
        bl.add_argument(a)
    bl.add_argument("--no-fill", action="store_true", help="skip rule 5, the market fill (balance.py docstring)")
    bl.add_argument("--write", action="store_true")
    tr = sub.add_parser("trade")
    tr.add_argument("--save", required=True, help="debug-mode 1946 new-game save (plain text)")
    tr.add_argument("--base", help="the history before this rule (required)")
    tr.add_argument("--transit", help="trade_transit.tsv")
    tr.add_argument("--report")
    tr.add_argument("--json")
    tr.add_argument("--write", action="store_true")
    sub.add_parser("caps")
    fu = sub.add_parser("funding")
    fu.add_argument("--measure", help="read this debug-mode save and write the table (urban-center and bank levels)")
    fu.add_argument("--table", default=None, help="funding_uc_1946.tsv: urban-center levels by method per country")
    fu.add_argument("--band", default="0.9,1.1")
    fu.add_argument("--uc-throughput", type=float, default=1.245, help="urban-center throughput at full staffing")
    fu.add_argument("--bank-throughput", type=float, default=1.03)
    fu.add_argument("--save-rev", help="with --measure: the commit the save was made from (its recipes and history)")
    fu.add_argument("--assume-own-market", action="store_true",
                    help="with --measure: when the save gives no market membership, write every country as its own market")
    fu.add_argument("--force", action="store_true",
                    help="run although static urbanization moved more than 10%% since the table's commit; with "
                    "--measure: write although the save's bank levels are more than 15%% from the history at --save-rev")
    for a in ("--base", "--report"):
        fu.add_argument(a)
    fu.add_argument("--write", action="store_true")
    rf = sub.add_parser("refill")
    rf.add_argument("--measure", action="store_true", help="read SAVE and CTL and write the table")
    rf.add_argument("--save", help="with --measure: debug-mode save of --save-rev (plain text or .zst)")
    rf.add_argument("--save-rev", help="with --measure: the commit the save was made from")
    rf.add_argument("--control", help="with --measure: the control save (plain text or .zst)")
    rf.add_argument("--control-rev", help="with --measure: the commit the control was made from")
    rf.add_argument("--table", default=None, help="refill_1946.tsv: shortfall per state and start owner")
    rf.add_argument("--provisional", action="store_true", help="with --measure: mark the table PROVISIONAL")
    rf.add_argument("--force", action="store_true",
                    help="with --measure: write although the save's (or control's) eligible levels are more than 15%% from "
                    "REV's (CREV's) history, summed over owners")
    rf.add_argument("--state-cap", type=float, default=0.25, help="a state grows by at most this share of its "
                    "eligible employment")
    rf.add_argument("--block-cap", type=float, default=0.5, help="a block grows by at most this share of its levels "
                    "(at least 1)")
    rf.add_argument("--cap-scale", type=float, default=4.0, help="need-scaled caps: where a state's target is a "
                    "larger share of its eligible employment than --state-cap, the state cap rises to the target (at "
                    "most this factor x --state-cap) and that state's block caps to this factor x --block-cap "
                    "(1 = fixed caps)")
    rf.add_argument("--band", default="0.9,1.1")
    rf.add_argument("--majors", help="countries the report's majors table lists (default: none)")
    for a in ("--report", "--json"):
        rf.add_argument(a)
    rf.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "refill":
        from . import refill
        return refill.cmd_refill(args)
    if args.cmd == "funding":
        from . import funding
        return funding.cmd_funding(args)
    if args.cmd == "trade":
        from . import trade
        return trade.cmd_trade(args)
    if args.cmd == "caps":
        from . import balance
        return 1 if balance.cap_check(args.root) else 0
    if args.cmd == "balance":
        from . import balance
        return balance.cmd_balance(args)
    if args.cmd == "shares":
        from . import shares
        return shares.cmd_shares(args)
    if args.cmd == "gaps":
        from . import gaps
        return gaps.cmd_gaps(args)
    if args.cmd == "methods":
        from . import methods
        return methods.cmd_methods(args)
    if args.cmd == "workforce":
        from . import workforce
        return workforce.cmd_workforce(args)
    if args.cmd == "start-admin":
        from . import start_admin
        return start_admin.cmd_start_admin(args)
    if args.cmd == "concessions":
        from . import concessions
        return concessions.cmd_concessions(args)
    if args.cmd == "ownership":
        from . import ownership
        return ownership.cmd_ownership(args)
    if args.cmd == "companies":
        from . import companies
        return companies.cmd_companies(args)
    if args.cmd == "devastation":
        from . import devastation
        return devastation.cmd_devastation(args)
    if args.cmd == "s8":
        from . import asia
        return asia.run(args)
    if args.cmd == "s7":
        from . import east_europe
        return east_europe.run(args)
    return {"check": cmd_check, "rows": cmd_rows, "gates": cmd_gates, "s1": cmd_s1, "s2": cmd_s2,
            "s5": cmd_slice, "s6": cmd_slice, "s9": cmd_s9, "s10": cmd_s10, "fleets": cmd_fleets, "s4": cmd_s4,
            "s13-pred": cmd_s13_pred, "s13-set": cmd_s13_set, "s13": cmd_s13}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
