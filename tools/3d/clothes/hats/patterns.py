"""What repeats over a hat's surface (nap of the felt, ribs of the ribbon) and the hats' colours: tiles, palettes, accessory variations.

A tile is 512 texels wide, as every pattern of the game (they share one array): colour mask, normal (x in green, y negated in alpha) and
properties (contact shadow, specular, metalness, roughness). On a hat one repeat of the second flat place is 54 cm, as on the suits.
A character gets one row of the palette: columns 0-3 colour the felt, 4-7 the ribbon, 8-11 what else there is.
The game leaves out relief of a pattern with a slope under 0.02 and shows it in full from 0.054.
"""
import struct
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

import hatview                                                       # noqa: F401  (makes the common tools importable)
import dds
from blocked import soft
from paint import FELT, RIBBON, STRAW, VELVET

FOLDER = "gfx/models/portraits/cwp_hats/patterns"
VARIATIONS = "gfx/portraits/accessory_variations/cwp_hats.txt"
N = 512
LAYOUTS = {"cwp_hat_felt_layout": 0.25, "cwp_hat_ribbon_layout": 0.1}      # tiles of 13.5 and 5.4 cm
lin = lambda c: np.asarray(c, float) ** 2.2
gam = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)


def tile(out, name, figure, height, size, props):
    """figure: share of the second colour, or several of them (…, k); height in cm on a tile of `size` cm; props: shadow, specular, metalness, roughness."""
    fig = np.zeros((N, N)) if figure is None else np.asarray(figure, float)
    fig = fig.reshape(N, N, -1)
    img = np.zeros((N, N, 4))
    img[..., 0] = 1
    img[..., 1 : 1 + fig.shape[-1]] = fig
    dds.save(str(out / ("%s_masks.dds" % name)), np.clip(img, 0, 1) * 255, "DXT5")
    d = 2 * size / N
    gx, gy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / d, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / d
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    x, y = -gx * k, -gy * k                                          # x right, y down the texture
    dds.save(str(out / ("%s_normal.dds" % name)), np.stack([x, x, np.ones_like(x), -y], -1) * 127.5 + 127.5, "DXT5")
    dds.save(str(out / ("%s_properties.dds" % name)), np.clip(np.stack([np.broadcast_to(p, (N, N)) for p in props], -1), 0, 1) * 255, "DXT5")
    return np.hypot(gx, gy)


def fuzz(rng, *s):
    """Even noise that closes at the tile's edges."""
    a = gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap")
    return (a - a.mean()) / a.std()


def strokes(rng, angle, long, wide):
    """Noise drawn out along a direction that may change from place to place: short hairs that lie that way."""
    out, n = np.zeros((N, N)), 9
    base = fuzz(rng, wide, wide)
    y, x = np.mgrid[:N, :N].astype(float)
    for s in np.linspace(-long, long, n):
        out += map_coordinates(base, [y + s * np.sin(angle), x + s * np.cos(angle)], order=1, mode="grid-wrap") * (1 - (s / long) ** 2 * 0.8)
    return (out - out.mean()) / out.std()


def felt(out):
    """Fur felt: a dense mat of fibres too short to follow, brushed one way, so that small patches catch the light a little differently."""
    rng = np.random.default_rng(11)
    way = 0.5 + 0.45 * fuzz(rng, 40, 40)
    hair, tuft = strokes(rng, way, 4.5, 0.8), strokes(rng, way, 6, 2.6)
    fleck = strokes(rng, way + 0.4, 4, 0.7)
    h = 0.0013 * hair + 0.0030 * tuft + 0.0022 * fuzz(rng, 3.2, 3.2)
    figure = 0.30 + 0.17 * fleck + 0.05 * tuft + 0.04 * fuzz(rng, 14, 14)      # lighter hairs mixed in
    shade = 0.93 + 0.018 * hair + 0.012 * tuft
    return tile(out, "cwp_hat_felt", figure, h, 13.5, (shade, 0.035, 0.0, 0.88 + 0.015 * tuft))


