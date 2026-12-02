#!/usr/bin/env python3
"""Mining rework: generate the yearly resource-discovery pulse (BUILD item 9, REVIEW X2/m1-m3/m12).

Writes (all generated, re-run after any change to the tables below or deposits.csv):
- common/script_values/cwp_mining_values.txt     per-family Tier, price steps, weights, growth
- common/scripted_triggers/cwp_mining_triggers.txt  named-deposit, laterite, brine and shale state lists
- common/scripted_effects/cwp_mining_effects.txt  one pulse effect per family, tech discovery rolls
- common/on_actions/cwp_resource_discovery_on_actions.txt  the hooks

Model (no date gates, no PM names):
- Tier(F) = number of the family's extraction technologies the state owner holds.
- Price steps(F) = one per +0.05 of `state_goods_pricier` for the family's good, at most 15.
- Brownfield: a state with a building of the family at >= 75% occupancy that cannot queue another level.
  Weight 5 x Tier + 5 x steps against 100 - 5 x steps (floor 25).
    * pool families (resource blocks): force_resource_discovery (reveals part of the undiscovered pool);
    * capped families (coal, sulfur): change_resource_potential by max(1, 5% of levels, <= 10), while the
      cumulative growth stays under 0.5 x (1 + min(Tier, 5)) x the levels the state had when it first filled.
- Greenfield: a state with a pool of the family, nothing discovered yet and no building, owner Tier >= 2 and
  price > +10%. Weight Tier + 2 x steps against 100. A find in a named deposit (deposits.csv `event`) fires
  cwp_mining.1 for the owner.
- Technology rolls (on_acquired_technology, once per country): solvent extraction (copper, gold, uranium, rare
  earth pools), high-pressure acid leaching (laterite ferroalloy states), direct lithium extraction (brine
  states), horizontal fracturing (shale states: hydraulic_fracking + geosteering_precision_recovery; TODO switch
  to shale_gas_fracturing when the tech tree adds it). Each qualifying owned state gets one 25% discovery roll.

Usage: python3 -I tools/mining/gen_pulse.py [--root .] [--check]
  --check regenerates in memory and diffs against the files (idempotence); exit 1 if any is stale.
"""

import argparse
import csv
import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

COMMON = ["industrial_shaft_mining", "bucket_wheel_excavators", "tunnel_boring", "deep_subterranean_mining",
          "ultra_class_haul_trucks", "autonomous_haulage_systems", "battery_electric_mining_equipment"]
OIL = ["hydraulic_fracking", "semi_submersible_platforms", "three_dimensional_seismic",
       "geosteering_precision_recovery", "autonomous_haulage_systems", "pad_drilling"]

# family: (building, good, kind, techs)   kind: pool = resource block, capped = capped_resources
FAMILIES = [
    ("iron", "building_iron_mine", "iron", "pool", COMMON + ["airborne_geophysics", "ore_beneficiation"]),
    ("copper", "building_copper_mine", "copper", "pool", COMMON + ["airborne_geophysics", "solvent_extraction_electrowinning"]),
    ("bauxite", "building_bauxite_mine", "bauxite", "pool", COMMON + ["airborne_geophysics", "ore_beneficiation", "heavy_industrial_process_automation"]),
    ("lead", "building_lead_mine", "lead", "pool", COMMON + ["airborne_geophysics", "ore_beneficiation", "heavy_industrial_process_automation"]),
    ("gold", "building_gold_mine", "gold", "pool", COMMON + ["airborne_geophysics", "solvent_extraction_electrowinning"]),
    ("ferroalloy", "building_ferroalloy_mine", "ferroalloys", "pool", COMMON + ["airborne_geophysics", "ore_beneficiation", "heavy_industrial_process_automation", "high_pressure_acid_leaching"]),
    ("lithium", "building_lithium_mine", "lithium", "pool", ["airborne_geophysics", "solvent_extraction_electrowinning", "lithium_ion_batteries", "direct_lithium_extraction", "battery_electric_mining_equipment"]),
    ("uranium", "building_uranium_mine", "uranium", "pool", COMMON + ["airborne_geophysics", "solvent_extraction_electrowinning"]),
    ("rare_earth_elements", "building_rare_earth_elements_mine", "rare_earth_elements", "pool", COMMON + ["airborne_geophysics", "solvent_extraction_electrowinning"]),
    ("coal", "building_coal_mine", "coal", "capped", COMMON + ["longwall_mining"]),
    ("sulfur", "building_sulfur_mine", "sulfur", "capped", COMMON + ["longwall_mining"]),
    ("oil_rig", "building_oil_rig", "oil", "pool", OIL),
    ("natural_gas", "building_natural_gas_well", "natural_gas", "pool", ["long_distance_pipelines", "hydraulic_fracking", "three_dimensional_seismic", "geosteering_precision_recovery", "pad_drilling"]),
    ("oil_platform", "building_oil_platform", "oil", "pool", ["offshore_extraction", "semi_submersible_platforms", "deep_sea_extraction", "three_dimensional_seismic", "geosteering_precision_recovery", "autonomous_haulage_systems"]),
]
EVENT_FAMILIES = {"iron", "copper", "bauxite", "lead", "gold", "ferroalloy", "lithium"}
ROLLS = [
    # variable, techs (all needed), [(family, state-list trigger or None for every pool state)]
    ("cwp_mining_roll_sxew", ["solvent_extraction_electrowinning"],
     [("copper", None), ("gold", None), ("uranium", None), ("rare_earth_elements", None)]),
    ("cwp_mining_roll_hpal", ["high_pressure_acid_leaching"], [("ferroalloy", "cwp_mining_laterite_state")]),
    ("cwp_mining_roll_dle", ["direct_lithium_extraction"], [("lithium", "cwp_mining_brine_state")]),
    # TODO: use shale_gas_fracturing once the tech tree adds it (JUDGE 2.4.4); horizontal wells need both of these meanwhile
    ("cwp_mining_roll_shale", ["hydraulic_fracking", "geosteering_precision_recovery"],
     [("oil_rig", "cwp_mining_shale_oil_state"), ("natural_gas", "cwp_mining_shale_gas_state")]),
]
STEP = 0.05
MAX_STEPS = 15
GREEN_PRICE = 0.10
ROLL_CHANCE = 25

