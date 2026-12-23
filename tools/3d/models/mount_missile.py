"""The model mount_missile, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *

UP = math.radians(25)
TAIL = (0.215, 0.092)  # y and z of the middle of the missile's tail
LONG, ARM = 0.59, 0.15  # length of a missile, distance of the rails from the middle
# Missile from the nose: (share of the length, radius); booster behind the brown band
SHAPE = ((0, 0.0015), (0.09, 0.0115), (0.20, 0.0175), (0.62, 0.0175), (0.67, 0.0235), (1, 0.0235))
# Fins: share of the length at root front, tip front, tip back, root back; radius at root and tip
FINS = ((0.34, 0.50, 0.56, 0.58, 0.016, 0.054), (0.84, 0.92, 1.0, 0.99, 0.022, 0.088))


def spot(x, s, a, r):
    """Point beside the axis of a missile: s from the nose, a round it from the right over the top."""
    along, lift = LONG * (1 - s), r * math.sin(a)
    return (x + r * math.cos(a), TAIL[0] - along * math.cos(UP) + lift * math.sin(UP), TAIL[1] + along * math.sin(UP) + lift * math.cos(UP))


def missile(p, x, n=6):
    """Two-stage missile, its fins at a slant so that they clear the rail below."""
    uv, turns = p.sheet.uv, [2 * math.pi * i / n for i in range(n + 1)]
    for (sa, ra), (sb, rb) in zip(SHAPE, SHAPE[1:]):  # b lies nearer the tail; the paint runs once along the missile
        for a, b in zip(turns, turns[1:]):
            marks = [uv("missile", s / 32, 0.45 - 0.4 * math.sin(t)) for s, t in ((sb, a), (sb, b), (sa, b), (sa, a))]
            quad = [spot(x, sb, a, rb), spot(x, sb, b, rb), spot(x, sa, b, ra), spot(x, sa, a, ra)]
            p.face(quad if sa else quad[:3], marks if sa else marks[:3])
    p.face([spot(x, 1, a, SHAPE[-1][1]) for a in turns[:0:-1]], [uv("dark", 0.01 * i, 0.5) for i in range(n)])
    for a, b, c, d, low, high in FINS:
        for k in range(4):
            t = math.pi * (k + 0.5) / 2
            thin(p, [spot(x, d, t, low), spot(x, c, t, high), spot(x, b, t, high), spot(x, a, t, low)], "white")


def build(sheet, level):
    """Twin-arm launcher with two missiles on the rails."""
    p = docks.Part(sheet)
    p.cylinder(0, 0, -0.01, 0.022, 0.165, 0.160, 12, "steel", 0.6, cap="steel")
    p.cylinder(0, 0, 0.020, 0.072, 0.098, 0.076, 8, "house_plain", 0.4, cap="steel")

    # Turning column, its shield curved over the front and the roof
    p.at(0, 0, 0.06)
    extrude(p, [(-0.058, 0.010), (0.056, 0.010), (0.056, 0.128), (0.030, 0.152), (-0.020, 0.152), (-0.050, 0.120), (-0.064, 0.070)], 0.052, "gun")
    p.at()
    p.box(-0.026, -0.006, 0.026, 0.030, 0.210, 0.226, "steel", "house_plain")

    under = -math.pi / 2
    for s in (-1, 1):
        x = s * ARM
        # Arm from the column, rail under the missile
        p.bar((s * 0.050, 0, 0.145), (x, 0, 0.145), 0.062, "house_plain", 0.046, width_b=0.040, caps=True)
        p.bar(spot(x, 0.94, under, 0.036), spot(x, 0.30, under, 0.036), 0.024, "steel", 0.026, caps=True)
        missile(p, x)
        # Loading hatch in the ring behind
        a, b = sorted((s * 0.010, s * 0.066))
        ring = [(a, 0.110), (b, 0.110), (b, 0.138), (a, 0.138)]
        loft(p, [(*q, 0.021) for q in ring], [(*q, 0.032) for q in ring], "steel")
        p.quad([(*q, 0.032) for q in ring], "cells", 1 / 32, 0, (0.06, 0.46))
    # Blast plate between the hatches and the pedestal
    thin(p, [(-0.082, 0.106, 0.021), (0.082, 0.106, 0.021), (0.066, 0.084, 0.092), (-0.066, 0.084, 0.092)], "dark")
    return p, {"gun": (0, -0.32, 0.335)}
