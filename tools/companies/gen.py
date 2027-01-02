"""Real firms from one table: `python3 -m tools.companies.gen [--write]` (run from the repo root).

Reads tools/companies/firms.tsv (columns explained in its header) and writes
  common/company_types/cwp_more_<region>_companies.txt      one company type per row
  common/prestige_goods/cwp_more_brand_prestige_goods.txt   the brand goods named in the table
  common/scripted_triggers/cwp_company_newcomer_triggers.txt  which later firms are waiting for a slot
  localization/english/{cwp,replace}/companies/cwp_more_companies*.yml   names, histories, brands
  events/cwp_company_founding_events.txt                    the founding event, with every real firm's history
The rules are in docs/agents/areas/companies.md. Without --write it only validates and compares.
"""
import glob
import json
import os
import re
import sys

from tools.companies import prestige
from tools.start_history.companies import load_factors

TABLE = "tools/companies/firms.tsv"
BADGES = "gfx/interface/icons/company_icons/cwp"
VANILLA_ICONS = "tools/companies/vanilla_icons.json"   # company key -> vanilla icon path, for reused vanilla keys
REGIONS = "tools/companies/strategic_regions.json"     # state region -> strategic region
SHORT = {
    "auto": "automobile_manufactories", "motor": "motor_industry", "aircraft": "aircraft_manufactories",
    "munitions": "munitions_plants", "electronic": "electronic_components_manufactories",
    "ce": "consumer_electronics_manufactories", "computer": "computer_manufactories", "semi": "semiconductor_fabs",
    "telecom": "telecommunications", "steel": "steelworks", "iron": "iron_mine", "coal": "coal_mine",
    "combustion": "combustion_plant", "nuclear": "nuclear_power_plant", "hydro": "hydroelectric_power_plant",
    "wind": "wind_farm", "solar": "solar_farm", "aluminum": "aluminum_refinery", "bauxite": "bauxite_mine",
    "copper": "copper_mine", "lead": "lead_mine", "ferro": "ferroalloy_mine", "gold": "gold_mine",
    "uranium": "uranium_mine", "lithium": "lithium_mine", "rare": "rare_earth_elements_mine", "sulfur": "sulfur_mine",
    "tool": "tool_manufactories", "beverage": "beverage_industries", "food": "food_industry",
    "sugar": "sugar_plantation", "sugar_p": "sugar_plantation", "banana": "banana_plantation",
    "coffee": "coffee_plantation", "tobacco": "tobacco_plantation", "cotton": "cotton_plantation",
    "rye": "rye_farm", "ranch": "livestock_ranch", "fishing": "fishing_wharf", "logging": "logging_camp",
    "paper": "paper_manufactories", "furniture": "furniture_manufactories", "glass": "glassworks",
    "cement": "cement_plants", "pharma": "pharmaceutical_industry", "chemical": "chemical_plants",
    "plastic": "plastic_refineries", "synthetics": "synthetics_plant", "explosives": "explosives_industry",
    "refinery": "oil_refineries", "rig": "oil_rig", "platform": "oil_platform", "gas": "natural_gas_well",
    "media": "media_industry", "banks": "banks", "skyscraper": "skyscraper", "hotels": "hotels",
    "service": "service_sectors", "textile": "textile_manufactories", "small_arms": "small_arms_manufactories",
    "tank": "tank_factory", "shipyard": "shipyard", "port": "port", "railway": "railway",
}
STAT = {
    "inn": ("country_weekly_innovation_mult", 0.05), "inn2": ("country_weekly_innovation_mult", 0.1),
    "con": ("state_construction_mult", 0.05), "mil": ("country_military_goods_cost_mult", -0.05),
    "pre": ("country_prestige_mult", 0.05), "bur": ("country_bureaucracy_mult", 0.05),
    "aut": ("country_authority_mult", 0.05), "inf": ("state_infrastructure_mult", 0.05),
    "lev": ("country_leverage_generation_mult", 0.05),
}
GATES = {
    "occ": "cwp_company_not_under_occupation = yes", "nat": "cwp_company_nationalizing_economy = yes",
    "priv": "cwp_company_private_enterprise = yes",
}
RESOURCE = {"iron", "coal", "hydro", "wind", "solar", "bauxite", "copper", "lead", "ferro", "gold", "uranium", "lithium",
            "rare", "sulfur", "sugar", "sugar_p", "banana", "coffee", "tobacco", "cotton", "rye", "ranch", "fishing",
            "logging", "rig", "platform", "gas"}
