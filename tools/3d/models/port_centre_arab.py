"""The model port_centre_arab, built by tools/3d/waterfront.py: the town side of the ports of the Middle East and South Asia.

build(1) is the large one (three finger piers), build(2) the small one (one pier), both in map units: vanilla's
meshes are half as big and carry scale = 2. Measured on arabic_port_centerpiece_01 and _02 and on our own ports.txt:
  - the piers' landward ends (0.51 either way at most) lie exactly on the sea edge, EDGES, at
    x -1.70, y -1.31;  x 0, y -1.31;  x 1.70, y -1.23
  - level ground ends at y -0.45, but for a tongue with the road into town that goes to y 0.44
From sea to land: goods, a row of date palms, ROAD, buildings between BACK and LAND; bazaar and khan on the tongue.
There is no railway: lorries and dhows carry what the piers bring.
"""
from docks import *
from models.port_docks import slab, lane, roll, strut, cells, quay_crane, lorry_1950, crates, sacks, barrels, timber_stack, shaped_hull
from models.port_container import high_mast, car
from models.port_centre_europe import CONCRETE, PALE, Site, concrete_block, edge_fittings, long_shed, tank_farm

EDGES = {1: ((-2.40, 0.85, -1.31), (0.85, 2.44, -1.23)),  # x0, x1, y
         2: ((-1.33, 0.85, -1.31), (0.85, 1.50, -1.23))}
PALMS, ROAD, BACK, LAND = -1.065, (-1.03, -0.90), -0.84, -0.45
AVENUE, TONGUE = (0.05, 0.24), (-0.25, 0.78, 0.44)  # road from the pier into town; x0, x1, y of the tongue
DHOW = ((0, 0.62, 0.05, 0.40), (0.10, 0.90, 0.14, 0.72), (0.34, 1, 0.36, 0.94), (0.66, 0.84, 0.60, 0.66), (1, 0.03, 0.84, 0.02))


# Ground

def ground(p, level, edges):
    """Quay wall, paving and roads."""
    left, right, low, (a, b, end), (r0, r1) = edges[0][0], edges[-1][1], -0.03, TONGUE, AVENUE
    line = [q for x0, x1, y in edges for q in ((x0, y), (x1, y))]
    ring = line + [(right, LAND), (b, LAND), (b, end), (a, end), (a, LAND), (left, LAND)]
    for k, c in enumerate(ring):
        d = ring[(k + 1) % len(ring)]
        if k < len(line) - 1:  # towards the sea: fenders above, dark below as under the piers
            if level < 2:
                p.wall_of(c, d, low, QUAY, "quay", 0.17 * k)
                p.wall_of(c, d, DEEP, low, "dark")
            else:  # one face for both, without the coping, which would grow with it
                p.panel([(*c, DEEP), (*d, DEEP), (*d, QUAY), (*c, QUAY)], "quay", 0.17 * k, (0.2, 1))
        else:
            p.panel([(*c, DEEP), (*d, DEEP), (*d, QUAY), (*c, QUAY)], "deck", 0.13 * k, CONCRETE)
    rim = 0.014 if level == 0 else 0.0
    for k, (x0, x1, y) in enumerate(edges):
        if rim:  # coping
            lane(p, x0, y, x1, y + rim, QUAY, "quay", (0, 0.15), 0.3 * k)
        n = (2, 1, 1)[level]
        deep = (ROAD[0] - y - rim) / n
        for i in range(n):
            for c, d in ((x0, r0), (r1, x1)) if x0 < r0 < x1 else ((x0, x1),):
                lane(p, c, y + rim + deep * i, d, y + rim + deep * (i + 1), QUAY, "deck", ((0, 0.5), (0.5, 1))[i] if n > 1 else (0, 1), 0.31 * i + 0.17 * k)
        if x0 < r0 < x1:
            lane(p, r0, y + rim, r1, ROAD[0], QUAY, "asphalt")
    lane(p, left, ROAD[0], right, ROAD[1], QUAY, "asphalt")
    for x0, x1 in ((left, r0), (r1, right)):
        lane(p, x0, ROAD[1], x1, LAND, QUAY, "deck", (0.05, 0.95), 0.2)
    lane(p, r0, ROAD[1], r1, end, QUAY, "asphalt", offset=0.4)
    for x0, x1 in ((a, r0), (r1, b)):
        lane(p, x0, LAND, x1, end, QUAY, "deck", (0.14, 0.86), x1)


