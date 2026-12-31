"""The model buoy, built by tools/3d/waterfront.py on the port sheet: a steel lattice bell buoy of the post-war years.

From the water up: round float with weed at the waterline, bell between the legs, slatted red daymark, radar reflector
in an open cage with solar panels at its sides, lantern. The size is that of vanilla's bellbuoy_01 (reach 0.28, height
0.89, water at z = 0). Everything is in the floating part, which the game sets on the water. Real buoys carry thinner
steel; at the map's distance it would vanish, so bars grow with every level.
"""
from docks import *
from models.port_docks import slab, roll
from models.lighthouse import drum, RED

RIM, DECK, WAIST, STAGE, HEAD, TOP = 0.110, 0.132, 0.400, 0.600, 0.735, 0.890  # heights: edge of the float, its deck, daymark, cage, lantern
WIDE, FOOT, NECK = 0.262, 0.128, 0.052  # radius of the float, half width of the tower at the deck and at the stage


def half(z):
    """Half the width of the tapering tower."""
    return FOOT + (NECK - FOOT) * min((z - DECK) / (STAGE - DECK), 1)


def bar(p, a, b, wide, strip="hull_red"):
    """Three-sided bar of plain paint."""
    roll(p, a, b, wide * 0.6, 3, strip, caps="", rows=RED if strip == "hull_red" else (0.12, 0.88), phase=0.5)


def corners(z, h=None):
    h = half(z) if h is None else h
    return [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]


def tray(p, h, z0, z1, strip, top):
    """Square platform with an underside."""
    slab(p, -h, -h, h, h, z0, z1, strip, top)
    p.panel(corners(z0, h)[::-1], "dark")


def float_body(p, level):
    n = (14, 10, 6)[level]
    uv = p.sheet.uv
    at = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    # weed climbs unevenly, so paint and growth meet in a ragged line and share its points
    weed = [0.030 + 0.016 * math.sin(2.4 * k + 1) if level < 2 else 0.034 for k in range(n)]
    for k in range(n):
        j = (k + 1) % n
        (a, b), (c, d) = at[k], at[j]
        ring = lambda r, z, s, w: [(r * a, r * b, z), (r * c, r * d, w), (s * c, s * d, RIM), (s * a, s * b, RIM)]
        p.quad(ring(WIDE, weed[k], WIDE, weed[j]), "hull_red", 0.06, 0.06 * k, (0, 0.57))
        p.face([(WIDE * a, WIDE * b, -0.075), (WIDE * c, WIDE * d, -0.075), (WIDE * c, WIDE * d, weed[j]), (WIDE * a, WIDE * b, weed[k])],
               [uv("quay", (24.5 + 32 * k) / 1024 + s, t) for s, t in ((0, 0.97), (0.013, 0.97), (0.013, 0.72), (0, 0.72))])
    if level < 2:
        drum(p, RIM, DECK, WIDE, WIDE - 0.035, n, "hull_red", RED, 0.02)
        drum(p, -0.20, -0.075, 0.11, WIDE, n, "coal", (0.1, 0.9), 0.03)  # bottom, dimly seen through the water
    if level == 0:  # rubber belt against ships' sides
        for a, b, c, d in ((0.062, 0.066, WIDE - 0.001, WIDE + 0.012), (0.066, 0.086, WIDE + 0.012, WIDE + 0.012), (0.086, 0.090, WIDE + 0.012, WIDE - 0.001)):
            drum(p, a, b, c, d, n, "dark", step=0.01)
    r, z = (WIDE - 0.035, DECK) if level < 2 else (WIDE, RIM)
    p.face([(r * a, r * b, z) for a, b in at], [uv("hull_red", 0.3 + 0.05 * a, 0.505 + 0.06 * b) for a, b in at])


def bell(p, level):
    n = (8, 5)[level]
    rows = ((0.205, 0.066), (0.225, 0.052), (0.285, 0.040), (0.310, 0.012)) if level == 0 else ((0.200, 0.068), (0.300, 0.032))
    for (a, r), (b, s) in zip(rows, rows[1:]):
        drum(p, a, b, r, s, n, "ochre", (0.2, 0.8), 0.004, 0.02)
    p.face([(rows[0][1] * math.cos(2 * math.pi * k / n), -rows[0][1] * math.sin(2 * math.pi * k / n), rows[0][0]) for k in range(n)],
           [p.sheet.uv("dark", 0.1 + 0.005 * math.cos(k), 0.5) for k in range(n)])
    if level == 0:
        h = half(0.318)
        bar(p, (-h, 0, 0.318), (h, 0, 0.318), 0.016)
        for a in (-1, 1):  # clappers swing from the beam
            bar(p, (a * 0.074, 0, 0.312), (a * 0.080, 0, 0.215), 0.011, "steel")


