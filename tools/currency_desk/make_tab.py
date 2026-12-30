#!/usr/bin/env python3
"""Write gui/cwp_fx_currency_tab.gui, the Currency tab of the budget panel.

    python3 tools/currency_desk/make_tab.py [--without gold,fx,bank]

The dial is a stack of pictures (draw.py; places in layers.json). A state is shown by making its picture visible:
one hand per angle, one lit zone per step. The panel is 530 points wide. Frames, buttons and rings are vanilla
types, so an interface skin reaches them; the tab holds no word at all, only two numbers, and every picture has a
tooltip. --without leaves out a part whose rules are not in the build.
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ART = "gfx/interface/cwp_currency_desk/"
ME = "GuiScope.SetRoot( GetPlayer.MakeScope ).End"
PLACE = json.load(open(os.path.join(HERE, "layers.json")))


def sv(v):
    """A value that cwp_fx_store_view wrote down for the player's country."""
    return f"GetPlayer.MakeScope.Var('cwp_fx_v_{v}').GetValue"


def eq(v, n):
    return f"EqualTo_CFixedPoint( {sv(v)}, '(CFixedPoint){n}' )"


def more(v, n):
    return f"GreaterThan_CFixedPoint( {sv(v)}, '(CFixedPoint){n}' )"


def flag(k):
    return eq(k, 1)


def shown(k):
    """A button's own question, asked while the tab is open."""
    return f"GetScriptedGui('cwp_fx_{k}_sgui').IsShown( {ME} )"


def both(*t):
    out = t[-1]
    for x in reversed(t[:-1]):
        out = f"And( {x}, {out} )"
    return out


class Tab:
    def __init__(self):
        self.lines = []
        self.depth = 0

    def put(self, *lines):
        for x in lines:
            if x.startswith("}"):
                self.depth -= 1
            self.lines.append("\t" * self.depth + x if x else "")
            if x.endswith("{"):
                self.depth += 1

    def layer(self, name, visible=None, inside=(0, 0)):
        """One picture of the desk at its own place."""
        x, y, w, h = PLACE[name]
        self.put("icon = {", f"position = {{ {x - inside[0]} {y - inside[1]} }}", f"size = {{ {w} {h} }}",
                 f'texture = "{ART}{name}.dds"', "alwaystransparent = yes")
        if visible:
            self.put(f'visible = "[{visible}]"')
        self.put("}")

    def spot(self, x, y, w, h, tooltip, visible=None):
        """A clear area that carries a tooltip."""
        self.put("widget = {", f"position = {{ {x} {y} }}", f"size = {{ {w} {h} }}")
        if visible:
            self.put(f'visible = "[{visible}]"')
        self.put(f'tooltip = "{tooltip}"', "}")

    def ring(self, kind, share, size, visible=None):
        self.put(f"round_progress_{kind} = {{", f"size = {{ {size} {size} }}", "parentanchor = center",
                 "alwaystransparent = yes",
                 f'value = "[FixedPointToFloat( {sv(share)} )]"', "min = 0", "max = 1")
        if visible:
            self.put(f'visible = "[{visible}]"')
        self.put("}")

    def button(self, key, icon, size, place="parentanchor = center", ask=True):
        """A vanilla round button bound to the scripted GUI cwp_fx_<key>_sgui. ask=False: its frame already knows."""
        self.put("button_icon_round_big_action = {", f"size = {{ {size} {size} }}", place)
        if ask:
            self.put(f'visible = "[{shown(key)}]"')
        self.put(
                 f"onclick = \"[GetScriptedGui('cwp_fx_{key}_sgui').Execute( {ME} )]\"",
                 f"enabled = \"[GetScriptedGui('cwp_fx_{key}_sgui').IsValid( {ME} )]\"",
                 f'tooltip = "cwp_fx_{key}_tt"',
                 'blockoverride "icon_size" {', "size = { 66% 66% }", "}",
                 'blockoverride "icon" {', f'texture = "{ART}icon_{icon}.dds"', "}", "}")


