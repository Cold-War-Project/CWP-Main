"""The model farm_collective, built by tools/3d/rural.py, which also paints its texture."""
from rural import *

SHEDS = (-0.56, -0.26, 0.04, 0.34)
BOX = (0.0, 0.0, 0.95, 0.150)
TOWER = (0.40, 0.46, 0.52, 0.58)


def fields(p):
    """Large blocks without hedges."""
    L = p.level
    field(p, -1.5, 0.75, 1.25, 1.5, "ripe", 0.022, seed=1)
    field(p, -1.5, -1.5, -0.25, -0.75, "green", 0.010, seed=2, edge=L == 0)
    field(p, 0.25, -1.5, 1.5, -0.75, "plough", 0.002, seed=3, edge=L == 0)
    field(p, 0.25, -0.375, 1.25, 0.125, "earth", 0.001, seed=4, edge=L == 0)  # machine park
    if L < 2:
        field(p, -0.125, -1.5, 0.125, 0.75, "tarmac", 0.001, True, edge="frl" if L == 0 else False, road=True)


def sheds(p):
    """Four long low sheds for cattle, all alike."""
    for i, y in enumerate(SHEDS):
        with grown(p, new=(-1.33, y)):
            cattle_shed(p, i)


def cattle_shed(p, i):
    x0, y0 = 0.0, 0.0
    if p.level == 2:
        crate(p, *BOX, -0.03, 0.066, "render")
        return roof(p, *BOX, 0.066, 0.118, "pale", "render")
    shed(p, *BOX, 0.066, 0.118, "render", "pale", vent=True, gates=(("r", 0.5, 1), ("l", 0.5, 0)), wide=0.070, high=0.062)
    if p.level == 0:
        for x in (0.24, 0.70):
            crate(p, x - 0.012, y0 + 0.030, x + 0.012, y0 + 0.052, 0.080, 0.128, ("sheet", 0.03, 0.02, (0.1, 0.8)), "steel")
        lathe(p, x0 - 0.045, y0 + 0.040, [(0.022, 0.03), (0.026, 0.05), (0.026, 0.105), (0, 0.122)], 7, "silo", 0.4, i * 0.2)  # feed bin
        for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod(p, (x0 - 0.045 + s * 0.017, y0 + 0.040 + t * 0.017, -0.03), (x0 - 0.045 + s * 0.017, y0 + 0.040 + t * 0.017, 0.055), 0.006, "steel")


def elevator(p):
    """Grain dryer, elevator tower and its row of bins."""
    L, (x0, y0, x1, y1) = p.level, TOWER
    crate(p, x0, y0, x1, y1, DEEP, 0.40, ("staves", 0.35, 0.1))
    p.box(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, 0.40, 0.475, "office", top="pale", below=L == 0)
    bins = [(0.64 + 0.150 * k, 0.52) for k in range(4)]
    for k, (x, y) in enumerate(bins):
        if L == 2:
            lathe(p, x, y, [(0.072, DEEP), (0.072, 0.230), (0, 0.275)], 4, "silo", 1, k * 0.2)
        else:
            steel_silo(p, x, y, 0.072, 0.230, k == 3)
    # Gallery over the bins.
    end = bins[-1][0]
    crate(p, x1, 0.505, end + 0.02, 0.535, 0.282, 0.312, ("sheet", 1.0, 0.1), "pale", skip="l", under="steel" if L == 0 else None)
    if L == 2:
        return
    # Dryer with its burner and ducts, a shed for lorries to tip in.
    crate(p, 0.24, 0.47, 0.37, 0.57, DEEP, 0.170, "sheet", "steel")
    pipe(p, ((0.305, 0.52, 0.165), (0.305, 0.52, 0.250), (0.405, 0.52, 0.315)), 0.016, 6 if L == 0 else 4, "silo", (0.1, 0.5))
    for x in (0.27, 0.34)[:2 - L]:
        lathe(p, x, 0.50, [(0.011, 0.165), (0.011, 0.215), (0.016, 0.215), (0, 0.228)], 6, "silo", 0.1)
    roof(p, 0.38, 0.33, 0.54, 0.45, 0.095, 0.130, "roof", "sheet", True)
    for x in (0.385, 0.535):
        crate(p, x - 0.004, 0.335, x + 0.004, 0.445, -0.03, 0.095, ("sheet", 0.08, 0.01))
    if L == 0:
        lorry(p, 0.46, 0.355, 0, 6, load="ripe")
        ladder(p, (x0 + 0.02, y0 - 0.016, 0.0), (x0 + 0.02, y0 - 0.016, 0.40), -90, 0.018, 0.09)
        for x, _ in bins[1::2]:
            rod(p, (x + 0.075, 0.505, 0.0), (x + 0.075, 0.505, 0.285), 0.010, "steel")


def park(p):
    """Tractors in line, combines, a workshop."""
    L = p.level
    for k in range(5):
        tractor(p, 0.71 + 0.080 * k, -0.13, 0, (0, 0, 2, 0, 1, 0)[k])
    if L < 2:
        combine(p, 0.52, 0.0, 0)
    if L == 0:
        trailer(p, 0.40, 0.015, 0, "stubble")
    open_shed(p, 0.30, 0.11, 0.86, 0.23, 0.090, 0.070, 4 if L == 0 else 3, "pale")


def office_block(p):
    L, (x0, y0, x1, y1) = p.level, (0.30, -0.56, 0.62, -0.43)
    p.box(x0, y0, x1, y1, -0.03, 0.205, "office", top="concrete" if L else None, storeys=3 if L < 2 else 2)
    if L:
        return
    p.flat(x0, y0, x1, y1, 0.205, "concrete", 0.006, 0.014, "concrete")
    crate(p, 0.42, y0 - 0.028, 0.50, y0, 0.056, 0.064, "concrete", "concrete", "b", under="concrete")
    upright(p, (0.425, y0 - 0.005), (0.495, y0 - 0.005), 0.0, 0.054, cell("doors", 4, 8))
    crate(p, 0.34, -0.51, 0.40, -0.47, 0.219, 0.245, "concrete", "steel")
    car(p, 0.70, -0.53, 5, 10)


def water_tower(p):
    x, y = 0.98, -0.50
    if p.level == 2:
        lathe(p, x, y, [(0.026, DEEP), (0.026, 0.28)], 3, "staves", 0.2)
        return lathe(p, x, y, [(0.070, 0.31), (0.070, 0.37), (0, 0.40)], 5, "concrete", 0.4)
    lathe(p, x, y, [(0.030, DEEP), (0.024, 0.280)], (9, 6)[p.level], "staves", 0.4)
    lathe(p, x, y, [(0.024, 0.265), (0.074, 0.310), (0.074, 0.375), (0, 0.400)], (10, 7)[p.level], "concrete", 0.6)


def build(sheet, level):
    """Large collective or industrial farm: cattle sheds in rows, elevator, machine park, office."""
    p = Part(sheet, level)
    fields(p)
    sheds(p)
    for piece, old, new in ((elevator, (0.24, 0.62), (0.21, 0.62)), (park, (0.58, 0.0), (0.64, -0.12)), (office_block, (0.46, -0.495), (0.47, -0.535)),
                            (water_tower, (0.98, -0.50), (1.10, -0.55))):
        with grown(p, old, new):
            piece(p)
    windbreak(p, (-1.30, 0.67), (-0.30, 0.67), 5 if level == 0 else 4, 0.066)
    trees(p, ((0.20, -0.66), (0.19, -0.46), (1.32, -0.50), (0.90, -0.64))[:3 if level == 0 else 2], 0.068)
    return p.done()
