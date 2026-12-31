"""The model port_centre_africa, built by tools/3d/waterfront.py: the town side of the ports of Africa.

build(1) is the large one (three finger piers), build(2) the small one (one pier), in map units like the piers.
Measured on african_port_centerpiece_01 and _02 (no scale in their .asset) and on the locators in ports.txt:
  - a pier's landward end (0.51 either way at most) lies exactly on the sea edge at
    x -2.0, y -1.642;  x 0, y -1.5;  x 2.0, y -1.5, so nothing of ours goes further out there
  - level ground ends at y -0.50, but for a tongue with the road into town, 1.0 wide, that goes to y 0.50
Where no pier lands, the edge steps back for a slip on which surf boats and pirogues lie: vanilla has quay there.
What tells this port from the others: pyramids of groundnut sacks, cotton bales, tropical logs, rusty iron roofs with
their gables to the sea, an office behind verandas, a port authority of the 1960s with sun breaks, market shades, palms.
"""
from docks import *
from models.port_docks import (slab, lane, picture_box, roll, strut, disc, pitched, hipped, plain_roof, cells, sacks, ventilator,
                               quay_crane, lorry_1950, lighter, signal_mast)
from models.port_container import high_mast
from models.port_fishing import tilted, open_boat
from models.port_centre_europe import Site, apron, door, edge_fittings, oil_tank, tank_farm, pipes, train, RAIL, ROAD, BACK, LAND

SLIP, HEAD = -1.60, -1.14  # foot and head of the boat slip
EDGES = {1: ((-2.51, -1.485, -1.642), (-1.485, -0.52, HEAD), (-0.52, 0.52, -1.50), (0.52, 1.48, -1.642), (1.48, 2.51, -1.50)),
         2: ((-1.50, -0.52, -1.642), (-0.52, 0.52, -1.50), (0.52, 1.50, HEAD))}
AVENUE = (-0.09, 0.09)
PALE, WHITE, PLAIN, FLAT = (0.70, 0.77), (0.58, 0.67), (0.15, 0.85), (0.30, 0.64)  # plain bands of house (two), box_*, deck
JUTE = (0.06, 0.78)  # the sacks of the strip pallets without the slats below them


def under(p, x0, y0, x1, y1, z, strip="dark"):
    """Level face that looks down: ceilings of roofs that stand on posts."""
    p.panel([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], strip)


# Goods

def pyramid(p, level, x, y, half, high, cover=None, first=0):
    """Groundnut sacks piled up in steps; cover is the strip of a tarpaulin over the upper part."""
    p.at(x, y, QUAY)
    n = (7, 3, 1)[level]

    def side(a, b, c, d, k):  # two pictures of the strip next to each other show jute sacks, the others mixed cartons
        p.quad([a, b, c, d], "pallets", 2 / 20, (3 + 4 * (k % 4)) / 20, JUTE)

    if level == 2:
        ring = [(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)]
        t = half * 0.16  # a plain pyramid
        top = [(-t, -t, high), (t, -t, high), (t, t, high), (-t, t, high)]
        for k in range(4):
            j = (k + 1) % 4
            if cover:
                p.quad([ring[k], ring[j], top[j], top[k]], cover, 0.08, 0.012, PLAIN)
            else:
                side(ring[k], ring[j], top[j], top[k], first + k)
        side(*top, first)
        return p.at()
    hem = 0.42  # share of the height where the tarpaulin starts
    for i in range(n):
        h, z0, z1 = half * (1 - 0.84 * i / (n - 1)), high * i / n, high * (i + 1) / n
        if cover and i / n > hem:
            break
        g = max(h - half * 0.84 / (n - 1) * (0.6 if level == 0 else 0.85), half * 0.05)  # the layers lean inwards, which leaves a narrow ledge
        low, top = ([(-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z)] for e, z in ((h, z0), (g, z1)))
        for k in range(4):
            j = (k + 1) % 4
            side(low[k], low[j], top[j], top[k], i + k + first)
        side(*top, i)
    if cover:
        z0, g, t = high * hem, half * (1 - 0.84 * hem) * 1.10, half * 0.20
        low, top = ([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)] for s, z in ((g, z0), (t, high)))
        for k in range(4):
            j = (k + 1) % 4
            p.quad([low[k], low[j], top[j], top[k]], cover, 0.08, 0.012, PLAIN)
        p.panel(top, cover, 0, PLAIN)
    p.at()


