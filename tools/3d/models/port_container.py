"""The model port_container, built by tools/3d/docks.py, which also paints its texture.

Quay from left to right: fence, railway, stacks below the yard gantries, crane rails with lorry lanes, ship.
Containers lie along y; strips and pictures as in docks.paint(). A piece resets the frame of p.
"""
from docks import *
from models.port_docks import slab, lane, picture_box, roll, strut, disc, cells, bollard, fender, quay_ladder, wheels, small_boat, shaped_hull, TUG

LONG, WIDE, HIGH = 0.186, 0.047, 0.048  # a 40-foot container
KINDS = BOXES + ("stained",)
SHARES = (0.20, 0.24, 0.17, 0.16, 0.11, 0.12)
PALE, WHITE = (0.70, 0.77), (0.58, 0.67)  # bands of the strip house
SEA_LEG, LAND_LEG, REACH = 0.12, -0.10, 0.27


# Containers

def container(p, x, y, z, kind, k=0, long=LONG, sides="frblt"):
    """Container with its middle at x, y; kind counts in KINDS, k picks the picture, t in sides is the lid."""
    w, h, top, strip, share = WIDE / 2, long / 2, z + HIGH, KINDS[kind], 0.1 * min(long / LONG, 1)
    ring = [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]
    for i, key in enumerate("frbl"):
        if key in sides:
            a, b = ring[i], ring[(i + 1) % 4]
            points = [(*a, z), (*b, z), (*b, top), (*a, top)]
            if key in "fb":
                p.quad(points, "box_doors", 1 / 20, (min(kind, 4) + 5 * ((k + i) % 4)) / 20)
            else:
                p.quad(points, strip, share, (k % 10) / 10)
    if "t" in sides:
        p.quad([(x + w, y - h, top), (x + w, y + h, top), (x - w, y + h, top), (x - w, y - h, top)], strip, share, (k % 10) / 10, (0.14, 0.86))


def stacks(p, xs, ys, tiers, kinds, z, short=(), close=True):
    """Piles of containers without the faces that a neighbour hides; close: also the ends.
    short holds (row, column) of piles of 20-foot ones."""
    def pile(r, i):
        return tiers[r][i] if 0 <= r < len(ys) and 0 <= i < len(xs) else 0

    for r, y in enumerate(ys):
        for i, x in enumerate(xs):
            beside = {"f": close * pile(r + 1, i), "r": pile(r, i + 1), "b": close * pile(r - 1, i), "l": pile(r, i - 1)}
            for t in range(tiers[r][i]):
                sides = "".join(key for key, high in beside.items() if high <= t) + "t" * (t == tiers[r][i] - 1)
                kind, k = kinds[r][i][t], r * 3 + i * 7 + t
                if (r, i) in short:
                    for s, drop in ((-1, "b"), (1, "f")):
                        container(p, x, y + s * (LONG / 4 + 0.001), z + t * HIGH, (kind + (s > 0) * 2) % 6, k + s, LONG / 2 - 0.002, sides.replace(drop, ""))
                else:
                    container(p, x, y, z + t * HIGH, kind, k, LONG, sides)


# Cranes and vehicles

