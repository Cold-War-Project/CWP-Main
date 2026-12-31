"""The model port_centre_asia, built by tools/3d/waterfront.py: the town side of the ports of East and South-East Asia.

build(1) is the large one (three finger piers), build(2) the small one (one pier). Vanilla's asian_port_centerpiece_01
and _02 have no scale: x -2.5..2.5 and -1.5..1.5, a straight edge at y -1.5, land from y -0.5, a tongue 1.0 wide to y 0.5.
  - the piers stand at x -1.7, 0 and 1.7, y -1.48 in our ports.txt, so that is where the edge runs, 0.51 to either side
  - ports.txt lifts them by 0.07, because vanilla's Asian quay is that much higher than ours. Raised does the same here
Between the piers the edge steps back: a timber pond on the left, a basin for junks on the right.
From sea to land: goods, RAIL, ROAD, a row of buildings between BACK and LAND, shophouses on the tongue.
"""
from docks import *
from models.port_docks import (slab, lane, picture_box, roll, strut, disc, plain_roof, cells, quay_crane, lorry_1950,
                              timber_stack, ventilator)
from models.port_container import high_mast
from models.port_fishing import hull, open_boat
from models.port_centre_europe import (Site, BACK, LAND, PALE, apron, edge_fittings, concrete_block, door,
                                       train, case_stack, sack_rows)

LIFT, EDGE, POND = 0.07, -1.48, -1.16
EDGES = {1: ((-2.50, -1.16, EDGE), (-1.16, -0.54, POND), (-0.54, 0.54, EDGE), (0.54, 1.16, POND), (1.16, 2.50, EDGE)),
         2: ((-1.50, -1.26, EDGE), (-1.26, -0.58, POND), (-0.58, 1.50, EDGE))}
REAR = LAND - 0.03  # back wall of the row of buildings
PLAIN, WALL = (0.15, 0.85), (0.86, 1)  # bands without pictures of the container strips and of brick
JUNK = ((0, 0.80, 0.03, 0.62), (0.16, 1, 0.16, 0.92), (0.58, 0.98, 0.58, 0.95), (0.84, 0.70, 0.80, 0.50), (1, 0.26, 0.92, 0.16))


class Raised(Site):
    """Site whose quay is as high as that of the piers, which ports.txt lifts."""

    def at(self, x=0, y=0, z=0, turn=0):
        return super().at(x, y, z + LIFT, turn)


# Shapes

def saddle(p, x0, y0, x1, y1, z, ridge, roof, eave=0.012, under=False):
    """Pitched roof with its ridge along x; under also draws it from below, for sheds without walls."""
    m, a, b, c, d = (y0 + y1) / 2, x0 - eave, x1 + eave, y0 - eave, y1 + eave
    z -= eave * (ridge - z) / (m - y0)
    slopes = [(a, c, z), (b, c, z), (b, m, ridge), (a, m, ridge)], [(b, d, z), (a, d, z), (a, m, ridge), (b, m, ridge)]
    for ring in slopes:
        plain_roof(p, ring, roof)
        if under:
            p.panel([(x, y, h - 0.003) for x, y, h in (ring[1], ring[0], ring[3], ring[2])], "dark")


def gable_ends(p, x0, y0, x1, y1, z, ridge, strip, rows=WALL):
    """Triangles below a saddle."""
    m, uv = (y0 + y1) / 2, p.sheet.uv
    for x, a, b in ((x0, y1, y0), (x1, y0, y1)):
        p.face([(x, a, z), (x, b, z), (x, m, ridge)], [uv(strip, 0.004, rows[1] - 0.02), uv(strip, 0.03, rows[1] - 0.02), uv(strip, 0.017, rows[0] + 0.02)])


def awning(p, points, strip, rows=PLAIN):
    """Cloth: seen from above and from below."""
    p.panel(points, strip, 0, rows)
    p.panel([(x, y, z - 0.0015) for x, y, z in (points[1], points[0], points[3], points[2])], strip, 0, rows)


# Buildings of the back row, doors to the sea