def bales(p, level, x, y, columns, rows, tiers=2, first=0):
    """Pressed cotton bales in jute straps, x and y being the left front corner."""
    if level == 2:
        return
    p.at(x, y, QUAY)
    w, d, h = 0.074, 0.052, 0.036
    if level == 1:
        # the pale sacks of pallets: from afar their joints pass for those between bales, plain white would glare
        a, b, z = w * columns - 0.008, d * rows - 0.006, h * tiers
        low, top = ([(0, 0, e), (a, 0, e), (a, b, e), (0, b, e)] for e in (0, z))
        for k in range(4):
            j = (k + 1) % 4
            p.quad([low[k], low[j], top[j], top[k]], "pallets", 1 / 20, 4 * k / 20, JUTE)
        p.quad(top, "pallets", 1 / 20, 0.2, JUTE)
        return p.at()
    base = h * (tiers - 1)
    slab(p, 0, 0, w * columns - 0.008, d * rows - 0.006, 0, base, "house", rows=WHITE)
    for i in range(columns):
        for k in range(rows):
            if (3 * i + 2 * k + first) % 4:
                e = 0.003 * (k % 2)
                slab(p, i * w + e, k * d, (i + 1) * w - 0.008 + e, (k + 1) * d - 0.006, base, base + h, "house", None, WHITE, offset=0.13 * i)
        for f in (0.018, 0.044):  # straps down the front
            x, z = i * w + f, base + h * 0.9 * ((3 * i + first) % 4 > 0)
            p.panel([(x, -0.001, 0), (x + 0.006, -0.001, 0), (x + 0.006, -0.001, z), (x, -0.001, z)], "crate", 0.012, (0.35, 0.6))
    p.at()


def logs(p, level, x, y, count=4, long=0.30, r=0.024, turn=0):
    """Pile of tropical hardwood logs along y, count of them in the lowest layer."""
    p.at(x, y, QUAY, turn)
    n = (6, 4, 3)[level]
    layers = 3 if count > 3 else 2
    w, v, h = count * r, (count - layers + 1) * r, (0.28 + 1.72 * layers) * r
    ends = [(-w, 0), (w, 0), (v, h), (-v, h)]
    if level:  # one face for all the ends on the land side
        p.face([(a, long / 2, e) for a, e in ends[::-1]], [p.sheet.uv("crate", 0.012 + 0.01 * k, 0.5) for k in range(4)])
    if level == 2:
        for (a, e), (b, f) in zip(ends[1:], ends[2:] + ends[:1]):
            p.panel([(a, -long / 2, e), (a, long / 2, e), (b, long / 2, f), (b, -long / 2, f)], "timber", 0, (0.3, 1))
        p.face([(a, -long / 2, e) for a, e in ends], [p.sheet.uv("crate", 0.012 + 0.01 * k, 0.5) for k in range(4)])
        return p.at()
    for t in range(layers):
        for k in range(count - t):
            q = r * (1 - 0.10 * ((k * 2 + t) % 3))
            s, a = 0.012 * ((k + 2 * t) % 3 - 1) * (level == 0), (k - (count - t - 1) / 2) * r * 2.02
            roll(p, (a, s - long / 2, q + t * r * 1.72), (a, s + long / 2, q + t * r * 1.72), q, n, "timber", caps="ab" if level == 0 else "a", cap="crate", around=0.35, phase=0.4 * k)
    p.at()


def drums(p, level, x, y, wide, deep, tiers=1, turn=0):
    """Block of palm oil drums."""
    if level == 2:
        return
    p.at(x, y, QUAY, turn)
    for t in range(tiers if level == 0 else 1):
        e = 0.012 * t
        slab(p, -wide / 2 + e, -deep / 2 + e, wide / 2 - e, deep / 2 - e, t * 0.030, (t + 1) * 0.030 if level == 0 else tiers * 0.030, "drums", "drums", offset=0.11 * t)
    p.at()


# Boats

HULLS = (("hull_red", (0.43, 0.58)), ("hull_blue", (0.18, 0.33)), ("ochre", (0.2, 0.8)), ("green", (0.2, 0.8)), ("house", WHITE))


def pirogue(p, level, x=0, y=0, turn=0, paint=0, long=0.27, wide=0.044, high=0.024):
    """Long sea-going canoe with raised painted ends, bow at -y, keel at z = 0 less 0.010."""
    p.at(x, y, 0, turn)
    rows = ((-1, 0.06, 0.030), (-0.62, 0.70, 0.006), (0, 1, 0), (0.62, 0.74, 0.004), (1, 0.10, 0.022))
    if level:
        rows = (rows[0], rows[2], rows[4])
    (strip, band), (trim, edge), uv = HULLS[paint % 5], HULLS[(paint + 2) % 5], p.sheet.uv
    for (ta, wa, za), (tb, wb, zb) in zip(rows, rows[1:]):
        ya, yb, wa, wb = ta * long / 2, tb * long / 2, wa * wide / 2, wb * wide / 2
        za, zb = high + za, high + zb
        parts = ((1, 0.62, trim, edge), (0.62, 0, strip, band)) if level == 0 else ((1, 0, strip, band),)
        for f, g, name, (t0, t1) in parts:
            for s in (1, -1):
                ring = [(ya, wa, za, g), (yb, wb, zb, g), (yb, wb, zb, f), (ya, wa, za, f)]
                points = [(s * w * (0.45 + 0.55 * h), v * (0.93 + 0.07 * h), z * h - 0.010 * (1 - h)) for v, w, z, h in ring]
                marks = [uv(name, 0.25 + q[0] * 0.5, t) for q, t in zip(ring, (t1, t1, t0, t0))]
                p.face(points if s > 0 else points[::-1], marks if s > 0 else marks[::-1])
        p.panel([(-wa, ya, za - 0.001), (wa, ya, za - 0.001), (wb, yb, zb - 0.001), (-wb, yb, zb - 0.001)], "dark" if level == 0 else "timber")  # shut at the rim: the dark reads as depth
    if level == 0:
        for f in (-0.30, 0.25):  # thwarts
            lane(p, -wide * 0.44, f * long / 2 - 0.004, wide * 0.44, f * long / 2 + 0.004, high + 0.0015, "timber", (0.3, 1))
    p.at()


