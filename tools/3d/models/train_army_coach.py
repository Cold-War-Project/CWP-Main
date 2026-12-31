"""The model train_army_coach, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.car_saloon import turned
from models.train_coach import Side, hood
from models.train_diesel import bogie, grab_iron, steps
from models.truck_lorry import skin

REACH, END = 0.699, 0.668
HALF, FOOT, SILL, EAVE, TOP = 0.180, 0.112, 0.145, 0.415, 0.492
CROWN = ((HALF, EAVE), (0.170, 0.442), (0.138, 0.468), (0.082, 0.485), (0, TOP))
SHARE = 0.6  # of the strip army
PANES = [(0.11 + 0.088 * k, 0.166 + 0.088 * k) for k in range(9)]
DOORS = ((0.028, 0.075), (0.925, 0.972))


class Wall(Side):
    """The painted side of the troop coach, which fills only a part of its strip."""

    def patch(self, corners, strip=None, out=0.0, places=None):
        if not strip:
            places = [(s * SHARE, t) for s, t in places or corners]
        super().patch(corners, strip, out, places)


def roof_at(x):
    return float(np.interp(abs(x), [q[0] for q in CROWN[::-1]], [q[1] for q in CROWN[::-1]]))


def shell(p, level):
    uv = p.sheet.uv
    wall = Wall(p, "army", HALF, END, lambda t: EAVE - (EAVE - SILL) * t / 0.86)
    both(p, [(0.172, -END, FOOT), (0.172, END, FOOT), (HALF, END, SILL), (HALF, -END, SILL)], [uv("army", s * SHARE, t) for s, t in ((0, 1), (1, 1), (1, 0.86), (0, 0.86))])
    if level == 2:
        wall.rect(0, 1, 0, 0.86)
    else:
        a, b = DOORS[0][1] + 0.01, DOORS[1][0] - 0.01
        wall.rect(0, a, 0, 0.86)
        wall.rect(b, 1, 0, 0.86)
        holes = [(s + 0.002, t - 0.002) for s, t in PANES]
        wall.openings(a, b, 0, 0.86, 0.19, 0.46, holes)
        for s, t in holes:
            wall.recess(s, t, 0.19, 0.46, 0.008, "olive")
    crown = CROWN if level < 2 else (CROWN[0], CROWN[2], CROWN[4])
    skin(p, [((y + END) / 2 / END * 0.75, [(x, y, z) for x, z in crown]) for y in (-END, END)], [("olive", 0.9, 0.7), ("olive", 0.7, 0.5), ("olive", 0.5, 0.3), ("olive", 0.3, 0.1)][:len(crown) - 1])
    ring = [(0.172, FOOT), (HALF, SILL), *crown]
    back = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
    for turn in (0, 180):
        p.at(turn=turn)
        p.face([(x, END, z) for x, z in back], [uv("ends", (9.5 - x / HALF * 0.48) / 16, 0.03 + 0.94 * (TOP - z) / (TOP - FOOT)) for x, z in back])
    p.at()
    return wall


def fittings(p, level, wall):
    """Ventilators, stove pipe, boxes under the floor, ends and steps."""
    for k in range(4) if level < 2 else ():
        hood(p, 0, -0.48 + 0.32 * k, 0.026, 0.044, TOP - 0.010, TOP + 0.020, 0.014, ("equip", "dark", "equip"))
    ends(p, level, REACH, "dark")
    if level == 2:
        p.box(-0.140, -0.18, 0.140, 0.18, 0.048, FOOT + 0.003, "dark")
        return
    for way in (-1, 1):
        a, b = sorted((way * 0.160, way * 0.070))
        p.box(a, -0.190, b, -0.020, 0.050, FOOT + 0.003, "equip")
        p.box(a, 0.040, b, 0.190, 0.056, FOOT + 0.003, "olive")
    if level:
        for turn in (0, 180):
            p.at(turn=turn)
            p.box(-0.060, END - 0.002, 0.060, REACH - 0.008, FOOT + 0.006, 0.420, "black", open_sides="f")
        p.at()
        return
    revolve(p, 0.105, 0.30, ((0.010, 0.460), (0.010, 0.520), (0.017, 0.522), (0.004, 0.534)), 6, "dark")
    for turn in (0, 180):
        p.at(turn=turn)
        for x in (-0.062, 0.062):  # frame of the gangway with its canvas
            p.box(x - 0.010, END - 0.002, x + 0.010, REACH - 0.008, FOOT + 0.006, 0.400, "black", open_sides="f")
        p.box(-0.072, END - 0.002, 0.072, REACH - 0.008, 0.400, 0.418, "black", open_sides="f")
        p.box(-0.055, END - 0.002, 0.055, REACH - 0.006, FOOT + 0.004, FOOT + 0.014, "dark", "louvres", open_sides="f")
        for way in (-1, 1):
            turned(p, (way * 0.150, END, 0.200), 1, 1, ((0.0135, -0.002, "chrome"), (0.0115, 0.008, None)), 7, 6)
            grab_iron(p, (way * 0.110, END, 0.200), (way * 0.110, END, 0.350), (0, 0.010, 0))
    p.at()
    for a, b in DOORS:
        steps(p, wall.y(a), wall.y(b), 0.184, FOOT + 0.01, (0.090, 0.056))
        for s in (a - 0.008, b + 0.008):
            for way in (-1, 1):
                grab_iron(p, (way * HALF, wall.y(s), wall.z(0.78)), (way * HALF, wall.y(s), wall.z(0.34)), (way * 0.010, 0, 0))
    y0, y1 = -END + 0.004, END - 0.004  # gutter, and straps over the roof
    both(p, [(HALF, y0, EAVE - 0.006), (HALF, y1, EAVE - 0.006), (HALF + 0.007, y1, EAVE), (HALF + 0.007, y0, EAVE)], [p.sheet.uv("dark", s, t) for s, t in ((0, 0.9), (1, 0.9), (1, 0.5), (0, 0.5))])
    both(p, [(HALF + 0.007, y0, EAVE), (HALF + 0.007, y1, EAVE), (HALF - 0.002, y1, EAVE + 0.007), (HALF - 0.002, y0, EAVE + 0.007)], [p.sheet.uv("dark", s, t) for s, t in ((0, 0.3), (1, 0.3), (1, 0.05), (0, 0.05))])
    for y in (-0.62, -0.32, 0, 0.32, 0.62):
        path = [(HALF + 0.001, EAVE + 0.004), (0.172, 0.445), (0.139, 0.472), (0.083, 0.489), (0, TOP + 0.004)]
        for (a, b), (c, d) in zip(path, path[1:]):
            both(p, [(a, y - 0.007, b), (a, y + 0.007, b), (c, y + 0.007, d), (c, y - 0.007, d)], [p.sheet.uv("armour", s, t) for s, t in ((0.1, 0.1), (0.11, 0.1), (0.11, 0.02), (0.1, 0.02))])


def build(sheet, level):
    """Olive troop coach with nine windows a side."""
    p = docks.Part(sheet)
    fittings(p, level, shell(p, level))
    for y in (-0.430, 0.430):
        bogie(p, level, y, (-0.108, 0.108), 0.052, 0.156, 0.108, sides=(9, 8, 5)[level])
    return p
