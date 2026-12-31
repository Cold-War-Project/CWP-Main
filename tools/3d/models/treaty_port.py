"""The model treaty_port, built by tools/3d/waterfront.py: the free-trade harbour of a world market hub, 1950 to 2000.

It takes the place of vanilla's generic_worldmarket_01: 3 x 2 units, three grid cells wide. In ports.txt the finger piers of
docks.py join at x -1, 0 and 1 on the sea edge y -0.50 and are up to 0.51 wide either way, so nothing of ours stands
seaward of that edge. Two levels: the quay at 0.08, flush with the piers, and behind it a terrace at 0.20, the height of
vanilla's platform, so that rising ground does not come through the paving.
From sea to land: rails, road, container yard; ramp and brick vaults; tower with forecourt between bonded warehouse and
car park; street; sheds, warehouse and exhibition hall.
"""
from docks import *
from models.port_docks import slab, lane, roll, strut, quay_crane, bollard, lorry_1950, crates
from models.port_container import container, stacks, yard_gantry, semi_lorry, high_mast, car, HIGH, KINDS, LONG, WIDE
from models.port_centre_europe import (Site, CONCRETE, PALE, long_shed, store_house, customs_office, train, sack_rows, case_stack)

WEST, EAST, SEA, STEP, LAND = -1.50, 1.50, -0.50, 0.30, 1.50
UPPER = 0.20
RAMP = (0.36, 0.48, -0.08)  # x0, x1 and the y of its foot; the street to the town goes on from it
STREET = (0.94, 1.04)
FOOT = -0.70  # the shore may fall away steeply below the outer walls
COPING = (0, 0.15)  # band of the strip quay above its fenders


class Terraced(Site):
    """Site whose pieces, all made to stand on the quay, can be lifted onto the terrace."""
    lift = 0.0

    def at(self, x=0, y=0, z=0, turn=0):
        return super().at(x, y, z + self.lift, turn)

    def raised(self, on):
        self.lift = UPPER - QUAY if on else 0.0
        return self.stand()


def grounds(p, level):
    """Both levels with their walls, railway, roads and the ramp. All in plain map heights."""
    p.raised(False)
    r0, r1, foot = RAMP
    p.wall_of((WEST, SEA), (EAST, SEA), -0.03, QUAY, "quay")
    p.wall_of((WEST, SEA), (EAST, SEA), FOOT, -0.03, "dark")
    for a, b, z in (((EAST, SEA), (EAST, STEP), QUAY), ((EAST, STEP), (EAST, LAND), UPPER), ((EAST, LAND), (WEST, LAND), UPPER),
                    ((WEST, LAND), (WEST, STEP), UPPER), ((WEST, STEP), (WEST, SEA), QUAY)):
        p.panel([(*a, z - 0.14), (*b, z - 0.14), (*b, z), (*a, z)], "deck", 0.1, CONCRETE)
        p.wall_of(a, b, FOOT, z - 0.14, "dark")
    # quay
    lane(p, WEST, SEA, EAST, SEA + 0.016, QUAY, "quay", COPING)
    lane(p, WEST, SEA + 0.016, EAST, -0.37, QUAY, "deck", (0, 0.5))
    lane(p, WEST, -0.37, EAST, -0.28, QUAY, "rail")
    lane(p, WEST, -0.28, EAST, -0.17, QUAY, "asphalt")
    for x0, x1 in ((WEST, r0), (r1, EAST)):
        n = (2, 1, 1)[level]
        for i in range(n):
            y0, deep = -0.17, (STEP + 0.17) / n
            lane(p, x0, y0 + i * deep, x1, y0 + (i + 1) * deep, QUAY, "deck", (0.05 + i * 0.45, 0.5 + i * 0.45) if n > 1 else (0.05, 0.95), 0.3 * i)
        p.wall_of((x0, STEP), (x1, STEP), QUAY, UPPER, "brick")  # vaults below the terrace
    lane(p, r0, -0.17, r1, foot, QUAY, "asphalt")
    p.panel([(r1, foot, QUAY), (r1, STEP, UPPER), (r0, STEP, UPPER), (r0, foot, QUAY)], "asphalt")
    for x, a, b in ((r0, STEP, foot), (r1, foot, STEP)):
        low, high = (x, foot, QUAY), (x, STEP, UPPER)
        side = [(x, a, QUAY), (x, b, QUAY), high] if x == r1 else [high, (x, a, QUAY), low]
        p.face(side, [p.sheet.uv("deck", 0.1 + q[1] * 0.3, 0.6 - (q[2] - QUAY) * 2) for q in side])
    # terrace
    y0, y1 = STREET
    lane(p, r0, STEP, r1, LAND, UPPER, "asphalt", offset=0.3)
    for x0, x1 in ((WEST, r0), (r1, EAST)):
        lane(p, x0, y0, x1, y1, UPPER, "asphalt", offset=0.2)
        lane(p, x0, y1, x1, LAND, UPPER, "deck", (0.05, 0.95))
    for x0, x1, n in ((WEST, -0.46, 2), (-0.46, r0, 3)):
        n = n if level == 0 else 1
        for i in range(n):
            a, deep = STEP, (y0 - STEP) / n
            lane(p, x0, a + i * deep, x1, a + (i + 1) * deep, UPPER, "deck", ((0.05, 0.5), (0.5, 0.95))[i % 2] if n > 1 else CONCRETE, 0.23 * i)
    lane(p, r1, STEP, EAST, STEP + 0.05, UPPER, "deck", (0.3, 0.45))
    lane(p, r1, STEP + 0.05, EAST, y0 - 0.05, UPPER, "asphalt", (0.14, 1))
    lane(p, r1, y0 - 0.05, EAST, y0, UPPER, "deck", (0.3, 0.45))
    if level < 2:  # parapet towards the sea, seen from both sides
        for x0, x1 in ((WEST, r0), (r1, EAST)):
            slab(p, x0, STEP - 0.004, x1, STEP + 0.012, UPPER - 0.012, UPPER + 0.020, "quay", "", COPING, "fb")
            lane(p, x0, STEP - 0.004, x1, STEP + 0.012, UPPER + 0.020, "quay", COPING)