ICON = [("basic_oil", {"refinery", "rig", "platform", "gas"}), ("basic_steel", {"steel"}),
        ("basic_shipyards", {"shipyard", "port"}), ("basic_weapons", {"small_arms", "tank", "munitions"}),
        ("basic_gold_mining", {"gold"}), ("basic_metal_mining", {"iron", "copper", "lead", "ferro"}),
        ("basic_mineral_mining", {"coal", "uranium", "lithium", "bauxite"}),
        ("basic_motors", {"auto", "motor", "aircraft"}),
        ("basic_electrics", {"electronic", "ce", "computer", "semi", "telecom", "hydro", "wind", "nuclear", "skyscraper",
                             "combustion"}),
        ("basic_chemicals", {"chemical", "pharma", "plastic", "synthetics"}),
        ("basic_food", {"food", "beverage", "ranch"}), ("basic_textiles", {"textile"}),
        ("basic_forestry", {"logging"}), ("basic_colonial_plantations_2", {"banana", "coffee", "tobacco"}),
        ("basic_metalworks", {"tool", "aluminum"}), ("basic_paper", {"paper", "media", "banks"})]
# Main building -> painted picture comp_illu_cwp_<name>.dds (docs/agents/areas/painted-pictures.md).
BACKGROUND = [("shipyard", {"shipyard", "port"}), ("plantation", {"banana", "coffee", "tobacco", "cotton", "sugar", "sugar_p"}),
              ("mining", {"iron", "copper", "lead", "ferro", "gold", "coal", "uranium", "lithium", "bauxite", "rare",
                          "sulfur", "cement"}),
              ("livestock", {"ranch"}), ("grain", {"rye"}), ("fishing", {"fishing"}),
              ("forestry", {"logging", "paper", "furniture"}), ("steel", {"steel", "aluminum"}),
              ("oil", {"refinery", "rig", "platform", "gas"}), ("laboratory", {"pharma"}),
              ("chemicals", {"chemical", "plastic", "synthetics", "glass", "explosives"}),
              ("armaments", {"small_arms", "tank", "munitions"}), ("aircraft", {"aircraft"}),
              ("vehicles", {"auto", "motor"}), ("power", {"hydro", "nuclear", "wind", "solar", "combustion"}),
              ("electronics", {"electronic", "ce"}), ("computers", {"computer", "semi", "skyscraper"}),
              ("telecom", {"telecom"}), ("textiles", {"textile"}), ("food", {"food", "beverage"}), ("machinery", {"tool"}),
              ("railways", {"railway"}), ("media", {"media"}), ("finance", {"banks", "service", "hotels"})]
# Firms better known for something other than their main building.
BACKGROUND_OF = {
    "company_united_fruit": "plantation", "company_imperial_tobacco": "plantation", "company_nokia": "telecom",
    "company_cwp_google": "computers", "company_cwp_yandex": "computers", "company_cwp_asml": "electronics",
    "company_cwp_carl_zeiss": "machinery", "company_cwp_westinghouse": "power", "company_cwp_elektrosila": "power",
    "company_cwp_deere": "grain", "company_cwp_minsk_tractor": "grain", "company_ursus": "grain",
    "company_cwp_aerospatiale": "aircraft", "company_cwp_raytheon": "armaments", "company_cwp_lego": "machinery",
}
# The founding event's pictures (docs/agents/areas/event-art.md); .claude/tools/event_pictures.py checks them.
PICTURE = """\
\tevent_image = {
\t\ttrigger = {
\t\t\tcwp_picture_since_late = yes
\t\t\tcwp_western_assembly_picture_fits = yes
\t\t}
\t\ttexture = "gfx/event_pictures/cwp/europenorthamerica_late_assembly_line.dds"
\t}
\tevent_image = {
\t\ttrigger = { cwp_western_assembly_picture_fits = yes }
\t\ttexture = "gfx/event_pictures/cwp/europenorthamerica_early_assembly_line.dds"
\t}
\tevent_image = {
\t\ttrigger = { always = yes }
\t\tvideo = "unspecific_signed_contract"
\t}"""
# After the newcomer rule has made room, the slot goes to a later firm, not to one more generic or 1946 firm.
NEWCOMER_BID = ["\t\tif = {", "\t\t\tlimit = { has_variable = cwp_company_newcomer_cooldown }", "\t\t\tadd = 30", "\t\t}"]
# Later firms that stand in the 1946 files and take part in the newcomer rule: key -> (state, main building, tech).
OLDER_NEWCOMERS = {
    "company_cwp_intel": ("STATE_CALIFORNIA", "building_semiconductor_fabs", "third_generation_computers"),
    "company_cwp_sony": ("STATE_KANTO", "building_consumer_electronics_manufactories", "transistors"),
}


