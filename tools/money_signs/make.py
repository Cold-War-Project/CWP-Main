#!/usr/bin/env python3
"""The country's own money sign ($, £, ₽, ...) in the top bar, the budget window and the texts about the player's money.

    python3 tools/money_signs/make.py VANILLA_GAME_DIR [--draw]

signs.json is the table: a sign, its countries, and for signs without an older picture the letters to draw.
"own_money_only" keeps the ruler's sign while the country is a subject in its ruler's market.
Writes
  common/scripted_effects/cwp_money_sign_effects.txt    which country has which sign
  gui/cwp_money_sign_texticons.gui                      the signs as text icons
  localization/english/cwp/gui/cwp_money_sign_l_english.yml
  localization/english/replace/interface/cwp_money_sign_replace_l_english.yml
                                                        vanilla's texts about the player's money, with the sign
  gui/topbar.gui                                        vanilla's file, one marked block and five widths changed
With --draw also the pictures in gfx/interface/icons/cwp_currency (needs Pillow and the Liberation and DejaVu fonts).
Run it again after a game update.
"""
import glob
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SIGNS = json.load(open(os.path.join(HERE, "signs.json"), encoding="utf-8"))
ART = "gfx/interface/icons/cwp_currency/"
READ = "[GetPlayer.MakeScope.Var('cwp_money_sign').GetFlagName]"
# A text is about the player's own money if the sign stands before one of the player's sums, or if it is a line of the
# budget window's tooltips.
OWN = re.compile(r"@money!(?=[^@\[]*\[(?:[A-Za-z_]+\( ?)?(?:GetPlayer|AccessPlayer)\.)")
BUDGET = re.compile("^(INVESTMENT_POOL_.*|INVESTMENT_FROM_BUILDING_DETAIL|CONSUMPTION_TAXES_GOODS_ENTRY|"
                    "DIVIDENDS_TAX_FROM_BUILDING_DETAIL|GOVERNMENT_SHARES_FROM_BUILDING_DETAIL|"
                    "(IM|EX)PORT_TARIFFS_FROM_GOODS_DETAIL|MILITARY_UPKEEP_.*|MILITARY_GOODS_EXPENSES|"
                    "(MILITARY|SUPPLY)_SHIP_.*MAINTENANCE.*|PORT_CONNECTION_EXPENSE_LINE|GOODS_TRANSFER_EXPENSE_LINE|"
                    "MARKET_PORT_CONNECTION_FEE.*|SHIP_CONSTRUCTION_GOODS_EXPENSES|GOODS_EXPENSES_ENTRY.*|"
                    "GOV_EXPENSES_DETAIL|PACT_(EXPENSE|INCOME)_DETAIL|TRANSFER_(GOODS|MONEY)_.*|PREDICTED_.*|"
                    "CURRENT_TAX_LEVEL_REVENUE|(GOVERNMENT|MILITARY)_WAGES_WEEKLY_.*|(COST_|NOT_AVAILABLE_)MONEY|"
                    "COST_CREDIT|CREDIT_.*|GOLD_RESERVE_.*|(TOOLTIP_)?(TAKE_LOAN|PAY_BACK_.*)|ADD_CONSUMPTION_TAX_.*|"
                    "ECONOMY_HEALTH|DECLARE_BANKRUPTCY_.*|PIRACY_INCOME_DESC_COUNTRY_ENTRY)$")
BOM = "\ufeff"


def write(rel, text, bom=True):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write((BOM if bom else "") + text)


def effects():
    out = ["# Cold War Project: the sign of a country's money (docs/agents/areas/money-signs.md).",
           "# Written by tools/money_signs/make.py from signs.json. Do not edit by hand.", "",
           "# Country scope. The variable cwp_money_sign holds a flag; the flag's text is the picture.",
           "cwp_money_sign_update = {", "\tcwp_money_sign_own = yes",
           "\tif = {\t# a subject in its ruler's market without a sign of its own shows the ruler's",
           "\t\tlimit = {", "\t\t\tvar:cwp_money_sign = flag:cwp_sign_none", "\t\t\tis_subject = yes",
           "\t\t\texists = market.owner", "\t\t\tNOT = { market.owner = this }", "\t\t}",
           "\t\tmarket.owner = { cwp_money_sign_own = yes }",
           "\t\tset_variable = {", "\t\t\tname = cwp_money_sign", "\t\t\tvalue = market.owner.var:cwp_money_sign",
           "\t\t}", "\t}",
           "\telse_if = {\t# a new state in the currency zone of its former ruler (cwp_emp_new_currency_effects.txt), the same",
           "\t\tlimit = {", "\t\t\tvar:cwp_money_sign = flag:cwp_sign_none", "\t\t\thas_modifier = cwp_emp_currency_zone",
           "\t\t\texists = var:cwp_metropole", "\t\t}",
           "\t\tvar:cwp_metropole = { cwp_money_sign_own = yes }",
           "\t\tset_variable = {", "\t\t\tname = cwp_money_sign", "\t\t\tvalue = var:cwp_metropole.var:cwp_money_sign",
           "\t\t}", "\t}", "}", "", "cwp_money_sign_own = {"]
    word = "if"
    for key, sign in SIGNS.items():
        tags = [f"c:{t} ?= this" for t in sign["tags"].split()]
        if key == "eur":
            tags.append("cwp_money_sign_has_euro = yes")
        limit = [tags[0]] if len(tags) == 1 else ["OR = {"] + ["\t" + t for t in tags] + ["}"]
        if sign.get("own_money_only"):
            limit.append("cwp_money_sign_own_money = yes")
        out += [f"\t{word} = {{", "\t\tlimit = {"] + ["\t\t\t" + x for x in limit] + ["\t\t}",
                f"\t\tset_variable = {{ name = cwp_money_sign value = flag:cwp_sign_{key} }}", "\t}"]
        word = "else_if"
    out += ["\telse = {", "\t\tset_variable = { name = cwp_money_sign value = flag:cwp_sign_none }", "\t}", "}"]
    write("common/scripted_effects/cwp_money_sign_effects.txt", "\n".join(out) + "\n")


