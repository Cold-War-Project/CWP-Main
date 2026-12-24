"""Test scenes for the war room skin: the main screen with an open journal entry, and an event
window, laid out by hand from the vanilla .gui files and drawn with the real templates and
textures. The same scene is drawn in every look, so that two looks can be compared.

    python3 scene.py <out.png> --vanilla <folder with game/>... [--gui <vanilla gui folder>]
                     [--skin <skin folder>] [--mod <mod root>] [--scale 2] [--scene main|event|kit|wide]
                     [--board <picture behind the windows>] [--crop x,y,w,h]
"""
import argparse
import os

import numpy as np
from PIL import Image

from gui_sprite import Canvas, Painter, Textures
from pdx_gui import Library, parse, props

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

WHITE, TEXT, GREY = (.94, .95, .88), (.76, .74, .72), (.6, .57, .55)
RED, GREEN, YELLOW, GOLD = (.88, .34, .34), (.39, .67, .33), (1, .97, .66), (1, .674, .454)

TOPBAR = '''
texture = "gfx/interface/main_hud/topbar_bg.dds" spriteType = Corneredstretched
spriteborder = { 0 0 } spriteborder_bottom = 94 spriteborder_right = 100 texture_density = 2 %s
modify_texture = { texture = "gfx/interface/backgrounds/default_bg_shading.dds" spriteType = Corneredstretched
	spriteborder = { 0 0 } blend_mode = overlay alpha = 0.5 }
modify_texture = { using = texture_velvet }
modify_texture = { using = fancy_pattern }'''
SIDE_DEC = '''
texture = "gfx/interface/main_hud/%s.dds" spriteType = Corneredstretched
spriteborder = { 0 0 } spriteborder_bottom = 94 spriteborder_right = 110 texture_density = 2 %s'''
POPUP = '''
texture = "gfx/interface/backgrounds/popup_bg.dds" spriteType = Corneredstretched spriteborder = { 90 90 }
texture_density = 2
modify_texture = { texture = "gfx/interface/backgrounds/default_bg_shading.dds" spriteType = Corneredstretched
	spriteborder = { 0 0 } blend_mode = overlay }
modify_texture = { using = texture_velvet }'''
TOOLTIP = '''
texture = "gfx/interface/tooltip/tooltip_bg.dds" spriteType = CorneredTiled spriteborder = { 48 48 }
texture_density = 2
modify_texture = { texture = "gfx/interface/backgrounds/default_bg_shading.dds" spriteType = Corneredstretched
	spriteborder = { 0 0 } blend_mode = overlay }
modify_texture = { using = texture_velvet }'''
FILLER = '''
texture = "gfx/interface/backgrounds/sidepanel_filler.dds" spriteType = CorneredTiled spriteborder = { 0 0 }
spriteborder_right = 80 margin_top = -100
modify_texture = { texture = "gfx/interface/backgrounds/default_bg_shading.dds" spriteType = Corneredstretched
	spriteborder = { 0 0 } blend_mode = overlay }
modify_texture = { using = texture_velvet }
modify_texture = { using = fancy_pattern_2 }'''
SIDE_FRAME = '''
spriteType = Corneredtiled spriteborder = { 10 0 } margin = { 3 0 } margin_top = -100
texture = "gfx/interface/backgrounds/side_frame.dds" texture_density = 2
modify_texture = { texture = "gfx/interface/backgrounds/default_bg_shading.dds" spriteType = Corneredstretched
	spriteborder = { 0 0 } blend_mode = overlay alpha = 1 }'''
EVENT_INNER = '''
texture = "gfx/interface/event_window/event_inner_frame.dds" spriteType = Corneredtiled spriteborder = { 25 25 }
spriteborder_right = 610 spriteborder_top = 600 texture_density = 2
modify_texture = { texture = "gfx/interface/backgrounds/default_bg_shading.dds" spriteType = Corneredstretched
	spriteborder = { 0 0 } blend_mode = overlay }
modify_texture = { using = texture_velvet }'''

EVENT_PICTURE = '''
texture = "%s"
modify_texture = { texture = "gfx/interface/masks/fade_horizontal_right.dds" spriteType = Corneredstretched
	spriteborder = { 45 45 } spriteborder_bottom = 0 blend_mode = alphamultiply texture_density = 2 }'''


