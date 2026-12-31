"""The models village_asia_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


def gate_roof(p, x, y, wide, z):
    """Tiled cap on two brick piers over the gate of a yard wall that runs along x."""
    if p.level == 2:
        return
    h, d, up = wide / 2 + 0.014, 0.019, 0.014
    for s in (-1, 1) if p.level == 0 else ():
        u, v = sorted((s * wide / 2, s * (wide / 2 + 0.010)))
        crate(p, x + u, y - 0.008, x + v, y + 0.008, -0.05, z + 0.004, plain(p, "greybrick", 0.016, z))
    for s in (1, -1):
        o = [(x - h * s, y - d * s, z), (x + h * s, y - d * s, z), (x + h * s, y, z + up), (x - h * s, y, z + up)]
        covered(p, o, "kawara", (0.5, 1.0))
        if p.level == 0:
            skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (o[1], o[0], o[3], o[2])], ("wood", 0.1, 0.2))


def loudspeaker(p, x, y, high=0.135):
    """Pole with the two horns of the village radio."""
    if p.level:
        return
    rod(p, (x, y, -0.03), (x, y, high), 0.006, "wood")
    for turn in (-35, 145):
        at = stand(x, y, turn, high - 0.012)
        mouth, neck = ([at(a * r, v, b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, v in ((0.009, -0.026), (0.002, -0.003)))
        for i in range(4):
            j = (i + 1) % 4
            skinned(p, [mouth[j], mouth[i], neck[i], neck[j]], "silo")
        skinned(p, mouth, dark(p))


def strings(p, box, side, places, z=0.026):
    """Maize and peppers hung on the wall to dry."""
    for i, f in enumerate(places):
        picture(p, box, side, f, z, 0.009, 0.026, cell("cloth", (5, 2)[i % 2], 16), 0.005)


def row_house(p):
    """Two homes in one row, the older half of rammed earth, with a kitchen lean-to and a pigsty round a walled court."""
    L = p.level
    brick, mud = (-0.230, 0.040, 0.030, 0.150), (0.030, 0.050, 0.215, 0.144)
    patch(p, [(-0.25, -0.22), (0.00, -0.27), (0.24, -0.23), (0.255, 0.02), (0.22, 0.19), (0.09, 0.24), (-0.20, 0.21), (-0.265, 0.06)], "earth")
    ridge = 0.064 + 0.054
    if L == 0:
        crate(p, *brick, DEEP, 0.0, "concrete")
    walls(p, brick, 0.0 if L == 0 else -0.03, STOREY, "greybrick")
    sweeping(p, brick, STOREY, ridge, "kawara", "greybrick", lip=0.014, lift=0.005)
    if L == 1:  # the limewashed ridge, which sweeping() only builds close up
        crate(p, -0.238, 0.091, 0.038, 0.099, ridge - 0.004, ridge + 0.006, ("concrete", 0.3, 0.1), ("concrete", 0.3, 0.1))
    low = house(p, mud, "mud", "kawara", rise=0.46, high=0.056, blank="l", lip=0.010)
    stack(p, -0.090, 0.095, ridge - 0.02, ridge + 0.026, "greybrick", 0.009)
    stack(p, 0.150, 0.097, low - 0.02, low + 0.022, "greybrick", 0.009)
    door(p, brick, "f", joint(p, brick, "f", "greybrick", 1), 6)
    door(p, brick, "f", joint(p, brick, "f", "greybrick", 2), 3)
    door(p, mud, "f", 0.36, 10, high=0.044)
    window(p, mud, "f", 0.72, 0.018, 9, 0.036, 0.026)
    strings(p, brick, "f", (0.46, 0.52, 0.93))
    # Kitchen with its back to the lane; its roof was patched last.
    kitchen = (-0.230, -0.120, -0.150, 0.040)
    leanto(p, kitchen, "r", 0.044, 0.070, "mud", "rust", back=True, blank="r")
    picture(p, kitchen, "r", 0.72, 0.0, 0.028, 0.040, cell("entries", 9, 16))
    picture(p, kitchen, "r", 0.30, 0.014, 0.026, 0.020, cell("panes", 10, 16))
    stack(p, -0.212, -0.060, 0.04, 0.098, "redbrick", 0.007)
    sty = (0.145, -0.200, 0.211, -0.140)
    leanto(p, sty, "l", 0.030, 0.046, "mud", "thatch", back=True, blank="l")
    picture(p, sty, "l", 0.5, 0.0, 0.026, 0.022, cell("panes", 10, 16))
    court(p, [(-0.226, -0.120), (-0.226, -0.204), (0.211, -0.204), (0.211, 0.050)], "mud", 0.036, ((1, 0.44, 0.044, cell("entries", 6, 16)),))
    gate_roof(p, -0.034, -0.204, 0.044, 0.047)
    # The court: grain spread to dry, cabbages, water jars, a persimmon tree.
    patch(p, [(-0.102, -0.121), (0.029, -0.137), (0.051, -0.032), (-0.086, -0.014)], "mats", 0.002, edge=False)
    patch(p, [(-0.090, -0.110), (0.020, -0.125), (0.040, -0.040), (-0.075, -0.025)], "hay", 0.004, edge=False)
    beds(p, (0.075, -0.115, 0.195, -0.010), (0, 7, 0), turn=True)
    tree(p, 0.100, -0.165, 0.044, 2)
    for x in (-0.135, -0.108) if L == 0 else ():
        tank(p, x, 0.022, -0.02, "concrete", 0.010, 0.034)
    woodpile(p, (-0.140, -0.196, -0.075, -0.176), 0.024)
    if L == 0:
        laundry(p, (0.045, 0.012), (0.195, 0.012), seed=2)
    straw(p, 0.130, 0.186, 0.034 if L == 0 else 0.042, 0.056)
    beds(p, (-0.190, 0.168, -0.040, 0.208), (4, 7), turn=True)
    aerial(p, -0.180, 0.095, ridge, 0.050)
    loudspeaker(p, 0.232, -0.205)


def stilted(p, box, floor, high, wall, cover, rise, posts, turn=False, lip=0.016):
    """Light house on posts; wall is the name of a wall or, for woven bamboo, "mats". Returns the height of its ridge."""
    x0, y0, x1, y1 = box
    eave = floor + high
    ridge = eave + rise * (x1 - x0 if turn else y1 - y0)
    if wall == "mats":
        half = floor + high / 2 if p.level < 2 else eave  # two widths of matting
        crate(p, *box, floor, half, "mats")
        if p.level < 2:
            crate(p, *box, half, eave, "mats")
    else:
        walls(p, box, floor, eave, wall)
    gable_roof(p, box, eave, ridge, cover, "timber", turn, lip)
    if p.level == 2:
        crate(p, *box, -0.03, floor, plain(p, "timber", 0.15, floor))
    else:
        skinned(p, [(x0, y1, floor), (x1, y1, floor), (x1, y0, floor), (x0, y0, floor)], ("wood", 0.1, 0.2))
        stilts(p, box, floor, *(posts if p.level == 0 else (2, 2)))
    return ridge


def stilts(p, box, top, n, m, inset=0.005):
    x0, y0, x1, y1 = box
    for i in range(n):
        for j in range(m):
            x, y = (a + inset + (b - a - 2 * inset) * k / max(c - 1, 1) for a, b, k, c in ((x0, x1, i, n), (y0, y1, j, m)))
            rod(p, (x, y, -0.03), (x, y, top), 0.009, "wood")


def ridge_thatch(p, box, eave, ridge, lip):
    """The younger upper course of the thatch and the bundles tied over its ridge; the ridge runs along x."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    m, half = (y0 + y1) / 2, (y1 - y0) / 2
    for share, thick, over, rows in ((0.52, 0.005, 0.003, (0.0, 0.6)), (0.15, 0.010, 0.007, (0.6, 0.8))):
        d, foot = half * share, ridge - (ridge - eave) * share
        a, b = x0 - lip - over, x1 + lip + over
        for s in (1, -1):
            u, v = (a, b) if s > 0 else (b, a)
            covered(p, [(u, m - s * d, foot + thick), (v, m - s * d, foot + thick), (v, m, ridge + thick), (u, m, ridge + thick)], "thatch", rows)
            if p.level == 0:
                skinned(p, [(u, m - s * d, foot), (v, m - s * d, foot), (v, m - s * d, foot + thick), (u, m - s * d, foot + thick)], ("hay", 0.4, 0.1))
                # Ends of the courses.
                skinned(p, [(v, m - s * d, foot - 0.001), (v, m, ridge - 0.001), (v, m, ridge + thick), (v, m - s * d, foot + thick)], ("hay", 0.1, 0.3))
                skinned(p, [(u, m, ridge - 0.001), (u, m - s * d, foot - 0.001), (u, m - s * d, foot + thick), (u, m, ridge + thick)], ("hay", 0.1, 0.6))
    if p.level == 0:  # bamboo saddles
        for k in range(5):
            x, d, z = x0 + (x1 - x0) * k / 4, half * 0.21, ridge + 0.013 - (ridge - eave) * 0.21
            for s in (1, -1):
                rod(p, (x, m - s * d, z), (x, m + s * 0.004, ridge + 0.016), 0.004, "wood")


