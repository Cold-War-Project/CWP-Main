"""The model port_centre_latin, built by tools/3d/waterfront.py: the town side of the ports of Latin America.

build(1) is the large one (three finger piers), build(2) the small one (one pier), both in map units: vanilla's
latin_port_centerpiece_01 and _02 carry no scale. Measured on them and on the locators in ports.txt:
  - the sea edge is one straight line at y -1.54, where the piers join at x -1.7, 0 and 1.7 (0.51 either way at most)
  - level ground ends at y -0.50, but for the tongue with the road into town, 1.0 wide, that goes to y 0.50
The road runs from the centre pier through the arch of the customs house. Left of it coffee and sugar, right of it
fruit and passengers. Walls are painted plaster, for which PAINT borrows smooth bands of the crane and ship strips.
"""
from docks import *
from models.port_docks import (slab, lane, roll, strut, disc, hipped, pitched, quay_crane, lorry_1950, coaster,
                               lighter, ventilator)
from models.port_container import high_mast, car
from models.port_fishing import open_boat
from models.port_centre_europe import Site, apron, edge_fittings, door, train, case_stack, sack_rows, BACK, LAND, PALE

EDGE = -1.54
EDGES = {1: ((-2.50, 2.50, EDGE),), 2: ((-1.50, 1.50, EDGE),)}
AVENUE, TONGUE = (-0.09, 0.09), (-0.50, 0.50, 0.50)
PAINT = {"ochre": ("ochre", (0.2, 0.8)), "green": ("green", (0.2, 0.8)), "blue": ("steel", (0.2, 0.8)),
         "red": ("hull_red", (0.43, 0.58)), "pale": ("house", PALE)}
FRENCH = (50 / 1024, 28 / 1024, (0.34, 0.95))  # the door of the strip render, used as a tall window


# Walls

