"""The model wagon_container, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie

REACH = 0.799
LOW, TOP, HALF = 0.150, 0.446, 0.164
PLACES = ((-0.758, -0.014, 0, True), (0.014, 0.758, 1, False))  # ends, colour, doors to the front


def container(p, level, y0, y1, k, front):
    uv = p.sheet.uv
    square = lambda s0, s1, t0=0.0, t1=1.0: [uv("cont", *q) for q in ((s0, t1), (s1, t1), (s1, t0), (s0, t0))]
    a, b = k / 4 + 0.001, k / 4 + 0.249
    both(p, [(HALF, y0, LOW), (HALF, y1, LOW), (HALF, y1, TOP), (HALF, y0, TOP)], square(a, b))
    p.face([(HALF, y0, TOP), (HALF, y1, TOP), (-HALF, y1, TOP), (-HALF, y0, TOP)], square(a, b, 0.12, 0.89))
    doors = [uv("ends", (5 + k + s) / 16, t) for s, t in ((0.01, 0.98), (0.99, 0.98), (0.99, 0.02), (0.01, 0.02))]
    p.face([(-HALF, y0, LOW), (HALF, y0, LOW), (HALF, y0, TOP), (-HALF, y0, TOP)], doors if front else square(a, a + 0.11))
    p.face([(HALF, y1, LOW), (-HALF, y1, LOW), (-HALF, y1, TOP), (HALF, y1, TOP)], square(b - 0.11, b) if front else doors)
    if level == 2:
        return
    post = ("cont", a, 0.12, a + 0.006, 0.88)
    rail = ("cont", a + 0.02, 0.01, a + 0.20, 0.06)
    for way in (-1, 1):  # frame that stands proud of the corrugated walls
        for y, out in ((y0, -1), (y1, 1)):
            x0, x1 = sorted((way * (HALF - 0.014), way * (HALF + 0.004)))
            a0, a1 = sorted((y + out * 0.004, y - out * 0.012))
            block(p, x0, a0, x1, a1, LOW, TOP + 0.005, post)
        if level < 2:
            x0, x1 = sorted((way * (HALF - 0.010), way * (HALF + 0.004)))
            for z0, z1 in ((LOW, LOW + 0.018), (TOP - 0.012, TOP + 0.004)):
                block(p, x0, y0 + 0.012, x1, y1 - 0.012, z0, z1, rail, "fb")
    y, way = (y0, -1) if front else (y1, 1)
    for x in (-0.115, -0.045, 0.045, 0.115):  # locking bars
        rod(p, (x, y + way * 0.007, LOW + 0.010), (x, y + way * 0.007, TOP - 0.010), 0.007, "chrome")
        if level:
            continue
        rod(p, (x, y + way * 0.010, LOW + 0.120), (x + 0.030, y + way * 0.010, LOW + 0.120), 0.007, "dark")
    for k in range(9) if level == 0 else ():  # corrugated roof
        c = y0 + (y1 - y0) * (k + 1) / 10
        block(p, -HALF + 0.014, c - 0.011, HALF - 0.014, c + 0.011, TOP, TOP + 0.003, ("cont", a + 0.02, 0.01, a + 0.05, 0.06), "lr")


def build(sheet, level):
    """Skeleton wagon with two containers."""
    p = docks.Part(sheet)
    end = REACH - 0.030
    p.box(-0.060, -end, 0.060, end, 0.084, LOW - 0.012, "dark", "louvres")
    for way in (-1, 1):
        x0, x1 = sorted((way * 0.178, way * 0.150))
        p.box(x0, -end, x1, end, 0.112, LOW - 0.004, "oxide")
    belly = [(-0.28, 0.072), (0.28, 0.072), (0.40, 0.114), (-0.40, 0.114)]
    both(p, [(0.172, y, z) for y, z in belly], [sheet.uv("oxide", y, 0.9 - 0.8 * (z - 0.072) / 0.042) for y, z in belly])
    ends(p, level, REACH, "oxide")
    for y in (-0.74, -0.03, 0.03, 0.74) if level < 2 else ():  # bolsters under the corners
        p.box(-0.180, y - 0.016, 0.180, y + 0.016, 0.110, LOW - 0.001, "oxide")
    if level == 0:
        for y in (-0.36, 0.36):
            p.box(-0.152, y - 0.014, 0.152, y + 0.014, 0.110, LOW - 0.006, "oxide", open_sides="lr")
        for way in (-1, 1):
            rod(p, (way * 0.120, -0.20, 0.082), (way * 0.120, 0.02, 0.082), 0.044, "tank")
            roundel(p, (way * 0.179, way * 0.22, 0.098), 0, way, ((0.026, 0.006),), 7, 8)
            for y in (-0.74, -0.03, 0.03, 0.74):  # twist locks
                p.box(way * 0.172 - 0.012, y - 0.010, way * 0.172 + 0.012, y + 0.010, LOW - 0.004, LOW + 0.010, "chrome")
    for place in PLACES:
        container(p, level, *place)
    for y in (-0.545, 0.545):
        bogie(p, level, y, (-0.095, 0.095), 0.050, 0.160, 0.108, sides=(9, 7, 5)[level])
    return p