def desk(t, bank, fx, gold):
    t.put("", "# The desk: the dial with the national currency on its hub.",
          "widget = {", "size = { 530 318 }")
    if fx:
        alarm = flag("counting")
        t.layer("alarm", alarm)
    t.layer("dial")
    for z in range(4):
        t.layer(f"zone_{z}", eq("inf", z))
        t.layer(f"next_{z}", eq("next", z))
    t.put("", "# Lower half: gold, the exchange rate, a float's water or a closed shutter.")
    t.layer("low_plain", eq("low", 0))
    t.layer("low_water", eq("low", 3))
    t.layer("low_shutter", eq("low", 4))
    if fx:
        t.put("widget = {", "size = { 530 318 }", f'visible = "[{eq("low", 2)}]"')
        t.layer("low_rate")
        for z in range(5):
            t.layer(f"rate_{z}", eq("zone", z))
        t.layer("par_mark")
        for i in range(21):
            t.layer(f"hand_{i}", eq("hand", i))
        t.put("}")
    if gold:
        t.put("widget = {", "size = { 530 318 }", f'visible = "[{eq("low", 1)}]"')
        t.layer("low_gold")
        for i in range(10):
            t.layer(f"cell_{i}", both(eq("cover_band", 0), more("cover", i * 10)))
        for i in range(5):
            t.layer(f"cell_thin_{i}", both(eq("cover_band", 1), more("cover", i * 10)))
        for i in range(3):
            t.layer(f"cell_run_{i}", both(eq("cover_band", 2), more("cover", i * 10)))
        t.put("}")
    t.put("", "# This year's points of inflation. A subject has none of its own.",
          "widget = {", "size = { 530 318 }", f'visible = "[{f"Not( {flag("locked")} )"}]"')
    for p in range(8):
        t.layer(f"needle_{p}", eq("points", p))
    t.put("}", "", "# The coin.")
    t.layer("hub_key", flag("key"))
    if fx:
        t.layer("cracks", flag("counting"))
    t.put("widget = {", "position = { 231 129 }", "size = { 68 68 }", "alwaystransparent = yes",
          "textbox = {", "parentanchor = center", "autoresize = yes", "align = center|nobaseline", "fontsize = 62",
          "raw_text = \"[GetPlayer.MakeScope.Var('cwp_money_sign').GetFlagName]\"", "alwaystransparent = yes", "}", "}")
    t.put("", "# The plaque: a price tag with arrows, or a queue where the state sets prices.")
    for z in range(4):
        t.layer(f"prices_{z}", both(f"Not( {flag('planned')} )", eq("inf", z)))
        t.layer(f"queue_{z}", both(flag("planned"), eq("inf", z)))
    t.layer("glass", flag("locked"))
    t.spot(118, 16, 294, 128, "cwp_fx_prices_tt")
    t.spot(118, 180, 294, 134, "cwp_fx_abroad_tt")
    t.spot(207, 105, 116, 116, "cwp_fx_coin_tt")

    t.put("", "# The interest rate: the one number that has to be compared with others.")
    t.layer("rate_plate")
    t.put("icon = {", "position = { 54 32 }", "size = { 22 22 }", "alwaystransparent = yes",
          'texture = "gfx/interface/icons/cwp_icons/central_bank.dds"', "}")
    t.put("textbox = {", "position = { 25 48 }", "size = { 80 32 }", "align = center|nobaseline",
          'text = "cwp_fx_tab_interest"', "using = fontsize_large", 'tooltip = "[GetPlayer.GetInterestRateTooltip]"', "}")

    t.put("", "# The emergency place: a price freeze, or a new currency.",
          "widget = {", "position = { 426 18 }", "size = { 84 84 }")
    t.button("freeze", "snow", 68)
    t.button("reform", "newcur", 68)
    t.put("widget = {", "size = { 100% 100% }", f'visible = "[{flag("freeze_on")}]"', 'tooltip = "cwp_fx_freeze_on_tt"')
    t.ring("default", "freeze_share", 76)
    t.put("icon = {", "size = { 44 44 }", "parentanchor = center", f'texture = "{ART}icon_snow.dds"',
          "alwaystransparent = yes", "}", "}", "}")

    t.put("", "# What the currency hangs on.")
    for n, k in ((1, "moor_vault"), (3, "moor_chain"), (5, "moor_rod"), (6, "moor_closed")):
        t.layer(k, eq("moor", n))
    if fx:
        t.layer("moor_broken", eq("moor", 4))
    if gold:
        t.layer("moor_vault_run", eq("moor", 2))
    t.spot(424, 196, 80, 66, "cwp_fx_abroad_tt", f"Or( {eq('moor', 1)}, Or( {eq('moor', 2)}, {eq('moor', 6)} ) )")
    on_flag = f"And( {more('moor', 2)}, Not( {eq('moor', 6)} ) )"
    t.put("widget = {", "position = { 428 200 }", "size = { 72 48 }", f'visible = "[{on_flag}]"',
          "small_flag_no_interact = {", "datacontext = \"[GetPlayer.MakeScope.Var('cwp_fx_anchor').GetCountry]\"",
          "scale = 1.5", 'tooltip = "cwp_fx_anchor_tt"', "}", "}")
    if gold:
        for n in range(6):
            t.layer(f"ingots_{n}", eq("ingots", n))
        t.spot(430, 252, 76, 26, "cwp_fx_ingots_tt", more("ingots", -1))
    if bank:
        t.put("", "# The banks: a cracked column for every point of fragility.")
        for n in range(7):
            t.layer(f"bank_{n}", eq("bank", n))
        t.spot(10, 180, 112, 90, "cwp_fx_bank_tt", more("bank", -1))
        t.button("rescue", "buoy", 50, place="position = { 40 264 }")
    t.put("}")