def godowns(p, level, x0, x1, bays, y0=BACK, y1=REAR, high=0.105, rise=0.060, brick=False):
    """Row of narrow warehouses below grey tiles. The walls between them end in stepped gables, against fire."""
    p.at()
    z, wide = QUAY + high, (x1 - x0) / bays
    for c, d in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        p.quad([(*c, QUAY), (*d, QUAY), (*d, z), (*c, z)], *("brick", 4 / 16, 0.3) if brick else ("render", 1 / 24, 0))
    for k in range(bays):
        a, b = x0 + k * wide, x0 + (k + 1) * wide
        m = (a + b) / 2
        plain = brick or k % 3 == 1
        for s, y, c, d in ((1, y0, a, b), (-1, y1, b, a)):
            # steps: half width and top of the wall. From afar two on the front must do
            steps = ((wide / 2, z + rise * 0.45), (wide * 0.32, z + rise * 0.88), (wide * 0.15, z + rise * 1.25))
            if level:
                steps = ((wide / 2, z + rise * 0.55), (wide * 0.25, z + rise * 1.15)) if level == 1 and s > 0 else ()
            low = QUAY
            for half, top in steps or ((wide / 2, z),):
                ring = [(m - s * half, y, low), (m + s * half, y, low), (m + s * half, y, top), (m - s * half, y, top)]
                if plain and low == QUAY:  # three arches; the door hides the middle one
                    p.quad(ring, "brick", 3 / 16, 3 * k / 16)
                elif plain:
                    p.panel(ring, "brick", 0.1 * k, WALL)
                else:
                    p.quad(ring, "render", 2 * half / wide / 24, (0.5 - half / wide) / 24 + (9 * k % 24) / 24, (0, 0.94) if low == QUAY else (0.1, 0.35))
                if steps:  # inner side and coping
                    y2, base = y + s * 0.016, max(low, z)
                    p.panel([(m + s * half, y2, base), (m - s * half, y2, base), (m - s * half, y2, top), (m + s * half, y2, top)], "stained")
                    e, f = min(y, y2) - 0.003, max(y, y2) + 0.003
                    lane(p, m - half - 0.003, e, m + half + 0.003, f, top + 0.002, "dark")
                    if level == 0 and s > 0:
                        slab(p, m - half - 0.003, e, m + half + 0.003, f, top - 0.007, top + 0.002, "dark", "", sides="f")
                        slab(p, m - half, min(y, y2), m + half, max(y, y2), base, top, "stained", "", sides="rl")
                low = top
            if not steps:
                p.face([(m - s * wide / 2, y, z), (m + s * wide / 2, y, z), (m, y, z + rise)], [p.sheet.uv("render", u, t) for u, t in ((0.005, 0.8), (0.035, 0.8), (0.02, 0.2))])
        for s, c, d in ((1, y0, y1), (-1, y1, y0)):
            plain_roof(p, [(m + s * wide / 2, c, z), (m + s * wide / 2, d, z), (m, d, z + rise), (m, c, z + rise)], "roof_grey")
        if level == 2:
            continue
        slab(p, m - wide * 0.24, y0 - 0.034, m + wide * 0.24, y0, QUAY + 0.072, QUAY + 0.078, "box_green" if brick else "roof", "roof", (0.3, 0.5), "frl")
        if level == 0:
            door(p, m, y0, 0.070, 0.064)
            p.panel([(m - wide * 0.24, y0, QUAY + 0.072), (m + wide * 0.24, y0, QUAY + 0.072), (m + wide * 0.24, y0 - 0.034, QUAY + 0.072), (m - wide * 0.24, y0 - 0.034, QUAY + 0.072)], "dark")
            for s in () if plain else (-1, 1):  # barred windows beside the door
                x = m + s * wide * 0.37
                p.quad([(x - 0.013, y0 - 0.002, QUAY + 0.05), (x + 0.013, y0 - 0.002, QUAY + 0.05), (x + 0.013, y0 - 0.002, QUAY + 0.082), (x - 0.013, y0 - 0.002, QUAY + 0.082)], "glass", 1 / 64, 0.1 * k)
            ventilator(p, m, (y0 + y1) / 2, z + rise - 0.006)


