"""The model farm_grain_01, built by tools/3d/rural.py, which also paints its texture."""
from rural import *

BARN = (-0.40, 0.12, 0.10, 0.36)
SILOS = [(0.32, 0.30), (0.50, 0.30), (0.41, 0.13)]


def fields(p):
    """Crops around the yard. Their outline is uneven, so that a hundred farms do not read as a hundred squares."""
    L = p.level
    field(p, -1.5, 0.75, 0.0, 1.5, "ripe", 0.022, seed=1, edge="fbl")
    field(p, 0.0, 1.0, 0.5, 1.5, "ripe", 0.022, seed=1, edge="frb")
    field(p, 0.0, 0.75, 1.25, 1.0, "stubble", seed=2, edge=L == 0)
    field(p, 0.5, 1.0, 1.25, 1.25, "stubble", seed=3, edge=L == 0)
    field(p, 1.0, -0.75, 1.5, 0.5, "plough", 0.004, True, seed=1, edge=L == 0)
    field(p, -1.5, -0.5, -1.0, 0.5, "green", 0.010, True, seed=2, edge=L == 0)
    field(p, -1.25, -1.5, 0.0, -1.0, "stubble", seed=4, edge=L == 0)
    field(p, -1.0, -1.0, 0.0, -0.75, "green", 0.010, seed=5, edge=L == 0)
    field(p, 0.25, -1.5, 1.0, -1.0, "ripe", 0.022, seed=6)
    field(p, 0.25, -1.0, 0.75, -0.75, "ripe", 0.022, seed=7, edge="rbl")
    # The yard and its lane.
    field(p, -0.95, -0.625, 0.875, 0.625, "earth", 0.001, seed=1, edge=L == 0)
    if L == 2:
        return
    field(p, 0.04, -1.5, 0.25, -0.625, "earth", 0.001, True, seed=2, edge="fl" if L == 0 else False)
    for x, y, turn in ((0.12, 0.84, 20), (0.35, 0.92, 70), (0.62, 0.83, 10), (0.88, 0.93, 95), (1.12, 0.82, 40), (-1.10, -1.38, 30), (-0.82, -1.14, 80),
                       (-0.52, -1.36, 10), (0.70, 1.12, 60), (-0.20, -1.12, 50))[:None if L == 0 else 5]:
        bale(p, x, y, turn)


def farmhouse(p):
    house(p, -0.62, -0.40, -0.40, -0.27, "brick", "tile", 2, rise=0.55, doors="f")
    if p.level < 2:
        house(p, -0.62, -0.27, -0.51, -0.17, "brick", "tile", 1, True, doors="", chimney=False, foot=False)
        trees(p, ((-0.70, -0.24), (-0.32, -0.45), (-0.71, -0.44))[:3 - 2 * p.level], 0.055)
    if p.level == 0:
        field(p, -0.74, -0.49, -0.34, -0.405, "pasture", 0.007, edge=False)
        fence(p, [(-0.75, -0.50), (-0.30, -0.50), (-0.30, -0.42)], 0.024)
        car(p, -0.34, -0.33, 10, 4)


def barn(p):
    """Timber barn with a lean-to, and a steel shed for the machines."""
    x0, y0, x1, y1 = BARN
    shed(p, x0, y0, x1, y1, 0.130, 0.245, "boards", "roof", gates=(("f", 0.32, 0), ("l", 0.5, 6), ("f", 0.75, 0)), wide=0.11, high=0.105)
    if p.level < 2:
        skinned(p, [(x1, y1 + 0.09, 0.070), (x0, y1 + 0.09, 0.070), (x0, y1, 0.120), (x1, y1, 0.120)], "roof")
        crate(p, x0 + 0.01, y1, x1 - 0.01, y1 + 0.08, -0.03, 0.072, "boards", skip="f")
        for x, way in ((x0 + 0.01, 1), (x1 - 0.01, -1)):  # closes the ends under the sloping roof
            p.face([(x, y1, 0.071), (x, y1, 0.120), (x, y1 + 0.085, 0.071)][::way], [p.sheet.uv("boards", u, t) for u, t in ((0.0, 0.9), (0.0, 0.3), (0.1, 0.9))][::way])
    if p.level == 0:
        for x in (-0.28, -0.02):
            crate(p, x - 0.02, 0.22, x + 0.02, 0.26, 0.225, 0.262, cell("doors", 5, 8), "steel")
        pile(p, -0.46, 0.13, -0.41, 0.24, 0.05, 11)
    open_shed(p, 0.10, -0.40, 0.56, -0.24, 0.100, 0.075, 4)
    if p.level < 2:
        trailer(p, 0.395, -0.32, 0)
    if p.level == 0:
        tractor(p, 0.16, -0.36, 0, 1)


def store(p):
    """Three steel bins round a grain leg."""
    for i, (x, y) in enumerate(SILOS):
        steel_silo(p, x, y, 0.078, (0.215, 0.215, 0.180)[i])
    grain_leg(p, 0.41, 0.255, 0.40, [(x, y, h + 0.045) for (x, y), h in zip(SILOS, (0.215, 0.215, 0.180))])
    if p.level < 2:
        crate(p, 0.565, 0.02, 0.665, 0.13, DEEP, 0.075, "sheet", "roof")
        lorry(p, 0.27, 0.02, 80, 6, load="ripe")


def work(p):
    """The harvest: the combine at the edge of the standing corn, a tractor carting, another on the plough."""
    with grown(p, (0.10, 0.90), f=1.2):
        combine(p, 0.035, 0.90, 90)
    with grown(p, (0.28, 1.075), f=1.2):
        tractor(p, 0.28, 1.075, 90, 0)
        trailer(p, 0.395, 1.075, 90, "ripe")
    with grown(p, (1.20, -0.15), f=1.2):
        tractor(p, 1.20, -0.15, 0, 2)
        if p.level == 0:
            crate(p, 1.165, -0.095, 1.235, -0.075, 0.0, 0.014, "steel", "steel")


def build(sheet, level):
    """Mixed grain farm of the temperate countries at harvest time."""
    p = Part(sheet, level)
    fields(p)
    with grown(p, new=(-0.03, 0.0)):
        for piece in (farmhouse, barn, store):
            piece(p)
    work(p)
    windbreak(p, (-0.95, 0.69), (0.20, 0.69), 7 if level == 0 else 6, 0.080)
    windbreak(p, (0.94, -0.62), (0.94, 0.48), 5 if level == 0 else 4, 0.074)
    return p.done()
