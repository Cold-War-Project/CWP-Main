"""The cloths of the field clothing: olive green, olive drab, khaki and grey-green cotton, five camouflage prints, their palettes and the accessory variations.
Step 7:  python3 run.py field dyes MOD_ROOT

A camouflage print is a pattern of up to four colours, one a channel: red the ground, then green, blue, alpha, each laid over the ones
before. A character gets one row of the palette: the same print, fresh or washed out, with trousers and undershirt to match."""
import struct
import sys
from pathlib import Path

import numpy as np

import camo
import dds

FOLDER = "gfx/models/portraits/cwp_clothes/cloths"
N = 512
lin = lambda c: np.asarray(c, float) ** 2.2
gam = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
COTTON, TEE = 0.78, 0.82                                             # how light bake.py paints jacket and undershirt (sRGB)
WOOL, SILK, LINEN = COTTON, COTTON, TEE                              # their names in the common bake.py
NAP = 0.86                                                           # mean of the cotton's own shading

# olive green 107 of the 1950s to 1980s; the browner olive drab 7 before it
OLIVE, DRAB, KHAKI, GREY = (0.214, 0.199, 0.138), (0.236, 0.202, 0.127), (0.430, 0.380, 0.268), (0.262, 0.280, 0.232)
# name: print, colours as they shall look, ground first; what the shirt below can be
CLOTHS = dict(olive=(None, (OLIVE,)), olive_drab=(None, (DRAB,)), khaki=(None, (KHAKI,)), grey_green=(None, (GREY,)),
              leaf=("leaf", ((0.385, 0.374, 0.276), (0.210, 0.242, 0.166), (0.238, 0.185, 0.132), (0.082, 0.084, 0.076))),
              tiger=("tiger", ((0.362, 0.353, 0.264), (0.200, 0.232, 0.163), (0.268, 0.214, 0.146), (0.076, 0.080, 0.072))),
              lizard=("lizard", ((0.402, 0.386, 0.300), (0.220, 0.250, 0.180), (0.262, 0.198, 0.147))),
              birch=("birch", ((0.210, 0.234, 0.164), (0.420, 0.400, 0.310))),
              woodland=("woodland", ((0.402, 0.366, 0.276), (0.194, 0.236, 0.158), (0.226, 0.172, 0.126), (0.078, 0.078, 0.075))))
# the undershirt has to stand out from the jacket: clearly darker or clearly lighter
SHIRTS = dict(olive=(0.148, 0.146, 0.104), white=(0.590, 0.575, 0.525), khaki=(0.455, 0.410, 0.305), brown=(0.205, 0.158, 0.112), black=(0.100, 0.100, 0.100))
WORN = dict(olive="olive white olive khaki olive white", olive_drab="white olive khaki white olive khaki", khaki="khaki white olive khaki white khaki", grey_green="white olive khaki white olive olive",
            leaf="olive olive olive khaki", tiger="olive black olive khaki", lizard="khaki olive white khaki", birch="white khaki white olive", woodland="olive brown olive brown")


def save(path, img, kind="DXT5"):
    dds.save(str(path), np.clip(img, 0, 1) * 255, kind)


def relief(path, h, size):
    """Heights (cm) on a tile of so many cm as a normal map in the game's layout."""
    d = 2 * size / N
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    save(path, np.stack([-gx * k, -gx * k, np.ones_like(h), gy * k], -1) * 0.5 + 0.5)


