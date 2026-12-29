"""Concrete tied arch of the 1930s to 1950s: two heavy ribs, thick hangers, three ties over the road."""
import math

import numpy as np

from bridges import ROAD, Part

FACE, X, WIDE, DEPTH, END, FOOT, CROWN = 1.50, 0.384, 0.082, 0.084, 1.53, 0.085, 1.000


def rise(y):
    """Axis of the arch: fuller than a parabola, as the ribs of these bridges are."""
    return FOOT + (CROWN - FOOT) * (1 - min(abs(y) / END, 1) ** 2.3)


def upright(y):
    """Half the height of the rib measured upright; it grows towards the feet, where the rib is steep and thicker."""
    slope = (CROWN - FOOT) * 2.3 / END * (abs(y) / END) ** 1.3
    return DEPTH / 2 * math.hypot(1, slope) * (1 + 0.25 * (abs(y) / END) ** 2)


def build(sheet, level):
    p = Part(sheet, level, "road_large")
    p.surface(ROAD, "road", (-FACE, FACE))
    p.abutment(FACE, 0.440, 0.120, [(0.460, 1.62, p.z(1.62) + 0.085), (0.480, 1.76, 0.080), (0.500, p.end, -0.01)], 0.05,
               faces=p.pick("lrte", "lrt", "lrt"), shelves=level < 2)  # from afar the feet of the arch and the ground hide the ends

    start = p.mark()
    # kerb over the whole length; outside it the edge beam that ties the feet of the arch together
    if level < 2:
        p.ribbon(p.along(0.348, 0.004 - p.end, p.end - 0.004, 0.016), 0.066, lambda y: p.z(y) - 0.020, "fascia", "top", p.pick("lte", "lt"), 0.05)
        p.ribbon(p.along(X + 0.004, -1.56, 1.56, 0.050), 0.098, lambda y: p.z(y) - 0.112, "fascia", "top", p.pick("rltbe", "rlt"), 0.17)
    else:  # both in one, up to the feet of the arch
        line = [(0.376, y, p.z(y)) for y in (-1.531, -1.023, -0.513, 0.513, 1.023, 1.531)]
        p.ribbon(line, 0.122, lambda y: p.z(y) - 0.112, "fascia", "top", "rt", 0.17)

    # rib
    count = p.pick(16, 8, 6)
    ys = [END * math.sin(math.pi / 2 * (2 * k / count - 1) * 0.9) / math.sin(math.pi / 2 * 0.9) for k in range(count + 1)]
    path = [(X, y, rise(y) + upright(y)) for y in ys]
    p.ribbon(path, WIDE, lambda y: rise(y) - upright(y), "pale", "top", p.pick("rltb", "rltb", "rlt"), 0.17)
    drawn = lambda y: float(np.interp(y, ys, [rise(q) for q in ys]))
    if level == 0:  # raised edge along the crown of the rib
        p.ribbon([(x, y, z + 0.010) for x, y, z in path[1:-1]], WIDE + 0.018, lambda y: float(np.interp(y, ys, [q[2] for q in path])) - 0.012,
                 "pale", "top", "rlte", 0.05)

    # hangers, each a concrete post with a flare at the deck
    last = p.pick(8, 6, 3)
    spots = [1.12 * (2 * k / last - 1) for k in range(last + 1)]
    for y in spots:
        foot, head = p.z(y) + 0.040, drawn(y) - upright(y) * 0.5
        if level == 2:  # a flat band with two faces
            band = [(X, y - 0.028, foot), (X, y + 0.028, foot), (X, y + 0.028, head), (X, y - 0.028, head)]
            p.quad(band, "pale", 0.03)
            p.quad([(X - 0.001, *q[1:]) for q in band[::-1]], "pale", 0.03)
            continue
        p.box(X - 0.020, y - 0.024, X + 0.020, y + 0.024, foot, head, "pale")
        if level == 0:
            p.box(X - 0.034, y - 0.038, X + 0.034, y + 0.038, foot, p.z(y) + 0.085, "pale", top="top")
    # parapet of steel rails between the hangers
    if level < 2:
        for h in p.pick((0.082, 0.112), (0.105,), ()):
            line = p.along(X, -1.36, 1.36, h)
            for a, b in zip(line, line[1:]):
                p.rod(a, b, p.pick(0.0055, 0.008, 0), "galv")
    # massive feet of the arch, with a coping
    for way in (-1, 1):
        a, b = sorted((way * 1.42, way * 1.61))
        z = p.z(1.42)
        p.box(X - 0.059, a, X + 0.066, b, p.pick(-0.10, -0.10, -0.02), z + 0.115, "wall", top="top")
        if level == 0:
            p.box(X - 0.066, a - 0.008, X + 0.074, b + 0.008, z + 0.115, z + 0.133, "pale", top="top")
        if level == 0:
            p.plate(X + 0.0705, way * 1.515, z + 0.045, 0.085, 0.052, 0, 1)
            p.box(X - 0.030, way * 1.455 - 0.025, X + 0.040, way * 1.455 + 0.025, p.z(1.46) - 0.130, p.z(1.46) - 0.111, "dark")
    if level == 0:
        for k in range(8):  # brackets of the footway, one between each two hangers
            y = -0.98 + 0.28 * k
            p.box(X + 0.050, y - 0.012, X + 0.068, y + 0.012, p.z(y) - 0.095, p.z(y) + 0.036, "pale", top="top")
        for y in (-0.70, 0.70):  # drain spouts
            p.box(X + 0.050, y + 0.04, X + 0.082, y + 0.064, p.z(y) - 0.085, p.z(y) - 0.064, "dark", top="top")
    p.twin(start, x=-1)

    # ties between the crowns; everything stays 0.75 above the road
    for y in (-0.42, 0, 0.42):
        z = max(drawn(y), p.z(y) + 0.785)
        if level == 2:
            for q in (-1, 1):  # two slopes, seen from above
                a, b = y + q * 0.036, z - 0.028
                p.quad([(-X, a, b), (X, a, b), (X, y, z + 0.030), (-X, y, z + 0.030)][::-1 if q > 0 else 1], "pale", 0.25)
            continue
        p.box(-X + 0.03, y - 0.030, X - 0.03, y + 0.030, z - 0.028, z + 0.028, "pale", top="top", below=level == 0)
        if level == 0:  # haunches where a tie meets the ribs
            for x in (-1, 1):
                for q in (-1, 1):
                    a, b, side = x * (X - 0.041), x * (X - 0.092), y + q * 0.024
                    tri = [(a, side, z - 0.085), (a, side, z - 0.028), (b, side, z - 0.028)]
                    p.poly(tri if x * q < 0 else tri[::-1], "pale", 0, (0, 1), z - 0.1, z, 0.3)
                slope = [(a, y - 0.024, z - 0.085), (b, y - 0.024, z - 0.028), (b, y + 0.024, z - 0.028), (a, y + 0.024, z - 0.085)]
                p.quad(slope if x > 0 else slope[::-1], "pale", 0.04)
    if level < 2:
        for y in p.pick((-1.12, -0.56, 0, 0.56, 1.12), (), ()):  # cross beams under the deck
            p.box(-0.35, y - 0.02, 0.35, y + 0.02, p.z(y) - 0.10, p.z(y) - 0.03, "pale")
        for way in (-1, 1) if level == 0 else ():
            p.rubble(0.46, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.04, spread=0.08)
    return [p.finish("road_large%d" % level)]