# Pieces of the region

def date(p, level, x, y, high=0.19, r=0.085):
    """Date palm: leaning trunk under a star of drooping fronds, which shows both its sides from close by."""
    p.at()
    turn = (x * 7 + y * 13) % 6.28
    tx, ty, top = x + 0.016 * math.cos(turn), y + 0.016 * math.sin(turn), QUAY + high
    strut(p, (x, y, QUAY), (tx, ty, top), 0.013 if level == 0 else 0.018, "timber", 0.010 if level == 0 else 0.014)
    n, uv = (14, 10, 4)[level], p.sheet.uv
    ring = [(r * (0.75 if level == 2 else 1 if k % 2 == 0 else 0.36), turn + 2 * math.pi * k / n, -0.034 if k % 2 == 0 or level == 2 else 0.004) for k in range(n)]
    ring = [(tx + q * math.cos(a), ty + q * math.sin(a), top + w) for q, a, w in ring]
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        marks = [uv("box_green", 0.05 * k + s, t) for s, t in ((0, 0.8), (0.02, 0.8), (0.01, 0.2))]
        p.face([a, b, (tx, ty, top + 0.016)], marks)
        if level == 0:
            p.face([(*b[:2], b[2] - 0.001), (*a[:2], a[2] - 0.001), (tx, ty, top + 0.008)], marks)


def arch(p, level, a, b, z, high, strip="dark", out=0.002, point=0.0):
    """Round-headed opening laid on a wall that runs from a to b (seen from outside, a on the left)."""
    (x0, y0), (x1, y1) = a, b
    long = math.dist(a, b)
    nx, ny, rise = (y1 - y0) / long * out, -(x1 - x0) / long * out, min(long / 2, high * 0.5)
    shape = [(0, 0), (1, 0), (1, high - rise), (0.82, high - rise * 0.32), (0.5, high + point), (0.18, high - rise * 0.32), (0, high - rise)]
    if level:  # three corners make the round head
        shape = [q for k, q in enumerate(shape) if k not in (3, 5)]
    p.face([(x0 + (x1 - x0) * s + nx, y0 + (y1 - y0) * s + ny, z + h) for s, h in shape],
           [p.sheet.uv(strip, 0.31 + s * long * 0.5, 0.95 - 0.85 * h / (high + point)) for s, h in shape])


def awning(p, level, a, b, deep, high, drop, strip):
    """Striped cloth from the line a-b (wall on its far side, a on the left seen from outside) down to its outer edge."""
    (x0, y0), (x1, y1) = a, b
    long = math.dist(a, b)
    nx, ny, n = (y1 - y0) / long * deep, -(x1 - x0) / long * deep, (5, 2, 1)[level]
    for k in range(n):
        s, t = k / n, (k + 1) / n
        c, d = (x0 + (x1 - x0) * s, y0 + (y1 - y0) * s), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        ring = [(c[0] + nx, c[1] + ny, high - drop), (d[0] + nx, d[1] + ny, high - drop), (*d, high), (*c, high)]
        p.quad(ring, strip if k % 2 == 0 else "house", 0.03, 0.03, (0.3, 0.7) if k % 2 == 0 else PALE)
    if level < 2:
        p.panel([(x0, y0, high - 0.001), (x1, y1, high - 0.001), (x1 + nx, y1 + ny, high - drop - 0.001), (x0 + nx, y0 + ny, high - drop - 0.001)], "dark")


def stall(p, level, x, y, strip, wide=0.12, deep=0.085, first=0):
    """Market stall: a cloth on four posts above sacks and baskets."""
    if level == 2:
        return
    p.at()
    a, b, top = x - wide / 2, x + wide / 2, QUAY + 0.074
    awning(p, level, (a, y + deep / 2), (b, y + deep / 2), deep, top, 0.016, strip)
    if level == 0:
        for c in (a + 0.004, b - 0.004):
            strut(p, (c, y - deep / 2 + 0.004, QUAY), (c, y - deep / 2 + 0.004, top - 0.017), 0.006, "timber")
            strut(p, (c, y + deep / 2 - 0.004, QUAY), (c, y + deep / 2 - 0.004, top - 0.002), 0.006, "timber")
    sacks(p, level, x, y, 0, wide * 0.8, deep * 0.55, 0.026, first)