def harbour_office(p, level, x0, x1, y0=BACK, y1=REAR, storeys=3, storey=0.066, tower=0.46):
    """Concrete office of the 1950s: sunshades above every row of windows, a stair tower with a glazed lookout on the right."""
    p.at()
    m, top = x1 - 0.105, QUAY + storeys * storey
    if level == 2:
        slab(p, x0, y0, m, y1, QUAY, top, "render", "stained", offset=2 / 24, sides="fbl")
    elif level:
        for i in range(storeys):
            a = QUAY + i * storey
            slab(p, x0, y0, m, y1, a, a + storey, "render", "stained" if i == storeys - 1 else "", offset=(2 + 3 * i) / 24, sides="fbl")
    else:
        n = max(round((m - x0) / 0.052), 2)
        for i in range(storeys):
            a, b = QUAY + i * storey, QUAY + (i + 1) * storey
            cells(p, (x0, y0), (m, y0), a, b, "w" * n, i * 3)
            cells(p, (m, y1), (x0, y1), a, b, "w" * (n - 2) + "bw" if i else "w" * (n - 1) + "d", i + 4)
            cells(p, (x0, y1), (x0, y0), a, b, "bwwwb", i + 5)
        lane(p, x0, y0, m, y1, top, "stained")
        slab(p, x0 - 0.004, y0 - 0.004, m, y1 + 0.004, top - 0.004, top + 0.012, "house", "", PALE, "fbl")
        for c, d in (((m, y0 + 0.002), (x0 + 0.002, y0 + 0.002)), ((x0 + 0.002, y0 + 0.002), (x0 + 0.002, y1 - 0.002)), ((x0 + 0.002, y1 - 0.002), (m, y1 - 0.002))):
            p.panel([(*c, top), (*d, top), (*d, top + 0.012), (*c, top + 0.012)], "house", 0, PALE)  # inner side of the parapet
        for a, b, c, d in ((x0 - 0.004, y0 - 0.004, m, y0 + 0.002), (x0 - 0.004, y1 - 0.002, m, y1 + 0.004), (x0 - 0.004, y0 + 0.002, x0 + 0.002, y1 - 0.002)):
            lane(p, a, b, c, d, top + 0.012, "house", PALE)
    for i in range(1, storeys + 1) if level < 2 else ():  # sunshades
        h = QUAY + i * storey - 0.012
        slab(p, x0 - 0.008, y0 - 0.013, m, y0, h, h + 0.006, "house", "stained", PALE, "fl")
        if level == 0:
            p.panel([(x0 - 0.008, y0, h), (m, y0, h), (m, y0 - 0.013, h), (x0 - 0.008, y0 - 0.013, h)], "dark")
    # tower
    a, high = y0 - 0.018, QUAY + tower
    y2 = a + 0.125
    concrete_block(p, m, a, x1, y2, QUAY, high)
    slab(p, m, y2, x1, y1, QUAY, top, "render", "stained", (0.15, 0.78), "rb", 0)
    if level < 2:
        for x in (m + 0.030, x1 - 0.030) if level == 0 else ((m + x1) / 2,):  # tall strips of glass bricks
            w = 0.010 if level == 0 else 0.022
            p.quad([(x - w, a - 0.002, QUAY + 0.085), (x + w, a - 0.002, QUAY + 0.085), (x + w, a - 0.002, high - 0.03), (x - w, a - 0.002, high - 0.03)], "glass", 1 / 64, 0.2)
    slab(p, m - 0.012, a - 0.012, x1 + 0.012, y2 + 0.012, high, high + 0.040, "cab", "")
    slab(p, m - 0.026, a - 0.026, x1 + 0.026, y2 + 0.026, high + 0.040, high + 0.050, "box_green", "stained", PLAIN)
    if level == 2:
        return
    x, y, t = (m + x1) / 2, y2 - 0.03, high + 0.050
    strut(p, (x, y, t), (x, y, t + 0.13), 0.010 if level else 0.007, "steel")
    for k in range(2 if level == 0 else 1):  # water tanks on the roof
        roll(p, (x0 + 0.06 + k * 0.055, y1 - 0.06, top), (x0 + 0.06 + k * 0.055, y1 - 0.06, top + 0.040), 0.022, 6 if level == 0 else 5, "stained", cap="steel", around=0.3)
    if level:
        return
    p.panel([(m - 0.026, y2 + 0.026, high + 0.040), (x1 + 0.026, y2 + 0.026, high + 0.040), (x1 + 0.026, a - 0.026, high + 0.040), (m - 0.026, a - 0.026, high + 0.040)], "dark")
    p.panel([(m - 0.012, y2 + 0.012, high), (x1 + 0.012, y2 + 0.012, high), (x1 + 0.012, a - 0.012, high), (m - 0.012, a - 0.012, high)], "dark")
    strut(p, (x - 0.035, y, t + 0.085), (x + 0.035, y, t + 0.085), 0.006, "steel")
    slab(p, m + 0.014, a - 0.040, x1 - 0.014, a, QUAY + 0.060, QUAY + 0.066, "box_green", "stained", PLAIN, "frl")  # porch
    p.panel([(m + 0.014, a, QUAY + 0.060), (x1 - 0.014, a, QUAY + 0.060), (x1 - 0.014, a - 0.040, QUAY + 0.060), (m + 0.014, a - 0.040, QUAY + 0.060)], "lamp")
    p.quad([(x - 0.026, a - 0.002, QUAY), (x + 0.026, a - 0.002, QUAY), (x + 0.026, a - 0.002, QUAY + 0.055), (x - 0.026, a - 0.002, QUAY + 0.055)], "render", 0.8 / 24, 1.1 / 24, (0.35, 1))