def gantry_crane(p, level, x, y, colour="ochre", lift=0.0, trolley=0.16, hang=0.13, load=0):
    """Ship-to-shore crane, boom to +x and raised by lift degrees. trolley is its x, hang the length of the ropes,
    load a kind of container or None."""
    p.at(x, y)
    a, b, half, girder, top = LAND_LEG, SEA_LEG, 0.096, QUAY + 0.385, QUAY + 0.600
    hinge, tail, angle = b + 0.02, a - 0.150, math.radians(lift)

    def boom(d, side, up=0.0):
        return hinge + d * math.cos(angle) - up * math.sin(angle), side, girder + d * math.sin(angle) + up * math.cos(angle)

    if level == 2:
        for leg in (a, b):
            for s in (-1, 1):
                strut(p, (leg, s * half, QUAY), (leg, s * half * 0.8, girder), 0.030, colour)
        for c, d in ((tail, hinge), (0, REACH)) if lift else ((tail, REACH),):
            p.bar((c, 0, girder) if c < 0 else boom(c, 0), (d, 0, girder) if d == hinge else boom(d, 0), 0.054, colour, 0.034, caps=True)
        for s in (-1, 1):
            strut(p, (b, s * half * 0.8, girder), (b - 0.01, 0, top), 0.026, colour)
        strut(p, (tail + 0.02, 0, girder), (b - 0.01, 0, top), 0.018, colour)
        return p.at()

    # portal: legs, sills on bogies, ties
    near = level == 0
    for leg in (a, b):
        for s in (-1, 1):
            p.bar((leg, s * half, QUAY + 0.030 * near), (leg, s * half, girder - 0.022), 0.021, colour)
        slab(p, leg - 0.012, -0.124, leg + 0.012, 0.124, QUAY + 0.022 * near, QUAY + 0.044, colour)
        p.bar((leg, -half - 0.012, girder - 0.029), (leg, half + 0.012, girder - 0.029), 0.024, colour, 0.024, caps=near)
    for s in (-1, 1):
        p.bar((a, s * half, QUAY + 0.140), (b, s * half, QUAY + 0.140), 0.018, colour, 0.024)
    if near:
        for leg in (a, b):
            for c in (-0.089, 0.089):
                slab(p, leg - 0.008, c - 0.034, leg + 0.008, c + 0.034, QUAY + 0.006, QUAY + 0.0225, "tyres", "")
        p.bar((a, -half, QUAY + 0.140), (a, half, QUAY + 0.140), 0.016, colour, 0.020)
        for s in (-1, 1):
            p.bar((a, s * half, girder - 0.029), (b, s * half, girder - 0.029), 0.014, colour, 0.020)
            strut(p, (a, s * half, QUAY + 0.150), (b, s * half, girder - 0.040), 0.013, colour)
        for k in range(4):  # stairs up the landward leg
            z, side, d = QUAY + 0.044 + k * 0.078, -half - 0.012 - 0.004 * (k % 2), 0.022 * (-1) ** k
            strut(p, (a - d, side, z), (a + d, side, z + 0.078), 0.010, "steel")

    # girders and boom
    if near:
        for s in (-0.022, 0.022):
            p.bar((tail, s, girder), (hinge - 0.002, s, girder), 0.013, colour, 0.034, caps=True)
            p.bar(boom(0.002, s), boom(REACH, s), 0.013, colour, 0.030, caps=True)
        for d in (tail + 0.008, 0.0):
            strut(p, (d, -0.022, girder), (d, 0.022, girder), 0.014, colour)
        for d in (0.02, 0.14, REACH - 0.008):
            strut(p, boom(d, -0.022), boom(d, 0.022), 0.014, colour)
        strut(p, boom(0.008, -0.030, 0.016), boom(REACH, -0.030, 0.016), 0.008, "steel")  # walkway
    else:
        p.bar((tail, 0, girder), (hinge, 0, girder), 0.056, colour, 0.034, caps=True)
        p.bar((hinge, 0, girder), boom(REACH, 0), 0.054, colour, 0.030, caps=True)

    # A-frame and stays
    peak = b - 0.012
    for s in (-1, 1):
        p.bar((b, s * half, girder - 0.020), (peak, s * 0.030, top), 0.017, colour, width_b=0.013)
    if near:
        p.bar((peak, -0.040, top), (peak, 0.040, top), 0.018, colour, 0.018, caps=True)
        p.bar((b - 0.006, -0.062, girder + 0.090), (b - 0.006, 0.062, girder + 0.090), 0.010, colour)
        strut(p, (tail + 0.010, -0.044, girder + 0.014), (tail + 0.010, 0.044, girder + 0.014), 0.013, colour)
        for s in (-1, 1):
            strut(p, (a, s * half, girder - 0.020), (peak, s * 0.032, top), 0.012, colour)
            strut(p, (tail + 0.010, s * 0.040, girder + 0.014), (peak, s * 0.034, top), 0.008, colour)
            for d in (0.125, 0.245):
                strut(p, (peak, s * 0.022, top), boom(d, s * 0.022, 0.014), 0.009, colour)
    else:
        for end in ((tail + 0.02, 0, girder + 0.01), boom(0.235, 0, 0.01)):
            strut(p, (peak, 0, top), end, 0.014, colour)

    # machinery house
    z, c, d = girder + 0.017, tail + 0.026, a - 0.010
    slab(p, c, -0.030, d, 0.030, z, z + 0.048, "stained", "steel")
    if near:
        for s, u, v in ((1, d - 0.015, c + 0.030), (-1, c + 0.030, d - 0.015)):
            p.quad([(u, s * 0.0325, z + 0.018), (v, s * 0.0325, z + 0.018), (v, s * 0.0325, z + 0.036), (u, s * 0.0325, z + 0.036)], "cab", 3 / 32, 0.25)

    # trolley, cab, spreader
    t, under = trolley, girder - 0.016
    slab(p, t - 0.022, -0.033, t + 0.022, 0.033, under - 0.014, under + 0.001, "dark")
    if near:
        picture_box(p, t + 0.004, 0.034, t + 0.032, 0.062, under - 0.040, under - 0.010, "cab", 32, 5, "steel")
        if load is not None:
            for c in (-0.026, 0.026):
                strut(p, (t, c, under - 0.010), (t, c, under - hang), 0.007, "dark")
            slab(p, t - 0.020, -0.090, t + 0.020, 0.090, under - hang - 0.012, under - hang, "hazard", "ochre")
    elif load is not None:
        strut(p, (t, 0, under - 0.01), (t, 0, under - hang - 0.012), 0.014, "dark")
    if load is not None:
        container(p, t, 0, under - hang - 0.012 - HIGH, load, 4)
    p.at()


def tyre(p, x, y, z, r, wide, out, sides=6):
    """Wheel with its axle along x; only the side towards out (1 or -1) is closed."""
    roll(p, (x - out * wide / 2, y, z), (x + out * wide / 2, y, z), r, sides, "dark", cap="tyres", around=0.3)


