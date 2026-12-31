"""The model port_centre_europe, built by tools/3d/waterfront.py: the town side of the ports of Europe and North America.

build(1) is the large one (three finger piers), build(2) the small one (one pier), both in map units: vanilla's
meshes are half as big and carry scale = 2. Measured on european_port_01 and _02 and on the locators in ports.txt:
  - the sea edge is stepped, EDGES; a pier's landward end (0.51 either way at most) lies exactly on it at
    x -2.10, y -1.30;  x 0.15, y -1.68;  x 2.05, y -1.14, so nothing of ours goes further out there
  - level ground ends at y -0.50, but for a tongue with the road into town, 1.0 wide, that goes to y 0.50
From sea to land: goods (and the centre block), RAIL, ROAD, then a row of buildings between BACK and LAND.
The pieces take their own coordinates, so that the port centres of the other regions can import them.
"""
from docks import *
from models.port_docks import (slab, lane, picture_box, roll, strut, disc, cells, bollard, quay_ladder, hipped, transit_shed,
                              hoist_warehouse, quay_crane, wagon, shunter, lorry_1950, crates, sacks, barrels, timber_stack, heap,
                              signal_mast, lighter)
from models.port_container import high_mast, gate, car, harbour_tug

EDGES = {1: ((-3.00, -1.30, -1.30), (-1.30, -0.62, -1.14), (-0.62, 1.02, -1.68), (1.02, 2.91, -1.14)),  # x0, x1, y
         2: ((-1.50, -0.62, -1.14), (-0.62, 1.02, -1.68), (1.02, 1.50, -1.14))}
RAIL, ROAD, BACK, LAND = (-1.09, -1.00), (-1.00, -0.89), -0.84, -0.50
AVENUE, TONGUE = (0.07, 0.25), (-0.50, 0.50, 0.50)  # road from the pier into town; x0, x1, y of the tongue
CONCRETE = (0.30, 0.64)  # band of the strip deck without wheel tracks at its rim and bollards
PALE = (0.70, 0.77)  # band of the strip house without windows


class Site(Part):
    """Part whose pieces can be turned as a whole: after stand(), the frames that they set count from there."""
    base = (0, 0, 0)

    def stand(self, x=0, y=0, turn=0):
        self.base = (x, y, turn)
        return self.at()

    def at(self, x=0, y=0, z=0, turn=0):
        a, b, t = self.base
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        return super().at(a + c * x - s * y, b + s * x + c * y, z, turn + t)


# Ground

def apron(p, level, edges, tongue=TONGUE, avenue=AVENUE):
    """Quay wall, paving, railway and roads. edges as in EDGES, from left to right."""
    left, right, low = edges[0][0], edges[-1][1], -0.03
    line = []
    for x0, x1, y in edges:
        line += [(x0, y), (x1, y)]
    a, b, end = tongue
    land = [(right, LAND), (b, LAND), (b, end), (a, end), (a, LAND), (left, LAND)]
    ring = line + land
    for k, c in enumerate(ring):
        d = ring[(k + 1) % len(ring)]
        if c == d:
            continue
        if k < len(line) - 1:  # towards the sea: fenders above, dark below as under the piers
            p.wall_of(c, d, low, QUAY, "quay", 0.17 * k)
            p.wall_of(c, d, DEEP, low, "dark")
        else:
            p.panel([(*c, DEEP), (*d, DEEP), (*d, QUAY), (*c, QUAY)], "deck", 0.13 * k, CONCRETE)
    r0, r1 = avenue
    for k, (x0, x1, y) in enumerate(edges):
        rim = 0.014 if level == 0 else 0.0
        if rim:  # coping
            lane(p, x0, y, x1, y + rim, QUAY, "quay", (0, 0.15), 0.3 * k)
        deep = RAIL[0] - y - rim
        n = max(round(deep / (0.10, 0.20, 9)[level]), 1)
        parts = ((x0, r0), (r1, x1)) if x0 < r0 < x1 else ((x0, x1),)
        for i in range(n):
            for c, d in parts:
                lane(p, c, y + rim + deep * i / n, d, y + rim + deep * (i + 1) / n, QUAY, "deck", ((0, 0.5), (0.5, 1))[i % 2] if n > 1 else (0, 1), 0.31 * i + 0.17 * k)
        if len(parts) == 2:
            lane(p, r0, y + rim, r1, RAIL[0], QUAY, "asphalt")
    lane(p, left, RAIL[0], right, RAIL[1], QUAY, "rail")
    lane(p, left, ROAD[0], right, ROAD[1], QUAY, "asphalt")
    for x0, x1 in ((left, r0), (r1, right)):
        lane(p, x0, ROAD[1], x1, LAND, QUAY, "deck", (0.05, 0.95), 0.2)
    lane(p, r0, ROAD[1], r1, end, QUAY, "asphalt", offset=0.4)
    for x0, x1 in ((a, r0), (r1, b)):
        n = (4, 2, 1)[level]
        for i in range(n):
            lane(p, x0 + (x1 - x0) * i / n, LAND, x0 + (x1 - x0) * (i + 1) / n, end, QUAY, "deck", ((0.14, 0.5), (0.5, 0.86))[i % 2] if n > 1 else CONCRETE, x1 + 0.37 * i)