def flatted_godown(p, level, x0, x1, y0=BACK, y1=REAR, storeys=5, storey=0.064):
    """Tall concrete warehouse as in Hong Kong and Singapore: a loading balcony with dark openings on every floor."""
    p.at()
    top = QUAY + storeys * storey
    concrete_block(p, x0, y0, x1, y1, QUAY, top)
    for i in range(storeys):
        h = QUAY + i * storey
        if level < 2:
            for a, b in (((x0 + 0.02, (x0 + x1) / 2 - 0.012), ((x0 + x1) / 2 + 0.012, x1 - 0.02)) if level == 0 else ((x0 + 0.02, x1 - 0.02),)):
                p.panel([(a, y0 - 0.002, h + 0.008), (b, y0 - 0.002, h + 0.008), (b, y0 - 0.002, h + 0.046), (a, y0 - 0.002, h + 0.046)], "dark")
        elif i:
            p.panel([(x0, y0 - 0.002, h), (x1, y0 - 0.002, h), (x1, y0 - 0.002, h + 0.030), (x0, y0 - 0.002, h + 0.030)], "dark")
        if i and level < 2:
            slab(p, x0, y0 - 0.030, x1, y0, h, h + 0.014, "box_green" if i % 2 else "house", "deck", PLAIN if i % 2 else PALE, "frl")
            if level == 0:
                p.panel([(x0, y0, h), (x1, y0, h), (x1, y0 - 0.030, h), (x0, y0 - 0.030, h)], "dark")
                x = x0 + (0.09, 0.24, 0.16, 0.28)[i % 4]
                picture_box(p, x - 0.024, y0 - 0.026, x + 0.024, y0 - 0.004, h + 0.014, h + 0.034, "pallets", 20, i * 3)
    if level == 2:
        return
    slab(p, x0 + 0.03, y1 - 0.12, x0 + 0.13, y1 - 0.02, top, top + 0.055, "render", "stained", (0.15, 0.78))
    roll(p, (x1 - 0.07, y1 - 0.07, top), (x1 - 0.07, y1 - 0.07, top + 0.045), 0.034, 8 if level == 0 else 5, "iron", cap="stained", around=0.3)
    if level == 0:
        for z0, z1 in ((top, top + 0.012),):  # rim of the roof, both its sides
            for a, b, c, d in ((x0, y0, x1, y0 + 0.008), (x0, y1 - 0.008, x1, y1), (x0, y0 + 0.008, x0 + 0.008, y1 - 0.008), (x1 - 0.008, y0 + 0.008, x1, y1 - 0.008)):
                slab(p, a, b, c, d, z0, z1, "quay", "deck", (0, 0.15), "fb" if c - a > d - b else "rl")
        for s in (0.30, 0.72):  # hoists
            x = x0 + (x1 - x0) * s
            strut(p, (x, y0 + 0.05, top + 0.040), (x, y0 - 0.050, top + 0.040), 0.010, "ochre")
            strut(p, (x, y0 + 0.02, top), (x, y0 + 0.02, top + 0.040), 0.009, "ochre")
            strut(p, (x, y0 - 0.044, top + 0.040), (x, y0 - 0.044, QUAY + 0.10), 0.005, "dark")


def rice_mill(p, level, x0, x1, y0=BACK, y1=REAR, storeys=3, storey=0.070):
    """Brick mill with a tall chimney, and a conveyor to the granaries on its right."""
    p.at()
    top, ridge = QUAY + storeys * storey, QUAY + storeys * storey + 0.075
    n, m = 4, 4
    rows = storeys if level < 2 else 1
    for i in range(rows):
        a, b = (QUAY + (top - QUAY) * j / rows for j in (i, i + 1))
        for c, d, k in (((x0, y0), (x1, y0), n), ((x1, y0), (x1, y1), m), ((x1, y1), (x0, y1), n), ((x0, y1), (x0, y0), m)):
            p.quad([(*c, a), (*d, a), (*d, b), (*c, b)], "brick", k / 16, (5 * i + k) / 16)
    saddle(p, x0, y0, x1, y1, top, ridge, "roof_grey")
    gable_ends(p, x0, y0, x1, y1, top, ridge, "brick")
    x, y, k = x0 + 0.055, y1 - 0.050, (8, 5, 4)[level]
    roll(p, (x, y, top - 0.02), (x, y, QUAY + 0.50), 0.026, k, "brick", 0.018, cap="dark", around=0.3, rows=WALL)
    if level == 2:
        return
    p.bar((x1 - 0.01, y0 + 0.16, top - 0.035), (x1 + 0.12, y0 + 0.16, QUAY + 0.178), 0.026, "green")
    slab(p, x0 + 0.10, (y0 + y1) / 2 - 0.022, x1 - 0.06, (y0 + y1) / 2 + 0.022, ridge - 0.012, ridge + 0.022, "glass" if level == 0 else "steel", "roof_grey")
    if level == 0:
        roll(p, (x, y, QUAY + 0.470), (x, y, QUAY + 0.482), 0.023, 8, "quay", caps="ab", cap="dark", around=0.3, rows=(0, 0.15))
        door(p, (x0 + x1) / 2 + 0.03, y0, 0.07, 0.060)
        slab(p, x0 + 0.06, y0 - 0.040, x1 - 0.02, y0, QUAY + 0.066, QUAY + 0.072, "roof", "roof", (0.3, 0.5), "frl")
        p.panel([(x0 + 0.06, y0, QUAY + 0.066), (x1 - 0.02, y0, QUAY + 0.066), (x1 - 0.02, y0 - 0.040, QUAY + 0.066), (x0 + 0.06, y0 - 0.040, QUAY + 0.066)], "dark")


