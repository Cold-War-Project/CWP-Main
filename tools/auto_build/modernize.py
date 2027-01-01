#!/usr/bin/env python3
"""Automatic modernization (docs/agents/areas/automatic-building.md): writes the steps from older production methods to newer ones.

python3 tools/auto_build/modernize.py          write common/scripted_effects/cwp_auto_modernize_rows.txt
python3 tools/auto_build/modernize.py --check  fail if the file is stale
python3 tools/auto_build/modernize.py --list   what is left to the player, and why

A line is a run of methods in one group, each a later step than the one before. A step stays with the player when it is the
first away from a method that needs no technology, makes other goods, needs a law or a company, is an alternative, would
switch off another method of the building, or costs more without saving labour or raising output.
"""
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "common/scripted_effects/cwp_auto_modernize_rows.txt"
sys.path.insert(0, str(ROOT / ".claude/tools"))
from click_load import Database, load, names, scalar  # noqa: E402

GATES = ("unlocking_laws", "disallowing_laws", "unlocking_principles", "unlocking_identity", "unlocking_religions",
         "unlocking_company_categories")
# Alternatives that the data can't tell from a later step.
# A line passes over them: plants on the method before go on to the one after.
ALTERNATIVES = {"pm_early_electric_arc_furnaces", "pm_advanced_electric_arc_furnaces"}
# Lines in buildings that sell nothing, where each step does the same job better. They cost the treasury, so they also wait
# for cwp_auto_money_allows. The methods left out are choices: "none" (whether to have it at all), nuclear weapons, what the
# spy halls work on. "-" marks a method that plants leave but don't take by themselves (the army's or the civilian
# launcher is an event's choice, and heavy lift costs three times as much). The refueled ship is a choice too: more lift for
# twice the cost.
# Buildings and methods that a branch doesn't have are passed over.
PUBLIC = {
    "building_cwp_air_base": [
        "pm_cwp_air_field_airstrip pm_cwp_air_field_runway pm_cwp_air_field_hardened pm_cwp_air_field_dispersed",
        "pm_cwp_air_wings_propeller pm_cwp_air_wings_jet pm_cwp_air_wings_missile pm_cwp_air_wings_multirole "
        "pm_cwp_air_wings_stealth pm_cwp_air_wings_uncrewed",
        "pm_cwp_air_defense_guns pm_cwp_air_defense_missiles pm_cwp_air_defense_integrated pm_cwp_air_defense_layered "
        "pm_cwp_air_defense_directed"],
    "building_cwp_intelligence_directorate": [
        "pm_cwp_spy_card_files pm_cwp_spy_punched_cards pm_cwp_spy_mainframes pm_cwp_spy_secure_networks "
        "pm_cwp_spy_bulk_collection pm_cwp_spy_machine_analysis"],
    "building_government_administration": [
        "pm_cwp_hl_general_wards pm_cwp_hl_specialist_departments pm_cwp_hl_intensive_care pm_cwp_hl_electronic_records"],
    "building_space_launch_complex": [
        "pm_space_converted_missile -pm_space_civilian_launcher -pm_space_heavy_lift pm_space_reusable_launcher"],
}
PARTS = 3  # each building type has its turn every third month


def amounts(block, pattern):
    """{name: amount} of the modifiers that match, over every block of a method."""
    found = collections.Counter()
    for key, _op, value in block:
        if isinstance(value, list):
            found.update(amounts(value, pattern))
        elif key and (m := re.fullmatch(pattern, key)):
            found[m[1]] += float(value)
    return found


class Method:
    def __init__(self, db, key, cost):
        block = db.methods[key]
        self.key, self.block = key, block
        self.era, self.tech = db.when(block)
        self.out = amounts(block, r"goods_output_(\w+)_add")
        self.use = amounts(block, r"goods_input_(\w+)_add")
        self.value = sum(cost[g] * v for g, v in self.out.items()) - sum(cost[g] * v for g, v in self.use.items())
        self.jobs = sum(amounts(block, r"building_employment_(\w+)_add").values())
        self.rate = sum(amounts(block, r"(building_throughput)_add").values())
        self.techs = [t for t in names(block, "unlocking_technologies")]


