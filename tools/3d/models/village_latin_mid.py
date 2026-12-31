"""The models village_latin_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.village_latin_poor import agave, banana


# ---------------------------------------------------------------- the block house: pieces

def bare(p, a, b, z0, z1, wall):
    """Windowless wall from a to b, a on the left seen from outside; close up in pieces, as the picture of a bare wall is short."""
    n = max(1, round(math.dist(a, b) / 0.14)) if p.level == 0 else 1
    for k in range(n):
        c, d = along(a, b, k / n), along(a, b, (k + 1) / n)
        upright(p, c, d, z0, z1, sunk(plain(p, wall, math.dist(c, d), z1 - max(z0, 0)), z0, z1))


def glazed(p, a, b, z0, z1, wall, n, start=0):
    """The same with n painted windows."""
    strip, first, _, _ = p.sheet.walls[wall]
    skin = strip, n / 16, (first + start) / 16
    if p.level == 1 and z0 < 0:  # the yard is lifted by finish(), the foot is not: end the picture at the yard, or its painted foot is lost
        skin = (*skin, (0.0, 1 + (kit.GROUND_LIFT - z0) / z1))
    upright(p, a, b, z0, z1, skin if len(skin) == 4 else sunk(skin, z0, z1))


def painted_foot(p, box, side, wall):
    """Level 1 of a shared house() hides its painted foot in the yard; this lays it on again."""
    if p.level != 1:
        return
    strip, first, _, _ = p.sheet.walls[wall]
    at, a, _ = facing(box, side)
    skinned(p, [at(0, -0.0012, -0.03), at(a, -0.0012, -0.03), at(a, -0.0012, 0.0125), at(0, -0.0012, 0.0125)], (strip, a * 0.67, first / 16, (0.81, 0.99)))


def yard_wall(p, points, wall, high, gates=()):
    """court(), one length at a time, each run on into the next so that no corner stands open."""
    for i, (a, b) in enumerate(zip(points, points[1:])):
        long, more = math.dist(a, b), 0.0034 if p.level < 2 else 0.0  # not quite the half width, or two faces lie in one plane
        c, d = along(a, b, -more / long if i else 0), along(a, b, 1 + (more / long if i < len(points) - 2 else 0))
        court(p, [c, d], wall, high + 0.0006 * (i % 2), [(0, *g[1:]) for g in gates if g[0] == i])


def inset(ring, d):
    """Outline moved inwards by d."""
    out, n = [], len(ring)
    for i in range(n):
        (a, b), (c, e) = beside(ring[i - 1], ring[i], -d), beside(ring[i], ring[(i + 1) % n], -d)
        u, v = (b[0] - a[0], b[1] - a[1]), (e[0] - c[0], e[1] - c[1])
        f = ((c[0] - a[0]) * v[1] - (c[1] - a[1]) * v[0]) / (u[0] * v[1] - u[1] * v[0])
        out.append((a[0] + u[0] * f, a[1] + u[1] * f))
    return out


def level_roof(p, ring, z, cover, cuts):
    """Flat roof of any convex outline, in bands along x so that its picture is not drawn out."""
    strip, lo, _ = p.sheet.covers[cover]
    for i, (low, high) in enumerate(zip(cuts, cuts[1:])):
        shape = []
        for a, b in zip(ring, ring[1:] + ring[:1]):
            marks = [0.0, 1.0] + [(y - a[1]) / (b[1] - a[1]) for y in (low, high) if abs(b[1] - a[1]) > 1e-9]
            for f in sorted(m for m in marks if 0 <= m <= 1):
                q = along(a, b, f)
                if low - 1e-7 <= q[1] <= high + 1e-7 and all(math.dist(q, o) > 1e-6 for o in shape):
                    shape.append(q)
        scale = p.sheet.strips[strip][1] / p.sheet.size / (high - low)
        p.face([(*q, z) for q in shape], [p.sheet.uv(strip, lo + 0.03 + i * 0.1 + (q[0] - ring[0][0] + 0.2) * scale, 0.03 + 0.94 * (high - q[1]) / (high - low)) for q in shape])


RUST = "wood"  # iron that has stood in the rain for years


def bars(p, x, y, z, high=0.042):
    """Stump of a column with its reinforcement left long for the next storey."""
    if p.level == 2:
        return
    if p.level:
        return rod(p, (x, y, z), (x, y, z + high), 0.0055, RUST)
    crate(p, x - 0.006, y - 0.006, x + 0.006, y + 0.006, z, z + high * 0.25, ("concrete", 0.02, 0.2), ("concrete", 0.02, 0.2))
    for k, (u, v) in enumerate(((-1, -1), (1, -1), (0, 1))):
        rod(p, (x + u * 0.0035, y + v * 0.0035, z + high * 0.2), (x + u * 0.0055, y + v * 0.0045, z + high * (0.88 + 0.12 * k)), 0.0022, RUST)


def unfinished(p, points, z, heights):
    """Brickwork of the next storey, given up in steps. heights: one list for every length between the points, which run so
    that the outside is on their right."""
    if p.level == 2:
        return
    L, wide = p.level, 0.008 if p.level == 0 else 0.0008
    for i, (a, b, steps) in enumerate(zip(points, points[1:], heights)):
        steps = steps if L == 0 else steps[::2]
        n = len(steps)
        for k, high in enumerate(steps):
            c, d = along(a, b, k / n), along(a, b, (k + 1) / n)
            e, f = beside(d, c, wide)
            skin = plain(p, "newbrick", math.dist(c, d), max(high, 0.031))
            upright(p, c, d, z, z + high, skin)
            upright(p, e, f, z, z + high, skin)
            if L == 0:
                skinned(p, [(*c, z + high), (*d, z + high), (*e, z + high), (*f, z + high)], ("brick", 0.02, 0.55, (0.5, 0.6)))
                # Ends only where the next step is lower; at a corner the other length stands in front.
                after = steps[k + 1] if k < n - 1 else high if i < len(heights) - 1 else 0
                before = steps[k - 1] if k else high if i else 0
                if after < high:
                    upright(p, d, e, z + after, z + high, skin)
                if before < high:
                    upright(p, f, c, z + before, z + high, skin)


def spiral(p, x, y, high, r=0.024, face=180.0):
    """Iron spiral stair; its last step looks to the compass angle face."""
    if p.level == 2:
        return
    n, sweep = ((9, 44), (5, 78))[p.level]
    rod(p, (x, y, -0.03), (x, y, high + 0.022), 0.007, "steel")

    def rim(a, z, q=r):
        return x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)), z

    for k in range(n):
        z, a = high * (k + 1) / n, face - (n - 1 - k) * sweep - sweep / 2
        b, d = a + sweep, 0.003
        o = [(x, y, z), rim(a, z), rim(b, z)]
        uv = [p.sheet.uv("steel", 0.05 * k + u, t) for u, t in ((0, 0.2), (0.02, 0.8), (0.04, 0.2))]
        p.face(o, uv)
        p.face([(q[0], q[1], q[2] - d) for q in o[::-1]], uv[::-1])
        if p.level == 0:
            skinned(p, [rim(a, z - d), rim(b, z - d), rim(b, z), rim(a, z)], ("steel", 0.02, 0.1))
            u, v = rim(a, z + 0.016), rim(b, z + 0.016 + high / n)
            for c, e in ((u, v), (v, u)):  # hand rail
                skinned(p, [c, e, (e[0], e[1], e[2] + 0.004), (c[0], c[1], c[2] + 0.004)], ("steel", 0.02, 0.4))
            if k % 4 == 0:
                rod(p, rim(a, z), rim(a, z + 0.018), 0.003, "steel")


def upper_room(p, box, z, front, rear):
    """Brick room on the roof under tin sheets that fall to the back."""
    x0, y0, x1, y1 = box
    glazed(p, (x0, y0), (x1, y0), z, z + front, "newbrick", 1, 2)
    bare(p, (x1, y1), (x0, y1), z, z + rear, "newbrick")
    strip, repeat, s, (t0, t1) = plain(p, "newbrick", y1 - y0, front)
    t = t1 + (t0 - t1) * rear / front
    for x, way in ((x1, 1), (x0, -1)):
        o = [(x, y0, z), (x, y1, z), (x, y1, z + rear), (x, y0, z + front)]
        p.face(o[::way], [p.sheet.uv(strip, *q) for q in ((s, t1), (s + repeat, t1), (s + repeat, t), (s, t0))][::way])
    lip = 0.012 if p.level < 2 else 0
    fall = (front - rear) / (y1 - y0)
    o = [(x1 + lip * 0.6, y1 + lip, z + rear - fall * lip), (x0 - lip * 0.6, y1 + lip, z + rear - fall * lip), (x0 - lip * 0.6, y0 - lip, z + front + fall * lip), (x1 + lip * 0.6, y0 - lip, z + front + fall * lip)]
    covered(p, o, "tin")
    if p.level == 0:
        skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (o[1], o[0], o[3], o[2])], ("wood", 0.1, 0.2))
        m = (x0 + x1) / 2
        covered(p, [(x, y, z + front - (y - y0) * fall + 0.0014) for x, y in ((x1, y1 - 0.01), (m + 0.01, y1 - 0.01), (m + 0.01, y0 + 0.02), (x1, y0 + 0.02))], "rust")
        for x, y in ((x0 + 0.016, y0 + 0.012), (x0 + 0.060, y1 - 0.030), (x1 - 0.014, y0 + 0.050)):  # stones against the wind
            h = z + front - (y - y0) * fall
            crate(p, x - 0.006, y - 0.005, x + 0.006, y + 0.005, h - 0.003, h + 0.006, ("stone", 0.01, 0.02, (0.7, 0.9)), ("stone", 0.01, 0.02, (0.7, 0.9)))


def lines(p, a, b, z, seed):
    """laundry() whose cloths do not hang on nothing at level 1."""
    laundry(p, a, b, z, 0.038, seed)
    if p.level == 1:
        for q in (a, b):
            rod(p, (*q, z - 0.03 * (z <= 0)), (*q, z + 0.040), 0.005, "wood")


def lamp_post(p, x, y, to, high=0.185):
    """Pole of the village electricity with a lamp, its wire drawn to the house."""
    if p.level == 2:
        return
    rod(p, (x, y, -0.03), (x, y, high), 0.009, "wood")
    if p.level:
        return
    rod(p, (x - 0.020, y, high - 0.012), (x + 0.020, y, high - 0.012), 0.005, "wood")
    rod(p, (x, y, high - 0.035), (x - 0.026, y - 0.012, high - 0.028), 0.004, "steel")
    crate(p, x - 0.032, y - 0.018, x - 0.020, y - 0.008, high - 0.034, high - 0.028, "steel", "steel", under=("panes", 0.02, 11.4 / 16, (0.4, 0.5)))
    rod(p, (x - 0.017, y, high - 0.009), to, 0.0018, "steel")


# ---------------------------------------------------------------- the block house

def block_house(p):
    """House of cement blocks at a street corner, painted to the street only: a shop behind the cut-off corner, on the roof one
    room of bare brick, the walls of the next begun, iron waiting for the rest."""
    L = p.level
    x0, y0, x1, y1, c = -0.150, -0.165, 0.100, 0.150, 0.052
    high, rim, z0 = 0.068, 0.013, -0.03 if L else 0.0
    ring = [(x0 + c, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + c)]
    front, right, back, left, corner = zip(ring, ring[1:] + ring[:1])
    patch(p, [(-0.215, -0.235), (0.17, -0.225), (0.265, -0.15), (0.275, 0.12), (0.17, 0.19), (-0.16, 0.20), (-0.265, 0.13), (-0.275, -0.15)], "earth", turn=True)
    top = high
    if L == 2:
        high += rim
    if L == 0:
        for a, b in (front, right, back, left, corner):
            upright(p, a, b, DEEP, 0.0, "concrete")
    glazed(p, *front, z0, high, "turquoise", 2)
    glazed(p, *left, z0, high, "turquoise", 3)
    bare(p, *corner, z0, high, "pink")
    bare(p, *right, z0, high, "newbrick")
    bare(p, *back, z0, high, "grey")
    if L == 2:
        level_roof(p, ring, high, "terrace", (y0, y1))
    else:
        inner = inset(ring, 0.008 if L == 0 else 0.001)
        faces = "pink", "newbrick", "grey", "pink", "pink"
        for i, wall in enumerate(faces):
            j = (i + 1) % 5
            a, b, d, e = ring[i], ring[j], inner[i], inner[j]
            bare(p, a, b, top, top + rim, wall)
            upright(p, e, d, top, top + rim, plain(p, "grey", math.dist(d, e), rim))
            if L == 0:
                skinned(p, [(*a, top + rim), (*b, top + rim), (*e, top + rim), (*d, top + rim)], ("concrete", 0.1, 0.1 * i, (0, 0.3)))
        level_roof(p, inner, top, "terrace", (inner[0][1], -0.075, 0.03, y1) if L == 0 else (inner[0][1], 0.0, y1))
    # Shop: open at the corner, shutters on both sides of it.
    flat = (x0, y0, x1, y1)
    if L < 2:
        a, b = along(*corner, 0.10), along(*corner, 0.90)
        upright(p, *beside(a, b, 0.004), 0.0, 0.052, cell("wide", 4, 8))
        slab(p, [(*q, z) for q, z in zip((*beside(*corner, 0.036), *corner[::-1]), (0.057, 0.057, 0.066, 0.066))], cell("cloth", 9, 16))
    else:
        upright(p, *beside(along(*corner, 0.10), along(*corner, 0.90), 0.002), -0.03, 0.060, cell("wide", 4, 8))
    picture(p, flat, "l", 1 - (c + 0.040) / (y1 - y0), 0.0, 0.066, 0.050, cell("wide", 5, 8))
    if L == 0:
        u, v = beside(along(*corner, 0.12), along(*corner, 0.88), 0.003)  # sign board without words
        upright(p, u, v, top + 0.001, top + rim + 0.010, cell("cloth", 5, 16))
        upright(p, *beside(v, u, 0.002), top + 0.001, top + rim + 0.010, "wood")
    door(p, flat, "f", (c + 0.099) / (x1 - x0), 5, hood="rust")
    door(p, flat, "r", 0.72, 4)
    window(p, flat, "r", 0.30, 0.018, 7)
    window(p, flat, "b", 0.60, 0.026, 14, 0.026, 0.018)
    # Pavement, higher than the street.
    if L < 2:
        low = DEEP if L == 0 else -0.03
        o = [beside(*left, 0.022)[0], beside(*left, 0.022)[1], beside(*front, 0.022)[0], beside(*front, 0.022)[1]]
        i_ = [left[0], left[1], front[0], front[1]]
        for k in range(3):
            upright(p, o[k], o[k + 1], low, 0.006, ("concrete", 0.2, 0.1 * k, (0.2, 0.9)))
            skinned(p, [(*o[k], 0.006), (*o[k + 1], 0.006), (*i_[k + 1], 0.006), (*i_[k], 0.006)], ("concrete", 0.2, 0.3 * k, (0.2, 0.9)))
    # Roof: the finished room, the walls that were begun, the tank on a pier of its own.
    room = (x0 + 0.009, 0.030, -0.018, y1 - 0.009)
    upper_room(p, room, top, 0.062, 0.048)
    picture(p, room, "f", 0.80, top, 0.030, 0.047, cell("entries", 3, 16))
    picture(p, room, "l", 0.45, top + 0.018, 0.030, 0.026, cell("panes", 0, 16))
    unfinished(p, [(x1 - 0.0005, 0.020), (x1 - 0.0005, y1 - 0.0005), (-0.014, y1 - 0.0005)], top + (0 if L else rim), ([0.008, 0.016, 0.028, 0.040], [0.040, 0.040, 0.024]))
    pier = (0.040, 0.080, 0.082, 0.122)
    crate(p, *pier, top, top + 0.062, plain(p, "newbrick", 0.042, 0.062), "concrete")
    tank(p, 0.061, 0.101, top + 0.062, "concrete", 0.021, 0.034)
    if L == 0:
        rod(p, (0.082, 0.080, top + 0.070), (0.086, 0.076, top), 0.0035, "silo")
    for x, y in ((x0 + c + 0.006, y0 + 0.007), (0.010, y0 + 0.007), (x1 - 0.007, y0 + 0.007), (x1 - 0.007, -0.070), (x0 + 0.007, y0 + c + 0.006), (x0 + 0.007, -0.040))[:6 if L == 0 else 5]:
        bars(p, x, y, top + rim * 0.9)
    lines(p, (-0.120, -0.045), (0.078, -0.055), top, 2)
    aerial(p, -0.128, 0.120, top + 0.048, 0.062)
    spiral(p, x1 + 0.028, -0.020, top + 0.010)
    # Yard beside the house.
    yard_wall(p, [(x1, -0.150), (0.225, -0.145), (0.240, 0.115), (x1, 0.145)], "newbrick", 0.038, ((0, 0.52, 0.066, cell("wide", 6, 8)),))
    for x, y, tall, size in ((0.205, 0.080, 0.076, 0.060),):
        banana(p, x, y, tall, size)
    pile(p, 0.180, -0.115, 0.215, -0.085, 0.022, 1) if L == 0 else None
    if L == 0:
        tank(p, 0.118, 0.060, 0.0, "drum", 0.010, 0.026)
        for k in range(3):  # crates of bottles beside the shop door
            crate(p, -0.090 + k * 0.004, y0 - 0.017, -0.070 + k * 0.004, y0 - 0.004, 0.006 + k * 0.008, 0.0135 + k * 0.008, cell("cloth", (2, 5, 3)[k], 16), dark(p))
        crate(p, x0 - 0.016, -0.020, x0 - 0.005, 0.040, 0.012, 0.017, "wood", "wood")
        for y in (-0.014, 0.034):
            crate(p, x0 - 0.014, y - 0.002, x0 - 0.007, y + 0.002, 0.006, 0.012, "wood")
    lamp_post(p, 0.128, -0.198, (x1 - 0.007, y0 + 0.007, top + 0.044))
    pickup(p, -0.222, 0.050, 3, 2)


# ---------------------------------------------------------------- the long house: pieces

def washbasin(p, x, y, turn=0.0):
    """Concrete washing place: a cistern with a ribbed board on each side of it, the tap above."""
    if p.level == 2:
        return
    at, body, low = stand(x, y, turn), ("concrete", 0.12, 0.1, (0.1, 0.9)), -0.03
    water = ("vehicles", 0.02, 5.3 / 16, (0.3, 0.7))
    if p.level:
        crate(p, -0.036, -0.014, 0.036, 0.014, low, 0.025, body, body, "b", at=at)
        return skinned(p, [at(-0.013, -0.011, 0.0256), at(0.013, -0.011, 0.0256), at(0.013, 0.010, 0.0256), at(-0.013, 0.010, 0.0256)], water)
    crate(p, -0.015, -0.014, 0.015, 0.014, low, 0.026, body, body, at=at)
    skinned(p, [at(-0.012, -0.011, 0.0266), at(0.012, -0.011, 0.0266), at(0.012, 0.011, 0.0266), at(-0.012, 0.011, 0.0266)], water)
    for s in (-1, 1):
        a, b = sorted((s * 0.015, s * 0.037))
        crate(p, a, -0.012, b, 0.012, low, 0.018, body, body, "l" if s > 0 else "r", at=at)
        slab(p, [at(a, -0.012, 0.0195), at(b, -0.012, 0.0195), at(b, 0.012, 0.025), at(a, 0.012, 0.025)], ("roof", 0.03, 0.1))
    rod(p, at(0.0, 0.016, -0.01), at(0.0, 0.016, 0.040), 0.004, "steel")
    rod(p, at(0.0, 0.016, 0.039), at(0.0, 0.004, 0.038), 0.004, "steel")


def tiled_wall(p, points, wall, high):
    """Yard wall under a coping of tiles."""
    yard_wall(p, points, wall, high)
    if p.level == 2:
        return
    for a, b in zip(points, points[1:]):
        for c, d in ((a, b), (b, a)):
            (u, v), top = beside(c, d, 0.010), high + 0.009
            covered(p, [(*u, high - 0.001), (*v, high - 0.001), (*d, top), (*c, top)], "tile", (0.6, 1.0))
        if p.level == 0:
            for c, d in ((a, b), (b, a)):
                u, v = beside(c, d, 0.010)
                skinned(p, [(*v, high - 0.0015), (*u, high - 0.0015), (*c, high - 0.0010), (*d, high - 0.0010)], ("wood", 0.1, 0.2))


def bougainvillea(p, x, y, z, long=0.050, size=0.020):
    """Climber sprawling along the top of a wall that runs along y, half of it in flower."""
    if p.level == 2:
        return
    heaps = ((0.0, 0.0, 1.0, "leaves"), (-0.42, 0.010, 0.88, "cloth"), (0.46, 0.006, 0.76, "cloth"))[:3 if p.level == 0 else 2]
    for k, (v, w, f, strip) in enumerate(heaps):
        base, r, y_, z_ = len(p.verts), size * f, y + v * long, z + w
        skin = ("cloth", 0.9 / 16, 6.05 / 16) if strip == "cloth" else (strip, 0.12, 0.1 + y)
        profile = [(r * 0.55, z_ - r * 1.5), (r, z_ - r * 0.2), (r * 0.7, z_ + r * 0.6), (0, z_ + r * 0.85)] if p.level == 0 and not k else [(r * 0.7, z_ - r), (r, z_), (0, z_ + r * 0.9)] if p.level == 0 else [(r * 1.1, z_ - r * 0.7), (0, z_ + r * 1.05)]
        lathe(p, x, y_, profile, 6 if p.level == 0 else 5, *skin, turn=y * 50 + k)
        stretch = long / size * (1 if not k else 0.8)
        p.verts[base:] = [(x + (a - x), y_ + (b - y_) * stretch, c + 0.12 * r * math.sin(b * 700 + a * 300)) for a, b, c in p.verts[base:]]


def pot(p, x, y, z=0.010, k=0):
    if p.level:
        return
    lathe(p, x, y, [(0.005, z), (0.007, z + 0.011)], 5, "tile", 0.03, 0.1)
    if k % 2:
        lathe(p, x, y, [(0.007, z + 0.010), (0.010, z + 0.019), (0, z + 0.028)], 5, "garden", 0.05, 5.1 / 8, turn=k)
    else:
        lathe(p, x, y, [(0.006, z + 0.010), (0.011, z + 0.024), (0, z + 0.034)], 5, "leaves", 0.05, 0.1 * k, turn=k)


# ---------------------------------------------------------------- the long house

def long_house(p):
    """Low house along the street, older than the war: tile roofs in two heights, a gate under a roof of its own; behind it
    a walk on posts, the kitchen and the patio."""
    L = p.level
    main, end, kitchen = (-0.150, -0.150, 0.085, -0.050), (0.085, -0.146, 0.245, -0.054), (0.158, -0.054, 0.240, 0.085)
    patch(p, [(-0.24, -0.215), (0.22, -0.220), (0.29, -0.16), (0.29, 0.13), (0.20, 0.235), (-0.20, 0.240), (-0.30, 0.19), (-0.305, -0.15)], "earth")
    house(p, main, "orange", "tile", rise=0.38, high=0.068, blank="r")
    house(p, end, "white", "oldtile", rise=0.36, high=0.060)
    house(p, kitchen, "white", "tile", turn=True, rise=0.34, high=0.052, blank="f", chimney=0.72)
    for box, side, wall in ((main, "f", "orange"), (main, "l", "orange"), (end, "f", "white"), (end, "r", "white"), (kitchen, "r", "white")):
        painted_foot(p, box, side, wall)
    walk = (-0.150, -0.050, 0.085, -0.004)
    veranda(p, walk, "b", 0.044, 0.059, "tile", posts=6)
    door(p, main, "f", joint(p, main, "f", "orange", 2), 11, wide=0.036, high=0.052)
    door(p, end, "f", joint(p, end, "f", "white", 1), 3)
    for f, k in ((0.34, 1), (0.67, 1)):
        door(p, main, "b", f, k, wide=0.026)
    door(p, kitchen, "l", 0.28, 2)
    # Street wall and gate, its wings under a little roof.
    x, y = -0.275, -0.142
    gate = (-0.246, y - 0.011, -0.172, y + 0.011)
    tiled_wall(p, [(x, 0.200), (x, y), (main[0], y)], "orange", 0.046)
    if L < 2:
        crate(p, *gate, -0.05 if L == 0 else -0.03, 0.064, plain(p, "orange", 0.07, 0.064), b=cell("wide", 7, 8))
        picture(p, gate, "f", 0.5, 0.0, 0.064, 0.056, cell("wide", 7, 8))
        gable_roof(p, gate, 0.064, 0.078, "tile", "orange", lip=0.008)
    yard_wall(p, [(0.236, 0.085), (0.225, 0.205), (x, 0.200)], "adobe", 0.036)
    # Patio.
    if L < 2:
        covered(p, [(0.060, -0.002, 0.003), (0.157, -0.002, 0.003), (0.157, 0.084, 0.003), (0.060, 0.084, 0.003)], "terrace")
        covered(p, [(x + 0.004, -0.046, 0.003), (-0.150, -0.046, 0.003), (-0.150, 0.014, 0.003), (x + 0.004, 0.014, 0.003)], "terrace")
    washbasin(p, 0.140, 0.052, -90)
    tree(p, -0.030, 0.105, 0.062, 2)
    bougainvillea(p, x, -0.050, 0.050)
    beds(p, (0.050, 0.125, 0.200, 0.185), (0, 5, 7), turn=True)
    banana(p, -0.235, 0.160, 0.066, 0.056)
    if L == 0:
        laundry(p, (-0.130, 0.060), (-0.150, 0.175), seed=1)
        for k, u in enumerate((-0.140, -0.095, -0.050, 0.020, 0.072)):
            pot(p, u, -0.010, k=k)
        lathe(p, -0.030, 0.105, [(0.024, -0.01), (0.022, 0.008)], 7, "stone", 0.1, 0.1, cap="earth")
        crate(p, -0.030, -0.049, 0.010, -0.039, 0.010, 0.022, "wood", "wood", "b")
        woodpile(p, (0.166, 0.090, 0.215, 0.106), 0.024)
        agave(p, -0.205, 0.100)
        for a, b, w in ((-0.150, 0.085, 0.020), (0.085, 0.245, 0.024)):  # raised step along the street
            crate(p, a, -0.150 - w + 0.004, b, -0.146, DEEP, 0.005, "concrete", ("concrete", 0.2, 0.1, (0.3, 0.9)), "b")
    car(p, 0.140, -0.198, 92, 9)


def build(variant):
    """Homes of people with steady work, from Mexico to the Plata, 1946 to about 1990: the self-built block house and the old street house."""
    def one(sheet, level):
        p = Part(sheet, level)
        (block_house, long_house)[variant - 1](p)
        return p.done()
    return one