def steps(p, x, y0, y1, z, wide=0.030):
    """Open wooden steps up to a floor at y1."""
    if p.level == 2:
        return
    a, b, h = (y0, -0.01), (y1, z), wide / 2
    if p.level:
        return slab(p, [(x - h, *a), (x + h, *a), (x + h, *b), (x - h, *b)], "wood")
    for u in (x - h, x + h):
        rod(p, (u, *a), (u, *b), 0.006, "wood")
    for k in range(1, 5):
        (y, w), d = along(a, b, k / 5), 0.005
        slab(p, [(x - h, y - d, w), (x + h, y - d, w), (x + h, y + d, w), (x - h, y + d, w)], ("wood", 0.03, 0.1 * k))


def deck(p, box, z):
    if p.level < 2:
        crate(p, *box, z - 0.007, z, "wood", "wood", under="wood" if p.level == 0 else None)


def canoe(p, x, y, turn, long=0.105):
    """Dug-out drawn up on the bank."""
    if p.level == 2:
        return
    at, h, w = stand(x, y, turn), long / 2, 0.012
    rim = [(0, -h), (w, -h * 0.45), (w, h * 0.45), (0, h), (-w, h * 0.45), (-w, -h * 0.45)] if p.level == 0 else [(0, -h), (w, 0), (0, h), (-w, 0)]
    inner = [(u * 0.66, v * 0.84) for u, v in rim]

    def edge(q):
        return at(*q, 0.014 + 0.006 * (q[0] == 0))

    for i, q in enumerate(rim):
        j = (i + 1) % len(rim)
        r = rim[j]
        skinned(p, [at(q[0] * 0.5, q[1] * 0.8, -0.01), at(r[0] * 0.5, r[1] * 0.8, -0.01), edge(r), edge(q)], ("wood", 0.1, 0.2))
        skinned(p, [edge(q), edge(r), at(*inner[j], 0.011), at(*inner[i], 0.011)], ("wood", 0.1, 0.5))
    strip, wide_, s, (t0, t1) = dark(p)
    p.face([at(*q, 0.011) for q in inner], [p.sheet.uv(strip, s + wide_ * (0.5 + q[0] / w / 2), t0 + (t1 - t0) * (0.5 + q[1] / h / 2)) for q in inner])