def granaries(p, level, x0, columns, y0=BACK + 0.075, r=0.066, high=0.105):
    """Round plastered rice stores with wide conical roofs, in two rows."""
    p.at()
    n, z = (8, 6, 4)[level], QUAY + high
    if level == 2:
        a, b, y = x0 + 0.02, x0 + 0.02 + columns * (2 * r + 0.022) - 0.03, y0 + 0.160 + r * 0.6
        p.quad([(b, y, QUAY), (a, y, QUAY), (a, y, z), (b, y, z)], "render", 1 / 24, 0, (0.1, 0.85))
    for i in range(columns):
        for k in range(2):
            x, y = x0 + r + 0.012 + i * (2 * r + 0.022), y0 + k * 0.160
            if level < 2 or k == 0:  # from afar one wall closes the back row
                roll(p, (x, y, QUAY), (x, y, z), r, n, "render", caps="", around=1 / 24, rows=(0.1, 0.85), phase=0.3)
            roll(p, (x, y, z - 0.008), (x, y, z + 0.058), r * 1.22, n, "iron", 0.012, "", around=0.6, phase=0.3)
            if level:
                continue
            roll(p, (x, y, z + 0.056), (x, y, z + 0.076), 0.017, 4, "dark", 0.002, "", around=0.1)
            if k == 0:
                p.quad([(x - 0.016, y - r - 0.003, QUAY + 0.012), (x + 0.016, y - r - 0.003, QUAY + 0.012), (x + 0.016, y - r - 0.003, QUAY + 0.056), (x - 0.016, y - r - 0.003, QUAY + 0.056)], "box_green", 0.03, 0.02, PLAIN)


def open_shed(p, level, x0, x1, y0=BACK, y1=REAR, high=0.105, rise=0.055, roof="roof", posts=5):
    """Roof on posts."""
    p.at()
    z = QUAY + high
    saddle(p, x0, y0, x1, y1, z, z + rise, roof, under=level < 2)
    for k in range(posts if level == 0 else 2 * (level == 1)):
        x = x0 + 0.01 + (x1 - x0 - 0.02) * k / ((posts if level == 0 else 2) - 1)
        for y in (y0 + 0.008, y1 - 0.008):
            strut(p, (x, y, QUAY), (x, y, z), 0.011, "timber")
    if level == 0:
        for y in (y0 + 0.008, y1 - 0.008):
            strut(p, (x0, y, z - 0.004), (x1, y, z - 0.004), 0.010, "timber")


def sawmill(p, level, x0, x1):
    """Shed over the saw bench behind the pond; boards dry below it."""
    open_shed(p, level, x0, x1)
    if level == 2:
        return slab(p, x0 + 0.02, BACK + 0.02, x1 - 0.02, REAR - 0.02, QUAY, QUAY + 0.06, "timber", "", (0.3, 1))
    for k in range(3):
        timber_stack(p, x0 + 0.08 + k * 0.105, -0.66, 0.080, 0.20, (0.075, 0.050, 0.065)[k], QUAY, level)
    p.at()
    slab(p, x1 - 0.20, -0.72, x1 - 0.05, -0.66, QUAY, QUAY + 0.034, "green", "steel")
    if level == 0:
        disc(p, x1 - 0.12, -0.690, QUAY + 0.036, 0.024, 8, "steel", "Y")
        disc(p, x1 - 0.12, -0.689, QUAY + 0.036, 0.024, 8, "steel", "y")
        log(p, level, (x1 - 0.21, -0.675, QUAY + 0.045), (x1 - 0.13, -0.675, QUAY + 0.045))


# Tongue