def slipway(p, level, x0, x1, boats):
    """Concrete slip from the quay into the water; boats: (kind, x, y, turn, paint) lying on it."""
    p.at()
    foot, uv = -0.060, p.sheet.uv
    slope = math.atan2(QUAY - foot, HEAD - SLIP)
    n = 2 if level == 0 else 1
    for k in range(n):
        a, b = (x0 + (x1 - x0) * (k + i) / n for i in (0, 1))
        p.panel([(b, SLIP, foot), (b, HEAD, QUAY), (a, HEAD, QUAY), (a, SLIP, foot)], "deck", 0.3 * k, FLAT)
    for x, s in ((x0, -1), (x1, 1)):
        ring = [(x, SLIP, DEEP), (x, HEAD, DEEP), (x, HEAD, QUAY), (x, SLIP, foot)]
        p.face(ring if s > 0 else ring[::-1], [uv("deck", q[1] * 0.4, 0.6 - q[2]) for q in (ring if s > 0 else ring[::-1])])
    p.panel([(x0, SLIP, DEEP), (x1, SLIP, DEEP), (x1, SLIP, foot), (x0, SLIP, foot)], "dark")
    if level == 0:
        for f in (0.30, 0.52, 0.74, 0.95):  # rollers
            y, z = SLIP + (HEAD - SLIP) * f, foot + (QUAY - foot) * f + 0.003
            strut(p, (x0 + 0.03, y, z), (x1 - 0.03, y, z), 0.009, "timber")

    def draw(t):
        for kind, x, y, turn, paint in boats:
            if kind == "pirogue":
                pirogue(t, level, x, y, turn, paint)
            else:
                open_boat(t, level, x, y, turn, paint, "net" if paint == "house" else None, 0.17, 0.056)
    if level < 2:  # they lie on the rollers, whose upper side is 0.012 above the concrete
        tilted(p, SLIP - 0.012 * math.sin(slope), foot + 0.013 * math.cos(slope), slope, draw)


# Green and market

def palm(p, level, x, y, high=0.22, seed=0, reach=0.095):
    """Coconut palm with a leaning trunk; its leaves have both sides."""
    p.at(x, y, QUAY, 67 * seed)
    lean, uv = 0.12 * high * (1 + seed % 3), p.sheet.uv
    top = (lean, 0, high)
    if level == 0:
        strut(p, (0, 0, 0), (lean * 0.35, 0, high * 0.55), 0.016, "timber", 0.012)
        strut(p, (lean * 0.35, 0, high * 0.55), top, 0.012, "timber", 0.010)
    else:
        strut(p, (0, 0, 0), top, 0.015, "timber", 0.011)
    n = (9, 5, 4)[level]
    for k in range(n):
        a = 2 * math.pi * (k + 0.3 * (k % 2)) / n
        c, s, r = math.cos(a), math.sin(a), reach * (1 - 0.16 * (k % 3 == 1))
        up = 0.030 if k % 2 else 0.016
        w = 0.022 if level == 0 else 0.032
        mid = (r * 0.5, high + up)
        tip = (r, high - 0.022 - 0.012 * (k % 2))

        def at(out, side, z):
            return (lean + c * out - s * side, s * out + c * side, z)
        left, right, root, end = at(mid[0], w, mid[1] - 0.008), at(mid[0], -w, mid[1] - 0.008), (*top[:2], high), at(tip[0], 0, tip[1])
        shade = 0.012 + 0.1 * (k % 5)
        for a0, b0, c0, d0 in ((root, right, end, left), (root, left, end, right)):
            drop = 0.0008 if (a0, b0) == (root, left) else 0.0
            p.face([(q[0], q[1], q[2] - drop) for q in (a0, b0, c0, d0)], [uv("box_green", shade + u, t) for u, t in ((0, 0.5), (0.02, 0.2), (0.05, 0.5), (0.02, 0.8))])
    p.at()