def yard_gantry(p, level, x0, x1, y, colour="steel", trolley=0.3, hang=0.06, load=None):
    """Gantry on rubber tyres; it straddles x0 to x1 and runs along y. trolley is a share of the span."""
    p.at(x0, y)
    near, wide, top, d = level == 0, x1 - x0, QUAY + 0.285, 0.056
    if level == 2:
        for x in (0, wide):
            p.bar((x, 0, QUAY), (x, 0, top), 0.070, colour, 0.026)
        p.bar((-0.012, 0, top), (wide + 0.012, 0, top), 0.070, colour, 0.024, caps=True)
        return p.at()
    for x in (0, wide):
        for s in (-1, 1):
            p.bar((x, s * d, QUAY + 0.03 * near), (x, s * d, top), 0.015, colour)
        slab(p, x - 0.009, -0.096, x + 0.009, 0.096, QUAY + 0.022 * near, QUAY + 0.042, colour)
    for s in (-1, 1):
        p.bar((-0.012, s * 0.050, top), (wide + 0.012, s * 0.050, top), 0.016, colour, 0.028, caps=near)
    t = wide * trolley
    if not near:
        slab(p, t - 0.022, -0.052, t + 0.016, 0.052, top + 0.010, top + 0.050, "stained", "steel")
        return p.at()
    slab(p, t - 0.022, -0.030, t + 0.016, 0.040, top + 0.024, top + 0.050, "stained", "steel")
    slab(p, t - 0.030, -0.058, t + 0.030, 0.058, top + 0.014, top + 0.024, "dark", "steel")
    for x in (0, wide):
        p.bar((x, -d, top - 0.004), (x, d, top - 0.004), 0.012, colour, 0.020)
        for c in (-0.070, 0.070):
            slab(p, x - 0.008, c - 0.030, x + 0.008, c + 0.030, QUAY, QUAY + 0.027, "tyres", "")
    slab(p, -0.027, -0.034, -0.009, 0.034, QUAY + 0.024, QUAY + 0.062, colour)  # engine
    p.quad([(wide + 0.0095, d + e, z) for e, z in ((0.008, QUAY + 0.04), (0.008, top), (-0.008, top), (-0.008, QUAY + 0.04))], "steel", 0.14, 0.822, (0.22, 0.78))
    picture_box(p, t + 0.030, -0.030, t + 0.052, -0.004, top - 0.026, top + 0.016, "cab", 32, 9, "steel")
    for c in (-0.026, 0.026):
        strut(p, (t, c, top + 0.014), (t, c, top - hang), 0.0065, "dark")
    slab(p, t - 0.019, -0.088, t + 0.019, 0.088, top - hang - 0.010, top - hang, "ochre")
    if load is not None:
        container(p, t, 0, top - hang - 0.010 - HIGH, load, 2)
    p.at()


def semi_lorry(p, level, x, y, turn, strip="box_blue", load=1, short=False):
    """Forward-control tractor and trailer, front at -y. load is a kind of container or None, short makes it two."""
    if level == 2:
        return
    p.at(x, y, QUAY, turn)
    if load is not None:
        for s in (-1, 1) if short else (0,):
            container(p, 0, 0.012 + s * LONG / 4, 0.021, (load + s) % 6, load + s, LONG / (2.08 if short else 1))
    if level:
        slab(p, -0.021, -0.130, 0.021, -0.096, 0.004, 0.050, strip)
        return p.at()
    slab(p, -0.013, -0.128, 0.013, 0.103, 0.010, 0.018, "dark")
    if load is None:
        slab(p, -0.022, -0.080, 0.022, 0.104, 0.018, 0.0225, "steel", "timber")
    slab(p, -0.021, -0.131, 0.021, -0.098, 0.008, 0.029, strip, "", (0.15, 0.85))
    picture_box(p, -0.021, -0.131, 0.021, -0.098, 0.029, 0.050, "cab", 32, load or 3, strip, 0.0015)
    wheels(p, 0.0215, (-0.117, -0.066, 0.070), 0.0, 0.0115)
    p.at()


def flat_wagon(p, level, x, y, loads):
    """Container wagon; loads holds kinds: one for a 40-foot box, two for 20-foot ones, None for a gap."""
    p.at(x, y, QUAY)
    if level == 0:
        slab(p, -0.022, -0.100, 0.022, 0.100, 0.018, 0.026, "hull_red", "timber", (0.43, 0.58))
        for c in (-0.068, 0.068):
            slab(p, -0.019, c - 0.024, 0.019, c + 0.024, 0.003, 0.018, "tyres", "")
    for k, kind in enumerate(loads):
        if kind is not None:
            two = len(loads) == 2
            container(p, 0, (k - 0.5) * LONG / 2 if two else 0, 0.026, kind, kind + k, LONG / (2.08 if two else 1))
    p.at()


def diesel(p, level, x, y, strip="box_blue"):
    """Diesel locomotive with a cab at both ends."""
    p.at(x, y, QUAY)
    w, h = 0.025, 0.118
    if level:
        slab(p, -w, -h, w, h, 0.004, 0.076, strip)
        return p.at()
    slab(p, -w - 0.001, -h, w + 0.001, h, 0.018, 0.028, "dark")
    slab(p, -w, 0.004 - h, w, h - 0.004, 0.028, 0.050, strip, "", (0.12, 0.86))
    slab(p, -w, 0.034 - h, w, h - 0.034, 0.050, 0.068, "stained", "", sides="rl")
    for s in (-1, 1):
        y0, y1 = sorted((s * (h - 0.034), s * (h - 0.004)))
        for k, points in enumerate(([(w, y0), (w, y1)], [(-w, y1), (-w, y0)], [(-w, y0), (w, y0)] if s < 0 else [(w, y1), (-w, y1)])):
            (a, b), (c, d) = points
            p.quad([(a, b, 0.050), (c, d, 0.050), (c, d, 0.068), (a, b, 0.068)], "cab", 1 / 32, (12 + k) / 32)
        slab(p, -w + 0.002, s * h - 0.004, w - 0.002, s * h + 0.004, 0.012, 0.026, "hazard")
        slab(p, -0.020, s * 0.070 - 0.034, 0.020, s * 0.070 + 0.034, 0.002, 0.018, "tyres", "")
    slab(p, -w - 0.001, 0.002 - h, w + 0.001, h - 0.002, 0.068, 0.075, strip, "stained", (0.12, 0.86))
    for c in (-0.03, 0.03):
        roll(p, (0, c, 0.074), (0, c, 0.081), 0.013, 6, "dark", around=0.2, cap="steel")
    p.at()