def shophouses(p, level, x0, x1, y0, y1, count, storey=0.062):
    """Row of shops with dwellings above, along the road on their right. Upper floors stand out over a covered walk."""
    p.at()
    wide, top, m = (y1 - y0) / count, QUAY + 2 * storey, (x0 + x1) / 2
    ridge, walk = top + 0.052, 0.034
    signs = ("box_red", "box_ochre", "box_green", "box_blue")
    if level == 2:
        slab(p, x0, y0, x1, y1, QUAY, top, "render", "", offset=2 / 24)
    for k in range(count if level < 2 else 0):
        a, b = y0 + k * wide, y0 + (k + 1) * wide
        for i in range(2):
            c, d, w = QUAY + i * storey, QUAY + (i + 1) * storey, 0 if i else walk
            cells(p, (x1 - w, a), (x1 - w, b), c, d, ("dw", "ww")[i] if level == 0 else "w", 2 * k + 3 * i)
            cells(p, (x0, b), (x0, a), c, d, ("wd", "bw")[i] if level == 0 else "w", 3 * k + i)
        strut(p, (x1 - 0.005, a + 0.006, QUAY), (x1 - 0.005, a + 0.006, QUAY + storey), 0.012, "deck") if level == 0 else None
        z = QUAY + storey
        awning(p, [(x1 + 0.030, a + 0.010, z - 0.014), (x1 + 0.030, b - 0.010, z - 0.014), (x1, b - 0.010, z + 0.004), (x1, a + 0.010, z + 0.004)], signs[(k * 3 + 1) % 4])
        if level == 0:  # floor above the walk; sign boards without writing
            p.panel([(x1 - walk, b, z), (x1, b, z), (x1, a, z), (x1 - walk, a, z)], "dark")
            slab(p, x1, b - 0.014, x1 + 0.020, b - 0.009, z + 0.012, z + 0.056, signs[k % 4], None, PLAIN, "frb")
    if level < 2:
        for i in range(2):
            for y, s in ((y0, 1), (y1, -1)):
                c, d = (x0, x1 - (0 if i else walk))[::s]
                p.quad([(c, y, QUAY + i * storey), (d, y, QUAY + i * storey), (d, y, QUAY + (i + 1) * storey), (c, y, QUAY + (i + 1) * storey)], "render", 1 / 24, 9 / 24)
    for s, c, d in ((1, y0, y1), (-1, y1, y0)):
        e = x1 - m + 0.010
        plain_roof(p, [(m + s * e, c, top - 0.004), (m + s * e, d, top - 0.004), (m, d, ridge), (m, c, ridge)], "roof_grey")
    for y, s in ((y0, 1), (y1, -1)):
        p.face([(m - s * (x1 - m), y, top), (m + s * (x1 - m), y, top), (m, y, ridge)], [p.sheet.uv("render", u, t) for u, t in ((0.005, 0.8), (0.035, 0.8), (0.02, 0.2))])
    for k in range(count + 1 if level < 2 else 0):  # fire walls through the roof
        y = min(max(y0 + k * wide, y0 + 0.004), y1 - 0.004)
        for s in (-1, 1):
            c, d = (m + s * (x1 - m + 0.012), top + 0.008), (m, ridge + 0.014)
            for f in (-1, 1) if level == 0 else ():
                q = [(c[0], y + f * 0.004, c[1] - 0.016), (d[0], y + f * 0.004, d[1] - 0.016), (d[0], y + f * 0.004, d[1]), (c[0], y + f * 0.004, c[1])]
                p.panel(q if s * f > 0 else [q[1], q[0], q[3], q[2]], "deck", 0, (0.3, 0.5))
            q = [(c[0], y - 0.006, c[1]), (c[0], y + 0.006, c[1]), (d[0], y + 0.006, d[1]), (d[0], y - 0.006, d[1])]
            p.panel(q if s > 0 else [q[1], q[0], q[3], q[2]], "dark")


def market(p, level, x, y0, count, step=0.135):
    """Stalls below cloths beside the road; they look to -x."""
    if level == 2:
        return
    p.at()
    for k in range(count):
        a, b = y0 + k * step, y0 + k * step + step - 0.022
        lift = 0.010 * (k % 2)
        awning(p, [(x, b, QUAY + 0.058 + lift), (x, a, QUAY + 0.058 + lift), (x + 0.105, a, QUAY + 0.078 + lift), (x + 0.105, b, QUAY + 0.078 + lift)], ("box_red", "box_blue", "box_ochre", "box_green", "stained")[k % 5])
        picture_box(p, x + 0.030, a + 0.010, x + 0.070, b - 0.010, QUAY, QUAY + 0.026, "pallets", 20, 3 * k)
        if level == 0:
            for y in (a + 0.004, b - 0.004):  # the rear posts would hide in the shade
                strut(p, (x + 0.004, y, QUAY), (x + 0.004, y, QUAY + 0.058 + lift), 0.006, "timber")


# Goods

def baskets(p, level, x, y, columns, rows, tiers=(2, 1, 2, 2, 1), step=0.040):
    """Round baskets of fruit, fish and greens in piles, x and y being the left front one."""
    p.at()
    fill = ("box_green", "rope", "roof", "coal")
    if level:
        return slab(p, x - 0.016, y - 0.016, x + (columns - 1) * step + 0.016, y + (rows - 1) * step + 0.016, QUAY, QUAY + 0.036, "rope", "timber", (0.2, 0.8)) if level == 1 else None
    for i in range(columns):
        for k in range(rows):
            count = tiers[(i * 2 + k * 3) % len(tiers)]
            roll(p, (x + i * step, y + k * step, QUAY), (x + i * step, y + k * step, QUAY + 0.021 * count), 0.0145, 5, "timber", 0.0185, "b", fill[(i + 2 * k) % 4], 0.12, (0.3, 1))


def log(p, level, a, b, r=0.012, caps="ab"):
    roll(p, a, b, r, 4, "timber", caps=caps, cap="crate", around=0.08, rows=(0.3, 0.7), phase=math.pi / 4)  # bark runs along it