def buffalo(p, x, y, turn):
    """Water buffalo, slate grey; the cattle of the sheet are red, pied or cream."""
    if p.level == 2:
        return
    at, skin, L = stand(x, y, turn), cell("cloth", 7, 16), p.level
    crate(p, -0.011, -0.022, 0.011, 0.028, 0.013 if L == 0 else -0.01, 0.036, skin, skin, at=at)
    if L:
        return
    crate(p, -0.006, -0.038, 0.006, -0.020, 0.022, 0.036, skin, skin, "b", at=at)
    for v in (-0.018, 0.024):
        for u in (-0.007, 0.007):
            crate(p, u - 0.003, v - 0.003, u + 0.003, v + 0.003, -0.01, 0.014, skin, at=at)
    for u in (-1, 1):  # horns, swept back
        rod(p, at(u * 0.004, -0.030, 0.036), at(u * 0.017, -0.020, 0.040), 0.004, "wood")


def stilt_house(p):
    """Thatched timber house on posts for the warm south, a tin roof over its porch, the bamboo kitchen on posts beside it."""
    L, floor = p.level, 0.046
    main, kitchen = (-0.170, -0.040, 0.060, 0.110), (0.098, 0.010, 0.196, 0.110)
    patch(p, [(-0.17, -0.21), (0.10, -0.245), (0.235, -0.18), (0.25, 0.06), (0.17, 0.17), (-0.13, 0.19), (-0.235, 0.09), (-0.25, -0.12)], "earth")
    stilted(p, main, floor, 0.054, "timber", "thatch", 0.66, (4, 3), lip=0.018)
    ridge_thatch(p, main, floor + 0.054, floor + 0.054 + 0.66 * 0.150, 0.018)
    stilted(p, kitchen, floor - 0.008, 0.050, "mats", "rust", 0.42, (2, 2), turn=True, lip=0.012)
    # Porch: its tin lies on the foot of the thatch.
    porch = (-0.170, -0.112, 0.060, -0.040)
    deck(p, porch, floor)
    if L == 2:
        crate(p, *porch, -0.03, floor, plain(p, "timber", 0.15, floor), "wood", skip="b")
    deck(p, (0.060, 0.020, 0.098, 0.100), floor - 0.006)
    tin = [(-0.182, -0.124, 0.088), (0.072, -0.124, 0.088), (0.072, -0.026, 0.122), (-0.182, -0.026, 0.122)]
    covered(p, tin, "tin")
    if L < 2:
        skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (tin[1], tin[0], tin[3], tin[2])], ("wood", 0.1, 0.2))
        stilts(p, (-0.170, -0.114, 0.060, -0.104), 0.090, 4 if L == 0 else 3, 1)
    picture(p, main, "f", 0.42, floor, 0.032, 0.046, cell("entries", 10, 16))
    picture(p, kitchen, "f", 0.5, floor - 0.008, 0.028, 0.040, cell("entries", 9, 16))
    picture(p, kitchen, "r", 0.5, floor + 0.010, 0.030, 0.020, cell("panes", 10, 16))
    steps(p, -0.075, -0.158, -0.112, floor)
    # Under the floor: firewood and jars, the buffalo's shade.
    woodpile(p, (-0.150, 0.020, -0.080, 0.050), 0.028)
    for x, y in ((0.080, -0.010), (0.106, -0.014), (0.090, -0.036)) if L == 0 else ():
        tank(p, x, y, -0.02, "concrete", 0.011, 0.038)
    palm_tree(p, 0.215, -0.080, 0.170, 0.080)
    palm_tree(p, -0.215, 0.075, 0.140, 0.074)
    tree(p, 0.090, 0.165, 0.050, 1)
    beds(p, (0.090, -0.195, 0.190, -0.100), (3, 6), turn=True)
    canoe(p, -0.185, -0.155, 62)
    patch(p, [(-0.020, -0.215), (0.060, -0.225), (0.066, -0.165), (-0.014, -0.155)], "mats", 0.003, edge=False)
    fence(p, [(0.075, -0.232), (0.232, -0.160), (0.246, 0.040)], 0.028)
    straw(p, -0.090, 0.155, 0.034 if L == 0 else 0.042, 0.064)
    buffalo(p, 0.145, -0.050, 35)
    if L == 0:
        laundry(p, (-0.218, -0.090), (-0.218, 0.020), seed=5)


def build(variant):
    """Poor country people's houses from the end of the war to the 1980s: the dry north, then the monsoon south."""
    def one(sheet, level):
        p = Part(sheet, level)
        (row_house, stilt_house)[variant - 1](p)
        return p.done()
    return one
