"""The models town_africa_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.village_africa_rich import painted

TRIM = ("concrete", 0.10, 0.1, (0.05, 0.4))
GLASS = cell("wide", 3, 8)
SHADE = ("coats", 0.02, 5.3 / 16, (0.80, 1.0))  # the open ground floor far away
TEAL = ("coats", 0.030, 14.25 / 16, (0.1, 0.9))
DUST = ("flat", 0.03, 0.62)  # a flat roof that the harmattan has powdered; a longer piece of the strip would look like planks


# ---------------------------------------------------------------- pieces

def corners(box):
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flat(p, box, z, skin):
    skinned(p, [(*q, z) for q in corners(box)], skin)


def plate(p, box, z0, z1, top=TRIM, skip=""):
    """Thin concrete slab, seen from below as well when one stands close."""
    crate(p, *box, z0, z1, TRIM, top, skip=skip, under="concrete" if p.level == 0 else None)


def post(p, x, y, z0, z1, r=0.007):
    """Round column."""
    if p.level < 2:
        lathe(p, x, y, [(r, z0), (r, z1)], 5 if p.level == 0 else 3, "concrete", 0.04, 0.2, turn=0.4)


def storeys(p, a, b, zs, name, n, shift=1):
    """Wall from a to b with n painted windows on every storey between the heights zs, each row begun at another window."""
    strip, first, count, _ = p.sheet.walls[name]
    for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
        done = 0
        while done < n:
            m = min(count, n - done)
            start = first + (shift * k) % (count - m + 1)
            upright(p, along(a, b, done / n), along(a, b, (done + m) / n), z0, z1, sunk((strip, m / 16, start / 16), z0, z1))
            done += m


def bare(p, a, b, zs, name):
    for z0, z1 in zip(zs, zs[1:]):
        upright(p, a, b, z0, z1, sunk(plain(p, name, math.dist(a, b), z1 - z0), z0, z1))


def roof_edge(p, box, z, high, skin, cover="screed", t=0.007):
    """Flat roof behind a parapet in one colour."""
    if p.level == 2:
        return flat(p, box, z + high, (p.sheet.covers[cover][0], 0.2, 0.1))
    inner = (box[0] + t, box[1] + t, box[2] - t, box[3] - t)
    o, i_ = corners(box), corners(inner)
    for k in range(4):
        j = (k + 1) % 4
        upright(p, o[k], o[j], z, z + high, skin)
        upright(p, i_[j], i_[k], z, z + high, skin)
        skinned(p, [(*o[k], z + high), (*o[j], z + high), (*i_[j], z + high), (*i_[k], z + high)], TRIM)
    flat(p, inner, z, (p.sheet.covers[cover][0], 0.2, 0.1))


def planter(p, box, z, high=0.012, green=0.022):
    """Concrete trough with a clipped plant in it."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    if p.level == 0:
        crate(p, *box, z, z + high, TRIM)
    crate(p, x0 + 0.002, y0 + 0.002, x1 - 0.002, y1 - 0.002, z + high * (p.level == 0), z + high + green, ("leaves", 0.10, x0 % 1), ("leaves", 0.10, y0 % 1, (0, 0.5)))


def parasol(p, x, y, z, k):
    if p.level == 2:
        return
    n = 7 if p.level == 0 else 5
    lathe(p, x, y, [(0.028, z + 0.032), (0, z + 0.046)], n, "cloth", 0.05, (k + 0.1) / 16)
    if p.level == 0:
        lathe(p, x, y, [(0, z + 0.0455), (0.028, z + 0.0315)], n, "cloth", 0.05, 0.1 / 16)
        rod(p, (x, y, z), (x, y, z + 0.040), 0.004, "wood")


def pierced(p, a, b, z, high=0.020):
    """Breast wall of pierced blocks along a balcony, seen from both sides; close up it has a coping."""
    if p.level == 2:
        return
    c, d, e, f = *beside(a, b, 0.0025), *beside(b, a, 0.0025)
    for u, v in ((c, d), (e, f)):
        upright(p, u, v, z, z + high, ("screen", math.dist(a, b), 0.0))
    if p.level == 0:
        skinned(p, [(*q, z + high) for q in (c, d, e, f)], TRIM)


