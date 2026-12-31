#!/usr/bin/env python3
"""The country's own money sign on prices, wages, buildings, companies and trade too: the vanilla texts and windows named below.

    python3 tools/money_signs/prices.py VANILLA_GAME_DIR

Run make.py first. This one writes
  localization/english/replace/interface/cwp_money_sign_prices_l_english.yml   vanilla's texts with the sign
  the windows in WINDOWS under gui/       vanilla's files, "@money!" replaced and nothing else
and replaces "@money!" in the mod's own texts (localization/english/cwp). A window that the mod already has as its own
copy is not taken from vanilla again: only its "@money!" is replaced.
GDP, and a text that mentions it, keeps the general dollar: its figures are in dollars for every country (docs/agents/areas/money-signs.md).
"""
import glob
import os
import re
import sys

import make

TEXTS = ("interfaces triggers customized_tooltips straits effects ships companies diplomacy core modifiers alerts "
         "diplomatic_plays journal_entries tutorial").split()
# Left out on purpose. map_markers: one price tag per state on the map, read again and again. console: not for players.
# market_states_panel: GDP only. map_list_panel: GDP but for one column of the building list.
LEFT = {"map_markers", "console", "market_states_panel", "map_list_panel", "budget_panel", "topbar"}
WINDOWS = ("building_browser_panel building_details_panel companies_panel company_panel custom_tooltip goods_local_prices_panel "
           "goods_panel goods_state_panel graph_tooltips market_food_security_panel market_panel military_formation_panel "
           "outliner_pinnable_types panel_military pop_details_panel popups production_methods right_click_menu states_panel "
           "states_panel_buildings strait_panel table_tooltips world_market_panel").split()
HEAD = "# Cold War Project: same-name overwrite of the vanilla 1.15.3 file, written by tools/money_signs/prices.py. " \
       "Only change: the money sign.\n"
# Pictures that a window of vanilla's should not show as they are: the coins of a high price are amber, those on a button are not.
PICTURES = {"right_click_menu": ('generic_icons/coin_icon_10.dds"', 'generic_icons/cwp_sort_by_price.dds" # CWP')}
GDP = re.compile("gdp|^GOODS_DEPENDENCE_", re.I)
# Other texts hand these to a function in quotes, where another function might not be read.
QUOTED = {"INCOME_TAX_BREAKDOWN", "POLL_TAX_BREAKDOWN"}


def signed(text):
    """The text with the country's sign; a sign that is an argument inside [ ] stays."""
    out, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith("@money!", i) and not depth:
            out.append(make.READ)
            i += 7
            continue
        depth += (text[i] == "[") - (text[i] == "]")
        out.append(text[i])
        i += 1
    return "".join(out)


def texts(game):
    name = "cwp_money_sign_prices_l_english.yml"
    taken = {k: p for p in glob.glob(os.path.join(make.ROOT, "localization/english/**/*.yml"), recursive=True)
             if os.path.basename(p) != name for k, _ in make.loc_lines(p)}
    out = ["l_english:", " # Vanilla's other texts about money, with the country's sign in place of @money!. GDP keeps the dollar.",
           " # Written by tools/money_signs/prices.py: nothing else differs from vanilla."]
    for f in TEXTS:
        for key, text in make.loc_lines(os.path.join(game, f"localization/english/{f}_l_english.yml")):
            if "@money!" in text and key not in taken and key not in QUOTED and not GDP.search(key + text) and signed(text) != text:
                out.append(f" {key}: {signed(text)}")
    make.write("localization/english/replace/interface/" + name, "\n".join(out) + "\n")
    print(len(out) - 3, "texts")


def windows(game):
    for name in WINDOWS:
        path = os.path.join(make.ROOT, "gui", name + ".gui")
        own = os.path.exists(path) and not open(path, encoding="utf-8-sig").read().startswith(HEAD)
        text = open(path if own else os.path.join(game, "gui", name + ".gui"), encoding="utf-8-sig", newline="").read()
        if name in PICTURES:
            text = text.replace(*PICTURES[name])
        lines = [x if GDP.search(x) else x.replace("@money!", make.READ) for x in text.replace("\r\n", "\n").split("\n")]
        make.write(f"gui/{name}.gui", ("" if own else HEAD) + "\n".join(lines))
    known = LEFT | set(WINDOWS)
    for path in glob.glob(os.path.join(game, "gui/**/*.gui"), recursive=True):
        name = os.path.basename(path)[:-4]
        if name not in known and "@money!" in open(path, encoding="utf-8-sig").read():
            print("a vanilla window with @money! that this script does not know:", name)


def own_texts():
    for path in glob.glob(os.path.join(make.ROOT, "localization/english/cwp/**/*.yml"), recursive=True):
        if os.path.basename(path) == "cwp_money_sign_l_english.yml":
            continue
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        new = "".join(x if x.lstrip().startswith("#") or GDP.search(x) else signed(x) for x in text.splitlines(True))
        if new != text:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            print("own texts:", os.path.relpath(path, make.ROOT))


if __name__ == "__main__":
    texts(sys.argv[1])
    windows(sys.argv[1])
    own_texts()