def shade_roof(p, level, x, y, strip, size=0.034, high=0.060, goods=0):
    """Market stall below a square shade."""
    if level == 2:
        return
    p.at(x, y, QUAY, 9 * ((goods * 5) % 7) - 25)
    ring = [(-size, -size, high), (size, -size, high), (size, size, high), (-size, size, high)]
    uv = p.sheet.uv
    for k in range(4):
        a, b = ring[k], ring[(k + 1) % 4]
        marks = [uv(strip, 0.012 + 0.02 * k, 0.8), uv(strip, 0.030 + 0.02 * k, 0.8), uv(strip, 0.021 + 0.02 * k, 0.3)]
        p.face([a, b, (0, 0, high + 0.018)], marks)
        if level == 0:
            p.face([(b[0], b[1], high - 0.001), (a[0], a[1], high - 0.001), (0, 0, high + 0.017)], marks)
    if level == 0:
        strut(p, (0, 0, 0), (0, 0, high + 0.014), 0.006, "timber")
        picture_box(p, -size * 0.8, -size * 0.75, size * 0.75, size * 0.1, 0, 0.020, "fish", 32, 4 * goods % 28, None)
        slab(p, -size * 0.3, size * 0.3, size * 0.6, size * 0.8, 0, 0.012, "rope", rows=(0.2, 0.8))
    p.at()


# Buildings