HDR = "﻿# Cold War Project: generated by tools/mining/gen_pulse.py. Edit the generator, not this file.\n"


def bld(fam):
    return next(f for f in FAMILIES if f[0] == fam)


def lists(root):
    rows = list(csv.DictReader(open(os.path.join(HERE, "deposits.csv"), encoding="utf-8")))
    named = {}
    for r in rows:
        if r.get("event") == "yes":
            named.setdefault(r["family"], set()).add(r["state_key"])
    lat = {r["state_key"] for r in rows if r["family"] == "ferroalloy" and "laterit" in r["deposit_name"].lower()}
    brine = {r["state_key"] for r in rows if r["family"] == "lithium"
             and any(k in r["deposit_name"].lower() for k in ("brine", "salar", "salt lake", "puna"))}
    shale_oil = {r["state_key"] for r in rows if r["family"] in ("shale_oil", "oil_sands")}
    shale_gas = {r["state_key"] for r in rows if r["family"] == "shale_gas"}
    return named, lat, brine, shale_oil, shale_gas


def state_list_trigger(name, states, comment):
    out = ["# %s" % comment, "%s = {" % name, "\tOR = {"]
    out += ["\t\tstate_region = s:%s" % s for s in sorted(states)]
    out += ["\t}", "}", ""]
    return out


def values():
    out = [HDR, "# Tier: extraction technologies of the family that the state owner holds (state scope).",
           "# Steps: one per +5% of the family's good over base price in the state's market, at most 15.", ""]
    for fam, b, good, kind, techs in FAMILIES:
        out += ["cwp_mining_tier_%s = {" % fam, "\tvalue = 0"]
        for t in techs:
            out.append("\tif = { limit = { owner = { has_technology_researched = %s } } add = 1 }" % t)
        out += ["}", ""]
    for good in sorted({f[2] for f in FAMILIES}):
        out += ["cwp_mining_steps_%s = {" % good, "\tvalue = 0"]
        for i in range(1, MAX_STEPS + 1):
            out.append("\tif = { limit = { sg:%s = { state_goods_pricier > %.2f } } add = 1 }" % (good, i * STEP))
        out += ["}", ""]
    for fam, b, good, kind, techs in FAMILIES:
        out += ["cwp_mining_bf_weight_%s = {" % fam,
                "\tvalue = cwp_mining_tier_%s" % fam,
                "\tadd = cwp_mining_steps_%s" % good,
                "\tmultiply = 5", "}", "",
                "cwp_mining_bf_none_%s = {" % fam,
                "\tvalue = 100",
                "\tsubtract = { value = cwp_mining_steps_%s multiply = 5 }" % good,
                "\tmin = 25", "}", ""]
        if kind == "pool":
            out += ["cwp_mining_gf_weight_%s = {" % fam,
                    "\tvalue = cwp_mining_steps_%s" % good,
                    "\tmultiply = 2",
                    "\tadd = cwp_mining_tier_%s" % fam, "}", ""]
        else:
            out += ["# Growth step: 5% of the state's levels, at least 1 and at most 10.",
                    "cwp_mining_growth_%s = {" % fam,
                    "\tvalue = b:%s.level" % b,
                    "\tmultiply = 0.05", "\tmin = 1", "\tmax = 10", "}", "",
                    "# Growth room: 0.5 x (1 + min(Tier, 5)) x the levels when the state first filled, less what was added.",
                    "cwp_mining_room_%s = {" % fam,
                    "\tvalue = 0",
                    "\tif = {",
                    "\t\tlimit = { has_variable = cwp_rg_%s_base }" % fam,
                    "\t\tadd = var:cwp_rg_%s_base" % fam,
                    "\t\tmultiply = { value = cwp_mining_tier_%s max = 5 add = 1 multiply = 0.5 }" % fam,
                    "\t}",
                    "\tif = {",
                    "\t\tlimit = { has_variable = cwp_rg_%s }" % fam,
                    "\t\tsubtract = var:cwp_rg_%s" % fam,
                    "\t}", "}", ""]
    return "\n".join(out) + "\n"


