"""The models town_arab_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


def under(p, x0, y0, x1, y1, z):
    """Underside of something that stands out over the street."""
    skinned(p, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], ("concrete", 0.3, 0.1))


def deck(p, x0, y0, x1, y1, z, skin=("concrete", 0.3, 0.1)):
    skinned(p, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], skin)


def bay_room(p, x0, x1, y, deep, z, high, wall):
    """A balcony that its owner has walled or glazed in: a piece of wall with its own windows, standing on the old slab."""
    walls(p, (x0, y - deep, x1, y), z, z + high, wall, skip="b")
    deck(p, x0, y - deep, x1, y, z + high)
    if p.level == 0:
        crate(p, x0 - 0.003, y - deep - 0.003, x1 + 0.003, y, z - 0.004, z + 0.004, ("concrete", 0.2, 0.1), "concrete", skip="b")
        under(p, x0, y - deep, x1, y, z - 0.004)


def frame(p, box, side, top, storeys, first):
    """Edges of the floors and columns that show in a wall of bare brick."""
    if p.level == 2:
        return
    at, a, _ = facing(box, side)
    step, out, skin = (top - first) / storeys, -0.002, ("concrete", 0.3, 0.1)
    for k in range(storeys):
        z = first + k * step
        skinned(p, [at(0, out, z - 0.005), at(a, out, z - 0.005), at(a, out, z + 0.005), at(0, out, z + 0.005)], skin)
    for f in (0.0, 0.5, 1.0):
        u = 0.006 + (a - 0.012) * f
        skinned(p, [at(u - 0.006, out * 1.3, 0.0), at(u + 0.006, out * 1.3, 0.0), at(u + 0.006, out * 1.3, top), at(u - 0.006, out * 1.3, top)], ("concrete", 0.05, 0.1))


def shops(p, box, side, places, high=0.050):
    """Shutters and open shop fronts, (place, picture, width, colour of the board above) each."""
    for f, k, w, tone in places:
        picture(p, box, side, f, 0.0, w, high, cell("wide", k, 8))
        picture(p, box, side, f, high + 0.001, w, 0.011, cell("cloth", tone, 16), 0.006)


def cooler(p, box, side, f, z):
    """Air conditioner on brackets."""
    if p.level:
        return
    at, a, _ = facing(box, side)
    u = a * f
    crate(p, u - 0.009, -0.011, u + 0.009, 0.0, z, z + 0.012, cell("panes", 14, 16), "concrete", skip="b", at=at)


def pole(p, x, y, high=0.17):
    """Power pole of the street."""
    if p.level == 0:
        rod(p, (x, y, -0.05), (x, y, high), 0.006, "wood")
        rod(p, (x - 0.022, y, high * 0.93), (x + 0.022, y, high * 0.93), 0.004, "wood")


def frame_block(p):
    """Five storeys on a narrow plot, side walls of bare brick that wait for a neighbour, every balcony closed in by its own family."""
    L = p.level
    x0, y0, x1, y1 = main = (-0.330, -0.200, 0.060, 0.180)
    near, shed_ = (0.060, -0.175, 0.340, 0.130), (-0.180, 0.180, 0.060, 0.310)
    patch(p, [(-0.37, -0.37), (0.37, -0.37), (0.40, -0.34), (0.40, 0.32), (0.37, 0.35), (-0.37, 0.35), (-0.39, 0.32), (-0.39, -0.34)], "earth")
    first, high, n = 0.068, 0.062, 4
    top = first + high * n
    # Render to the street and the yard, brick to the sides.
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, first, "sandrender", skip="rl", blank="f" if L < 2 else "")  # shops hide it
    walls(p, main, 0.0 if L == 0 else -0.03, first, "infill", skip="fb", blank="rl")
    walls(p, main, first, top + (0.014 if L == 2 else 0), "sandrender", n, skip="rl")
    walls(p, main, first, top + (0.014 if L == 2 else 0), "infill", n, skip="fb", blank="rl")
    flat_top(p, main, top + (0.014 if L == 2 else 0), "sandrender", "screed")
    frame(p, main, "l", top, n, first)
    frame(p, main, "r", top, n, first)
    for side, f, k, w in (("l", 0.27, 1, 10), ("l", 0.27, 3, 6), ("l", 0.74, 2, 6), ("r", 0.72, 3, 7), ("r", 0.26, 2, 10)):
        window(p, main, side, f, first + k * high + 0.018, w, 0.028, 0.028)
    # Two stacks of balconies: what closes each one in, from the first floor up.
    left, right = (x0 + 0.012, x0 + 0.166), (x1 - 0.166, x1 - 0.012)
    deep = 0.046
    for (a, b), kinds in ((left, ("tilepink", None, "colonial", "infill")), (right, (None, "sky", "cloth", "tilewhite"))):
        for k, kind in enumerate(kinds):
            z = first + k * high
            if kind in p.sheet.walls:
                bay_room(p, a, b, y0, deep, z, high - 0.005, kind)
                continue
            balcony(p, main, "f", (a - x0) / (x1 - x0), (b - x0) / (x1 - x0), z + 0.002, deep, "rail" if k == 1 else plain(p, "sandrender", 0.15, 0.024))
            if kind == "cloth" and L < 2:  # curtains against the sun
                for u, w, tone in ((a, 0.52, 10), (a + (b - a) * 0.55, 0.45, 11)):
                    v = u + (b - a) * w
                    slab(p, [(u, y0 - deep - 0.003, z + 0.018), (v, y0 - deep - 0.003, z + 0.018), (v, y0 - deep + 0.002, z + high - 0.006), (u, y0 - deep + 0.002, z + high - 0.006)],
                         cell("cloth", tone, 16))
            elif L == 0:
                laundry(p, (a + 0.006, y0 - deep - 0.006), (b - 0.006, y0 - deep - 0.006), z - 0.004, 0.030, k)
    for k in range(n):  # stair windows between them
        picture(p, main, "f", 0.5, first + k * high + 0.012, 0.024, 0.040, cell("panes", 5, 16))
    # The street: shops under the balconies, the door of the house in the middle.
    shops(p, main, "f", ((0.14, 4, 0.084, 2), (0.36, 5, 0.070, 3), (0.70, 4, 0.084, 4), (0.90, 5, 0.066, 5)))
    door(p, main, "f", 0.515, 5)
    awning(p, main, "f", 0.03, 0.26, 0.056, 0.060, 9)
    awning(p, main, "f", 0.59, 0.81, 0.056, 0.060, 10)
    # The yard side: kitchen balconies.
    for k in (1, 3) if L == 0 else (3,):
        balcony(p, main, "b", 0.10, 0.46, first + k * high, 0.030)
        laundry(p, (x0 + 0.225, y1 + 0.036), (x0 + 0.345, y1 + 0.036), first + k * high - 0.012, 0.034, k)
    bay = (x0 + 0.03, x0 + 0.15)
    if L < 2:
        for k, w in ((2, "infill"), (0, "sky"))[:2 if L == 0 else 1]:
            z = first + k * high
            walls(p, (bay[0], y1, bay[1], y1 + 0.030), z, z + high - 0.006, w, skip="f")
            deck(p, bay[0], y1, bay[1], y1 + 0.030, z + high - 0.006)
            if L == 0:
                under(p, bay[0], y1, bay[1], y1 + 0.030, z)
    # The older house next door, three storeys, and a workshop behind.
    low = block(p, near, "ochre", 3, blank="l", high=0.060)
    shops(p, near, "f", ((0.27, 6, 0.074, 3), (0.72, 4, 0.080, 2)), 0.046)
    awning(p, near, "f", 0.52, 0.93, 0.052, 0.050, 5)
    for z, f in ((0.062, 0.92), (0.122, 0.50))[:2 if L == 0 else 1]:
        balcony(p, near, "f", 0.08, f, z, 0.028)
        picture(p, near, "f", 0.33, z + 0.002, 0.032, 0.044, cell("entries", 15, 16))
    door(p, near, "r", 0.52, 1)
    leanto(p, shed_, "b", 0.044, 0.062, "cement", "rust")
    picture(p, shed_, "b", 0.5, 0.0, 0.070, 0.040, cell("wide", 6, 8))
    tank(p, 0.300, -0.120, low, "blue", 0.019, 0.032)
    if L == 0:
        dish(p, 0.130, -0.110, low, 20, 0.020)
        laundry(p, (0.090, 0.060), (0.230, 0.060), low, 0.036, 2)
    # On the roof: stair head, a room that a son has added, columns for more, tanks and dishes.
    head, room = (-0.150, 0.020, -0.065, 0.140), (-0.320, 0.030, -0.150, 0.165)
    crown = block(p, room, "infill", z=top, high=0.052, blank="l", parapet=0.006)
    lift = block(p, head, "cement", z=top, high=0.064, blank="frbl", parapet=0.006)
    picture(p, head, "r", 0.5, top, 0.026, 0.042, cell("entries", 4, 16))
    door_z = top + 0.001
    picture(p, room, "f", 0.42, door_z, 0.028, 0.042, cell("entries", 3, 16))
    if L < 2:
        slab(p, [(-0.315, -0.060, top + 0.044), (-0.165, -0.060, top + 0.044), (-0.165, 0.030, top + 0.050), (-0.315, 0.030, top + 0.050)], ("mats", 0.12, 0.1))
        for x in (-0.311, -0.169) if L == 0 else ():
            rod(p, (x, -0.056, top), (x, -0.056, top + 0.045), 0.006, "wood")
    stub(p, [(x1 - 0.012, y0 + 0.012), (x1 - 0.012, -0.010), (x1 - 0.012, y1 - 0.012), (-0.135, y0 + 0.012), (x0 + 0.012, y0 + 0.012)][::1 if L == 0 else 2], top + 0.012, 0.026)
    tank(p, 0.010, 0.130, top, "steel", 0.023, 0.034, legs=0.022)
    tank(p, -0.109, 0.080, lift, "steel", 0.022, 0.030)
    laundry(p, (-0.215, -0.110), (-0.060, -0.110), top, 0.042, 6)
    dish(p, 0.005, -0.090, top, 25, 0.026)
    if L == 0:
        dish(p, -0.040, -0.150, top, 10, 0.022)
        dish(p, -0.275, 0.080, crown, 25, 0.022)
        tank(p, 0.005, 0.065, top, "black", 0.020, 0.034)
    aerial(p, -0.195, 0.130, crown, 0.055)
    for side, f, z in (("f", 0.46, 2), ("f", 0.545, 3), ("l", 0.40, 2), ("r", 0.62, 3), ("b", 0.62, 1), ("b", 0.92, 2)):
        cooler(p, main, side, f, first + z * high + 0.004)
    car(p, -0.225, -0.325, 90, 9)
    if L == 0:
        pickup(p, 0.080, -0.330, 90, 5)
        tree(p, 0.240, 0.240, 0.070, 3)
    palm_tree(p, 0.335, -0.315, 0.150, 0.064)
    pole(p, -0.355, -0.290)


def light_well(p):
    """Three houses of one family grown together round a light well: three storeys and four to the street, two behind."""
    L = p.level
    a, b = (-0.330, -0.260, -0.010, -0.020), (-0.010, -0.230, 0.280, 0.140)
    c, d = (-0.330, -0.020, -0.120, 0.300), (-0.120, 0.140, 0.240, 0.300)
    patch(p, [(-0.37, -0.38), (0.37, -0.38), (0.40, -0.35), (0.40, 0.33), (0.37, 0.36), (-0.37, 0.36), (-0.40, 0.33), (-0.40, -0.35)], "earth")
    top_a = block(p, a, "ochre", 3, high=0.062)
    top_c = block(p, c, "sky", 2, high=0.061)
    top_d = block(p, d, "sandrender", 2, high=0.066, blank="r")
    # The tallest stands out over its shops.
    first = 0.066
    if L == 0:
        crate(p, *b, DEEP, 0.0, "concrete")
    walls(p, b, 0.0 if L == 0 else -0.03, first, "cement", blank="fr" if L < 2 else "")
    upper = (b[0], b[1] - 0.026, b[2] + 0.018, b[3])
    top_b = block(p, upper, "cement", 3, z=first, high=0.063)
    if L == 0:
        under(p, upper[0], upper[1], upper[2], b[1], first)
        under(p, b[2], b[1], upper[2], b[3], first)
    # The well between them: damp ground, a drain and lines across, seen only from above.
    if L == 0:
        laundry(p, (-0.112, 0.070), (-0.018, 0.070), 0.110, 0.036, 1)
    # The street.
    shops(p, a, "f", ((0.20, 4, 0.080, 4), (0.80, 5, 0.076, 2)), 0.046)
    door(p, a, "f", 0.5, 7)
    shops(p, b, "f", ((0.17, 5, 0.072, 5), (0.48, 4, 0.084, 3), (0.82, 4, 0.080, 9)), 0.046)
    awning(p, a, "f", 0.05, 0.36, 0.054, 0.062, 8)
    awning(p, a, "f", 0.66, 0.95, 0.054, 0.050, 11)
    awning(p, b, "f", 0.33, 0.98, 0.056, 0.080, 9)
    if L < 2:  # a wooden bay window of the old kind on the ochre house, a balcony along the grey one
        crate(p, a[0] + 0.105, a[1] - 0.030, a[0] + 0.195, a[1], 0.066, 0.172, cell("panes", 9, 16), "wood", skip="b", r=("wood", 0.05, 0.2), l=("wood", 0.05, 0.2),
              under="wood" if L == 0 else None)
    for k, (f0, f1) in enumerate(((0.05, 0.52), (0.05, 0.95), (0.48, 0.95))):
        z = first + k * 0.063
        balcony(p, upper, "f", f0, f1, z + 0.002, 0.030, "rail" if k != 1 else plain(p, "ochre", 0.2, 0.024))
        picture(p, upper, "f", (f0 + f1) / 2, z + 0.003, 0.036, 0.044, cell("entries", (8, 10, 15)[k], 16))
    # Outside stair to the upper floor of the blue house, and doors.
    stair(p, -0.348, 0.035, 0, 0.170, 0.061, 0.034)
    picture(p, c, "l", 0.27, 0.062, 0.028, 0.044, cell("entries", 3, 16))
    if L < 2:
        crate(p, -0.365, 0.205, -0.330, 0.250, DEEP if L == 0 else -0.03, 0.061, plain(p, "cement", 0.05, 0.06), "concrete", skip="r")
    door(p, c, "b", 0.52, 4)
    door(p, d, "b", joint(p, d, "b", "sandrender", 2), 5)
    shops(p, b, "r", ((0.72, 6, 0.074, 3),), 0.046)
    balcony(p, d, "b", 0.52, 0.94, 0.068, 0.028)
    # Roofs: stair heads, washing, shelter, tanks, dishes.
    head = (0.175, 0.020, 0.290, 0.130)
    lift = block(p, head, "cement", z=top_b, high=0.056, blank="frbl", parapet=0.006)
    picture(p, head, "l", 0.5, top_b, 0.028, 0.042, cell("entries", 4, 16))
    tank(p, 0.235, 0.075, lift, "steel", 0.024, 0.032)
    tank(p, 0.030, 0.100, top_b, "black", 0.021, 0.034, legs=0.016 if L == 0 else 0.0)
    laundry(p, (0.015, -0.200), (0.015, 0.040), top_b, 0.040, 3)
    laundry(p, (0.080, -0.200), (0.080, 0.040), top_b, 0.040, 6)
    dish(p, 0.245, -0.190, top_b, 20, 0.024)
    aerial(p, 0.270, 0.040, lift, 0.050)
    room = (-0.322, -0.150, -0.190, -0.028)
    crown = block(p, room, "infill", z=top_a, high=0.052, blank="bl", parapet=0.006)
    picture(p, room, "r", 0.5, top_a, 0.028, 0.042, cell("entries", 1, 16))
    dish(p, -0.255, -0.080, crown, 25, 0.022)
    if L < 2:
        z = top_a + 0.046
        slab(p, [(-0.190, -0.150, z), (-0.070, -0.150, z), (-0.070, -0.030, z), (-0.190, -0.030, z)], cell("cloth", 10, 16))
        for y in (-0.145, -0.035):
            rod(p, (-0.074, y, top_a), (-0.074, y, z), 0.006, "wood")
    stub(p, [(-0.318, -0.248), (-0.170, -0.248), (-0.022, -0.248)], top_a + 0.012)
    tank(p, -0.045, -0.200, top_a, "steel", 0.020, 0.032, legs=0.014)
    laundry(p, (-0.300, 0.060), (-0.150, 0.060), top_c, 0.040, 1)
    solar(p, -0.225, 0.240, top_c, 0, 0.060)
    solar(p, 0.070, 0.225, top_d, 0, 0.060)
    if L == 0:
        laundry(p, (-0.300, 0.140), (-0.150, 0.140), top_c, 0.040, 5)
        tank(p, 0.195, 0.255, top_d, "blue", 0.020, 0.032)
        dish(p, -0.060, 0.230, top_d, 15, 0.022)
        stub(p, [(0.228, 0.152), (0.228, 0.288), (0.050, 0.288)], top_d + 0.012)
    for box, side, f, z in ((a, "f", 0.10, 0.130), (a, "f", 0.90, 0.070), (upper, "r", 0.32, 0.135), (upper, "r", 0.62, 0.200), (d, "b", 0.10, 0.075)):
        cooler(p, box, side, f, z)
    car(p, -0.200, -0.365, 90, 3)
    palm_tree(p, 0.330, 0.250, 0.150, 0.066)
    if L == 0:
        car(p, 0.350, 0.060, 0, 9)
        pile(p, 0.310, -0.200, 0.350, -0.160, 0.026, 2)
        tree(p, 0.040, 0.345, 0.055, 5)
    pole(p, 0.385, -0.300)


def build(variant):
    """Flats and grown-together houses of the city's middle class, from Casablanca to Baghdad."""
    def one(sheet, level):
        p = Part(sheet, level)
        (frame_block, light_well)[variant - 1](p)
        return p.done()
    return one