def log_pile(p, level, x, y, long=0.30, base=4):
    """Trunks along y, piled up."""
    p.at()
    if level == 2:
        return
    r, base = (0.0135, base) if level == 0 else (0.028, 2)
    for j in range(3 if level == 0 else 2):
        for k in range(base - j):
            s = 0.012 * ((k * 5 + j * 3) % 4 - 1.5)
            log(p, level, (x + (k - (base - j - 1) / 2) * 2 * r, y - long / 2 + s, QUAY + r + j * r * 1.72), (x + (k - (base - j - 1) / 2) * 2 * r, y + long / 2 + s, QUAY + r + j * r * 1.72), r)


def derrick(p, level, x, y, turn, high=0.34):
    """Timber mast with a boom, guys and a winch, that lifts trunks out of the pond; the boom points to local -y."""
    if level == 2:
        return
    p.at(x, y, QUAY, turn)
    wide = 0.012 if level == 0 else 0.016
    tip = (0, -0.20, 0.25)
    strut(p, (0, 0, 0), (0, 0, high), wide, "timber")
    strut(p, (0, -0.01, 0.035), tip, wide * 0.85, "timber")
    strut(p, (0, 0, high - 0.01), tip, 0.006, "dark")
    if level == 0:
        for a, b in ((-0.12, 0.09), (0.12, 0.09)):
            strut(p, (0, 0, high - 0.01), (a, b, 0), 0.005, "dark")
        strut(p, tip, (0, -0.20, 0.06), 0.005, "dark")
        log(p, level, (-0.08, -0.20, 0.048), (0.08, -0.20, 0.052))
        slab(p, -0.022, 0.030, 0.022, 0.070, 0, 0.034, "green", "steel")
    p.at()


# On the water, whose level is z 0

def raft(q, level, x, y, count, long, turn=0, r=0.012):
    """Trunks tied side by side, along y."""
    q.at(x, y, 0, turn)
    if level:
        w = count * r
        if level == 1:
            slab(q, -w, -long / 2, w, long / 2, -0.02, 0.012, "timber", "")
        q.quad([(-w, long / 2, 0.012), (-w, -long / 2, 0.012), (w, -long / 2, 0.012), (w, long / 2, 0.012)][1:] + [(-w, long / 2, 0.012)], "timber", 2 * w / 0.024 / 64, 0.1)
    else:
        for k in range(count):
            s, a = 0.014 * ((k * 5 + count) % 4 - 1.5), (k - (count - 1) / 2) * 2 * r
            log(q, level, (a, -long / 2 + s, 0.003), (a, long / 2 + s, 0.003), r)
        for y in (-long * 0.3, long * 0.3):
            slab(q, -count * r, y - 0.004, count * r, y + 0.004, 0.012, 0.018, "timber", sides="fb")
    q.at()


def sail(q, x, y, foot, head, front, back, strip):
    """Battened lug sail along the ship, forward part to -y; battens lie across the strip."""
    ring = [(y - front * 0.7, foot + 0.008), (y + back, foot), (y + back * 0.75, head), (y - front * 0.35, head - (head - foot) * 0.22)]
    for s in (1, -1):
        a, b, c, d = [(x + s * 0.0008, u, h) for u, h in ring]
        q.quad([b, c, d, a] if s > 0 else [c, b, a, d], strip, 0.055, 0.004, PLAIN)


def junk(q, level, x, y, turn=0, strip="box_red", long=0.32, wide=0.096, set_sails=True):
    """Trading junk: blunt bow, high stern with a cabin, two masts with battened sails."""
    q.at(x, y, 0, turn)
    high, sheer = 0.040, 0.040
    hull(q, level, long, wide, high, "timber", JUNK, sheer, bulwark=0.008, fore=3)
    a, b, c = JUNK[-1][1:]
    w0, w1, y0 = wide / 2 * c, wide / 2 * a, long / 2 - b * long
    q.panel([(-w0, y0, -0.025), (w0, y0, -0.025), (w1, -long / 2, high + sheer), (-w1, -long / 2, high + sheer)], "timber", 0, (0.3, 1))
    s = long / 2
    if level < 2:
        slab(q, -wide * 0.34, s * 0.52, wide * 0.34, s * 0.94, high - 0.008, high + 0.040, "timber", "stained", (0.3, 0.7))
    masts = ((-0.45, 0.20, 0.028, 0.050), (0.12, 0.27, 0.038, 0.072))
    for k, (t, top, front, back) in enumerate(masts):
        if level < 2:
            strut(q, (0, t * s, high - 0.01), (0, t * s, top + 0.02), 0.008 if level == 0 else 0.010, "ochre", 0.006)
        if set_sails:
            sail(q, 0.006, t * s, high + 0.034, top, front, back, strip)
        elif level == 0:
            roll(q, (0.010, t * s - front, high + 0.040), (0.010, t * s + back, high + 0.046), 0.009, 5, strip, caps="ab", rows=PLAIN)
    if level == 0:
        slab(q, -0.022, -0.030, 0.022, 0.014, high - 0.008, high + 0.010, "crate", "pallets")
        slab(q, -0.005, s - 0.002, 0.005, s + 0.014, -0.02, high + 0.020, "timber")  # rudder
    q.at()


