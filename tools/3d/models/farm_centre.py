"""The model farm_centre, built by tools/3d/rural.py, which also paints its texture."""
from rural import *


def streets(p):
    """A through road along the front, a lane to the back, the paved square between them."""
    L = p.level
    field(p, -0.91, -0.625, 0.91, -0.375, "tarmac", 0.001, seed=1, edge=L == 0, road=True)
    field(p, 0.25, -0.375, 0.45, 0.91, "tarmac", 0.001, True, seed=2, edge="lrb" if L == 0 else False, road=True)
    field(p, -0.55, -0.375, 0.25, 0.20, "earth", 0.001, seed=3, edge="lb" if L == 0 else False)
    if L < 2:  # kitchen gardens
        for k, (x0, y0, x1, y1, strip) in enumerate(((-0.90, 0.70, -0.72, 0.90, "green"), (-0.70, 0.70, -0.56, 0.90, "plough"), (0.62, 0.77, 0.84, 0.90, "green"),
                                                     (0.02, -0.90, 0.12, -0.72, "green"), (-0.28, 0.70, -0.04, 0.80, "plough"))):
            field(p, x0, y0, x1, y1, strip, 0.004, seed=k, edge=L == 0)


def store(p):
    """Co-op store under a flat roof with a canopy on posts."""
    L, (x0, y0, x1, y1) = p.level, (-0.50, 0.00, -0.06, 0.18)
    if L == 2:
        return p.box(x0, y0, x1, y1, -0.03, 0.095, "render", top="concrete")
    crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete")
    p.box(x0, y0, x1, y1, 0.0, 0.095, "render", top="concrete" if L else None)
    for k in range(4):
        a, b = x0 + 0.012 + k * 0.105, x0 + 0.112 + k * 0.105
        upright(p, (a, y0 - 0.005), (b, y0 - 0.005), 0.004, 0.070, cell("shop", (0, 3, 1, 2)[k], 8))
    crate(p, x0 - 0.01, y0 - 0.075, x1 + 0.01, y0, 0.074, 0.084, coat(14), "concrete", "b", under="concrete" if L == 0 else None)
    if L:
        return
    p.flat(x0, y0, x1, y1, 0.095, "concrete", 0.006, 0.014, "concrete")
    for k in range(5):
        rod(p, (x0 + 0.44 * k / 4, y0 - 0.068, -0.03), (x0 + 0.44 * k / 4, y0 - 0.068, 0.076), 0.008, "steel")
    crate(p, -0.40, y0 - 0.012, -0.16, y0 - 0.004, 0.092, 0.122, coat(4), coat(4))  # blank board
    crate(p, -0.20, 0.09, -0.14, 0.14, 0.109, 0.135, cell("doors", 5, 8), "steel")
    pile(p, -0.055, 0.02, 0.005, 0.07, 0.040, 3)
    pile(p, -0.05, 0.09, 0.005, 0.14, 0.050, 6)


def market(p):
    """Stalls on the square."""
    L = p.level
    if L == 2:
        return
    for k, (x, y) in enumerate(((-0.02, -0.14), (0.09, -0.14), (-0.02, -0.25), (0.09, -0.25))):
        crate(p, x - 0.036, y - 0.012, x + 0.036, y + 0.016, -0.01, 0.026, "wood", cell("goods", (3, 5, 15, 4)[k], 16, rows=(0.0, 0.45)))
        cloth = coat((9, 4, 14, 3)[k])
        ridge, low, d = 0.080, 0.062, 0.030
        for way in (1, -1):
            o = [(x - 0.042, y - d * way, low), (x + 0.042, y - d * way, low), (x + 0.042, y, ridge), (x - 0.042, y, ridge)]
            skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], cloth)
            if L == 0:  # seen from below
                o = [(u, v, w - 0.002) for u, v, w in o]
                skinned(p, [o[1], o[0], o[3], o[2]] if way > 0 else o, cloth)
                for u in (x - 0.038, x + 0.038):
                    rod(p, (u, y - (d - 0.003) * way, -0.03), (u, y - (d - 0.003) * way, low), 0.005, "wood")


