"""Reports: the S1 construction table (per country before/after) and the S0 gate results."""
from __future__ import annotations


def _pm(d):
    short = {"pm_brick_wood_construction": "brick", "pm_steel_framed_construction": "steel",
             "pm_prefabricated_construction": "prefab"}
    return " + ".join(f"{v:g} {short.get(k, k)}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])) or "-"


def s1_table(plans: list, infos: dict, header: str = "") -> str:
    out = [header] if header else []
    out.append("| tag | GDP pred £M | target £M | basis £M | k | levels before | PM before | points before | "
               "levels after | PM after | points after | cost £k/wk | % income | cut / note |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for p in sorted(plans, key=lambda p: -(p.get("gdp_pred") or 0)):
        inf = infos.get(p["tag"], {})
        if p.get("skip"):
            out.append(f"| {p['tag']} | | {p['target']:.1f} | | | {p['before_levels']} | {_pm(p['before_pms'])} | "
                       f"{p['before_points']:g} | {p['before_levels']} | | | | | {'; '.join(p['notes'])} |")
            continue
        after = inf.get("after_levels", p["levels"])
        locked_pts = inf.get("locked_points", 0)
        pts = (after - inf.get("locked_levels", 0)) * (2 if p["pm"].startswith("pm_steel") else 1) + locked_pts
        notes = []
        if p.get("cut"):
            notes.append(f"cut {p['cut']}")
        if inf.get("locked"):
            notes.append("locked rows kept: " + ", ".join(inf["locked"]))
        if inf.get("removed"):
            notes.append("blocks removed: " + ", ".join(inf["removed"]))
        if inf.get("unplaced"):
            notes.append(f"{inf['unplaced']} levels found no state (caps)")
        if p["basis"] < 4:
            notes.append("basis under £4M: 0 levels")
        notes.append(p["pm_why"])
        cost = after * p["cost_level"]
        pct = f"{100 * cost / p['income']:.1f}" if p.get("income") else ""
        out.append(f"| {p['tag']} | {p['gdp_pred']:.1f} | {p['target']:.1f} | {p['basis']:.1f} | {p['k']} | "
                   f"{p['before_levels']} | {_pm(p['before_pms'])} | {p['before_points']:g} | {after} | "
                   f"{p['pm'].replace('pm_', '').replace('_construction', '')} | {pts} | "
                   f"{cost / 1e3:.1f} | {pct} | {'; '.join(notes)} |")
    return "\n".join(out) + "\n"


_SHORT = {"ship_type_fleet_carrier": "CV", "ship_type_escort_carrier": "CVE", "ship_type_battleship": "BB",
          "ship_type_battlecruiser": "BC", "ship_type_cruiser": "CR", "ship_type_destroyer": "DD",
          "ship_type_frigate": "FF", "ship_type_corvette": "CO", "ship_type_diesel_electric_submarine": "SS",
          "ship_type_landing_ship": "LS", "ship_type_troopship": "AP", "ship_type_underway_replenishment_ship": "AO"}


def _ships(d):
    order = list(_SHORT)
    return " ".join(f"{_SHORT.get(k, k)} {v}" for k, v in sorted(d.items(), key=lambda kv: order.index(kv[0])
                                                                 if kv[0] in order else 99) if v) or "-"


def s3_tables(plans: dict, na: dict, F) -> str:
    """S3: fleets per country (real, at ratio, after cuts, upkeep) and naval administration before/after."""
    out = ["| tag | real (eligible) | at ratio | game | cuts | crew | upkeep £k/wk at sea (docked) | tier | % GDP | "
           "% surplus | cap £k/wk | constr. maint. pts/wk |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, p in sorted(plans.items(), key=lambda kv: -kv[1]["gdp"]):
        real = " ".join(f"{k} {v}" for k, v in p["real"].items())
        cuts = _ships(p["cuts"]) if p["cuts"] else ""
        pg = f"{100 * p['pct_gdp']:.2f}" if p["pct_gdp"] is not None else ""
        ps = f"{100 * p['pct_surplus']:.1f}" if p["pct_surplus"] is not None else "surplus <= 0"
        out.append(f"| {t} | {real} | {_ships(p['want'])} | {_ships(p['game'])} | {cuts} | {p['crew'] / 1e3:.1f}k | "
                   f"{p['upkeep_sea'] / 1e3:.1f} ({p['upkeep_docked'] / 1e3:.1f}) | x{p['mult']} {p['tier']} | {pg} | {ps} | "
                   f"{p['cap'] / 1e3:.1f} | {p['constr_maint']:.1f} |")
    out += ["", "Fleets:", ""]
    for t, p in sorted(plans.items(), key=lambda kv: -kv[1]["gdp"]):
        for f in p["fleets"]:
            if p["per_fleet"][f]:
                out.append(f"- {t} `{f}` ({p['hq'][f]}): {_ships(p['per_fleet'][f])}")
    out += ["", "| tag | naval administration before | after | target | locked / notes |", "|---|---|---|---|---|"]
    for t, i in sorted(na.items(), key=lambda kv: -sum(kv[1]["before"].values())):
        b, a = sum(i["before"].values()), sum(i["after"].values())
        if b == a and i["before"] == i["after"]:
            continue
        bs = ", ".join(f"{s.replace('STATE_', '')} {n}" for s, n in sorted(i["before"].items(), key=lambda kv: -kv[1]))
        as_ = ", ".join(f"{s.replace('STATE_', '')} {n}" for s, n in sorted(i["after"].items(), key=lambda kv: -kv[1]))
        out.append(f"| {t} | {b}: {bs} | {a}: {as_ or '-'} | {i['target']} | {'; '.join(i['notes'])} |")
def s4_tables(plans: dict, S) -> str:
    """Per-country S4 table: real force, target, after cap, cost shares, unit mix, cuts and notes."""
    short = {"infantry_brigade": "inf", "armored_brigade": "armd", "mechanized_brigade": "mech",
             "wartime_artillery": "art", "wartime_aircraft": "air", "asymmetrical_forces": "irr"}
    out = ["| tag | real Jan 1946 | real Jul 1947 | persisted | target | before | after | cost tier | cost/wk £k | "
           "% basis GDP | % income | cap | floor est £k (% probe income) | mix | notes |", "|" + "---|" * 15]
    order = sorted(plans.values(), key=lambda p: (-(p.get("levels") or 0), p["tag"]))
    for p in order:
        r = p["row"]
        if p.get("locked_tag"):
            out.append(f"| {p['tag']} | | | | locked | {p['before']} | {p['levels']} | | | | | | {_floor(p)} | | "
                       f"{r['source']}{'; floor test fails' if p.get('floor_ok') is False else ''} |")
            continue
        if not p["before"] and not p["levels"] and not p["target"]:
            continue
        mix = " ".join(f"{short[t.replace('combat_unit_type_', '')]} {n}" for t, n in p["units"].items())
        notes = list(p["notes"])
        if p.get("cut"):
            notes.append("cut " + p["cut"])
        if p["locked_levels"] or p["theatre_levels"]:
            notes.append(f"locked rows kept: {p['locked_levels']} + {p['theatre_levels']} theatre")
        if p["levels"] and p.get("floor_ok") is False:
            notes.append("floor test fails (estimate > 27% of probe income)")
        pg = f"{p['pct_gdp']:.1%}" if p.get("pct_gdp") is not None else "-"
        pi = f"{p['pct_income']:.1%}" if p.get("pct_income") is not None else "-"
        cap = f"{p['gdp_share']:.0%} GDP / 30% inc" if p.get("cap") is not None else "-"
        out.append(f"| {p['tag']} | {r['real_1946_jan']} | {r['real_1947_jul']} | {r['persisted']} | {p['target']} | "
                   f"{p['before']} | {p['levels']} | x{p['cost_mult']} | {p['weekly_cost'] / 1e3:.1f} | {pg} | {pi} | "
                   f"{cap} | {_floor(p)} | {mix} | {'; '.join(notes)} |")
    return "\n".join(out) + "\n"


def _floor(p):
    if p.get("floor_est") is None:
        return "-"
    pct = f"{p['floor_pct']:.0%}" if p.get("floor_pct") is not None else "-"
    return f"{p['floor_est'] / 1e3:.1f} ({pct})"
