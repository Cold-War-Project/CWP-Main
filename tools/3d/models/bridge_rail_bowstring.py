"""Steel bowstring arch with crossed hangers, in pale blue-grey paint."""
import math

import numpy as np

from bridges import TRACK, Part

FACE, X, END, TOP = 1.80, 0.428, 1.84, 1.095


def rise(y):
    """Axis of the arch."""
    return 0.075 + (TOP - 0.075) * (1 - (y / END) ** 2)


def build(sheet, level):
    p = Part(sheet, level, "bowstring")
    p.surface(TRACK, "track", (-FACE, FACE), X - 0.02, FACE, "top")
    p.abutment(FACE, 0.44, 0.110, [(0.455, 1.92, p.z(1.92) + 0.06), (0.472, p.end - 0.002, -0.005)], 0.045, 0.045, inner=TRACK - 0.01)

    start = p.mark()
    ribs = p.pick(18, 12, 6)
    ys = [END * math.sin(math.pi / 2 * (2 * k / ribs - 1) * 0.92) / math.sin(math.pi / 2 * 0.92) for k in range(ribs + 1)]
    drawn = lambda y: float(np.interp(y, ys, [rise(q) for q in ys]))  # the arch as this level shows it
    for a, b in zip(ys, ys[1:]):
        p.bar((X, a, rise(a)), (X, b, rise(b)), 0.050, 0.062, "bar_blue")
    # tie girder: a deep plate edge with a flange, following the deck
    low = lambda y: p.z(y) - 0.090
    p.ribbon(p.along(X, -1.86, 1.86, 0.050), 0.060, low, "web_blue", "bar_blue", "rlte" if level < 2 else "rlt", 0.14)
    if level == 0:
        p.ribbon(p.along(X + 0.004, -1.86, 1.86, 0.062), 0.076, lambda y: p.z(y) + 0.050, "bar_blue", faces="rlte", tall=0.02)
    count = p.pick(9, 5, 3)
    for way in (-1, 1) if level < 2 else (0,):  # hangers lean both ways and cross
        for k in range(count):
            y = 1.36 * (2 * k / (count - 1) - 1)
            foot, head = y - way * 0.13, y + way * 0.13
            p.rod((X + way * 0.008, foot, p.z(foot) + 0.055), (X + way * 0.008, head, drawn(head) - 0.02), p.pick(0.0062, 0.0075, 0.010), "cable")
            if level == 0:
                p.box(X + way * 0.008 - 0.012, foot - 0.014, X + way * 0.008 + 0.012, foot + 0.014, p.z(foot) + 0.058, p.z(foot) + 0.082, "bar_blue", top="bar_blue")
    for y in (-1.70, 1.70):
        if level < 2:  # solid foot of the arch
            p.plate(X + 0.0345, y, p.z(y) + 0.020, 0.16, 0.085, 4, 1)
            p.box(X - 0.034, y * 1.075 - 0.04, X + 0.044, y * 1.075 + 0.04, p.z(y) - 0.128, p.z(y) - 0.095, "dark")
        if level == 0:
            p.plate(X + 0.0345, y * 0.90, p.z(y) + 0.010, 0.09, 0.05, 0, 1)
    if level < 2:
        p.handrail(p.along(X + 0.034, -1.70, 1.70, 0.058), 0.095, "galv", 2, 0.20, 0.0048, 3.4)
    if level == 0:
        for k in range(12):  # brackets under the edge
            y = -1.65 + 0.3 * k
            p.box(X + 0.027, y - 0.007, X + 0.044, y + 0.007, p.z(y) - 0.085, p.z(y) + 0.050, "bar_blue")
    p.twin(start, x=-1, slide=0)

    # bracing between the crowns, more than 0.8 above the deck
    ties = p.pick((-0.52, -0.26, 0, 0.26, 0.52), (-0.52, -0.26, 0, 0.26, 0.52), (-0.5, 0.5))
    for y in ties:
        p.bar((-X, y, drawn(y)), (X, y, drawn(y)), 0.036, 0.034, "bar_blue")
    if level < 2:
        for a, b in zip(ties, ties[1:]):
            for q in (-1, 1) if level == 0 else ():
                p.bar((-q * X, a, drawn(a)), (q * X, b, drawn(b)), 0.018, 0.018, "bar_blue")
        for way in (-1, 1) if level == 0 else ():
            p.rubble(0.45, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.06, spread=0.09)
    return [p.finish("bowstring%d" % level)]