def strip(t, gold):
    t.put("", "# A run on the currency or thin gold: the months left and the ways out.",
          "widget = {", "size = { 530 96 }", f'visible = "[{flag("strip")}]"',
          "background = {", "using = entry_bg_simple", "}",
          "flowcontainer = {", "parentanchor = center", "direction = horizontal", "spacing = 24",
          "ignoreinvisible = yes",
          "widget = {", "size = { 84 84 }", f'visible = "[{flag("counting")}]"',
          'tooltip = "cwp_fx_left_tt"')
    t.ring("bad", "left_share", 80)
    t.put("textbox = {", "size = { 60 40 }", "parentanchor = center", "align = center|nobaseline",
          'text = "cwp_fx_tab_left"', "using = fontsize_xl", "alwaystransparent = yes", "}", "}")
    for key, icon in [("devalue", "dev"), ("defend", "shield"), ("float", "float")] + ([("close", "close")] if gold else []):
        t.put("widget = {", "size = { 76 76 }", "parentanchor = vcenter", f'visible = "[{shown(key)}]"')
        if key == "defend":
            glow(t, flag("defending"))
        t.button(key, icon, 66, ask=False)
        if key == "defend":		# what it still needs
            t.put("icon = {", "size = { 28 28 }", "parentanchor = bottom|right", f'texture = "{ART}cause_tight.dds"',
                  f'visible = "[{flag("need_tight")}]"', 'tooltip = "cwp_fx_defend_tt"', "}")
        t.put("}")
    t.put("}", "}")


def glow(t, visible):
    t.put("icon = {", "using = highlighted_circle_selection_big", f'visible = "[{visible}]"', "alwaystransparent = yes",
          "}")


def causes(t, fx):
    t.put("", "# Why prices rise: one disc for each cause at work, one bead for each point.",
          "flowcontainer = {", "parentanchor = hcenter", "direction = horizontal", "spacing = 24",
          "ignoreinvisible = yes")
    rows = [("print", "print"), ("old_print", "oldnote"), ("war", "helmet"), ("staples", "bread"), ("easy", "easy"),
            ("tight", "tight")] + ([("imports", "ship")] if fx else [])
    for key, art in rows:
        down = key == "tight"
        t.put("widget = {", "size = { 48 60 }",
              f'visible = "[{eq(f"c_{key}", -1) if down else more(f"c_{key}", 0)}]"', f'tooltip = "cwp_fx_c_{key}_tt"',
              "icon = {", "size = { 44 44 }", "parentanchor = top|hcenter", f'texture = "{ART}cause_{art}.dds"',
              "alwaystransparent = yes", "}",
              "flowcontainer = {", "parentanchor = bottom|hcenter", "direction = horizontal", "ignoreinvisible = yes")
        for n in range(3 if key == "print" else 1 if down or key == "war" else 2):
            t.put("icon = {", "size = { 12 12 }", f'texture = "{ART}bead_{"down" if down else "up"}.dds"',
                  "alwaystransparent = yes")
            if n:
                t.put(f'visible = "[{more(f"c_{key}", n)}]"')
            t.put("}")
        t.put("}", "}")
    t.put("}")