def blank(p, points, k=0):
    """Bare plaster: the cells of the strip render without door or window."""
    p.quad(points, "render", 1 / 24, 3 * (k % 8) / 24, (0.14, 0.78))


def far_stores(p, x0, x1, y0, y1, vaults, high):
    """vaulted_stores from far away: ridges on one block."""
    wide, z, uv = (x1 - x0) / vaults, QUAY + high, p.sheet.uv
    slab(p, x0, y0, x1, y1, QUAY, z, "render", "", (0.14, 0.24))
    for k in range(vaults):
        a, b = x0 + k * wide, x0 + (k + 1) * wide
        m, top = (a + b) / 2, z + 0.055
        p.quad([(b, y0, z), (b, y1, z), (m, y1, top), (m, y0, top)], "deck", 0.36, 0.2 * k, (0.36, 0.48))
        p.quad([(a, y1, z), (a, y0, z), (m, y0, top), (m, y1, top)], "deck", 0.36, 0.2 * k, (0.52, 0.64))
        for y, s, t in ((y0, a, b), (y1, b, a)):
            p.face([(s, y, z), (t, y, z), (m, y, top)], [uv("render", c / 24, h) for c, h in ((0.1, 0.78), (0.9, 0.78), (0.5, 0.2))])


def vaulted_stores(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, vaults=5, high=0.060, first=0):
    """Low plastered stores, each below a barrel vault of its own, with painted doors in round arches to the sea."""
    p.at()
    if level == 2:
        return far_stores(p, x0, x1, y0, y1, (vaults + 1) // 2, high)
    wide, n = (x1 - x0) / vaults, (5, 3)[level]
    for k in range(vaults):
        a, z = x0 + k * wide, QUAY + high + 0.012 * ((k + first) % 2)
        b, rise, i0 = a + wide, wide * 0.44, k + first
        arc = [(a + wide / 2 - wide / 2 * math.cos(math.pi * i / n), z + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i, ((c, e), (d, f)) in enumerate(zip(arc, arc[1:])):
            p.quad([(c, y0, e), (d, y0, f), (d, y1, f), (c, y1, e)][1:] + [(c, y0, e)], "deck", 0.36, 0.23 * k + 0.05 * i, (0.34 + 0.3 * i / n, 0.34 + 0.3 * (i + 1) / n))
        for y, points in ((y0, arc), (y1, arc[::-1])):
            shape = [(points[0][0], QUAY), (points[-1][0], QUAY), *points[::-1]]
            p.face([(c, y, e) for c, e in shape], [p.sheet.uv("render", (3 * (i0 % 8) + 0.1 + 0.8 * (c - a) / wide) / 24, 0.78 - 0.64 * (e - QUAY) / (z + rise - QUAY)) for c, e in shape])
        for side, x in ((1, b), (-1, a)):  # ends of the row, and where the neighbour is lower
            if k == (vaults - 1 if side > 0 else 0) or (k + first) % 2:
                c, d = ((x, y0), (x, y1)) if side > 0 else ((x, y1), (x, y0))
                blank(p, [(*c, QUAY), (*d, QUAY), (*d, z), (*c, z)], i0)
        m, w = (a + b) / 2, wide * 0.29
        arch(p, level, (m - w, y0), (m + w, y0), QUAY, high + rise * 0.45, ("hull_blue", "box_green", "timber")[i0 % 3], 0.003)
        if level == 0:
            p.quad([(m - 0.002, y0 - 0.0045, QUAY), (m + 0.002, y0 - 0.0045, QUAY), (m + 0.002, y0 - 0.0045, QUAY + high * 0.9), (m - 0.002, y0 - 0.0045, QUAY + high * 0.9)], "dark", 0.01)
    if level == 0:  # step in front
        slab(p, x0, y0 - 0.022, x1, y0, QUAY, QUAY + 0.007, "quay", "deck", (0, 0.15), "frl")


def passenger_hall(p, level, x0, x1, y0=BACK - 0.02, y1=LAND - 0.03):
    """Sea terminal of the 1960s: glass front below a folded roof, one side of each fold painted blue, on slender columns, and a tall slab with a lit stair."""
    p.at()
    body, z, rise, n = y0 + (0.060 if level == 0 else 0.0), QUAY + 0.125, 0.050, (8, 5, 3)[level]
    m = x1 - 0.13  # the slab stands at the right end
    if level == 0:
        for i, h in enumerate((QUAY, QUAY + 0.066)):
            p.panel([(x0, body, h), (m, body, h), (m, body, h + 0.055), (x0, body, h + 0.055)], "glass", 0.3 * i)
        slab(p, x0, body - 0.012, m, body + 0.01, QUAY + 0.055, QUAY + 0.066, "house", "", PALE, "frl")
        slab(p, x0, body - 0.002, m, body + 0.01, z - 0.004, z, "house", "", PALE, "f")
        for k in range(4):
            x = x0 + 0.10 + k * (m - x0 - 0.2) / 3
            p.quad([(x - 0.026, body - 0.003, QUAY), (x + 0.026, body - 0.003, QUAY), (x + 0.026, body - 0.003, QUAY + 0.048), (x - 0.026, body - 0.003, QUAY + 0.048)], "dark", 0.05)
        cells(p, (m, y1), (x0, y1), QUAY, z, "wwbwwdwwbww")
        cells(p, (x0, y1), (x0, body), QUAY, z, "wbwbw", 2)
    else:
        p.panel([(x0, body, QUAY), (m, body, QUAY), (m, body, z), (x0, body, z)], "glass")
        slab(p, x0, body, m, y1, QUAY, z, "render", "", offset=2 / 24, sides="bl")
    wide, far = (m - x0) / n, y1 + (0.012 if level == 0 else 0)
    for k in range(n):
        a = x0 + k * wide
        c, b = a + wide / 2, a + wide
        for u, v, e, f in ((a, c, z, z + rise), (c, b, z + rise, z)):
            p.quad([(v, y0, f), (v, far, f), (u, far, e), (u, y0, e)], "deck" if u == a else "hull_blue", 0.4, 0.17 * k, CONCRETE if u == a else (0.44, 0.58))
            if level == 0:  # underside where it stands out
                p.panel([(u, y0, e - 0.001), (u, body, e - 0.001), (v, body, f - 0.001), (v, y0, f - 0.001)], "house", rows=PALE)
        for y, s, t in ((body, a, b), (y1, b, a)):
            p.face([(s, y, z), (t, y, z), (c, y, z + rise)], [p.sheet.uv("glass", q, h) for q, h in ((0.1, 0.9), (0.2, 0.9), (0.15, 0.2))])
        if level == 0:
            strut(p, (a + wide * 0.02, y0 + 0.010, QUAY), (a + wide * 0.02, y0 + 0.010, z), 0.009, "house")
    if level == 0:
        for u, v in ((x0, 1), (m, -1)):  # ends of the roof
            strut(p, (u, y0, z), (u, y1, z), 0.008, "quay")
    top = QUAY + 0.40
    slab(p, m, y0 + 0.02, x1, y1, QUAY, z + rise + 0.012, "render", "stained", offset=2 / 24, sides="frbl" if level < 2 else "rbl")
    concrete_block(p, m + 0.014, y0 + 0.004, x1 - 0.014, y0 + 0.074, QUAY, top)
    if level == 2:
        return
    slab(p, m + 0.011, y0 + 0.001, x1 - 0.011, y0 + 0.077, top - 0.075, top - 0.030, "hull_blue", "", (0.18, 0.33))
    for s in (0, 1) if level == 0 else (0.5,):  # lit stair behind glass
        x = m + 0.034 + s * 0.030
        w = 0.009 if level == 0 else 0.018
        p.quad([(x, y0 + 0.001, QUAY + 0.07), (x + w * 2, y0 + 0.001, QUAY + 0.07), (x + w * 2, y0 + 0.001, top - 0.095), (x, y0 + 0.001, top - 0.095)], "glass", 1 / 64, 0.1 + s * 0.2)
    if level == 0:
        slab(p, m + 0.006, y0 - 0.004, x1 - 0.006, y0 + 0.082, top, top + 0.010, "house", "stained", PALE)
        strut(p, (m + 0.045, y0 + 0.05, top + 0.01), (m + 0.045, y0 + 0.05, top + 0.12), 0.007, "steel")
        roll(p, (m + 0.075, y0 + 0.045, top + 0.01), (m + 0.075, y0 + 0.045, top + 0.028), 0.012, 6, "steel")


def round_silos(p, level, x0, y1=LAND - 0.03, columns=3, r=0.082, high=0.31, quay=-1.20):
    """Grain silos: two rows of free-standing round bins, a gallery on top, a lift tower at the left and a conveyor to the quay."""
    p.at()
    top, n, m, a = QUAY + high, (12, 6)[min(level, 1)], y1 - 2 * r, x0 + 0.11
    for i in range(columns if level < 2 else 0):
        for y in (y1 - r, y1 - 3 * r):
            roll(p, (a + r + 2 * r * i, y, QUAY), (a + r + 2 * r * i, y, top), r * 0.98, n, "stained", caps="b", cap="deck", around=1.0, phase=math.pi / n)
    end = a + 2 * r * columns
    if level == 2:
        slab(p, a, y1 - 3.9 * r, end - 0.1 * r, y1 - 0.1 * r, QUAY, top, "stained", "deck")
    slab(p, a - 0.01, m - 0.045, end - 0.02, m + 0.045, top, top + 0.055, "shed", "roof_grey", (0.05, 0.36))
    concrete_block(p, x0, m - 0.075, a, m + 0.075, QUAY, top + 0.13)
    if level == 2:
        return
    x, foot = x0 + 0.055, QUAY + 0.16
    p.bar((x, m - 0.07, top + 0.02), (x, quay, foot), 0.036, "ochre", caps=True)
    p.bar((x, quay + 0.012, QUAY), (x, quay + 0.012, foot), 0.020, "ochre")
    if level == 0:
        p.bar((x, BACK - 0.02, QUAY), (x, BACK - 0.02, QUAY + 0.255), 0.014, "ochre")
        strut(p, (x, quay - 0.012, foot), (x, quay - 0.040, QUAY + 0.05), 0.022, "steel")
        for i in range(5):  # stair windows of the tower
            h = QUAY + 0.05 + i * 0.075
            p.quad([(x - 0.02, m - 0.0775, h), (x + 0.02, m - 0.0775, h), (x + 0.02, m - 0.0775, h + 0.034), (x - 0.02, m - 0.0775, h + 0.034)], "glass", 3 / 64, 0.07 * i)
        slab(p, x0 - 0.004, m - 0.079, a + 0.004, m + 0.079, top + 0.12, top + 0.134, "quay", "stained", (0, 0.15))


def khan(p, level, x0=0.30, y0=-0.37, x1=0.75, y1=0.38, storey=0.062, step=0.056):
    """Merchants' house round a courtyard with palms: arcade below, windows above, flat roofs, a gate to the road."""
    p.at()
    z, top, t = QUAY, QUAY + 2 * storey, 0.115
    outer = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    a, b, c, d = x0 + t, y0 + t, x1 - t, y1 - t
    inner = ((a, b), (a, d), (c, d), (c, b))
    for k in range(4):
        u, v = outer[k], outer[(k + 1) % 4]
        n = round(math.dist(u, v) / step)
        if level == 0:
            cells(p, u, v, z + storey, top, "w" * n, k)
            blank(p, [(*u, z), (*v, z), (*v, z + storey), (*u, z + storey)], k)
        else:
            p.panel([(*u, z + storey), (*v, z + storey), (*v, top), (*u, top)], "render", 2 / 24)
            blank(p, [(*u, z), (*v, z), (*v, z + storey), (*u, z + storey)], k)
        if level < 2 and k in (0, 1, 3):
            n = n if level == 0 else n // 2
            for i in range(n):
                q = lambda s: (u[0] + (v[0] - u[0]) * (i + s) / n, u[1] + (v[1] - u[1]) * (i + s) / n)
                arch(p, level, q(0.16 + 0.1 * level), q(0.84 - 0.1 * level), z, storey * 0.82)
        u, v = inner[k], inner[(k + 1) % 4]
        if k in (1, 2, 0):  # the wall that looks away from every camera has no arches
            n = max(round(math.dist(u, v) / step / 1.1), 3)
            for i in range(n if level == 0 else 0):
                q = lambda s: (u[0] + (v[0] - u[0]) * (i + s) / n, u[1] + (v[1] - u[1]) * (i + s) / n)
                arch(p, level, q(0.14), q(0.86), z + storey, storey * 0.8)
        blank(p, [(*u, z), (*v, z), (*v, top), (*u, top)], k + 3)
    for e in ((x0, y0, x1, b), (x0, d, x1, y1), (x0, b, a, d), (c, b, x1, d)):
        lane(p, *e, top, "deck", CONCRETE, e[0] + e[1])
    m = (y0 + y1) / 2
    if level == 2:
        return
    slab(p, x0 - 0.014, m - 0.055, x0 + 0.05, m + 0.055, z, top + 0.030, "render", "deck", (0.13, 0.19))
    arch(p, level, (x0 - 0.014, m + 0.034), (x0 - 0.014, m - 0.034), z, 0.100, "timber", 0.003, 0.006)
    if level == 0:  # stair houses on the roof
        for x, y in ((x0 + 0.055, y1 - 0.06), (x1 - 0.055, y0 + 0.06)):
            slab(p, x - 0.034, y - 0.034, x + 0.034, y + 0.034, top, top + 0.044, "render", "deck", (0.14, 0.24))
    if level == 0:  # parapet seen from both sides, water tanks
        for k in range(4):
            u, v = outer[k], outer[(k + 1) % 4]
            p.panel([(*u, top), (*v, top), (*v, top + 0.012), (*u, top + 0.012)], "deck", 0, CONCRETE)
            (c0, d0), (c1, d1) = [(min(max(e, x0 + 0.0006), x1 - 0.0006), min(max(f, y0 + 0.0006), y1 - 0.0006)) for e, f in (u, v)]
            p.panel([(c1, d1, top), (c0, d0, top), (c0, d0, top + 0.012), (c1, d1, top + 0.012)], "deck", 0, CONCRETE)
        for x, y in ((x1 - 0.05, 0.16), (x0 + 0.05, -0.18))[:2 if step < 0.06 else 1]:
            roll(p, (x, y, top), (x, y, top + 0.030), 0.015, 7, "steel", around=0.3)
    for y in (-0.10, 0.11) if step < 0.06 else (0.02,):
        date(p, level, (a + c) / 2, y, 0.19, 0.082)


SHOPS = ((0.105, "box_red", 1), (0.090, "box_blue", 2), (0.125, "box_ochre", 1), (0.085, "box_green", 1), (0.110, "box_red", 2), (0.105, "box_blue", 1), (0.120, "box_ochre", 2))


def bazaar(p, level, x0=-0.235, x1=-0.035, y=-0.36):
    """Flat-roofed shops of one and two storeys on the road into town, their awnings over the pavement."""
    p.at()
    # width, awning, storeys; far away one house stands for two or for four
    shops = SHOPS if level == 0 else [(SHOPS[k][0] + sum(s[0] for s in SHOPS[k + 1:k + 2 * level]), *SHOPS[k][1:]) for k in range(0, 7, 2 * level)]
    for k, (wide, strip, storeys) in enumerate(shops):
        a, b, high = y, y + wide, 0.066 + 0.056 * (storeys - 1) + 0.006 * (k % 3)
        top, back = QUAY + high, x0 + 0.03 * (k % 2)
        y = b
        if level == 0:
            cells(p, (x1, a), (x1, b), QUAY, QUAY + 0.066, "dd", k)
            if storeys == 2:
                cells(p, (x1, a), (x1, b), QUAY + 0.066, top, "ww", k + 2)
            else:
                blank(p, [(x1, a, QUAY + 0.066), (x1, b, QUAY + 0.066), (x1, b, top), (x1, a, top)], k)
            cells(p, (back, b), (back, a), QUAY, top, "wb", k + 1)
        else:
            slab(p, back, a, x1, b, QUAY, top, "render", "", offset=2 / 24, sides="rl")
        for u, v in (((back, a), (x1, a)), ((x1, b), (back, b))):
            points = [(*u, QUAY), (*v, QUAY), (*v, top), (*u, top)]
            if k % 3 == 1:
                p.quad(points, "hull_red" if k == 1 else "hull_blue", 0.1, 0.2, (0.44, 0.58))
            else:
                blank(p, points, k + 4)
        lane(p, back, a, x1, b, top, "deck", CONCRETE, 0.21 * k)
        if level == 0 and storeys == 2:  # stair house and washing-line posts
            slab(p, back + 0.02, a + 0.02, back + 0.07, a + 0.066, top, top + 0.036, "render", "deck", (0.14, 0.22))
        awning(p, level, (x1, a + 0.006), (x1, b - 0.006), 0.058, QUAY + 0.062, 0.018, strip)


def dhow(p, level, x, y, turn, sail=False, strip="hull_blue", long=0.34):
    """Wooden trader with a high stern, a mast that leans forward and one long yard, its sail furled or set."""
    p.at(x, y, 0, turn)
    if level == 2:
        p.hull(long, long * 0.30, DEEP / 4, 0.060, "timber", "timber", ((0, 0.6), (0.4, 1), (1, 0.04)), 0.045)
        if sail:
            p.face([(0, -long * 0.5, 0.105), (0.04, long * 0.4, 0.105), (0, long * 0.36, 0.33)], [p.sheet.uv("house", s, t) for s, t in ((0.02, 0.76), (0.12, 0.76), (0.12, 0.71))])
            p.face([(0.04, long * 0.4, 0.105), (-0.0008, -long * 0.5, 0.105), (-0.0008, long * 0.36, 0.33)], [p.sheet.uv("house", s, t) for s, t in ((0.12, 0.76), (0.02, 0.76), (0.12, 0.71))])
        return p.at()
    shaped_hull(p, level if level == 0 else 2, long, long * 0.30, 0.048, "timber", "timber", DHOW, 0.050, 0.012, (1, 3))
    h, w = long / 2, long * 0.15
    slab(p, -w * 0.74, h * 0.62, w * 0.74, h * 0.97, 0.040, 0.082, strip, "timber", (0.14, 0.33))  # poop
    foot, peak, tack = (0, -0.02, 0.04), (0, -0.05, 0.215), (0.012, -h * 1.05, 0.105)
    head = (0.012, h * 0.72, 0.330)
    strut(p, foot, peak, 0.012, "timber", 0.008)
    if level == 0 or sail:
        strut(p, tack, head, 0.009 if level == 0 else 0.012, "timber", 0.006)
    if sail:
        clew, uv = (0.050, h * 0.80, 0.105), p.sheet.uv
        marks = [uv("house", s, t) for s, t in ((0.02, 0.76), (0.12, 0.76), (0.12, 0.71))]
        p.face([tack, clew, head], marks)
        p.face([(q[0] - 0.0008, q[1], q[2]) for q in (clew, tack, head)], marks)
    else:
        a, b = np.array(tack), np.array(head)
        p.bar(a + (b - a) * 0.10 - (0, 0, 0.007), a + (b - a) * 0.86 - (0, 0, 0.007), 0.016, "house")
    if level == 0:
        strut(p, peak, (0, h * 0.55, 0.082), 0.004, "dark")
        slab(p, -0.026, 0.0, 0.026, h * 0.45, 0.034, 0.062, "pallets", "pallets", (0.1, 0.5))
        slab(p, -0.020, h * 0.64, 0.020, h * 0.66, 0.082, 0.094, "timber")
    p.at()


# The two models

def middle(p, q, level, rich):
    """What both share: sea terminal, bazaar and khan at the head of the centre pier, stores beside them, dhows at the free quays.
    rich: with all the clutter that only the large one can afford."""
    passenger_hall(p, level, -0.80, -0.04)
    bazaar(p, level)
    khan(p, level, step=0.056 if rich else 0.085)
    vaulted_stores(p, level, 0.31, 0.94, vaults=5)
    for k, (x, y) in enumerate(((-0.74, -1.17), (-0.57, -1.18), (-0.40, -1.165))[:3 if rich else 2]):
        stall(p, level, x, y, ("box_red", "box_ochre", "box_blue")[k], first=3 * k)
    for k, (x, y, turn) in enumerate(((0.40, -1.20, 0), (0.47, -1.19, 6), (0.55, -1.21, -4), (0.44, -1.12, 0))):
        if level < (1 if k > 1 else 2) and (rich or k < 3):
            sacks(p, level, x, y, turn, 0.056, 0.070, 0.036 + 0.008 * (k % 2), (3 * k) % 16)
    if level < 2:
        crates(p, level, -0.16, -1.20, 8, ((-0.042, 0, 0, 0.066, 0.072, 0.052), (0.036, 0.006, 0, 0.060, 0.062, 0.042), (-0.030, 0.002, 0.052, 0.050, 0.046, 0.036))[:3 - level])
        lorry_1950(p, level, 0.42, -0.945, 90, "box_ochre", "sacks")
    if level == 0 and rich:
        lorry_1950(p, level, 0.145, -0.62, 0, "box_blue", "tilt")
    if level == 0:
        for x, y, strip, turn in ((-0.62, -0.985, "box_grey", 90), (-0.30, -0.945, "hull_blue", 90), (0.11, 0.05, "box_green", 0), (0.19, 0.25, "box_grey", 0))[:4 if rich else 2]:
            car(p, x, y, strip, turn)
    if level == 0 and rich:
        barrels(p, level, 0.66, -1.17, 0, ((0, 0), (0.024, 0.002), (0.012, 0.022), (0.036, 0.024)), "hull_blue")
    for k, x in enumerate((-0.92, -0.66, -0.40, -0.14, 0.34, 0.60, 0.86)):
        if (rich or k not in (2, 5)) if level < 2 else k in (1, 4):
            date(p, level, x, PALMS, 0.165 + 0.022 * (k * 5 % 3), 0.080 + 0.006 * (k % 2))
    edge_fittings(p, level, -1.15, -0.55, -1.31, 0.22 if rich else 0.35, ladder=-0.56)
    edge_fittings(p, level, 0.55, 0.83, -1.31, 0.22 if rich else 0.35, ladder=0.57)
    dhow(q, level, -0.84, -1.395, 90, sail=True)
    if level == 0 or rich:
        dhow(q, level, 0.70, -1.40, -88, strip="hull_red", long=0.30)


def large(p, q, level):
    ground(p, level, EDGES[1])
    middle(p, q, level, True)
    tank_farm(p, level, -2.36, -0.84, -1.84, -0.49, ((-2.23, -0.665, 0.108, 0.150), (-1.98, -0.665, 0.108, 0.150)))
    vaulted_stores(p, level, -1.76, -1.16, vaults=5, first=1)
    round_silos(p, level, 1.72)
    long_shed(p, level, 1.03, 1.62, BACK, LAND - 0.03, high=0.105, wall="shed", roof="roof", rise=0.05, monitor=False)
    quay_crane(p, level, -1.06, -1.20, 0, "ochre", 50, 0.36, 0.28, "crate")
    for k, (x, y) in enumerate(((-1.08, -0.72), (-0.93, -0.70), (-1.02, -0.58), (1.10, -1.135))):
        stall(p, level, x, y, ("box_ochre", "box_blue", "box_red")[k % 3], first=2 * k)
    for k, x in enumerate((-2.28, -2.04, -1.80, -1.56, -1.30, 1.18, 1.44, 1.96, 2.22)):
        if level < 2 or k % 3 == 0:
            date(p, level, x, PALMS, 0.165 + 0.022 * (k * 7 % 3), 0.082)
    if level < 2:
        timber_stack(p, -2.18, -1.20, 0.075, 0.15, 0.050, QUAY, level)
        lorry_1950(p, level, -1.55, -0.945, -90, "box_green", "sacks")
        lorry_1950(p, level, 1.36, -0.985, 90, "box_blue", "crate")
    for k in range(4 if level == 0 else 0):
        sacks(p, level, 2.04 + 0.064 * k, -1.155, 0, 0.054, 0.072, 0.038, 3 * k)
    edge_fittings(p, level, 0.87, 1.17, -1.23)
    for x in (-1.80, 1.66):
        high_mast(p, level, x, -0.875, 0.40)


def small(p, q, level):
    ground(p, level, EDGES[2])
    middle(p, q, level, False)
    vaulted_stores(p, level, -1.30, -0.90, vaults=3, first=1)
    round_silos(p, level, 1.03, columns=2, high=0.27)
    for k, x in enumerate((-1.22, 1.24)):
        if level < 2:
            date(p, level, x, PALMS, 0.18, 0.084)


def build(variant):
    def one(sheet, level):
        p, q = Site(sheet), Site(sheet)
        (large if variant == 1 else small)(p, q, level)
        return p, q if q.faces else None
    return one