def tower(p, level):
    wide = (0.019, 0.025, 0.036)[level]
    low, mid, high = corners((DECK if level < 2 else RIM) - 0.004), corners(WAIST), corners(STAGE)
    for k in range(4):
        j = (k + 1) % 4
        bar(p, low[k], high[k] if level == 0 else mid[k], wide)
        if level == 0:
            girt = corners(0.318)
            bar(p, girt[k], girt[j], wide * 0.75)
            bar(p, low[k], girt[j], wide * 0.65)
            bar(p, low[j], girt[k], wide * 0.65)
        elif level == 1:
            bar(p, (low if k % 2 else mid)[k], (mid if k % 2 else low)[j], wide * 0.75)
    # daymark: boards with gaps on a dark core, one closed box farther away
    if level == 0:
        for k in range(4):
            j = (k + 1) % 4
            inner = [corners(z, half(z) - 0.004) for z in (WAIST, STAGE)]
            p.panel([inner[0][k], inner[0][j], inner[1][j], inner[1][k]], "dark")
            for i in range(4):
                a, b = WAIST + 0.050 * i + 0.004, WAIST + 0.050 * i + 0.040
                c, d = corners(a, half(a) + 0.010), corners(b, half(b) + 0.010)
                p.quad([c[k], c[j], d[j], d[k]], "hull_red", 0.06, 0.02 + 0.1 * (i + k), RED)
    else:
        a, b = corners(WAIST, half(WAIST) + 0.010), corners(STAGE, half(STAGE) + 0.010)
        for k in range(4):
            j = (k + 1) % 4
            p.quad([a[k], a[j], b[j], b[k]], "hull_red", 0.09, 0.105 + 0.1 * k, RED)
    p.panel(corners(WAIST, half(WAIST) + (0.010 if level else -0.004))[::-1], "dark")


def reflector(p, level):
    """Three plates that cross at right angles and throw a ship's radar beam back, set on edge in the cage."""
    z, r, t = (STAGE + HEAD) / 2 + 0.006, 0.060, 0.0008
    if level == 2:
        h = NECK + 0.010  # as wide as the daymark below, which has no lid
        slab(p, -h, -h, h, h, STAGE, HEAD, "stained", "steel")
        return
    for s in (-1, 1):
        for x, y in ((1, 1), (1, -1)):
            e = (y * s * t, -x * s * t)
            ring = [(-x * r + e[0], -y * r + e[1], z - r), (x * r + e[0], y * r + e[1], z - r), (x * r + e[0], y * r + e[1], z + r), (-x * r + e[0], -y * r + e[1], z + r)]
            p.quad(ring if s > 0 else [ring[k] for k in (1, 0, 3, 2)], "stained", 0.1, 0.2)
        flat = corners(z + s * t, r)
        p.panel(flat if s > 0 else flat[::-1], "stained", 0.1)


def solar(p, level):
    """A panel in front and one behind, tilted to the sky; the other two sides leave the reflector in view."""
    for turn in (0, 180):
        p.at(0, 0, 0, turn)
        w, y0, y1, z0, z1 = 0.056, -0.155, -0.088, 0.618, 0.712
        ring = [(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)]
        p.panel([(x, y + 0.001, z - 0.001) for x, y, z in ring][::-1], "steel")
        p.quad(ring, "house", 0.02, 0.055, (0.75, 0.80))  # pale frame
        inset = [(-w + 0.007, y0 + 0.004, z0 + 0.0065), (w - 0.007, y0 + 0.004, z0 + 0.0065), (w - 0.007, y1 - 0.006, z1 - 0.0075), (-w + 0.007, y1 - 0.006, z1 - 0.0075)]
        p.quad([(x, y - 0.0015, z + 0.001) for x, y, z in inset], "hull", 0.10, 0.0, (0.40, 0.62))
        if level == 0:
            for a in (-0.035, 0.035):
                bar(p, (a, -0.05, STAGE), (a, y0 + 0.012, z0 + 0.012), 0.010, "steel")
    p.at()


def lantern(p, level):
    n = (8, 6, 4)[level]
    if level < 2:
        tray(p, 0.066, HEAD, HEAD + 0.014, "box_red", "steel")
        for a, b, _ in corners(0, NECK):
            bar(p, (a, b, STAGE), (a, b, HEAD), 0.013 if level == 0 else 0.018)
        drum(p, HEAD + 0.014, 0.775, 0.036, 0.036, n, "dark", step=0.01)
    drum(p, 0.775 if level < 2 else HEAD, 0.836, 0.043, 0.043, n, "lamp", step=0.01)
    if level == 0:
        drum(p, 0.836, 0.850, 0.052, 0.046, n, "hull_red", RED)
    drum(p, 0.850 if level == 0 else 0.836, 0.868, 0.046 if level == 0 else 0.054, 0.0, n, "hull_red", RED)
    if level == 0:  # spike against birds
        bar(p, (0, 0, 0.862), (0, 0, TOP), 0.009, "dark")


def build(sheet, level):
    p = Part(sheet)
    float_body(p, level)
    tower(p, level)
    if level < 2:
        bell(p, level)
        tray(p, 0.072, STAGE, STAGE + 0.012, "box_red", "steel")
        for turn in (45, 225) if level == 0 else (45,):  # battery boxes
            p.at(0, 0, 0, turn)
            slab(p, -0.036, -0.218, 0.036, -0.172, DECK, DECK + 0.045, "steel", "steel")
        p.at()
        if level == 0:  # lifting eyes
            for a in (-1, 1):
                bar(p, (a * 0.19, -0.022, DECK), (a * 0.19, 0, DECK + 0.034), 0.012, "steel")
                bar(p, (a * 0.19, 0.022, DECK), (a * 0.19, 0, DECK + 0.034), 0.012, "steel")
    reflector(p, level)
    solar(p, level)
    lantern(p, level)
    return None, p
