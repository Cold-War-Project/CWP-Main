"""The model wagon_timber, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie

REACH = 0.799
LOWER, UPPER = (DECK + 0.014, DECK + 0.122), (DECK + 0.136, DECK + 0.236)
PLACES = ((-0.735, -0.255), (-0.240, 0.240), (0.255, 0.735))


def package(p, x0, x1, y0, y1, z0, z1, wrapped):
    """Strapped stack of boards, or one in pale sheeting."""
    uv = p.sheet.uv
    long, end = ((0.752, 0.998), (0.76, 0.86)) if wrapped else ((0.004, 0.496), (0.502, 0.748))
    square = lambda s, t0=0.0, t1=1.0: [uv("timber", *q) for q in ((s[0], t1), (s[1], t1), (s[1], t0), (s[0], t0))]
    p.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], square(long))
    p.face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], square(long))
    p.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], square(end))
    p.face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], square(end))
    p.face([(x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1)], square(long, 0.0, 0.36 if wrapped else 1.0))


def straps(p, x0, x1, y, z0, z1):
    for a, b in (((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        rod(p, (a[0], y, a[1]), (b[0], y, b[1]), 0.007, "dark")


def build(sheet, level):
    """Flat wagon with packages of sawn timber, two abreast and two high."""
    p = docks.Part(sheet)
    flat(p, level, REACH, "oxide", "planks", 8)
    rng = np.random.default_rng(21)
    for n, (y0, y1) in enumerate(PLACES):
        for m, (z0, z1) in enumerate((LOWER, UPPER)):
            wrapped = (n, m) in ((0, 1), (2, 0))
            if m and n == 2:  # one stack is lower and shorter
                y1, z1 = y1 - 0.11, z1 - 0.030
            if level == 2:
                package(p, -0.158, 0.158, y0, y1, z0 - 0.014, z1, wrapped)
                continue
            for way in (-1, 1):
                a, b = y0 + rng.uniform(0, 0.020), y1 - rng.uniform(0, 0.020)
                x0, x1 = sorted((way * 0.005, way * 0.160))
                package(p, x0, x1, a, b, z0, z1, wrapped)
                if level == 0:
                    for f in (0.125, 0.375, 0.625, 0.875) if not wrapped else (0.25, 0.75):
                        straps(p, x0, x1, a + (b - a) * f, z0, z1)
            for f in (0.12, 0.5, 0.88) if level == 0 else (0.15, 0.85):
                y = y0 + (y1 - y0) * f
                p.box(-0.166, y - 0.011, 0.166, y + 0.011, z0 - 0.014, z0, "planks")
        if level < 2:  # webbing over the whole load, stakes beside it
            for f in (0.27, 0.73) if level == 0 else (0.5,):
                y, top = y0 + (PLACES[n][1] - y0) * f, UPPER[1] - 0.030 * (n == 2) + 0.004
                path = [(-0.182, DECK - 0.004), (-0.164, top), (0.164, top), (0.182, DECK - 0.004)]
                for (a, b), (c, d) in zip(path, path[1:]):
                    rod(p, (a, y, b), (c, y, d), 0.009, "tilt")
            for way in (-1, 1):
                for f in (0.08, 0.92):
                    y = PLACES[n][0] + 0.48 * f
                    p.box(way * 0.175 - 0.007, y - 0.009, way * 0.175 + 0.007, y + 0.009, DECK, DECK + 0.200, "oxide")
    for y in (-0.545, 0.545):
        bogie(p, level, y, (-0.095, 0.095), 0.050, 0.160, 0.108, sides=(9, 7, 5)[level])
    return p
