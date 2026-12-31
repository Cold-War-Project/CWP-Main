"""Colours of the Soviet officers' tunics. Step 7:  python3 run.py officer_soviet dyes MOD_ROOT

Red = the tunic's cloth, blue = the white liner of the closed collar, or the shirt of the open one. Green and alpha are patterns of four stripes, each
stripe of one colour (officer_west/dyes.py explains them; gamemesh.py lays every piece into its stripe). One piece can so have three
colours one over the other:

    stripe   green (all of it cloth)                       alpha
    0        branch of service: ground of the boards       lace of the boards, gold belt
    1        cloth of the trousers                         piping of their side seams
    2        tie                                           stars
    3        piping of collar and cuffs, collar tabs       buttons, edge and emblem of the tabs

Columns of a palette row: 0-3 tunic, 4-7 green, 8-11 liner or shirt, 12-15 alpha.
"""
import sys
from pathlib import Path

import numpy as np

from base import common

common(globals(), of="officer_west", FILE="gfx/portraits/accessory_variations/cwp_clothes_officer_soviet.txt")
from cloths import BRASS, LACE, OLIVE, RED, SILVER, SKY, TIE_BLACK, WAVE, WAVE_BLUE, WHITE      # noqa: E402  (after it: see there)

DARK_BLUE = (0.082, 0.092, 0.138)                                    # the trousers that went with both closed tunics
LIGHT, SHIRT, TIE, SILK_LACE = (0.90, 0.90, 0.885), (0.42, 0.40, 0.29), (0.20, 0.19, 0.125), (0.31, 0.295, 0.195)      # white linen; shirt, tie and board lace of the service dress of 1969
# cloth: tunic, branch of service, piping of collar and cuffs (None = the cloth's), trousers, liner or shirt, tie, lace, stars, what the lace is woven of
CLOTHS = dict(khaki=(OLIVE, RED, RED, DARK_BLUE, LIGHT, TIE_BLACK, LACE, SILVER, "gold"),
              air_force=(OLIVE, SKY, SKY, DARK_BLUE, LIGHT, TIE_BLACK, LACE, SILVER, "gold"),
              white=(WHITE, RED, None, DARK_BLUE, LIGHT, TIE_BLACK, LACE, SILVER, "gold"),
              # the open tunic of 1969 (officer_soviet_open)
              service=(OLIVE, RED, RED, OLIVE, SHIRT, TIE, SILK_LACE, BRASS, "silk"), service_air_force=(OLIVE, SKY, SKY, DARK_BLUE, SHIRT, TIE, SILK_LACE, BRASS, "silk"),
              parade=(WAVE, RED, RED, WAVE, LIGHT, TIE_BLACK, LACE, BRASS, "gold"), parade_air_force=(WAVE_BLUE, SKY, SKY, WAVE_BLUE, LIGHT, TIE_BLACK, LACE, BRASS, "gold"))
CLOTH = NAP, 0.03, 0.0, 0.80                                         # noqa: F821
METAL = 1.0, 0.55, 1.0, 0.38                                         # as smooth as on the game's epaulettes; their lace is duller
WOVEN = dict(gold=(1.0, 0.40, 1.0, 0.58), silk=(1.0, 0.05, 0.0, 0.62))


def edges(out):
    """The green slot's stuff: the wool's nap at its own size, in every stripe."""
    h, size, props = worsted()                                       # noqa: F821
    whole = lambda a: np.tile(small(a), (4, 1, 1))                   # noqa: F821
    save_normal(out / "cwp_officer_edges_normal.dds", whole(slopes(h, size)))      # noqa: F821
    dds.save(str(out / "cwp_officer_edges_properties.dds"), whole(props) * 255, "DXT5")      # noqa: F821


