"""The model farm_ranch, built by tools/3d/rural.py, which also paints its texture."""
from rural import *

PADDOCKS = ((-1.75, 0.5, -0.25, 1.75), (0.75, -0.75, 1.75, 1.0), (-1.75, -1.75, -0.25, -1.0))  # the grass of the map behind fences, so the herds stand on any land


def land(p):
    L = p.level
    for x0, y0, x1, y1 in PADDOCKS:
        fence(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 0.042, 0.5, span=0.5)
    fence(p, [(-1.0, 0.5), (-1.0, 1.75)], 0.042, 0.42, span=0.5)
    field(p, 0.25, 1.25, 1.25, 1.75, "green", 0.010, seed=5, edge=L == 0)
    field(p, 0.25, -1.75, 1.25, -1.25, "stubble", 0.0, seed=6, edge=L == 0)
    field(p, -1.25, -0.875, 0.625, 0.375, "earth", 0.001, seed=7, edge=L == 0)
    for x, y, turn in ((0.42, -1.40, 20), (0.72, -1.62, 70), (0.90, -1.38, 10), (1.10, -1.56, 50))[:3 - L]:
        bale(p, x, y, turn)


def cattle(p):
    herd(p, -0.88, 0.75, -0.40, 1.15, 6, 0, 3)
    herd(p, 0.90, 0.10, 1.55, 0.70, 8, 1, 5)
    herd(p, -1.25, -1.55, -0.70, -1.15, 5, 2, 8)


def sheds(p):
    """Two cattle sheds with raised ridges and a feed passage, and the pen before them."""
    L = p.level
    for y in (-0.10, 0.16):
        box = (-0.92, y - 0.085, 0.02, y + 0.085)
        shed(p, *box, 0.082, 0.140, "boards" if y > 0 else "sheet", "pale", vent=True, gates=(("r", 0.5, 7), ("l", 0.5, 7)), wide=0.095, high=0.080)
        if L == 0:  # open upper half of the long side: dark, behind a boarded breast
            for k in range(6):
                x = -0.88 + 0.150 * k
                upright(p, (x, y - 0.090), (x + 0.120, y - 0.090), 0.036, 0.070, dark(p))
    if L == 0:
        for x in (-0.60, -0.25):  # troughs
            crate(p, x - 0.07, -0.250, x + 0.07, -0.228, -0.03, 0.016, "concrete", "stubble")


def silage(p):
    """Two tower silos and walled bunkers under sheeting."""
    L = p.level
    tower_silo(p, 0.16, 0.10, 0.062, 0.36)
    tower_silo(p, 0.31, 0.10, 0.062, 0.31)
    if L < 2:
        crate(p, 0.115, -0.09, 0.355, 0.03, DEEP, 0.075, "boards")
        roof(p, 0.115, -0.09, 0.355, 0.03, 0.075, 0.115, "roof", "boards")
    x0, x1, y0, y1, n = -0.95, -0.50, -0.70, -0.42, 3
    wide = (x1 - x0) / n
    if L == 2:
        return crate(p, x0, y0, x1, y1, -0.03, 0.045, "concrete", "green")
    crate(p, x0, y1, x1, y1 + 0.012, -0.03, 0.062, "concrete", "concrete")
    for k in range(n + 1):
        x = x0 + wide * k
        crate(p, x - 0.006, y0, x + 0.006, y1, -0.03, 0.056, "concrete", "concrete", "b")
        if k == n:
            break
        a, b, c = x + 0.006, x + wide - 0.006, y0 + (0.03, 0.12, 0.06)[k]
        top, skin = 0.050 - 0.008 * k, ("green", "coats", "green")[k]
        skin = coat(5) if skin == "coats" else (skin, 0.05, k * 0.2, (0.1, 0.9))
        skinned(p, [(a, c, -0.01), (b, c, -0.01), (b, c + 0.05, top), (a, c + 0.05, top)], ("chips", 0.10, k * 0.2))
        skinned(p, [(a, c + 0.05, top), (b, c + 0.05, top), (b, y1, top + 0.006), (a, y1, top + 0.006)], skin)
    if L == 0:
        for i in range(5):  # tyres on the sheeting
            x, y = x0 + wide * 1.5 + 0.045 * math.cos(i * 2.4), -0.485 + 0.040 * math.sin(i * 1.7)
            lathe(p, x, y, [(0.009, 0.040), (0.006, 0.054)], 5, dark(p)[0], 0.01, dark(p)[2], (0.5, 0.8), cap="steel")


def loading(p):
    """Ramp with rails, the stock lorry backed up to it, a tractor with straw."""
    L = p.level
    if L == 2:
        return
    x, y = 0.10, -0.44
    o = [(x - 0.028, y - 0.10), (x + 0.028, y - 0.10), (x + 0.028, y + 0.05), (x - 0.028, y + 0.05)]
    skinned(p, [(*o[0], 0.026), (*o[1], 0.026), (*o[2], -0.01), (*o[3], -0.01)], "wood")
    upright(p, o[0], o[1], -0.03, 0.026, "concrete")
    for a, b, way in ((o[1], o[2], 1), (o[0], o[3], -1)):
        tri = [(*a, -0.03), (*b, -0.03), (*b, -0.01), (*a, 0.026)]
        skinned(p, tri if way > 0 else [tri[1], tri[0], tri[3], tri[2]], "concrete")
    lorry(p, x, y - 0.185, 0, 8, cab=1, long=0.150)
    tractor(p, -0.28, -0.40, 75, 0)
    trailer(p, -0.395, -0.37, 75, "stubble", 0.09)
    if L == 0:
        for u in (x - 0.030, x + 0.030):
            fence(p, [(u, y - 0.10), (u, y + 0.24)], 0.056, 0.17)


def homestead(p):
    house(p, -1.42, -0.10, -1.20, 0.04, "render", "tile", 1, rise=0.52, high=0.070)
    if p.level < 2:
        house(p, -1.32, 0.04, -1.22, 0.14, "render", "tile", 1, True, high=0.070, doors="", chimney=False, foot=False)
        trees(p, ((-1.46, 0.10), (-1.45, -0.18), (-1.12, 0.20))[:3 - 2 * p.level], 0.060)
    if p.level == 0:  # the garden fence
        fence(p, [(-1.50, -0.24), (-1.10, -0.24), (-1.10, 0.10)], 0.026, 0.2)


def build(sheet, level):
    """Stock farm: sheds, silage, a loading ramp, cattle on fenced pasture."""
    p = Part(sheet, level)
    land(p)
    cattle(p)
    with grown(p, new=(0.0, 0.0625)):
        for piece in (sheds, silage, loading):
            piece(p)
    with grown(p, (-1.31, 0.0), (-1.50, 0.0)):
        homestead(p)
    trees(p, ((0.55, 1.08),)[:2 - level], 0.080)
    with grown(p, (0.62, -0.95), f=1.2):
        windpump(p, 0.62, -0.95, 0.25)
        if level == 0:  # its trough
            lathe(p, 0.72, -0.93, [(0.034, -0.03), (0.034, 0.018)], 9, "silo", 0.3, cap="coats")
    return p.done()