# ---------------------------------------------------------------- 01: the block behind its sun-break

def tower(p):
    """Six storeys of flats on columns over an open ground floor. The whole front is a deep grid of concrete against the sun,
    galleries lead to the doors behind; the stair stands apart in pierced blocks; a roof like open wings shades the terrace."""
    L = p.level
    x0, x1, y0, y1 = -0.375, 0.165, 0.000, 0.170
    foot, step, n, bays_ = 0.070, 0.057, 6, 8
    top = foot + step * n
    deep = 0.036  # of the grid
    zs = [foot + step * k for k in range(n + 1)]
    patch(p, [(-0.43, -0.43), (0.43, -0.43), (0.43, 0.43), (-0.43, 0.43)], "earth", far=True)
    court_ = [(-0.405, -0.265), (0.405, -0.265), (0.405, 0.215), (-0.405, 0.215)]
    patch(p, court_, "concrete", 0.003, edge=False, far=True)
    # Rooms behind the grid.
    storeys(p, (x0, y0), (x1, y0), zs, "tilepink", bays_, 0)
    if L == 0:
        for k in range(n):  # glazed doors in some of the cells, a blind or a coloured panel in others
            for i in range(bays_):
                w = (x1 - x0) / bays_
                a, b = x0 + w * i + 0.006, x0 + w * (i + 1) - 0.004
                kind = (i * 5 + k * 3) % 7
                if kind in (0, 3):
                    upright(p, (a, y0 - 0.002), (b, y0 - 0.002), zs[k] + 0.003, zs[k + 1] - 0.010, cell("entries", 8, 16))
    # The grid: slabs right through, fins from the bottom to the top.
    front = y0 - deep
    if L < 2:
        for k in range(n + 1):
            z = zs[k]
            crate(p, x0, front, x1, y0, z - 0.004, z + 0.004, TRIM, TRIM, skip="rbl")
        for i in range(bays_ + 1):
            x = x0 + (x1 - x0) * i / bays_
            if L == 0 or i % 2 == 0 or i in (0, bays_):
                crate(p, x - 0.0035, front - 0.004, x + 0.0035, y0, foot - 0.004, top + 0.004, TRIM, skip="b")
        for k in range(n):  # breast walls, teal or pierced
            for i in range(bays_ if L == 0 else bays_ // 2):
                w = (x1 - x0) / (bays_ if L == 0 else bays_ // 2)
                a, b = (x0 + w * i, front + 0.004), (x0 + w * (i + 1), front + 0.004)
                kind = (i * 2 + k * 3) % 5
                if kind in (0, 3):
                    upright(p, a, b, zs[k] + 0.004, zs[k] + 0.026, TEAL)
                elif L == 0:
                    upright(p, a, b, zs[k] + 0.004, zs[k] + 0.026, ("screen", w * 0.6, i * 0.1))
    else:
        for k in range(n + 1):
            upright(p, (x0, y0 - 0.0015), (x1, y0 - 0.0015), zs[k] - 0.006, zs[k] + 0.010, TEAL if k % 2 else TRIM)
        for i in range(0, bays_ + 1, 2):
            x = x0 + (x1 - x0) * i / bays_
            upright(p, (x - 0.007, y0 - 0.003), (x + 0.007, y0 - 0.003), foot, top, TRIM)
    # End walls in ochre, that at the left with a file of small windows.
    rim = top + 0.020
    ends = zs[:-1] + [rim] if L == 0 else [foot, zs[3], rim] if L == 1 else [foot, rim]
    main = (x0, y0, x1, y1)
    if L == 2:  # parapet of the two long sides; closer up roof_edge() has it
        upright(p, (x0, y0), (x1, y0), top, rim, TRIM)
        upright(p, (x1, y1), (x0, y1), top, rim, TRIM)
    bare(p, (x1, y0), (x1, y1), ends, "ochre")
    bare(p, (x0, y1), (x0, y0), ends, "ochre")
    for k in range(n) if L == 0 else (1, 3, 5) if L == 1 else ():
        for f in (0.32, 0.68) if L == 0 else (0.5,):
            picture(p, main, "l", f, zs[k] + 0.018, 0.026, 0.026, cell("panes", 14 if f > 0.5 else 6, 16), 0.002)
    # Galleries behind, with a door and a window for every flat.
    storeys(p, (x1, y1), (x0, y1), zs, "limewash", bays_, 1)
    if L < 2:
        g = y1 + 0.026
        for k in range(n):
            z = zs[k]
            crate(p, x0, y1, x1, g, z - 0.004, z + 0.003, TRIM, TRIM, skip="fl" if L == 0 else "flr")
            rail = ("rail", 0.48, 0.02 * k)
            upright(p, (x1, g - 0.001), (x0, g - 0.001), z + 0.003, z + 0.023, rail)
            if L == 0:
                upright(p, (x0, g - 0.0025), (x1, g - 0.0025), z + 0.003, z + 0.023, rail)
                for i in (1, 3, 5, 7):
                    picture(p, main, "b", (i + (0.02 if k % 2 else -0.02)) / bays_, z + 0.003, 0.020, 0.040, cell("entries", (0, 3, 1, 3)[i // 2], 16), 0.002)
        plate(p, (x0, y1 - 0.001, x1, g + 0.004), top - 0.002, top + 0.005, skip="" if L == 0 else "fl")
        for x in (x0 + 0.004, x1 - 0.004):
            crate(p, x - 0.003, g - 0.004, x + 0.003, g + 0.002, -0.03, top, TRIM, skip="f" if L == 0 else "fl" if x > 0 else "fr")
    # Open ground floor.
    skinned(p, [(*q, foot - 0.004 * (L < 2)) for q in corners((x0, front if L < 2 else y0, x1, y1))[::-1]], "concrete")
    if L < 2:
        for x in (x0 + 0.020 + (x1 - x0 - 0.040) * k / (4 if L == 0 else 2) for k in range(5 if L == 0 else 3)):
            post(p, x, front + 0.016, -0.03, foot - 0.003, 0.009)
            if L == 0:
                post(p, x, y1 - 0.016, -0.03, foot - 0.003, 0.009)
    hall = (-0.150, 0.045, 0.120, y1 - 0.002)
    crate(p, *hall, -0.03, foot - 0.003, plain(p, "ochre", 0.12, foot), skip="bf" if L < 2 else "b")
    if L < 2:
        upright(p, (hall[2], hall[3]), (hall[0], hall[3]), -0.03, foot - 0.003, plain(p, "ochre", 0.2, foot))
        for k in range(2):
            a, b = (along((hall[0], hall[1]), (hall[2], hall[1]), f) for f in (k / 2, (k + 1) / 2))
            upright(p, a, b, -0.03, foot - 0.003, sunk(GLASS, -0.03, foot))
    # Roof terrace under two raised wings of concrete.
    roof_edge(p, (x0, front if L < 2 else y0, x1, y1), top, rim - top, TRIM)
    room = (-0.330, 0.045, -0.130, 0.135)
    crate(p, *room, top, top + 0.050, GLASS, b=plain(p, "ochre", 0.2, 0.05), l=plain(p, "ochre", 0.1, 0.05))
    u0, u1, va, vm, vb = -0.392, -0.035, -0.050, 0.090, 0.200
    low, high_a, high_b, thick = top + 0.052, top + 0.098, top + 0.084, 0.006
    for (a, za), (b, zb) in (((va, high_a), (vm, low)), ((vm, low), (vb, high_b))):
        skinned(p, [(u0, a, za), (u1, a, za), (u1, b, zb), (u0, b, zb)], ("flat", 0.24, 0.1))
        skinned(p, [(u1, a, za - thick), (u0, a, za - thick), (u0, b, zb - thick), (u1, b, zb - thick)], TRIM)
        if L < 2:
            for x, way in ((u1, 1), (u0, -1)):
                o = [(x, a, za - thick), (x, b, zb - thick), (x, b, zb), (x, a, za)]
                skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], TRIM)
    if L < 2:
        upright(p, (u0, va), (u1, va), high_a - thick, high_a, TRIM)
        upright(p, (u1, vb), (u0, vb), high_b - thick, high_b, TRIM)
        for x in (u0 + 0.030, (u0 + u1) / 2, u1 - 0.020) if L == 0 else (u1 - 0.020,):
            rod(p, (x, -0.022, top), (x, -0.022, high_a - 0.014), 0.006, "steel")
            if L == 0:
                rod(p, (x, 0.150, top), (x, 0.150, high_b - 0.030), 0.006, "steel")
    planter(p, (0.010, -0.024, 0.150, -0.008), top)
    if L == 0:
        planter(p, (0.138, 0.010, 0.154, 0.090), top)
    parasol(p, 0.095, 0.040, top, 5)
    if L == 0:
        parasol(p, 0.030, 0.055, top, 2)
        for x, y in ((0.030, 0.055), (0.095, 0.040)):
            crate(p, x - 0.016, y + 0.012, x + 0.016, y + 0.020, top, top + 0.008, TRIM, cell("cloth", 0, 16))
        laundry(p, (-0.010, 0.140), (0.120, 0.140), top, 0.034, 2)
    # Stair tower, tied to the galleries: pierced blocks from the ground to the top on two sides.
    s, peak = (0.185, 0.085, 0.262, 0.205), 0.476
    m = 8 if L == 0 else 4 if L == 1 else 1
    for a, b, open_ in ((corners(s)[0], corners(s)[1], True), (corners(s)[1], corners(s)[2], False), (corners(s)[2], corners(s)[3], True), (corners(s)[3], corners(s)[0], False)):
        for k in range(m):
            z, zz = (peak * j / m for j in (k, k + 1))
            z = z if k else -0.03
            if open_:
                upright(p, along(a, b, 0.14), along(a, b, 0.86), z, zz, sunk(("screen", 0.050 * 8 / m if L < 2 else 0.05, 0.03 * k), z, zz))
                if k == 0:
                    for f, g_ in ((0, 0.14), (0.86, 1)):
                        upright(p, along(a, b, f), along(a, b, g_), -0.03, peak, TRIM)
            elif L == 0 or k == 0:
                upright(p, a, b, z, zz if L == 0 else peak, plain(p, "ochre", 0.12, 0.06))
    plate(p, (s[0] - 0.008, s[1] - 0.008, s[2] + 0.008, s[3] + 0.008), peak, peak + 0.007)
    if L < 2:
        for k in range(1, n + 1) if L == 0 else (3, 6):  # landings
            crate(p, x1, 0.150, s[0], 0.192, zs[k] - 0.006, zs[k] + 0.022 if k < n else zs[k] + 0.004, TRIM, TRIM, skip="lr")
    tank(p, 0.223, 0.145, peak + 0.007, "black", 0.022, 0.030)
    if L == 0:
        aerial(p, 0.200, 0.190, peak + 0.007, 0.045)
        for i, k in ((0, 1), (2, 3), (4, 0), (6, 4), (2, 5)):  # coolers beside the doors
            picture(p, main, "b", (i + 0.98) / bays_, zs[k] + 0.030, 0.018, 0.012, cell("panes", 14, 16), 0.006)
    # Round bar by the street under a wide roof of thatch.
    x, y, r = 0.275, -0.165, 0.062
    k = (9, 6, 5)[L]
    lathe(p, x, y, [(r, -0.03), (r, 0.048)], k, "wide", 0.98 / 8, 3.01 / 8, rows=(0.05, 0.95))
    if L < 2:
        lathe(p, x, y, [(r, 0.0476), (r * 1.65, 0.0436)], k, "concrete", 0.3, 0.1)
    lathe(p, x, y, [(r * 1.65, 0.044), (r * 0.5, 0.082), (0, 0.112)] if L == 0 else [(r * 1.65, 0.044), (0, 0.108)], k, "thatch", 0.6, 0.1)
    if L == 0:
        for q in range(4):
            c, s_ = (r * 1.5 * f(math.pi * (q + 0.5) / 2) for f in (math.cos, math.sin))
            rod(p, (x + c, y + s_, -0.03), (x + c, y + s_, 0.045), 0.005, "wood")
    # Forecourt, street and yard.
    bed = [(-0.330, -0.215), (-0.215, -0.235), (-0.080, -0.225), (-0.050, -0.175), (-0.110, -0.130), (-0.260, -0.125), (-0.335, -0.160)]
    patch(p, bed, "leaves", 0.006, edge=False, far=True)
    for x, y, h in ((-0.275, -0.175, 0.185), (-0.120, -0.180, 0.215), (0.375, -0.050, 0.170))[:3 if L == 0 else 2]:
        palm_tree(p, x, y, h, 0.070)
    if L == 0:
        for x, y in ((-0.300, -0.200), (-0.200, -0.185), (-0.085, -0.200)):
            lathe(p, x, y, [(0.018, -0.01), (0.016, 0.017), (0, 0.030)], 5, "garden", 0.98 / 8, 5.01 / 8)
    hedge(p, (-0.400, -0.285), (-0.020, -0.285), 0.024)
    if L == 0:
        hedge(p, (-0.415, 0.200), (-0.415, -0.265), 0.024)
    car(p, 0.045, -0.105, 90, 7)
    if L == 0:
        car(p, 0.100, -0.355, 90, 9)
        car(p, 0.330, 0.120, 0, 2)
    court(p, [(0.415, 0.225), (0.415, 0.415), (-0.415, 0.415), (-0.415, 0.225)], "ochre", 0.034)
    garages = (-0.380, 0.330, -0.080, 0.400)
    leanto(p, garages, "f", 0.044, 0.056, "cement", "tin", back=True)
    for k in range(3 if L == 0 else 1):
        picture(p, garages, "f", (k + 0.5) / 3, 0.0, 0.080, 0.040, cell("wide", 0 if k != 1 else 2, 8))
    tree(p, 0.260, 0.320, 0.075, 1)


# ---------------------------------------------------------------- 02: the villa and its neighbour

def villa(p):
    """Two storeys with a veranda round the front of both, all of it under one wide hipped roof of green sheets."""
    L = p.level
    main, storey = (-0.355, -0.075, -0.110, 0.120), 0.064
    top, d = storey * 2, 0.050
    porch = (main[0] - d, main[1] - d, main[2], main[3])  # the veranda runs along the front and the left side
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, top, "villa", 2)
    # Roof.
    lip = 0.022 if L < 2 else 0.008
    box = (porch[0] - lip, porch[1] - lip, porch[2] + lip, porch[3] + lip)
    low, m = top - 0.004, (box[3] - box[1]) / 2
    ridge = low + 0.088
    a, b = (box[0] + m, box[1] + m, ridge), (box[2] - m, box[1] + m, ridge)
    o = [(*q, low) for q in corners(box)]
    painted(p, [o[0], o[1], b, a])
    painted(p, [o[2], o[3], a, b])
    painted(p, [o[1], o[2], b])
    painted(p, [o[3], o[0], a])
    if L == 0:
        for q, r in ((a, b), (o[0], a), (o[3], a), (o[1], b), (o[2], b)):
            rod(p, q, r, 0.005, "silo")
    skinned(p, [(q[0], q[1], low - 0.0008) for q in o[::-1]], TRIM)  # ceiling under the eaves
    # Veranda and balcony.
    if L < 2:
        if L:
            flat(p, (porch[0], porch[1], porch[2], main[1]), 0.004, TRIM)
            flat(p, (porch[0], main[1], main[0], porch[3]), 0.004, TRIM)
        for z0, z1 in ((-0.03, 0.007), (storey - 0.004, storey + 0.004))[L:]:
            crate(p, porch[0], porch[1], porch[2], main[1], z0, z1, TRIM, TRIM, skip="bl", under="concrete" if L == 0 and z0 > 0 else None)
            crate(p, porch[0], porch[1], main[0], porch[3], z0, z1, TRIM, TRIM, skip="fr", under="concrete" if L == 0 and z0 > 0 else None)
        t = 0.005
        c0, c1, c2, c3 = (porch[0] + t, porch[3] - t), (porch[0] + t, porch[1] + t), (porch[2] - t, porch[1] + t), (porch[2] - t, main[1])
        for q, r in ((c0, c1), (c1, c2), (c2, c3)):
            pierced(p, q, r, storey + 0.004)
        spots = [c0, along(c0, c1, 0.5), c1, along(c1, c2, 0.34), along(c1, c2, 0.67), c2] if L == 0 else [c0, c1, along(c1, c2, 0.5), c2]
        for x, y in spots:
            crate(p, x - 0.005, y - 0.005, x + 0.005, y + 0.005, -0.03, low, ("concrete", 0.03, 0.2), skip="" if L == 0 else "br")
        picture(p, main, "f", 0.5, 0.007, 0.052, 0.050, cell("entries", 7, 16))
        for f in (0.25, 0.75):
            picture(p, main, "f", f, storey + 0.004, 0.044, 0.050, cell("entries", 8, 16), 0.003)
        if L == 0:
            crate(p, -0.262, porch[1] - 0.012, -0.200, porch[1], -0.03, 0.004, TRIM, TRIM, skip="b")
    else:
        crate(p, *porch, storey - 0.006, storey + 0.024, ("screen", 0.2, 0.1), TRIM, skip="rb")
    # Carport with a terrace on it.
    port = (main[2], -0.050, -0.010, 0.080)
    plate(p, port, 0.056, 0.063, skip="l")
    if L < 2:
        for x, y in ((port[2] - 0.006, port[1] + 0.006), (port[2] - 0.006, port[3] - 0.006)):
            crate(p, x - 0.005, y - 0.005, x + 0.005, y + 0.005, -0.03, 0.057, ("concrete", 0.03, 0.2), skip="" if L == 0 else "br")
        c, e, f = (port[0], port[1] + 0.004), (port[2] - 0.004, port[1] + 0.004), (port[2] - 0.004, port[3])
        pierced(p, c, e, 0.063)
    if L == 0:
        pierced(p, e, f, 0.063)
        picture(p, main, "r", 0.45, 0.064, 0.036, 0.048, cell("entries", 12, 16))
        dish(p, -0.060, 0.050, 0.063, 30, 0.020)
        aerial(p, -0.290, 0.030, ridge - 0.014, 0.050)


def offices(p):
    """Four storeys on columns, shelves against the sun between them, upright blades before the windows, and over the roof
    a second one that keeps the sun off it."""
    L = p.level
    box, first, step = (0.110, -0.110, 0.385, 0.330), 0.066, 0.060
    zs = [first + step * k for k in range(4)]
    top = zs[-1]
    inner = (box[0] + 0.022, box[1] + 0.040, box[2] - 0.012, box[3] - 0.012)
    o = corners(box)
    # Ground floor drawn in behind columns: showroom and lobby.
    if L < 2:
        q = corners(inner)
        for a, b, m in ((q[0], q[1], 2), (q[3], q[0], 3)):
            m = m if L == 0 else 1
            for k in range(m):
                upright(p, along(a, b, k / m), along(a, b, (k + 1) / m), -0.03, first, sunk(GLASS, -0.03, first))
        bare(p, q[1], q[2], [-0.03, first], "cement")
        bare(p, q[2], q[3], [-0.03, first], "cement")
        skinned(p, [(*c, first) for c in o[::-1]], "concrete")
        for x, y in ((box[0] + 0.008, box[1] + 0.008), ((box[0] + box[2]) / 2, box[1] + 0.008), (box[2] - 0.008, box[1] + 0.008),
                     (box[0] + 0.008, 0.035), (box[0] + 0.008, 0.180), (box[0] + 0.008, box[3] - 0.008))[::1 if L == 0 else 2]:
            post(p, x, y, -0.03, first, 0.008)
        picture(p, inner, "f", 0.5, 0.0, 0.050, 0.056, cell("entries", 8, 16))
    else:
        crate(p, *box, -0.03, first, SHADE)
    # Three floors of rooms.
    storeys(p, o[0], o[1], zs, "cement", 4, 0)
    storeys(p, o[1], o[2], zs, "cement", 6 if L == 0 else 4, 0)
    bare(p, o[2], o[3], zs, "sky")
    storeys(p, o[3], o[0], zs, "cement", 6 if L == 0 else 4, 0)
    for k in range(3) if L == 0 else ():
        for f in (0.22, 0.5, 0.78):
            picture(p, box, "b", f, zs[k] + 0.018, 0.034, 0.028, cell("panes", 6, 16), 0.002)
    d = 0.018
    for z in zs if L < 2 else (zs[0], zs[3]):  # shelves
        crate(p, box[0] - d, box[1] - d, box[2] + d, box[3], z - 0.003, z + 0.003, TRIM, TRIM, skip="b")
    if L < 2:  # blades, wide apart at the left side, close at the front; one bay painted
        for side, m in (("f", 8 if L == 0 else 4), ("l", 6 if L == 0 else 3)):
            at, a, _ = facing(box, side)
            for k in range(m + 1):
                u = a * k / m
                if L and side == "l":  # far away their edges are enough
                    skinned(p, [at(u - 0.003, 0.002 - d, first), at(u + 0.003, 0.002 - d, first), at(u + 0.003, 0.002 - d, top), at(u - 0.003, 0.002 - d, top)], TRIM)
                    continue
                skin = TEAL if side == "f" else TRIM
                crate(p, u - 0.002, -d + 0.002, u + 0.002, 0, first, top, skin, skip="b", at=at)
    # Stair behind blue panels at the front corner.
    s = (box[2] - 0.062, box[1] - 0.030, box[2] + 0.024, box[1] + 0.050)
    peak = top + 0.046
    for k in range(4 if L == 0 else 2 if L == 1 else 1):
        m = 4 if L == 0 else 2 if L == 1 else 1
        z, zz = (peak * j / m for j in (k, k + 1))
        q = corners(s)
        for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])):
            upright(p, a, b, z if k else -0.03, zz, sunk(plain(p, "sky", 0.085, 0.064), z if k else -0.03, zz))
    if L < 2:
        for k in range(4):
            picture(p, s, "f", 0.5, peak / 4 * k + 0.012, 0.034, peak / 4 - 0.022, cell("panes", 5, 16), 0.002)
    if L == 0:
        plate(p, (s[0] - 0.005, s[1] - 0.005, s[2] + 0.005, s[3] + 0.005), peak, peak + 0.006)
    else:
        flat(p, s, peak, TRIM)
    # Roof and the second roof over it.
    if L < 2:
        for x, y in ((box[0] + 0.020, -0.020), (box[2] - 0.040, -0.020), (box[0] + 0.020, 0.150), (box[0] + 0.020, 0.300))[:4 if L == 0 else 2]:
            rod(p, (x, y, top), (x, y, top + 0.030), 0.008, "concrete")
        shade = (box[0] - 0.024, -0.050, box[2] + 0.010, box[3] + 0.016)
        crate(p, *shade, top + 0.030, top + 0.037, TRIM, DUST, under="concrete")
        if L == 0:
            crate(p, 0.180, 0.080, 0.320, 0.240, top, top + 0.030, plain(p, "cement", 0.14, 0.03))
    else:
        crate(p, box[0], box[1], box[2], box[3], top, top + 0.034, TRIM, DUST)
    z = top + 0.037
    tank(p, 0.330, 0.270, z, "black", 0.020, 0.030)
    if L == 0:
        solar(p, 0.170, 0.240, z, 0, 0.060)
        rod(p, (0.350, -0.080, peak), (0.350, -0.080, peak + 0.075), 0.005, "steel")
        for k, f in ((0, 0.24), (1, 0.62), (2, 0.40), (0, 0.80), (2, 0.90)):  # coolers
            picture(p, box, "r", f, zs[k] + 0.004, 0.020, 0.012, cell("panes", 14, 16), 0.008)