def banded(p, ring, z, storeys, storey, sill, first=0, panes=0.032, closed=False, double=False):
    """Walls along the points of ring, on every storey a strip of windows above a pale parapet of the height sill.
    double: two rows of panes, where far levels draw two storeys as one."""
    pairs = list(zip(ring, ring[1:] + ring[:1])) if closed else list(zip(ring, ring[1:]))
    for i in range(storeys):
        a, b, c = z + i * storey, z + i * storey + sill, z + (i + 1) * storey
        for k, (d, e) in enumerate(pairs):
            long = math.dist(d, e)
            p.quad([(*d, a), (*e, a), (*e, b), (*d, b)], "quay", long / 3, 0.1 * k + 0.37 * i, COPING)
            p.quad([(*d, b), (*e, b), (*e, c), (*d, c)], "glass", long / panes / 64, ((7 * i + 11 * k + first) % 64) / 64, (0, 1) if double else ((0, 0.5), (0.5, 1))[i % 2])


def tower(p, level, x, y):
    """Trade centre: a slab with bowed fronts between two concrete lift shafts, on a glazed podium."""
    p.at(x, y)
    z, half, end, bow, high = QUAY + 0.130, 0.215, 0.058, 0.098, 0.93
    n = (14, 6, 4)[level]
    top = z + high
    if level < 2:
        front = [(-half, -end), (-half / 3, -bow), (half / 3, -bow), (half, -end)]
    else:
        front = [(-half, -bow + 0.012), (half, -bow + 0.012)]
    back = [(-a, -b) for a, b in front]
    for k, side in enumerate((front, back)):
        banded(p, side, z, n, high / n, high / n * (0.36 if level == 0 else 0.30), 23 * k, 0.032, double=level > 0)
    ring = front + back
    p.face([(*q, top) for q in ring], [p.sheet.uv("stained", 0.1 + q[0] * 0.4, 0.5 + q[1] * 4) for q in ring])
    for s, more in ((-1, 0.125), (1, 0.055)):  # shafts
        a, b = sorted((s * half, s * (half + 0.058)))
        tall = top + more
        for c, d in (((a, -0.082), (b, -0.082)), ((b, -0.082), (b, 0.082)), ((b, 0.082), (a, 0.082)), ((a, 0.082), (a, -0.082))):
            p.quad([(*c, QUAY), (*d, QUAY), (*d, tall), (*c, tall)], "deck", math.dist(c, d) / 1.6, 0.05, (0.34, 0.64))
        lane(p, a, -0.082, b, 0.082, tall, "stained")
        if level < 2:  # stair window from bottom to top, lit in places
            for f, g in ((-0.0835, 1), (0.0835, -1)):
                m = (a + b) / 2
                p.quad([(m - g * 0.012, f, z + 0.03), (m + g * 0.012, f, z + 0.03), (m + g * 0.012, f, tall - 0.04), (m - g * 0.012, f, tall - 0.04)], "cab", 1 / 32, 5 / 32)
    # crown: plant storey behind a blue band
    slab(p, -half, -0.066, half, 0.066, top, top + 0.040, "hull_blue", "stained", (0.18, 0.33), "fb")
    # podium
    px, py = 0.330, 0.190
    if level == 2:
        slab(p, -px, -py, px, py, QUAY, z, "glass", "stained")
        strut(p, (-half - 0.029, 0, top + 0.125), (-half - 0.029, 0, top + 0.225), 0.018, "hull_red", 0.008)
        return p.at()
    banded(p, [(-px, -py), (px, -py), (px, py), (-px, py)], QUAY, 2, 0.065, 0.016, 5, 0.040, True)
    slab(p, -px - 0.010, -py - 0.010, px + 0.010, py + 0.010, z, z + 0.014, "quay", "stained", COPING)
    slab(p, -0.10, -py - 0.075, 0.10, -py, QUAY + 0.052, QUAY + 0.062, "hull_red", "steel", (0.43, 0.58), "frl")  # porch
    p.panel([(-0.10, -py, QUAY + 0.052), (0.10, -py, QUAY + 0.052), (0.10, -py - 0.075, QUAY + 0.052), (-0.10, -py - 0.075, QUAY + 0.052)], "lamp")
    strut(p, (-half - 0.029, 0, top + 0.125), (-half - 0.029, 0, top + 0.225), 0.014 if level else 0.012, "hull_red", 0.005)
    if level == 0:
        for s in (-1, 1):
            strut(p, (s * 0.092, -py - 0.068, QUAY), (s * 0.092, -py - 0.068, QUAY + 0.052), 0.008, "steel")
        for k in range(3):  # cooling plant, dish aerials, roof lights
            slab(p, -0.13 + 0.09 * k, -0.034, -0.07 + 0.09 * k, 0.034, top + 0.040, top + 0.062, "steel", "dark")
            slab(p, 0.275, -0.12 + 0.09 * k, 0.315, -0.07 + 0.09 * k, z + 0.014, z + 0.030, "steel", "glass")
        roll(p, (half + 0.03, -0.03, top + 0.055), (half + 0.03, -0.05, top + 0.085), 0.006, 6, "house", 0.026, "b", rows=PALE)
        roll(p, (half + 0.03, 0.04, top + 0.055), (half + 0.03, 0.02, top + 0.078), 0.005, 6, "house", 0.020, "b", rows=PALE)
        for h in (0.040, 0.065):
            strut(p, (-half - 0.050, 0, top + 0.125 + h), (-half - 0.008, 0, top + 0.125 + h), 0.006, "steel")
    p.at()