def grosgrain(out):
    """Ribbed ribbon: 48 cords of 1.1 mm across it, bound by fine threads."""
    rng = np.random.default_rng(12)
    y, x = np.meshgrid(*[(np.arange(N) + 0.5) / N] * 2, indexing="ij")
    c = (x * 48 + 0.010 * fuzz(rng, 60, 3)) % 1
    cord = np.sin(np.pi * c) ** 0.75
    thread = 0.5 + 0.5 * np.cos(2 * np.pi * (y * 64 + 0.5 * np.floor(x * 48 + 1e-6)))
    uneven = fuzz(rng, 40, 1.8)
    h = 0.016 * cord + 0.0016 * thread * cord + 0.0012 * uneven
    shade = 0.80 + 0.20 * cord * (0.94 + 0.06 * thread) + 0.012 * uneven
    dds.save(str(out / "cwp_hat_grosgrain_dull_properties.dds"), np.stack([shade, 0 * x + 0.075, 0 * x, 0.76 + 0.02 * uneven], -1).clip(0, 1) * 255, "DXT5")      # the same without its silk
    return tile(out, "cwp_hat_grosgrain", 0.25 * thread, h, 5.4, (shade, 0.14, 0.06, 0.66 + 0.02 * uneven))


def fur(out):
    """Shorn sheepskin seen from very near: fine hairs that lie down the skin, some of them lighter. Locks and clouds are the hat's own."""
    rng = np.random.default_rng(13)
    way = np.pi / 2 + 0.60 * fuzz(rng, 24, 24) + 0.25 * fuzz(rng, 8, 8)
    hair, lock = strokes(rng, way, 4.5, 0.7), strokes(rng, way, 6, 1.8)
    fleck = strokes(rng, way + 0.15, 4.5, 0.8)
    h = 0.0020 * hair + 0.0045 * lock
    figure = 0.30 + 0.15 * fleck + 0.06 * lock
    return tile(out, "cwp_hat_fur", figure, h, 13.5, (0.92 + 0.030 * hair + 0.018 * lock, 0.06, 0.0, 0.90 + 0.012 * lock))


def velvet(out):
    """Cut pile: no weave to be seen, only how it lies, a little different from place to place, and its sheen where one looks along it."""
    rng = np.random.default_rng(14)
    way = np.pi / 2 + 0.5 * fuzz(rng, 50, 50)
    lie, tuft = strokes(rng, way, 14, 5.0), strokes(rng, way, 5, 1.6)
    h = 0.0012 * tuft + 0.0010 * fuzz(rng, 1.0, 1.0)
    figure = 0.35 + 0.13 * lie + 0.09 * tuft + 0.06 * fuzz(rng, 0.8, 0.8)
    return tile(out, "cwp_hat_velvet", figure, h, 13.5, (0.90 + 0.02 * lie + 0.015 * tuft, 0.02, 0.0, 0.67 + 0.02 * tuft))