def read(path):
    return open(path, encoding="utf-8-sig").read()


def pick(table, main, default):
    return next((name for name, group in table if main in group), default)


def load():
    region, rows = None, []
    for line in read(TABLE).splitlines():
        if line.startswith("## "):
            region = line[3:].strip()
        elif line and not line.startswith("#"):
            f = line.split("|")
            if len(f) != 14:
                sys.exit(f"{f[0]}: {len(f)} columns, 14 expected")
            r = dict(zip("key name founded hq owner gates core ext tech stat brand badge known history".split(),
                         (x.strip() for x in f)))
            r["region"] = region
            r["hq"] = ["STATE_" + s for s in r["hq"].split()]
            r["gates"], r["core"], r["ext"] = r["gates"].split(), r["core"].split(), r["ext"].split()
            r["main"] = "building_" + SHORT[r["core"][0]]
            r["good"], r["brand"] = r["brand"].split("=") if r["brand"] else ("", "")
            r["brand_key"] = "prestige_good_cwp_" + re.sub(r"[^a-z0-9]+", "_", r["brand"].lower()).strip("_")
            rows.append(r)
    return rows


def levels(building, factors):
    return max(5, int(round(5 / factors.get(building, 1.0))))


def one_or_many(items, indent):
    t = "\t" * indent
    if len(items) == 1:
        return [t + items[0]]
    return [t + "OR = {"] + [t + "\t" + i for i in items] + [t + "}"]


def company(r, factors, icons, regions):
    b = lambda keys: [f"\t\tbuilding_{SHORT[k]}" for k in keys]
    hq = [f"cwp_company_hq_state = {{ STATE = {s} }}" for s in r["hq"]]
    n = levels(r["main"], factors)
    badge = f"{BADGES}/{r['key']}.dds"  # made by tools/icon_art/real_logos.py or company_logos.py; a vanilla icon until the file is there
    icon = badge if os.path.exists(badge) else icons.get(r["key"]) or \
        f"gfx/interface/icons/company_icons/{pick(ICON, r['core'][0], 'basic_home_goods')}.dds"
    single = len(r["core"]) == 1
    stat, value = STAT[r["stat"]]
    target = (f"has_potential_resource = {r['main']}" if r["core"][0] in RESOURCE else f"state_region = s:{r['hq'][0]}")
    out = [f"# {r['name']}, {r['founded']}", f"{r['key']} = {{", f'\ticon = "{icon}"',
           '\tbackground = "gfx/interface/icons/company_icons/company_backgrounds/comp_illu_cwp_'
           f'{BACKGROUND_OF.get(r["key"]) or pick(BACKGROUND, r["core"][0], "machinery")}.dds"', "", "\tflavored_company = yes", ""]
    if r["owner"] == "b":
        out += ["\tcategory = bureaucrat_owned", ""]
    out += [f"\tpreferred_headquarters = {{ {' '.join(r['hq'])} }}", "", "\tbuilding_types = {", *b(r["core"]), "\t}", "",
            "\textension_building_types = {", *b(r["ext"]), "\t}", ""]
    if r["brand"]:
        out += ["\tpossible_prestige_goods = {", f"\t\t{r['brand_key']}", "\t}", ""]
    strategic = regions[r["hq"][0]]
    out += ["\tpotential = {", f"\t\thas_interest_marker_in_region = sr:{strategic}", "\t}", "",
            "\tattainable = {", "\t\thidden_trigger = {",
            *one_or_many([f"any_scope_state = {{ state_region = s:{s} }}" for s in r["hq"]], 3), "\t\t}"]
    if r["tech"]:
        out.append(f"\t\thas_technology_researched = {r['tech']}")
    out += ["\t}", "", "\tpossible = {", *one_or_many(hq, 2),
            f"\t\tcwp_company_scale = {{ BUILDING = {r['main']} LEVELS = {n} }}",
            *(f"\t\t{GATES[g]}" for g in r["gates"]), "\t}", "",
            "\t# No head office where one of this type already stands (docs/agents/areas/companies.md, head-office collisions).",
            "\tcan_establish_in = {", "\t\tNOT = {",
            f"\t\t\tany_scope_building = {{ is_building_type = building_{r['key']} }}", "\t\t}", "\t}", "",
            "\tprosperity_modifier = {", f"\t\t{r['main']}_throughput_add = {0.15 if single else 0.1}",
            f"\t\t{stat} = {value}", "\t}", "", "\tai_will_do = {", *one_or_many(hq, 2),
            *(f"\t\t{GATES[g]}" for g in r["gates"]), "\t}", "", "\tai_construction_targets = {",
            f"\t\t{r['main']} = {{", f"\t\t\tlevel = {n}", "\t\t\tstate_trigger = {", f"\t\t\t\t{target}", "\t\t\t}",
            "\t\t}", "\t}", "", "\tai_weight = {",
            f"\t\tvalue = {5 if r['tech'] else 3}",
            *(NEWCOMER_BID if r["tech"] else []),
            "\t}", "}", ""]
    return "\n".join(out)


