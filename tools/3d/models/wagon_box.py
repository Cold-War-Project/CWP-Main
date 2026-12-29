"""The model wagon_box, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie, grab_iron
from models.truck_lorry import skin

REACH, END = 0.799, 0.762
HALF, LOW, EAVE = 0.182, 0.112, 0.420
ROOF = ((HALF, EAVE), (0.170, 0.446), (0.110, 0.472), (0, 0.482))


def build(sheet, level):
    """Box wagon whose four walls slide apart."""
    p, uv = docks.Part(sheet), sheet.uv
    whole = ("box", 0, 0, 1, 1)
    side(p, [(HALF, -END, LOW), (HALF, END, LOW), (HALF, END, EAVE), (HALF, -END, EAVE)], whole, -END, END, LOW, EAVE)
    crown = ROOF if level < 2 else (ROOF[0], ROOF[2], ROOF[3])
    strips = [("roof", 0.40, 0.2), ("roof", 0.2, 0), ("roof", 1, 0.78)][:3 if level < 2 else 2]
    skin(p, [((y + END) / 2 / END, [(x, y, z) for x, z in crown]) for y in (-END, END)], strips)
    ring = [(HALF, LOW), *crown]
    outline = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
    for turn in (0, 180):
        p.at(turn=turn)
        p.face([(x, END, z) for x, z in outline], [uv("ends", (10.5 - x / HALF * 0.48) / 16, 0.03 + 0.94 * (0.482 - z) / 0.370) for x, z in outline])
        if level < 2:
            for x in (-0.176, -0.060, 0.060, 0.176):  # posts, steps and rails of the end wall
                p.box(x - 0.008, END - 0.002, x + 0.008, END + 0.010, LOW, 0.440, "oxide", open_sides="f")
            p.box(-0.176, END - 0.002, 0.176, END + 0.012, 0.268, 0.282, "oxide", open_sides="f")
            for z in (0.200, 0.340) if level == 0 else ():
                grab_iron(p, (0.150, END, z), (0.090, END, z), (0, 0.014, 0))
            p.box(-0.146, END - 0.004, 0.146, END + 0.016, 0.116, 0.126, "dark", "louvres", open_sides="f")
    p.at()
    ends(p, level, REACH, "oxide")
    p.box(-0.070, -0.72, 0.070, 0.72, 0.070, LOW + 0.004, "dark")
    if level < 2:
        for k in range(5):  # frames between the walls
            y = -END + 0.018 + (2 * END - 0.036) * k / 4
            for way in (-1, 1):
                a, b = sorted((way * HALF, way * (HALF + 0.008)))
                p.box(a, y - 0.009, b, y + 0.009, LOW - 0.004, EAVE, "oxide" if k in (0, 4) else "equip", open_sides="l" if way > 0 else "r")
        belly = [(-0.32, 0.066), (0.32, 0.066), (0.41, LOW + 0.002), (-0.41, LOW + 0.002)]
        both(p, [(HALF - 0.010, y, z) for y, z in belly], [uv("oxide", y, 0.9 - 0.8 * (z - 0.066) / 0.048) for y, z in belly])
    if level < 2:
        for way in (-1, 1):
            x0, x1 = sorted((way * HALF, way * (HALF + 0.014)))
            p.box(x0, -END + 0.01, x1, END - 0.01, LOW + 0.018, LOW + 0.026, "chrome", open_sides="l" if way > 0 else "r")  # rails the walls slide on
            p.box(x0, -END + 0.01, x1, END - 0.01, EAVE - 0.006, EAVE + 0.004, "equip", open_sides="l" if way > 0 else "r")
            for k in range(4):  # locking bars with a short handle at the foot
                y = -END + 2 * END * (0.012 + (k + 0.5) * 0.244)
                rod(p, (way * (HALF + 0.008), y, LOW + 0.030), (way * (HALF + 0.008), y, LOW + 0.150), 0.008, "dark")
                rod(p, (way * (HALF + 0.010), y, LOW + 0.049), (way * (HALF + 0.010), y + 0.030, LOW + 0.049), 0.010, "dark")
            if level:
                continue
            rod(p, (way * 0.130, -0.24, 0.080), (way * 0.130, -0.04, 0.080), 0.040, "tank")
        for k in range(9) if level == 0 else (1, 3, 5, 7):  # straps over the roof
            y = -0.68 + 0.17 * k
            path = [(HALF + 0.001, EAVE + 0.004), (0.172, 0.449), (0.111, 0.476), (0, 0.486)]
            for (a, b), (c, d) in zip(path, path[1:]):
                both(p, [(a, y - 0.006, b), (a, y + 0.006, b), (c, y + 0.006, d), (c, y - 0.006, d)], [uv("equip", s, t) for s, t in ((0, 0.1), (0.01, 0.1), (0.01, 0.05), (0, 0.05))])
    for y in (-0.545, 0.545):
        bogie(p, level, y, (-0.095, 0.095), 0.050, 0.160, 0.108, sides=(9, 7, 5)[level])
    return p