def icons():
    out = ["# Cold War Project: the money signs as text icons. Written by tools/money_signs/make.py.", ""]
    for key in SIGNS:
        out += ["texticon = {", f"\ticon = cwp_sign_{key}", "", "\ticonsize = {", "\t\toffset = { 0 22 }",
                "\t\tfontsize = 95", f'\t\ttexture = "{ART}{key}.dds"', "\t}", "}", ""]
    write("gui/cwp_money_sign_texticons.gui", "\n".join(out))
    out = ["l_english:", " # The text of the flag in cwp_money_sign: a picture. Written by tools/money_signs/make.py.",
           ' cwp_sign_none: "@money!"']
    out += [f' cwp_sign_{key}: "@cwp_sign_{key}!"' for key in SIGNS]
    write("localization/english/cwp/gui/cwp_money_sign_l_english.yml", "\n".join(out) + "\n")


def loc_lines(path):
    for line in open(path, encoding="utf-8-sig"):
        m = re.match(r'\s+([\w.\-]+):\d*\s*(".*")', line)
        if m:
            yield m.group(1), m.group(2)


def texts(game):
    here = "cwp_money_sign_replace_l_english.yml"
    taken = {k for p in glob.glob(os.path.join(ROOT, "localization/english/**/*.yml"), recursive=True)
             if os.path.basename(p) not in (here, "cwp_money_sign_prices_l_english.yml") for k, _ in loc_lines(p)}
    out = ["l_english:", " # Vanilla's texts about the player's own money, with the country's sign in place of @money!.",
           " # Written by tools/money_signs/make.py: nothing else differs from vanilla, except a line on pensions in one."]
    n = 0
    lines = [x for f in ("interfaces", "straits")
             for x in loc_lines(os.path.join(game, f"localization/english/{f}_l_english.yml"))]
    for key, text in lines:
        if "@money!" not in text or not (OWN.search(text) or BUDGET.match(key)):
            continue
        depth = 0    # inside [ ] the sign is an argument of a function and stays
        for ch in text[:text.rindex("@money!")]:
            depth += (ch == "[") - (ch == "]")
        if depth:
            print("the sign stands inside a function, left alone:", key)
            continue
        new = text.replace("@money!", READ)
        if key == "ADDITIONAL_EXPENSES_BREAKDOWN":    # our line on pensions (docs/agents/areas/late-game-money.md)
            new = new.replace("\\n$TOOLTIP_DELIMITER$", "[SelectLocalization(GetPlayer.MakeScope.Var('cwp_pension_paid')"
                              ".IsSet, 'cwp_pension_budget_line', 'cwp_pension_budget_none')]\\n$TOOLTIP_DELIMITER$", 1)
        if key in taken:
            sys.exit(f"the mod has its own text of {key}: change that one by hand and leave the key out here")
        out.append(f" {key}: {new}")
        n += 1
    write("localization/english/replace/interface/" + here, "\n".join(out) + "\n")
    print(n, "texts")