def prestige_goods(rows):
    texture = dict(re.findall(r'^(\w+) = \{[^}]*?texture = "([^"]+)"', read("common/goods/00_goods.txt"), re.M | re.S))
    out = ["# Cold War Project: brand goods of the firms in tools/companies/firms.tsv (docs/agents/areas/companies.md).",
           "# Generated by `python3 -m tools.companies.gen --write`. At most three prestige goods per base good (engine limit).", ""]
    for r in rows:
        if r["brand"]:
            out += [f"{r['brand_key']} = {{", f"\tbase_good = {r['good']}", "\tprestige_bonus = 0.1",
                    f'\ttexture = "{texture[r["good"]]}"', "}", ""]
    return "\n".join(out)


def newcomers(rows, factors):
    later = [(r["key"], r["hq"], r["main"], r["tech"], r["gates"]) for r in rows if r["tech"]]
    later += [(k, [s], b, t, []) for k, (s, b, t) in OLDER_NEWCOMERS.items()]
    out = ["# Cold War Project: the later firms of the companies system (docs/agents/areas/companies.md, \"Room for newcomers\").",
           "# Generated by `python3 -m tools.companies.gen --write` from tools/companies/firms.tsv.", "",
           "# Country scope. A firm of a later age could be founded here today, if only a company slot were free.",
           "cwp_company_newcomer_waiting = {", "\tOR = {"]
    for key, hq, main, tech, gates in later:
        out += ["\t\tAND = {", f"\t\t\thas_technology_researched = {tech}", f"\t\t\tNOT = {{ has_company = company_type:{key} }}",
                *one_or_many([f"cwp_company_hq_state = {{ STATE = {s} }}" for s in hq], 3),
                f"\t\t\tcwp_company_scale = {{ BUILDING = {main} LEVELS = {levels(main, factors)} }}",
                "\t\t\tany_scope_state = {", "\t\t\t\tis_incorporated = yes", "\t\t\t\tany_scope_building = {",
                f"\t\t\t\t\tis_building_type = {main}", "\t\t\t\t\tlevel >= 5 # the engine founds only on 5 levels in one state",
                "\t\t\t\t}", "\t\t\t}",
                *(f"\t\t\t{GATES[g]}" for g in gates), "\t\t}"]
    out += ["\t}", "}", "", "# Company scope. A real firm, not one of the generic companies.",
            "cwp_company_is_real_firm = {", "\tNOR = {",
            *(f"\t\tis_company_type = company_type:{key}" for key in
              re.findall(r"^(company_\w+) = \{", read("common/company_types/cwp_00_generic_companies.txt"), re.M)),
            "\t}", "}", "", "# Company scope. One of the later firms, which the newcomer rule never closes.",
            "cwp_company_is_newcomer = {", "\tOR = {",
            *(f"\t\tis_company_type = company_type:{key}" for key, *_ in later), "\t}", "}", ""]
    return "\n".join(out)


def older_firms():
    """Real firms of the hand-written files: keys whose history text exists."""
    keys = []
    for p in sorted(glob.glob("common/company_types/cwp_*.txt")):
        if "generic" not in p and "cwp_more_" not in p:
            keys += re.findall(r"^(company_\w+) = \{", read(p), re.M)
    return keys


def founding_event(rows):
    out = ["namespace = cwp_company_founding", "",
           "# Cold War Project: a real firm is founded (docs/agents/areas/companies.md). Player only, fired from",
           "# common/on_actions/cwp_company_on_actions.txt; scope:company is the firm.",
           "# Generated by `python3 -m tools.companies.gen --write`: the text picks the firm's own history.",
           "cwp_company_founding.1 = {", "\ttype = country_event", "\tplacement = root", "",
           "\ttitle = cwp_company_founding.1.t", "\tdesc = {", "\t\tfirst_valid = {"]
    for key in older_firms() + [r["key"] for r in rows]:
        out += ["\t\t\ttriggered_desc = {",
                f"\t\t\t\ttrigger = {{ scope:company = {{ is_company_type = company_type:{key} }} }}",
                f"\t\t\t\tdesc = {key}_desc", "\t\t\t}"]
    out += ["\t\t\tdesc = cwp_company_founding.1.d", "\t\t}", "\t}", "\tflavor = cwp_company_founding.1.f", "",
            *PICTURE.splitlines(),
            '\ton_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"',
            '\ticon = "gfx/interface/icons/event_icons/event_industry.dds"', "", "\tduration = 3", "",
            "\ttrigger = {", "\t\texists = scope:company", "\t}", "",
            "\t# Government orders: prestige, and the industrialists approve.",
            "\toption = {", "\t\tname = cwp_company_founding.1.a", "\t\tdefault_option = yes",
            "\t\tadd_modifier = { name = cwp_company_government_orders years = 5 }", "\t}",
            "\t# Research contracts: the firm works with the universities.",
            "\toption = {", "\t\tname = cwp_company_founding.1.b",
            "\t\tadd_modifier = { name = cwp_company_research_contracts years = 5 }", "\t}", "}", ""]
    return "\n".join(out)