def edge_fittings(p, level, x0, x1, y, step=0.22, ladder=None):
    """Bollards and a ladder on a stretch of the edge that no pier covers; the strip quay has its fenders painted on."""
    if level:
        return
    p.at()
    n = max(round((x1 - x0) / step), 1)
    for k in range(n):
        bollard(p, level, x0 + (x1 - x0) * (k + 0.5) / n, y + 0.016, size=0.009)
    if ladder:
        quay_ladder(p, ladder, y, "f")


def yard_wall(p, level, x0, x1, y=LAND + 0.018, high=0.045):
    """Brick wall that closes a gap between two buildings on the land side."""
    if level == 0:
        slab(p, x0, y - 0.006, x1, y + 0.006, QUAY, QUAY + high, "brick", "deck", (0.86, 1), "fb")


def garage(p, level, x0, y0, x1, y1, high=0.080, doors=4):
    """Low brick garage or workshop with a flat roof, along y, its doors to -x."""
    p.at()
    slab(p, x0, y0, x1, y1, QUAY, QUAY + high, "brick", "stained", (0.86, 1))
    if level < 2:
        slab(p, x0 - 0.008, y0 - 0.006, x1 + 0.006, y1 + 0.006, QUAY + high, QUAY + high + 0.008, "quay", "roof_grey" if level else "stained", (0, 0.15))
    for k in range(doors if level == 0 else 0):
        y, w = y0 + (y1 - y0) * (k + 0.5) / doors, 0.030
        p.quad([(x0 - 0.002, y + w, QUAY), (x0 - 0.002, y - w, QUAY), (x0 - 0.002, y - w, QUAY + 0.062), (x0 - 0.002, y + w, QUAY + 0.062)], "shed", 68 / 1024, 34 / 1024, (28 / 66, 0.94))


# Buildings; those in the back row stand between BACK and LAND and turn their doors to the sea

def long_shed(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, **options):
    """transit_shed of the piers, turned: it runs along x, bank and doors to the sea."""
    p.stand((x0 + x1) / 2, (y0 + y1) / 2, -90)
    transit_shed(p, level, (y0 - y1) / 2, (x0 - x1) / 2, (y1 - y0) / 2, (x1 - x0) / 2, **options)
    p.stand()


def store_house(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, **options):
    """hoist_warehouse of the piers, turned the same way."""
    p.stand((x0 + x1) / 2, (y0 + y1) / 2, -90)
    hoist_warehouse(p, level, (y0 - y1) / 2, (x0 - x1) / 2, (y1 - y0) / 2, (x1 - x0) / 2, **options)
    p.stand()


def door(p, x, y, wide=0.06, high=0.07, z=QUAY):
    """Sliding door in a wall that looks to the sea."""
    p.quad([(x - wide / 2, y - 0.003, z), (x + wide / 2, y - 0.003, z), (x + wide / 2, y - 0.003, z + high), (x - wide / 2, y - 0.003, z + high)], "shed", 68 / 1024, 34 / 1024, (28 / 66, 0.94))


def concrete_block(p, x0, y0, x1, y1, z0, z1, top="stained", sides="frbl"):
    """Tall block of concrete slabs 0.08 wide. panel() would blow the picture up to the height of the wall."""
    for key, c, d in (("f", (x0, y0), (x1, y0)), ("r", (x1, y0), (x1, y1)), ("b", (x1, y1), (x0, y1)), ("l", (x0, y1), (x0, y0))):
        if key in sides:
            p.quad([(*c, z0), (*d, z0), (*d, z1), (*c, z1)], "deck", math.dist(c, d) / 1.6, 0.05, (0.34, 0.64))
    lane(p, x0, y0, x1, y1, z1, top)