def lines(db):
    """[(building, [(method, goods it uses more of, saves labour only)], public)], and what is left out. The first method of
    a line, and any with None for goods, is only left, never taken."""
    cost = {k: float(scalar(v, "cost") or 0) for k, v in load(str(ROOT), "goods").items()}
    made = {k: Method(db, k, cost) for k in db.methods}
    keep, left = [], []
    for building, block in db.buildings.items():
        groups = [[made[m] for m in names(db.groups.get(g, []), "production_methods") if m in made]
                  for g in names(block, "production_method_groups")]
        if building == "building_nuclear_power_plant" or scalar(block, "buildable") == "no" or not any(
                v > 0 for g in groups for m in g for v in m.out.values()):
            continue  # it sells nothing (offices, universities, barracks), or is the player's own (nuclear plants)
        needs = [set(names(m.block, "unlocking_production_methods")) for g in groups for m in g]
        for group in groups:
            line = []
            old = group[0] if group else None
            for new in group[1:]:
                why, labour = None, False
                older = [m for m, _u, _l in line] or [old]
                if not new.tech:
                    why = "needs no technology"
                elif not old.tech:
                    why = "first step"
                elif new.key in ALTERNATIVES:
                    why = "an alternative beside the line"
                elif new.era < old.era or old.tech == new.tech:
                    why = "an alternative, not a later step"
                elif {g for g, v in old.out.items() if v > 0} != {g for g, v in new.out.items() if v > 0}:
                    why = "makes other goods"
                elif any(names(new.block, k) for k in GATES):
                    why = "needs a law or a company"
                elif any(n and new.key not in n and n & {m.key for m in older} for n in needs):
                    why = "would switch off another method"
                elif any(new.value < m.value for m in older):
                    labour = True
                    if new.jobs >= old.jobs and new.rate <= old.rate:
                        why = "costs more and saves no labour"
                if why:
                    if why != "needs no technology":
                        left.append((building, old.key, new.key, why))
                    if why in ("an alternative beside the line", "costs more and saves no labour"):
                        continue
                    if len(line) > 1:
                        keep.append((building, line, False))
                    line, old = [], new
                    continue
                line = line or [(old, [], False)]
                more = sorted({g for m in older for g, v in new.use.items() if v > max(m.use[g], 0)})
                line.append((new, more, labour))
                old = new
            if len(line) > 1:
                keep.append((building, line, False))
    for building, group in PUBLIC.items():
        for words in group if building in db.buildings else ():
            line = []
            for word in words.split():
                if (key := word.lstrip("-")) not in made:
                    continue
                new, older = made[key], [m for m, _u, _l in line]
                more = sorted({g for m in older for g, v in new.use.items() if v > max(m.use[g], 0)})
                line.append((new, None if word != key else more, any(new.jobs < m.jobs for m in older)))
            if any(more is not None for _m, more, _l in line[1:]):
                keep.append((building, line, True))
    return keep, left


def mark(building, method):
    return f"cwp_mod_{building.removeprefix('building_')}_{method.key.removeprefix('pm_')}"