def exhibition_hall(p, level, x0, y0, x1, y1, wall=0.075, rise=0.165):
    """Barrel roof of green metal hung below white arches, glazed at both ends; the entrance looks to the car park."""
    p.at()
    z, n = QUAY + wall, (8, 5, 4)[level]
    m, r = (y0 + y1) / 2, (y1 - y0) / 2

    def arc(grow=0.0, n=n):
        return [(m - (r + grow) * math.cos(math.pi * i / n), z + (rise + grow) * math.sin(math.pi * i / n)) for i in range(n + 1)]

    line, uv = arc(), p.sheet.uv
    for i, ((a, b), (c, d)) in enumerate(zip(line, line[1:])):
        p.panel([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], "green", 0.0, (0.1, 0.85))
        for x, s in ((x0, -1), (x1, 1)):  # glazed ends, in upright fields
            points = [(x, a, QUAY), (x, c, QUAY), (x, c, d), (x, a, b)]
            points = points if s > 0 else [points[k] for k in (1, 0, 3, 2)]
            p.face(points, [uv("glass", 0.1 + q[1] * 0.35, 1 - (q[2] - QUAY) / (wall + rise)) for q in points])
    if level == 2:
        slab(p, x0, y0, x1, y1, QUAY, z, "glass", "", sides="fb")
        return
    banded(p, [(x0, y0), (x1, y0)], QUAY, 1, wall, 0.014, 9, 0.040)
    slab(p, x0, y0, x1, y1, QUAY, z, "render", "", offset=2 / 24, sides="b")
    outer = arc(0.016)
    count = 6 if level == 0 else 3
    for k in range(count):  # arches; seen from outside only, so they need no underside
        wide = 0.018 if level == 0 else 0.030
        a = x0 - 0.012 + (x1 - x0 + 0.024 - wide) * k / (count - 1)
        b = a + wide
        for (c, d), (e, f), (g, h), (i, j) in zip(outer, outer[1:], line, line[1:]):
            p.quad([(a, c, d), (b, c, d), (b, e, f), (a, e, f)], "house", 0.02, 0.1, PALE)
            p.quad([(b, c, d), (b, g, h), (b, i, j), (b, e, f)], "house", 0.02, 0.1, PALE)
            p.quad([(a, g, h), (a, c, d), (a, e, f), (a, i, j)], "house", 0.02, 0.1, PALE)
        for s, y in ((-1, y0), (1, y1)):  # their feet
            slab(p, a, min(y, y + s * 0.016), b, max(y, y + s * 0.016), QUAY, z, "house", "", PALE, "frl" if s < 0 else "rbl")
    a, b = (x0 + x1) / 2 - 0.13, (x0 + x1) / 2 + 0.13
    slab(p, a, y0 - 0.060, b, y0, QUAY + 0.050, QUAY + 0.060, "hull_red", "steel", (0.43, 0.58), "frl")
    p.panel([(a, y0, QUAY + 0.050), (b, y0, QUAY + 0.050), (b, y0 - 0.060, QUAY + 0.050), (a, y0 - 0.060, QUAY + 0.050)], "lamp")
    if level == 0:
        for x in (a + 0.008, b - 0.008):
            strut(p, (x, y0 - 0.054, QUAY), (x, y0 - 0.054, QUAY + 0.050), 0.008, "steel")
        for k in range(4):  # smoke vents along the ridge
            x = x0 + (x1 - x0) * (k + 0.5) / 4
            slab(p, x - 0.030, m - 0.020, x + 0.030, m + 0.020, z + rise - 0.006, z + rise + 0.012, "steel", "glass")