def reach_stacker(p, x, y, turn, kind=0):
    """Lift truck with a telescopic boom that carries a container across its front (-y)."""
    p.at(x, y, QUAY, turn)
    slab(p, -0.020, -0.050, 0.020, 0.060, 0.014, 0.034, "ochre", "dark")
    slab(p, -0.021, 0.044, 0.021, 0.072, 0.012, 0.046, "ochre")
    slab(p, 0.004, -0.012, 0.021, 0.012, 0.034, 0.044, "ochre", "")
    picture_box(p, 0.004, -0.012, 0.021, 0.012, 0.044, 0.064, "cab", 32, 3, "steel")
    for a, r, d in ((-0.036, 0.0165, 0.025), (0.036, 0.0135, 0.025)):
        for s in (-1, 1):
            tyre(p, s * d, a, r, r, 0.014, s)
    p.bar((-0.008, 0.058, 0.052), (-0.008, -0.020, 0.090), 0.018, "ochre", 0.020, caps=True)
    p.bar((-0.008, -0.018, 0.090), (-0.008, -0.092, 0.122), 0.013, "steel", 0.014, caps=True)
    slab(p, -0.014, -0.098, -0.002, -0.084, 0.100, 0.120, "dark")
    slab(p, -0.088, -0.108, 0.088, -0.074, 0.092, 0.100, "hazard", "ochre")
    a = math.radians(turn)
    p.at(x + math.sin(a) * 0.091, y - math.cos(a) * 0.091, QUAY + 0.092 - HIGH, turn + 90)
    container(p, 0, 0, 0, kind, 6)
    p.at()


def straddle_carrier(p, x, y, turn, kind=4):
    """High frame on eight wheels with a container between its legs."""
    p.at(x, y, QUAY, turn)
    for s in (-1, 1):
        slab(p, s * 0.036 - 0.007, -0.082, s * 0.036 + 0.007, 0.082, 0.018, 0.034, "ochre")
        for c in (-0.066, 0.066):
            p.bar((s * 0.036, c, 0.034), (s * 0.036, c, 0.142), 0.011, "ochre")
        p.bar((s * 0.036, -0.088, 0.146), (s * 0.036, 0.088, 0.146), 0.012, "ochre", 0.014, caps=True)
        slab(p, s * 0.036 - 0.006, -0.080, s * 0.036 + 0.006, 0.080, 0.0, 0.020, "tyres", "")
    slab(p, -0.030, -0.070, 0.030, -0.030, 0.146, 0.164, "ochre", "dark")
    p.bar((-0.036, 0.066, 0.146), (0.036, 0.066, 0.146), 0.012, "ochre")
    picture_box(p, 0.014, -0.096, 0.040, -0.072, 0.118, 0.146, "cab", 32, 14, "steel")
    slab(p, -0.018, -0.086, 0.018, 0.086, 0.082, 0.090, "steel")
    for c in (-0.050, 0.060):
        strut(p, (0, c, 0.090), (0, c, 0.150), 0.007, "dark")
    container(p, 0, 0, 0.034, kind, 5)
    p.at()


# Buildings and yard

def high_mast(p, level, x, y, high=0.50):
    """Tall mast with a crown of floodlights, lit at night."""
    if level == 2:
        return
    p.at(x, y, QUAY)
    if level == 0:
        slab(p, -0.011, -0.011, 0.011, 0.011, 0, 0.020, "deck", rows=(0.1, 0.3))
        strut(p, (0, 0, 0.02), (0, 0, high), 0.012, "steel", 0.008)
        roll(p, (0, 0, high), (0, 0, high + 0.010), 0.024, 6, "steel", 0.002, "", around=0.3)
    else:
        strut(p, (0, 0, 0), (0, 0, high), 0.013, "steel")
    n = 6 if level == 0 else 4
    roll(p, (0, 0, high - 0.016), (0, 0, high), 0.014, n, "lamp", 0.024, "b" * (level > 0), cap="steel", around=0.5)
    p.at()