def text(keep):
    out = ["# Cold War Project: written by tools/auto_build/modernize.py; don't edit. Automatic modernization.",
           "# Country scope, once a month for each player with the switch on. For each line of methods: which of them the country can",
           "# afford (cwp_mod_ok_N), then every plant on an older method takes the newest of these. Rules: cwp_auto_modernize_effects.txt."]
    by = collections.defaultdict(list)
    for building, line, public in keep:
        by[building].append((line, public))
    for part in range(PARTS):
        out += ["", f"cwp_auto_modernize_rows_{part} = {{"]
        for building in list(by)[part::PARTS]:
            out += ["\tif = {", f"\t\tlimit = {{ country_has_building_type_levels = {{ target = bt:{building} value >= 1 }} }}"]
            for line, public in by[building]:
                takes = [n for n in range(1, len(line)) if line[n][1] is not None]
                last = takes[-1]
                for n in takes:
                    method, more, _labour = line[n]
                    out += [f"\t\tset_local_variable = {{ name = cwp_mod_ok_{n} value = 0 }}", "\t\tif = {", "\t\t\tlimit = {"]
                    out += [f"\t\t\t\thas_technology_researched = {t}" for t in method.techs]
                    if public:
                        out += ["\t\t\t\tcwp_auto_money_allows = yes"]
                    if more:
                        out += ["\t\t\t\tmarket ?= {"]
                        out += [f"\t\t\t\t\tmg:{g} ?= {{ market_goods_pricier <= 0.25 }}" for g in more]
                        out += ["\t\t\t\t}"]
                    out += ["\t\t\t}", f"\t\t\tset_local_variable = {{ name = cwp_mod_ok_{n} value = 1 }}", "\t\t}"]
                out += ["\t\tif = {", "\t\t\tlimit = {", "\t\t\t\tOR = {"]
                out += [f"\t\t\t\t\tlocal_var:cwp_mod_ok_{n} = 1" for n in takes]
                out += ["\t\t\t\t}", "\t\t\t}", "\t\t\tevery_scope_state = {", "\t\t\t\tlimit = {",
                        f"\t\t\t\t\thas_building = {building}", "\t\t\t\t\tOR = {"]
                active = "is_production_method_active = {{ building_type = {} production_method = {} }}"
                out += [f"\t\t\t\t\t\t{active.format(building, m.key)}" for m, _u, _l in line[:last]]
                out += ["\t\t\t\t\t}", "\t\t\t\t}"]
                for n in reversed(takes):
                    method, _more, labour = line[n]
                    out += [f"\t\t\t\t{'if' if n == last else 'else_if'} = {{", "\t\t\t\t\tlimit = {",
                            f"\t\t\t\t\t\tlocal_var:cwp_mod_ok_{n} = 1"]
                    if n < last:  # not already on this method or a newer one
                        out += ["\t\t\t\t\t\tOR = {"]
                        out += [f"\t\t\t\t\t\t\t{active.format(building, m.key)}" for m, _u, _l in line[:n]]
                        out += ["\t\t\t\t\t\t}"]
                        out += [f"\t\t\t\t\t\tNOT = {{ has_variable = {mark(building, m)} }}" for m, more, _l in line[n + 1:]
                                if more is not None]
                    if labour:
                        out += ["\t\t\t\t\t\tstate_unemployment_rate <= 0.05"]
                    done = mark(building, method)
                    out += [f"\t\t\t\t\t\tcwp_auto_modernize_can = {{ BUILDING = {building} NEW = {method.key} DONE = {done} }}",
                            "\t\t\t\t\t}",
                            f"\t\t\t\t\tcwp_auto_modernize_state = {{ BUILDING = {building} NEW = {method.key} DONE = {done} }}",
                            "\t\t\t\t}"]
                out += ["\t\t\t}", "\t\t}"]
            out += ["\t}"]
        out += ["}"]
    return "\ufeff" + "\n".join(out) + "\n"


if __name__ == "__main__":
    keep, left = lines(Database(str(ROOT)))
    if "--list" in sys.argv:
        for row in left:
            print("{0[3]}: {0[0]} {0[1]} -> {0[2]}".format(row))
    if "--check" in sys.argv:
        stale = not OUT.exists() or OUT.read_text(encoding="utf-8") != text(keep)
        print(f"{OUT.name}: stale, run tools/auto_build/modernize.py" if stale else "modernize: up to date")
        sys.exit(stale)
    OUT.write_text(text(keep), encoding="utf-8", newline="\n")
    print(sum(more is not None for _b, line, _p in keep for _m, more, _l in line[1:]), "steps written; left to the player:",
          dict(collections.Counter(r[3] for r in left)))