def bank(p, level, x0, x1, y, z=QUAY, roof=0.088):
    """Loading bank with a canopy in front of a wall that looks to the sea."""
    slab(p, x0, y - 0.034, x1, y, z, z + 0.018, "quay", "deck", (0, 0.5), "frl")
    if level == 0:
        slab(p, x0, y - 0.046, x1, y, z + roof, z + roof + 0.007, "steel", sides="frl")
        p.panel([(x0, y, z + roof), (x1, y, z + roof), (x1, y - 0.046, z + roof), (x0, y - 0.046, z + roof)], "dark")
    else:  # seen from above only
        p.panel([(x0, y - 0.046, z + roof), (x1, y - 0.046, z + roof), (x1, y, z + roof + 0.007), (x0, y, z + roof + 0.007)], "steel")


def shell_warehouse(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, vaults=4, high=0.115, rise=0.055):
    """Concrete warehouse of the 1950s below a row of shell vaults, glazed at both ends."""
    p.at()
    z, wide, n = QUAY + high, (x1 - x0) / vaults, (6, 4, 2)[level]
    if level == 0:
        for k in range(vaults):
            a = x0 + k * wide
            cells(p, (a, y0), (a + wide, y0), QUAY, z, "wb", k)
            door(p, a + wide * 0.75, y0, 0.066, 0.082)
        cells(p, (x1, y0), (x1, y1), QUAY, z, "bwb", 3)
        cells(p, (x1, y1), (x0, y1), QUAY, z, "wbw" * 2, 5)
        cells(p, (x0, y1), (x0, y0), QUAY, z, "bwb", 1)
    else:
        slab(p, x0, y0, x1, y1, QUAY, z, "render", "", offset=1 / 24)
    uv, over = p.sheet.uv, 0.010 if level < 2 else 0.0
    for k in range(vaults):
        a = x0 + k * wide
        arc = [(a + wide / 2 - wide / 2 * math.cos(math.pi * i / n), z + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i, ((c, e), (d, f)) in enumerate(zip(arc, arc[1:])):
            t0, t1 = (abs(1 - 2 * j / n) * 0.9 + 0.05 for j in (i, i + 1))
            p.face([(c, y0 - over, e), (d, y0 - over, f), (d, y1 + over, f), (c, y1 + over, e)], [uv("stained", s + 0.23 * k, t) for s, t in ((0, t0), (0, t1), (0.3, t1), (0.3, t0))])
        for y, points in ((y0, arc), (y1, arc[::-1])):
            p.face([(c, y, e) for c, e in points[1:-1][::-1] + [points[0], points[-1]]] if n > 2 else [(c, y, e) for c, e in (points[0], points[2], points[1])],
                   [uv("glass", c * 1.4, 0.95 - (e - z) / rise * 0.9) for c, e in (points[1:-1][::-1] + [points[0], points[-1]] if n > 2 else (points[0], points[2], points[1]))])
            if level == 0 and y == y0:  # soffit of the shell, seen from the sea
                for (c, e), (d, f) in zip(points, points[1:]):
                    p.panel([(c, y - over, e - 0.001), (c, y, e - 0.001), (d, y, f - 0.001), (d, y - over, f - 0.001)], "dark")
    if level < 2:
        bank(p, level, x0 + 0.02, x1 - 0.02, y0, roof=0.094)


def cold_store(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, high=0.27):
    """Windowless block of concrete slabs with a blue band, cooling plant on the roof and a lower engine house on the left."""
    p.at()
    z, m = QUAY + high, x0 + (x1 - x0) * 0.24
    concrete_block(p, m, y0, x1, y1, QUAY, z)
    slab(p, x0, y0 + 0.05, m, y1, QUAY, QUAY + 0.13, "brick", "stained", sides="fbl")
    slab(p, m - 0.003, y0 - 0.003, x1 + 0.003, y1 + 0.003, z - 0.050, z - 0.020, "hull_blue", "" if level else "hull_blue", (0.18, 0.33))
    if level == 2:
        return
    bank(p, level, m + 0.02, x1 - 0.02, y0)
    for k in range(3):  # condensers
        x = m + 0.07 + k * (x1 - m - 0.14) / 2
        slab(p, x - 0.036, y0 + 0.07, x + 0.036, y1 - 0.09, z, z + 0.034, "steel", "stained")
        if level == 0:
            for y in (y0 + 0.105, y1 - 0.125):
                roll(p, (x, y, z + 0.034), (x, y, z + 0.043), 0.024, 8, "dark", around=0.2)
    if level:
        return
    slab(p, m - 0.004, y0 - 0.004, x1 + 0.004, y1 + 0.004, z - 0.008, z + 0.004, "quay", "", (0, 0.15))
    slab(p, x1 - 0.075, y1 - 0.075, x1 - 0.015, y1 - 0.015, z, z + 0.055, "deck", "stained", CONCRETE)  # lift house
    for k in range(3):
        door(p, m + 0.09 + k * (x1 - m - 0.18) / 2, y0, 0.046, 0.062, QUAY + 0.018)
    for s in (0, 0.012):  # ammonia pipes up the wall
        strut(p, (m - 0.02 - s, y0 + 0.12, QUAY + 0.13), (m - 0.02 - s, y0 + 0.12, z + 0.014), 0.008, "green")
        strut(p, (m - 0.022 - s, y0 + 0.12, z + 0.012), (m + 0.045, y0 + 0.12 + s, z + 0.012), 0.008, "green")
    for x in (x0 + 0.03, x0 + 0.07):
        roll(p, (x, y1 - 0.06, QUAY + 0.13), (x, y1 - 0.06, QUAY + 0.23), 0.011, 6, "dark", 0.010, cap="dark")


def control_tower(p, level, x, y, high=0.40, half=0.045, z=QUAY):
    """Square shaft with a flared eight-sided lookout, glazed all round and lit at night, radar and aerials."""
    p.at(x, y, z)
    n, top = (6, 1, 1)[level], high
    for i in range(n):
        a, b = top * i / n, top * (i + 1) / n
        for k, (c, d) in enumerate((((-half, -half), (half, -half)), ((half, -half), (half, half)), ((half, half), (-half, half)), ((-half, half), (-half, -half)))):
            window = level == 0 and k in (0, 1) and i
            p.quad([(*c, a), (*d, a), (*d, b), (*c, b)], "render", 1 / 24, (3 * ((i + 2 * k) % 8) + 2 * window) / 24, (0, 1) if window else (0.15, 0.78))
    sides, turn = (8, 6, 4)[level], math.pi / (8, 6, 4)[level]
    ring = half * 1.30
    if level < 2:
        roll(p, (0, 0, top - 0.004), (0, 0, top + 0.012), half * 1.05, sides, "house", ring * 1.18, "b", "steel", around=0.2, rows=PALE, phase=turn)
        top += 0.012
    glass = 0.042
    for k in range(sides):  # panes lean outwards
        c, d = (2 * math.pi * j / sides + turn for j in (k, k + 1))
        p.quad([(ring * math.cos(c), ring * math.sin(c), top), (ring * math.cos(d), ring * math.sin(d), top),
                (ring * 1.14 * math.cos(d), ring * 1.14 * math.sin(d), top + glass), (ring * 1.14 * math.cos(c), ring * 1.14 * math.sin(c), top + glass)], "cab", 1 / 32, (3 * k % 32) / 32)
    top += glass
    roll(p, (0, 0, top), (0, 0, top + 0.012), ring * 1.28, sides, "hull_red", ring * 1.20, "ab" if level == 0 else "b", "stained", around=0.2, rows=(0.43, 0.58), phase=turn)
    top += 0.012
    if level == 2:
        return p.at()
    strut(p, (0.012, 0.012, top), (0.012, 0.012, top + 0.13), 0.010 if level else 0.008, "steel", 0.006)
    if level == 0:
        strut(p, (-0.020, 0.012, top), (-0.020, 0.012, top + 0.07), 0.006, "steel")
        strut(p, (-0.012, 0.012, top + 0.085), (0.036, 0.012, top + 0.085), 0.006, "steel")
        roll(p, (-0.012, -0.022, top), (-0.012, -0.022, top + 0.022), 0.008, 5, "steel")
        slab(p, -0.044, -0.026, 0.020, -0.018, top + 0.022, top + 0.030, "house", rows=PALE)  # radar scanner
        for k in range(8):  # rail of the gallery
            c, d = (2 * math.pi * j / 8 + turn for j in (k, k + 1))
            r, h = ring * 1.17, high + 0.028
            strut(p, (r * math.cos(c), r * math.sin(c), h), (r * math.cos(d), r * math.sin(d), h), 0.005, "steel")
    p.at()


def customs_office(p, level, x0, y0, x1, y1, storeys=3, storey=0.066, z=QUAY):
    """Customs and harbour office of the 1950s: flat roof, rows of windows, brick stair hall; the door looks to the sea."""
    p.at()
    top, hall = z + storeys * storey, x0 + (x1 - x0) * 0.30
    if level == 2:
        slab(p, x0, y0, x1, y1, z, top, "render", "stained", offset=2 / 24)
        return
    if level:
        for i in range(storeys):
            slab(p, x0, y0, x1, y1, z + i * storey, z + (i + 1) * storey, "render", "stained" if i == storeys - 1 else "", offset=(2 + 3 * i) / 24)
    else:
        n, m = max(round((x1 - x0) / 0.055), 2), max(round((y1 - y0) / 0.055), 2)
        for i in range(storeys):
            a, b = z + i * storey, z + (i + 1) * storey
            cells(p, (x0, y0), (x1, y0), a, b, "w" * n, i * 3)
            cells(p, (x1, y0), (x1, y1), a, b, ("w" * m)[1:] + "b", i + 2)
            cells(p, (x1, y1), (x0, y1), a, b, "w" * (n - 1) + "d" if i == 0 else "w" * n, i + 4)
            cells(p, (x0, y1), (x0, y0), a, b, ("w" * m)[1:] + "b", i + 5)
        # roof slab standing out, with a parapet that shows both its sides
        slab(p, x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, top, top + 0.010, "house", "stained", PALE)
        p.panel([(x0 - 0.012, y1 + 0.012, top), (x1 + 0.012, y1 + 0.012, top), (x1 + 0.012, y0 - 0.012, top), (x0 - 0.012, y0 - 0.012, top)], "dark")
        top += 0.010
    slab(p, hall - 0.036, y0 - 0.022, hall + 0.036, y0 + 0.05, z, top + 0.030, "brick", "stained", (0.86, 1) if level else (0.88, 1))
    p.quad([(hall - 0.020, y0 - 0.0245, z + 0.060), (hall + 0.020, y0 - 0.0245, z + 0.060), (hall + 0.020, y0 - 0.0245, top + 0.012), (hall - 0.020, y0 - 0.0245, top + 0.012)], "glass", 3 / 64, 0.1)
    if level:
        return
    p.quad([(hall - 0.024, y0 - 0.0245, z), (hall + 0.024, y0 - 0.0245, z), (hall + 0.024, y0 - 0.0245, z + 0.046), (hall - 0.024, y0 - 0.0245, z + 0.046)], "render", 0.8 / 24, 1.1 / 24, (0.35, 1))
    slab(p, hall - 0.042, y0 - 0.052, hall + 0.042, y0 - 0.022, z + 0.048, z + 0.054, "steel", sides="frl")
    p.panel([(hall - 0.042, y0 - 0.022, z + 0.048), (hall + 0.042, y0 - 0.022, z + 0.048), (hall + 0.042, y0 - 0.052, z + 0.048), (hall - 0.042, y0 - 0.052, z + 0.048)], "lamp")
    slab(p, x1 - 0.16, y0 + 0.07, x1 - 0.10, y0 + 0.12, top, top + 0.022, "steel")
    for k in range(2):
        roll(p, (x1 - 0.05, y0 + 0.06 + k * 0.05, top), (x1 - 0.05, y0 + 0.06 + k * 0.05, top + 0.020), 0.007, 5, "steel")


def plain_house(p, level, x0, y0, x1, y1, storeys=2, storey=0.064, roof="roof", z=QUAY):
    """Plastered house with a hipped roof and a chimney: canteen, pilots, watch."""
    p.at()
    top = z + storeys * storey
    if level:
        slab(p, x0, y0, x1, y1, z, top, "render", "", offset=2 / 24)
    else:
        n, m = max(round((x1 - x0) / 0.055), 2), max(round((y1 - y0) / 0.055), 2)
        for i in range(storeys):
            a, b = z + i * storey, z + (i + 1) * storey
            cells(p, (x0, y0), (x1, y0), a, b, "w" * n, i)
            cells(p, (x1, y0), (x1, y1), a, b, "d" + "w" * (m - 1) if i == 0 else "w" * m, i + 3)
            cells(p, (x1, y1), (x0, y1), a, b, "w" * n, i + 5)
            cells(p, (x0, y1), (x0, y0), a, b, "wb" * (m // 2) + "w" * (m % 2), i + 1)
    hipped(p, x0, y0, x1, y1, top, top + 0.045, roof)
    if level < 2:
        slab(p, x0 + 0.05, (y0 + y1) / 2 - 0.016, x0 + 0.078, (y0 + y1) / 2 + 0.004, top + 0.015, top + 0.062, "brick", "dark", (0.86, 1))


def oil_tank(p, level, x, y, r, high, strip="stained", z=QUAY):
    """Upright tank with a flat cone on top and stairs round it."""
    p.at(x, y, z)
    n = (12, 8, 5)[level]
    roll(p, (0, 0, 0), (0, 0, high), r, n, strip, caps="", around=1.0, phase=0.2)
    roll(p, (0, 0, high), (0, 0, high + r * 0.22), r * 1.02, n, "steel", 0.004, "", around=0.4, phase=0.2)
    if level == 0 and r > 0.08:
        turns = [(math.radians(200 + 28 * k), 0.006 + (high - 0.004) * k / 5) for k in range(6)]
        for (a, h), (b, g) in zip(turns, turns[1:]):
            strut(p, (r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), h), (r * 1.05 * math.cos(b), r * 1.05 * math.sin(b), g), 0.010, "ochre")
        slab(p, r * 0.2 - 0.008, -0.008, r * 0.2 + 0.008, 0.008, high + r * 0.12, high + r * 0.12 + 0.022, "steel")
    p.at()


def tank_farm(p, level, x0, y0, x1, y1, tanks, high=0.026):
    """Tanks (x, y, radius, height, strip) inside a wall that holds spilt oil."""
    p.at()
    t = 0.010
    if level < 2:
        for a, b, c, d in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
            slab(p, a, b, c, d, QUAY, QUAY + high, "quay", "deck", (0.2, 0.5), "fb" if c - a > d - b else "rl")
        if level == 0:  # ends of the long walls
            for y in (y0, y1 - t):
                slab(p, x0, y, x1, y + t, QUAY, QUAY + high, "quay", "", (0.2, 0.5), "rl")
    for tank in tanks:
        oil_tank(p, level, *tank)


def pipes(p, level, points, z=QUAY + 0.012, count=2, gap=0.016):
    """Bundle of pipes on low trestles along the points (x, y)."""
    if level == 2:
        return
    p.at()
    for k in range(count if level == 0 else 1):
        for (a, b), (c, d) in zip(points, points[1:]):
            strut(p, (a + k * gap, b + k * gap, z), (c + k * gap, d + k * gap, z), 0.010 if level == 0 else 0.016, ("green", "steel")[k % 2])


def grain_silo(p, level, x0, x1, y0=BACK, y1=LAND - 0.03, high=0.34, bins=3, quay=None):
    """Concrete grain elevator: round bins, gallery on top, lift tower on the right. quay: y of a conveyor's foot at the edge."""
    p.at()
    z, tower = QUAY + high, x1 - 0.11
    wide = (tower - x0) / bins
    r, m, n = wide / 2, y0 + wide / 2, (6, 4, 2)[level]
    concrete_block(p, x0, m, tower, y1, QUAY, z, sides="bl")
    for k in range(bins):
        ring = [(x0 + r + k * wide - r * math.cos(math.pi * i / n), m - r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i, (c, d) in enumerate(zip(ring, ring[1:])):
            p.quad([(*c, QUAY), (*d, QUAY), (*d, z), (*c, z)], "stained", 0.12 / n, 0.29 * k + 0.12 * i / n)
        p.face([(*q, z) for q in ring], [p.sheet.uv("stained", 0.1 + q[0] - x0, 0.3 + (m - q[1]) / r * 0.4) for q in ring])
    slab(p, x0 + 0.01, m - 0.03, tower, y1 - 0.03, z, z + 0.052, "render", "roof_grey", offset=2 / 24, sides="fbl")
    concrete_block(p, tower, y0 + 0.03, x1, y1, QUAY, z + 0.115)
    if level == 2:
        return
    if quay is not None:  # conveyor bridge above the railway to a loading spout
        x, foot = x0 + r, (x0 + r, quay, QUAY + 0.21)
        p.bar((x, m - 0.03, z + 0.030), foot, 0.034, "green", caps=True)
        for s in (-1, 1) if level == 0 else (0,):
            p.bar((x + s * 0.026, quay + 0.004, QUAY), (x + s * 0.012, quay + 0.004, QUAY + 0.20), 0.010 if level == 0 else 0.018, "green")
        slab(p, x - 0.024, quay - 0.022, x + 0.024, quay + 0.030, QUAY + 0.185, QUAY + 0.235, "green", "steel")
        strut(p, (x, quay - 0.010, QUAY + 0.185), (x, quay - 0.030, QUAY + 0.07), 0.020, "steel")
    if level == 0:
        for i in range(5):  # stair windows of the tower
            h = QUAY + 0.05 + i * 0.075
            p.quad([(tower + 0.035, y0 + 0.0275, h), (tower + 0.075, y0 + 0.0275, h), (tower + 0.075, y0 + 0.0275, h + 0.034), (tower + 0.035, y0 + 0.0275, h + 0.034)], "glass", 3 / 64, 0.07 * i)
        slab(p, tower - 0.003, y0 + 0.027, x1 + 0.003, y1 + 0.003, z + 0.105, z + 0.119, "quay", "", (0, 0.15))
        strut(p, (x1 - 0.03, y1 - 0.03, z + 0.115), (x1 - 0.03, y1 - 0.03, z + 0.185), 0.007, "steel")


# Goods, trains and lorries

def train(p, level, x, wagons, y=(RAIL[0] + RAIL[1]) / 2, engine=None, step=0.168):
    """Wagons (kind, strip, load) from x to the right on the track along the quay; engine is the strip of a shunter at the left end."""
    if engine:
        shunter(p, level, x, y, -90, engine)
        x += step
    if level == 2:
        p.at()
        return slab(p, x - step / 2, y - 0.027, x + step * (len(wagons) - 0.5), y + 0.027, QUAY, QUAY + 0.062, wagons[0][1])
    for k, (kind, strip, load) in enumerate(wagons):
        wagon(p, level, x + k * step, y, kind, strip, 90, load=load)


CASES = ((-0.042, 0, 0, 0.066, 0.072, 0.052), (0.036, 0.006, 0, 0.060, 0.062, 0.042), (-0.030, 0.002, 0.052, 0.050, 0.046, 0.036), (0.040, -0.064, 0, 0.046, 0.042, 0.034))


def case_stack(p, level, x, y, turn=0):
    if level < 2:
        crates(p, level, x, y, turn, CASES[:4 - level])


def sack_rows(p, level, x, y, columns, rows=1, first=0):
    """Pallets in rows, x and y being the left front one."""
    if level == 2:
        return
    for i in range(columns if level == 0 else 1):
        for k in range(rows if level == 0 else 1):
            wide, long = (0.052, 0.066) if level == 0 else (0.062 * columns - 0.01, 0.078 * rows - 0.012)
            sacks(p, level, x + i * 0.062 + (wide - 0.052) / 2, y + k * 0.078 + (long - 0.066) / 2, 0, wide, long, 0.036 + 0.008 * ((i + k + first) % 2), (first + 3 * i + k) % 16)


def reels(p, level, x, y, count=4):
    """Cable reels in a row along x."""
    if level:
        return
    p.at(x, y, QUAY)
    for k in range(count):
        roll(p, (k * 0.056, -0.016, 0.022), (k * 0.056, 0.016, 0.022), 0.022, 8, "timber", caps="", around=0.5, rows=(0.3, 1))
        for y1, face in ((-0.0165, "Y"), (0.0165, "y")):
            disc(p, k * 0.056, y1, 0.022, 0.022, 8, "reels", face, (k * 5, 32))
    p.at()


# The two models

def middle(p, level):
    """What both share: office and tower at the head of the centre pier, goods yard beside it, gate and house on the tongue."""
    customs_office(p, level, 0.40, -1.44, 0.80, -1.24)
    control_tower(p, level, 0.855, -1.335)
    timber_stack(p, *(-0.50, -1.42, 0.075, 0.22, 0.060), QUAY, level) if level < 2 else None
    timber_stack(p, *(-0.39, -1.40, 0.075, 0.20, 0.045), QUAY, level) if level < 2 else None
    case_stack(p, level, -0.47, -1.60, 5)
    sack_rows(p, level, -0.26, -1.30, 3, 2)
    if level == 0:
        barrels(p, level, -0.09, -1.46, 0, ((0, 0), (0.024, 0.002), (0.012, 0.022), (0.036, 0.024)), "hull_blue")
        for k, strip in enumerate(("box_blue", "box_grey")):
            car(p, 0.50 + k * 0.085, -1.17, strip, 180 * (k % 2))
    lorry_1950(p, level, 0.02, -1.40, 4, "box_green", "sacks")
    lorry_1950(p, level, 0.115, -0.30, 180, "box_blue", "tilt")
    if level < 2:
        gate(p, level, AVENUE[0] - 0.03, AVENUE[1] + 0.03, 0.06)
    plain_house(p, level, -0.43, -0.22, -0.12, -0.02)
    garage(p, level, 0.34, -0.26, 0.47, 0.16)
    for x, y, high in ((-0.57, -1.20, 0.40), (0.32, -1.19, 0.40)):
        high_mast(p, level, x, y, high)


def large(p, q, level):
    edges = EDGES[1]
    apron(p, level, edges)
    middle(p, level)
    tank_farm(p, level, -2.96, -0.86, -2.24, -0.52, ((-2.81, -0.69, 0.122, 0.165), (-2.54, -0.69, 0.122, 0.165), (-2.33, -0.61, 0.060, 0.135, "steel"), (-2.33, -0.765, 0.060, 0.135, "steel")))
    pipes(p, level, ((-2.68, -0.70), (-2.68, -0.87)))
    long_shed(p, level, -2.16, -1.42, wall="brick", roof="roof", bays=7, monitor=False, rise=0.065)
    long_shed(p, level, -1.34, -0.72, high=0.135, roof="roof_grey")
    cold_store(p, level, -0.64, -0.05)
    store_house(p, level, 0.36, 0.94, bays=(3, 5))
    shell_warehouse(p, level, 1.03, 1.71)
    long_shed(p, level, 1.79, 2.35, wall="shed", roof="roof", rise=0.06)
    grain_silo(p, level, 2.43, 2.88, quay=-1.115)
    train(p, level, -1.52, (("van", "box_red", None), ("open", "box_grey", "coal"), ("van", "box_red", None)), engine="box_green")
    train(p, level, 1.62, (("van", "box_ochre", None), ("tank", "box_grey", None)))
    quay_crane(p, level, 1.27, -1.045, 0, "ochre", 50, 0.40, 0.33, "crate")
    lorry_1950(p, level, 2.12, -0.945, -90, "box_green", "coal")
    case_stack(p, level, -1.46, -1.22, 12)
    case_stack(p, level, -2.74, -1.20, -8)
    sack_rows(p, level, -1.80, -1.23, 3, 1, 4)
    reels(p, level, -2.52, -1.22, 2)
    if level < 2:
        heap(p, -2.90, -1.19, 0.07, 0.055, 0.050, "coal", sides=8 if level == 0 else 5)
    for x, y, high in ((-2.20, -0.87, 0.44), (1.75, -0.87, 0.44)):
        high_mast(p, level, x, y, high)
    for x0, x1 in ((-2.24, -2.16), (-1.42, -1.34), (-0.72, -0.64), (0.25, 0.36), (0.94, 1.03), (1.71, 1.79), (2.35, 2.43)):
        yard_wall(p, level, x0, x1)
    edge_fittings(p, level, -3.0, -2.64, -1.30)
    edge_fittings(p, level, -1.27, -0.65, -1.14, ladder=-0.70)
    edge_fittings(p, level, 1.04, 1.52, -1.14, ladder=1.06)
    edge_fittings(p, level, 2.60, 2.90, -1.14)
    if level < 2:
        harbour_tug(q, level, -0.98, -1.205, 90)
    lighter(q, level, 1.27, -1.225, 90)


def small(p, q, level):
    apron(p, level, EDGES[2])
    middle(p, level)
    long_shed(p, level, -1.36, -0.62, high=0.135)
    case_stack(p, level, 0.62, -0.72)
    sack_rows(p, level, 0.80, -0.76, 3, 1)
    if level < 2:
        train(p, level, 1.05, (("van", "box_red", None), ("open", "box_grey", "coal")))
    reels(p, level, 1.12, -0.715, 3)
    signal_mast(p, level, 0.955, -1.56, 0.34)
    edge_fittings(p, level, -1.48, -0.65, -1.14, ladder=-0.70)
    harbour_tug(q, level, -1.02, -1.205, 90)


def build(variant):
    def one(sheet, level):
        p, q = Site(sheet), Site(sheet)
        (large if variant == 1 else small)(p, q, level)
        return p, q if q.faces else None
    return one