def control_building(p, level, x0, y0, x1, y1, storey=0.064):
    """Offices with a glazed control room on the roof."""
    p.at()
    z, top = QUAY, QUAY + 2 * storey
    if level == 2:
        return slab(p, x0, y0, x1, y1, z, top + 0.03, "render", "steel", offset=2 / 24)
    if level:
        slab(p, x0, y0, x1, y1, z, top, "render", "steel", offset=2 / 24)
    else:
        for i in range(2):
            a, b = z + i * storey, z + (i + 1) * storey
            for k, (c, d, text) in enumerate((((x0, y0), (x1, y0), ("wdww", "wwww")[i]), ((x1, y0), (x1, y1), "www"), ((x1, y1), (x0, y1), "wwbw"), ((x0, y1), (x0, y0), "wbw"))):
                cells(p, c, d, a, b, text, i * 3 + k)
        slab(p, x0 - 0.005, y0 - 0.005, x1 + 0.005, y1 + 0.005, top - 0.003, top + 0.006, "house", "deck", PALE)
        top += 0.006
        slab(p, x0 + 0.016, y1 - 0.055, x0 + 0.056, y1 - 0.020, top, top + 0.020, "stained")  # cooling plant
        roll(p, (x0 + 0.036, y1 - 0.037, top + 0.020), (x0 + 0.036, y1 - 0.037, top + 0.026), 0.012, 7, "dark", around=0.2)
        slab(p, x0 + 0.044, y0 - 0.020, x0 + 0.099, y0, z + 0.050, z + 0.056, "steel", sides="frl")  # porch
    a, b, c, d = x1 - 0.105, y0 + 0.012, x1 - 0.008, y1 - 0.030
    if level == 0:
        slab(p, a, b, c, d, top, top + 0.018, "house", "", WHITE)
    slab(p, a - 0.003, b - 0.003, c + 0.003, d + 0.003, top + 0.018 * (level == 0), top + 0.044, "cab", "")
    slab(p, a - 0.010, b - 0.010, c + 0.010, d + 0.010, top + 0.044, top + 0.051, "house", "steel", PALE)
    if level == 0:
        for k, high in enumerate((0.10, 0.065)):
            strut(p, (c - 0.012, d - 0.012 - k * 0.03, top + 0.05), (c - 0.012, d - 0.012 - k * 0.03, top + 0.05 + high), 0.007, "steel")


def gate(p, level, x0, x1, y):
    """Canopy over the lanes of the gate, with booths and barriers."""
    p.at()
    z, h, n = QUAY + 0.080, 0.036, 4
    slab(p, x0, y - h, x1, y + h, z, z + 0.014, "house", "steel", PALE)
    for k in range(n):
        x = x0 + 0.014 + (x1 - x0 - 0.028) * k / (n - 1)
        if level == 0 or k in (0, n - 1):
            strut(p, (x, y, QUAY), (x, y, z), 0.012, "steel")
        if level:
            continue
        slab(p, x - 0.013, y - 0.055, x + 0.013, y + 0.055, QUAY, QUAY + 0.006, "hazard", "deck")  # island
        if k < n - 1:
            end = (0.080, 0.024) if k != 1 else (0.022, 0.078)
            strut(p, (x, y - 0.045, QUAY + 0.012), (x + end[0], y - 0.045, QUAY + end[1]), 0.008, "hazard")
            slab(p, x - 0.011, y + 0.008, x + 0.011, y + 0.036, QUAY + 0.006, QUAY + 0.026, "house", "", WHITE)
            slab(p, x - 0.011, y + 0.008, x + 0.011, y + 0.036, QUAY + 0.026, QUAY + 0.048, "cab", "steel")
            slab(p, x + 0.030, y - h - 0.004, x + 0.075, y - h, z + 0.002, z + 0.012, "lamp", sides="f")


def reefers(p, level, xs, y, tiers=(2, 2, 2, 1, 2)):
    """Refrigerated containers plugged into a steel rack behind them."""
    p.at()
    front, back, w, a, b = y - LONG / 2, y + LONG / 2, WIDE / 2, xs[0] - WIDE / 2, xs[-1] + WIDE / 2
    if level:
        return slab(p, a, front, b, back, QUAY, QUAY + 2 * HIGH, "house", rows=WHITE)
    for i, x in enumerate(xs):
        for t in range(tiers[i]):
            z, last = QUAY + t * HIGH, t == tiers[i] - 1
            sides = "f" + "l" * (i == 0 or tiers[i - 1] <= t) + "r" * (i == len(xs) - 1 or tiers[i + 1] <= t)
            slab(p, x - w, front, x + w, back, z, z + HIGH, "house", None if last else "", (0.56, 0.72), sides, 0.13 * i)
            p.quad([(x + e * w * 0.8, front - 0.003, z + h) for e, h in ((-1, 0.006), (1, 0.006), (1, HIGH - 0.006), (-1, HIGH - 0.006))], "stained", 0.04, 0.1 * i)
            disc(p, x, front - 0.006, z + 0.030, 0.012, 6, "dark", "Y")
    for k in (1, 2):  # platforms with rails
        z = QUAY + k * HIGH
        slab(p, a, back + 0.004, b, back + 0.026, z - 0.005, z, "steel")
        strut(p, (a, back + 0.024, z + 0.022), (b, back + 0.024, z + 0.022), 0.007, "ochre")
    for k in range(4):
        x = a + 0.004 + (b - a - 0.008) * k / 3
        strut(p, (x, back + 0.024, QUAY), (x, back + 0.024, QUAY + 2 * HIGH + 0.022), 0.008, "ochre")


def fence(p, a, b, step=0.30, high=0.034):
    """Posts and two rails from a to b."""
    n = max(round(math.dist(a, b) / step), 1)
    for h in (0.5, 1):
        strut(p, (*a, QUAY + high * h), (*b, QUAY + high * h), 0.0065, "steel")
    for k in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
        strut(p, (x, y, QUAY), (x, y, QUAY + high + 0.004), 0.008, "steel")


