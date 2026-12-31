"""The models town_arab_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.town_latin_rich import GLASS, WATER, WHITE, below, bush, corners, flat
from models.village_arab_rich import pierced

SITE = [(-0.38, -0.41), (0.38, -0.41), (0.41, -0.38), (0.41, 0.36), (0.38, 0.39), (-0.38, 0.39), (-0.41, 0.36), (-0.41, -0.38)]


# ---------------------------------------------------------------- pieces

def bend(p, path, z0, z1, skin):
    """One picture laid along a line of several lengths, a wall that goes round a corner; its outside is on the right."""
    strip, repeat, start, *rows = skin
    total, done = sum(math.dist(a, b) for a, b in zip(path, path[1:])), 0
    for a, b in zip(path, path[1:]):
        f = math.dist(a, b) / total
        upright(p, a, b, z0, z1, (strip, repeat * f, start + repeat * done, *rows))
        done += f


def painted(p, wall, n, start=0):
    """Skin of n windows of a wall."""
    strip, first, _, _ = p.sheet.walls[wall]
    return strip, n / 16, (first + start) / 16


def floor(p, points, z, cover="screed"):
    """Flat roof in any convex outline."""
    strip, lo, _ = p.sheet.covers[cover]
    x, y = (min(q[i] for q in points) for i in (0, 1))
    p.face([(*q, z) for q in points], [p.sheet.uv(strip, lo + 0.01 + (q[0] - x) * 0.6, 0.05 + min((q[1] - y) * 1.8, 0.9)) for q in points])


def rim(p, path, z, high, wall):
    """Parapet along a line, its outside on the right."""
    for a, b in zip(path, path[1:]):
        upright(p, a, b, z, z + high, plain(p, wall, math.dist(a, b), high))
        if p.level < 2:
            c, d = beside(b, a, 0.007 if p.level == 0 else 0.001)
            upright(p, c, d, z, z + high, plain(p, wall, math.dist(a, b), high))
            if p.level == 0:
                skinned(p, [(*a, z + high), (*b, z + high), (*c, z + high), (*d, z + high)], WHITE)


def parasol(p, x, y, z, k):
    if p.level == 2:
        return
    if p.level == 0:
        rod(p, (x, y, z), (x, y, z + 0.034), 0.003, "wood")
    lathe(p, x, y, [(0.026, z + 0.030), (0, z + 0.042)], 7, "cloth", 0.05, (k + 0.1) / 16)


def bed(p, x, y, z, turn=0):
    """Sun bed beside the pool."""
    if p.level == 0:
        at = stand(x, y, turn)
        crate(p, -0.006, -0.018, 0.006, 0.018, z + 0.003, z + 0.007, WHITE, cell("cloth", 0, 16), at=at)


# ---------------------------------------------------------------- the corner house

X0, Y0, X1, Y1, R = -0.335, -0.335, 0.335, 0.310, 0.150
WING = 0.200  # depth of the two wings


def corner(p, out=0.0, left=Y1, right=X1):
    """Line of the street front moved outwards: down the left side, round the corner, along the front."""
    n, r = (5, 3, 2)[p.level], R + out
    arc = [(X0 + R - r * math.cos(math.pi / 2 * k / n), Y0 + R - r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
    return [(X0 - out, left), *arc, (right, Y0 - out)]


def long_balcony(p, z, left, right, deep=0.036, wall="ochre"):
    """Balcony that runs round the corner with a solid parapet."""
    L, h = p.level, 0.022
    a, b = corner(p, deep if L < 2 else 0.005, left, right), corner(p, 0, left, right)
    if L == 2:  # only its colour, close to the wall because nothing joins the two
        for c, d in zip(a, a[1:]):
            upright(p, c, d, z - 0.006, z + h, plain(p, wall, 0.2, 0.028))
        return
    for i in range(len(a) - 1):
        c, d, e, f = a[i], a[i + 1], b[i + 1], b[i]
        skin = plain(p, wall, math.dist(c, d), 0.028)
        upright(p, c, d, z - 0.006, z + h, skin)
        skinned(p, [(*c, z), (*d, z), (*e, z), (*f, z)], ("concrete", 0.05, 0.1))
        if L == 0:  # nobody ever sees the underside: the camera is always above
            g, k = beside(d, c, 0.003)
            upright(p, g, k, z, z + h, skin)
            skinned(p, [(*c, z + h), (*d, z + h), (*g, z + h), (*k, z + h)], WHITE)
    for c, d in ((b[0], a[0]), (a[-1], b[-1])):
        skin = plain(p, wall, deep, 0.028)
        upright(p, c, d, z - 0.006, z + h, skin)
        upright(p, *beside(d, c, 0.002), z, z + h, skin)


def small_balcony(p, box, side, f0, f1, z, deep=0.026, rail="rail"):
    """balcony(); at level 1 without the insides of its rails."""
    if p.level == 0:
        return balcony(p, box, side, f0, f1, z, deep, rail)
    if p.level == 1:
        at, a, _ = facing(box, side)
        skin, end = (("rail", a * (f1 - f0) * 0.9, 0.0), ("rail", 0.02, 0.3)) if rail == "rail" else (rail, rail)
        crate(p, a * f0, -deep, a * f1, 0, z - 0.005, z + 0.024, skin, skip="b", at=at, r=end, l=end)
        skinned(p, [at(a * f0, -deep, z), at(a * f1, -deep, z), at(a * f1, 0, z), at(a * f0, 0, z)], ("concrete", 0.1, 0.1))


def low_block(p, box, wall, z0, z1):
    """Windowless block(); from further away without a parapet."""
    if p.level == 0:
        return block(p, box, wall, z=z0, high=z1 - z0, blank="frbl", parapet=0.006)
    crate(p, *box, z0 if z0 else -0.03, z1 + 0.006, plain(p, wall, 0.1, z1 - z0), ("flat", 0.05, 0.1))
    return z1 + 0.006


def corner_house(p):
    """Six storeys of the 1950s on a street corner: shops behind an arcade, balconies that sweep round the corner, a round room on the
    roof above it; behind the two wings a court with garages."""
    L = p.level
    first, step, n = 0.072, 0.061, 5
    top = first + step * n
    x2, y2 = X0 + WING, Y0 + WING  # where the wings meet in the court
    patch(p, SITE, "concrete", far=True)
    wall = corner(p)
    # Arcade: piers before a recessed row of shops; from further away a painted row of openings.
    if L == 0:
        d = 0.046
        inner, shop = corner(p, -d), (X0 + d, Y0 + d, X1, Y1)
        for a, b in zip(inner, inner[1:]):
            upright(p, a, b, -0.03, first, plain(p, "cement", math.dist(a, b), first))
        bend(p, [beside(a, b, 0.002)[0] for a, b in zip(inner[1:], inner[2:])], 0.004, 0.050, cell("wide", 4, 8))
        for a, b, c, e in zip(wall, wall[1:], inner, inner[1:]):
            skinned(p, [(*b, first), (*a, first), (*c, first), (*e, first)], "concrete")
        for f, k, w in ((0.27, 5, 0.085), (0.43, 4, 0.085), (0.75, 4, 0.085), (0.91, 3, 0.085)):
            picture(p, shop, "f", f, 0.0, w, 0.048, cell("wide", k, 8))
        door(p, shop, "f", 0.59, 6, 0.042, 0.052)
        for f, k in ((0.10, 5), (0.28, 4), (0.46, 3), (0.64, 4)):
            picture(p, shop, "l", f, 0.0, 0.085, 0.048, cell("wide", k, 8))
        for a, b in ((wall[0], inner[0]), (inner[-1], wall[-1])):  # ends of the arcade
            upright(p, a, b, first - 0.014, first, plain(p, "ochre", d, 0.014))
        for a, b in zip(wall, wall[1:]):  # beam over the piers
            upright(p, a, b, first - 0.012, first, plain(p, "ochre", math.dist(a, b), 0.012))
        w = 0.006
        for k in range(7):
            x = X0 + R + (X1 - w - X0 - R) * k / 6
            crate(p, x - w, Y0, x + w, Y0 + 2 * w, DEEP, first - 0.010, plain(p, "ochre", 0.02, first))
        for k in range(1, 7):
            y = Y0 + R + (Y1 - w - Y0 - R) * k / 6
            crate(p, X0, y - w, X0 + 2 * w, y + w, DEEP, first - 0.010, plain(p, "ochre", 0.02, first))
        for t in (0, 30, 60):
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
            rod(p, (X0 + R - (R - w) * c, Y0 + R - (R - w) * s, DEEP), (X0 + R - (R - w) * c, Y0 + R - (R - w) * s, first - 0.010), 0.012, "concrete")
    else:
        for i, (a, b) in enumerate(zip(wall, wall[1:])):
            m = 1 if L == 2 or 0 < i < len(wall) - 2 else 5
            for k in range(m):
                upright(p, along(a, b, k / m), along(a, b, (k + 1) / m), -0.03, first, sunk(cell("arches", 6, 8), -0.03, first))
    # Storeys to the street: shutters behind the balconies.
    for k in range(n):
        z = first + k * step
        for path, m, s in ((wall[:2], 5, k * 2 % 4), (wall[1:-1], 3, k % 5), (wall[-2:], 6, k * 3 % 3)):
            bend(p, path, z, z + step, painted(p, "colonial", m, s))
        if k % 2 == 0:
            long_balcony(p, z + 0.002, 0.290, 0.315)
        else:
            long_balcony(p, z + 0.002, -0.060, -0.060)
            for side, f0, f1 in (("f", 0.70, 0.92), ("l", 0.10, 0.34)):
                small_balcony(p, (X0, Y0, X1, Y1), side, f0, f1, z + 0.002)
    # Ends and court: plain render, barred kitchens.
    for box, blank in (((x2, Y0, X1, y2), "r" if L == 2 else ""), ((X0, y2, x2, Y1), "b" if L == 2 else "")):
        walls(p, box, DEEP if L == 0 else -0.03, first, "sandrender", skip="fl", blank="rb" if L == 0 else blank)
        walls(p, box, first, top, "sandrender", n if L < 2 else 3, skip="fl", blank=blank)
    # Roof.
    lip = 0.008 if L == 0 else 0.0
    edge = corner(p, lip)
    high = 0.018
    rim(p, [*edge, (X1, y2), (x2, y2), (x2, Y1), edge[0]], top, high, "ochre")
    if L == 0:
        for a, b in ((wall[0], edge[0]), (edge[-1], wall[-1])):
            upright(p, a, b, top - 0.004, top + high, plain(p, "ochre", 0.01, high))
    z = top if L < 2 else top + high
    floor(p, corners((x2, Y0, X1, y2)), z)
    floor(p, corners((X0, y2, x2, Y1)), z)
    floor(p, [*wall[1:-1], (x2, Y0), (x2, y2), (X0, y2)], z)
    # Round room on the corner under a flat disc.
    cx, cy, r, m = X0 + R - 0.012, Y0 + R - 0.012, 0.080, (12, 8, 6)[L]
    ring = [(cx + r * math.cos(2 * math.pi * k / m), cy + r * math.sin(2 * math.pi * k / m)) for k in range(m + 1)]
    bend(p, ring, z, top + 0.056, painted(p, "tilewhite", 6))
    lathe(p, cx, cy, [(r + 0.014, top + 0.056), (r + 0.014, top + 0.064), (0, top + 0.0645)] if L < 2 else [(r, top + 0.056), (0, top + 0.060)], m, "concrete", 0.3, 0.1)
    if L == 0:
        lathe(p, cx, cy, [(r - 0.004, top + 0.0555), (r + 0.014, top + 0.056)], m, "concrete", 0.3, 0.1)
        rod(p, (cx, cy, top + 0.064), (cx, cy, top + 0.120), 0.004, "steel")
    # Flat with a terrace on the front wing, stair head on the left one.
    flat_ = (0.060, Y0 + 0.070, 0.255, y2 - 0.012)
    up = block(p, flat_, "sandrender", z=top, high=0.050, blank="" if L < 2 else "rl", parapet=0.006)
    if L < 2:
        picture(p, flat_, "f", 0.5, top, 0.080, 0.044, GLASS)
        slab(p, [(flat_[0], Y0 + 0.016, top + 0.040), (flat_[2], Y0 + 0.016, top + 0.040), (flat_[2], flat_[1], top + 0.046), (flat_[0], flat_[1], top + 0.046)], cell("cloth", 10, 16))
        for x in (flat_[0] + 0.004, flat_[2] - 0.004) if L == 0 else ():
            rod(p, (x, Y0 + 0.019, top), (x, Y0 + 0.019, top + 0.040), 0.004, "wood")
        for x, h in ((0.285, 0.040), (0.020, 0.034), (0.312, 0.028))[:3 if L == 0 else 1]:
            bush(p, x, Y0 + 0.030, top, 0.014, h, flower=x == 0.285)
    head = (X0 + 0.100, 0.060, x2 - 0.008, 0.170)
    lift = low_block(p, head, "cement", top, top + 0.054) if L < 2 else top
    tank(p, -0.190, 0.115, lift, "steel", 0.022, 0.030)
    if L == 0:
        tank(p, 0.215, y2 - 0.050, up, "steel", 0.018, 0.026)
        picture(p, head, "l", 0.5, top, 0.026, 0.042, cell("entries", 1, 16))
        aerial(p, -0.160, 0.150, lift, 0.050)
        laundry(p, (-0.300, 0.215), (-0.160, 0.215), top, 0.036, 2)
        dish(p, -0.250, 0.265, top, 20, 0.022)
    # Awnings before the arcade.
    street = (X0, Y0, X1, Y1)
    for side, f0, f1, k in (("f", 0.24, 0.48, 9), ("f", 0.62, 0.85, 4), ("l", 0.20, 0.46, 8)):
        awning(p, street, side, f0, f1, 0.058, 0.044, k, poles=False)
    # Court: garages, a tree, cars.
    shed_ = (0.120, 0.205, 0.350, 0.320)
    low_block(p, shed_, "cement", 0.0, 0.048)
    for f in (0.18, 0.82, 0.50)[:3 if L == 0 else 1]:  # open to the back street
        picture(p, shed_, "b", f, 0.0, 0.062, 0.040, cell("wide", 0 if f != 0.5 else 5, 8))
    palm_tree(p, -0.045, 0.250, 0.190, 0.080)
    tree(p, 0.045, 0.045, 0.070, 4)
    # Back stair in a tiled tower, kitchen balconies.
    if L < 2:
        tall = top + 0.030
        crate(p, x2, y2, x2 + 0.075, y2 + 0.060, DEEP if L == 0 else -0.03, tall, plain(p, "tilewhite", 0.07, 0.2), "concrete", skip="fl")
        crate(p, x2, y2, x2 + 0.075, y2 + 0.060, top, tall, plain(p, "tilewhite", 0.07, 0.03), skip="rb")
        for k in range(n if L == 0 else 0):
            picture(p, (x2, y2, x2 + 0.075, y2 + 0.060), "b", 0.5, first + k * step + 0.010, 0.034, 0.042, cell("panes", 5, 16))
    if L == 0:
        palm_tree(p, 0.372, -0.060, 0.170, 0.070)
        for k in (1, 3):
            balcony(p, (x2, Y0, X1, y2), "b", 0.20, 0.52, first + k * step + 0.002, 0.028)
    car(p, 0.230, 0.110, 8, 6)
    if L == 0:
        car(p, 0.110, 0.090, 0, 4)


# ---------------------------------------------------------------- villa and tower

def tower(p):
    """Seven storeys of tiled flats. The deep balconies reach round one corner and then round the other, floor by floor."""
    L = p.level
    box = x0, y0, x1, y1 = 0.075, -0.115, 0.345, 0.250
    first, step, n = 0.064, 0.059, 6
    top, deep = first + step * n, 0.066
    walls(p, box, DEEP if L == 0 else -0.03, first, "sandvilla", blank="frbl")
    walls(p, box, first, top + (0.016 if L == 2 else 0), "tilepink", n, skip="f")
    if L < 2:
        picture(p, box, "f", 0.30, 0.0, 0.120, 0.052, GLASS)
        picture(p, box, "f", 0.78, 0.0, 0.080, 0.046, cell("wide", 1, 8))
        picture(p, box, "l", 0.72, 0.0, 0.080, 0.046, cell("wide", 0, 8))
    band = plain(p, "sandrender", 0.25, 0.028)
    for k in range(n):
        z = first + k * step
        if L == 2:
            crate(p, x0, y0 - 0.045, x1, y0, z - 0.004, z + 0.022, band, skip="b")
            flat(p, (x0, y0 - 0.045, x1, y0), z, "concrete")
            upright(p, (x0, y0), (x1, y0), z, z + step + (0.016 if k == n - 1 else 0), GLASS)
            continue
        m = x0 + (x1 - x0) * 0.5
        upright(p, (x0, y0), (m, y0), z, z + step, GLASS)
        upright(p, (m, y0), (x1, y0), z, z + step, GLASS)
        left = k % 2 == 0
        wrap, side = 0.036, "l" if left else "r"
        w = wrap / (x1 - x0)
        small_balcony(p, box, "f", -w if left else 0.0, 1.0 if left else 1 + w, z + 0.003, deep, band)
        f = 0.150 / (y1 - y0)
        small_balcony(p, box, side, 1 - f if left else 0.0, 1.0 if left else f, z + 0.003, wrap, band)
        # Screens against the sun, never two above each other.
        a = x0 + 0.004 + (0.150 if left else 0.030)
        pierced(p, (a, y0 - deep + 0.004), (a + 0.080, y0 - deep + 0.004), z + 0.027, z + step - 0.004, 2)
        if L == 0 and k in (1, 4):
            bush(p, x1 - 0.030, y0 - deep + 0.016, z + 0.004, 0.009, 0.036, flower=k == 4)
    if L == 0:  # sun blinds, kitchen balconies at the back, a canopy over the entrance
        for k, f0, f1, tone in ((0, 0.72, 0.98, 4), (2, 0.02, 0.30, 11), (3, 0.70, 0.96, 4), (4, 0.72, 0.98, 11)):
            awning(p, (x0, y0 - 0.030, x1, y1), "f", f0, f1, first + (k + 1) * step - 0.005, 0.040, tone, poles=False)
        for k in range(1, n, 2):
            balcony(p, box, "b", 0.34, 0.66, first + k * step + 0.003, 0.028, band)
        crate(p, x0 + 0.020, y0 - 0.110, x0 + 0.140, y0 - 0.060, 0.050, 0.055, WHITE, WHITE, under="concrete")
        for x in (x0 + 0.026, x0 + 0.134):
            rod(p, (x, y0 - 0.104, -0.03), (x, y0 - 0.104, 0.050), 0.005, "steel")
    if L < 2:  # slab over the topmost balcony
        crate(p, x0 - 0.010, y0 - deep - 0.004, x1 + 0.010, y0, top - 0.004, top + 0.006, WHITE, WHITE, skip="b", under="concrete")
    flat_top(p, box, top + (0.016 if L == 2 else 0), "sandvilla", "screed", 0.016)
    # Machine room, a flat behind a pergola, tanks.
    room = (x0 + 0.030, y0 + 0.130, x1 - 0.110, y1 - 0.040)
    up = block(p, room, "sandvilla", z=top, high=0.050, blank="frbl", parapet=0.006)
    if L < 2:
        picture(p, room, "f", 0.5, top, 0.070, 0.042, GLASS)
        z = top + 0.044
        slab(p, [(room[0], y0 + 0.040, z), (room[2], y0 + 0.040, z), (room[2], room[1], z), (room[0], room[1], z)], ("mats", 0.12, 0.1))
        for x in (room[0] + 0.004, room[2] - 0.004) if L == 0 else ():
            rod(p, (x, y0 + 0.044, top), (x, y0 + 0.044, z), 0.005, "wood")
    tank(p, x1 - 0.060, y1 - 0.060, top, "steel", 0.022, 0.034, legs=0.014 if L == 0 else 0.0)
    if L == 0:
        tank(p, x1 - 0.060, y1 - 0.125, top, "steel", 0.022, 0.034)
        dish(p, x1 - 0.050, y0 + 0.060, top, 20, 0.026)
        aerial(p, room[0] + 0.030, room[3] - 0.030, up, 0.045)


def villa(p):
    """Three storeys set on each other like boxes, the middle one behind a screen of pierced blocks."""
    L = p.level
    low, mid, high = (-0.345, 0.020, -0.030, 0.290), (-0.365, -0.040, -0.060, 0.270), (-0.290, 0.075, -0.062, 0.268)  # not flush, or walls and parapet flicker
    f1, f2, f3 = 0.058, 0.120, 0.178
    walls(p, low, DEEP if L == 0 else -0.03, f1, "sandvilla", blank="frbl")
    flat(p, low, f1, "concrete")
    walls(p, mid, f1, f2 + (0.012 if L == 2 else 0), "limewash", blank="frb" if L < 2 else "r")
    if L == 0:
        below(p, mid, f1)
    flat_top(p, mid, f2 + (0.012 if L == 2 else 0), "limewash", "screed", 0.012)
    block(p, high, "limewash", z=f2, high=f3 - f2, blank="frbl", parapet=0.010)
    # Stair tower of brick between the boxes.
    crate(p, -0.075, 0.110, -0.012, 0.190, DEEP if L == 0 else -0.03, f3 + 0.034, plain(p, "redbrick", 0.07, 0.2), "concrete")
    if L == 2:
        return
    picture(p, (-0.075, 0.110, -0.012, 0.190), "f", 0.5, f1, 0.022, 0.110, cell("panes", 5, 16))
    for f in (0.24, 0.62):
        picture(p, low, "f", f, 0.0, 0.100, 0.048, GLASS)
    door(p, low, "f", 0.90, 6, 0.036, 0.048)
    picture(p, mid, "f", 0.76, f1 + 0.010, 0.110, 0.042, GLASS)
    pierced(p, (mid[0] + 0.004, mid[1] - 0.010), (mid[0] + 0.180, mid[1] - 0.010), f1 + 0.002, f2 + 0.004, 4)
    for f in (0.30, 0.72):
        picture(p, high, "f", f, f2 + 0.001, 0.080, 0.044, GLASS)
        picture(p, mid, "b", f, f1 + 0.014, 0.060, 0.034, cell("panes", 12, 16))
    picture(p, high, "l", 0.5, f2 + 0.014, 0.060, 0.030, cell("panes", 12, 16))
    # Terrace on the second floor under a reed roof.
    z = f2 + 0.048
    slab(p, [(-0.290, 0.005, z), (-0.150, 0.005, z), (-0.150, 0.075, z), (-0.290, 0.075, z)], ("mats", 0.12, 0.3))
    if L == 0:
        for x in (-0.286, -0.154):
            rod(p, (x, 0.009, f2), (x, 0.009, z), 0.005, "wood")
        crate(p, -0.084, -0.036, -0.076, -0.028, -0.03, f1, WHITE)
        dish(p, -0.110, 0.230, f3, 20, 0.020)
    bush(p, -0.095, -0.010, f2, 0.015, 0.032, flower=True)
    if L == 0:
        bush(p, -0.330, -0.012, f2, 0.013, 0.028)
    solar(p, -0.200, 0.190, f3, 0, 0.060)


def villa_and_tower(p):
    """Behind a garden wall the villa of a family that has built flats to let on the other half of its ground."""
    L = p.level
    patch(p, SITE, "concrete", far=True)
    villa(p)
    tower(p)
    # Garden with the pool.
    patch(p, [(-0.385, -0.345), (0.000, -0.345), (0.000, -0.060), (-0.385, -0.060)], "leaves", 0.003, edge=False, far=True)
    pool = (-0.330, -0.250, -0.120, -0.150)
    flat(p, (pool[0] - 0.020, pool[1] - 0.030, pool[2] + 0.020, pool[3] + 0.020), 0.005, WHITE)
    flat(p, pool, 0.007, WATER)
    court(p, [(-0.395, 0.290), (-0.395, -0.360), (0.015, -0.360), (0.015, -0.180)], "sandvilla", 0.034, ((1, 0.86, 0.036, cell("entries", 6, 16)),))
    parasol(p, -0.200, -0.285, 0.004, 2)
    for x in (-0.300, -0.260, -0.155):
        bed(p, x, -0.292, 0.004)
    palm_tree(p, -0.365, -0.110, 0.185, 0.080)
    palm_tree(p, -0.050, -0.250, 0.150, 0.074)
    if L == 0:
        palm_tree(p, 0.375, -0.330, 0.170, 0.074)
        palm_tree(p, -0.355, -0.325, 0.120, 0.064)
    for x, y in ((-0.020, -0.100), (-0.020, -0.320), (-0.375, -0.200))[:3 if L == 0 else 1]:
        shrub(p, x, y, 0.022)
    car(p, 0.120, -0.290, 90, 7)
    if L == 0:
        car(p, 0.260, -0.290, 90, 9)


def build(variant):
    """Homes of the city's rich, from the Beirut of the 1950s to the Gulf of today."""
    def one(sheet, level):
        p = Part(sheet, level)
        (corner_house, villa_and_tower)[variant - 1](p)
        return p.done()
    return one