def triggers(named, lat, brine, so, sg):
    out = [HDR]
    for fam in sorted(EVENT_FAMILIES):
        out += state_list_trigger("cwp_mining_named_deposit_%s" % fam, named.get(fam, set()),
                                  "States holding a named %s deposit (deposits.csv `event`): a greenfield find fires cwp_mining.1." % fam)
    out += state_list_trigger("cwp_mining_laterite_state", lat, "Nickel laterite states: high-pressure acid leaching discovery roll.")
    out += state_list_trigger("cwp_mining_brine_state", brine, "Lithium brine states: direct lithium extraction discovery roll.")
    out += state_list_trigger("cwp_mining_shale_oil_state", so, "Tight-oil and oil-sands states: horizontal fracturing discovery roll on the rig pool.")
    out += state_list_trigger("cwp_mining_shale_gas_state", sg, "Shale-gas states: horizontal fracturing discovery roll on the gas-well pool.")
    return "\n".join(out) + "\n"


def effects():
    out = [HDR, "# Called from on_yearly_pulse_resource_discovery (root = state). See tools/mining/gen_pulse.py.", ""]
    for fam, b, good, kind, techs in FAMILIES:
        out += ["cwp_mining_pulse_%s = {" % fam,
                "\tif = {\t# brownfield",
                "\t\tlimit = {",
                "\t\t\thas_building = %s" % b,
                "\t\t\tany_scope_building = {",
                "\t\t\t\tis_building_type = %s" % b,
                "\t\t\t\toccupancy >= 0.75",
                "\t\t\t\tNOT = { can_queue_building_levels = 1 }",
                "\t\t\t}",
                "\t\t}",
                "\t\trandom_list = {",
                "\t\t\t0 = {",
                "\t\t\t\tmodifier = { add = cwp_mining_bf_weight_%s }" % fam]
        if kind == "pool":
            out.append("\t\t\t\tforce_resource_discovery = %s" % b)
        else:
            out.append("\t\t\t\tcwp_mining_grow_%s = yes" % fam)
        out += ["\t\t\t}",
                "\t\t\t0 = {",
                "\t\t\t\tmodifier = { add = cwp_mining_bf_none_%s }" % fam,
                "\t\t\t}",
                "\t\t}",
                "\t}"]
        if kind == "pool":
            out += ["\telse_if = {\t# greenfield",
                    "\t\tlimit = {",
                    "\t\t\thas_potential_resource = %s" % b,
                    "\t\t\tNOT = { has_building = %s }" % b,
                    '\t\t\tNOT = { "num_potential_resources(bt:%s)" > 0 }' % b,
                    "\t\t\tcwp_mining_tier_%s >= 2" % fam,
                    "\t\t\tsg:%s = { state_goods_pricier > %.2f }" % (good, GREEN_PRICE),
                    "\t\t}",
                    "\t\trandom_list = {",
                    "\t\t\t0 = {",
                    "\t\t\t\tmodifier = { add = cwp_mining_gf_weight_%s }" % fam,
                    "\t\t\t\tforce_resource_discovery = %s" % b]
            if fam in EVENT_FAMILIES:
                out += ["\t\t\t\tif = {",
                        "\t\t\t\t\tlimit = {",
                        "\t\t\t\t\t\tcwp_mining_named_deposit_%s = yes" % fam,
                        '\t\t\t\t\t\t"num_potential_resources(bt:%s)" > 0' % b,
                        "\t\t\t\t\t\tNOT = { has_variable = cwp_mining_find_%s }" % fam,
                        "\t\t\t\t\t}",
                        "\t\t\t\t\tset_variable = cwp_mining_find_%s" % fam,
                        "\t\t\t\t\tsave_scope_as = cwp_mining_state",
                        "\t\t\t\t\tg:%s = { save_scope_as = cwp_mining_good }" % good,
                        "\t\t\t\t\towner = { trigger_event = { id = cwp_mining.1 popup = yes } }",
                        "\t\t\t\t}"]
            out += ["\t\t\t}",
                    "\t\t\t100 = { }",
                    "\t\t}",
                    "\t}"]
        out += ["}", ""]
        if kind == "capped":
            out += ["# Grow a full %s state's potential by one step while it has room (Tier-dependent ceiling)." % fam,
                    "cwp_mining_grow_%s = {" % fam,
                    "\tif = {",
                    "\t\tlimit = { NOT = { has_variable = cwp_rg_%s_base } }" % fam,
                    "\t\tset_variable = { name = cwp_rg_%s_base value = b:%s.level }" % (fam, b),
                    "\t\tset_variable = { name = cwp_rg_%s value = 0 }" % fam,
                    "\t}",
                    "\tif = {",
                    "\t\tlimit = { cwp_mining_room_%s >= 1 }" % fam]
            for n in range(1, 11):
                kw = "if" if n == 1 else "else_if"
                cond = ("cwp_mining_growth_%s <= %d" % (fam, n)) if n < 10 else None
                if cond:
                    out += ["\t\t%s = {" % kw, "\t\t\tlimit = { %s }" % cond]
                else:
                    out += ["\t\telse = {"]
                out += ["\t\t\tchange_resource_potential = { type = %s amount = %d }" % (b, n),
                        "\t\t\tchange_variable = { name = cwp_rg_%s add = %d }" % (fam, n),
                        "\t\t}"]
            out += ["\t}", "}", ""]
    # tech rolls (root = country)
    out += ["# One 25% discovery roll per qualifying owned state when the owner first holds the technology (root = country).",
            "cwp_mining_tech_rolls = {"]
    for var, techs, targets in ROLLS:
        out += ["\tif = {", "\t\tlimit = {", "\t\t\tNOT = { has_variable = %s }" % var]
        out += ["\t\t\thas_technology_researched = %s" % t for t in techs]
        out += ["\t\t}", "\t\tset_variable = %s" % var]
        for fam, trig in targets:
            b = bld(fam)[1]
            out += ["\t\tevery_scope_state = {", "\t\t\tlimit = {", "\t\t\t\thas_potential_resource = %s" % b]
            if trig:
                out.append("\t\t\t\t%s = yes" % trig)
            out += ["\t\t\t}", "\t\t\trandom = {", "\t\t\t\tchance = %d" % ROLL_CHANCE,
                    "\t\t\t\tforce_resource_discovery = %s" % b, "\t\t\t}", "\t\t}"]
        out += ["\t}"]
    out += ["}", ""]
    return "\n".join(out) + "\n"