def metals(out):
    """The alpha slot's stuffs: lace, cloth, pressed metal twice. All of their relief is in the garment's own normals."""
    for kind in sorted({c[-1] for c in CLOTHS.values()}):
        p = np.zeros((N, N, 4))                                      # noqa: F821
        for i, stuff in enumerate((WOVEN[kind], CLOTH, METAL, METAL)):
            p[i * N // 4:(i + 1) * N // 4] = stuff                   # noqa: F821
        dds.save(str(out / f"cwp_officer_{kind}_properties.dds"), p * 255, "DXT5")      # noqa: F821
    save_normal(out / "cwp_officer_gold_normal.dds", np.zeros((N, N, 2)))      # noqa: F821


def colours(name):
    """The palette's rows."""
    tunic, branch, edge, legs, shirt, tie, lace, stars, _ = CLOTHS[name]
    rows = []
    for i in range(6):
        k = 1 + 0.07 * np.sin(2.4 * i + len(name))                   # no two bolts are dyed quite alike
        cloth = lambda c, k=1: gam(lin(c) * k / (lin(WOOL) * NAP))   # noqa: F821
        c = np.ones((16, 3))
        c[0:4] = cloth(tunic, k)
        c[4], c[5], c[6], c[7] = cloth(branch), cloth(legs, k), gam(lin(tie) / (lin(SILK) * NAP)), cloth(tunic, k) if edge is None else cloth(edge)      # noqa: F821
        c[8:12] = gam(lin(shirt) / lin(LINEN))                       # noqa: F821
        c[12], c[13], c[14], c[15] = gam(lin(lace) / lin(WOOL)), cloth(branch), stars, BRASS      # noqa: F821
        rows.append(c)
    return rows


def text():
    t = "# Cloth, trimmings and metal of the Soviet officers' tunics. Written by tools/3d/clothes/officer_soviet/dyes.py.\n"
    t += "# r = tunic, g = branch of service, trousers, tie, piping, b = liner or shirt, a = lace, side piping, stars, buttons.\n"
    P, trim = "cwp_officer_soviet_", f"{FOLDER}/cwp_officer_trim"    # noqa: F821
    wool, poplin, edge = f"{SHARED}/cwp_wool_worsted", f"{SHARED}/cwp_cotton_poplin", f"{FOLDER}/cwp_officer_edges"      # noqa: F821
    for n, a, b, c in (("wool", f"{SHARED}/cwp_silk_rib", wool, wool), ("edges", trim, edge, edge), ("shirt", f"{SHARED}/cwp_silk_rib", poplin, poplin),      # noqa: F821
                       *((k, trim, f"{FOLDER}/cwp_officer_gold", f"{FOLDER}/cwp_officer_{k}") for k in sorted({c[-1] for c in CLOTHS.values()}))):      # noqa: F821
        t += f'\npattern_textures = {{\n\tname = "{P}{n}"\n\tcolormask = "{a}_masks.dds"\n\tnormal = "{b}_normal.dds"\n\tproperties = "{c}_properties.dds"\n}}\n'
    for n, scale in (("wool_layout", 0.25), ("fine_layout", 0.1), ("whole_layout", 1.0)):
        t += f'\npattern_layout = {{\n\tname = "{P}{n}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for name, c in CLOTHS.items():
        t += f'\nvariation = {{\n\tname = "{P}{name}"\n\n\tpattern = {{\n\t\tweight = 1\n\n'
        for slot, stuff, layout in (("r", "wool", "wool"), ("g", "edges", "whole"), ("b", "shirt", "fine"), ("a", c[-1], "whole")):
            t += f'\t\t{slot} = {{ textures = "{P}{stuff}" layout = "{P}{layout}_layout" }}\n'
        t += f'\t}}\n\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/{P}{name}_palette.dds" }}\n}}\n'      # noqa: F821
    return t


def write(root):
    out = root / FOLDER                                              # noqa: F821
    out.mkdir(parents=True, exist_ok=True)
    edges(out)
    metals(out)
    for name in CLOTHS:
        save_palette(out / ("cwp_officer_soviet_%s_palette.dds" % name), colours(name))      # noqa: F821
    (root / FILE).write_text(text(), encoding="utf-8-sig", newline="\n")      # noqa: F821


if __name__ == "__main__":
    write(Path(sys.argv[1]))