def hall(p):
    """Village hall with a clock turret."""
    L, (x0, y0, x1, y1) = p.level, (-0.86, -0.30, -0.64, 0.10)
    if L < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete")
    p.box(x0, y0, x1, y1, 0.0 if L < 2 else -0.03, 0.110, "render")
    roof(p, x0, y0, x1, y1, 0.110, 0.200, "tile", "render", True)
    x, y, h = -0.75, -0.250, 0.030
    face = cell("shop", 7, 8)
    crate(p, x - h, y - h, x + h, y + h, 0.150, 0.262, ("render", 0.05, 0.0, (0.02, 0.12)))
    if L < 2:
        for a, b in (((x - h, y - h), (x + h, y - h)), ((x + h, y - h), (x + h, y + h)), ((x - h, y + h), (x - h, y - h))):
            c, d = beside(a, b, 0.005)
            upright(p, c, d, 0.205, 0.257, ("shop", 0.80 / 8, 7.10 / 8))
        # Tall windows and the porch.
        for k in range(3):
            upright(p, (x1 + 0.005, y0 + 0.05 + k * 0.12), (x1 + 0.005, y0 + 0.11 + k * 0.12), 0.012, 0.100, ("shop", 0.72 / 8, 6.14 / 8))
        upright(p, (x - 0.045, y0 - 0.005), (x + 0.045, y0 - 0.005), 0.0, 0.075, cell("doors", 4, 8))
    lathe(p, x, y, [(0.046, 0.258), (0.024, 0.285), (0, 0.345)] if L < 2 else [(0.044, 0.258), (0, 0.335)], 8 if L == 0 else 4, "tile", 0.15, turn=math.pi / 4)
    if L == 0:
        crate(p, x - 0.06, y0 - 0.035, x + 0.06, y0, -0.03, 0.008, "concrete", "concrete", "b")
        for s in (-1, 1):
            rod(p, (x + 0.052 * s, y0 - 0.028, 0.0), (x + 0.052 * s, y0 - 0.028, 0.084), 0.012, "concrete")
        skinned(p, [(x - 0.062, y0 - 0.036, 0.084), (x + 0.062, y0 - 0.036, 0.084), (x + 0.062, y0, 0.100), (x - 0.062, y0, 0.100)], "tile")


def elevator(p):
    """Small grain elevator beside the lane."""
    L = p.level
    p.box(0.60, 0.10, 0.76, 0.26, -0.03, 0.300, "boards", storeys=3 if L == 0 else 2)
    roof(p, 0.60, 0.10, 0.76, 0.26, 0.300, 0.345, "roof", "boards")
    crate(p, 0.645, 0.145, 0.715, 0.215, 0.315, 0.405, "boards")
    roof(p, 0.645, 0.145, 0.715, 0.215, 0.405, 0.430, "roof", "boards")
    if L == 2:
        return lathe(p, 0.825, 0.18, [(0.060, DEEP), (0.060, 0.205), (0, 0.245)], 5, "silo", 1)
    steel_silo(p, 0.825, 0.18, 0.060, 0.205, L == 0)
    crate(p, 0.50, 0.12, 0.60, 0.24, -0.03, 0.080, "sheet", skip="rl")  # tipping shed
    skinned(p, [(0.49, 0.11, 0.080), (0.60, 0.11, 0.110), (0.60, 0.25, 0.110), (0.49, 0.25, 0.080)], "roof")
    upright(p, (0.503, 0.24), (0.503, 0.12), -0.03, 0.080, cell("doors", 7, 8))
    if L == 0:
        pipe(p, ((0.715, 0.18, 0.360), (0.785, 0.18, 0.335), (0.825, 0.18, 0.245)), 0.010, 4, "steel")


def fuel(p):
    """Two pumps under a canopy, the kiosk behind them."""
    crate(p, 0.56, -0.29, 0.74, -0.22, -0.03, 0.012, "concrete", "concrete")
    for x in (0.61, 0.69):
        crate(p, x - 0.009, -0.263, x + 0.009, -0.247, 0.012, 0.050, coat(0 if x < 0.65 else 4), coat(7))
    crate(p, 0.545, -0.31, 0.755, -0.20, 0.098, 0.110, coat(7), "concrete", under="concrete" if p.level == 0 else None)
    for x in (0.575, 0.725):
        crate(p, x - 0.005, -0.260, x + 0.005, -0.250, 0.0, 0.098, "steel")
    p.box(0.58, -0.13, 0.80, -0.03, -0.03, 0.075, "render", top="concrete")
    for k, i in ((0.60, 5), (0.69, 0)):
        upright(p, (k, -0.135), (k + 0.085, -0.135), 0.0, 0.062, cell("shop", i, 8))


