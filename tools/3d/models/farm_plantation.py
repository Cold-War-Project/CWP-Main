"""The model farm_plantation, built by tools/3d/rural.py, which also paints its texture."""
from rural import *

ROWS = ((-1.75, 0.625, -0.25, 1.75, False), (0.125, 0.75, 1.5, 1.75, True), (-1.75, -0.75, -0.875, 0.25, False),
        (-1.25, -1.75, 0.25, -1.0, False), (0.5, -1.75, 1.75, -1.0, True), (1.25, -0.5, 1.75, 0.5, False))


def land(p):
    """Bushes in long rows, which stand for coffee, tea, cotton, tobacco or cane alike, with tracks between the blocks."""
    L = p.level
    for i, box in enumerate(ROWS):
        bushes(p, *box, seed=i)
    field(p, -0.8125, -0.9375, 1.125, 0.5, "earth", 0.001, seed=1, edge=L == 0)
    if L < 2:
        field(p, 0.25, -1.75, 0.5, -0.9375, "earth", 0.0, True, seed=2, edge="fl" if L == 0 else False)
        field(p, -0.25, 0.5, 0.0, 1.75, "earth", 0.0, True, seed=3, edge="br" if L == 0 else False)


def factory(p):
    """Processing shed with loading bays, a drying house and a stove pipe; before it the drying floors."""
    L = p.level
    shed(p, -0.10, 0.14, 0.50, 0.38, 0.120, 0.205, "sheet", "roof", vent=True, gates=(("f", 0.25, 7), ("f", 0.75, 1), ("l", 0.5, 3)), wide=0.10, high=0.095)
    shed(p, 0.50, 0.20, 0.72, 0.36, 0.085, 0.135, "sheet", "roof", gates=(("f", 0.5, 3),), wide=0.09)
    if L == 2:
        return skinned(p, [(-0.05, -0.36, 0.01), (0.55, -0.36, 0.01), (0.55, 0.05, 0.01), (-0.05, 0.05, 0.01)], ("drying", 0.75, 0))
    for y in (-0.30, -0.10):  # drying floors
        crate(p, -0.05, y - 0.075, 0.55, y + 0.075, -0.03, 0.010, "concrete", ("drying", 0.75, 0.125 * (y > -0.2)))
    lathe(p, 0.60, 0.32, [(0.014, 0.08), (0.012, 0.215)], 6 if L == 0 else 4, "steel", 0.1, cap="steel")
    x0, y0, x1 = -0.08, 0.090, 0.48  # canopy over the bays
    for z, way in ((0.088, 1), (0.086, -1))[:2 - L]:
        o = [(x0, y0, z), (x1, y0, z), (x1, 0.138, z + 0.016), (x0, 0.138, z + 0.016)]
        skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], "roof")
    if L == 0:
        for k in range(5):
            rod(p, (x0 + 0.005 + k * 0.137, y0 + 0.006, -0.03), (x0 + 0.005 + k * 0.137, y0 + 0.006, 0.086), 0.008, "wood")
        pile(p, 0.02, 0.095, 0.14, 0.128, 0.040, 0)
        pile(p, 0.51, 0.14, 0.58, 0.18, 0.035, 1)
        pile(p, 0.63, -0.05, 0.70, 0.02, 0.040, 2)
        lorry(p, 0.40, -0.62, 10, 7, cab=1)
        tractor(p, 0.12, -0.44, 80, 1)
        trailer(p, 0.010, -0.42, 80, "green", 0.085)
    lorry(p, 0.30, 0.020, -80, 6, cab=0, load=("goods", 0.98 / 16, 1.01 / 16))


def homes(p):
    """Two rows of workers' houses, and the manager's house under trees."""
    L = p.level
    for j, y in enumerate((-0.68, -0.50)):
        if L == 2:
            house(p, -0.58, y, -0.02, y + 0.085, "block", "roof", rise=0.30)
        for k in range(4 if L < 2 else 0):
            x = -0.58 + 0.155 * k
            house(p, x, y, x + 0.110, y + 0.085, "block", ("roof", "roof", "tile")[(j + k) % 3], rise=0.32, high=0.060, chimney=False, foot=L == 0)
    x0, y0, x1, y1 = -0.56, 0.16, -0.32, 0.32
    house(p, x0, y0, x1, y1, "villa", "tile", 2, rise=0.42, chimney=False)
    if L == 2:
        return
    d = 0.045  # veranda
    skinned(p, [(x0 - 0.01, y0 - d, 0.052), (x1 + 0.01, y0 - d, 0.052), (x1 + 0.01, y0, 0.068), (x0 - 0.01, y0, 0.068)], "tile")
    if L == 0:
        skinned(p, [(x1 + 0.01, y0 - d, 0.050), (x0 - 0.01, y0 - d, 0.050), (x0 - 0.01, y0, 0.066), (x1 + 0.01, y0, 0.066)], "wood")
        for k in range(5):
            rod(p, (x0 + 0.004 + k * 0.058, y0 - d + 0.006, -0.03), (x0 + 0.004 + k * 0.058, y0 - d + 0.006, 0.053), 0.008, "wood")
        field(p, -0.62, 0.02, -0.27, 0.42, "pasture", 0.007, edge=False)
        car(p, -0.27, 0.07, 90, 4)


def green(p):
    for i, (x, y) in enumerate(((-0.76, 0.08), (-0.30, 0.53), (-0.72, 0.55), (1.16, -0.42), (1.18, -0.14), (1.62, 0.62), (0.44, 0.62), (0.20, 0.66))[:8 if p.level == 0 else 4]):
        palm_tree(p, x, y, 0.165 + 0.030 * (i % 3), 0.090)
    trees(p, ((-0.82, 0.38), (0.06, -0.74), (1.10, 0.62), (-1.45, -0.95))[:4 if p.level == 0 else 2], 0.078)


def build(sheet, level):
    """Plantation of a warm country."""
    p = Part(sheet, level)
    land(p)
    with grown(p, new=(0.03, 0.0)):
        factory(p)
        homes(p)
        tank(p, 0.76, 0.34, -0.03, 0.190, 0.085, 0.055, 9, "silo")
    green(p)
    return p.done()
