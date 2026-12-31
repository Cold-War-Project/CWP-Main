"""Colours of the officers' caps. Writes the accessory variations and one palette for each colouring.

    python3 colours.py MOD_ROOT

Columns of a palette row: 0-3 crown, 4-7 band, 8-11 piping, then the trimmings' four stripes: 12 the peak, 13 white for what has
its colours painted, 14 the strap, 15 badge and buttons.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path[:1] = [str(HERE), str(HERE.parent / "officer_shared"), str(HERE.parent), str(HERE.parent.parent)]

import struct                                                        # noqa: E402

import numpy as np                                                   # noqa: E402

from cloths import BLACK, BLUE, BRASS, DRAB, DRILL, GREEN, KHAKI, LACE, OLIVE, RED, SILVER, SKY, STONE, WAVE, WAVE_BLUE, WHITE      # noqa: E402

SHARED = "gfx/models/portraits/cwp_clothes/cloths"
FOLDER = "gfx/models/portraits/cwp_clothes/officer_cloths"
FILE = "gfx/portraits/accessory_variations/cwp_clothes_officer_caps.txt"
WOOL, NAP = 0.80, 0.78                                               # how light cloth is painted, the weave's mean shading (common dyes.py)
lin = lambda c: np.asarray(c, float) ** 2.2
gam = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
MADDER = (0.405, 0.040, 0.062)                                       # the French army's red
PATENT = (0.076, 0.076, 0.083)                                       # black patent leather, where its paint is lightest
GILT, SILVERED, LEATHER, BROWN = ("lace", LACE), ("lace", (0.78, 0.78, 0.80)), ("leather", (0.052, 0.050, 0.050)), ("leather", (0.150, 0.085, 0.050))
# crown, band, piping, strap; badge and buttons are brass but for those in SILVERY
CAPS = dict(west_army_green=(GREEN, (0.170, 0.172, 0.135), GREEN, GILT), west_olive_drab=(DRAB, (0.170, 0.148, 0.098), DRAB, BROWN),
            west_khaki=(KHAKI, KHAKI, KHAKI, BROWN), west_khaki_red=(KHAKI, RED, KHAKI, LEATHER),
            west_tropical=(DRILL, DRILL, DRILL, BROWN), west_tropical_red=(DRILL, RED, DRILL, LEATHER), west_stone=(STONE, STONE, STONE, LEATHER),
            west_air_force=(BLUE, (0.070, 0.078, 0.105), BLUE, SILVERED), west_white=(WHITE, BLACK, WHITE, GILT),
            soviet_army=(OLIVE, RED, RED, GILT), soviet_air_force=(OLIVE, SKY, SKY, GILT), soviet_parade=(WAVE, RED, RED, GILT), soviet_parade_air_force=(WAVE_BLUE, SKY, SKY, GILT),
            soviet_white=(WHITE, RED, RED, GILT), soviet_army_early=(OLIVE, RED, RED, LEATHER), soviet_air_force_early=(OLIVE, SKY, SKY, LEATHER), kepi_general=(MADDER, (0.052, 0.054, 0.066), MADDER, GILT))
SILVERY = "west_air_force",


def palette(path, name):
    crown, band, piping, (_, strap) = CAPS[name]
    rows = []
    for i in range(6):
        k = 1 + 0.07 * np.sin(2.4 * i + len(name))
        dye = lambda c: gam(lin(c) * k / (lin(WOOL) * NAP))
        c = np.ones((16, 3))
        c[0:4], c[4:8], c[8:12], c[12], c[14], c[15] = dye(crown), dye(band), dye(piping), PATENT, strap, SILVER if name in SILVERY else BRASS
        rows.append(c)
    a = (np.clip(rows, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    path.write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def straps(out):
    """The trimmings: four smooth stripes, patent leather, enamel on brass, the strap's gilt wire or leather, metal. Patent leather is black,
    its reflections faint but sharp, as on vanilla's peaks."""
    import dds
    for name, stuff in (("lace", (1.0, 0.50, 0.95, 0.42)), ("leather", (1.0, 0.12, 0.0, 0.42))):
        p = np.zeros((512, 512, 4))                                  # all of the game's patterns share one texture array: they need this size
        p[:128], p[128:256], p[256:384], p[384:] = (1.0, 0.24, 0.0, 0.13), (1.0, 0.28, 0.35, 0.34), stuff, (1.0, 0.55, 1.0, 0.36)
        dds.save(str(out / ("cwp_officer_cap_%s_properties.dds" % name)), p * 255, "DXT5")
    dds.save(str(out / "cwp_officer_cap_trim_normal.dds"), np.full((512, 512, 4), (0.5, 0.5, 1.0, 0.5)) * 255, "DXT5")


def text():
    t = "# Crown, band, piping and strap of the officers' caps. Written by tools/3d/clothes/officer_caps/colours.py.\n# r = crown, g = band, b = piping, a = strap.\n"
    block = lambda n, a, b, c: f'\npattern_textures = {{\n\tname = "{n}"\n\tcolormask = "{a}_masks.dds"\n\tnormal = "{b}_normal.dds"\n\tproperties = "{c}_properties.dds"\n}}\n'
    t += block("cwp_officer_cap_wool", f"{SHARED}/cwp_silk_rib", f"{SHARED}/cwp_wool_worsted", f"{SHARED}/cwp_wool_worsted")
    trim = f"{FOLDER}/cwp_officer_trim"
    for stuff in ("lace", "leather"):
        t += block("cwp_officer_cap_" + stuff, trim, f"{FOLDER}/cwp_officer_cap_trim", f"{FOLDER}/cwp_officer_cap_{stuff}")
    for name, scale in (("cwp_officer_cap_layout", 0.25), ("cwp_officer_cap_trim_layout", 1.0)):
        t += f'\npattern_layout = {{\n\tname = "{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for name, (*_, (stuff, _c)) in CAPS.items():
        t += f'\nvariation = {{\n\tname = "cwp_officer_cap_{name}"\n\n\tpattern = {{\n\t\tweight = 1\n\n'
        for slot in "rgb":
            t += f'\t\t{slot} = {{ textures = "cwp_officer_cap_wool" layout = "cwp_officer_cap_layout" }}\n'
        t += f'\t\ta = {{ textures = "cwp_officer_cap_{stuff}" layout = "cwp_officer_cap_trim_layout" }}\n\t}}\n\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_officer_cap_{name}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = root / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    straps(out)
    for name in CAPS:
        palette(out / ("cwp_officer_cap_%s_palette.dds" % name), name)
    (root / FILE).parent.mkdir(parents=True, exist_ok=True)
    (root / FILE).write_text(text(), encoding="utf-8-sig", newline="\n")