def plaster(p, a, b, z0, z1, paint):
    strip, rows = PAINT[paint]
    p.panel([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, 0.01, rows)


def block(p, x0, y0, x1, y1, z0, z1, paint, top="", sides="frbl"):
    strip, rows = PAINT[paint]
    slab(p, x0, y0, x1, y1, z0, z1, strip, top, rows, sides, 0.01)


def windows(p, a, b, z, count, wide=0.022, high=0.040):
    """Row of tall windows on the wall from a to b (its outside to the right of that way)."""
    a, b = np.array(a, float), np.array(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    out = np.array((u[1], -u[0])) * 0.002
    s, w, rows = FRENCH
    for k in range(count):
        m = a + (b - a) * (k + 0.5) / count + out
        c, d = m - u * wide / 2, m + u * wide / 2
        p.quad([(*c, z), (*d, z), (*d, z + high), (*c, z + high)], "render", w, s + (k * 3 % 8) / 8, rows)


def arch(a, b, foot, spring, n):
    """Outline (x, z) of an arched opening from its left foot over the crown to the right one."""
    r = (b - a) / 2
    return [(a, foot)] + [(a + r - r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(b, foot)]


def arched_wall(p, x0, x1, y, z0, z1, opening, paint, way=1):
    """Wall with one opening; way 1 looks to the sea, -1 to the land."""
    strip, (t0, t1) = PAINT[paint]
    ring = [(x0, z0), *opening, (x1, z0), (x1, z1), (x0, z1)]
    points = [((x, y, z), p.sheet.uv(strip, 0.01 + (x - x0) * 0.15, t1 + (t0 - t1) * (z - z0) / (z1 - z0))) for x, z in ring][::way]
    p.face([q for q, _ in points], [t for _, t in points])


def arcade(p, level, x0, x1, y, count, z=QUAY, high=0.080, deep=0.045, paint="pale"):
    """Row of arches with a walk behind them; from afar dark arches on a flat wall."""
    wide, w = (x1 - x0) / count, 0.009
    if level:
        plaster(p, (x0, y), (x1, y), z, z + high, paint)
    for k in range(count):
        a, b = x0 + k * wide, x0 + (k + 1) * wide
        opening = arch(a + w, b - w, z, z + 0.040, 3 if level == 0 else 2)
        if level:
            p.face([(x, y - 0.002, h) for x, h in opening[:1] + opening[:0:-1]], [p.sheet.uv("dark", x, 0.5) for x, _ in opening])
            continue
        arched_wall(p, a, b, y, z, z + high, opening, paint)
        for x, y0, y1 in ((a + w, y, y + 0.012), (b - w, y + 0.012, y)):  # the pillars are thick
            plaster(p, (x, y0), (x, y1), z, z + 0.040, paint)
    if level == 0:
        plaster(p, (x0, y + deep), (x1, y + deep), z, z + high, "ochre")
        windows(p, (x0, y + deep), (x1, y + deep), z, count, 0.024, 0.052)
        p.panel([(x0, y + deep, z + high), (x1, y + deep, z + high), (x1, y, z + high), (x0, y, z + high)], "dark")


# Buildings

def customs_house(p, level, half=0.64, storey=0.072, paint="ochre"):
    """Arcaded palace astride the road: gate house with a clock tower in the middle, wings, higher pavilions at the ends."""
    p.at()
    y0, y1, z, first = BACK, LAND - 0.05, QUAY, QUAY + 0.080
    mid, end = 0.150, half - 0.130
    n = round((end - mid) / 0.058)
    if level == 2:
        for a, b in ((-end, -mid), (mid, end)):
            slab(p, a, y0, b, y1, z, first, "dark", "", sides="f")
            block(p, a, y0, b, y1, first, first + storey, paint, sides="f")
            plaster(p, (b, y1), (a, y1), z, first + storey, paint)
            hipped(p, a - 0.06, y0, b + 0.06, y1, first + storey, first + storey + 0.050, "roof", 0.0)
    else:
        for a, b in ((-end, -mid), (mid, end)):
            top = first + storey
            arcade(p, level, a, b, y0, n)
            plaster(p, (a, y0), (b, y0), first, top, paint)
            plaster(p, (b, y1), (a, y1), z, top, paint)
            windows(p, (a, y0), (b, y0), first + 0.012, n)
            windows(p, (b, y1), (a, y1), first + 0.012, n if level == 0 else n // 2)
            if level == 0:
                slab(p, a, y0 - 0.010, b, y0, first - 0.004, first + 0.004, *("house", None, PALE), "f")  # string course, cornice
                slab(p, a, y0 - 0.012, b, y1 + 0.012, top - 0.004, top + 0.006, *("house", None, PALE), "fb")
            hipped(p, a - 0.06, y0, b + 0.06, y1, top + 0.004, top + 0.054, "roof", 0.014)
    for s in (-1, 1):  # pavilions
        a, b = sorted((s * end, s * half))
        front, top = y0 - 0.018, first + storey + 0.040
        if level == 2:
            block(p, a, front, b, y1 + 0.018, z, top, paint)
        else:
            arcade(p, level, a, b, front, 2, deep=0.063)
            plaster(p, (a, front), (b, front), first, top, paint)
            plaster(p, (b, y1 + 0.018), (a, y1 + 0.018), z, top, paint)
            plaster(p, (b, front), (b, y1 + 0.018), z, top, paint)
            plaster(p, (a, y1 + 0.018), (a, front), z, top, paint)
            windows(p, (a, front), (b, front), first + 0.018, 2, 0.026, 0.060)
            out = ((b, front), (b, y1)) if s > 0 else ((a, y1), (a, front))
            windows(p, *out, first + 0.018, 4 if level == 0 else 3, 0.026, 0.060)
            if level == 0:
                windows(p, *out, z + 0.006, 4, 0.026, 0.052)
                windows(p, (b, y1 + 0.018), (a, y1 + 0.018), first + 0.018, 2, 0.026, 0.060)
                slab(p, a - 0.012, front - 0.012, b + 0.012, y1 + 0.030, top - 0.006, top + 0.006, *("house", None, PALE))
        hipped(p, a, front, b, y1 + 0.018, top + 0.005, top + 0.070, "roof", 0.014 if level < 2 else 0.0)
    # gate house: the road passes below it
    front, back, top, r = y0 - 0.030, y1 + 0.030, QUAY + 0.225, 0.088
    opening = arch(-r, r, z, z + 0.055, (8, 4, 2)[level])
    for y, way in ((front, 1), (back, -1)):
        arched_wall(p, -mid, mid, y, z, top, opening, "pale", way)
    for (a, h), (b, g) in zip(opening, opening[1:]):  # lining of the passage
        p.panel([(a, front, h), (b, front, g), (b, back, g), (a, back, h)][::-1], "stained" if h > z + 0.05 and g > z + 0.05 else "house", 0.2, (0, 1) if h > z + 0.05 and g > z + 0.05 else PALE)
    for x, c, d in ((mid, front, back), (-mid, back, front)):
        plaster(p, (x, c), (x, d), z, top, "pale")
    lane(p, -mid, front, mid, back, top, "stained")
    if level < 2:
        windows(p, (-mid, front), (mid, front), top - 0.062, 5, 0.028, 0.044)
    if level == 0:
        windows(p, (mid, back), (-mid, back), top - 0.062, 5, 0.028, 0.044)  # cornice
        slab(p, -mid - 0.010, front - 0.010, mid + 0.010, back + 0.010, top - 0.006, top + 0.014, "house", "stained", PALE)
        top += 0.014
    clock_tower(p, level, 0, (front + back) / 2 - 0.05, top)


def clock_tower(p, level, x, y, z, half=0.052, high=0.150):
    """Shaft with lit dials, open belfry and a copper cap."""
    top = z + high
    block(p, x - half, y - half, x + half, y + half, z, top, "ochre", "stained" if level == 0 else "")
    if level == 2:
        p.at(x, y)
        roll(p, (0, 0, top), (0, 0, top + 0.150), half * 1.3, 4, "green", 0.002, "", phase=math.pi / 4, around=0.05)
        return p.at()
    for face, a, b in (("Y", 0, -1), ("x", 1, 0), ("X", -1, 0), ("y", 0, 1)):
        c = half + 0.003
        if level == 0:
            disc(p, x + a * c, y + b * c, top - 0.042, 0.031, 8, "dark", face)
        disc(p, x + a * (c + 0.002), y + b * (c + 0.002), top - 0.042, 0.026, 8 if level == 0 else 6, "lamp", face)
        if level == 0:
            for dx, dz in ((0.012, 0.006), (-0.004, 0.019)):  # hands
                w = 0.0022
                n = math.hypot(dx, dz)
                e, f = -dz / n * w, dx / n * w
                ring = [(-e, -f), (dx - e, dz - f), (dx + e, dz + f), (e, f)]
                p.panel([(x + a * (c + 0.004) - b * s, y + b * (c + 0.004) + a * s, top - 0.042 + h) for s, h in ring], "dark")
    slab(p, x - half - 0.010, y - half - 0.010, x + half + 0.010, y + half + 0.010, top, top + 0.010, "house", "stained", PALE)
    z, h = top + 0.010, half * 0.82
    for a in (-1, 1):
        for b in (-1, 1):
            if level == 0:
                block(p, x + a * h - 0.009, y + b * h - 0.009, x + a * h + 0.009, y + b * h + 0.009, z, z + 0.048, "pale")
    if level:
        slab(p, x - h, y - h, x + h, y + h, z, z + 0.048, "dark", "")
    else:
        roll(p, (x, y, z + 0.014), (x, y, z + 0.040), 0.020, 6, "ochre", 0.008, "", around=0.05)  # bell
    p.at(x, y)
    if level == 0:
        slab(p, -h - 0.014, -h - 0.014, h + 0.014, h + 0.014, z + 0.048, z + 0.056, "house", rows=PALE)
    roll(p, (0, 0, z + 0.050), (0, 0, z + 0.082), half * 1.32, 4, "green", half * 0.62, "", phase=math.pi / 4, around=0.05, rows=(0.2, 0.8))
    roll(p, (0, 0, z + 0.082), (0, 0, z + 0.120), half * 0.62, 4, "green", 0.002, "", phase=math.pi / 4, around=0.05, rows=(0.2, 0.8))
    if level == 0:
        strut(p, (0, 0, z + 0.115), (0, 0, z + 0.150), 0.006, "ochre")
    p.at()


def coffee_shed(p, level, x0, x1, paint, sides="b", y0=BACK, y1=LAND - 0.03, high=0.115, rise=0.055):
    """Narrow store with its curved gable to the sea; built in rows, so sides names the walls that show."""
    p.at()
    z, eave, ridge, m, w = QUAY, QUAY + high, QUAY + high + rise, (x0 + x1) / 2, x1 - x0
    block(p, x0, y0 + 0.004, x1, y1, z, eave, paint, sides=sides)
    pitched(p, x0, y0 + 0.004, x1, y1, eave, ridge, "roof", None, 0.008 if level < 2 else 0.0, 0.4 * x0, 0.004 if level < 2 else 0.0)
    strip, (t0, t1) = PAINT[paint]
    p.face([(x1, y1, eave), (x0, y1, eave), (m, y1, ridge)], [p.sheet.uv(strip, s, t) for s, t in ((0.01, t1), (0.04, t1), (0.025, t0))])
    crown = {0: ((0, 0.018), (0.10, 0.022), (0.16, 0.046), (0.28, 0.056), (0.36, 0.080), (0.5, 0.090)),
             1: ((0, 0.018), (0.14, 0.024), (0.24, 0.056), (0.5, 0.088)), 2: ((0, 0.018), (0.5, 0.088))}[level]
    line = [(x0 + w * f, eave + h) for f, h in crown] + [(x1 - w * f, eave + h) for f, h in crown[-2::-1]]
    ring = [(x0, z), (x1, z)] + line[::-1]
    for y, way in ((y0, 1), (y0 + 0.004, -1))[:1 if level == 2 else 2]:
        points = [((x, y, h), p.sheet.uv(strip, 0.01 + (x - x0) * 0.15, t1 + (t0 - t1) * (h - z) / 0.21)) for x, h in ring][::way]
        p.face([q for q, _ in points], [t for _, t in points])
    if level == 2:
        return
    for (a, h), (b, g) in zip(line, line[1:]) if paint != "pale" else ():  # pale coping
        p.panel([(a, y0 - 0.004, h - 0.007), (b, y0 - 0.004, g - 0.007), (b, y0 - 0.004, g), (a, y0 - 0.004, h)], "house", 0, PALE)
    door(p, m, y0, 0.082, 0.082)
    if level:
        return
    disc(p, m, y0 - 0.003, eave + 0.030, 0.017, 8, "dark", "Y")
    slab(p, x0 + 0.012, y0 - 0.036, x1 - 0.012, y0, z, z + 0.014, "quay", "deck", (0, 0.5), "frl")
    slab(p, x0 + 0.03, y0 - 0.044, x1 - 0.03, y0, z + 0.088, z + 0.094, "iron", sides="frl")
    p.panel([(x0 + 0.03, y0, z + 0.088), (x1 - 0.03, y0, z + 0.088), (x1 - 0.03, y0 - 0.044, z + 0.088), (x0 + 0.03, y0 - 0.044, z + 0.088)], "dark")


def sugar_store(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, high=0.250):
    """Raw sugar in bulk: parabolic concrete shell with ribs, loaded by a conveyor along its ridge."""
    p.at()
    n, m, r = (8, 6, 4)[level], (y0 + y1) / 2, (y1 - y0) / 2
    curve = [(m + r * (2 * i / n - 1), QUAY + high * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    for i, ((a, h), (b, g)) in enumerate(zip(curve, curve[1:])):
        p.quad([(x0, a, h), (x1, a, h), (x1, b, g), (x0, b, g)], "stained", 0.5, 0.13 * i, (0.04, 0.96))
    for x, way in ((x1, 1), (x0, -1)):
        ring = curve[::way]
        ring = [ring[0], ring[-1], *ring[-2:0:-1]]
        p.face([(x, a, h) for a, h in ring], [p.sheet.uv("render", 0.003 + (a - y0) * 0.1, 0.8 - (h - QUAY) * 2.2) for a, h in ring])
    if level == 0:
        for k in range(5):  # ribs, dark so that they show from afar
            x = x0 + 0.010 + (x1 - x0 - 0.020) * k / 4
            for (a, h), (b, g) in zip(curve, curve[1:]):
                d = 0.003 / math.hypot(g - h, b - a)
                e, f = (a + (h - g) * d, h + (b - a) * d), (b + (h - g) * d, g + (b - a) * d)
                p.panel([(x - 0.006, *e), (x + 0.006, *e), (x + 0.006, *f), (x - 0.006, *f)], "asphalt", 0.1 * k, (0.3, 0.8))
    top = QUAY + high
    slab(p, x0 + 0.02, m - 0.026, x1 - 0.10, m + 0.026, top - 0.012, top + 0.030, "roof_grey" if level else "iron", "roof_grey" if level < 2 else None, (0, 1))
    if level < 2:
        slab(p, x1 - 0.10, m - 0.036, x1 - 0.02, m + 0.036, top - 0.020, top + 0.062, "green", "roof_grey")
        door(p, x0 + (x1 - x0) * 0.5, y0 + 0.004, 0.09, 0.058)
        slab(p, x0 + (x1 - x0) * 0.5 - 0.058, y0 - 0.004, x0 + (x1 - x0) * 0.5 + 0.058, y0 + 0.08, QUAY + 0.058, QUAY + 0.068, "deck", sides="frl")
        for s in (-1, 1) if level == 0 else ():
            slab(p, x0 + (x1 - x0) * 0.5 + s * 0.052 - 0.006, y0 - 0.004, x0 + (x1 - x0) * 0.5 + s * 0.052 + 0.006, y0 + 0.05, QUAY, QUAY + 0.058, "deck", "")


def fruit_shed(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, high=0.100, rise=0.050):
    """Open shed, stems of green bananas and boxes of fruit in its shade."""
    p.at()
    z, eave, ridge, m = QUAY, QUAY + high, QUAY + high + rise, (y0 + y1) / 2
    o = 0.018 if level < 2 else 0.0
    for k, (a, b) in enumerate(((y0 - o, m), (y1 + o, m))):
        ring = [(x0 - o, a, eave - 0.006), (x1 + o, a, eave - 0.006), (x1 + o, b, ridge), (x0 - o, b, ridge)]
        ring = ring if k == 0 else [ring[1], ring[0], ring[3], ring[2]]
        p.panel(ring, "roof_grey", 0.4 * k)
        if level < 2:
            p.panel([(q[0], q[1], q[2] - 0.004) for q in (ring[1], ring[0], ring[3], ring[2])], "dark")
    for x, way in ((x1, 1), (x0, -1)):
        ring = [(x, y0, eave), (x, y1, eave), (x, m, ridge - 0.004)][::way]
        p.face(ring, [p.sheet.uv("iron", 0.1 * (q[1] - y0), 0.9 - 9 * (q[2] - eave)) for q in ring])
        p.face([(q[0] - 0.0006 * way, *q[1:]) for q in ring[::-1]], [p.sheet.uv("dark", 0.1, 0.5)] * 3)
    if level == 2:
        slab(p, x0, y0 + 0.02, x1, y1 - 0.02, z, eave, "dark", "")
        return
    slab(p, x0, y0, x1, y1, z, z + 0.012, "quay", "deck", (0, 0.5))
    n = 5 if level == 0 else 3
    for k in range(n):
        for y in (y0 + 0.008, y1 - 0.008)[:2 - level]:
            x = x0 + 0.008 + (x1 - x0 - 0.016) * k / (n - 1)
            strut(p, (x, y, z), (x, y, eave), 0.011 if level == 0 else 0.014, "timber")
    n = 4 if level == 0 else 2
    for k in range(n):
        x, w = x0 + (x1 - x0) * (k + 0.5) / n, (x1 - x0) / n / 2 - 0.018
        green = k % 2 == 0
        slab(p, x - w, y0 + 0.030, x + w, y0 + 0.110, z + 0.012, z + (0.056 if green else 0.048), "box_green" if green else "crate")
        if level == 0:
            slab(p, x - w, y1 - 0.120, x + w, y1 - 0.040, z + 0.012, z + 0.050, "crate" if green else "box_green")
    if level == 0:
        ventilator(p, (x0 + x1) / 2, m, ridge - 0.006, 0.028)


def banana_loader(p, level, x, y0=BACK + 0.05, y1=EDGE + 0.05, paint="green"):
    """Covered conveyor from the fruit shed across railway and road to a leg that dips into the ship's hold."""
    p.at()
    a, b, c = np.array((x, y0, QUAY + 0.110)), np.array((x, y0 - 0.17, QUAY + 0.235)), np.array((x, y1 - 0.135, QUAY + 0.265))
    for q, r in ((a, b), (b, c)):
        p.bar(q, r, 0.050, paint, high=0.036, caps=level < 2)
        if level < 2:
            up = np.array((0, 0, 0.020))
            for s in (-1, 1):  # little roof
                ring = [q + up + (s * 0.034, 0, 0), r + up + (s * 0.034, 0, 0), r + up + (0, 0, 0.018), q + up + (0, 0, 0.018)]
                ring = [ring[1], ring[0], ring[3], ring[2]] if s > 0 else ring
                p.panel(ring, "roof_grey", 0.1, (0.76, 0.96))
    if level == 2:
        return strut(p, (x, y1, QUAY), (x, y1, QUAY + 0.25), 0.030, paint)
    slab(p, x - 0.030, y1 - 0.160, x + 0.030, y1 - 0.108, QUAY + 0.225, QUAY + 0.312, "ochre", "roof_grey")
    p.bar((x, y1 - 0.136, QUAY + 0.235), (x, y1 - 0.136, 0.150), 0.026, "ochre")
    for y in (y1, y1 + 0.26)[:2 - level]:
        for s in (-1, 1):
            p.bar((x + s * 0.052, y, QUAY), (x + s * 0.022, y, QUAY + 0.245), 0.012 if level == 0 else 0.016, paint)
        if level == 0:
            strut(p, (x - 0.046, y, QUAY + 0.05), (x + 0.032, y, QUAY + 0.16), 0.007, paint)
            strut(p, (x + 0.046, y, QUAY + 0.05), (x - 0.032, y, QUAY + 0.16), 0.007, paint)
            strut(p, (x - 0.036, y, QUAY + 0.135), (x + 0.036, y, QUAY + 0.135), 0.007, paint)
    if level == 0:
        for k in range(4):  # stems hanging in the belt's pockets below the boom
            y = y1 - 0.09 + k * 0.095
            roll(p, (x, y, QUAY + 0.232 - k * 0.004), (x, y, QUAY + 0.198 - k * 0.004), 0.007, 4, "box_green", 0.010, "b", around=0.1)


def umbrella(p, level, x, y, half, low, high):
    """Thin concrete shell on one column, folded upwards to its corners."""
    if level == 2:
        return
    n = 8
    ring = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        size = half / max(abs(c), abs(s))
        ring.append((x + c * size, y + s * size, high if size > half * 1.2 else high - 0.014))
    uv = p.sheet.uv
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        p.face([a, b, (x, y, low)], [uv("stained", 0.09 * k, 0.05), uv("stained", 0.09 * k + 0.08, 0.05), uv("stained", 0.09 * k + 0.04, 0.95)])
        if level:  # hardly seen from below at that distance
            continue
        p.face([(*b[:2], b[2] - 0.001), (*a[:2], a[2] - 0.001), (x, y, low - 0.001)], [uv("deck", s, t) for s, t in ((0.02, 0.35), (0.04, 0.35), (0.03, 0.42))])
    if level == 0:
        roll(p, (x, y, QUAY), (x, y, low), 0.008, 4, "deck", 0.014, "", around=0.02, rows=(0.35, 0.45))


def passenger_hall(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, count=(4, 2)):
    """Ferry and coach station of the 1950s: a glazed hall in the shade of concrete umbrellas."""
    p.at()
    nx, ny = count
    wx, wy = (x1 - x0) / nx, (y1 - y0) / ny
    top = QUAY + 0.135
    slab(p, x0 + wx * 0.95, y0 + 0.085, x1 - 0.03, y1 - 0.02, QUAY, QUAY + 0.080, "glass", "stained")
    if level == 2:
        slab(p, x0, y0, x1, y1, top - 0.02, top, "stained")
        return
    for i in range(nx):
        for k in range(ny):
            umbrella(p, level, x0 + wx * (i + 0.5), y0 + wy * (k + 0.5), min(wx, wy) / 2 - 0.004, top - 0.045, top)
    if level == 0:
        slab(p, x0 + wx * 0.95 - 0.004, y0 + 0.081, x1 - 0.026, y1 - 0.016, QUAY + 0.034, QUAY + 0.042, "hull_red", "", (0.43, 0.58))
        for k in range(3):  # benches
            slab(p, x0 + 0.02, y0 + 0.05 + k * 0.09, x0 + 0.10, y0 + 0.064 + k * 0.09, QUAY, QUAY + 0.012, "timber")


def coach(p, level, x, y, turn, paint="hull_red"):
    """Coach of the 1950s, front at -y."""
    if level == 2:
        return
    p.at(x, y, QUAY, turn)
    w, h = 0.021, 0.066
    slab(p, -w, -h, w, h, 0.007 if level == 0 else 0.0, 0.026, paint, "", (0.43, 0.58))
    slab(p, -w + 0.001, -h + 0.002, w - 0.001, h - 0.002, 0.026, 0.040, "cab", "")
    slab(p, -w, -h, w, h, 0.040, 0.048, "house", "house", PALE)
    if level == 0:
        for b in (-0.040, 0.040):
            for s, face in ((1, "x"), (-1, "X")):
                disc(p, s * (w + 0.001), b, 0.011, 0.011, 6, "dark", face)
        slab(p, -0.014, -0.03, 0.014, 0.05, 0.048, 0.056, "crate")  # luggage
    p.at()


def town_house(p, level, x0, y0, x1, y1, paint, storeys=2, storey=0.064, roof="tiles", balcony=True):
    """Plastered house with tall windows, a balcony to the sea, and a hipped or a flat roof."""
    p.at()
    z, top = QUAY, QUAY + storeys * storey
    block(p, x0, y0, x1, y1, z, top, paint, "stained" if level == 2 and roof == "flat" else "", "frbl" if level < 2 else "frl")
    if roof == "tiles":
        hipped(p, x0, y0, x1, y1, top, top + 0.042, "roof", 0.012 if level < 2 else 0.0)
    elif level < 2:
        slab(p, x0 - 0.004, y0 - 0.004, x1 + 0.004, y1 + 0.004, top, top + 0.012, "house", "stained", PALE)
    if level == 2:
        return
    n, m = max(round((x1 - x0) / 0.060), 2), max(round((y1 - y0) / 0.066), 2)
    for i in range(storeys) if level == 0 else (storeys - 1,):
        h = z + i * storey + (0.002 if i == 0 else 0.010)
        windows(p, (x0, y0), (x1, y0), h, n)
        windows(p, (x0, y1), (x0, y0), h, m)
        if level == 0:
            windows(p, (x1, y0), (x1, y1), h, m)
            if i:
                windows(p, (x1, y1), (x0, y1), h, n)
    if level or not balcony or storeys < 2:
        return
    slab(p, x0 + 0.006, y0 - 0.026, x1 - 0.006, y0, z + storey, z + storey + 0.005, "house", rows=PALE, sides="frl")
    p.panel([(x0 + 0.006, y0, z + storey), (x1 - 0.006, y0, z + storey), (x1 - 0.006, y0 - 0.026, z + storey), (x0 + 0.006, y0 - 0.026, z + storey)], "dark")
    strut(p, (x0 + 0.006, y0 - 0.025, z + storey + 0.024), (x1 - 0.006, y0 - 0.025, z + storey + 0.024), 0.006, "green")
    for k in range(3):
        x = x0 + 0.008 + (x1 - x0 - 0.016) * k / 2
        strut(p, (x, y0 - 0.025, z), (x, y0 - 0.025, z + storey + 0.024), 0.006, "green")


def water_tower(p, level, x, y, high=0.40, r=0.075):
    """Concrete mushroom: a thin stem that opens into a conical tank."""
    p.at(x, y, QUAY)
    n = (8, 5, 4)[level]
    roll(p, (0, 0, 0), (0, 0, high * 0.62), 0.024, n, "stained", 0.017, "", around=0.2)
    roll(p, (0, 0, high * 0.62), (0, 0, high * 0.88), 0.017, n, "deck", r, "", around=0.10, rows=(0.34, 0.64))
    roll(p, (0, 0, high * 0.88), (0, 0, high * 0.95), r, n, "hull_blue", r, "", around=0.2, rows=(0.18, 0.33)) if level < 2 else None
    roll(p, (0, 0, high * (0.95 if level < 2 else 0.88)), (0, 0, high), r * 1.02, n, "stained", 0.004, "", around=0.4)
    if level == 0:
        strut(p, (0, 0, high - 0.004), (0, 0, high + 0.05), 0.006, "steel")
    p.at()


# Green, goods

def palm(p, level, x, y, high=0.20, r=0.078):
    """Leaning trunk below a star of drooping fronds, drawn from above and from below."""
    if level == 2:
        return
    p.at()
    turn = (x * 7 + y * 13) % 6.28
    tx, ty, top = x + 0.020 * math.cos(turn), y + 0.020 * math.sin(turn), QUAY + high
    strut(p, (x, y, QUAY), (tx, ty, top), 0.013, "timber", 0.009)
    n = 12 if level == 0 else 8
    ring = [(r * (1 if k % 2 == 0 else 0.30), turn + 2 * math.pi * k / n, (-0.042 if k % 4 == 0 else -0.026) if k % 2 == 0 else 0.004) for k in range(n)]
    ring = [(tx + q * math.cos(a), ty + q * math.sin(a), top + h) for q, a, h in ring]
    for k in range(n):
        o = [ring[k], ring[(k + 1) % n], (tx, ty, top + 0.016)]
        marks = [p.sheet.uv("box_green", 0.012 + 0.03 * (k % 3) + s, t) for s, t in ((0, 0.7), (0.02, 0.7), (0.01, 0.35))]
        p.face(o, marks)
        if level == 0:
            p.face([(a, b, c - 0.0008) for a, b, c in o[::-1]], [p.sheet.uv("net", 0.1, 0.5)] * 3)


def fruit_boxes(p, level, x, y):
    """Boxes and stems of fruit waiting for a ship, in two lots."""
    if level == 2:
        return
    p.at()
    slab(p, x - 0.090, y - 0.045, x - 0.008, y + 0.045, QUAY, QUAY + 0.046, "box_green")
    slab(p, x + 0.008, y - 0.045, x + 0.080, y + 0.030, QUAY, QUAY + 0.036, "crate")


def logs(p, level, x, y, long=0.24, count=4, r=0.017):
    """Trunks of tropical hardwood along y, piled."""
    p.at()
    if level == 2:
        return
    if level:
        return slab(p, x - r * count, y - long / 2, x + r * count, y + long / 2, QUAY, QUAY + r * 3.4, "timber", rows=(0.3, 1))
    for row in range(2):
        for k in range(count - row):
            a, z = x + (2 * k - count + 1 + row) * r, QUAY + r * (1 + 1.75 * row)
            s = 0.012 * ((k * 5 + row * 3) % 3 - 1)
            roll(p, (a, y - long / 2 + s, z), (a, y + long / 2 + s, z), r, 5, "timber", r * 0.92, "a", "crate", rows=(0.3, 0.9))


# The two models

def front(p, level, rich=True):
    """What both share: customs house, plaza with palms before it, houses along the road into town."""
    customs_house(p, level)
    for s in (-1, 1):
        for k in range(3 if level == 0 else 2):
            palm(p, level, s * 0.150, -1.17 - k * (0.13 if level == 0 else 0.20), 0.200 + 0.012 * k)
        for k in range(3 if level == 0 else 2):
            palm(p, level, s * 0.135, -0.36 + k * (0.36 if level == 0 else 0.50), 0.185 + 0.014 * ((k + s) % 3))
    town_house(p, level, -0.46, -0.30, -0.22, -0.08, "blue", balcony=False)
    town_house(p, level, 0.22, -0.32, 0.46, -0.12, "red", 3, roof="flat")
    if rich:
        town_house(p, level, -0.45, 0.10, -0.24, 0.40, "ochre", 1)
        town_house(p, level, 0.24, 0.08, 0.46, 0.34, "pale", 2, balcony=False)
    if level == 0 or rich:
        lorry_1950(p, level, 0.045, -1.20, 0, "box_blue", "sacks")
    if level == 0 and rich:
        car(p, 0.36, -0.94, "box_blue", 90)


def large(p, q, level):
    apron(p, level, EDGES[1], TONGUE, AVENUE)
    front(p, level)
    sugar_store(p, level, -2.46, -1.84)
    for k, paint in enumerate(("pale", "ochre", "pale", "red")):
        coffee_shed(p, level, -1.78 + k * 0.262, -1.78 + (k + 1) * 0.262, paint, ("bl", "b", "b", "br")[k])
    fruit_shed(p, level, 0.74, 1.24)
    banana_loader(p, level, 0.77)
    passenger_hall(p, level, 1.32, 1.98)
    coach(p, level, 1.42, -0.945, 90)
    town_house(p, level, 2.05, -0.80, 2.24, -0.55, "green", 3, roof="flat")
    water_tower(p, level, 2.37, -0.67)
    quay_crane(p, level, -0.86, -1.34, 0, "green", 50, 0.40, 0.30, "sacks")
    train(p, level, -1.66, (("van", "box_ochre", None), ("van", "box_red", None), ("open", "box_grey", "crate")), engine="box_green")
    sack_rows(p, level, -1.36, -1.32, 4, 2)
    sack_rows(p, level, -2.10, -1.25, 2, 1, 4)
    logs(p, level, -2.38, -1.30)
    case_stack(p, level, 0.60, -1.27, 6)
    fruit_boxes(p, level, 1.30, -1.28)
    fruit_boxes(p, level, 2.26, -1.32)
    for x, y, high in ((2.24, -1.16, 0.19), (2.42, -1.20, 0.22), (-0.42, -1.16, 0.21), (0.44, -1.16, 0.20)):
        palm(p, level, x, y, high)
    if level == 0:
        high_mast(p, level, -1.24, -1.17, 0.38)
    for x0, x1, ladder in ((-1.18, -0.53, -0.56), (0.53, 1.18, 0.56), (2.23, 2.48, None), (-2.48, -2.23, None)):
        edge_fittings(p, level, x0, x1, EDGE, 0.60, ladder)
    if level < 2:
        lighter(q, level, -0.86, EDGE - 0.085, 90, load=None if level else "crate")
    coaster(q, level, 0.89, EDGE - 0.095, 90, 0.56, 0.130, "hull_blue")
    if level == 0:
        open_boat(q, level, 2.36, EDGE - 0.06, 80, "box_red")


def small(p, q, level):
    apron(p, level, EDGES[2], TONGUE, AVENUE)
    front(p, level, False)
    if level == 0:
        town_house(p, level, -0.45, 0.10, -0.24, 0.40, "ochre", 1)
    for k, paint in enumerate(("ochre", "pale", "red")):
        coffee_shed(p, level, -1.46 + k * 0.262, -1.46 + (k + 1) * 0.262, paint, ("bl", "b", "br")[k])
    fruit_shed(p, level, 0.74, 1.24)
    banana_loader(p, level, 0.86)
    water_tower(p, level, 1.38, -0.67, 0.36)
    if level == 0:
        sack_rows(p, level, -0.86, -1.30, 4, 2)
    if level < 2:
        lighter(q, level, 0.86, EDGE - 0.085, 90, load=None)


def build(variant):
    def one(sheet, level):
        p, q = Site(sheet), Site(sheet)
        (large if variant == 1 else small)(p, q, level)
        return p, q if q.faces else None
    return one
