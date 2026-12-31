"""The models village_europe_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


# ---------------------------------------------------------------- roofs

def old_roof(p, box, eave, ridge, cover, wall, sag=0.0, repairs=(), lip=0.010, ends="lr"):
    """Gable roof along x whose ridge has sunk in the middle. repairs: (side f or b, from and to along the ridge 0..1, from and to up the
    slope 0..1, cover or skin); ends: the gables that are not hidden by a neighbour."""
    x0, y0, x1, y1 = box
    m, mid = (y0 + y1) / 2, (x0 + x1) / 2
    lip, sag = (0, 0) if p.level == 2 else (lip, sag)
    half = m - y0

    def spot(side, x, f, up=0.0):
        """Place on a slope; f is 0 above the wall and 1 at the ridge."""
        top = ridge - sag * (1 - abs(x - mid) / (mid - x0))
        return x, (y0 + half * f) if side == "f" else (y1 - half * f), eave + (top - eave) * f + up

    xs = (x0 - lip, mid, x1 + lip) if sag else (x0 - lip, x1 + lip)
    low = -lip / half
    up = 0.0016 + sag * 0.26  # a sunken slope is not flat: its two triangles stand that far off the true surface
    for side in "fb":
        for a, b in zip(xs, xs[1:]):
            q = [spot(side, a, low), spot(side, b, low), spot(side, b, 1), spot(side, a, 1)]
            covered(p, q if side == "f" else [q[1], q[0], q[3], q[2]], cover)
        if p.level == 0:  # underside of the verges
            for a, b in ((x0 - lip, x0), (x1, x1 + lip)):
                q = [spot(side, b, low, -up), spot(side, a, low, -up), spot(side, a, 1, -up), spot(side, b, 1, -up)]
                skinned(p, q if side == "f" else [q[1], q[0], q[3], q[2]], ("wood", 0.05, 0.3))
    if "r" in ends:
        triangle(p, [(x1, y0, eave), (x1, y1, eave), (x1, m, ridge)], wall)
    if "l" in ends:
        triangle(p, [(x0, y1, eave), (x0, y0, eave), (x0, m, ridge)], wall)
    for side, a, b, f, g, skin in repairs if p.level < 2 else repairs[:2]:
        a, b = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        q = [spot(side, a, f, up + 0.0006), spot(side, b, f, up + 0.0006), spot(side, b, g, up), spot(side, a, g, up)]
        q = q if side == "f" else [q[1], q[0], q[3], q[2]]
        if isinstance(skin, str):
            covered(p, q, skin)
        else:
            skinned(p, q, skin)


def pots(p, x, y, z):
    if p.level == 0:
        lathe(p, x, y, [(0.0055, z - 0.002), (0.0042, z + 0.014)], 5, "tile", 0.03, 0.2, cap="bark")


# ---------------------------------------------------------------- log cabin

def log_walls(p, box, top, n=4):
    """Walls of round logs, whose ends stand out at the corners close up."""
    for i, side in enumerate("frbl"):
        at, a, _ = facing(box, side)
        if p.level == 2 or p.level == 1 and side == "b":  # a kitchen hides most of the back
            skinned(p, [at(0, 0, -0.03), at(a, 0, -0.03), at(a, 0, top), at(0, 0, top)], ("bark", a * 2, 0.1))
            continue
        for k in range(n):
            z0, z1 = top * k / n if k or p.level == 0 else -0.03, top * (k + 1) / n
            m, s = top * (k + 0.45) / n, 0.13 + i * 0.27 + k * 0.21
            skinned(p, [at(0, 0, z0), at(a, 0, z0), at(a, -0.004, m), at(0, -0.004, m)], ("bark", a * 2, s, (0.5, 0.95)))
            skinned(p, [at(0, -0.004, m), at(a, -0.004, m), at(a, 0, z1), at(0, 0, z1)], ("bark", a * 2, s, (0.05, 0.5)))
    if p.level == 0:
        crate(p, box[0], box[1], box[2], box[3], DEEP, 0.0, "stone")
        d, w = 0.010, 0.0065
        for x, s in ((box[0], -1), (box[2], 1)):
            for y, r in ((box[1], -1), (box[3], 1)):
                inside = y - r * w
                crate(p, *sorted((x, x + s * d))[:1], min(y, inside), max(x, x + s * d), max(y, inside), 0.0, top - 0.004, ("wood", 0.02, 0.4), "wood", skip="l" if s > 0 else "r")
                inside = x - s * w
                crate(p, min(x, inside), min(y, y + r * d), max(x, inside), max(y, y + r * d), 0.0, top - 0.008, ("wood", 0.02, 0.7), "wood", skip="b" if r < 0 else "f")


def stovepipe(p, x, y, z0, z1):
    if p.level == 2:
        return
    n = 5 if p.level == 0 else 3
    lathe(p, x, y, [(0.0065, z0), (0.0060, z1)], n, "steel", 0.05)
    lathe(p, x, y, [(0.0110, z1 + 0.002), (0, z1 + 0.012)], n, "roof", 0.05, 0.7)
    if p.level == 0:
        lathe(p, x, y, [(0.0125, z0 + 0.018), (0.0062, z0 + 0.030)], n, "roof", 0.05, 0.8)


def wreck(p, x, y, turn):
    """A big old saloon that will not run again: rust, bonnet up, wheels gone, one corner on a block."""
    if p.level == 2:
        return
    L, c, other = p.level, coat(8), coat(14)
    front = stand(x, y, turn)
    tilt = 0.10 if L == 0 else 0

    def at(u, v, w):
        return front(u, v, w + (0.044 - v) * tilt)

    low = -0.010
    crate(p, -0.019, -0.046, 0.019, 0.046, low, 0.018, c, None if L == 0 else c, at=at, r=other)
    if L == 0:
        skinned(p, [at(-0.019, -0.012, 0.018), at(0.019, -0.012, 0.018), at(0.019, 0.046, 0.018), at(-0.019, 0.046, 0.018)], c)
        skinned(p, [at(-0.019, -0.046, 0.012), at(0.019, -0.046, 0.012), at(0.019, -0.012, 0.012), at(-0.019, -0.012, 0.012)], dark(p))
        for s, way in ((0.0185, -1), (-0.0185, 1)):  # inner faces of the wings
            o = [at(s, -0.046, 0.012), at(s, -0.012, 0.012), at(s, -0.012, 0.018), at(s, -0.046, 0.018)]
            skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], c)
        skinned(p, [at(0.019, -0.0455, 0.012), at(-0.019, -0.0455, 0.012), at(-0.019, -0.0455, 0.018), at(0.019, -0.0455, 0.018)], c)
        slab(p, [at(-0.017, -0.030, 0.043), at(0.017, -0.030, 0.043), at(0.017, -0.012, 0.018), at(-0.017, -0.012, 0.018)], c)
        crate(p, -0.021, -0.034, 0.021, -0.022, -0.02, 0.006, "wood", at=front)
        for s in (-1, 1):
            for v in (-0.029, 0.027):
                wheel(p, at, s * 0.0198, v, 0.0085, 0)
        crate(p, -0.021, -0.049, 0.021, -0.046, 0.003, 0.007, "silo", "silo", "b", at=at)
        skinned(p, [at(-0.015, -0.0465, 0.008), at(0.015, -0.0465, 0.008), at(0.015, -0.0465, 0.016), at(-0.015, -0.0465, 0.016)], dark(p))
    a = [(-0.0165, -0.012), (0.0165, -0.012), (0.0165, 0.034), (-0.0165, 0.034)]
    b = [(-0.013, 0.000), (0.013, 0.000), (0.013, 0.022), (-0.013, 0.022)]
    for i in range(4):
        j = (i + 1) % 4
        p.quad([at(*a[i], 0.018), at(*a[j], 0.018), at(*b[j], 0.033), at(*b[i], 0.033)], "vehicles", 0.05, 5.1 / 16, (0.15, 0.8))
    skinned(p, [at(*q, 0.033) for q in b], c)


def pump(p, x, y, turn=0):
    """Cast hand pump on a plank platform, with a trough."""
    if p.level == 2:
        return
    at = stand(x, y, turn)
    crate(p, -0.017, -0.040, 0.017, -0.020, -0.03, 0.013, "silo", dark(p), at=at)
    rod(p, at(0, 0, -0.02), at(0, 0, 0.040), 0.010, "steel")
    if p.level == 0:
        crate(p, -0.018, -0.014, 0.018, 0.016, -0.02, 0.004, "wood", "wood", at=at)
        rod(p, at(0, 0, 0.032), at(0, -0.020, 0.026), 0.005, "steel")
        rod(p, at(0, -0.004, 0.040), at(0, 0.024, 0.048), 0.004, "steel")
        rod(p, at(0, 0.024, 0.049), at(0, 0.032, 0.022), 0.004, "steel")


# ---------------------------------------------------------------- the two homesteads

def stone_cottage(p):
    """Low longhouse of rubble: dwelling, then the old byre under the same line of roof, slates patched with whatever was at hand."""
    L = p.level
    main, byre = (-0.205, -0.050, 0.040, 0.052), (0.040, -0.044, 0.165, 0.046)
    eave, ridge, low, top = 0.054, 0.126, 0.044, 0.094
    patch(p, [(-0.24, -0.205), (0.05, -0.215), (0.20, -0.13), (0.225, 0.08), (0.15, 0.19), (-0.17, 0.20), (-0.255, 0.08)], "pasture")
    if L == 0:
        crate(p, *main, DEEP, 0.0, "stone")
    walls(p, main, 0.0 if L == 0 else -0.03, eave, "stone", blank="r")
    walls(p, byre, DEEP if L == 0 else -0.03, low, "stone", blank="frb", skip="l")
    old_roof(p, main, eave, ridge, "slate", "stone", 0.010, (
        ("f", 0.14, 0.32, 0.02, 0.62, "rust"), ("f", 0.62, 0.74, 0.36, 0.98, "tin"), ("f", 0.52, 0.60, 0.10, 0.34, "felt"),
        ("b", 0.10, 0.28, 0.30, 0.96, "rust"), ("b", 0.66, 0.90, 0.04, 0.60, "tin")))
    old_roof(p, byre, low, top, "rust", "stone", 0.012, (("f", 0.42, 0.66, -0.08, 0.98, "tin"), ("b", 0.05, 0.30, 0.0, 0.98, "tin")), ends="r")
    for x in (main[0] + 0.012, main[2] - 0.012):
        stack(p, x, 0.001, ridge - 0.030, ridge + 0.030, "stone" if x < 0 else "brick", 0.013)
        pots(p, x, 0.001, ridge + 0.030)
        if L == 2:
            crate(p, x - 0.013, -0.009, x + 0.013, 0.011, ridge - 0.020, ridge + 0.030, plain(p, "stone" if x < 0 else "brick", 0.026, 0.05), dark(p))
    door(p, main, "f", joint(p, main, "f", "stone", 2), 2, high=0.044, hood="slate")
    picture(p, byre, "f", 0.30, 0.0, 0.030, 0.038, cell("entries", 3, 16))
    picture(p, byre, "f", 0.74, 0.016, 0.022, 0.018, cell("panes", 10, 16))
    window(p, byre, "r", 0.5, 0.052, 15, 0.022, 0.022)
    # Scullery behind, brick and tin.
    back = (-0.160, 0.052, -0.060, 0.100)
    leanto(p, back, "b", 0.036, 0.053, "brick", "rust")
    # Front plot inside a dry-stone wall, the gate opposite the door.
    if L < 2:
        court(p, [(-0.226, -0.050), (-0.222, -0.190), (-0.105, -0.194)], "stone", 0.022, wide=0.011)
        court(p, [(-0.070, -0.195), (0.034, -0.196), (0.036, -0.054)], "stone", 0.022, wide=0.011)
        patch(p, [(-0.102, -0.215), (-0.072, -0.215), (-0.066, -0.05), (-0.098, -0.05)], "earth", 0.002, True, edge=False)
        patch(p, [(0.046, -0.200), (0.190, -0.125), (0.205, 0.060), (0.170, 0.060), (0.165, -0.044), (0.046, -0.044)], "earth", 0.002, edge=False)
    beds(p, (-0.210, -0.178, -0.112, -0.078), (0, 1, 7), turn=True)
    beds(p, (-0.056, -0.178, 0.024, -0.078), (4, 2, 0), turn=True)
    outhouse(p, 0.120, 0.135, -25, "planks", "rust")
    woodpile(p, (0.172, -0.030, 0.196, 0.040), 0.030, "tin")
    straw(p, 0.125, -0.120, 0.032, 0.034, "hay")
    tree(p, -0.200, 0.140, 0.052)
    tank(p, 0.052, -0.054, -0.02, "drum", 0.009, 0.036)
    if L == 1:
        crate(p, -0.013, -0.022, 0.013, 0.020, -0.01, 0.020, "wood", "wood", at=stand(0.075, -0.105, 35))
        laundry(p, (-0.150, 0.165), (-0.045, 0.150), seed=4)
    if L == 0:
        for x, y, size in ((0.072, 0.176, 0.021), (0.044, 0.186, 0.016), (-0.020, 0.186, 0.018), (0.205, 0.068, 0.017)):
            shrub(p, x, y, size)
        laundry(p, (-0.150, 0.165), (-0.045, 0.150), seed=4)
        shrub(p, -0.216, -0.066, 0.013)
        # A sheet of tin and a ladder lean on the byre; a handcart stands on its shafts.
        slab(p, [(0.142, -0.064, 0.0), (0.162, -0.064, 0.0), (0.162, -0.0455, 0.034), (0.142, -0.0455, 0.034)], ("roof", 0.05, 0.6))
        at = stand(0.075, -0.105, 35)
        crate(p, -0.012, -0.020, 0.012, 0.020, 0.011, 0.020, "wood", "earth", at=at, under="wood")
        for s in (-1, 1):
            wheel(p, at, s * 0.015, 0.004, 0.011, 0)
            wheel(p, lambda u, v, w, s=s: at(-u + 2 * s * 0.0145, v, w), s * 0.0150, 0.004, 0.011, 0)
            rod(p, at(s * 0.010, -0.018, 0.013), at(s * 0.010, -0.050, 0.001), 0.004, "wood")
        aerial(p, main[0] + 0.024, 0.001, ridge, 0.052)


def log_cabin(p):
    """Log house with a steep tin roof, a porch along its front and a weatherboard kitchen behind: Karelia or Kentucky."""
    L = p.level
    main, porch, kitchen = (-0.085, -0.040, 0.085, 0.068), (-0.085, -0.092, 0.085, -0.040), (-0.030, 0.068, 0.076, 0.124)
    eave, ridge = 0.060, 0.152
    patch(p, [(-0.23, -0.17), (0.05, -0.215), (0.21, -0.15), (0.245, 0.06), (0.17, 0.20), (-0.14, 0.215), (-0.25, 0.05)], "pasture")
    patch(p, [(-0.215, -0.120), (0.060, -0.185), (0.190, -0.120), (0.120, 0.020), (-0.140, 0.075), (-0.215, -0.030)], "earth", 0.002, edge=False)
    log_walls(p, main, eave)
    old_roof(p, main, eave, ridge, "tin", "paintplanks", 0.0, (
        ("f", 0.04, 0.24, 0.10, 0.98, "rust"), ("f", 0.58, 0.72, 0.44, 0.98, "rust"), ("b", 0.30, 0.55, 0.0, 0.98, "rust")), 0.012)
    leanto(p, kitchen, "b", 0.040, 0.062, "paintplanks", "rust")
    veranda(p, porch, "f", 0.046, 0.066, "rust", 4, 0.0)
    if L < 2:
        crate(p, porch[0] - 0.004, porch[1] - 0.004, porch[2] + 0.004, porch[3], -0.03, 0.009, ("bark", 0.2, 0.1), ("planks", 0.12, 0.02, (0.72, 0.96)), "b")
    picture(p, main, "f", 0.50, 0.009, 0.030, 0.042, cell("entries", 13, 16))
    for f in (0.19, 0.81):
        picture(p, main, "f", f, 0.020, 0.034, 0.028, cell("panes", 1, 16), 0.005)
    for side, f in (("r", 0.5), ("l", 0.32), ("l", 0.72), ("b", 0.16)):
        window(p, main, side, f, 0.020, 0, 0.028, 0.028)
    for side in "rl":
        window(p, main, side, 0.5, eave + 0.022, 2, 0.024, 0.026)
    stovepipe(p, 0.048, 0.040, 0.088, 0.176)
    if L == 2:
        crate(p, porch[0], porch[1] + 0.008, porch[2], porch[3], -0.03, 0.046, ("bark", 0.12, 0.1, (0.6, 0.95)), skip="b")  # the shade of the porch
    wreck(p, -0.180, -0.075, 28)
    pump(p, 0.150, -0.085, 20)
    outhouse(p, 0.180, 0.120, -60, "paintplanks", "tin")
    woodpile(p, (-0.120, -0.030, -0.096, 0.060), 0.034, "rust")
    fir(p, -0.195, 0.115, 0.055)
    fir(p, -0.140, 0.165, 0.042)
    beds(p, (0.115, -0.020, 0.215, 0.065), (0, 3, 1), turn=True)
    # Split rails laid in zigzag, no posts to dig.
    for x, y, dx, dy in ((0.060, -0.190, 0.030, 0.013), (-0.205, -0.170, 0.034, -0.006)):
        if L == 0:
            fence(p, [(x + dx * k, y + dy * k + 0.012 * (k % 2)) for k in range(5)], 0.024, 0.2)
        elif L == 1:
            a, b = (x, y), (x + 4 * dx, y + 4 * dy)
            for u, v in (beside(a, b, 0.0005), beside(b, a, 0.0005)):
                upright(p, u, v, -0.01, 0.019, ("wood", 0.2, 0.3))
    # Hen house, and what is left of the car's tyres.
    coop = (-0.075, 0.150, -0.025, 0.182)
    leanto(p, coop, "f", 0.026, 0.036, "planks", "rust", blank="f", back=True)
    picture(p, coop, "f", 0.7, 0.0, 0.014, 0.018, cell("panes", 10, 16))
    tank(p, 0.100, 0.080, -0.02, "drum", 0.010, 0.040)
    if L == 0:
        aerial(p, -0.060, 0.014, ridge - 0.004, 0.050)
        laundry(p, (0.105, 0.160), (0.005, 0.175), seed=2)
        for k, (x, y) in enumerate(((-0.128, -0.128), (-0.125, -0.126), (-0.102, -0.140))):
            z = 0.006 * (k % 2)
            lathe(p, x, y, [(0.010, z), (0.010, z + 0.006), (0.005, z + 0.0065)], 6, "coats", 0.02, 6.4 / 16, cap=None if k == 0 else "earth")
        for k in range(2):  # steps
            crate(p, -0.018, porch[1] - 0.022 + k * 0.010, 0.018, porch[1] - 0.004, -0.02, 0.003 + k * 0.003, "wood", "wood", "b")
        crate(p, 0.030, -0.058, 0.066, -0.047, 0.009, 0.020, "wood", "wood", "b")  # bench
        lathe(p, -0.135, 0.000, [(0.010, -0.02), (0.009, 0.013)], 6, "bark", 0.1, cap="wood")  # chopping block
        rod(p, (-0.135, 0.000, 0.012), (-0.121, 0.006, 0.030), 0.004, "wood")
        shrub(p, 0.215, -0.060, 0.016)


def build(variant):
    """Homes of the rural poor from Connemara and Karelia to Kentucky, 1946 to about 1990."""
    def one(sheet, level):
        p = Part(sheet, level)
        (stone_cottage, log_cabin)[variant - 1](p)
        return p.done()
    return one