def sampan(q, level, x, y, turn=0, paint="timber", long=0.13):
    """Open boat with a round mat roof amidships."""
    if level == 2:
        return
    open_boat(q, level, x, y, turn, paint, long=long, wide=0.042)
    q.at(x, y, 0, turn)
    n, r, a, b = (5, 3)[level], 0.019, -long * 0.16, long * 0.26
    arc = [(r * math.cos(math.pi * k / n), 0.020 + 0.026 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for c, d in zip(arc, arc[1:]):
        q.panel([(c[0], a, c[1]), (c[0], b, c[1]), (d[0], b, d[1]), (d[0], a, d[1])], "rope")
    for y1, points in ((a, arc), (b, arc[::-1])):
        q.face([(u, y1, h) for u, h in points], [q.sheet.uv("dark", 0.05 + u, 0.5) for u, _ in points])
    q.at()


# The two models

def head(p, level, shops):
    """What both share: the office at the head of the road, and the street on the tongue."""
    harbour_office(p, level, -0.52, -0.02)
    shophouses(p, level, -0.42, -0.10, -0.40, -0.40 + 0.145 * shops, shops)
    market(p, level, 0.300, -0.42, shops - 1)
    lorry_1950(p, level, 0.115, -0.12, 180, "box_blue", "tilt")
    baskets(p, level, -0.30, -1.32, 3, 2)
    sack_rows(p, level, -0.45, -1.21, 3, 1)
    if level == 0:
        case_stack(p, level, 0.36, -1.30, 6)
    high_mast(p, level, -0.49, -1.42, 0.38)


def large(p, q, level):
    apron(p, level, EDGES[1])
    head(p, level, 5)
    godowns(p, level, -2.46, -1.28, 5)
    sawmill(p, level, -1.18, -0.62)
    rice_mill(p, level, 0.31, 0.59)
    granaries(p, level, 0.66, 4)
    godowns(p, level, 1.37, 2.03, 3, brick=True, high=0.115)
    flatted_godown(p, level, 2.10, 2.46)
    train(p, level, -2.10, (("van", "box_green", None), ("van", "box_red", None)), engine="box_green")
    quay_crane(p, level, 1.27, -1.29, -90, "green", 48, 0.38, 0.27, "sacks")
    derrick(p, level, -1.20, -1.24, 68)
    log_pile(p, level, -2.36, -1.27)
    log_pile(p, level, -1.32, -1.29, 0.24)
    baskets(p, level, 2.20, -1.30, 4, 2)
    baskets(p, level, -2.15, -1.36, 3, 2)
    sack_rows(p, level, 1.42, -1.24, 4, 1, 4)
    case_stack(p, level, 2.42, -1.22, -8)
    high_mast(p, level, 1.33, -0.87, 0.42)
    high_mast(p, level, 0.49, -1.42, 0.38)
    lorry_1950(p, level, 0.02, -1.30, 6, "box_green", "sacks")
    edge_fittings(p, level, 0.56, 1.14, POND, ladder=0.60)
    raft(q, level, -1.04, -1.33, 7, 0.24)
    raft(q, level, -0.83, -1.31, 5, 0.26, 8)
    raft(q, level, -0.66, -1.34, 6, 0.21, -4)
    junk(q, level, 0.68, -1.35)
    junk(q, level, 0.85, -1.37, 4, "box_ochre", 0.29, 0.088)
    sampan(q, level, 0.985, -1.27)
    sampan(q, level, 1.055, -1.36, -6, "box_green")


def small(p, q, level):
    apron(p, level, EDGES[2])
    head(p, level, 4)
    godowns(p, level, -1.46, -0.76, 3)
    rice_mill(p, level, 0.31, 0.59)
    granaries(p, level, 0.66, 2)
    derrick(p, level, -1.31, -1.24, 68)
    log_pile(p, level, -1.40, -1.29, 0.24)
    baskets(p, level, 0.80, -1.30, 4, 2)
    sack_rows(p, level, 1.08, -0.72, 3, 1, 4)
    if level < 2:
        train(p, level, 1.05, (("van", "box_red", None), ("van", "box_green", None)))
    raft(q, level, -1.11, -1.33, 6, 0.24)
    raft(q, level, -0.86, -1.31, 5, 0.26, 7)
    junk(q, level, 0.95, -1.555, 90)
    sampan(q, level, 1.27, -1.53, 84, "box_green")


def build(variant):
    def one(sheet, level):
        p, q = Raised(sheet), Site(sheet)
        p.at()
        (large if variant == 1 else small)(p, q, level)
        return p, q if q.faces else None
    return one