def cotton(size, seed=9, thread=1.0):
    """Sateen that has been washed often: short floats of thread lie side by side under a dull bloom. Heights and shading."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    lean = lambda a: np.stack([np.roll(r, i) for i, r in enumerate(a)])
    float_, nap = thread * lean(f(3.4, 0.7)), 0.5 * f(1.3, 1.3) + f(2.8, 2.8) + 0.8 * f(7, 7)
    h = 0.0011 * float_ + 0.0013 * nap
    shade = NAP + 0.026 * float_ + 0.014 * f(1.6, 1.6) + 0.016 * f(6, 6)
    return h * size / 13.5, np.stack([shade, 0.07 + 0 * h, 0 * h, 0.80 + 0.025 * f(2, 2)], -1)


def patterns(out):
    out.mkdir(parents=True, exist_ok=True)
    h, p = cotton(13.5)
    relief(out / "cwp_cotton_sateen_normal.dds", h, 13.5)
    save(out / "cwp_cotton_sateen_properties.dds", p)
    ground = np.zeros((N, N, 4))
    ground[..., 0] = 1
    save(out / "cwp_cotton_sateen_masks.dds", ground)
    # a print is 54 cm wide: at that size no thread shows, only the bloom and that ink takes unevenly
    h, p = cotton(54.0, 10, 0.2)
    relief(out / "cwp_cotton_print_normal.dds", 0.35 * h, 54.0)
    save(out / "cwp_cotton_print_properties.dds", p)
    for name in camo.PRINTS:
        a = ground.copy()
        a[..., 1:] = camo.prints(name)
        save(out / ("cwp_camouflage_%s_masks.dds" % name), a)


def palette(path, cloth):
    """16 colours wide, plain 32-bit like the game's. Each row is a bit more washed out than the one before, or less."""
    rows = []
    for i, shirt in enumerate(WORN[cloth].split()):
        fade = 0.5 + 0.5 * np.sin(2.4 * i + 1.7 * len(cloth))         # 0 fresh .. 1 old
        c = np.ones((16, 3))
        cols = [lin(v) for v in CLOTHS[cloth][1]]
        dust = lin((0.46, 0.45, 0.37))
        cols = [(v + (dust - v) * 0.12 * fade) * (1 + 0.12 * fade) for v in cols]
        for j in range(4):
            v = gam(cols[min(j, len(cols) - 1)] / (lin(COTTON) * NAP))
            c[j] = c[4 + j] = v
        inner = cols[0] if len(cols) == 1 else np.mean(cols, 0)      # inside, the print shows through only as a dull mixture
        c[12:] = gam((inner * 0.85 + lin((0.42, 0.42, 0.34)) * 0.15) / (lin(COTTON) * NAP))
        c[8:12] = gam(lin(SHIRTS[shirt]) / (lin(TEE) * NAP))
        rows.append(c)
    a = (np.clip(np.array(rows), 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    path.write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def text():
    t = "# Cloths of the field clothing in gfx/models/portraits/cwp_clothes. Written by tools/3d/clothes/field/dyes.py.\n"
    t += "# r = jacket, g = trousers, b = undershirt, a = the cloth's inner side; one row of the palette is one combination of all four.\n"
    sets = {"cwp_cotton_sateen": ("cotton_sateen",) * 3}
    sets.update({"cwp_camouflage_" + n: ("camouflage_" + n, "cotton_print", "cotton_print") for n in camo.PRINTS})
    for n, (a, b, c) in sets.items():
        t += f'\npattern_textures = {{\n\tname = "{n}"\n\tcolormask = "{FOLDER}/cwp_{a}_masks.dds"\n\tnormal = "{FOLDER}/cwp_{b}_normal.dds"\n\tproperties = "{FOLDER}/cwp_{c}_properties.dds"\n}}\n'
    for name, scale in (("cwp_cotton_layout", 0.25), ("cwp_camouflage_layout", 1.0)):
        t += f'\npattern_layout = {{\n\tname = "{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for cloth, (print_, _) in CLOTHS.items():
        plain = 'textures = "cwp_cotton_sateen" layout = "cwp_cotton_layout"'
        outer = 'textures = "cwp_camouflage_%s" layout = "cwp_camouflage_layout"' % print_ if print_ else plain
        t += f'\nvariation = {{\n\tname = "cwp_field_{cloth}"\n\n\tpattern = {{\n\t\tweight = 1\n\n\t\tr = {{ {outer} }}\n\t\tg = {{ {outer} }}\n\t\tb = {{ {plain} }}\n\t\ta = {{ {plain} }}\n\t}}\n'
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_field_{cloth}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    patterns(root / FOLDER)
    for cloth in CLOTHS:
        palette(root / FOLDER / ("cwp_field_%s_palette.dds" % cloth), cloth)
    p = root / "gfx/portraits/accessory_variations/cwp_field_clothing.txt"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text(), encoding="utf-8-sig", newline="\n")