def loc(rows, reused):
    out = ["l_english:"]
    q = lambda s: s.replace('"', "'")
    for r in rows:
        if (r["key"] in reused[0]) == reused[1]:
            out += [f' {r["key"]}: "{q(r["name"])}"', f' {r["key"]}_desc: "{q(r["history"])}"']
    if not reused[1]:
        out += [f' {r["brand_key"]}: "{r["brand"]}"' for r in rows if r["brand"]]
    return "\n".join(out) + "\n"


def main():
    rows, factors = load(), load_factors(".")
    icons, regions = json.load(open(VANILLA_ICONS)), json.load(open(REGIONS))
    files = {}
    for region in dict.fromkeys(r["region"] for r in rows):
        head = ["# Cold War Project: more real firms, 1946 to 2046 (docs/agents/areas/companies.md).",
                "# Generated by `python3 -m tools.companies.gen --write` from tools/companies/firms.tsv: edit the table, not this file.",
                "", ""]
        files[f"common/company_types/cwp_more_{region}_companies.txt"] = \
            "\n".join(head) + "\n".join(company(r, factors, icons, regions) for r in rows if r["region"] == region)
    files["common/prestige_goods/cwp_more_brand_prestige_goods.txt"] = prestige_goods(rows)
    files["common/scripted_triggers/cwp_company_newcomer_triggers.txt"] = newcomers(rows, factors)
    files["events/cwp_company_founding_events.txt"] = founding_event(rows)
    files["localization/english/cwp/companies/cwp_more_companies_l_english.yml"] = loc(rows, (icons, False))
    files["localization/english/replace/companies/cwp_more_companies_replace_l_english.yml"] = loc(rows, (icons, True))
    quality = prestige.load()
    base = {r["key"]: r["good"] for r in quality}
    for path in {*glob.glob("common/prestige_goods/*.txt"), *(p for p in files if p.startswith("common/prestige_goods/"))} \
            - {prestige.GOODS}:
        for key, body in prestige.entries(files.get(path) or read(path)):
            base[key] = re.search(r"base_good = (\w+)", body).group(1)
    companies = {p: files.get(p) or read(p)
                 for p in {*glob.glob("common/company_types/*.txt"), *(f for f in files if f.startswith("common/company_types/"))}}
    companies = {p: prestige.attach(t, quality, base) for p, t in sorted(companies.items())}
    files.update(companies)
    files.update(prestige.files(quality, factors, companies))
    techs = set()
    for p in glob.glob("common/technology/technologies/*.txt"):
        techs |= set(re.findall(r"^(\w+) = \{", read(p), re.M))
    bad = [f"{r['key']}: unknown technology {r['tech']}" for r in rows if r["tech"] and r["tech"] not in techs]
    bad += [f"{r['key']}: no region for {s}" for r in rows for s in r["hq"] if s not in regions]
    bad += [f"{r['key']}: history names a year after 1945 ({y})" for r in rows
            for y in re.findall(r"\b(?:19|20)\d\d\b", r["history"]) if int(y) > 1945]
    bad += prestige.check(quality, companies, base)
    if bad:
        sys.exit("\n".join(bad))
    stale = 0
    for path, text in files.items():
        same = os.path.exists(path) and read(path) == text
        stale += not same
        if "--write" in sys.argv and not same:
            open(path, "w", encoding="utf-8-sig", newline="\n").write(text)
    print(f"companies.gen: {len(rows)} firms, {sum(1 for r in rows if r['tech'])} of a later age, "
          f"{sum(1 for r in rows if r['brand'])} brand goods, {len(quality)} quality grades and origins, {stale} file(s) {'written' if '--write' in sys.argv else 'out of date'}")
    sys.exit(1 if stale and "--write" not in sys.argv else 0)


if __name__ == "__main__":
    main()