def car(p, x, y, strip, turn=0):
    p.at(x, y, QUAY, turn)
    slab(p, -0.013, -0.030, 0.013, 0.030, 0.003, 0.013, strip, rows=(0.15, 0.85))
    picture_box(p, -0.011, -0.012, 0.011, 0.022, 0.013, 0.022, "cab", 32, 6, strip, 0.003)
    p.at()


# Ship

FEEDER = ((0, 0.80, 0.015, 0.46), (0.05, 0.94, 0.07, 0.78), (0.17, 1, 0.20, 0.98), (0.66, 1, 0.63, 1), (0.80, 0.88, 0.76, 0.66), (0.91, 0.58, 0.87, 0.27), (1, 0.012, 0.955, 0.008))
BAYS = (0.325, 0.123, -0.079, -0.281, -0.483)
CELLS = (-0.0735, -0.0245, 0.0245, 0.0735)


def container_ship(p, level, x, y, rng):
    """Cellular ship with its bridge three quarters aft; the bay before the last stands open."""
    p.at(x, y)
    shaped_hull(p, level, 1.50, 0.215, 0.105, "hull", "stained", FEEDER, 0.040, 0.018, (4, 6) if level == 0 else (9, 0), draught=-0.10)
    if level == 2:
        slab(p, -0.092, 0.44, 0.092, 0.55, 0.10, 0.31, "house", "steel")
        for c0, c1, high, kind in ((0.02, 0.42, 0.26, 1), (-0.18, 0.01, 0.21, 0), (-0.576, -0.39, 0.22, 2)):
            half = 0.098 if c0 > -0.5 else 0.048
            slab(p, -half, c0, half, c1, 0.10, high, BOXES[kind], BOXES[(kind + 2) % 5])
        return p.at()
    hatch = 0.120
    slab(p, -0.0995, -0.376, 0.0995, 0.420, 0.100, hatch, "stained", "steel")  # hatch coamings
    slab(p, -0.050, -0.580, 0.050, -0.388, 0.106, hatch + 0.006, "stained", "steel")
    kinds = rng.choice(6, (5, 4, 4), p=SHARES)
    stacks(p, CELLS, BAYS[:3], ((3, 2, 3, 2), (2, 3, 1, 3), (3, 3, 2, 2)), kinds, hatch, ((1, 1), (2, 2)) if level == 0 else (), level > 0)
    stacks(p, CELLS[1:3], BAYS[4:], ((2, 1),), kinds[4:], hatch + 0.006)

    # house, bridge, funnel
    deck, storey, floors, y0, y1 = 0.104, 0.038, 5, 0.434, 0.520
    z = deck + floors * storey
    if level:
        slab(p, -0.088, y0, 0.088, y1, deck, z, "house", "steel")
    else:
        for k in range(floors):
            slab(p, -0.088, y0, 0.088, y1, z - (k + 1) * storey, z - k * storey, "house", "" if k else "steel", offset=0.15 * k)
        for k in (2, 4):
            slab(p, -0.095, y0 + 0.010, 0.095, y1 + 0.010, deck + k * storey - 0.002, deck + k * storey + 0.003, "steel")
    slab(p, -0.1065, y0 - 0.008, 0.1065, y0 + 0.030, z - 0.004, z + 0.010, "house", "steel", WHITE)  # wings
    slab(p, -0.074, y0 - 0.006, 0.074, y0 + 0.050, z, z + 0.032, "cab" if level == 0 else "house", "steel")
    slab(p, -0.034, y1 - 0.002, 0.034, 0.566, deck, z + 0.018, "house", "", WHITE)
    slab(p, -0.026, y1 - 0.004, 0.026, 0.562, z + 0.017, z + 0.052, "ochre", "dark")
    if level:
        lane(p, -0.096, -0.371, 0.096, -0.191, hatch + 0.004, "dark")
        slab(p, -0.096, 0.587, 0.096, 0.680, 0.110, 0.180, "box_green")
        return p.at()
    lane(p, -0.034, y1 - 0.002, 0.034, 0.566, z + 0.018, "steel")
    slab(p, -0.0275, y1 - 0.0055, 0.0275, 0.5635, z + 0.028, z + 0.040, "hull_red", "", (0.43, 0.58))  # band of the funnel
    slab(p, -0.080, y0 - 0.010, 0.080, y0 + 0.054, z + 0.031, z + 0.036, "house", "steel", PALE)
    strut(p, (0, y0 + 0.030, z + 0.034), (0, y0 + 0.030, z + 0.088), 0.010, "steel", 0.007)
    slab(p, -0.024, y0 + 0.021, 0.024, y0 + 0.028, z + 0.064, z + 0.071, "house", "steel", WHITE)  # radar
    up = deck + 2 * storey
    for s in (-1, 1):
        small_boat(p, s * 0.0985, y0 + 0.055, up + 0.006, 0.060, 0.018, 0.016, "hull_red")
    for i, c in enumerate(CELLS):  # 20-foot boxes on the poop
        for t in range((2, 1, 1, 2)[i]):
            container(p, c, 0.633, 0.110 + t * HIGH, (i * 2 + t) % 6, i + t, LONG / 2)
    for c in (0.427, 0.224, 0.022, -0.180):  # lashing bridges
        for s in (-0.102, 0.102):
            strut(p, (s, c, 0.102), (s, c, hatch + 0.074), 0.008, "steel")
        slab(p, -0.104, c - 0.005, 0.104, c + 0.005, hatch + 0.068, hatch + 0.075, "steel")
    fore, aft = -0.371, -0.196  # open hold with cell guides
    lane(p, -0.096, fore, 0.096, aft, hatch + 0.004, "dark")
    for i in (0, 3):
        container(p, CELLS[i], (fore + aft) / 2, hatch - 0.036, (i + 2) % 6, i, 0.164)
    for c in (-0.049, 0, 0.049):
        for e in (fore, aft):
            strut(p, (c, e, hatch - 0.002), (c, e, hatch + 0.030), 0.008, "ochre")
    slab(p, -0.020, -0.632, 0.020, -0.604, 0.110, 0.139, "dark")  # windlass, foremast
    strut(p, (0, -0.596, 0.110), (0, -0.596, 0.225), 0.011, "ochre", 0.007)
    p.at()