def bonded_store(p, level, x0, y0, x1, y1, floors=5, storey=0.072):
    """Bonded warehouse of many floors, with open lorry decks and a round ramp at its west end that serves them."""
    p.at()
    r = 0.150
    cx, cy, west, top = x0 + r, (y0 + y1) / 2, x0 + 2 * r - 0.035, QUAY + floors * storey
    n = 3 if level == 2 else floors
    step = (top - QUAY) / n
    sides = (12, 8, 6)[level]
    round_ = [(cx + r * math.cos(2 * math.pi * k / sides + 0.2), cy + r * math.sin(2 * math.pi * k / sides + 0.2)) for k in range(sides)]
    faces = list(zip(round_, round_[1:] + round_[:1]))
    if level < 2:
        faces = [(a, b) for a, b in faces if (a[0] + b[0]) / 2 < west]
    for i in range(n):
        z, mid = QUAY + i * step, QUAY + i * step + step * 0.45
        for k, (a, b) in enumerate(faces):
            p.quad([(*a, z), (*b, z), (*b, mid), (*a, mid)], "deck", math.dist(a, b) / 1.6, 0.07 * k, (0.34, 0.50))
            p.quad([(*a, mid), (*b, mid), (*b, z + step), (*a, z + step)], "dark", 0.1)
        for k, (a, b) in enumerate((((west, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (west, y1)), ((west, y1), (west, y0)))):
            p.quad([(*a, z), (*b, z), (*b, mid), (*a, mid)], "box_ochre", math.dist(a, b) / 1.6, 0.1 * k, (0.2, 0.8))
            p.quad([(*a, mid), (*b, mid), (*b, z + step), (*a, z + step)], "glass", math.dist(a, b) / 0.036 / 64, (13 * i + 5 * k) / 64, (0, 0.5))
    p.face([(*q, top) for q in round_], [p.sheet.uv("deck", 0.1 + (q[0] - cx) * 0.3, 0.5 + (q[1] - cy)) for q in round_])
    lane(p, west, y0, x1, y1, top, "asphalt", (0.2, 1))
    if level == 2:
        return
    for a in (x1 - 0.085, west + 0.05)[:2 - level]:  # stair towers
        slab(p, a, y0 - 0.020, a + 0.062, y0 + 0.060, QUAY, top + 0.050, "brick", "stained", (0.86, 1))
    slab(p, west - 0.004, y0 - 0.004, x1 + 0.004, y1 + 0.004, top - 0.004, top + 0.010, "quay", "asphalt", COPING)
    if level == 0:
        roll(p, (cx, cy, top - 0.02), (cx, cy, top + 0.030), 0.050, 8, "deck", caps="b", cap="dark", around=0.2, rows=CONCRETE)
        for k in range(4):  # loading doors at the foot and plant on the roof
            x = west + 0.16 + k * 0.085
            p.quad([(x - 0.032, y0 - 0.003, QUAY), (x + 0.032, y0 - 0.003, QUAY), (x + 0.032, y0 - 0.003, QUAY + 0.058), (x - 0.032, y0 - 0.003, QUAY + 0.058)], "shed", 68 / 1024, 34 / 1024, (28 / 66, 0.94))
            slab(p, x - 0.024, cy - 0.03, x + 0.024, cy + 0.05, top + 0.010, top + 0.030, "steel", "dark" if k % 2 else "stained")


def bus(p, level, x, y, turn, strip):
    """Coach, front at -y: 0.13 long, as a lorry."""
    p.at(x, y, QUAY, turn)
    a, b = 0.018, 0.066
    slab(p, -a, -b, a, b, 0.006, 0.022, strip, "", (0.2, 0.8))
    slab(p, -a, -b, a, b, 0.022, 0.037, "cab", "")
    slab(p, -a, -b, a, b, 0.037, 0.044, "house", "house", PALE)
    if level == 0:
        slab(p, -a + 0.003, -b + 0.012, a - 0.003, b - 0.014, 0, 0.006, "dark", "", sides="rl")
    p.at()


PAINTS = ("box_red", "box_grey", "box_blue", "hull", "box_green", "stained", "box_ochre", "box_grey", "hull_blue")


def car_park(p, level):
    """Rows of cars and the coaches of the visitors, right of the street."""
    for row, (y, count) in enumerate(((0.43, 12), (0.60, 12), (0.685, 12))):
        for k in range(count):
            if (k * 5 + row * 3) % 7 < 3 or level and (k + row) % 2:
                continue
            x, strip = 0.58 + k * 0.052, PAINTS[(k * 4 + row * 5) % 9]
            if level == 0:
                car(p, x, y, strip, 180 * ((k + row) % 2))
            elif level == 1:
                p.at()
                slab(p, x - 0.017, y - 0.032, x + 0.017, y + 0.032, QUAY, QUAY + 0.022, strip, rows=(0.2, 0.8))
    if level == 2:
        p.at()
        for x, y, strip in ((0.60, 0.40, "box_grey"), (0.86, 0.60, "box_blue"), (1.25, 0.56, "box_ochre")):
            slab(p, x, y, x + 0.22, y + 0.07, QUAY, QUAY + 0.024, strip)
    else:
        for k, strip in enumerate(("box_ochre", "box_blue", "box_red")[:3 - level]):
            bus(p, level, 1.27 + 0.075 * k, 0.62, 12, strip)
    if level == 0:
        for y in (0.392, 0.640):  # lines between the rows
            lane(p.at(), 0.555, y, 1.18, y + 0.004, QUAY + 0.001, "house", PALE)


def forecourt(p, level, x0, x1, y):
    """Row of bare flagpoles along the parapet, and a pool."""
    p.at()
    count = (9, 5, 0)[level]
    for k in range(count):
        x = x0 + (x1 - x0) * k / (count - 1)
        strut(p, (x, y, QUAY), (x, y, QUAY + 0.24), 0.009 if level == 0 else 0.012, "house", 0.005)
    if level < 2:
        m = (x0 + x1) / 2
        slab(p, m - 0.15, y + 0.030, m + 0.15, y + 0.085, QUAY, QUAY + 0.010, "quay", "hull_blue", COPING)


def yard(p, level):
    """Containers on the quay below the terrace, in piles of uneven height."""
    rng = np.random.default_rng(1957)
    blocks = ((-1.42, 7, ((3, 3, 2, 3, 1, 2, 2), (3, 4, 4, 3, 3, 2, 3))), (-0.94, 9, ((2, 1, 2, 3, 3, 2, 1, 1, 0), (3, 3, 2, 3, 4, 3, 3, 2, 2))))
    for x, n, tiers in blocks:
        kinds = [[[int(rng.integers(6)) for _ in range(5)] for _ in range(n)] for _ in tiers]
        if level == 0:
            stacks(p.at(), [x + 0.051 * i for i in range(n)], (-0.03, 0.17), tiers, kinds, QUAY, close=False)
            continue
        p.at()
        for r, y in enumerate((-0.03, 0.17)):
            for i in range(0, n - n % 2, 2):  # two piles become one block, its lowest tier in a colour of its own
                high = max(tiers[r][i:i + 2])
                a, b = x + 0.051 * i - WIDE / 2, x + 0.051 * (i + 1) + WIDE / 2
                if level == 2:
                    if i % 4 == 0:
                        slab(p, a, y - LONG / 2, b + 0.102, y + LONG / 2, QUAY, QUAY + 0.13, BOXES[(i // 4 + r * 2) % 5], sides="frl")
                    continue
                parts = ((0, 1), (1, high)) if high > 1 else ((0, 1),)
                for k, (c, d) in enumerate(parts):
                    slab(p, a, y - LONG / 2, b, y + LONG / 2, QUAY + c * HIGH, QUAY + d * HIGH, BOXES[(i // 2 * 2 + 3 * r + k * 2 + n) % 5], None if k == len(parts) - 1 else "", sides="frl")


def quayside(p, level):
    p.raised(False)
    yard(p, level)
    yard_gantry(p, level, -1.46, -1.04, 0.02, "ochre", 0.5, 0.05, 0)
    yard_gantry(p, level, -0.98, -0.47, 0.14, "ochre", 0.3, 0.05, 2)
    quay_crane(p, level, 0.62, -0.325, -125, "ochre", 56, 0.42, 0.20, "crate")  # its jib stays clear of the piers
    train(p, level, -1.36, (("van", "box_red", None), ("open", "box_grey", "crate"), ("van", "box_ochre", None)), y=-0.325, engine="box_green" if level < 2 else None)
    long_shed(p, level, 0.60, 1.16, 0.02, 0.24, high=0.10, roof="roof", rise=0.05)
    for k in range(3 if level < 2 else 0):
        for t in range((2, 3, 1)[k] if level == 0 else 1):
            container(p.at(), 1.31 + 0.051 * k, 0.12, QUAY + t * HIGH, (0, 2, 3)[(k + t) % 3], k, sides="frblt")
    if level < 2:
        semi_lorry(p, level, -0.25, -0.225, 90, "box_blue", 0)
        semi_lorry(p, level, 1.06, -0.225, -90, "box_ochre", 1)
    sack_rows(p, level, -0.12, 0.10, 3, 2)
    if level == 0:
        case_stack(p, level, 0.22, 0.14, 8)
        case_stack(p, level, 1.36, -0.09, 20)
    for k in range(7 if level == 0 else 0):
        bollard(p.at(), level, -1.38 + 0.46 * k, SEA + 0.034, size=0.009)
    for x in (-1.01, 0.20):
        high_mast(p, level, x, 0.00, 0.40)


def build(sheet, level):
    p = Terraced(sheet)
    grounds(p, level)
    quayside(p, level)
    p.raised(True)
    tower(p, level, -0.06, 0.70)
    bonded_store(p, level, -1.46, 0.44, -0.56, 0.86)
    exhibition_hall(p, level, 0.54, 1.09, 1.45, 1.46)
    car_park(p, level)
    forecourt(p, level, -0.44, 0.30, STEP + 0.035)
    long_shed(p, level, -1.45, -0.80, 1.14, 1.44, wall="brick", roof="roof", bays=7, monitor=False, rise=0.065)
    store_house(p, level, -0.70, -0.10, 1.14, 1.44, bays=(3, 5))
    customs_office(p, level, 0.02, 1.16, 0.30, 1.42)
    if level < 2:
        semi_lorry(p, level, -1.05, 0.985, 90, "box_red", 4)
        lorry_1950(p, level, -0.30, 0.985, -90, "box_green", "tilt")
    if level == 0:
        bus(p, level, 0.42, 0.62, 180, "box_ochre")
    for x, y in ((0.53, 0.87), (1.46, 0.87)):
        high_mast(p, level, x, y, 0.34)
    return p, None
