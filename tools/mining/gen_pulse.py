#!/usr/bin/env python3
"""Mining rework: generate the yearly resource-discovery pulse (BUILD item 9, REVIEW X2/m1-m3/m12).

Writes (all generated, re-run after any change to the tables below or deposits.csv):
- common/script_values/cwp_mining_values.txt     per-family Tier, price steps, weights, growth
- common/scripted_triggers/cwp_mining_triggers.txt  named-deposit, laterite, brine and shale state lists
- common/scripted_effects/cwp_mining_effects.txt  one pulse effect per family, tech discovery rolls
- common/on_actions/cwp_resource_discovery_on_actions.txt  the hooks

Model (no date gates, no PM names; tools/mining/SUPPLY.md explains it in full):
- R(good) = max(world buy orders / sell orders, world consumption / production) of the family's good, each summed
  over every market (`market_goods_buy_orders` / `market_goods_sell_orders`, `market_goods_consumption` /
  `market_goods_production`, denominators at least 1), 0 while world buy orders are at most 100, stored once a year by on_yearly_pulse in the global
  variable cwp_mining_ratio_<good> (at most 3; 0 while nothing is consumed).
- Tier(F) = number of the family's extraction technologies the state owner holds.
- Steps(F) = one per +0.05 of R over 1.0, at most 15.
- Brownfield: a state with a building of the family at >= 75% occupancy that cannot queue another level.
    * R > 1.10 (shortage): pool families get force_resource_discovery every year; if the mine is still full
      afterwards (the undiscovered pool is exhausted), and for capped families (coal, sulfur) at once, R1 growth:
      change_resource_potential by max(1, ceil(0.25 x levels x min(R - 1, 1))), at most 31 a year, while the
      region's cumulative growth stays under k x the levels its states had when they first grew,
      k = 0.5 x (1 + min(Tier, 5)) (abundant families iron, bauxite, coal, sulfur: 1.0 x (1 + min(Tier, 5))).
    * R <= 1.10: pool families keep a background discovery roll, chance 5 x (Tier + steps) against
      100 - 5 x steps (floor 25); no growth.
- Greenfield: a state with a pool of the family and no building, owner Tier >= 2 and R > 1.10. Chance
  (Tier + 2 x steps) against 100. A find in a named deposit (deposits.csv `event`) whose region had nothing
  discovered at the 1946 start fires cwp_mining.1 for the owner, once per region (region variable).
- Technology rolls (on_acquired_technology, once per country): solvent extraction (copper, gold, uranium, rare
  earth pools), high-pressure acid leaching (laterite ferroalloy states), direct lithium extraction (brine
  states), horizontal fracturing (shale states: shale_gas_fracturing). Each qualifying owned state gets one 25% discovery roll.
- Offshore frontier (TIMING, 10 Dec 2026): a platform state with a deposit row unknown in 1946 (deposits.csv) is found by
  a yearly roll that opens only once the owner holds the technology for its water (`offshore_water`: shelf needs
  offshore_extraction, deep or harsh water semi_submersible_platforms). Chance = 100 x OFFSHORE_GATED_RATE x the row's
  findability mult (gen_resources.FINDABILITY), until the first find in the region. The map keeps the block's own
  discover_chance_mult near zero (gen_resources.OFFSHORE_BASE_MULT), so before the technology nothing finds it except
  world shortage through the greenfield roll.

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
    ("oil_platform", "building_oil_platform", "oil", "pool", ["offshore_extraction", "semi_submersible_platforms", "three_dimensional_seismic", "geosteering_precision_recovery", "autonomous_haulage_systems"]),
]
EVENT_FAMILIES = {"iron", "copper", "bauxite", "lead", "gold", "ferroalloy", "lithium"}
ROLLS = [
    # variable, techs (all needed), [(family, state-list trigger or None for every pool state)]
    ("cwp_mining_roll_sxew", ["solvent_extraction_electrowinning"],
     [("copper", None), ("gold", None), ("uranium", None), ("rare_earth_elements", None)]),
    ("cwp_mining_roll_hpal", ["high_pressure_acid_leaching"], [("ferroalloy", "cwp_mining_laterite_state")]),
    ("cwp_mining_roll_dle", ["direct_lithium_extraction"], [("lithium", "cwp_mining_brine_state")]),
    # JUDGE 2.4.4: the shale roll opens with shale_gas_fracturing (2000s in the 2046 tree)
    ("cwp_mining_roll_shale", ["shale_gas_fracturing"],
     [("oil_rig", "cwp_mining_shale_oil_state"), ("natural_gas", "cwp_mining_shale_gas_state")]),
]
STEP = 0.05                 # one step per +0.05 of R over 1.0
MAX_STEPS = 15
R_ON = 1.10                 # shortage threshold: discovery every year, then R1 growth; greenfield gate
R_FLOOR = 100               # R counts only while world buy orders exceed this volume
R_MAX = 3                   # R is clamped (a good with consumption and no production reads 3)
GROWTH_SHARE = 0.25         # R1 step: max(1, ceil(0.25 x levels x min(R - 1, 1)))
GROWTH_BITS = (16, 8, 4, 2, 1)   # change_resource_potential takes a literal amount: the step is applied in binary parts
GROWTH_MAX = sum(GROWTH_BITS)    # 31 levels a year per state at most
CEILING = 0.5               # region ceiling: CEILING x (1 + min(Tier, 5)) x the levels when growth started
CEILING_ABUNDANT = 1.0      # the generous ceiling of the abundant families
ABUNDANT = {"iron", "bauxite", "coal", "sulfur"}
ROLL_CHANCE = 25
# Offshore frontier roll: the technology that opens each water class, and the yearly chance at findability mult 1.0
# once it is held (known 32%, remote 8%, blind 3% a year with the gen_resources classes; SUPPLY.md "Discovery timing").
OFFSHORE_GATE = {"shelf": "offshore_extraction", "deep": "semi_submersible_platforms"}
OFFSHORE_GATED_RATE = 0.32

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
    offshore = {}       # (kind, key) -> states; kind "water" (shelf/deep) or "class" (findability)
    for r in rows:
        if r["family"] == "oil_platform" and r["status_1946"] == "unknown":
            if r["offshore_water"] not in OFFSHORE_GATE:
                raise SystemExit("deposits.csv: %s offshore_water %r is not one of %s"
                                 % (r["state_key"], r["offshore_water"], ", ".join(OFFSHORE_GATE)))
            offshore.setdefault(("water", r["offshore_water"]), set()).add(r["state_key"])
            offshore.setdefault(("class", r["findability"]), set()).add(r["state_key"])
    return named, lat, brine, shale_oil, shale_gas, offshore


def findability():
    sys.path.insert(0, HERE)
    import gen_resources as G
    return G.FINDABILITY


def offshore_chance(cls):
    return int(round(100 * OFFSHORE_GATED_RATE * findability()[cls]))


def state_list_trigger(name, states, comment):
    if not states:
        return ["# %s" % comment, "%s = {" % name, "\talways = no", "}", ""]
    out = ["# %s" % comment, "%s = {" % name, "\tOR = {"]
    out += ["\t\tstate_region = s:%s" % s for s in sorted(states)]
    out += ["\t}", "}", ""]
    return out


def goods():
    return sorted({f[2] for f in FAMILIES})


def values():
    out = [HDR,
           "# R(good): world demand / supply of a mined good, the larger of every market's summed buy / sell orders",
           "# and consumption / production (market_goods scope). Evaluated once a year by",
           "# cwp_mining_world_ratios (on_yearly_pulse) into the global variable cwp_mining_ratio_<good>.",
           "# Tier: extraction technologies of the family that the state owner holds (state scope).",
           "# Steps: one per +%.2f of R over 1.0, at most %d." % (STEP, MAX_STEPS), ""]
    for good in goods():
        out += ["cwp_mining_world_demand_%s = {" % good, "\tvalue = 0",
                "\tevery_market = {", "\t\tmg:%s ?= { add = market_goods_buy_orders }" % good, "\t}", "}", "",
                "cwp_mining_world_supply_%s = {" % good, "\tvalue = 0",
                "\tevery_market = {", "\t\tmg:%s ?= { add = market_goods_sell_orders }" % good, "\t}",
                "\tmin = 1", "}", "",
                "cwp_mining_world_consumption_%s = {" % good, "\tvalue = 0",
                "\tevery_market = {", "\t\tmg:%s ?= { add = market_goods_consumption }" % good, "\t}", "}", "",
                "cwp_mining_world_production_%s = {" % good, "\tvalue = 0",
                "\tevery_market = {", "\t\tmg:%s ?= { add = market_goods_production }" % good, "\t}",
                "\tmin = 1", "}", "",
                "# R from orders: trade sits on both sides (exports in buy orders, imports in sell orders), so it is damped.",
                "cwp_mining_world_ratio_orders_%s = {" % good,
                "\tvalue = cwp_mining_world_demand_%s" % good,
                "\tdivide = cwp_mining_world_supply_%s" % good,
                "\tmax = %d" % R_MAX, "}", "",
                "# R from consumption: may be capped by what is supplied.",
                "cwp_mining_world_ratio_consumption_%s = {" % good,
                "\tvalue = cwp_mining_world_consumption_%s" % good,
                "\tdivide = cwp_mining_world_production_%s" % good,
                "\tmax = %d" % R_MAX, "}", "",
                "# R = max(R from orders, R from consumption), so neither dilution hides a shortage;",
                "# 0 while world buy orders are at most %d (tiny orders against no supply are not a shortage)." % R_FLOOR,
                "cwp_mining_world_ratio_%s = {" % good,
                "\tvalue = cwp_mining_world_ratio_orders_%s" % good,
                "\tmin = cwp_mining_world_ratio_consumption_%s" % good,
                "\tmax = %d" % R_MAX,
                "\tif = {", "\t\tlimit = { cwp_mining_world_demand_%s <= %d }" % (good, R_FLOOR),
                "\t\tmultiply = 0", "\t}", "}", "",
                "# The stored ratio (0 before the first yearly pulse).",
                "cwp_mining_r_%s = {" % good, "\tvalue = 0",
                "\tif = {", "\t\tlimit = { has_global_variable = cwp_mining_ratio_%s }" % good,
                "\t\tadd = global_var:cwp_mining_ratio_%s" % good, "\t}", "}", "",
                "cwp_mining_steps_%s = {" % good,
                "\tvalue = cwp_mining_r_%s" % good,
                "\tsubtract = 1", "\tdivide = %.2f" % STEP, "\tfloor = yes",
                "\tmin = 0", "\tmax = %d" % MAX_STEPS, "}", ""]
    for fam, b, good, kind, techs in FAMILIES:
        out += ["cwp_mining_tier_%s = {" % fam, "\tvalue = 0"]
        for t in techs:
            out.append("\tif = { limit = { owner = { has_technology_researched = %s } } add = 1 }" % t)
        out += ["}", ""]
    for fam, b, good, kind, techs in FAMILIES:
        if kind == "pool":
            out += ["# Background discovery chance (percent) of a full %s mine while R <= %.2f." % (fam, R_ON),
                    "cwp_mining_bf_weight_%s = {" % fam,
                    "\tvalue = cwp_mining_tier_%s" % fam,
                    "\tadd = cwp_mining_steps_%s" % good,
                    "\tmultiply = 5", "}", "",
                    "cwp_mining_bf_none_%s = {" % fam,
                    "\tvalue = 100",
                    "\tsubtract = { value = cwp_mining_steps_%s multiply = 5 }" % good,
                    "\tmin = 25", "}", "",
                    "cwp_mining_bf_chance_%s = {" % fam,
                    "\tvalue = cwp_mining_bf_weight_%s" % fam,
                    "\tmultiply = 100",
                    "\tdivide = { value = cwp_mining_bf_weight_%s add = cwp_mining_bf_none_%s }" % (fam, fam), "}", "",
                    "# Greenfield discovery chance (percent): Tier + 2 x steps against 100.",
                    "cwp_mining_gf_weight_%s = {" % fam,
                    "\tvalue = cwp_mining_steps_%s" % good,
                    "\tmultiply = 2",
                    "\tadd = cwp_mining_tier_%s" % fam, "}", "",
                    "cwp_mining_gf_chance_%s = {" % fam,
                    "\tvalue = cwp_mining_gf_weight_%s" % fam,
                    "\tmultiply = 100",
                    "\tdivide = { value = cwp_mining_gf_weight_%s add = 100 }" % fam, "}", ""]
        k = CEILING_ABUNDANT if fam in ABUNDANT else CEILING
        out += ["# R1 step: max(1, ceil(%.2f x levels x min(R - 1, 1))), at most %d." % (GROWTH_SHARE, GROWTH_MAX),
                "cwp_mining_growth_%s = {" % fam,
                "\tvalue = cwp_mining_r_%s" % good,
                "\tsubtract = 1", "\tmin = 0", "\tmax = 1",
                "\tmultiply = b:%s.level" % b,
                "\tmultiply = %.2f" % GROWTH_SHARE,
                "\tceiling = yes", "\tmin = 1", "\tmax = %d" % GROWTH_MAX, "}", "",
                "# Region ceiling factor: %.1f x (1 + min(Tier, 5))%s." % (k, " (abundant family)" if fam in ABUNDANT else ""),
                "cwp_mining_ceiling_%s = {" % fam,
                "\tvalue = cwp_mining_tier_%s" % fam,
                "\tmax = 5", "\tadd = 1", "\tmultiply = %.1f" % k, "}", "",
                "# Growth room in the region: ceiling factor x the levels its states had when they first grew, less what was added.",
                "cwp_mining_room_%s = {" % fam,
                "\tvalue = 0",
                "\tstate_region = {",
                "\t\tif = {",
                "\t\t\tlimit = { has_variable = cwp_rg_%s_base }" % fam,
                "\t\t\tadd = var:cwp_rg_%s_base" % fam,
                "\t\t}",
                "\t}",
                "\tmultiply = cwp_mining_ceiling_%s" % fam,
                "\tstate_region = {",
                "\t\tif = {",
                "\t\t\tlimit = { has_variable = cwp_rg_%s }" % fam,
                "\t\t\tsubtract = var:cwp_rg_%s" % fam,
                "\t\t}",
                "\t}", "}", "",
                "# This year's step, cut to the room left.",
                "cwp_mining_step_%s = {" % fam,
                "\tvalue = cwp_mining_growth_%s" % fam,
                "\tmax = cwp_mining_room_%s" % fam,
                "\tfloor = yes", "\tmin = 0", "}", ""]
    out += ["# Offshore frontier roll (percent a year once the owner holds the technology for the state's water):",
            "# %d x the findability mult of the state's offshore row." % round(100 * OFFSHORE_GATED_RATE),
            "cwp_mining_offshore_chance = {", "\tvalue = 0"]
    first = True
    for cls in sorted(findability(), key=lambda c: -findability()[c]):
        out += ["\t%s = {" % ("if" if first else "else_if"),
                "\t\tlimit = { cwp_mining_offshore_%s_state = yes }" % cls,
                "\t\tadd = %d" % offshore_chance(cls), "\t}"]
        first = False
    out += ["}", ""]
    return "\n".join(out) + "\n"


def known_1946(root):
    """family -> state regions whose block of the family has discovered_amount > 0 on the map (the 1946 start).
    num_potential_resources counts undiscovered potential too, so it cannot tell a first find (probe, 7 Dec 2026)."""
    sys.path.insert(0, HERE)
    import gen_resources as G
    m = G.read_map(os.path.abspath(root))
    out = {}
    for fam in EVENT_FAMILIES:
        b = bld(fam)[1]
        out[fam] = {st for st, s in m.items() for blk in s["blocks"]
                    if blk.get("type") == b and float(blk.get("discovered_amount", 0) or 0) > 0}
    return out


def triggers(named, lat, brine, so, sg, known, offshore):
    out = [HDR]
    for fam in sorted(EVENT_FAMILIES):
        out += state_list_trigger("cwp_mining_named_deposit_%s" % fam, named.get(fam, set()),
                                  "States holding a named %s deposit (deposits.csv `event`): a greenfield find fires cwp_mining.1." % fam)
        out += state_list_trigger("cwp_mining_known_1946_%s" % fam, known.get(fam, set()),
                                  "State regions with discovered %s potential at the 1946 start (map_data, written by "
                                  "gen_resources.py): a find there is not a first find." % fam)
    out += state_list_trigger("cwp_mining_laterite_state", lat, "Nickel laterite states: high-pressure acid leaching discovery roll.")
    out += state_list_trigger("cwp_mining_brine_state", brine, "Lithium brine states: direct lithium extraction discovery roll.")
    out += state_list_trigger("cwp_mining_shale_oil_state", so, "Tight-oil and oil-sands states: horizontal fracturing discovery roll on the rig pool.")
    out += state_list_trigger("cwp_mining_shale_gas_state", sg, "Shale-gas states: horizontal fracturing discovery roll on the gas-well pool.")
    for w, tech in sorted(OFFSHORE_GATE.items()):
        out += state_list_trigger("cwp_mining_offshore_%s_state" % w, offshore.get(("water", w), set()),
                                  "Offshore rows unknown in 1946 in %s water (deposits.csv offshore_water): the frontier "
                                  "roll opens with %s." % (w, tech))
    for cls in sorted(findability()):
        out += state_list_trigger("cwp_mining_offshore_%s_state" % cls, offshore.get(("class", cls), set()),
                                  "Offshore rows unknown in 1946 of findability %s: frontier roll %d%% a year."
                                  % (cls, offshore_chance(cls)))
    return "\n".join(out) + "\n"


def full_mine(b, ind):
    return [ind + "any_scope_building = {",
            ind + "\tis_building_type = %s" % b,
            ind + "\tNOT = { can_queue_building_levels = 1 }",
            ind + "}"]


def effects():
    out = [HDR, "# Called from on_yearly_pulse_resource_discovery (root = state). See tools/mining/gen_pulse.py and SUPPLY.md.", "",
           "# Once a year (on_yearly_pulse, no scope): world demand / supply of every mined good.",
           "cwp_mining_world_ratios = {"]
    for good in goods():
        out.append("\tset_global_variable = { name = cwp_mining_ratio_%s value = cwp_mining_world_ratio_%s }" % (good, good))
    out += ["}", ""]
    for fam, b, good, kind, techs in FAMILIES:
        out += ["cwp_mining_pulse_%s = {" % fam,
                "\tif = {\t# brownfield: a full mine at >= 75% staffing",
                "\t\tlimit = {",
                "\t\t\thas_building = %s" % b,
                "\t\t\tany_scope_building = {",
                "\t\t\t\tis_building_type = %s" % b,
                "\t\t\t\toccupancy >= 0.75",
                "\t\t\t\tNOT = { can_queue_building_levels = 1 }",
                "\t\t\t}",
                "\t\t}"]
        if kind == "pool":
            out += ["\t\tif = {\t# shortage: discover first, grow once the undiscovered pool is exhausted",
                    "\t\t\tlimit = { cwp_mining_r_%s > %.2f }" % (good, R_ON),
                    "\t\t\tforce_resource_discovery = %s" % b,
                    "\t\t\tif = {",
                    "\t\t\t\tlimit = {"]
            out += full_mine(b, "\t\t\t\t\t")
            out += ["\t\t\t\t}",
                    "\t\t\t\tcwp_mining_grow_%s = yes" % fam,
                    "\t\t\t}",
                    "\t\t}",
                    "\t\telse = {",
                    "\t\t\trandom = {",
                    "\t\t\t\tchance = cwp_mining_bf_chance_%s" % fam,
                    "\t\t\t\tforce_resource_discovery = %s" % b,
                    "\t\t\t}",
                    "\t\t}",
                    "\t}"]
            out += ["\telse_if = {\t# greenfield",
                    "\t\tlimit = {",
                    "\t\t\thas_potential_resource = %s" % b,
                    "\t\t\tNOT = { has_building = %s }" % b,
                    "\t\t\tcwp_mining_r_%s > %.2f" % (good, R_ON),
                    "\t\t\tcwp_mining_tier_%s >= 2" % fam,
                    "\t\t}",
                    "\t\trandom = {",
                    "\t\t\tchance = cwp_mining_gf_chance_%s" % fam]
            if fam in EVENT_FAMILIES:
                out += ["\t\t\tforce_resource_discovery = %s" % b,
                        "\t\t\tif = {\t# a first find in a named deposit: the region had nothing discovered in 1946, once per region",
                        "\t\t\t\tlimit = {",
                        "\t\t\t\t\tcwp_mining_named_deposit_%s = yes" % fam,
                        "\t\t\t\t\tNOT = { cwp_mining_known_1946_%s = yes }" % fam,
                        "\t\t\t\t\tstate_region = { NOT = { has_variable = cwp_mining_find_%s } }" % fam,
                        "\t\t\t\t}",
                        "\t\t\t\tstate_region = { set_variable = cwp_mining_find_%s }" % fam,
                        "\t\t\t\tsave_scope_as = cwp_mining_state",
                        "\t\t\t\tg:%s = { save_scope_as = cwp_mining_good }" % good,
                        "\t\t\t\towner = { trigger_event = { id = cwp_mining.1 popup = yes } }",
                        "\t\t\t}"]
            else:
                out.append("\t\t\tforce_resource_discovery = %s" % b)
            out += ["\t\t}",
                    "\t}"]
        else:
            out += ["\t\tif = {\t# shortage: capped resources have no pool to discover, so they grow at once",
                    "\t\t\tlimit = { cwp_mining_r_%s > %.2f }" % (good, R_ON),
                    "\t\t\tcwp_mining_grow_%s = yes" % fam,
                    "\t\t}",
                    "\t}"]
        out += ["}", ""]
        # R1 growth (every family)
        out += ["# R1: grow a full %s state's potential by this year's step while its region has room (Tier ceiling)." % fam,
                "cwp_mining_grow_%s = {" % fam,
                "\tif = {\t# first growth in this state: its levels join the region's base",
                "\t\tlimit = { NOT = { has_variable = cwp_rg_%s_in } }" % fam,
                "\t\tset_variable = cwp_rg_%s_in" % fam,
                "\t\tset_variable = { name = cwp_mining_n value = b:%s.level }" % b,
                "\t\tstate_region = {",
                "\t\t\tif = {",
                "\t\t\t\tlimit = { NOT = { has_variable = cwp_rg_%s_base } }" % fam,
                "\t\t\t\tset_variable = { name = cwp_rg_%s_base value = 0 }" % fam,
                "\t\t\t\tset_variable = { name = cwp_rg_%s value = 0 }" % fam,
                "\t\t\t}",
                "\t\t\tchange_variable = { name = cwp_rg_%s_base add = prev.var:cwp_mining_n }" % fam,
                "\t\t}",
                "\t}",
                "\tif = {",
                "\t\tlimit = { cwp_mining_step_%s >= 1 }" % fam,
                "\t\tset_variable = { name = cwp_mining_n value = cwp_mining_step_%s }" % fam,
                "\t\tstate_region = {",
                "\t\t\tchange_variable = { name = cwp_rg_%s add = prev.var:cwp_mining_n }" % fam,
                "\t\t}"]
        for n in GROWTH_BITS:
            out += ["\t\tif = {",
                    "\t\t\tlimit = { var:cwp_mining_n >= %d }" % n,
                    "\t\t\tchange_resource_potential = { type = %s amount = %d }" % (b, n),
                    "\t\t\tchange_variable = { name = cwp_mining_n subtract = %d }" % n,
                    "\t\t}"]
        out += ["\t}",
                "\tif = { limit = { has_variable = cwp_mining_n } remove_variable = cwp_mining_n }",
                "}", ""]
    # offshore frontier (root = state)
    out += ["# Offshore frontier (root = state): a platform deposit unknown in 1946 is found only once the owner holds the",
            "# technology for its water, then at cwp_mining_offshore_chance a year until the region's first find.",
            "cwp_mining_offshore_frontier = {",
            "\tif = {",
            "\t\tlimit = {",
            "\t\t\thas_potential_resource = building_oil_platform",
            "\t\t\tNOT = { has_building = building_oil_platform }",
            "\t\t\tstate_region = { NOT = { has_variable = cwp_mining_offshore_find } }",
            "\t\t\tOR = {"]
    for w, tech in sorted(OFFSHORE_GATE.items()):
        out += ["\t\t\t\tAND = {",
                "\t\t\t\t\tcwp_mining_offshore_%s_state = yes" % w,
                "\t\t\t\t\towner = { has_technology_researched = %s }" % tech,
                "\t\t\t\t}"]
    out += ["\t\t\t}",
            "\t\t}",
            "\t\trandom = {",
            "\t\t\tchance = cwp_mining_offshore_chance",
            "\t\t\tforce_resource_discovery = building_oil_platform",
            "\t\t\tstate_region = { set_variable = cwp_mining_offshore_find }",
            "\t\t}",
            "\t}",
            "}", ""]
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
           "# Families are keyed to the owner's extraction technologies (Tier) and the world demand/supply ratio of the good",
           "# (tools/mining/SUPPLY.md), never to PM names or dates.",
           "",
           "on_yearly_pulse_resource_discovery = {",
           "\teffect = {"]
    out += ["\t\tcwp_mining_pulse_%s = yes" % f[0] for f in FAMILIES]
    out += ["\t\tcwp_mining_offshore_frontier = yes"]
    out += ["\t}", "}", "",
            "# World demand / supply ratio per mined good, once a year (no scope).",
            "on_yearly_pulse = {",
            "\ton_actions = { cwp_mining_yearly_world }",
            "}", "",
            "cwp_mining_yearly_world = {",
            "\teffect = {",
            "\t\tcwp_mining_world_ratios = yes",
            "\t}",
            "}", "",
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
    named, lat, brine, so, sg, offshore = lists(a.root)
    files = {
        "common/script_values/cwp_mining_values.txt": values(),
        "common/scripted_triggers/cwp_mining_triggers.txt": triggers(named, lat, brine, so, sg, known_1946(a.root), offshore),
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