def harbour_tug(p, level, x, y, turn=0):
    """Tug of the 1970s: wide wheelhouse with windows all round, two slim funnels, tyres along the sides."""
    p.at(x, y, 0, turn)
    shaped_hull(p, level, 0.27, 0.088, 0.044, "hull_red", "box_green", TUG, 0.030, 0.012, (0, 5) if level == 0 else (9, 0))
    slab(p, -0.027, -0.070, 0.027, 0.030, 0.030, 0.068, "house", "steel", offset=0.02)
    if level == 2:
        slab(p, -0.018, -0.050, 0.018, -0.005, 0.068, 0.100, "house", "steel")
        return p.at()
    slab(p, -0.021, -0.058, 0.021, -0.014, 0.068, 0.076, "house", "", WHITE)
    slab(p, -0.022, -0.060, 0.022, -0.013, 0.076, 0.094, "cab", "")
    slab(p, -0.025, -0.064, 0.025, -0.009, 0.094, 0.099, "house", "steel", PALE)
    for s in (-1, 1) if level == 0 else ():
        slab(p, s * 0.018 - 0.006, 0.004, s * 0.018 + 0.006, 0.020, 0.068, 0.106, "ochre", "dark")
        for k, c in enumerate((-0.045, 0.0, 0.045)):
            disc(p, s * 0.0465, c, 0.028, 0.012, 6, "tyres", "x" if s > 0 else "X", (k, 40))
    if level == 0:
        strut(p, (0, -0.030, 0.098), (0, -0.030, 0.165), 0.009, "ochre", 0.007)
        strut(p, (-0.016, -0.030, 0.140), (0.016, -0.030, 0.140), 0.007, "ochre")
        slab(p, -0.013, 0.052, 0.013, 0.074, 0.028, 0.048, "dark")  # towing winch
    p.at()


# The quay

LANES = (  # left edge, strip, rows
    (-0.488, "deck", (0.1, 0.25)), (-0.472, "rail", (0, 1)), (-0.402, "deck", (0.55, 0.80)), (-0.364, "asphalt", (0, 1)), (-0.300, "asphalt", (0.15, 1)),
    (-0.215, "asphalt", (0.15, 0.9)), (-0.130, "asphalt", (0.15, 1)), (-0.048, "deck", (0.55, 0.80)), (-0.010, "deck", (0.02, 0.48)),
    (0.043, "asphalt", (0, 1)), (0.104, "asphalt", (0, 1)), (0.165, "asphalt", (0, 1)), (0.227, "deck", (0.1, 0.25)), (0.258, None, None))


