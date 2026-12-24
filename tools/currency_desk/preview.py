#!/usr/bin/env python3
"""Draw the Currency tab as the game should show it, from the real .gui file and the real pictures.

    python3 tools/currency_desk/preview.py OUT.png [--art DIR] [--look vanilla|war_room]

It reads gui/cwp_fx_currency_tab.gui, answers every visible = "[...]" from the example countries below, and
lays out widgets and flow containers. Vanilla's own frames, buttons and flags are drawn as plain stand-ins. It
shows overlaps and missing pictures; it does not replace a look at the game.
"""
import argparse
import os
import re

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TOKEN = re.compile(r'"[^"]*"|[{}=]|[^\s{}="]+')

# name, scripted values (default 0), scripted GUIs that are shown, interest rate, flag
CALM = {"next": -1, "bank": -1, "ingots": -1, "cover": 100}
EXAMPLES = [
    ("United States 1950", {"sign": "usd", "points": 1, "low": 1, "cover": 88, "moor": 1, "c_war": 1},
     "tab key own_policy tight neutral", "2.0%", None),
    ("Turkey 1958, a run", {"sign": "trl", "inf": 2, "next": 3, "points": 6, "low": 2, "hand": 17, "zone": 4, "moor": 4,
                            "ingots": 4, "c_print": 3, "c_old_print": 1, "c_staples": 2, "policy": -2,
                            "policy_share": 1, "left": 5, "left_share": .42},
     "tab own_policy tight neutral easy print freeze strip counting defend need_tight devalue float", "13.0%", "#b22234"),
    ("South Korea 1998, bank failures", {"sign": "krw", "inf": 1, "next": 0, "points": 1, "low": 3, "bank": 6,
                                         "c_imports": 1, "c_old_print": 1, "c_tight": -1, "policy": 1,
                                         "policy_share": 1},
     "tab own_policy tight neutral easy print rescue", "9.5%", None),
    ("Poland 1981, planned economy", {"sign": "pln", "inf": 2, "points": 5, "low": 4, "moor": 6, "c_staples": 2,
                                      "c_print": 2, "c_old_print": 1, "policy": -2, "policy_share": .55},
     "tab planned own_policy tight neutral easy print", "4.5%", None),
    ("Malaya 1950, a colony", {"sign": "gbp", "inf": 1, "low": 2, "hand": 10, "zone": 2, "moor": 5},
     "tab locked", "6.0%", "#26365c"),
    ("United States 1971, thin gold", {"sign": "usd", "inf": 1, "points": 3, "low": 1, "cover": 18, "cover_band": 2,
                                       "moor": 2, "bank": 3, "c_war": 1, "c_staples": 1, "c_old_print": 1,
                                       "left": 16, "left_share": .67},
     "tab key own_policy tight neutral strip counting defend need_tight close", "5.0%", None),
]


def parse(tokens, i=0):
    """[(key, value or list)]; a type or blockoverride keeps its quoted name in the key."""
    out = []
    while i < len(tokens):
        t = tokens[i]
        if t == "}":
            return out, i + 1
        if i + 1 < len(tokens) and tokens[i + 1] == "=":
            if tokens[i + 2] == "{":
                v, i = parse(tokens, i + 3)
                out.append((t, v))
            elif i + 3 < len(tokens) and tokens[i + 3] == "{":		# name = type {
                v, i = parse(tokens, i + 4)
                out.append((t, v))
            else:
                out.append((t, tokens[i + 2].strip('"')))
                i += 3
        elif i + 2 < len(tokens) and tokens[i + 2] == "{":
            v, i = parse(tokens, i + 3)
            out.append((t, v))
        elif i + 1 < len(tokens) and tokens[i + 1] == "{":
            v, i = parse(tokens, i + 2)
            out.append((t, v))
        elif t in ("type", "blockoverride", "types"):
            i += 1
        else:
            out.append((t, None))
            i += 1
    return out, i