def open_shed(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, high=0.105, rise=0.085, roof="roof"):
    """Wide iron roof on posts above a raised floor, its ridge along x; cotton waits below it."""
    p.at()
    z = QUAY + high
    slab(p, x0 + 0.015, y0 + 0.02, x1 - 0.015, y1, QUAY, QUAY + 0.016, "quay", "deck", (0, 0.5), "frbl" if level < 2 else "")
    m, h = (y0 + y1) / 2, (y1 - y0) / 2
    p.panel([(x0, m + h * 0.92, z), (x1, m + h * 0.92, z), (x1, m + h * 0.92, QUAY), (x0, m + h * 0.92, QUAY)][2:] + [(x0, m + h * 0.92, z), (x1, m + h * 0.92, z)], "iron") if level == 2 else None
    hipped(p, x0, y0 - 0.012, x1, y1 + 0.012, z, z + rise, roof, 0.012)
    if level == 2:
        slab(p, x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.02, QUAY, z, "iron", "")
        return
    w, a, b = 0.034, x0 + 0.19, x1 - 0.19  # raised ridge that lets the heat out
    slab(p, a, m - w, b, m + w, z + rise - 0.030, z + rise + 0.012, "iron", "")
    hipped(p, a, m - w, b, m + w, z + rise + 0.012, z + rise + 0.036, roof, 0.012)
    n = max(round((x1 - x0) / 0.13), 2)
    for k in range(n + 1) if level == 0 else (0, n // 2, n):
        x = x0 + 0.018 + (x1 - x0 - 0.036) * k / n
        for y in (y0 + 0.024, y1 - 0.008):
            strut(p, (x, y, QUAY + 0.014), (x, y, z), 0.011 if level == 0 else 0.016, "timber")
    if level == 0:
        under(p, x0 - 0.01, y0 - 0.02, x1 + 0.01, y1 + 0.02, z - 0.001)
    # goods below, in blocks: only their front and ends show under the eaves
    for k in range(3):
        a, b = (x0 + 0.05 + (x1 - x0 - 0.10) * (k + e) / 3 for e in (0.04, 0.92))
        strip, rows = (("house", WHITE), ("pallets", JUTE), ("house", WHITE))[k]
        if level == 0:
            for t in range(2):
                slab(p, a + 0.012 * t, y0 + 0.055 + 0.012 * t, b - 0.02 * t, y1 - 0.03, QUAY + 0.016 + 0.036 * t, QUAY + 0.052 + 0.036 * t, strip, rows=rows, offset=0.1 * k)
        else:
            slab(p, a, y0 + 0.055, b, y1 - 0.03, QUAY + 0.016, QUAY + 0.080, strip, rows=rows)


def gable_sheds(p, level, x0, x1, count=3, y0=BACK, y1=LAND - 0.03, high=0.115, rise=0.075, roofs=("roof", "iron", "roof_grey")):
    """Row of iron sheds with their gables and doors to the sea and a canopy along the front."""
    p.at()
    z, wide = QUAY + high, (x1 - x0) / count
    p.wall_of((x1, y0), (x1, y1), QUAY, z, "shed", 0.3)
    p.wall_of((x0, y1), (x0, y0), QUAY, z, "shed", 0.1)
    for k in range(count):
        a, b = x0 + k * wide, x0 + (k + 1) * wide
        p.wall_of((a, y0), (b, y0), QUAY, z, "iron" if level else "shed", 0.55)
        p.wall_of((b, y1), (a, y1), QUAY, z, "iron", 0.2 * k)
        roof = roofs[k % len(roofs)]
        if roof == "iron":  # no ridge cap or skylights painted on
            m = (a + b) / 2
            for ring in ([(b + 0.002, y0 - 0.014, z), (b + 0.002, y1 + 0.014, z), (m, y1 + 0.014, z + rise), (m, y0 - 0.014, z + rise)],
                         [(a - 0.002, y1 + 0.014, z), (a - 0.002, y0 - 0.014, z), (m, y0 - 0.014, z + rise), (m, y1 + 0.014, z + rise)]):
                p.panel(ring, "iron", 0.3)
            for y, e, f in ((y0, a, b), (y1, b, a)):
                p.face([(e, y, z), (f, y, z), (m, y, z + rise)], [p.sheet.uv("shed", u, t) for u, t in ((0.70, 0.60), (0.72, 0.60), (0.71, 0.36))])
        else:
            pitched(p, a, y0, b, y1, z, z + rise, roof, "iron", 0.002, 0.11 * k, 0.014, plain=level == 0 and k == 0)
        if level == 0:
            m = (a + b) / 2
            p.quad([(m - 0.028, y0 - 0.002, z + 0.006), (m + 0.028, y0 - 0.002, z + 0.006), (m + 0.028, y0 - 0.002, z + 0.030), (m - 0.028, y0 - 0.002, z + 0.030)], "glass", 4 / 64, 0.1 * k)
            door(p, m, y0 - 0.001, 0.078, 0.080)
            ventilator(p, m, y0 + 0.10, z + rise - 0.006, 0.026)
            ventilator(p, m, y1 - 0.08, z + rise - 0.006, 0.026)
    if level == 2:
        return
    top = QUAY + 0.094
    ring = [(x0, y0 - 0.058, top - 0.012), (x1, y0 - 0.058, top - 0.012), (x1, y0, top), (x0, y0, top)]
    p.panel(ring, "roof_grey", 0, (0.76, 0.96))
    if level == 0:
        p.panel([(q[0], q[1], q[2] - 0.001) for q in (ring[1], ring[0], ring[3], ring[2])], "dark")
        for k in range(2 * count + 1):
            x = x0 + 0.006 + (x1 - x0 - 0.012) * k / (2 * count)
            strut(p, (x, y0 - 0.054, QUAY), (x, y0 - 0.054, top - 0.012), 0.008, "timber")


def veranda_office(p, level, x0, y0, x1, y1, storey=0.078):
    """Harbour office of colonial days: two storeys behind verandas on all sides, a big iron roof and a lookout on its ridge."""
    p.at()
    v, z = 0.040, QUAY + 0.014
    a, b, c, d, top = x0 + v, y0 + v, x1 - v, y1 - v, z + 2 * storey
    if level == 2:
        slab(p, x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, QUAY, top, "render", "", offset=2 / 24)
        return hipped(p, x0, y0, x1, y1, top, top + 0.100, "roof", 0.012)
    slab(p, x0, y0, x1, y1, QUAY, z, "quay", "deck", (0, 0.5))
    if level == 0:
        n, m = max(round((c - a) / 0.050), 3), max(round((d - b) / 0.050), 2)
        for i in range(2):
            e, f = z + i * storey, z + (i + 1) * storey
            front = "".join("d" if k == n // 2 or i and k % 2 else "w" for k in range(n))
            cells(p, (a, b), (c, b), e, f, front, i)
            cells(p, (c, b), (c, d), e, f, "wd" * (m // 2) + "w" * (m % 2), i + 2)
            cells(p, (c, d), (a, d), e, f, front, i + 4)
            cells(p, (a, d), (a, b), e, f, "wd" * (m // 2) + "w" * (m % 2), i + 5)
        under(p, x0, y0, x1, y1, z + storey - 0.006)
        under(p, x0 - 0.010, y0 - 0.010, x1 + 0.010, y1 + 0.010, top - 0.001)
    else:
        for i in range(2):
            slab(p, a, b, c, d, z + i * storey, z + (i + 1) * storey, "render", "", offset=2 / 24)
    slab(p, x0, y0, x1, y1, z + storey - 0.005, z + storey + 0.001, "house", "timber", PALE)
    posts = []
    n, m = (6, 4) if level == 0 else (3, 2)
    for k in range(n + 1):
        posts += [(x0 + 0.005 + (x1 - x0 - 0.010) * k / n, y) for y in (y0 + 0.005, y1 - 0.005)]
    for k in range(1, m):
        posts += [(x, y0 + 0.005 + (y1 - y0 - 0.010) * k / m) for x in (x0 + 0.005, x1 - 0.005)]
    for x, y in posts:
        strut(p, (x, y, z), (x, y, top), 0.009 if level == 0 else 0.013, "stained")
    if level == 0:  # balustrade: a low screen seen from both sides below a rail
        h = z + storey
        ring = [(x0 + 0.004, y0 + 0.004), (x1 - 0.004, y0 + 0.004), (x1 - 0.004, y1 - 0.004), (x0 + 0.004, y1 - 0.004)]
        for k in range(4):
            e, f = ring[k], ring[(k + 1) % 4]
            strut(p, (*e, h + 0.026), (*f, h + 0.026), 0.006, "house")
            strut(p, (*e, h + 0.012), (*f, h + 0.012), 0.005, "house")
        x = (x0 + x1) / 2
        for k in range(2):  # steps to the door
            slab(p, x - 0.035, y0 - 0.020 + 0.010 * k, x + 0.035, y0, QUAY, QUAY + 0.005 * (k + 1), "deck", rows=(0.1, 0.3), sides="frl")
    hipped(p, x0, y0, x1, y1, top, top + 0.100, "roof", 0.012)
    m, n, t = (x0 + x1) / 2, (y0 + y1) / 2, 0.026
    slab(p, m - t, n - t, m + t, n + t, top + 0.075, top + 0.120, "cab" if level == 0 else "house", "")
    hipped(p, m - t, n - t - 0.001, m + t, n + t + 0.001, top + 0.120, top + 0.150, "roof", 0.010)
    if level == 0:
        strut(p, (m, n, top + 0.145), (m, n, top + 0.23), 0.006, "steel")


def port_authority(p, level, x0, y0, x1, y1, storeys=5, storey=0.062):
    """Offices of the years after independence: deep sun breaks before glass, a closed stair tower in ochre, tanks on the roof."""
    p.at()
    t, z = x1 - 0.075, QUAY + 0.060
    top = z + (storeys - 1) * storey
    slab(p, t, y0 - 0.012, x1, y1 + 0.006, QUAY, top + 0.052, "box_ochre", "stained", (0.12, 0.13))
    if level == 2:
        slab(p, x0, y0, t, y1, QUAY, top, "deck", "stained", FLAT, "l")
        for a, b, y in ((x0, t, y0), (t, x0, y1)):  # two bands of glass: the windows of render would be blown up
            for z0, z1 in ((QUAY, (QUAY + top) / 2), ((QUAY + top) / 2, top)):
                p.quad([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], "glass", 12 / 64, 0.1)
        return
    e = 0.020  # depth of the grid
    slab(p, x0 + 0.02, y0 + 0.05, t, y1 - 0.02, QUAY, z, "glass" if level == 0 else "render", "", sides="fbl", offset=0.1)  # set back below
    if level == 0:
        under(p, x0, y0, t, y1, z, "deck")
        for k in range(4):
            x = x0 + 0.012 + (t - x0 - 0.03) * k / 3
            for y in (y0 + 0.010, y1 - 0.010):
                strut(p, (x, y, QUAY), (x, y, z), 0.014, "deck")
    for i in range(storeys - 1):
        a, b = z + i * storey, z + (i + 1) * storey
        p.quad([(x0 + e, y0 + e, a), (t, y0 + e, a), (t, y0 + e, b), (x0 + e, y0 + e, b)], "glass", 12 / 64, 0.13 * i)
        p.quad([(t, y1 - e, a), (x0 + e, y1 - e, a), (x0 + e, y1 - e, b), (t, y1 - e, b)], "glass", 12 / 64, 0.13 * i + 0.3)
    wall = [(x0, y1, z), (x0, y0, z), (x0, y0, top), (x0, y1, top)]
    p.quad(wall, "deck", 0.2, 0.05, FLAT)
    for i in range(storeys):  # floor slabs standing out
        h = z + i * storey
        slab(p, x0, y0, t, y1, h - 0.005, h + 0.005, "house", "stained" if i == storeys - 1 else "deck", PALE, "fb")
        if level == 0 and i:
            under(p, x0, y0, t, y0 + e, h - 0.005, "deck")
    n = 9 if level == 0 else 4
    for k in range(n):  # fins
        x = x0 + 0.004 + (t - x0 - 0.008) * k / (n - 1)
        slab(p, x - 0.0025, y0 + 0.001, x + 0.0025, y0 + e, z, top, "house", "", PALE, "frl")
        if level == 0:
            slab(p, x - 0.0025, y1 - e, x + 0.0025, y1 - 0.001, z, top, "house", "", PALE, "rbl")
    slab(p, x0 + 0.05, y0 + 0.07, x0 + 0.13, y1 - 0.07, top + 0.005, top + 0.034, "stained")
    if level == 0:
        strut(p, (x1 - 0.02, y1 - 0.03, top + 0.05), (x1 - 0.02, y1 - 0.03, top + 0.16), 0.007, "steel")
        slab(p, t + 0.012, y0 - 0.0145, x1 - 0.012, y0 - 0.0125, QUAY + 0.06, top + 0.035, "glass", "", (0.0, 0.5), "f")
        roll(p, (x0 + 0.18, y1 - 0.08, top + 0.005), (x0 + 0.18, y1 - 0.08, top + 0.035), 0.017, 7, "dark", cap="dark", around=0.2)


def water_tower(p, level, x, y, high=0.20):
    """Riveted tank on a braced steel frame."""
    p.at(x, y, QUAY)
    w = 0.046
    if level == 2:
        p.bar((0, 0, 0), (0, 0, high), w * 1.6, "lattice")
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if level < 2 else ():
        strut(p, (a * w * 1.15, b * w * 1.15, 0), (a * w, b * w, high), 0.012 if level == 0 else 0.018, "steel")
        if level == 0:
            c, d = (-b, a)  # the corner next to it
            strut(p, (a * w * 1.14, b * w * 1.14, 0.01), (c * w * 1.02, d * w * 1.02, high * 0.92), 0.006, "steel")
    slab(p, -w * 1.35, -w * 1.35, w * 1.35, w * 1.35, high, high + 0.082, "iron", "stained")
    if level == 0:
        under(p, -w * 1.35, -w * 1.35, w * 1.35, w * 1.35, high)
        strut(p, (0, 0, 0), (0, 0, high), 0.014, "stained")
        slab(p, -w * 1.38, -w * 1.38, w * 1.38, w * 1.38, high + 0.036, high + 0.042, "steel", "")
    p.at()


def kiosk(p, level, x0, y0, x1, y1, roof="iron", high=0.066):
    """Small plastered house with a lean-to iron roof: watch, tickets, canteen."""
    p.at()
    if level == 0:
        n, m = max(round((x1 - x0) / 0.055), 2), max(round((y1 - y0) / 0.055), 2)
        for a, b, text in (((x0, y0), (x1, y0), "wd" * n), ((x1, y0), (x1, y1), "wb" * m), ((x1, y1), (x0, y1), "bw" * n), ((x0, y1), (x0, y0), "dw" * m)):
            cells(p, a, b, QUAY, QUAY + high, text[:n if a[1] == b[1] else m], 2)
    else:
        slab(p, x0, y0, x1, y1, QUAY, QUAY + high, "render", "", offset=2 / 24)
    hipped(p, x0, y0, x1, y1, QUAY + high, QUAY + high + 0.040, roof, 0.014)


def derrick(p, level, x, y, turn=0, high=0.40, reach=0.40, colour="ochre", load="crate"):
    """Stiff-leg derrick: a mast held by two raking legs, with a long lattice jib to local -y."""
    p.at(x, y, QUAY, turn)
    lattice = "lattice" if level < 2 else colour
    foot, top = (0, -0.018, 0.045), (0, 0, high)
    a = math.radians(47)
    tip = (0, foot[1] - reach * math.cos(a), foot[2] + reach * math.sin(a))
    p.bar((0, 0, 0), top, 0.034, lattice, width_b=0.026)
    p.bar(foot, tip, 0.036, lattice, width_b=0.018)
    for s in (-1, 1):
        p.bar((s * 0.17, 0.17, 0.012), (0, 0.004, high - 0.012), 0.016 if level < 2 else 0.022, colour)
    if level == 2:
        return p.at()
    strut(p, top, tip, 0.008, "dark")
    for s in (-1, 1):  # sleepers with ballast at the feet of the legs
        slab(p, s * 0.17 - 0.030, 0.14, s * 0.17 + 0.030, 0.20, 0, 0.026, "deck", rows=(0.1, 0.4))
    slab(p, 0.024, 0.045, 0.084, 0.105, 0, 0.050, "iron", "iron")  # winch house
    end = tip[2] - 0.19
    strut(p, tip, (0, tip[1], end), 0.006, "dark")
    picture_box(p, -0.022, tip[1] - 0.018, 0.022, tip[1] + 0.018, end - 0.040, end, "pallets" if load == "sacks" else "crate", 20, 3, "timber")
    if level == 0:
        slab(p, -0.034, -0.034, 0.034, 0.034, 0, 0.012, "deck", rows=(0.1, 0.4))
        for s in (-1, 1):
            strut(p, (s * 0.17, 0.17, 0.018), (0, 0, 0.018), 0.012, colour)
        strut(p, (0.054, 0.045, 0.040), (0.006, 0, high * 0.9), 0.005, "dark")
        roll(p, (tip[0] - 0.010, tip[1], tip[2]), (tip[0] + 0.010, tip[1], tip[2]), 0.012, 6, "dark", caps="ab")
    p.at()


# The two models

def head(p, level, stalls=8):
    """What both share: goods at the root of the centre pier, office on the right of the road, market and palms on the tongue."""
    veranda_office(p, level, 0.14, -0.85, 0.64, -0.505)
    water_tower(p, level, 0.37, 0.33)
    if level < 2:
        kiosk(p, level, 0.24, -0.16, 0.42, 0.00)
    for k, (x, y, strip) in enumerate(((-0.42, -0.40, "box_red"), (-0.32, -0.42, "box_ochre"), (-0.21, -0.39, "box_blue"), (-0.43, -0.28, "box_grey"), (-0.31, -0.29, "box_red"),
                                       (-0.20, -0.27, "box_green"), (-0.41, -0.15, "box_blue"), (-0.30, -0.17, "box_ochre"), (-0.19, -0.15, "box_red"))):
        if k < stalls and (level == 0 or k % 3 != 2):
            shade_roof(p, level, x, y, strip, 0.040, goods=k)
    if level < 2 or stalls > 6:
        kiosk(p, level, -0.45, 0.10, -0.20, 0.26, "roof")
    for k, (x, y, high) in enumerate(((-0.14, 0.02, 0.23), (-0.44, 0.40, 0.27), (0.16, 0.22, 0.24), (0.46, -0.38, 0.25), (-0.17, 0.42, 0.21))):
        if (level < 2 or k in (1, 3)) and (k < 4 or stalls > 6):
            palm(p, level, x, y, high, k)
    if stalls > 6:
        lorry_1950(p, level, 0.045, -0.26, 180, "box_red", "sacks")
    lorry_1950(p, level, -0.045, -1.33, 4, "box_blue", "tilt")
    pallets(p, level, -0.42, -1.36, 4 if stalls > 6 else 3, 2)
    drums(p, level, 0.30, -1.30, 0.19, 0.095, 2, 4)


def pallets(p, level, x, y, columns, rows):
    """Cocoa sacks on pallets, x and y being the middle of the left front one."""
    if level == 2:
        return
    if level:
        return sacks(p, level, x + 0.031 * (columns - 1), y + 0.039 * (rows - 1), 0, 0.062 * columns - 0.01, 0.078 * rows - 0.012, 0.042)
    for i in range(columns):
        for k in range(rows):
            sacks(p, level, x + i * 0.062, y + k * 0.078, 0, 0.052, 0.066, 0.036 + 0.010 * ((i + k) % 2), 4 * ((i + k) % 4))


def large(p, q, level):
    apron(p, level, EDGES[1], avenue=AVENUE)
    head(p, level)
    pyramid(p, level, -2.31, -0.68, 0.150, 0.225, first=0)
    pyramid(p, level, -1.98, -0.68, 0.150, 0.225, "box_green", 1)
    pyramid(p, level, -1.65, -0.68, 0.150, 0.225, first=2)
    open_shed(p, level, -1.42, -0.60)
    gable_sheds(p, level, 0.68, 1.40)
    port_authority(p, level, 1.49, -0.82, 1.87, -0.56)
    tank_farm(p, level, 1.95, -0.85, 2.47, -0.53, ((2.09, -0.69, 0.105, 0.150, "stained"), (2.33, -0.69, 0.105, 0.150, "stained")))
    pipes(p, level, ((2.20, -0.72), (2.20, -0.86)))
    quay_crane(p, level, 1.00, -1.50, 0, "ochre", 50, 0.42, 0.30, "sacks")
    logs(p, level, 1.73, -1.31, 4, 0.32)
    logs(p, level, 2.02, -1.30, 3, 0.29)
    logs(p, level, 2.29, -1.32, 4, 0.34)
    bales(p, level, -2.42, -1.46, 5, 3, 2)
    bales(p, level, -1.93, -1.44, 4, 2, 3, 1)
    pallets(p, level, 0.68, -1.30, 2, 2)
    train(p, level, -1.20, (("van", "box_red", None), ("open", "box_grey", "crate")), engine="box_green")
    train(p, level, 1.30, (("tank", "box_grey", None),))
    slipway(p, level, -1.36, -0.66, (("pirogue", -1.26, 0.27, 3, 0), ("pirogue", -1.17, 0.24, -2, 1), ("surf", -1.05, 0.30, 4, "house"), ("pirogue", -0.95, 0.23, 2, 2), ("surf", -0.84, 0.33, -5, "green"), ("pirogue", -0.74, 0.26, -3, 3)))
    for x, y in ((-1.46, -0.87), (1.91, -0.87)):
        high_mast(p, level, x, y, 0.40)
    edge_fittings(p, level, 0.56, 1.44, -1.642, ladder=0.60)
    if level < 2:
        pirogue(q, level, -1.13, -1.80, 24, 4)
        pirogue(q, level, -0.80, -1.88, -14, 0)
    lighter(q, level, 1.00, -1.735, 90)


def small(p, q, level):
    apron(p, level, EDGES[2], avenue=AVENUE)
    head(p, level, 6)
    gable_sheds(p, level, -1.46, -0.74)
    pyramid(p, level, 0.83, -0.68, 0.140, 0.205, first=1)
    pyramid(p, level, 1.17, -0.68, 0.140, 0.205, "box_green", 2)
    derrick(p, level, -1.02, -1.44, 0)
    logs(p, level, -0.70, -1.34, 3, 0.28)
    bales(p, level, -1.45, -1.32, 3, 2, 2)
    slipway(p, level, 0.68, 1.36, (("pirogue", 0.78, 0.27, 3, 0), ("surf", 0.90, 0.30, -3, "house"), ("pirogue", 1.06, 0.24, 2, 1), ("surf", 1.26, 0.31, 5, "green")))
    if level < 2:
        pirogue(q, level, 0.80, -1.78, 20, 3)
    lighter(q, level, -1.02, -1.735, 90)


def build(variant):
    def one(sheet, level):
        p, q = Site(sheet), Site(sheet)
        (large if variant == 1 else small)(p, q, level)
        return p, q if q.faces else None
    return one