def quay(p, level, x0, x1, long):
    low, edge = -0.03, 0.012
    slab(p, x0, -long, x1, 0, low, QUAY, "quay", "")
    if level == 2:
        slab(p, x0, -long, x1, 0, DEEP, low, "dark", "")
        return lane(p, x0, -long, x1, 0, QUAY, "deck")
    p.panel([(x0, -long, low), (x0, 0, low), (x1, 0, low), (x1, -long, low)], "dark")
    slab(p, x0 + 0.05, -long + 0.05, x1 - 0.05, -0.02, DEEP, low + 0.002, "dark", "")
    for k in range(4 if level == 0 else 0):
        y = -long + 0.03 + (long - 0.08) * k / 3
        for x in (x0 + 0.025, x1 - 0.025):
            strut(p, (x, y, DEEP), (x, y, low), 0.036, "deck")
    front = -long + edge
    for k, ((s, strip, rows), (t, *_)) in enumerate(zip(LANES, LANES[1:])):
        lane(p, s, front, t, 0, QUAY, strip, rows, k * 0.13)
    kerb = QUAY + (0.005 if level == 0 else 0.0)
    for c, d, e, f in ((x0, front, x0 + edge, 0), (x1 - edge, front, x1, 0), (x0, -long, x1, front)):
        slab(p, c, d, e, f, QUAY, kerb, "quay", None, (0, 0.15), "frbl" if level == 0 else "")
    if level:
        return
    for x in (0.025, 0.245):  # crane rails
        lane(p, x - 0.008, front + 0.03, x + 0.008, -0.34, QUAY + 0.003, "dark")
        slab(p, x - 0.003, front + 0.03, x + 0.003, -0.34, QUAY + 0.003, QUAY + 0.007, "steel", sides="rl")
        slab(p, x - 0.009, front + 0.024, x + 0.009, front + 0.036, QUAY, QUAY + 0.024, "hazard")
    mark = QUAY + 0.004
    for x in (-0.3045, -0.0395):  # yellow edge of the stacks
        for a, b in ((-1.280, -0.502), (-2.160, -1.382)):
            lane(p, x - 0.0035, a, x + 0.0035, b, mark, "ochre", (0.2, 0.5))
    for y in (-1.300, -1.362, -2.180):  # cross roads
        lane(p, -0.360, y - 0.0035, -0.012, y + 0.0035, mark, "house", PALE)
    for k in range(4):  # zebra by the offices
        lane(p, -0.170, -0.260 + k * 0.018, -0.135, -0.251 + k * 0.018, mark, "house", PALE)


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x0, x1 = 2.40, -0.50, 0.27
    rng = np.random.default_rng(1976)
    quay(p, level, x0, x1, long)

    # five rows of stacks, two blocks of four bays, with a lorry lane below the gantries
    xs = [-0.2735 + 0.0515 * i for i in range(5)]
    ys = [-0.600 - 0.194 * k - 0.104 * (k > 3) for k in range(8)]
    tiers = ((2, 3, 3, 1, 2), (3, 4, 2, 3, 1), (1, 3, 4, 4, 3), (2, 0, 2, 3, 4), (4, 3, 3, 1, 2), (3, 4, 2, 0, 3), (2, 2, 4, 3, 4), (1, 2, 3, 2, 1))
    if level < 2:
        kinds = rng.choice(6, (8, 5, 4), p=SHARES)
        for part in (slice(0, 4), slice(4, 8)):
            stacks(p, xs, ys[part], tiers[part], kinds[part], QUAY, ((0, 3), (1, 0), (3, 4), (2, 1)) if level == 0 else ())
    else:
        for k in range(0, 8, 2):
            for j, (a, b) in enumerate(((0, 2), (3, 4))):
                high = np.mean([tiers[r][i] for r in (k, k + 1) for i in range(a, b + 1)])
                kind = (k + j * 3) % 5
                slab(p, xs[a] - WIDE / 2, ys[k + 1] - LONG / 2, xs[b] + WIDE / 2, ys[k] + LONG / 2, QUAY, QUAY + high * HIGH, BOXES[kind], BOXES[(kind + 2) % 5])
    yard_gantry(p, level, -0.384, -0.028, -0.780, "steel", 0.155, 0.150, 0)
    yard_gantry(p, level, -0.384, -0.028, -1.790, "steel", 0.60, 0.050)

    for y, lift, trolley, hang, load in ((-0.790, 45, 0.02, 0.05, None), (-1.157, 0, 0.055, 0.215, 1), (-1.561, 0, 0.255, 0.120, 0)):
        gantry_crane(p, level, 0.125, y, "ochre", lift, trolley, hang, load)

    # railway
    if level < 2:
        diesel(p, level, -0.437, -0.330)
        for k, loads in enumerate(((1,), (0, 3), (2,), (None,), (4,), (3, 1), (0,))):
            flat_wagon(p, level, -0.437, -0.560 - 0.208 * k, loads)
    if level == 1:
        slab(p, -0.462, -1.91, -0.412, -0.45, QUAY, QUAY + 0.026, "box_red")
    elif level:
        for a, b, strip in ((-1.91, -1.08, "box_red"), (-1.05, -0.21, "box_blue")):
            slab(p, -0.462, a, -0.412, b, QUAY, QUAY + 0.072, strip)

    # land side
    control_building(p, level, -0.375, -0.205, -0.185, -0.050)
    if level < 2:
        gate(p, level, -0.115, 0.235, -0.115)
    reefers(p, level, xs, -0.405)
    for x, y, turn, strip, load, short in ((0.060, -0.135, 180, "box_red", 2, False), (-0.047, -0.146, 0, "box_blue", 4, False), (0.180, -1.169, 0, "box_red", None, False), (0.074, -1.640, 0, "box_blue", 3, True), (-0.332, -1.110, 0, "box_green", 1, False))[:5 - level]:
        semi_lorry(p, level, x, y, turn, strip, load, short)
    for x, y in ((-0.478, -0.150), (-0.165, -1.331), (-0.476, -2.330), (-0.010, -2.350)):
        high_mast(p, level, x, y)
    if level == 0:
        straddle_carrier(p, -0.315, -2.285, 4)
        reach_stacker(p, -0.130, -2.285, -90)
        fence(p, (-0.494, -2.385), (-0.494, -0.006))
        fence(p, (-0.400, -0.008), (-0.130, -0.008), 0.135)
        for k, strip in enumerate(("box_red", "box_grey")):
            car(p, -0.350 + k * 0.045, -0.248, strip)
        for k in range(4):
            y = -long + 0.15 + k * 0.62
            bollard(p, level, x1 - 0.007, y, QUAY + 0.004, 0.0070)
            fender(p, x1, y + 0.10, "r", 0.030)
        for x in (-0.30, 0.05):
            fender(p, x, -long, "f", 0.030)
        for x, y, face in ((x1, -0.44, "r"), (x1, -1.90, "r"), (x0, -1.20, "l"), (-0.12, -long, "f")):
            quay_ladder(p, x, y, face)

    container_ship(q, level, 0.405, -1.28, rng)
    harbour_tug(q, level, 0.365, -0.250, 4)
    return p, q