def compound(p):
    """The walled garden of the villa with guard hut, carport and generator, the office-like flats next door."""
    L = p.level
    patch(p, [(-0.43, -0.43), (0.43, -0.43), (0.43, 0.43), (-0.43, 0.43)], "earth", far=True)
    back = 0.0 if L == 1 else 0.400  # the narrow yard behind is not worth its triangles there
    patch(p, [(0.070, -0.400), (0.415, -0.400), (0.415, back), (0.070, back)], "concrete", 0.003, edge=False, far=True)
    villa(p)
    offices(p)
    # Wall and gate.
    x0, x1, y0, y1 = -0.425, 0.050, -0.385, 0.415
    court(p, [(x0, y1), (x0, y0), (x1, y0), (x1, y1), (x0, y1)], "ochre", 0.038, ((1, 0.77, 0.078, cell("wide", 6, 8)), (1, 0.37, 0.030, cell("entries", 4, 16))))
    gx = x0 + (x1 - x0) * 0.77
    drive = (gx - 0.034, -0.380, gx + 0.034, 0.075)
    if L == 0:
        patch(p, corners(drive), "concrete", 0.003, edge=False)
    # Guard hut beside the gate.
    hut_ = (-0.165, -0.370, -0.112, -0.315)
    if L < 2:
        crate(p, *hut_, -0.03, 0.044, plain(p, "limewash", 0.05, 0.044), r=cell("panes", 12, 16), b=cell("panes", 6, 16))
        crate(p, hut_[0] - 0.008, hut_[1] - 0.008, hut_[2] + 0.010, hut_[3] + 0.008, 0.044, 0.049, TRIM, TRIM, under="concrete" if L == 0 else None)
    # Garden: lawns, flower beds, palms along the wall.
    if L == 0:
        car(p, gx, 0.020, 0, 6)
    lawns = [(-0.415, -0.375), (-0.235, -0.375), (-0.215, -0.320), (-0.225, -0.165), (-0.415, -0.165)]
    patch(p, lawns, "leaves", 0.003, edge=False, far=True)
    for x, y, h in ((-0.375, -0.290, 0.180), (-0.275, -0.250, 0.205), (0.010, -0.300, 0.165), (-0.385, 0.250, 0.170))[:4 if L == 0 else 2]:
        palm_tree(p, x, y, h, 0.068)
    if L == 0:
        beds(p, (-0.400, -0.158, -0.250, -0.142), (5,), turn=True)
        beds(p, (-0.180, -0.158, -0.105, -0.142), (5,), turn=True)
    # Rooms of the servants, generator with its fuel, water tower.
    rooms = (-0.330, 0.310, -0.130, 0.395)
    leanto(p, rooms, "f", 0.044, 0.058, "sandrender", "rust", back=True)
    door(p, rooms, "f", 0.5, 3)
    gen = (-0.070, 0.300, 0.020, 0.370)
    if L == 1:
        leanto(p, gen, "f", 0.046, 0.056, "cement", "tin", back=True)
    if L == 0:
        crate(p, gen[0] + 0.014, gen[1] + 0.012, gen[2] - 0.022, gen[3] - 0.018, -0.03, 0.030, TEAL, TEAL, f=cell("panes", 14, 16))
        leanto(p, gen, "f", 0.046, 0.056, "cement", "tin", open=True)
        rod(p, (-0.045, 0.340, 0.028), (-0.045, 0.340, 0.082), 0.008, "steel")
    if L == 0:
        tank(p, 0.030, 0.285, 0.0, "drum", 0.009, 0.026)
        laundry(p, (-0.300, 0.255), (-0.180, 0.255), seed=2)
    water_tower(p, -0.090, 0.215, 0.165, 0.027)
    tree(p, -0.225, 0.215, 0.056, 2)
    # Cars before the flats, on the street side.
    car(p, 0.135, -0.250, 0, 7)
    if L == 0:
        car(p, 0.200, -0.250, 0, 0)
        hedge(p, (0.085, -0.385), (0.230, -0.385), 0.022)
        tree(p, 0.375, -0.340, 0.052, 5)


def build(variant):
    """Homes of ministers, traders and company men in the capitals south of the Sahara, about 1955 to 2000: a block of flats behind
    a sun-break, and a walled villa beside newer flats that look like offices."""
    def one(sheet, level):
        p = Part(sheet, level)
        (tower, compound)[variant - 1](p)
        return p.done()
    return one
