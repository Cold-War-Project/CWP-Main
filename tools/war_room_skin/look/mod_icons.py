"""Icons that the mod itself draws in another style, for the war room:

    laws, institutions, treaty articles, mobilization    embossed glyphs become flat ivory signs like all others
    signs of the currencies                              brass letters become ivory ones, thin ones a little bolder
    buildings                                            painted scenes become black and white prints; the goods in
                                                         their corner stay in colour
    journal entries                                      cut-out photos: drawn anew as signs, see signs/icons.tsv

The originals are looked up in the repository, or in the folders that the environment variable CWP_ICONS names
(other branches, unpacked, with a colon between them), so that the skin can follow a branch that hasn't landed. A name
that none has is left out, and its picture in the skin stays as it is. ../sources.py then writes down whose work the originals are.

The game's own pictures are never repainted. So a building counts only if tools/icon_art made its picture from a
photo, and where that picture shows goods in the game's drawing, scenes/ has the scene without them
(<building>.<good>.webp, made by the same tool) and scenes/goods/ has goods of our own (goods_models.py).
"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

import dds
from base import LAMP, SIGN
from build import ROOT, tex
from paint import Tex, clip, rgb, smooth
from signs import carve, globe, join, less, over, register, sign

ROOTS = [r for r in os.environ.get("CWP_ICONS", "").split(os.pathsep) if r] + [ROOT]
LAW, PRINT = 152, 192      # sides of the new pictures of laws and buildings; the originals have 304 and 256


def files(folder):
    """name below icons/ -> file, for all pictures in a folder of the mod"""
    out = {}
    for root in ROOTS[::-1]:
        folder_ = os.path.join(root, "gfx", "interface", "icons", folder)
        if os.path.isdir(folder_):
            out.update({f"icons/{folder}/{f}": os.path.join(folder_, f) for f in sorted(os.listdir(folder_)) if f.endswith(".dds")})
    return out


def recipes():
    """The recipes by which tools/icon_art made the building pictures: name -> options."""
    for root in ROOTS:
        path = os.path.join(root, "tools", "icon_art", "photo_options.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)["buildings"]
    return {}


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWN = {f"icons/building_icons/{f.split('.')[0]}.dds": os.path.join(HERE, "scenes", f)
       for f in sorted(os.listdir(os.path.join(HERE, "scenes"))) if f.endswith(".webp")}
MADE = recipes()
SCENES = {n: f for n, f in files("building_icons").items() if os.path.basename(n)[:-4] in MADE and n not in OWN}
OPTIONS = ("clear_and_hold", "deep_operations", "sam_belt", "territorial_defense")      # the others: signs/people.tsv
MONEY = 104
GLYPHS = {MONEY: files("cwp_currency"),
          LAW: {**files("law_icons/cwp"), **files("institution_icons/cwp")},
          100: files("diplomatic_treaties_articles_icons/cwp"),
          208: {n: f for n, f in files("mobilization_options/cwp").items() if os.path.basename(n)[:-4] in OPTIONS}}


def fit(t, side):
    """Resized to side by side, the colour weighted by the opacity."""
    h, w = t.shape[:2]
    a = t[..., 3:]
    p = np.concatenate([t[..., :3] * a, a], -1)
    p = np.stack([ndimage.zoom(p[..., i], (side / h, side / w), order=1, grid_mode=True, mode="nearest") for i in range(4)], -1)
    return np.concatenate([p[..., :3] / np.maximum(p[..., 3:], 1e-4), p[..., 3:]], -1)


def ivory(w, h, name):
    """The glyph is what is bright; its shadow and the dark seams are not."""
    src = fit(dds.read(GLYPHS[w][name]), 2 * w)
    solid = src[..., 3] * smooth(0.16, 0.34, src[..., :3].max(-1))
    d = ndimage.distance_transform_edt(solid < 0.5) - ndimage.distance_transform_edt(solid >= 0.5)
    d = np.where(np.abs(d) <= 1, 1 - 2 * solid, d - np.sign(d) * 0.5)
    if w == MONEY:  # read at a fifth of this size: thin strokes get bolder
        half = -2 * d[d < 0].mean()
        d = d - clip(w / 15 - half, 0, 3)
    return carve(Tex(w, h, ss=2), [(SIGN, d / 2)])


def picture(path, size=None, box=None):
    image = Image.open(path).convert("RGBA")
    return np.array(image.resize(size, Image.LANCZOS, box) if size else image, np.float32) / 255


def lay(t, good):
    """Lays goods into the lower right corner, three fifths as wide as the picture, with a soft shadow round them."""
    path = os.path.join(HERE, "scenes", "goods", good + ".webp")
    solid = picture(path)[..., 3] > 0.4
    (top, *_, bottom), (left, *_, right) = np.nonzero(solid.any(1))[0], np.nonzero(solid.any(0))[0]
    n = len(t)
    side, edge = 0.6 * n / (max(bottom - top, right - left) + 1), round(n * 0.047)
    h, w = round((bottom - top + 1) * side), round((right - left + 1) * side)
    g = np.zeros((n, n, 4), np.float32)
    g[n - edge - h:n - edge, n - edge - w:n - edge] = picture(path, (w, h), (left, top, right + 1, bottom + 1))
    solid = g[..., 3:]
    grey = g[..., :3] @ np.array([0.34, 0.50, 0.16], np.float32)
    colour = 0.8 * g[..., :3] + 0.2 * grey[..., None]
    shade = 1 - 0.75 * ndimage.gaussian_filter(solid[..., 0], 0.035 * n)
    t[..., :3] = t[..., :3] * shade[..., None] * (1 - solid) + colour * solid
    return t


def print_(w, h, name):
    """A print from the files: warm black and white with deep shadows. Only the goods keep their colour."""
    t = fit(picture(OWN[name]) if name in OWN else dds.read(SCENES[name]), w)
    grey = t[..., :3] @ np.array([0.34, 0.50, 0.16])
    grey = clip((grey - 0.05) * 1.10)
    grey = grey * 0.55 + grey * grey * (3 - 2 * grey) * 0.45
    paper = grey[..., None] * rgb(LAMP) * 1.02
    keep = np.full((h, w, 1), 0.07)
    if name in SCENES and MADE[os.path.basename(name)[:-4]].get("object"):
        y, x = (np.mgrid[0:h, 0:w] + 0.5) / w
        keep += 0.68 * (smooth(0.46, 0.60, x) * smooth(0.46, 0.60, y))[..., None]
    t[..., :3] = clip(paper * (1 - keep) + t[..., :3] * keep)
    return lay(t, os.path.basename(OWN[name]).split(".")[1]) if name in OWN else t


for side, glyphs in GLYPHS.items():
    tex(*glyphs, size=(side, side))(ivory)
tex(*SCENES, *OWN, size=(PRINT, PRINT))(print_)


# --- words for the journal entries of the mod ------------------------------------------------------------
@sign
def mushroom(p):
    """The cloud over a test site."""
    cap = join(p.egg(50, 34, 45, 13), p.disc(20, 28, 14), p.disc(35, 18, 15), p.disc(56, 15, 14), p.disc(74, 23, 15), p.disc(84, 32, 10))
    collar = p.egg(50, 57, 25, 5.5)
    stem = p.poly((42, 44), (58, 44), (59, 66), (66, 84), (34, 84), (41, 66), r=1)
    foot = join(p.egg(50, 92, 43, 7), p.disc(26, 88, 8), p.disc(74, 88, 8), p.disc(50, 87, 9))
    return [("a", over(collar, over(cap, stem, 4), 4)), ("c", foot)]


@sign
def lander(p):
    """The first ship to stand on the Moon."""
    window = join(p.poly((38, 20), (47, 20), (47, 31), r=0.5), p.poly((62, 20), (53, 20), (53, 31), r=0.5))
    cabin = less(join(p.poly((36, 10), (64, 10), (76, 22), (76, 35), (66, 45), (34, 45), (24, 35), (24, 22), r=1), p.rect(44, 1, 56, 9, 1)), window)
    legs = [join(p.line((s(26), 57), (s(10), 92), w=6), p.line((s(32), 72), (s(14), 84), w=5), p.rect(min(s(1), s(20)), 91, max(s(1), s(20)), 98, 2))
            for s in (lambda x: x, lambda x: 100 - x)]
    return join(cabin, p.rect(24, 50, 76, 72, 2), p.poly((44, 76), (56, 76), (63, 90), (37, 90), r=1), *legs)


@sign
def station(p):
    """A space station: living quarters between two pairs of wings."""
    hull = join(p.rect(42, 4, 58, 96, 6), p.rect(35, 38, 65, 62, 4))
    wings = join(*[p.rect(x, y, x + 32, y + 22, 1) for x in (0, 68) for y in (12, 66)])
    cells = join(*[p.rect(x, 0, x + 3, 100) for x in (9, 20.5, 76.5, 88)], *[p.rect(0, y, 100, y + 3) for y in (21.5, 75.5)])
    arms = join(p.rect(30, 20, 70, 26), p.rect(30, 74, 70, 80))
    return join(less(hull, p.rect(35, 32, 65, 35), p.rect(35, 65, 65, 68)), less(arms, p.rect(38, 0, 62, 100)), less(wings, cells))


@sign
def desk_globe(p):
    ball = p.at(48, 40, 0.70, 20)
    return join(globe(ball) * 0.70, p.bow(48, 40, 41, 6.5, 22, 200), p.rect(44, 80, 56, 92), p.rect(26, 90, 74, 99, 3))


@sign
def mast(p):
    """A transmitter and its waves."""
    tower = join(p.line((50, 30), (29, 98), w=7), p.line((50, 30), (71, 98), w=7), p.line((41, 60), (59, 60), w=6), p.line((35, 80), (65, 80), w=6))
    waves = join(*[p.bow(50, 26, r, 7, a, a + 80) for r in (23, 40) for a in (50, 230)])
    return [("a", join(tower, p.disc(50, 26, 9))), ("c", waves)]


register("icons.tsv")
