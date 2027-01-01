#!/usr/bin/env python3
"""Automatic building (docs/agents/areas/automatic-building.md): writes the industry rows.

python3 tools/auto_build/make.py          write common/scripted_effects/cwp_auto_build_rows.txt
python3 tools/auto_build/make.py --check  fail if the file is stale, or a building type is in no list below, or a key is unknown
"""
import glob
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "common/scripted_effects/cwp_auto_build_rows.txt"

# good, building, main input. Several buildings may make one good: the first that can be built takes the month's order.
ROWS = {
    "heavy": """
steel steelworks iron
cement cement_plants coal
chemicals chemical_plants sulfur
plastics plastic_refineries chemicals
engines motor_industry steel
aluminum aluminum_refinery bauxite
electronics electronic_components_manufactories copper
semiconductors semiconductor_fabs electronics
computers computer_manufactories electronics
tools tool_manufactories steel
glass glassworks coal
explosives explosives_industry chemicals
refined_fuel oil_refineries oil
refined_fuel biofuel_refineries sugar
commercial_aircraft aircraft_manufactories aluminum
clippers shipyard steel
financial_services banks deposits
professional_services skyscraper computers
""",
    "consumer": """
groceries food_industry grain
clothes textile_manufactories fabric
furniture furniture_manufactories wood
paper paper_manufactories wood
liquor beverage_industries sugar
automobiles automobile_manufactories engines
consumer_electronics consumer_electronics_manufactories electronics
pharmaceuticals pharmaceutical_industry chemicals
media media_industry paper
tourism hotels services
""",
    "raw": """
grain wheat_farm chemicals
grain rice_farm chemicals
grain maize_farm chemicals
grain rye_farm chemicals
grain millet_farm chemicals
meat livestock_ranch grain
meat fishing_wharf refined_fuel
wood logging_camp tools
iron iron_mine tools
coal coal_mine tools
oil oil_rig tools
oil oil_platform tools
natural_gas natural_gas_well tools
copper copper_mine tools
lead lead_mine tools
bauxite bauxite_mine tools
sulfur sulfur_mine tools
ferroalloys ferroalloy_mine tools
lithium lithium_mine tools
rare_earth_elements rare_earth_elements_mine tools
uranium uranium_mine tools
fabric cotton_plantation chemicals
fabric synthetics_plant plastics
sugar sugar_plantation chemicals
fruit banana_plantation chemicals
coffee coffee_plantation chemicals
tea tea_plantation chemicals
tobacco tobacco_plantation chemicals
wine vineyard chemicals
""",
}
# Built by the other switches, or by a line of its own in cwp_auto_build_effects.txt
OTHER = """government_administration railway airport port hydroelectric_power_plant wind_farm solar_farm combustion_plant
telecommunications service_sectors university construction_sector""".split()
# Left to the player: arms and bases, nuclear plants (their own journal entry), monuments, dams, canals, trade, gold, space, spies
NEVER = """munitions_plants small_arms_manufactories tank_factory barrack naval_administration naval_fortification nuclear_power_plant
gold_mine trade_center power_bloc_statue interstate_highway_system panama_strait suez_strait big_ben eiffel_tower
mosque_of_djenne statue_of_liberty cristo_redentor
kiel_canal welland_strait st_marys_strait detroit_river wiley_dondero_strait iroquois_strait south_shore_strait cwp_great_dam
cwp_air_base cwp_nw_weapons_plant cwp_nw_air_base cwp_nw_missile_field cwp_intelligence_directorate cwp_black_site
cwp_arcology cwp_sp_works space_launch_complex commercial_spaceport""".split()


def rows(group):
    return [line.split() for line in ROWS[group].strip().splitlines()]


def text():
    out = ["# Cold War Project: written by tools/auto_build/make.py; change the table there. Automatic building, industry rows.",
           "# Country scope. Rule: cwp_auto_row in cwp_auto_build_effects.txt."]
    for group in ROWS:
        out += ["", f"cwp_auto_rows_{group} = {{"]
        out += [f"\tcwp_auto_row = {{ GOODS = {g} BUILDING = building_{b} INPUT = {i} }}" for g, b, i in rows(group)]
        out += ["}"]
    return "\ufeff" + "\n".join(out) + "\n"


def problems():
    found = {}
    for path in sorted(glob.glob(str(ROOT / "common/buildings/*.txt"))):
        body = re.sub("#.*", "", Path(path).read_text(encoding="utf-8-sig"))
        for part in re.split(r"(?m)^(?=building_\w+\s*=\s*\{)", body)[1:]:
            found[re.match(r"building_(\w+)", part)[1]] = "buildable = no" not in part
    goods = set()
    for path in glob.glob(str(ROOT / "common/goods/*.txt")):
        goods |= set(re.findall(r"(?m)^(\w+)\s*=\s*\{", Path(path).read_text(encoding="utf-8-sig")))
    table = [r for g in ROWS for r in rows(g)]
    listed = [r[1] for r in table] + OTHER + NEVER
    bad = [f"{b}: in no list" for b, can in found.items() if can and b not in listed]
    bad += [f"{b}: unknown building" for b in listed if b not in found]
    bad += [f"{b}: listed twice" for b in set(listed) if listed.count(b) > 1]
    bad += [f"{g}: unknown good" for r in table for g in (r[0], r[2]) if g not in goods]
    if not OUT.exists() or OUT.read_text(encoding="utf-8") != text():
        bad.append(f"{OUT.name}: stale, run tools/auto_build/make.py")
    return bad


if __name__ == "__main__":
    if "--check" not in sys.argv:
        OUT.write_text(text(), encoding="utf-8", newline="\n")
    bad = problems()
    print("\n".join(bad) or "auto_build: every building type is in one list, all keys known")
    sys.exit(bool(bad))
