"""The models town_africa_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.town_latin_poor import LOW, cistern, pole, settle, tyre, wire
from models.village_africa_mid import false_front, mango, mend
from models.village_africa_poor import hearth, stones

RED, BLUE, GREEN, YELLOW, STRIPES, CANVAS, TARP = 2, 3, 4, 5, 9, 11, 12  # pictures of the strip cloth


# ---------------------------------------------------------------- the street and the yard

def roofed(p, at, w, d, front, back, cover, lip=0.0):
    """Sheet or cloth that slopes from front (-y) to back, seen from both sides; cover: a roof or a picture of the strip cloth."""
    o = [at(w + lip, d + lip, back), at(-w - lip, d + lip, back), at(-w - lip, -d - lip, front), at(w + lip, -d - lip, front)]
    skin = cell("cloth", cover, 16) if isinstance(cover, int) else cover_skin(p, cover, 2 * w, 2 * d, abs(o[0][0] * 3 + o[0][1]))
    if p.level == 2:
        return skinned(p, o, skin)
    slab(p, o, skin)


def trader(p, x, y, turn, w, cover, goods, high=0.056):
    """Street stall: a table of wares under cloth, plastic or tin on four sticks."""
    L, at, d = p.level, stand(x, y, turn), 0.024
    roofed(p, at, w, d, high, high - 0.009, cover, 0.006)
    if L == 2:  # the wares, up to the cloth
        return skinned(p, [at(-w, -d, LOW), at(w, -d, LOW), at(w, -d, high - 0.002), at(-w, -d, high - 0.002)], cell("goods", goods, 16))
    for u, v in ((-w, -d), (w, -d), (w, d), (-w, d)) if L == 0 else ((0.0, -d),):  # far off one post must do
        rod(p, at(u, v, LOW), at(u, v, high - (0.001 if v < 0 else 0.008)), 0.005 if L == 0 else 0.007, "wood")
    crate(p, -w + 0.003, -d - 0.004, w - 0.003, 0.006, LOW, 0.020, "wood", cell("goods", goods, 16), skip="" if L == 0 else "b", at=at)
    if L == 0:  # heaps of fruit, bowls of grain
        for k in range(2):
            q = at(-w + 0.012 + (2 * w - 0.024) * k, -0.009 + 0.005 * (k % 2), 0)
            lathe(p, q[0], q[1], [(0.0068, 0.020), (0, 0.028)], 5, "coats", 0.03, ((0, 12, 1, 3, 15)[(k + goods) % 5] + 0.25) / 16)


def parasol(p, x, y, k, r=0.034, high=0.056):
    """Trader under a sunshade, wares on the ground."""
    if p.level == 2:
        return
    n = 7 if p.level == 0 else 5
    lathe(p, x, y, [(r, high - 0.011), (0, high)], n, "cloth", 0.98 / 16, (k + 0.01) / 16, rows=(0.1, 0.9), turn=x * 9)
    if p.level == 0:
        lathe(p, x, y, [(0, high - 0.001), (r, high - 0.0118)], n, "cloth", 0.98 / 16, (k + 0.01) / 16, rows=(0.1, 0.9), turn=x * 9)
        rod(p, (x, y, LOW), (x, y, high - 0.002), 0.004, "wood")
        at = stand(x + 0.004, y - 0.020, x * 200)
        skinned(p, [at(-0.018, -0.010, 0.003), at(0.018, -0.010, 0.003), at(0.018, 0.010, 0.003), at(-0.018, 0.010, 0.003)], cell("garden", 6, 8))


def rooms(p, box, side, first, n, seed=0, near=6):
    """Let rooms: door and shutter by turns along one side. near: how many of them still show at level 1."""
    kinds = (3, 9, 2, 0, 10, 4, 3, 6)
    for i in range(n if p.level == 0 else near):
        m = n if p.level == 0 else near
        f = first + (1 - 2 * first) * i / max(m - 1, 1)
        picture(p, box, side, f, 0.0, 0.029, 0.045, cell("entries", kinds[(i + seed) % 8], 16))
        if p.level == 0 and i < n - 1:
            window(p, box, side, f + (1 - 2 * first) / (n - 1) / 2, 0.018, (13, 7, 9)[(i + seed) % 3], 0.022, 0.021)


def cook_shed(p, x, y, turn):
    """Shared kitchen: rusty tin on posts, a soot-dark back wall, a hearth and firewood."""
    L, at, w, d = p.level, stand(x, y, turn), 0.058, 0.038
    roofed(p, at, w, d, 0.060, 0.046, "rust", 0.008)
    if L == 2:
        return crate(p, -w, -d * 0.6, w, d, LOW, 0.046, plain(p, "mud", 0.1, 0.046), at=at, skip="b")
    for u, v, z in ((-w, -d, 0.059), (w, -d, 0.059), (w, d, 0.046), (-w, d, 0.046))[:4 if L == 0 else 2]:
        rod(p, at(u, v, LOW), at(u, v, z), 0.007, "wood")
    crate(p, -w, d - 0.006, w, d, LOW, 0.030, plain(p, "mud", 0.1, 0.03), plain(p, "mud", 0.1, 0.01), at=at)
    if L == 0:
        hearth(p, *at(-0.020, -0.012, 0)[:2], 0.012)
        q = at(0.036, 0.024, 0)
        woodpile(p, (q[0] - 0.016, q[1] - 0.006, q[0] + 0.016, q[1] + 0.006), 0.018)


def tap(p, x, y):
    """The only tap: a wet slab, a standpipe and the queue of cans and basins."""
    L = p.level
    if L == 2:
        return
    crate(p, x - 0.030, y - 0.024, x + 0.030, y + 0.024, LOW, 0.005, "concrete", "concrete")
    if L == 0:
        crate(p, x - 0.005, y + 0.010, x + 0.005, y + 0.018, 0.004, 0.036, "concrete", "concrete")
        rod(p, (x, y + 0.012, 0.030), (x, y - 0.004, 0.027), 0.005, "steel")
    cans = ((0.000, -0.006, 3), (-0.018, -0.012, 2), (0.018, -0.014, 3), (-0.036, -0.030, 0), (-0.050, -0.038, 3), (0.040, -0.026, 2))
    for i, (u, v, k) in enumerate(cans if L == 0 else ()):
        z = 0.004 if i < 3 else -0.02
        crate(p, -0.005, -0.0035, 0.005, 0.0035, z, 0.018 if i < 3 else 0.014, coat(k), coat(k), at=stand(x + u, y + v, i * 37))


# ---------------------------------------------------------------- 01: the compound

def compound(p):
    """Rows of rooms let singly, all under rusty tin, about two yards: a kitchen, a tap and a mango tree in the large one,
    washing in the narrow one. Shops look on to the street, and traders line it."""
    L = p.level
    front, shops = (-0.405, -0.285, -0.070, -0.165), (0.000, -0.300, 0.400, -0.160)
    left, right = (-0.410, -0.145, -0.290, 0.275), (0.290, -0.140, 0.405, 0.300)
    middle, back = (0.030, -0.070, 0.150, 0.225), (-0.400, 0.300, 0.190, 0.415)
    rise = 0.30
    r1 = house(p, front, "laterite", "rust", rise=rise, high=0.056)
    r2 = house(p, shops, "ochre", "tin", rise=rise, high=0.064)
    r3 = house(p, left, "mud", "rust", turn=True, rise=rise, high=0.054, blank="l" if L == 2 else "")
    r4 = house(p, right, "sky", "tin", turn=True, rise=rise, high=0.058)
    r5 = house(p, middle, "laterite", "tin", turn=True, rise=rise, high=0.055)
    r6 = house(p, back, "limewash", "rust", rise=rise, high=0.057)
    # Every roof has been patched with what there was.
    mend(p, front, r1, rise, ((-0.330, -0.245, 0.0, 1.0, 1, "tin"), (-0.200, -0.130, 0.1, 1.0, -1, "tin"), (-0.150, -0.110, 0.35, 1.0, 1, "tin")))
    mend(p, shops, r2, rise, ((0.030, 0.105, 0.05, 1.0, 1, "rust"), (0.230, 0.330, 0.0, 1.0, -1, "rust"), (0.310, 0.355, 0.3, 1.0, 1, "rust")))
    mend(p, left, r3, rise, ((-0.080, 0.010, 0.0, 1.0, -1, "tin"), (0.120, 0.190, 0.0, 1.0, 1, "tin"), (0.190, 0.235, 0.4, 1.0, -1, "tin")), True)
    mend(p, right, r4, rise, ((0.050, 0.150, 0.0, 1.0, 1, "rust"), (-0.080, 0.020, 0.0, 1.0, -1, "rust"), (0.200, 0.250, 0.1, 0.9, 1, "rust")), True)
    mend(p, middle, r5, rise, ((0.090, 0.180, 0.0, 1.0, -1, "rust"), (-0.040, 0.050, 0.0, 1.0, 1, "rust")), True)
    mend(p, back, r6, rise, ((-0.250, -0.150, 0.0, 1.0, 1, "tin"), (0.020, 0.110, 0.0, 1.0, -1, "tin"), (-0.080, -0.030, 0.3, 1.0, 1, "tin")))
    if L == 0:
        m, n = (left[0] + left[2]) / 2, (back[1] + back[3]) / 2
        stones(p, lambda x, y: (x, y, r3 - abs(x - m) * rise * 2 + 0.002), [(-0.310, -0.110), (-0.322, 0.050), (-0.385, -0.040), (-0.378, 0.230)])
        stones(p, lambda x, y: (x, y, r6 - abs(y - n) * rise * 2 + 0.002), [(-0.340, 0.320), (-0.120, 0.312), (0.060, 0.330), (0.120, 0.395)])
    # Shops with their stepped front, tin over the pavement on either side of it.
    false_front(p, 0.120, 0.275, shops[1] - 0.008, 0.082, 0.018, "sky")
    if L < 2:
        for x, k in ((0.060, 5), (0.168, 4), (0.227, 5), (0.336, 4)):
            q = shops if x in (0.060, 0.336) else (shops[0], shops[1] - 0.008, *shops[2:])
            picture(p, q, "f", x / 0.400, 0.0, 0.052, 0.046, cell("wide", k, 8))
    for x0, x1, cover in ((0.004, 0.116, "rust"), (0.279, 0.396, "tin")):
        x, w = (x0 + x1) / 2, (x1 - x0) / 2
        roofed(p, stand(x, shops[1] - 0.022), w, 0.020, 0.047, 0.056, cover)
        for s in (-1, 1) if L < 2 else ():
            rod(p, (x + s * (w - 0.005), shops[1] - 0.040, LOW), (x + s * (w - 0.005), shops[1] - 0.040, 0.047), 0.006, "wood")
    rooms(p, front, "f", 0.12, 4, 1, 3)
    rooms(p, left, "r", 0.09, 7, 0, 5)
    rooms(p, middle, "l", 0.12, 5, 3, 4)
    rooms(p, right, "l", 0.10, 6, 2, 4)
    rooms(p, back, "f", 0.13, 6, 4, 4)
    if L == 0:
        rooms(p, back, "b", 0.15, 5, 1)
        rooms(p, middle, "r", 0.18, 3, 5)
        rooms(p, right, "r", 0.18, 3, 0)
    # Way in from the street between two posts, under a beam.
    if L < 2:
        for x in (-0.064, -0.006):
            crate(p, x - 0.006, -0.262, x + 0.006, -0.250, LOW, 0.058, plain(p, "ochre", 0.012, 0.058), "concrete", skip="" if L == 0 else "b")
        slab(p, [(-0.072, -0.266, 0.060), (0.002, -0.266, 0.060), (0.002, -0.246, 0.064), (-0.072, -0.246, 0.064)], cover_skin(p, "rust", 0.07, 0.03))
    # The large yard.
    veranda(p, (left[2], -0.125, left[2] + 0.038, 0.255), "r", 0.041, 0.049, "rust", 5, 0.006)
    cook_shed(p, -0.110, 0.180, 6)
    tap(p, -0.040, -0.055)
    shade(p, -0.150, 0.030, 0.058)
    laundry(p, (-0.215, -0.090), (-0.110, -0.110), 0, 0.044, 1)
    # The narrow yard, its latrine and the wash place at the end.
    laundry(p, (0.215, -0.095), (0.228, 0.120), 0, 0.046, 3)
    if L == 0:
        outhouse(p, 0.235, 0.345, 8, "cement", "rust")
        woodpile(p, (0.160, 0.180, 0.176, 0.215), 0.026)
        for x, y, kind in ((0.166, -0.052, "drum"), (-0.056, -0.140, "blue")):
            cistern(p, x, y, 0, kind, 0.011, 0.030)
    palm_tree(p, 0.355, 0.375, 0.085, 0.056)
    if L < 2:
        tank_stand(p, 0.215, 0.215)
    # The market.
    for i, (x, turn, w, cover, goods) in enumerate(((-0.375, 4, 0.036, TARP, 3), (-0.275, -3, 0.030, YELLOW, 4), (-0.180, 5, 0.034, "rust", 5), (0.045, -4, 0.034, RED, 3),
                                                    (0.150, 3, 0.036, CANVAS, 5), (0.255, -5, 0.030, BLUE, 4), (0.360, 2, 0.036, STRIPES, 3))):
        trader(p, x, -0.393 + 0.008 * math.sin(i * 2.4), turn, w, cover, goods, 0.052 + 0.003 * (i % 3))
    for x, y, k in ((-0.100, -0.388, RED), (-0.035, -0.352, GREEN), (-0.225, -0.335, STRIPES)):
        parasol(p, x, y, k)
    if L == 0:
        pile(p, 0.193, -0.420, 0.217, -0.402, 0.016, 1)
    settle(p, lambda x, y: (x + 0.009 * math.sin(7 * y + 0.6), y + 0.010 * math.sin(7.5 * x + 1.0)))
    # After settle(), which would draw the bank of the yard out sideways.
    patch(p, [(-0.425, -0.430), (0.425, -0.430), (0.430, 0.38), (0.36, 0.425), (-0.40, 0.425), (-0.430, 0.36)], "earth", edge=L == 0, far=True)


def shade(p, x, y, size):
    """The tree of the yard."""
    if p.level == 0:
        mango(p, x, y, size, False)
    else:
        z, turn = size * 0.55, x * 9
        if p.level == 1:
            lathe(p, x, y, [(size * 0.15, LOW), (size * 0.15, size * 0.7)], 3, "bark", 0.03)
        lathe(p, x, y, [(0, z), (size, z + size * 0.45), (size * 0.72, z + size), (0, z + size * 1.28)], 6 - p.level, "leaves", 0.14, x % 1, turn=turn)


def tank_stand(p, x, y):
    """Black plastic tank on a stand of old iron."""
    z = 0.066
    if p.level:
        crate(p, x - 0.012, y - 0.012, x + 0.012, y + 0.012, LOW, z, ("wood", 0.03, 0.1))
        return cistern(p, x, y, z, "black", 0.017, 0.030)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        rod(p, (x + a * 0.013, y + b * 0.013, LOW), (x + a * 0.013, y + b * 0.013, z), 0.006, "steel")
    crate(p, x - 0.018, y - 0.018, x + 0.018, y + 0.018, z, z + 0.004, "wood", "wood", under="wood")
    cistern(p, x, y, z + 0.004, "black", 0.016, 0.028)


# ---------------------------------------------------------------- 02: the shanties

class Shack:
    """One room of what could be found: at x, y, turned by degrees, half width and half depth, heights at the front and at the
    back, walls (tin, rust, timber, mats, a coat of paint, a wall of the sheet) and cover (tin, rust or a picture of cloth)."""

    def __init__(self, x, y, turn, w, d, front, back, wall, cover, door=3):
        self.x, self.y, self.turn, self.w, self.d, self.front, self.back = x, y, turn, w, d, front, back
        self.wall, self.cover, self.door = wall, cover, door

    def holds(self, x, y, more=0.0):
        a = math.radians(-self.turn)
        u, v = x - self.x, y - self.y
        return abs(math.cos(a) * u - math.sin(a) * v) < self.w + more and abs(math.sin(a) * u + math.cos(a) * v) < self.d + more


def siding(p, wall, long, high, seed):
    """Skin of a shack's wall."""
    if isinstance(wall, int):  # flattened drums, painted
        return "coats", 0.045, (wall + 0.10) / 16, (0.05, 0.9)
    if wall in ("tin", "rust"):
        return *cover_skin(p, wall, long, high, seed), (0.05, 0.98)
    if wall == "mats":
        return "mats", long * 1.2, seed % 1, (0.0, 1.0)
    return plain(p, wall, long, high)