def lever(t):
    t.put("", "# The central bank: tight money, neutral, easy money, the printing press. The ring of the held one fills",
          "# until its next effect on prices.",
          "widget = {", "size = { 530 88 }", f'visible = "[{flag("own_policy")}]"',
          "background = {", "using = entry_bg_simple", "}",
          "flowcontainer = {", "parentanchor = center", "direction = horizontal", "ignoreinvisible = yes")
    for i, (key, n) in enumerate((("tight", 1), ("neutral", 0), ("easy", -1), ("print", -2))):
        seen = [f'visible = "[{flag("loose")}]"'] if n < 0 else []
        if i:
            t.put("widget = {", "size = { 32 80 }", *seen,
                  "icon = {", f"size = {{ {PLACE['rail'][2]} {PLACE['rail'][3]} }}", "parentanchor = center",
                  f'texture = "{ART}rail.dds"', "}", "}")
        t.put("widget = {", "size = { 80 80 }", *seen)
        glow(t, eq("policy", n))
        if n:
            t.ring("default" if n > 0 else "bad", "policy_share", 78, eq("policy", n))
        t.button(key, key, 62, ask=False)
        # The held one cannot be pressed, and a dead button turns its picture gray: the same picture once more, bright
        t.put("icon = {", "size = { 41 41 }", "parentanchor = center", f'texture = "{ART}icon_{key}.dds"',
              f'visible = "[{eq("policy", n)}]"', "alwaystransparent = yes", "}")
        t.put("}")
    t.put("}", "}")


def area(t):
    t.put("", "# The currency area: the key currency's country, and who holds a fixed rate to it (counted each January).",
          "widget = {", "size = { 530 8 }", f'visible = "[{flag("area")}]"', "}",
          "flowcontainer = {", f'visible = "[{flag("area")}]"', "direction = horizontal", "minimumsize = { 530 -1 }",
          "margin = { 14 10 }", "spacing = 12",
          "background = {", "using = entry_bg_simple", "}",
          "widget = {", "size = { 56 40 }", 'tooltip = "cwp_fx_area_tt"',
          "small_flag_no_interact = {", "parentanchor = center",
          "datacontext = \"[GetGlobalVariable('cwp_fx_key').GetCountry]\"", "alwaystransparent = yes", "}", "}",
          "cwp_ui_flags = {", "parentanchor = vcenter",
          "blockoverride \"flags_list\" {", "datamodel = \"[GetGlobalList('cwp_fx_area')]\"", "}",
          'blockoverride "flags_wrap" {', "datamodel_wrap = 13", "}", "}", "}")


def build(without=()):
    t = Tab()
    bank, fx, gold = ("bank" not in without, "fx" not in without, "gold" not in without)
    t.put("# Cold War Project: the Currency tab of the budget panel (docs/agents/areas/currency.md).",
          "# Written by tools/currency_desk/make_tab.py: change that file, not this one. The tab is put into the panel by",
          "# two marked blocks in gui/budget_panel.gui (.claude/tools/make_budget_tab_override.py).",
          "", "types cwp_fx_types", "{")
    t.depth = 1
    t.put("type cwp_fx_currency_tab = flowcontainer {",
          "visible = \"[InformationPanel.IsTabSelected('cwp_currency')]\"", 
          "# default_content_fade, and the step that fills what an older save does not have", "state = {", "name = _show",
          "using = default_show_properties",
          f"on_finish = \"[GetScriptedGui('cwp_fx_open_tab_sgui').Execute( {ME} )]\"", "}",
          "state = {", "name = _hide", "duration = 0", "alpha = 0", "}",
          "direction = vertical", "using = default_list_position", "",
          "flowcontainer = {", f'visible = "[{shown("tab")}]"', "direction = vertical", "spacing = 8",
          "ignoreinvisible = yes")
    desk(t, bank, fx, gold)
    if fx:
        strip(t, gold)
    causes(t, fx)
    lever(t)
    area(t)
    t.put("}", "}")
    t.lines.append("}")
    return "\n".join(t.lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--without", default="")
    ap.add_argument("--out", default=os.path.join(ROOT, "gui", "cwp_fx_currency_tab.gui"))
    a = ap.parse_args()
    with open(a.out, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(build([x for x in a.without.split(",") if x]))


if __name__ == "__main__":
    main()
