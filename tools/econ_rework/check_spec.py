#!/usr/bin/env python3
"""Check economy-spec.json on its own or against a mod/vanilla directory.

Usage:
    python3 check_spec.py economy-spec.json [--mod <CWP-Main>] [--vanilla <Victoria 3/game>]

Checks:
- Unknown goods, goods with no maker or buyer
- Missing PMGs or PMs
- Any PM combination pushing a job type below zero
- Backwards goods-producing ladder steps (later rung earns less VA at >= jobs, skipping known feedstock choices)
- Negative net-value methods (both with outputs and input-only/modifier PMs, for review)
- Icon file existence (when --mod is passed)
"""
import argparse, json, pathlib, sys

FEEDSTOCK_EXCEPTIONS = {
    ("pm_early_steelmaking", "pm_early_electric_arc_furnaces"),
    ("pm_basic_oxygen_steelmaking", "pm_advanced_electric_arc_furnaces"),
    ("pm_coal_fired_plant", "pm_crude_oil_fired_plant"),
}

NON_LADDER_PREFIXES = (
    "pmg_serfdom_",
    "pmg_secondary_",
    "pmg_mine_environment",
    "pmg_mine_exploration",
    "pmg_automation",
    "pmg_trade_quantity",
    "pmg_base_building_construction",
    "pmg_base_university",
    "pmg_university_",
    "pmg_admin_",
    "pmg_cwp_econ_hq",
    "pmg_propulsion_",
    "pmg_leading_edge_model",
    "pmg_semiconductor_works_model",
    "pmg_retail_scale",
    "pmg_media_control",
    "pmg_banking_model",
    "pmg_campus_model",
    "pmg_housing_tenure",
    "pmg_farm_org",
)


def resolve_icon(p_str, kind):
    if not p_str:
        return ""
    if p_str.endswith(".dds"):
        return p_str if p_str.startswith("gfx") else "gfx/interface/icons/" + p_str
    p_str = p_str.split(" (")[0].strip()
    if not p_str:
        return ""
    if p_str.startswith("building: "):
        return "gfx/interface/icons/building_icons/" + p_str[10:] + ".dds"
    if p_str.startswith("goods: "):
        return "gfx/interface/icons/goods_icons/" + p_str[7:] + ".dds"
    return f"gfx/interface/icons/{kind}/{p_str}.dds"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--mod", type=pathlib.Path, default=None)
    ap.add_argument("--vanilla", type=pathlib.Path, default=None)
    args = ap.parse_args()

    D = json.loads(pathlib.Path(args.spec).read_text(encoding="utf-8"))
    G = D["goods"]
    P = D["production_methods"]
    R = D["production_method_groups"]
    B = D["buildings"]
    bad = 0

    def say(kind, *a):
        nonlocal bad
        bad += 1
        print(f"ERROR [{kind}]:", *a)

    made, used = set(), set()
    for k, q in P.items():
        for g, v in list(q["inputs"].items()) + list(q["outputs"].items()):
            if g not in G:
                say("unknown good", k, g)
        made |= {g for g, v in q["outputs"].items() if v > 0}
        used |= {g for g, v in q["inputs"].items() if v > 0}

    for g in G:
        if g not in made:
            say("no maker", g)
    bought_by_people_or_armies = {
        "ammunition", "artillery", "military_aircraft", "tanks",
        "clothes", "furniture", "coffee", "tea", "tobacco", "wine",
        "fruit", "gold", "tourism", "housing", "media",
    }
    for g in G:
        if g not in used | bought_by_people_or_armies:
            say("no buyer", g)

    for b, x in B.items():
        gs = []
        for g in x["production_method_groups"]:
            if g not in R:
                say("missing group", b, g)
                continue
            ms = list(R[g]["production_methods"])
            for p in ms:
                if p not in P:
                    say("missing method", g, p)
            gs.append([P[p] for p in ms if p in P])
        for t in {t for ms in gs for q in ms for t in q["jobs"]}:
            low = sum(min(q["jobs"].get(t, 0) for q in ms) for ms in gs if ms)
            if low < 0:
                say("jobs below zero", b, t, low)

    value = lambda d: sum(G[g]["cost"] * v for g, v in d.items())

    # Check backwards ladder steps on goods-producing / value-adding ladders
    for g, grp in R.items():
        if any(g.startswith(pref) for pref in NON_LADDER_PREFIXES):
            continue
        pms = [p for p in grp["production_methods"] if p in P]
        for prev_k, curr_k in zip(pms, pms[1:]):
            if (prev_k, curr_k) in FEEDSTOCK_EXCEPTIONS:
                continue
            pq, cq = P[prev_k], P[curr_k]
            if not (pq["outputs"] or any(v < 0 for v in pq["inputs"].values())):
                continue
            if not (cq["outputs"] or any(v < 0 for v in cq["inputs"].values())):
                continue
            pva = value(pq["outputs"]) - value(pq["inputs"])
            cva = value(cq["outputs"]) - value(cq["inputs"])
            pjobs = sum(pq["jobs"].values())
            cjobs = sum(cq["jobs"].values())
            if cva < pva and cjobs >= pjobs:
                say("backwards ladder", g, f"{prev_k} (VA {pva:.0f}, jobs {pjobs}) -> {curr_k} (VA {cva:.0f}, jobs {cjobs})")

    # Icon existence check if --mod is passed
    if args.mod:
        def exists(rel):
            if not rel:
                return True
            if (args.mod / rel).exists():
                return True
            if args.vanilla and (args.vanilla / rel).exists():
                return True
            return False

        for b, x in B.items():
            ic = resolve_icon(x.get("icon") or "", "building_icons")
            if not exists(ic):
                say("missing building icon", b, ic)
        for g, x in R.items():
            ic = resolve_icon(x.get("icon") or "", "production_method_icons")
            if not exists(ic):
                say("missing pmg icon", g, ic)
        for k, q in P.items():
            ic = resolve_icon(q.get("icon") or "", "production_method_icons")
            if not exists(ic):
                say("missing pm icon", k, ic)

    lose_with_out = [
        (k, round(value(q["outputs"]) - value(q["inputs"])))
        for k, q in P.items()
        if q["outputs"] and value(q["outputs"]) < value(q["inputs"])
    ]
    lose_no_out = [
        (k, round(value(q["outputs"]) - value(q["inputs"])))
        for k, q in P.items()
        if (not q["outputs"]) and q["inputs"] and value(q["outputs"]) < value(q["inputs"])
    ]

    print(f"{len(B)} buildings, {len(R)} groups, {len(P)} methods, {len(G)} goods")
    print(f"Negative VA with outputs ({len(lose_with_out)}): {lose_with_out}")
    print(f"Negative VA input-only / modifier PMs ({len(lose_no_out)}): review via --verbose or CSV")
    print("problems:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