def shelter(p):
    """Bus stop, its back to the square."""
    L, x0, x1, y0, y1 = p.level, -0.30, -0.14, -0.345, -0.305
    crate(p, x0 - 0.008, y0 - 0.012, x1 + 0.008, y1 + 0.004, 0.066, 0.073, coat(14), coat(14), under="wood" if L == 0 else None)
    upright(p, (x0, y1), (x1, y1), -0.01, 0.066, "wood")
    upright(p, (x1, y1 + 0.001), (x0, y1 + 0.001), -0.01, 0.066, "wood")
    if L == 0:
        for x in (x0, x1):
            rod(p, (x, y0, -0.03), (x, y0, 0.067), 0.007, "steel")


def street_life(p):
    """Filling station, the bus at its stop, vehicles, poles."""
    L = p.level
    if L == 2:
        return
    with grown(p, (0.68, -0.20), (0.69, -0.215)):
        fuel(p)
    with grown(p, (-0.22, -0.325), (-0.28, -0.320)):
        shelter(p)
    for piece, x, y, more in ((bus, -0.20, -0.432, (90,)), (car, -0.54, -0.14, (10, 9)), (car, 0.66, -0.55, (90, 2)), (lorry, 0.35, 0.44, (0, 6)),
                              (car, -0.54, -0.25, (5, 4)), (tractor, 0.15, 0.10, (0, 1)))[:4 if L else 6]:
        with grown(p, (x, y), f=1.2):
            piece(p, x, y, *more, **({"load": "ripe"} if piece is lorry else {}))
            if piece is tractor:
                trailer(p, x, y + 0.115, 0, "ripe")
    if L == 0:
        for x in (-0.80, -0.30, 0.20, 0.70):  # telegraph poles
            rod(p, (x, -0.66, -0.03), (x, -0.66, 0.230), 0.010, "wood")
            crate(p, x - 0.004, -0.695, x + 0.004, -0.625, 0.205, 0.214, "wood", "wood", under="wood")
        for x in (-0.58, 0.20, 0.88):  # lamps
            rod(p, (x, -0.35, -0.03), (x, -0.35, 0.180), 0.008, "steel")
            crate(p, x - 0.008, -0.390, x + 0.008, -0.343, 0.180, 0.186, "steel", "steel", under=("doors", 0.01, 0.31, (0.03, 0.08)))


def houses(p):
    """Dwellings behind the square and across the road."""
    L = p.level
    for (x, y), (wide, deep), wall, skin, more in (
            ((-0.75, 0.535), (0.22, 0.14), "render", "tile", dict(high=0.068)), ((-0.415, 0.705), (0.18, 0.13), "brick", "tile", dict(storeys=2)),
            ((-0.09, 0.540), (0.14, 0.20), "render", "roof", dict(turn=True, high=0.068, doors="r")), ((0.71, 0.650), (0.22, 0.14), "brick", "roof", dict(high=0.068)),
            ((-0.74, -0.825), (0.20, 0.13), "brick", "tile", dict(high=0.068, doors="b")), ((-0.29, -0.825), (0.22, 0.13), "render", "tile", dict(storeys=2, doors="b")),
            ((0.29, -0.825), (0.24, 0.13), "render", "roof", dict(high=0.068, doors="b"))):
        with grown(p, (0, 0), (x, y)):
            house(p, -wide / 2, -deep / 2, wide / 2, deep / 2, wall, skin, **more)
            if L == 0 and x == -0.75:
                house(p, wide / 2, -0.030, wide / 2 + 0.06, 0.055, wall, skin, high=0.045, doors="", chimney=False, foot=False)
    if L == 0:
        fence(p, [(-0.90, 0.38), (-0.30, 0.38)], 0.032)
        fence(p, [(-0.90, -0.70), (-0.05, -0.70)], 0.032)
    trees(p, ((-0.57, 0.29), (0.13, 0.78), (0.03, -0.80), (0.70, -0.80), (0.87, 0.47), (-0.10, 0.85), (-0.84, 0.29), (0.14, 0.38),
              (-0.52, -0.80), (0.53, -0.82), (0.88, -0.05), (0.53, 0.86))[:12 if L == 0 else 7], 0.070)


def build(sheet, level):
    """Market village in the middle of the farms."""
    p = Part(sheet, level)
    streets(p)
    for piece, old, new in ((store, (-0.28, 0.0), (-0.235, 0.0)), (market, (0.035, -0.195), (0.115, -0.225)), (hall, (-0.75, -0.10), (-0.75, -0.075)),
                            (elevator, (0.68, 0.18), (0.68, 0.22))):
        with grown(p, old, new):
            piece(p)
    street_life(p)
    houses(p)
    return p.done()