def on_actions():
    out = ["﻿# Cold War Project: generated by tools/mining/gen_pulse.py (mining rework). Edit the generator, not this file.",
           "# Yearly resource discovery and growth, per state; hooked from on_yearly_pulse_state in 00_code_on_actions.txt.",
           "# Families are keyed to the owner's extraction technologies (Tier) and the good's price, never to PM names or dates.",
           "",
           "on_yearly_pulse_resource_discovery = {",
           "\teffect = {"]
    out += ["\t\tcwp_mining_pulse_%s = yes" % f[0] for f in FAMILIES]
    out += ["\t}", "}", "",
            "# Technology discovery rolls (root = country, scope:technology = the new technology).",
            "on_acquired_technology = {",
            "\ton_actions = { cwp_on_acquired_technology_mining }",
            "}", "",
            "cwp_on_acquired_technology_mining = {",
            "\teffect = {",
            "\t\tcwp_mining_tech_rolls = yes",
            "\t}",
            "}", ""]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate the mining pulse")
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true", help="regenerate in memory and diff against the files; write nothing")
    a = ap.parse_args(argv)
    named, lat, brine, so, sg = lists(a.root)
    files = {
        "common/script_values/cwp_mining_values.txt": values(),
        "common/scripted_triggers/cwp_mining_triggers.txt": triggers(named, lat, brine, so, sg),
        "common/scripted_effects/cwp_mining_effects.txt": effects(),
        "common/on_actions/cwp_resource_discovery_on_actions.txt": on_actions(),
    }
    stale = 0
    for p, txt in files.items():
        path = os.path.join(a.root, p)
        if a.check:
            cur = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
            if cur == txt:
                print("ok      %s" % p)
                continue
            stale += 1
            if cur is None:
                print("MISSING %s" % p)
            else:
                diff = list(difflib.unified_diff(cur.splitlines(), txt.splitlines(), p, p + " (generated)", n=0, lineterm=""))
                print("STALE   %s (%d changed lines)" % (p, sum(1 for l in diff if l[:1] in "+-") - 2))
                for line in diff[:20]:
                    print("        " + line)
            continue
        with open(path, "w", encoding="utf-8", newline="") as h:
            h.write(txt)
        print("wrote %s (%d lines)" % (p, txt.count("\n")))
    if a.check:
        print("%d of %d files pending" % (stale, len(files)))
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
