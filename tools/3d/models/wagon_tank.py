"""The model wagon_tank, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie, grab_iron

REACH = 0.799
AXIS, RADIUS, END = 0.302, 0.142, 0.700  # barrel: height of its axis, radius, where the dished ends begin


def tank(p, level):
    sides = (18, 10, 7)[level]
    barrel(p, [(-END, RADIUS, AXIS), (END, RADIUS, AXIS)] if level else [(y, RADIUS, AXIS) for y in (-END, 0, END)], ("tanker", 0, 0, 1, 1), sides)
    dish = ((RADIUS, 0), (RADIUS * 0.90, 0.026), (RADIUS * 0.60, 0.044)) if level == 0 else ((RADIUS, 0), (RADIUS * 0.72, 0.036)) if level == 1 else ((RADIUS, 0),)
    for way in (-1, 1):
        roundel(p, (0, way * END, AXIS), 1, way, dish, 3, sides, start=math.pi)
    top = AXIS + RADIUS
    revolve(p, 0, 0, ((0.052, top - 0.012), (0.052, top + 0.022), (0.042, top + 0.030)) if level < 2 else ((0.05, top - 0.012), (0.05, top + 0.026)), (12, 8, 5)[level], "tank", "equip")
    if level == 2:
        return
    p.box(-0.040, -0.50, 0.040, -0.060, top - 0.006, top + 0.008, "dark", "louvres")  # walkway
    p.box(-0.040, 0.060, 0.040, 0.50, top - 0.006, top + 0.008, "dark", "louvres")
    if level:
        for way in (-1, 1):  # ladder and rail
            x = way * (RADIUS + 0.030)
            for y in (-0.030, 0.030):
                rod(p, (x, y, 0.130), (x, y, AXIS + 0.02), 0.010, "chrome")
                rod(p, (x, y, AXIS + 0.02), (way * 0.074, y, top), 0.010, "chrome")
            for k in range(3):
                rod(p, (x, -0.030, 0.170 + 0.050 * k), (x, 0.030, 0.170 + 0.050 * k), 0.010, "chrome")
            rod(p, (way * 0.072, -0.16, top + 0.044), (way * 0.072, 0.16, top + 0.044), 0.008, "chrome")
            for y in (-0.16, 0.16):
                rod(p, (way * 0.072, y, top - 0.018), (way * 0.072, y, top + 0.044), 0.008, "chrome")
        return
    for y in (-0.46, 0.46):
        revolve(p, 0.070, y, ((0.014, top - 0.024), (0.014, top + 0.012)), 7, "chrome")
    for way in (-1, 1):
        rod(p, (way * 0.014, -0.030, top + 0.034), (way * 0.014, 0.030, top + 0.034), 0.008, "chrome")
        railing(p, [(way * 0.072, y, top - 0.018) for y in (-0.16, 0, 0.16)], 0.062)
        for y in (-0.49, -0.24, 0.24, 0.49):  # brackets of the walkway
            rod(p, (way * 0.040, y, top + 0.004), (way * 0.078, y, top - 0.022), 0.007, "dark")
        for (a, b) in ((0.146, 0.262), (0.128, 0.366)):  # pipe along the barrel
            rod(p, (way * a, -0.64, b), (way * a, 0.64, b), 0.008, "buffer")
        x, foot = way * (RADIUS + 0.034), 0.128  # ladder up to the hatch
        for y in (-0.028, 0.028):
            rod(p, (x, y, foot), (x, y, AXIS + 0.02), 0.008, "chrome")
            rod(p, (x, y, AXIS + 0.02), (way * 0.074, y, top - 0.006), 0.008, "chrome")
        for k in range(6):
            z = foot + 0.024 + k * 0.030
            rod(p, (x, -0.028, z), (x, 0.028, z), 0.007, "chrome")
        for k in range(3):
            f = (k + 0.6) / 3
            q = (x + (way * 0.074 - x) * f, AXIS + 0.02 + (top - 0.026 - AXIS) * f)
            rod(p, (q[0], -0.028, q[1]), (q[0], 0.028, q[1]), 0.007, "chrome")


def frame(p, level):
    """Sills, saddles under the barrel, end platforms, outlet valve."""
    end = REACH - 0.030
    p.box(-0.070, -end + 0.02, 0.070, end - 0.02, 0.084, 0.146, "dark")
    for way in (-1, 1):
        a, b = sorted((way * 0.176, way * 0.154))
        p.box(a, -end + 0.004, b, end - 0.004, 0.108, 0.136, "oxide")
    ends(p, level, REACH, "oxide")
    for y in (-0.545, 0.545):
        p.box(-0.150, y - 0.030, 0.150, y + 0.030, 0.110, 0.225, "oxide")
    if level == 2:
        return
    for turn in (0, 180):
        p.at(turn=turn)
        p.box(-0.180, end - 0.070, 0.180, end, 0.124, 0.140, "oxide", "louvres")
        if level == 0:
            path = [(-0.168, end - 0.008, 0.140), (-0.060, end - 0.008, 0.140), (0.060, end - 0.008, 0.140), (0.168, end - 0.008, 0.140)]
            railing(p, path[:2], 0.110)
            railing(p, path[2:], 0.110)
            for x in (-0.110, 0.110):
                rod(p, (x, 0.640, 0.140), (x * 0.9, 0.560, 0.235), 0.016, "oxide")
    p.at()
    for y in (-0.24, 0, 0.24):  # cross-bearers
        p.box(-0.156, y - 0.012, 0.156, y + 0.012, 0.112, 0.172 if y else 0.150, "dark")
    if level == 0:
        for way in (-1, 1):
            rod(p, (0, 0.10, 0.128), (way * 0.178, 0.10, 0.076), 0.024, "tank")
            roundel(p, (way * 0.178, 0.10, 0.076), 0, way, ((0.022, 0.006),), 7, 8, (0.02, "buffer"))
            rod(p, (way * 0.130, -0.22, 0.086), (way * 0.130, -0.06, 0.086), 0.044, "tank")
            for y in (-0.36, 0.36):  # straps that hold the barrel
                grab_iron(p, (way * 0.150, y, 0.138), (way * 0.139, y, 0.268), (way * 0.010, 0, 0), 0.012, "dark")


def build(sheet, level):
    """Oil tank wagon with a walkway on top."""
    p = docks.Part(sheet)
    tank(p, level)
    frame(p, level)
    for y in (-0.545, 0.545):
        bogie(p, level, y, (-0.095, 0.095), 0.050, 0.160, 0.108, sides=(8, 7, 5)[level])
    return p