def straw(out):
    """Toquilla straw as panamas are woven: two sets of flat strands across each other, over two and under two, so that rows of them lean
    left and right by turns. 36 rows of 3.75 mm. Every strand has its own tone, and a little of it changes from one float to the next."""
    rng, n = np.random.default_rng(15), 36
    y, x = np.meshgrid(*[(np.arange(N) + 0.5) / N * n] * 2, indexing="ij")
    x, y = x + 0.07 * fuzz(rng, 40, 40) + 0.03 * fuzz(rng, 12, 12), y + 0.07 * fuzz(rng, 40, 40) + 0.03 * fuzz(rng, 12, 12)
    i, j = x + y, y - x                                              # strands of the first set lie along i = whole, of the second along j
    a, b = np.floor(i).astype(int), np.floor(j).astype(int)
    first = (a + b) % 4 < 2                                          # whose turn it is to lie on top
    across = np.where(first, i - a, j - b)
    along = np.where(first, (j + a) % 4, (i + b) % 4 - 2) / 2        # 0..1 from where it comes up to where it goes under
    turn = np.where(first, np.floor((j + a) / 4), np.floor((i + b) / 4)).astype(int)
    pick = lambda T: np.where(first, T[0][a % n, turn % (n // 2)], T[1][b % n, turn % (n // 2)])
    tone = pick(0.65 * rng.standard_normal((2, n, 1)) + 0.65 * rng.standard_normal((2, n, n // 2)))
    tan = pick(np.minimum(0.5 * np.maximum(rng.standard_normal((2, n, 1)) - 0.8, 0), 0.35) + 0.6 * np.maximum(rng.standard_normal((2, n, n // 2)) - 1.2, 0))
    wide = pick(1 + 0.06 * rng.standard_normal((2, n, n // 2)))
    fibre = np.where(first, strokes(rng, -np.pi / 4, 9, 0.7), strokes(rng, np.pi / 4, 9, 0.7))
    cross = np.clip(1 - np.abs((2 * across - 1) * wide) ** 3.0, 0, 1)
    rise = np.sin(np.pi * np.clip(along, 0, 1)) ** 0.7
    h = 0.030 * cross ** 0.8 * (0.35 + 0.65 * rise) + 0.0009 * fibre
    shade = 0.40 + 0.60 * np.clip(cross * 1.4, 0, 1) ** 0.8 * (0.42 + 0.58 * np.clip(rise * 1.2, 0, 1)) + 0.018 * fibre
    figure = np.stack([0.38 + 0.20 * tone + 0.07 * fibre, 0.42 * tan], -1)
    return tile(out, "cwp_hat_straw", figure, gaussian_filter(h, 0.7, mode="wrap"), 13.5, (gaussian_filter(shade, 0.5, mode="wrap"), 0.20, 0.0, 0.60 - 0.02 * fibre))


TILES = {"felt": (felt, 0.93), "grosgrain": (grosgrain, 0.93), "fur": (fur, 0.92), "velvet": (velvet, 0.90), "straw": (straw, 0.855)}      # and their mean shading

CLOTH = "gfx/portraits/accessory_variations/textures/patterns/generic/generic_cotton_standard_fine_01", 0.71      # the game's own fine cotton, for the band of a straw hat
LEVEL = {"felt": FELT, "fur": FELT, "velvet": VELVET, "straw": STRAW}

LINING = (0.105, 0.098, 0.098)                                       # quilted satin in the ushanka, dark in all of them

# colours as they shall look (sRGB): felt, its lighter hairs, ribbon, its threads; all 8 rows of a palette vary them a little
HATS = {"homburg_black": ("felt", (0.048, 0.048, 0.051), (0.072, 0.072, 0.077), (0.056, 0.056, 0.061), (0.080, 0.080, 0.087)),
        "homburg_dark_grey": ("felt", (0.188, 0.191, 0.200), (0.262, 0.266, 0.276), (0.098, 0.099, 0.106), (0.135, 0.136, 0.144)),
        "ushanka_dark_grey": ("fur", (0.166, 0.162, 0.156), (0.262, 0.256, 0.247), (0.232, 0.226, 0.218), (0.298, 0.291, 0.282)),
        "ushanka_black": ("fur", (0.062, 0.061, 0.063), (0.115, 0.113, 0.116), (0.150, 0.148, 0.150), (0.200, 0.198, 0.200)),
        "ushanka_brown": ("fur", (0.215, 0.143, 0.095), (0.345, 0.245, 0.170), (0.300, 0.235, 0.175), (0.390, 0.315, 0.245)),
        "songkok_black": ("velvet", (0.040, 0.040, 0.043), (0.075, 0.075, 0.082), (0.040, 0.040, 0.043), (0.075, 0.075, 0.082)),
        "panama_natural": ("straw", (0.640, 0.575, 0.455), (0.740, 0.680, 0.560), (0.650, 0.600, 0.520), (0.650, 0.600, 0.520)),
        "fedora_grey": ("felt", (0.350, 0.350, 0.347), (0.415, 0.415, 0.410), (0.110, 0.114, 0.128), (0.155, 0.160, 0.178)),
        "fedora_brown": ("felt", (0.255, 0.178, 0.125), (0.315, 0.230, 0.168), (0.140, 0.088, 0.058), (0.190, 0.126, 0.088)),
        "fedora_charcoal": ("felt", (0.124, 0.127, 0.126), (0.166, 0.170, 0.168), (0.055, 0.055, 0.060), (0.080, 0.080, 0.087)),
        "fedora_navy": ("felt", (0.066, 0.078, 0.126), (0.094, 0.109, 0.168), (0.045, 0.052, 0.086), (0.066, 0.075, 0.118))}
DULL = {h for h in HATS if h.startswith(("fedora", "ushanka"))}      # a soft hat has a plain ribbon: silk would shine lighter than dark felt; the tape is cotton
TAN = (0.560, 0.450, 0.310)                                          # the few darker strands in straw


def palette(path, name):
    """16 colours wide, one row for each shade a character may get, plain 32-bit like the game's."""
    stuff, ground, figure, ribbon, thread = HATS[name]
    i = np.arange(8)
    seed = sum(map(ord, name))
    light = 1 + 0.13 * np.sin(2.4 * i + seed)                        # no two felts are dyed quite alike
    warm = 0.05 * np.sin(1.7 * i + 0.5 * seed)
    tint = np.stack([1 + warm, np.ones(8), 1 - warm], -1)
    c = np.ones((8, 16, 3))
    own, band = (LEVEL[stuff], TILES[stuff][1]), (STRAW, CLOTH[1]) if stuff == "straw" else (RIBBON, TILES["grosgrain"][1])
    columns = [(0, ground, 1.0, own), (1, figure, 1.0, own), (4, ribbon, 0.5, band), (5, thread, 0.5, band), (8, LINING, 0.0, band), (9, LINING, 0.0, band)]
    for k, rgb, much, base in columns + [(2, TAN, 1.0, own)] * (stuff == "straw"):
        c[:, k] = gam(lin(rgb) * (1 + (light[:, None] - 1) * much) * (1 + (tint - 1) * much) / (lin(base[0]) * base[1]))
    a = (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    Path(path).write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def text():
    t = "# Felt, straw, fur and ribbon of the hats in gfx/models/portraits/cwp_hats. Written by tools/3d/clothes/hats/patterns.py.\n"
    t += "# r = the hat's own stuff, g = its ribbon or tape, b = a lining.\n"
    for n in TILES:
        t += f'\npattern_textures = {{\n\tname = "cwp_hat_{n}"\n\tcolormask = "{FOLDER}/cwp_hat_{n}_masks.dds"\n\tnormal = "{FOLDER}/cwp_hat_{n}_normal.dds"\n\tproperties = "{FOLDER}/cwp_hat_{n}_properties.dds"\n}}\n'
    g = f"{FOLDER}/cwp_hat_grosgrain"
    t += f'\npattern_textures = {{\n\tname = "cwp_hat_grosgrain_dull"\n\tcolormask = "{g}_masks.dds"\n\tnormal = "{g}_normal.dds"\n\tproperties = "{g}_dull_properties.dds"\n}}\n'
    t += f'\npattern_textures = {{\n\tname = "cwp_hat_cloth"\n\tcolormask = "{CLOTH[0]}_masks.dds"\n\tnormal = "{CLOTH[0]}_normal.dds"\n\tproperties = "{CLOTH[0]}_properties.dds"\n}}\n'
    for name, scale in LAYOUTS.items():
        t += f'\npattern_layout = {{\n\tname = "{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for hat, (stuff, *_) in HATS.items():
        t += f'\nvariation = {{\n\tname = "cwp_hat_{hat}"\n\n\tpattern = {{\n\t\tweight = 1\n\n'
        t += f'\t\tr = {{ textures = "cwp_hat_{stuff}" layout = "cwp_hat_felt_layout" }}\n'
        band = "cloth" if stuff == "straw" else "grosgrain_dull" if hat in DULL else "grosgrain"
        t += "".join(f'\t\t{k} = {{ textures = "cwp_hat_{band}" layout = "cwp_hat_ribbon_layout" }}\n' for k in "gba")
        t += f'\t}}\n\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_hat_{hat}_palette.dds" }}\n}}\n'
    return t


def write(mod, tiles=True):
    out = Path(mod) / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    if tiles:
        for n, (make, mean) in TILES.items():
            g = make(out)
            print("%-10s slope: median %.3f, 95%% %.3f" % (n, np.median(g), np.percentile(g, 95)))
    for hat in HATS:
        palette(out / ("cwp_hat_%s_palette.dds" % hat), hat)
    p = Path(mod) / VARIATIONS
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text(), encoding="utf-8-sig", newline="\n")


if __name__ == "__main__":
    write(hatview.MOD)