class Scene(Painter):
    def snippet(self, text, x, y, w, h, **kw):
        self.nodes(self.lib.expand(parse(text)), x, y, w, h, **kw)

    def bar(self, kind, x, y, w, h, value, frame=True, glow=True):
        """progressbar_properties: empty, filled part cut at the value, glow, frame."""
        layer = '''texture = "gfx/interface/progressbar/%s.dds" spriteType = Corneredtiled spriteborder = { 4 4 }
			texture_density = 2 using = progressbar_texture_properties'''
        self.snippet(layer % "progressbar_empty", x, y, w, h)
        full = Canvas(w, h, self.c.scale)
        n = max(0, round(w * value * self.c.scale))
        keep = self.c.rgb.copy()
        self.snippet(layer % ("progressbar_" + kind), x, y, w, h)
        s = self.c.scale
        x0, y0 = round(x * s), round(y * s)
        done = self.c.rgb[y0:y0 + round(h * s), x0:x0 + n].copy()
        self.c.rgb[:] = keep
        self.c.rgb[y0:y0 + round(h * s), x0:x0 + n] = done
        if glow and value > 0.02:
            gw = min(30, w * value)
            self.icon(f"progressbar/progressbar_{kind}_glow.dds", x + w * value - gw, y, gw, h, 0.5)
            self.icon(f"progressbar/progressbar_{kind}_glow_line.dds", x + w * value - 2, y, 2, h, 0.8)
        if frame:
            self.icon("progressbar/progressbar_frame.dds", x - 3, y - 3, w + 6, h + 6,
                      spriteType="Corneredstretched", spriteborder=[6, 6], texture_density=2)

    def two_way(self, x, y, value):
        layer = '''texture = "gfx/interface/progressbar/%s.dds" spriteType = Corneredtiled spriteborder = { 4 4 }
			texture_density = 2 using = progressbar_texture_properties'''
        self.snippet(layer % "progressbar_empty", x, y, 60, 6)
        n = abs(value) * 30
        if n > 1:
            self.snippet(layer % ("progressbar_green" if value > 0 else "progressbar_bad"),
                         x + (30 if value > 0 else 30 - n), y, n, 6)
        self.icon("progressbar/progressbar_frame.dds", x - 3, y - 3, 66, 12, spriteType="Corneredstretched",
                  spriteborder=[6, 6], texture_density=2)

    def round_button(self, x, y, size, icon, big=False, kind="", glow=False):
        k = "big" if big else "small"
        self.icon(f"buttons/round_button_{k}_bg.dds", x, y, size, size)
        self.icon(f"buttons/round_button_{k}_wood{kind}.dds", x, y, size, size)
        self.icon(f"buttons/round_button_{k}_frame.dds", x, y, size, size)
        if icon:
            m = size * .12
            self.icon(icon, x + m, y + m, size - 2 * m, size - 2 * m)

    def button(self, x, y, w, h, label, kind="default_button", frame=1, size=17, icon=None):
        """A button template with its children in the game's order: stripes of a disabled button, bevel,
        primary ornament and frame. The last two show only where the template switches them on."""
        nodes = self.lib.expand(self.lib.templates[kind])
        self.nodes(nodes, x, y, w, h, frame=frame)
        for n in nodes:
            if n.kind != "node" or n.key not in ("button", "margin_widget", "icon"):
                continue
            kid = self.lib.expand(n.value, n.scope)
            if any(k.kind == "prop" and k.key == "visible" and str(k.value) == "no" for k in kid):
                continue
            if n.key == "button":
                self.nodes(kid, x, y, w, h, .2, frame=2 if frame == 3 else 1)
            elif n.key == "margin_widget":
                m = props(kid).get("margin", [2, 2])
                for q in kid:
                    if q.kind == "node" and q.key == "icon":
                        self.nodes(self.lib.expand(q.value, q.scope), x + m[0], y + m[1], w - 2 * m[0], h - 2 * m[1], .7)
            elif w > 4:
                self.nodes(kid, x, y, w, h)
        if icon:
            self.icon(icon, x + 8, y + h / 2 - 13, 26, 26)
        self.text(label, x + w / 2, y + h / 2, size, GREY if frame == 3 else (.86, .85, .80), "body", "center")

    def widgets(self, nodes, x, y, w, h):
        """The backgrounds of a type and of its child widgets, with half widths anchored left or right."""
        self.nodes([n for n in nodes if n.key == "background"], x, y, w, h)
        for n in nodes:
            if n.kind == "node" and n.key == "widget":
                kid = self.lib.expand(n.value, n.scope)
                half = any(q.key == "size" and any("50%" in str(i.value) for i in q.value) for q in kid if q.kind == "node")
                kw = w / 2 if half else w
                self.widgets(kid, x + (w - kw if str(props(kid).get("parentanchor")) == "right" else 0), y, kw, h)

    def popup(self, x, y, w, h, title, subtitle=None):
        """Body, title plate, texts and, on top of them, the frame."""
        self.snippet(POPUP, x, y, w, h)
        self.nodes(self.lib.type_body("popup_top_header")[1], x, y, w, 82)
        self.icon("backgrounds/popup_header_divider.dds", x, y + 74, w, 8, spriteType="Corneredtiled",
                  spriteborder=[120, 0], texture_density=2)
        self.text(title, x + w / 2, y + 40, 34, WHITE, "head", "center")
        if subtitle:
            self.text(subtitle, x + w / 2, y + 68, 16, TEXT, align="center")
        self.icon("backgrounds/popup_bg_frame.dds", x, y, w, h, spriteType="Corneredstretched",
                  spriteborder=[120, 90], texture_density=2)

    def flag(self, x, y, w, h):
        a = np.zeros((h * 4, w * 4, 3), np.uint8)
        for i in range(13):
            a[i * h * 4 // 13:(i + 1) * h * 4 // 13] = (178, 34, 52) if i % 2 == 0 else (240, 240, 235)
        a[:7 * h * 4 // 13, :int(w * 1.6)] = (60, 59, 110)
        self.picture(Image.fromarray(a), x, y, w, h)

    # --- parts of the main screen ------------------------------------------------------------
    def topbar(self):
        self.snippet(TOPBAR % "", 0, 0, 705, 80)
        self.snippet(SIDE_DEC % ("topbar_side_dec", ""), 0, 0, 705, 80)
        self.flag(8, 8, 104, 54)
        T = "icons/topbar/"
        for i, (ic, val, col, v) in enumerate([
                (T + "bureaucracy_icon.dds", "-10.6K", RED, -.2), (T + "authority_icon.dds", "+408", GREEN, .75),
                (T + "influence_icon.dds", "+1.79K", GREEN, .9), (T + "convoys.dds", "0", WHITE, 0),
                (T + "income_power_icon.dds", "-73.8K", RED, None)]):
            x = 130 + i * 112
            self.icon(ic, x, 5, 32, 32)
            self.text(val, x + 35, 17, 20, col, "bold")
            if v is None:
                self.bar("gold", x + 40, 30, 60, 6, .22, glow=False)
            else:
                self.two_way(x + 40, 30, v)
        self.template("dark_area_rounded", 116, 40, 528, 35)
        G = "icons/generic_icons/"
        x = 122
        for ic, val, w in [("gdp", "638.6M", 88), ("literacy", "68.3%", 84), ("population", "141M", 78),
                           ("population_radical", "1.66M", 82), ("population_loyalist", "153K", 80)]:
            self.icon(G + ic + ".dds", x, 45, 26, 26)
            self.text(val, x + 28, 58, 17, WHITE, "bold")
            x += w + 14

    def situations(self):
        for i, ic in enumerate(["event_map", "event_industry", "event_military", "event_trade"]):
            x = 716 + i * 70
            self.icon("current_situations/current_situation_button.dds", x, -2, 72, 72)
            self.icon(f"icons/event_icons/{ic}.dds", x + 11, 9, 50, 50)
            self.icon("current_situations/current_situation_button_frame.dds", x, -2, 72, 72)

    def clock(self):
        self.snippet(TOPBAR % "mirror = horizontal", 1510, 76, 410, 75)
        self.snippet(SIDE_DEC % ("topbar_side_dec_simple", "mirror = horizontal"), 1510, 76, 410, 75)
        for i, (ic, t) in enumerate([("has_construction", "235/235"), ("ship_construction", "1999/2665")]):
            self.button(1533, 83 + i * 28, 155, 27, t, size=16)
            self.icon(f"icons/state_status_icons/{ic}.dds", 1530, 82 + i * 28, 29, 29)
        for i, ic in enumerate(["government_building_icon", "privately_owned_building_icon"]):
            self.icon(f"icons/generic_icons/{ic}.dds", 1700, 78 + i * 32, 32, 32)
            self.bar("default", 1735, 86 + i * 32, 150, 14, [.62, .85][i], glow=False)
            self.text(["0", "+3"][i], 1905, 93 + i * 32, 17, WHITE, "bold", "right")
        self.snippet(TOPBAR % "mirror = horizontal", 1480, 0, 440, 80)
        self.snippet(SIDE_DEC % ("topbar_side_dec", "mirror = horizontal"), 1480, 0, 440, 80)
        self.text("February 2, 1946", 1520, 15, 17, TEXT, "body")
        self.bar("white", 1522, 33, 166, 14, .68, glow=False)
        self.text("Friday", 1528, 40, 12, GREY)
        self.icon("icons/generic_icons/timekeeper_night.dds", 1670, 33, 13, 13)
        x, y = 1698, 1
        self.icon("main_hud/speedometer_bg_behind.dds", x, y, 164, 72)
        self.icon("main_hud/speedometer_bg.dds", x, y, 164, 72)
        self.icon("main_hud/play_button.dds", x + 8, y + 40, 35, 27, framesize=[70, 54], frame=1)
        self.icon("main_hud/pause_icon.dds", x + 10, y + 14, 37, 33)
        self.icon("main_hud/speedometer_current_speed.dds", x + 47, y + 4, 110, 64, framesize=[220, 128], frame=4)
        self.icon("main_hud/speedometer_pointer.dds", x + 62, y + 18, 80, 50, framesize=[160, 100], frame=4)
        for i, ic in enumerate(["message_settings", "menu", "vickypedia", "music_player"]):
            self.round_button(1858 + (i % 2) * 30, 9 + (i // 2) * 32, 28, f"buttons/button_icons/{ic}.dds")

    def sidebar(self):
        y = 184
        for n, h in ((1, 171), (2, 50), (2, 50), (3, 230), (4, 40), (5, 128)):
            self.icon(f"main_hud/sidebar_skin_bg_{n}.dds", 0, y, 50, h)
            y += h
        big = ["pol", "budget", "production_overview", "trade_overview", "mil", "powerblocs"]
        for i, ic in enumerate(big):
            name = ic + ("_btn" if ic != "powerblocs" else "")
            self.round_button(2, 207 + i * 50, 46, f"main_hud/{name}.dds", kind="", glow=i == 0)
        for i, ic in enumerate(["dip", "tech", "society", "pops", "journal", "companies"]):
            self.round_button(4, 526 + i * 40, 38, f"main_hud/{ic}_btn.dds")
        self.round_button(4, 786, 38, "main_hud/maplist_btn.dds")

    def lens(self):
        x = 730
        self.icon("main_hud/lens_toolbar_bg.dds", x, 1000, 460, 80)
        for i, ic in enumerate(["production_lens_button", "political_lens_button", "diplomatic_lens_button", "military_lens_button"]):
            p = f"icons/lens_toolbar_icons/{ic}.dds"
            if self.t.path("gfx/interface/" + p) is None:
                p = "icons/lens_toolbar_icons/diplomatic_lens_button.dds"
            self.round_button(x + 77 + i * 77, 1004, 74, p, big=True)
        self.icon("backgrounds/round_button_bg.dds", x + 30, 1032, 46, 46)
        self.icon("backgrounds/round_button_bg.dds", x + 384, 1032, 46, 46)
        self.icon("main_hud/lens_map_info.dds", x + 387, 1035, 40, 40)

    def section_button(self, x, y, w, label, count, right=False, open_=True):
        self.template("expand_button_bg_left_fade" if right else "expand_button_bg_right_fade", x, y, w, 30)
        self.icon("buttons/expand_arrow_expanded.dds" if open_ else "buttons/expand_arrow.dds", x + 2, y + 5, 20, 20)
        self.text(label, x + 24, y + 15, 17, TEXT)
        self.text(count, x + w - 30, y + 15, 16, TEXT, "bold", "right")
        self.icon("outliner/pinned_icon.dds", x + w - 24, y + 5, 20, 20)

    def outliner(self):
        x = 1576
        self.template("paper_bg", x, 160, 338, 450, alpha=.85)
        self.template("default_header_bg", x, 163, 338, 30)
        self.text("Active Journal Entries", x + 10, 178, 17, TEXT)
        self.text("+8", x + 300, 178, 16, WHITE, "bold", "right")
        items = [("event_scales", "The Austrian State Treaty", "Four armies occupy Austria", None),
                 ("event_map", "The German Question", "Four-power occupation", ("default", .3)),
                 ("event_military", "The Chinese Civil War", "Neither side can yet force a decision", ("default", .4)),
                 ("event_map", "The Korean Question", "The Joint Commission is negotiating", ("bad", .55))]
        y = 200
        for ic, a, b, bar in items:
            self.icon(f"icons/event_icons/{ic}.dds", x + 4, y + 2, 26, 26)
            self.text(a, x + 34, y + 14, 17, WHITE)
            self.text(b, x + 6, y + 37, 15, TEXT)
            if bar:
                self.bar(bar[0], x + 10, y + 56, 266, 9, bar[1])
            self.icon("outliner/pinned_icon.dds", x + 312, y + 22, 20, 20, .7)
            self.icon("dividers/divider_clean.dds", x + 6, y + 78, 320, 2)
            y += 100
        for i in range(6):
            sel = i == 0
            self.icon("tabs/tab_button_outliner_selected.dds" if sel else "tabs/tab_button_outliner_not_selected.dds",
                      x + i * 57, 652, 59, 30)
            self.icon("outliner/outliner_all.dds" if sel else "icons/generic_icons/gdp.dds", x + 18 + i * 57, 656, 22, 22,
                      1 if sel else .3)
        self.template("default_background", x - 2, 682, 342, 250, alpha=.9)
        self.section_button(x, 684, 338, "Markets", "1", True)
        self.flag(x + 6, 722, 26, 16)
        self.text("American Market", x + 40, 730, 17, YELLOW)
        for i, (n, c) in enumerate((("-11739", RED), ("-1479", RED), ("+802", GREEN))):
            self.text(n, x + 60 + i * 95, 757, 16, c, "bold")
        self.section_button(x, 774, 338, "Interest Groups", "7", True, False)
        self.section_button(x, 804, 338, "Political Movements", "4", True, False)
        self.section_button(x, 834, 338, "Army", "2", True)
        for i, t in enumerate(("2nd American Army", "1st American Army")):
            self.template("entry_bg_simple", x + 4, 866 + i * 30, 330, 28)
            self.text(t, x + 28, 880 + i * 30, 16, TEXT)
            self.bar("green", x + 250, 875 + i * 30, 74, 9, .7 - i * .3)

    def panel(self):
        """Journal entry panel: header with two lines, picture, status, buttons, bars, text, flags."""
        x, y, w = 53, 90, 560
        # default_block_window: filler behind the side bar, background, side frame, header
        self.icon("backgrounds/sidepanel_shadow.dds", 583, y, 50, 990, spriteType="Corneredtiled", spriteborder=[0, 0],
                  spriteborder_left=100, texture_density=2)
        self.snippet(FILLER, 0, y, 613, 990)
        self.template("default_bg", x, y + 84, w, 906)
        self.snippet(SIDE_FRAME, x, y, w, 990)
        self.template("sidepanel_top_header", x - 5, y - 4, 570, 106)
        self.round_button(x + 8, y + 30, 41, "buttons/button_icons/back.dds")
        self.round_button(x + 511, y + 30, 41, "buttons/button_icons/close.dds")
        self.text("THE GERMAN QUESTION", x + 280, y + 46, 33, WHITE, "head", "center")
        self.text("Journal Entry", x + 280, y + 76, 18, GOLD, "body", "center")
        self.icon("illustrations/top_illus/top_illu_diplomacy.dds", x + 3, y + 100, 552, 118)
        self.icon("backgrounds/round_frame_dec.dds", x + 226, y + 104, 110, 110)
        self.icon("icons/event_icons/event_map.dds", x + 240, y + 118, 82, 82)
        self.template("entry_bg_simple", x + 26, y + 236, 510, 54)
        self.text("Four-power occupation under the Control Council", x + 280, y + 263, 19, TEXT, align="center")
        self.button(x + 28, y + 312, 246, 46, "Merge the Zones", "default_button_action", size=17)
        self.button(x + 288, y + 312, 246, 46, "European Recovery Program", size=17)
        self.button(x + 28, y + 372, 246, 46, "Deutsche Mark", frame=3, size=17)
        self.button(x + 288, y + 372, 246, 46, "All-German Government", frame=2, size=17)
        self.bar("default", x + 28, y + 436, 506, 28, .46)
        self.bar("bad", x + 28, y + 470, 506, 28, .22)
        self.text("46", x + 40, y + 450, 17, WHITE, "bold")
        self.text("22", x + 40, y + 484, 17, WHITE, "bold")
        self.template("expand_button_bg", x + 3, y + 510, 554, 34)
        self.icon("buttons/expand_arrow_expanded.dds", x + 14, y + 517, 20, 20)
        self.text("Progress Conditions", x + 44, y + 527, 19, GREY)
        self.template("entry_bg", x + 26, y + 556, 510, 128)
        for i, t in enumerate(["Germany has surrendered unconditionally. What remains is divided",
                               "into four occupation zones, governed by the Allied Control Council",
                               "in Berlin. Whether the German people end up with one state, two,",
                               "or none of their own is still undecided."]):
            self.text(t, x + 44, y + 584 + i * 22, 16.5, TEXT)
        for i, (t, up) in enumerate((("Overview", True), ("States", False), ("Pacts", False), ("History", False))):
            self.icon("tabs/tab_button_1_selected.dds" if up else "tabs/tab_button_1.dds", x + 14 + i * 133, y + 700, 133, 40,
                      spriteType="Corneredstretched", spriteborder=[10, 30], spriteborder_bottom=9,
                      framesize=[80, 44], frame=1)
            self.text(t, x + 80 + i * 133, y + 722, 17, WHITE if up else GREY, align="center")
        self.template("default_header_bg", x + 3, y + 752, 554, 44)
        self.text("INVOLVED COUNTRIES", x + 280, y + 775, 22, GREY, "head", "center")
        self.template("entry_bg_fancy", x + 26, y + 806, 510, 70)
        for i in range(6):
            self.template("simple_frame", x + 46 + i * 80, y + 820, 58, 42)
            self.flag(x + 50 + i * 80, y + 824, 50, 34)
        self.template("paper_bg", x + 26, y + 890, 510, 90)
        self.text("Germany is under four-power occupation", x + 66, y + 914, 16.5, TEXT)
        self.text("France backs an all-German government", x + 66, y + 940, 16.5, TEXT)
        self.icon("buttons/check_button.dds", x + 38, y + 904, 20, 20, framesize=[80, 80], frame=2)
        self.icon("buttons/check_button.dds", x + 38, y + 930, 20, 20, framesize=[80, 80], frame=1)

    def tooltip(self, x=1000, y=300, w=560, h=430):
        self.snippet(TOOLTIP, x, y, w, h)
        self.icon("tooltip/tooltip_title_bg.dds", x + 4, y + 4, 325, 55, .5, color=(.6, .4, .6))
        self.icon("tooltip/tooltip_frame.dds", x, y, w, h, spriteType="Corneredstretched", spriteborder=[48, 48],
                  texture_density=2)
        self.icon("tooltip/tooltip_icon_bg.dds", x + 3, y + 3, 57, 57, color=(.5, .5, .5))
        self.icon("tooltip/tooltip_icon_frame.dds", x + 3, y + 3, 57, 57)
        self.icon("icons/event_icons/event_map.dds", x + 10, y + 10, 42, 42)
        self.text("The German Question", x + 70, y + 31, 21, WHITE, "bold")
        lines = [("If activated:", GREY), ("Soviet Occupation Zone gets Junkerland in Bauernhand for 10 years", TEXT),
                 ("+5 Legitimacy", GREEN), ("France gets French Reservations", TEXT), ("+5 Prestige", GREEN),
                 ("", TEXT), ("Will become invalid if:", GREY), ("No German state remains", TEXT), ("", TEXT),
                 ("Britain backs an all-German government", TEXT), ("The Soviet Union backs an all-German government", TEXT)]
        for i, (t, c) in enumerate(lines):
            self.text(t, x + 16 + (18 if c == GREEN else 0), y + 84 + i * 26, 16.5, c)
        self.icon("dividers/divider_clean.dds", x + 14, y + 388, w - 28, 2)
        self.text("Country", x + 16, y + 408, 15, GOLD)

    def paused(self):
        self.icon("main_hud/paused_symbol.dds", 935, 175, 50, 50)
        self.icon("main_hud/paused_bg_text.dds", 912, 206, 96, 34, spriteType="Corneredstretched",
                  spriteborder=[50, 40], texture_density=2)
        self.text("Paused", 960, 222, 17, WHITE, align="center")
        self.icon("main_hud/ui_paus_frame.dds", 0, 0, 1920, 1080, spriteType="Corneredtiled",
                  spriteborder=[600, 400], texture_density=2)

    def event(self, x=365, y=170, picture=None):
        w, h = 1190, 730
        self.popup(x, y, w, h, "AN IRON CURTAIN", "Missouri, United States")
        self.icon("backgrounds/round_button_bg.dds", x + w - 56, y + 10, 53, 53)
        self.round_button(x + w - 50, y + 16, 41, "buttons/button_icons/minimize.dds")
        ix, iy = x + 35, y + 90
        self.snippet(EVENT_INNER, ix, iy, 1120, 612)
        if picture:
            self.snippet(EVENT_PICTURE % picture, ix + 3, iy + 3, 1120, 612)
        bx = ix + 1120 - 555
        self.template("entry_bg_simple_solid", bx + 15, iy + 26, 525, 566)
        for i, t in enumerate(["Winston Churchill, with President Truman beside him on the",
                               "platform, has told an American college that an iron curtain",
                               "has descended across the continent of Europe."]):
            self.text(t, bx + 44, iy + 66 + i * 25, 19, WHITE, "bold")
        self.icon("dividers/divider_decoration.dds", bx + 60, iy + 156, 440, 6, spriteType="Corneredtiled", texture_density=2)
        for i, t in enumerate(["He asks for a fraternal association of the English-speaking",
                               "peoples. Moscow calls the speech a call to war."]):
            self.text(t, bx + 44, iy + 190 + i * 24, 17, TEXT)
        self.button(bx + 40, iy + 330, 476, 44, "He speaks for us all.", "default_button_primary_action")
        self.button(bx + 40, iy + 384, 476, 44, "He is a private citizen now.", "default_button_action")
        self.button(bx + 40, iy + 438, 476, 44, "Say nothing.", "default_button_action")

    def kit(self):
        """Every template once, with the states of the buttons."""
        self.c.rgb[:] = .12
        self.template("default_bg", 0, 0, 1920, 1080)
        for i, k in enumerate(["default_button", "default_button_action", "default_button_map_interaction", "red_button",
                               "default_button_primary", "default_button_primary_action", "default_button_primary_big"]):
            for f in (1, 2, 3):
                self.button(20 + (f - 1) * 215, 20 + i * 56, 205, 44, ["up", "chosen", "off"][f - 1], k, f)
        names = ["entry_bg_simple", "entry_bg_simple_colored", "entry_bg_simple_solid", "entry_bg_simple_with_header",
                 "entry_bg", "entry_bg_fancy", "entry_bg_fancy_dark", "entry_bg_unit", "entry_bg_unit_dark", "simple_frame",
                 "paper_bg", "paper_bg_dark", "paper_bg_light", "light_bg", "dark_area", "dark_area_rounded",
                 "default_background", "bg_bronze_with_frame", "dropdown_background", "text_edit_bg", "treaties_flag_bg"]
        for i, n in enumerate(names):
            x, y = 680 + (i % 5) * 245, 20 + (i // 5) * 130
            self.template(n, x, y, 230, 100)
            self.text(n, x + 115, y + 112, 13, GREY, align="center")
        for i, k in enumerate(["default", "white", "gold", "green", "bad"]):
            self.bar(k, 24, 440 + i * 36, 420, 24, .3 + i * .13)
        for i, k in enumerate(["", "_action", "_map_interaction"]):
            self.round_button(470 + i * 60, 440, 50, "buttons/button_icons/plus.dds", kind=k)
            self.round_button(470 + i * 60, 500, 58, "buttons/button_icons/close.dds", big=True, kind=k)
        self.icon("buttons/check_button.dds", 470, 580, 40, 40, framesize=[80, 80], frame=1)
        self.icon("buttons/check_button.dds", 515, 580, 40, 40, framesize=[80, 80], frame=2)
        self.icon("buttons/radio_button.dds", 560, 580, 40, 40, framesize=[80, 80], frame=1)
        self.icon("buttons/radio_button.dds", 605, 580, 40, 40, framesize=[80, 80], frame=2)
        self.template("default_header_bg", 20, 640, 554, 44)
        self.template("sidepanel_top_header", 20, 700, 554, 84)
        self.icon("backgrounds/round_frame_dec.dds", 600, 660, 143, 143)
        self.icon("backgrounds/revolution_clock_frame.dds", 760, 660, 150, 150)
        for f in (1, 2, 3):
            self.icon("tabs/tab_button_1.dds", 930 + f * 95, 670, 90, 40, spriteType="Corneredstretched",
                      spriteborder=[10, 30], spriteborder_bottom=9, framesize=[80, 44], frame=f)
        self.icon("tabs/tab_button_1_selected.dds", 930, 670, 90, 40, spriteType="Corneredstretched",
                  spriteborder=[10, 30], spriteborder_bottom=9)
        self.tooltip(940, 740, 420, 320)
        self.icon("buttons/glow_button_border.dds", 20, 820, 160, 60, spriteType="Corneredstretched", spriteborder=[60, 60],
                  framesize=[150, 150], frame=1)
        self.icon("buttons/sort_button.dds", 200, 830, 170, 32, spriteType="Corneredtiled", spriteborder=[12, 12],
                  texture_density=2)
        self.template("expand_button_bg_dropdown", 390, 830, 180, 34)
        self.icon("scrollbars/scrollbar_track.dds", 590, 800, 8, 200)
        self.icon("scrollbars/scrollbar_slider.dds", 590, 840, 8, 60, spriteType="Corneredstretched", spriteborder=[4, 8],
                  texture_density=2)
        for i in range(10):
            x, y = 20 + (i % 5) * 180, 900 + (i // 5) * 84
            self.icon("main_hud/speedometer_bg_behind.dds", x, y, 164, 72)
            self.icon("main_hud/speedometer_bg.dds", x, y, 164, 72)
            if i < 5:
                self.icon("main_hud/play_icon.dds", x + 8, y + 40, 35, 27)
                self.icon("main_hud/pause_button.dds", x + 10, y + 14, 37, 33, framesize=[74, 66], frame=1)
            else:
                self.icon("main_hud/play_button.dds", x + 8, y + 40, 35, 27, framesize=[70, 54], frame=1)
                self.icon("main_hud/pause_icon.dds", x + 10, y + 14, 37, 33)
            self.icon("main_hud/speedometer_current_speed.dds", x + 47, y + 4, 110, 64, framesize=[220, 128], frame=i + 1)
            self.icon("main_hud/speedometer_pointer.dds", x + 62, y + 18, 80, 50, framesize=[160, 100], frame=i + 1)

    def wide(self):
        """A full screen window with its header, and small windows."""
        self.c.rgb[:] = .05
        self.template("default_bg", 0, 140, 1920, 940)
        self.widgets(self.lib.type_body("fullscreen_top_header")[1], 0, 76, 1920, 92)
        self.text("THE WORLD MARKET", 960, 130, 34, WHITE, "head", "center")
        self.round_button(1820, 117, 41, "buttons/button_icons/close.dds")
        self.popup(60, 260, 650, 330, "DECLARE WAR?")
        self.text("The Soviet Union guarantees East Germany.", 385, 390, 18, TEXT, align="center")
        self.button(110, 510, 250, 46, "Not yet", "default_button")
        self.button(410, 510, 250, 46, "Declare War", "red_button")
        self.popup(760, 260, 420, 330, "RENAME")
        self.template("text_edit_bg", 800, 380, 340, 40)
        self.text("Fort Bragg", 816, 400, 18, WHITE)
        self.button(880, 510, 180, 46, "Rename", "default_button_action")
        self.icon("backgrounds/popup_bg_frame_frontend.dds", 1240, 260, 620, 330, spriteType="Corneredstretched",
                  spriteborder=[80, 80], texture_density=2)
        for i in range(8):
            x, y = 60 + (i % 4) * 300, 640 + (i // 4) * 210
            self.template(["entry_bg", "entry_bg_simple", "entry_bg_fancy", "paper_bg"][i % 4], x, y, 280, 190)
            self.template("simple_frame", x + 14, y + 14, 74, 54)
            self.flag(x + 18, y + 18, 66, 46)
            self.text("Steel", x + 100, y + 40, 21, WHITE, "bold")
            self.bar(["default", "white", "gold", "green", "bad", "default", "gold", "green"][i], x + 16, y + 90, 248, 16, .2 + .1 * i)
            self.text("£ 34.8", x + 16, y + 130, 18, TEXT)
            self.text("+12%", x + 264, y + 130, 18, GREEN if i % 3 else RED, "bold", "right")
        for i, f in enumerate(["portraits/portrait_frame_torso", "portraits/portrait_frame_torso_historical_info_link"]):
            self.icon(f + ".dds", 1290 + i * 300, 640, 260, 330)


def build(args):
    gui = [args.gui] if args.gui else []
    if args.mod and os.path.isdir(os.path.join(args.mod, "gui")):
        gui.insert(0, os.path.join(args.mod, "gui"))
    lib = Library(gui)
    roots = []
    if args.skin:
        roots.append(("skin", args.skin))
    if args.mod:
        roots.append(("game", args.mod))
    roots += [("game", v) for v in args.vanilla]
    f = os.path.join(ROOT, "fonts", "cwe")
    fonts = {"body": f + "/Cabin-Regular.ttf", "bold": f + "/Cabin-Bold.ttf", "head": f + "/BebasNeue.ttf"}
    c = Canvas(1920, 1080, args.scale, (.05, .055, .06))
    s = Scene(c, lib, Textures(roots), fonts)
    if args.board:
        s.picture(Image.open(args.board), 0, 0, 1920, 1080)
    if args.scene == "main":
        s.outliner(); s.panel(); s.sidebar(); s.lens(); s.topbar(); s.situations(); s.clock(); s.paused(); s.tooltip()
    elif args.scene == "event":
        s.outliner(); s.sidebar(); s.lens(); s.topbar(); s.situations(); s.clock(); s.event(picture=args.picture)
    elif args.scene == "wide":
        s.wide()
    else:
        s.kit()
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--vanilla", nargs="+", default=[])
    ap.add_argument("--gui")
    ap.add_argument("--skin")
    ap.add_argument("--mod")
    ap.add_argument("--scale", type=float, default=1)
    ap.add_argument("--scene", default="main")
    ap.add_argument("--board")
    ap.add_argument("--picture")
    ap.add_argument("--crop")
    a = ap.parse_args()
    s = build(a)
    im = s.c.image()
    if a.crop:
        x, y, w, h = (round(float(v) * a.scale) for v in a.crop.split(","))
        im = im.crop((x, y, x + w, y + h))
    im.save(a.out)
    if s.t.missing:
        print("missing:", *sorted(s.t.missing), sep="\n  ")