def hidden(s, others, at, a, b, deep, level):
    """Does the wall from a to b stand against a neighbour? Far away a narrow gap no longer counts."""
    m = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if level == 2:
        q = at(*(v * (1 + 0.016 / deep) for v in m), 0)
        return any(n is not s and n.holds(q[0], q[1]) for n in others)
    spots = [at(u * 1.02, v * 1.02, 0) for u, v in (a, b, m)]
    return all(any(n is not s and min(n.front, n.back) > max(s.front, s.back) - 0.012 and n.holds(x, y, 0.004) for n in others) for x, y, _ in spots)


def shack(p, s, i, others):
    L, at, w, d = p.level, stand(s.x, s.y, s.turn), s.w, s.d
    o = [(-w, -d, s.front), (w, -d, s.front), (w, d, s.back), (-w, d, s.back)]
    for k in range(4):
        (a, b, y), (c, e, z) = o[k], o[(k + 1) % 4]
        if L and hidden(s, others, at, (a, b), (c, e), d if k % 2 == 0 else w, L):
            continue
        # Two kinds of sheet on one house, as they came to hand.
        wall = s.wall if k != 1 + i % 3 or isinstance(s.wall, int) else {"tin": "rust", "rust": "tin", "timber": "rust"}.get(s.wall, s.wall)
        skinned(p, [at(a, b, LOW), at(c, e, LOW), at(c, e, z), at(a, b, y)], sunk(siding(p, wall, math.dist((a, b), (c, e)), max(y, z), i * 0.37 + k * 0.21), LOW, max(y, z)))
    lip = (0.009, 0.007, 0.0)[L]
    fall = (s.front - s.back) / (2 * d) * lip
    high = s.back >= s.front
    q = [at(-w - lip, -d - lip, s.front + fall), at(w + lip, -d - lip, s.front + fall), at(w + lip, d + lip, s.back - fall), at(-w - lip, d + lip, s.back - fall)]
    q = q if high else q[2:] + q[:2]
    if isinstance(s.cover, int):
        skinned(p, q, cell("cloth", s.cover, 16))
    else:
        covered(p, q, s.cover)
    if L == 2:
        return
    if L == 0:  # underside
        skinned(p, [(a, b, c - 0.001) for a, b, c in (q[1], q[0], q[3], q[2])], ("wood", 0.1, 0.2))
    if s.door is not None:
        u = w * (0.35 if i % 2 else -0.35)
        tall = min(0.044, s.front - 0.004)
        skinned(p, [at(u - 0.014, -d - 0.003, 0), at(u + 0.014, -d - 0.003, 0), at(u + 0.014, -d - 0.003, tall), at(u - 0.014, -d - 0.003, tall)], cell("entries", s.door, 16))
        if L == 0 and w > 0.05:
            u = -u * 1.4
            skinned(p, [at(u - 0.010, -d - 0.003, 0.018), at(u + 0.010, -d - 0.003, 0.018), at(u + 0.010, -d - 0.003, 0.036), at(u - 0.010, -d - 0.003, 0.036)], cell("panes", (13, 10, 9)[i % 3], 16))

    def roof(u, v):
        x, y, _ = at(u, v, 0)
        return x, y, s.front + (s.back - s.front) * (v + d) / (2 * d) + 0.0016

    if not isinstance(s.cover, int) and (i % 3 == 0 or i % 3 == 2 and L == 0):  # a sheet of plastic or newer iron over the leak
        a, b = (-w * 0.75, -w * 0.05) if i % 2 else (w * 0.10, w * 0.85)
        o = [roof(a, -d * 0.9), roof(b, -d * 0.9), roof(b, d * 0.5), roof(a, d * 0.5)]
        k = (TARP, CANVAS, YELLOW, TARP)[i // 3 % 4]
        if i % 2:
            skinned(p, o, cell("cloth", k, 16))
        else:
            covered(p, o if high else o[2:] + o[:2], "rust" if s.cover == "tin" else "tin")
    if L == 0:
        if i % 7 == 2:
            tyre(p, *roof(w * 0.3, 0.1 * d))
        elif i % 3 == 1:
            stones(p, roof, [(-w * 0.6, -d * 0.6)])


def shanties(p):
    """Rooms of sheet iron, planks, mats and plastic, set down as each family came, no two in line. A block house of two
    storeys has risen among them, and one pole feeds them all."""
    L = p.level
    S = Shack
    tall = (0.105, -0.045, 0.265, 0.110)
    homes = [
        # Along the front.
        S(-0.350, -0.352, 8, 0.062, 0.055, 0.060, 0.047, "rust", "tin", 3),
        S(-0.215, -0.340, -11, 0.056, 0.062, 0.050, 0.060, "timber", "rust", 10),
        S(-0.090, -0.362, 5, 0.052, 0.050, 0.062, 0.050, 10, "rust", 2),
        S(0.085, -0.350, -7, 0.058, 0.060, 0.056, 0.046, "tin", TARP, 9),
        S(0.215, -0.362, 12, 0.055, 0.048, 0.048, 0.058, "timber", "tin", 4),
        S(0.352, -0.345, -5, 0.060, 0.062, 0.064, 0.050, "rust", "rust", 3),
        # Second line.
        S(-0.368, -0.222, -14, 0.050, 0.052, 0.046, 0.056, "mats", CANVAS, 10),
        S(-0.245, -0.208, 17, 0.055, 0.050, 0.060, 0.048, "tin", "rust", 6),
        S(-0.115, -0.235, -4, 0.050, 0.056, 0.050, 0.062, "rust", "tin", 10),
        S(0.060, -0.215, 20, 0.052, 0.050, 0.060, 0.049, 14, "tin", 2),
        S(0.190, -0.232, -9, 0.058, 0.058, 0.052, 0.064, "tin", "rust", 9),
        S(0.335, -0.212, 14, 0.064, 0.050, 0.086, 0.074, "timber", "tin", 3),
        # About the open place.
        S(-0.360, -0.090, 6, 0.058, 0.060, 0.062, 0.050, "timber", "rust", 4),
        S(-0.225, -0.078, -19, 0.050, 0.055, 0.047, 0.057, "rust", TARP, 9),
        S(0.355, -0.085, -8, 0.056, 0.058, 0.050, 0.062, "rust", "tin", 2),
        S(-0.372, 0.048, -10, 0.050, 0.058, 0.050, 0.060, "tin", "tin", 3),
        S(-0.240, 0.052, 9, 0.058, 0.054, 0.060, 0.049, 3, "rust", 2),
        S(0.352, 0.052, 16, 0.054, 0.056, 0.058, 0.047, "tin", "rust", 10),
        # Behind.
        S(-0.345, 0.185, 15, 0.056, 0.056, 0.092, 0.080, "rust", "rust", 9),
        S(-0.205, 0.180, -8, 0.058, 0.052, 0.048, 0.060, "timber", "tin", 3),
        S(-0.075, 0.150, 13, 0.050, 0.056, 0.060, 0.050, "tin", "rust", 4),
        S(0.045, 0.182, -16, 0.048, 0.050, 0.050, 0.058, "mats", YELLOW, 10),
        S(0.190, 0.188, 6, 0.060, 0.052, 0.046, 0.058, "rust", "tin", 2),
        S(0.340, 0.190, -12, 0.058, 0.058, 0.060, 0.048, "timber", "rust", 3),
        S(-0.355, 0.330, 188, 0.054, 0.058, 0.062, 0.050, "timber", "tin", 0),
        S(-0.225, 0.322, 170, 0.054, 0.060, 0.048, 0.058, "tin", CANVAS, 3),
        S(-0.090, 0.310, 186, 0.060, 0.062, 0.058, 0.046, "rust", "rust", 10),
        S(0.070, 0.325, 167, 0.056, 0.058, 0.060, 0.050, "timber", "tin", 4),
        S(0.215, 0.335, 192, 0.060, 0.054, 0.050, 0.062, 8, "rust", 2),
        S(0.350, 0.335, 174, 0.054, 0.060, 0.057, 0.046, "tin", "tin", 9),
    ]
    if L == 2:  # neighbours have grown together, and every wall is there again
        homes = [
            S(-0.285, -0.348, 3, 0.125, 0.060, 0.060, 0.050, "rust", "rust"),
            S(-0.080, -0.352, 5, 0.068, 0.056, 0.060, 0.050, 10, "rust"),
            S(0.085, -0.348, -7, 0.066, 0.062, 0.056, 0.046, "tin", TARP),
            S(0.285, -0.350, 4, 0.122, 0.060, 0.050, 0.060, "timber", "tin"),
            S(-0.310, -0.212, -4, 0.110, 0.060, 0.050, 0.058, "mats", CANVAS),
            S(-0.110, -0.225, -4, 0.072, 0.060, 0.050, 0.062, "rust", "tin"),
            S(0.120, -0.222, 6, 0.112, 0.056, 0.060, 0.050, 14, "tin"),
            S(0.340, -0.208, 10, 0.080, 0.056, 0.086, 0.074, "timber", "tin"),
            S(-0.300, -0.082, -5, 0.118, 0.060, 0.052, 0.060, "rust", "rust"),
            S(0.358, -0.015, 4, 0.064, 0.116, 0.054, 0.060, "rust", "tin"),
            S(-0.305, 0.050, 2, 0.118, 0.060, 0.052, 0.060, 3, "tin"),
            S(-0.275, 0.186, 6, 0.120, 0.060, 0.090, 0.076, "rust", "rust"),
            S(-0.010, 0.170, -8, 0.090, 0.056, 0.060, 0.050, "mats", YELLOW),
            S(0.265, 0.198, -3, 0.130, 0.056, 0.048, 0.058, "timber", "rust"),
            S(-0.285, 0.328, 180, 0.122, 0.062, 0.060, 0.048, "tin", "tin"),
            S(-0.010, 0.318, 176, 0.136, 0.062, 0.057, 0.047, "rust", "rust"),
            S(0.275, 0.335, 183, 0.128, 0.060, 0.050, 0.060, 8, "tin")]
    for i, s in enumerate(homes):
        shack(p, s, i, homes)
    # The block house.
    base = len(p.verts)
    walls(p, tall, LOW, STOREY, "cement", 1)
    walls(p, tall, STOREY, 2 * STOREY, "infill", 1, shift=1)
    top = 2 * STOREY
    x0, y0, x1, y1 = tall
    if L == 0:
        flat_top(p, tall, top, "infill", "screed", 0.010)
    else:
        covered(p, [(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], "screed")
    if L == 0:
        for z in (STOREY, top):
            for side in "frbl":
                at, a, _ = facing(tall, side)
                skinned(p, [at(-0.002, -0.002, z - 0.004), at(a + 0.002, -0.002, z - 0.004), at(a + 0.002, -0.002, z + 0.003), at(-0.002, -0.002, z + 0.003)], ("concrete", a * 0.8, 0.13, (0.1, 0.35)))
        for x, y in ((x0 + 0.008, y0 + 0.008), (x1 - 0.008, y0 + 0.008), (x1 - 0.008, y1 - 0.008)):  # columns that wait for a third storey
            crate(p, x - 0.004, y - 0.004, x + 0.004, y + 0.004, top, top + 0.028, ("concrete", 0.02, 0.2), "concrete")
    if L < 2:
        picture(p, tall, "f", 0.30, 0.0, 0.052, 0.047, cell("wide", 4, 8))
        picture(p, tall, "f", 0.76, 0.0, 0.029, 0.047, cell("entries", 5, 16))
        awning(p, tall, "f", 0.08, 0.56, 0.060, 0.034, RED, poles=False)
        balcony(p, tall, "l", 0.20, 0.80, STOREY, 0.024, ("screen", 0.09, 0.1))
        picture(p, tall, "l", 0.50, STOREY, 0.028, 0.046, cell("entries", 3, 16))
    cistern(p, x0 + 0.040, y1 - 0.042, top, "black", 0.019, 0.030)
    laundry(p, (x0 + 0.030, y0 + 0.045), (x1 - 0.016, y0 + 0.055), top, 0.034, 2)
    turned = stand(0.185, 0.032, -6)
    p.verts[base:] = [turned(x - 0.185, y - 0.032, z) for x, y, z in p.verts[base:]]
    # The open place: tap, washing, a fire, a tree that nobody has cut yet.
    tap(p, -0.060, -0.020)
    laundry(p, (-0.150, 0.075), (-0.020, 0.055), 0, 0.044, 0)
    shade(p, 0.040, 0.010, 0.046)
    if L == 0:
        trader(p, -0.003, -0.408, 6, 0.026, STRIPES, 3)
        parasol(p, 0.010, -0.330, YELLOW, 0.028)
    if L == 0:
        for x, y, kind in ((-0.292, -0.285, "drum"), (0.285, 0.130, "drum"), (-0.300, 0.115, "blue")):
            cistern(p, x, y, 0, kind, 0.011, 0.030)
    # Power for all: the pole and the lines each house has hung on it.
    x, y, z = -0.012, -0.282, 0.185
    pole(p, x, y, z, True)
    pole(p, -0.160, 0.245, 0.150)
    wire(p, (x, y, z - 0.010), (-0.160, 0.245, 0.142), 0.026, True)
    wire(p, (x + 0.018, y, z - 0.010), (0.118, -0.040, top - 0.006), 0.014)
    for q in ((-0.190, -0.310, 0.060), (-0.230, -0.190, 0.058), (0.090, -0.330, 0.056), (0.200, -0.210, 0.062), (0.060, -0.200, 0.058)):
        wire(p, (x, y, z - 0.012), q)
    for q in ((-0.080, 0.160, 0.058), (-0.220, 0.300, 0.056), (-0.330, 0.200, 0.055)):
        wire(p, (-0.160, 0.245, 0.140), q)
    settle(p, lambda x, y: (x, y))
    patch(p, [(-0.40, -0.425), (0.40, -0.430), (0.430, -0.38), (0.425, 0.38), (0.38, 0.425), (-0.38, 0.420), (-0.430, 0.36), (-0.430, -0.38)], "earth", edge=L == 0, far=True)


def build(variant):
    """Homes of the poor in African towns, 1946 to about 2000: the compound of let rooms with its market, and the shanties at the edge."""
    def one(sheet, level):
        p = Part(sheet, level)
        (compound, shanties)[variant - 1](p)
        return p.done()
    return one