def topbar(game):
    data = open(os.path.join(game, "gui/topbar.gui"), "rb").read()
    text = data.decode("utf-8-sig").replace("\r\n", "\n")
    found = re.findall(r"\n(\t+)icon = \{\n(?:\t+[^\n]*\n){2}\t+name = income_power_icon\n(?:\t+[^\n]*\n){2}\1\}\n", text)
    assert len(found) == 1, "topbar.gui: the money icon has changed"
    t = found[0]
    new = [f"{t}# CWP-BEGIN money sign (vanilla: an icon with income_power_icon.dds)", f"{t}widget = {{",
           f"{t}\tsize = {{ 32 32 }}", f"{t}\tposition = {{ 0 2 }}", f"{t}\tname = income_power_icon",
           f"{t}\tparentanchor = vcenter", f"{t}\talwaystransparent = yes", "", f"{t}\ttextbox = {{", f"{t}\t\tparentanchor = center",
           f'{t}\t\traw_text = "{READ}"', f"{t}\t\tautoresize = yes", f"{t}\t\talign = center|nobaseline",
           f"{t}\t\tfontsize = 27", f"{t}\t\talwaystransparent = yes",
           f'{t}\t\tvisible = "[GetMetaPlayer.GetPlayedOrObservedCountry.IsValid]"', f"{t}\t}}", f"{t}}}", f"{t}# CWP-END"]
    text = re.sub(r"\n(\t+)icon = \{\n(?:\t+[^\n]*\n){2}\t+name = income_power_icon\n(?:\t+[^\n]*\n){2}\1\}\n",
                  lambda m: "\n" + "\n".join(new) + "\n", text)
    # GDP counts a thousand times higher here (tools/gdp_display), so it needs a digit more; its neighbours give the room.
    for tip, old, new_width in (("GDP", 88, 98), ("literacy", 84, 80), ("population", 78, 72),
                                 ("radicals", 76, 80), ("infamy", 66, 62)):
        by = r'tooltip = "\[Country\.GetInfamyDesc\]"' if tip == "infamy" else f"using = {tip}_tooltip_with_graph"
        text, n = re.subn(r"minimumsize = \{ %d 30 \}(\n\t+)maximumsize = \{ %d 30 \}(\n\t+spacing = 2\n\t+%s)" % (old, old, by),
                          r"minimumsize = { %d 30 }\1maximumsize = { %d 30 }\2" % (new_width, new_width), text)
        assert n == 1, f"topbar.gui: the width of {tip} has changed"
    head = ("# Cold War Project: same-name overwrite of the vanilla 1.15.3 file. Changes: the money sign (one marked block); "
            "GDP is 10 wider, since our amounts are a digit longer; literacy is 4 and population 6 narrower, radicals 4 wider and infamy 4 narrower.\n")
    write("gui/topbar.gui", head + text)


# ---- The pictures -----------------------------------------------------------------------------------------------

FONTS = {"sans": ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
         "serif-italic": ("/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",)}


def draw(text, kind):
    """The look of the older signs: brushed brass, light upper edge, thin dark outline. 104 x 104."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    k, n = 4, 416
    path = FONTS[kind][-1] if text in "₫₵" else FONTS[kind][0]
    font = ImageFont.truetype(path, 400)
    box = font.getbbox(text)
    font = ImageFont.truetype(path, int(400 * min(84 * k / (box[2] - box[0]), 76 * k / (box[3] - box[1]))))
    box = font.getbbox(text)
    mask = Image.new("L", (n, n))
    ImageDraw.Draw(mask).text(((n - box[2] - box[0]) / 2, (n - box[3] - box[1]) / 2), text, 255, font=font)
    grad = Image.new("RGB", (1, n))
    stops = [(56, (178, 166, 146)), (160, (170, 151, 121)), (240, (145, 122, 87)), (350, (130, 98, 62))]
    for y in range(n):
        lo = max([s for s in stops if s[0] <= y] or stops[:1])
        hi = min([s for s in stops if s[0] > y] or stops[-1:])
        f = (y - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
        grad.putpixel((0, y), tuple(round(a + (b - a) * f) for a, b in zip(lo[1], hi[1])))
    body = grad.resize((n, n))
    grain = Image.effect_noise((n // 3, n // 3), 9).resize((n, n))
    body = Image.blend(body, ImageChops.overlay(body, Image.merge("RGB", [grain] * 3)), .5)
    light = ImageChops.subtract(mask, ImageChops.offset(mask, 0, 6))
    dark = ImageChops.subtract(mask, ImageChops.offset(mask, 0, -6))
    body.paste((222, 208, 184), mask=light.point(lambda v: v * 3 // 5))
    body.paste((82, 62, 40), mask=dark.point(lambda v: v * 3 // 5))
    out = Image.new("RGBA", (n, n), (28, 22, 16, 0))
    edge = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    out.paste((28, 22, 16), mask=edge)
    out.putalpha(edge.point(lambda v: v * 4 // 5))
    face = body.convert("RGBA")
    face.putalpha(mask)
    return Image.alpha_composite(out, face).resize((n // k, n // k), Image.LANCZOS)


def save(im, path):
    """Uncompressed, with all its smaller sizes: the signs are shown at a fifth of their size."""
    from PIL import Image
    levels, size, count = b"", im.width, 0
    while size:
        r, g, b, a = im.resize((size, size), 4).split()    # 4 = box
        levels += Image.merge("RGBA", (b, g, r, a)).tobytes()
        size //= 2
        count += 1
    n = im.width
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x2100F, n, n, n * 4, 0, count)
    head += struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(head + levels)


def pictures():
    from PIL import Image
    for key, sign in SIGNS.items():
        path = os.path.join(ROOT, ART, key + ".dds")
        if "text" in sign:
            save(draw(sign["text"], sign.get("font", "sans")), path)
        elif struct.unpack("<I", open(path, "rb").read(32)[28:])[0] < 2:
            save(Image.open(path).convert("RGBA"), path)


if __name__ == "__main__":
    effects()
    icons()
    texts(sys.argv[1])
    topbar(sys.argv[1])
    if "--draw" in sys.argv:
        pictures()