class Truth:
    def __init__(self, values, gui):
        self.values = dict(CALM, **values)
        self.gui = set(gui.split())

    def __call__(self, text):
        t = re.sub(r"GetScriptedGui\('cwp_fx_(\w+)_sgui'\)\.IsShown\( GuiScope\.SetRoot\( GetPlayer\.MakeScope \)\.End \)",
                   lambda m: str(m[1] in self.gui), text)
        t = re.sub(r"GetPlayer\.MakeScope\.Var\('cwp_fx_v_(\w+)'\)\.GetValue",
                   lambda m: str(self.values.get(m[1], int({"loose": "easy"}.get(m[1], m[1]) in self.gui))), t)
        t = re.sub(r"'\(CFixedPoint\)(-?\d+)'", r"\1", t).replace("InformationPanel.IsTabSelected('cwp_currency')", "True")
        names = {"And": lambda a, b: a and b, "Or": lambda a, b: a or b, "Not": lambda a: not a, "EqualTo_CFixedPoint": lambda a, b: a == b,
                 "GreaterThan_CFixedPoint": lambda a, b: a > b, "FixedPointToFloat": lambda a: a,
                 "True": True, "False": False}
        return eval(t.strip("[]"), {"__builtins__": {}}, names)


class Draw:
    def __init__(self, truth, rate, flag, art, war):
        self.true, self.rate, self.flag, self.art, self.war = truth, rate, flag, art, war

    def get(self, node, key, default=None):
        return next((v for k, v in node if k == key), default)

    def size(self, kind, node, parent):
        s = self.get(node, "size")
        if s:
            return [round(float(k[:-1]) / 100 * p) if k.endswith("%") else int(float(k)) for (k, _), p in zip(s, parent)]
        if kind == "small_flag_no_interact":
            return [72, 48]
        if kind == "icon" and self.get(node, "using") == "highlighted_circle_selection_big":
            return list(parent)
        return None

    def visible(self, node):
        v = self.get(node, "visible")
        return v is None or self.true(v)

    def measure(self, kind, node, parent):
        s = self.size(kind, node, parent)
        if s or "flowcontainer" not in kind:
            return s or [0, 0]
        kids = [self.measure(k, v, parent) for k, v in node if isinstance(v, list) and self.kind(k) and self.visible(v)]
        gap = int(self.get(node, "spacing", 0))
        if self.get(node, "direction") == "horizontal":
            return [sum(k[0] for k in kids) + gap * max(0, len(kids) - 1), max([k[1] for k in kids] or [0])]
        return [max([k[0] for k in kids] or [0]), sum(k[1] for k in kids) + gap * max(0, len(kids) - 1)]

    @staticmethod
    def kind(k):
        return k in ("widget", "icon", "textbox", "flowcontainer", "button_icon_round_big_action",
                     "small_flag_no_interact") or k.startswith("round_progress")

    def paint(self, im, kind, node, x, y, parent):
        w, h = self.measure(kind, node, parent)
        d = ImageDraw.Draw(im)
        box = [2 * x, 2 * y, 2 * (x + w), 2 * (y + h)]
        edge = "#8f9a9e" if self.war else "#8b6b3d"
        if self.get(node, "background"):
            d.rectangle(box, fill="#0c1011" if self.war else "#2f3537", outline=edge, width=2)
        if kind == "icon":
            tex = self.get(node, "texture")
            if tex:
                p = os.path.join(self.art, os.path.basename(tex)) if "currency_desk" in tex else os.path.join(ROOT, tex)
                a = Image.open(p).convert("RGBA").resize((2 * w, 2 * h), Image.LANCZOS)
                im.alpha_composite(a, (max(0, 2 * x), max(0, 2 * y)))
            else:
                d.ellipse(box, outline="#ffd98a", width=8)
        elif kind == "small_flag_no_interact":
            d.rectangle(box, fill=self.flag or "#555", outline=edge, width=4)
        elif kind.startswith("round_progress"):
            v = self.true(self.get(node, "value"))
            d.ellipse(box, fill="#141210")
            d.arc(box, -90, -90 + 360 * v, fill="#d9573a" if kind.endswith("bad") else "#8fae62", width=12)
        elif kind == "button_icon_round_big_action":
            d.ellipse(box, fill="#1a2023" if self.war else "#4a3527", outline=edge, width=6)
            icon = self.get(self.get(node, "icon", []), "texture") or next(
                v2 for k, v in node if isinstance(v, list) for k2, v2 in v if k2 == "texture")
            s = round(w * .66)
            a = Image.open(os.path.join(self.art, os.path.basename(icon))).convert("RGBA").resize((2 * s, 2 * s))
            im.alpha_composite(a, (2 * x + w - s, 2 * y + h - s))
        elif kind == "textbox" and self.get(node, "raw_text"):    # the money sign, a text icon
            p = os.path.join(ROOT, "gfx/interface/icons/cwp_currency", self.true.values["sign"] + ".dds")
            s = round(int(self.get(node, "fontsize")) * 104 / 95)
            im.alpha_composite(Image.open(p).convert("RGBA").resize((2 * s, 2 * s), Image.LANCZOS), (2 * x - s, 2 * y - s))
            return
        elif kind == "textbox":
            t = {"cwp_fx_tab_interest": self.rate, "cwp_fx_tab_left": str(self.true.values.get("left", ""))}[
                self.get(node, "text")]
            size = 44 if "left" in self.get(node, "text") else 40
            f = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
            d.text((2 * x + w, 2 * y + h), t, fill="#f0e4c8", font=f, anchor="mm")
            return
        if kind == "button_icon_round_big_action":
            return
        flow = kind == "flowcontainer"
        across = self.get(node, "direction") == "horizontal"
        at = 0
        for k, v in node:
            if not isinstance(v, list) or not self.kind(k) or not self.visible(v):
                continue
            kw, kh = self.measure(k, v, (w, h))
            pos = [int(p) for p, _ in self.get(v, "position", [("0", None), ("0", None)])]
            anchor = self.get(v, "parentanchor", "")
            if k == "icon" and self.get(v, "using", "").startswith("highlighted"):
                anchor = "center"
            ax = (w - kw) // 2 if "center" == anchor or "hcenter" in anchor else w - kw if "right" in anchor else 0
            ay = (h - kh) // 2 if "center" == anchor or "vcenter" in anchor else h - kh if "bottom" in anchor else 0
            if flow:
                ax, ay = (at, (h - kh) // 2) if across else (ax, at)
                at += (kw if across else kh) + int(self.get(node, "spacing", 0))
            self.paint(im, k, v, x + ax + pos[0], y + ay + pos[1], (w, h))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--art", default=os.path.join(ROOT, "gfx", "interface", "cwp_currency_desk"))
    ap.add_argument("--look", choices=("vanilla", "war_room"), default="vanilla")
    a = ap.parse_args()
    text = open(os.path.join(ROOT, "gui", "cwp_fx_currency_tab.gui"), encoding="utf-8-sig").read()
    tree, _ = parse(TOKEN.findall(re.sub(r"#.*", "", text)))
    while tree[0][0] != "visible":
        tree = tree[0][1]
    war = a.look == "war_room"
    sheets = []
    for name, values, gui, rate, flag in EXAMPLES:
        draw = Draw(Truth(values, gui), rate, flag, a.art, war)
        w, h = draw.measure("flowcontainer", tree, (530, 900))
        im = Image.new("RGBA", (2 * (w + 20), 2 * (h + 50)), "#080b0c" if war else "#23282a")
        ImageDraw.Draw(im).text((20, 16), name, fill="#b8b09c", font=ImageFont.truetype("DejaVuSans.ttf", 28))
        draw.paint(im, "flowcontainer", tree, 10, 40, (530, 900))
        sheets.append(im)
    rows = [sheets[:3], sheets[3:]]
    W = max(sum(s.width + 30 for s in r) for r in rows) + 30
    out = Image.new("RGB", (W, sum(max(s.height for s in r) + 30 for r in rows) + 30), "#000" if war else "#0f1112")
    y = 30
    for r in rows:
        x = 30
        for s in r:
            out.paste(s.convert("RGB"), (x, y))
            x += s.width + 30
        y += max(s.height for s in r) + 30
    out.save(a.out)


if __name__ == "__main__":
    main()
