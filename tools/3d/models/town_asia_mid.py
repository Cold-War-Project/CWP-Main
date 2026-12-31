"""The models town_asia_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.village_asia_rich import SOFFIT, minitruck, moped

GROUND = 0.066  # shop floors are higher than the flats above
SHOPS = {"open": ("wide", 4, 8), "blue": ("wide", 5, 8), "glass": ("wide", 3, 8), "timber": ("wide", 1, 8), "white": ("wide", 0, 8), "roller": ("doors", 3, 8), "tin": ("doors", 5, 8)}
CAGE = ("rail", 0.10, 0.0)


# ---------------------------------------------------------------- pieces. at is a frame of facing(): u along the front, v inwards, w up

def pane(p, at, u0, u1, v, low, high, wall, n, start=0):
    """One storey of a wall with n windows; town houses stand closer than walls() would space them."""
    strip, first, count, _ = p.sheet.walls[wall]
    skinned(p, [at(u0, v, low), at(u1, v, low), at(u1, v, high), at(u0, v, high)], sunk((strip, n / 16, (first + start % (count - n + 1)) / 16), low, high))


def flank(p, at, u, v0, v1, low, high, wall, right):
    """Bare party wall at u, seen from the right or from the left. Close up it is laid in pieces, or its bricks would be giants."""
    a, b = (v0, v1) if right else (v1, v0)
    n = max(1, round((v1 - v0) / 0.16)) if p.level == 0 else 1
    m = max(1, round((high - max(low, 0)) / 0.09)) if p.level == 0 and ("brick" in wall or "tile" in wall) else 1
    step = (high - max(low, 0)) / m
    for j in range(m):
        z0, z1 = max(low, 0) + step * j if j else low, max(low, 0) + step * (j + 1)
        for k in range(n):
            c, d = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            skinned(p, [at(u, c, z0), at(u, d, z0), at(u, d, z1), at(u, c, z1)], sunk(plain(p, wall, abs(d - c), step), z0, z1))


def cage(p, at, u0, u1, z, high=0.040, deep=0.018, skin=CAGE, top=("roof", 0.1, 0.1)):
    """Balcony closed with bars, under a strip of tin; without a floor from further away."""
    if p.level == 1:
        a, b, c, d = at(u0, -deep, z), at(u1, -deep, z), at(u1, -deep, z + high), at(u0, -deep, z + high)
        e, g = at(u1, 0, z + high + 0.004), at(u0, 0, z + high + 0.004)
        skinned(p, [a, b, c, d], skin)
        skinned(p, [d, c, e, g], top)
        for o in ((b, e, c), (a, d, g)):
            p.face(o, [p.sheet.uv("rail", *q) for q in ((0.0, 0.95), (0.04, 0.05), (0.0, 0.05))])
    elif p.level == 0:
        crate(p, u0, -deep, u1, 0, z, z + high, skin, top, "b", at, SOFFIT)


def ledge(p, at, u0, u1, z, wall, deep=0.024, high=0.024):
    """Open balcony with a solid parapet, green with pots."""
    if p.level == 2:
        return
    skin = plain(p, wall, u1 - u0, 0.029)
    crate(p, u0, -deep, u1, 0, z - 0.005, z + high, skin, None, "b", at, SOFFIT if p.level == 0 else None)
    skinned(p, [at(u0, -deep, z + high), at(u1, -deep, z + high), at(u1, 0, z + high * 0.4), at(u0, 0, z + high * 0.4)], ("leaves", 0.1, u0))
    if p.level == 0:  # the thickness of the parapet, and a bush that hangs over it
        skinned(p, [at(u0, -deep - 0.001, z + high), at(u1, -deep - 0.001, z + high), at(u1, 0.004 - deep, z + high + 0.0005), at(u0, 0.004 - deep, z + high + 0.0005)], "concrete")
        a = u0 + (u1 - u0) * (0.15 + 0.35 * (z * 40 % 1))
        crate(p, a, -deep - 0.003, a + (u1 - u0) * 0.35, 0.006 - deep, z + high - 0.007, z + high + 0.007, ("leaves", 0.06, u0), ("leaves", 0.06, 0.3), "b", at)


def planter(p, at, u0, u1, v, z, high=0.012):
    if p.level < 2:
        crate(p, u0, v, u1, v + 0.013, z, z + high, ("leaves", 0.07, u0 * 3 + z), ("leaves", 0.07, u0), "rl" if p.level else "", at)


def hut_on_roof(p, at, u0, v0, u1, v1, z, high, wall, cover, back=0.0):
    """Room of sheet and board that somebody has added on the roof, its roof falling to the front."""
    o, zs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (high, high, high + 0.012, high + 0.012)
    for i in range(4):
        j = (i + 1) % 4
        skin = plain(p, wall, math.dist(o[i], o[j]), high)
        skinned(p, [at(*o[i], z), at(*o[j], z), at(*o[j], z + zs[j]), at(*o[i], z + zs[i])], skin)
    e = 0.007 if p.level < 2 else 0
    roof = [at(u0 - e, v0 - e, z + high - 0.001), at(u1 + e, v0 - e, z + high - 0.001), at(u1 + e, v1 + e, z + high + 0.013), at(u0 - e, v1 + e, z + high + 0.013)]
    covered(p, roof, cover)
    if p.level == 0:
        skinned(p, [(*q[:2], q[2] - 0.0012) for q in (roof[1], roof[0], roof[3], roof[2])], ("wood", 0.1, 0.2))
    if p.level == 0:
        m = (u0 + u1) / 2
        skinned(p, [at(m - 0.022, v0 - 0.001, z), at(m + 0.022, v0 - 0.001, z), at(m + 0.022, v0 - 0.001, z + high * 0.86), at(m - 0.022, v0 - 0.001, z + high * 0.86)], cell("entries", 12, 16))


def cooler(p, at, u, z):
    """Air conditioner under a window."""
    if p.level == 0:
        crate(p, u - 0.008, -0.009, u + 0.008, 0, z, z + 0.011, coat(5), coat(5), "b", at)


def pole(p, at, u, z, k=0, long=0.052):
    """Washing on a bamboo pole pushed out of a window."""
    if p.level == 2:
        return
    if p.level == 0:
        rod(p, at(u, 0.002, z), at(u, -long, z + 0.006), 0.0032, "wood")
    for i in range(2 if p.level == 0 else 1):
        a, b = ((0.12, 0.46), (0.54, 0.92))[i] if p.level == 0 else (0.15, 0.95)
        skin = cell("cloth", (0, 3, 2, 6, 1, 5, 3, 0, 4)[(k * 2 + i) % 9], 16)
        low = z - (0.026 if (k + i) % 2 else 0.018)
        for d, (c, e) in ((0.0006, (a, b)), (-0.0006, (b, a))):
            skinned(p, [at(u + d, -long * c, low), at(u + d, -long * e, low), at(u + d, -long * e, z + 0.006 * e), at(u + d, -long * c, z + 0.006 * c)], skin)


# ---------------------------------------------------------------- 01: shophouses

def row(p, x0, y, side, houses, recess=0.0):
    """Shophouses side by side, party wall on party wall. y: the building line. Each house: wide, deep, storeys, height of an upper
    storey, wall, windows, shop, awning (picture of cloth, skin or None), front, roof. Returns frame, places and heights."""
    L = p.level
    total = sum(h[0] for h in houses)
    at, _, _ = facing((x0, y, x0 + total, y + 1) if side == "f" else (x0, y - 1, x0 + total, y), side)
    foot, back_foot = (0.0 if L == 0 else -0.03), DEEP if L == 0 else -0.03
    if L == 2:
        recess = 0.0
    spots, u = [], 0.0
    for wide_, deep, n, sh, *_ in houses:
        deep = deep if L < 2 else houses[0][1]  # one straight back saves the corners
        spots.append((u, u + wide_, deep, GROUND + sh * (n - 1)))
        u += wide_
    for i, ((u0, u1, d, top), (_, _, n, sh, wall, m, shop, cloth, front, roof)) in enumerate(zip(spots, houses)):
        # Street front and yard front.
        pane(p, at, u0, u1, recess, foot, GROUND, wall, m, i)
        if L == 0:
            skinned(p, [at(u0, recess, DEEP), at(u1, recess, DEEP), at(u1, recess, 0), at(u0, recess, 0)], "concrete")
        for j in range(n - 1):
            z = GROUND + sh * j
            pane(p, at, u0, u1, 0, z, z + sh, wall, m, i * 3 + j * 2)
        if L == 2:
            skinned(p, [at(u1, d, back_foot), at(u0, d, back_foot), at(u0, d, top), at(u1, d, top)], sunk(plain(p, wall, u1 - u0, top), back_foot, top))
        else:  # from further away the lane hides all but the top storey
            low = GROUND if L == 0 else top - sh
            skinned(p, [at(u1, d, back_foot), at(u0, d, back_foot), at(u0, d, low), at(u1, d, low)], sunk(plain(p, wall, u1 - u0, low), back_foot, low))
            strip, first, count, _ = p.sheet.walls[wall]
            for j in range(n - 1 if L == 0 else 1):
                z = low + sh * j
                skinned(p, [at(u1, d, z), at(u0, d, z), at(u0, d, z + sh), at(u1, d, z + sh)], (strip, m / 16, (first + (i + j) % (count - m + 1)) / 16))
        # Party walls, only where the neighbour leaves them bare.
        for k, u, right in ((i - 1, u0, False), (i + 1, u1, True)):
            if not 0 <= k < len(houses):
                if recess:
                    flank(p, at, u, recess, d, back_foot, GROUND, wall, right)
                    flank(p, at, u, 0, d, GROUND, top, wall, right)
                else:
                    flank(p, at, u, 0, d, back_foot, top, wall, right)
                continue
            e, low = spots[k][2:]
            if top > low + 1e-4:
                flank(p, at, u, 0, min(d, e), low, top, wall, right)
            if d > e + 1e-4:
                flank(p, at, u, e, d, back_foot, top, wall, right)
        # Roof.
        if roof == "flat":
            covered(p, [at(u0, 0, top), at(u1, 0, top), at(u1, d, top), at(u0, d, top)], "screed")
            h, w = 0.014, 0.006
            for v, f in ((0, 1), (d, -1)) if L == 0 else ((0, 1),) if L == 1 else ():
                skin = plain(p, wall, u1 - u0, h)
                o = [at(u0, v, top), at(u1, v, top), at(u1, v, top + h), at(u0, v, top + h)]
                q = [at(u1, v + w * f, top), at(u0, v + w * f, top), at(u0, v + w * f, top + h), at(u1, v + w * f, top + h)]
                for s in (o, q):
                    skinned(p, s if f > 0 else [s[1], s[0], s[3], s[2]], skin)
                if L == 0:
                    r = [o[3], o[2], q[3], q[2]]
                    skinned(p, r if f > 0 else [r[1], r[0], r[3], r[2]], ("concrete", 0.1, 0.1, (0, 0.3)))
                    for u, way in ((u0, 1), (u1, -1)):  # its ends stand above a lower neighbour
                        s = [at(u, v + w * f, top), at(u, v, top), at(u, v, top + h), at(u, v + w * f, top + h)]
                        skinned(p, s if way * f > 0 else [s[1], s[0], s[3], s[2]], skin)
        else:
            ridge, lip = top + d * 0.20, 0.012 if L < 2 else 0
            low = top - lip * 0.4
            covered(p, [at(u0, -lip, low), at(u1, -lip, low), at(u1, d / 2, ridge), at(u0, d / 2, ridge)], roof)
            covered(p, [at(u1, d + lip, low), at(u0, d + lip, low), at(u0, d / 2, ridge), at(u1, d / 2, ridge)], roof)
            if i + 1 == len(houses) or spots[i + 1][3] < ridge:
                triangle(p, [at(u1, 0, top), at(u1, d, top), at(u1, d / 2, ridge)], wall)
            if i == 0 or spots[i - 1][3] < ridge:
                triangle(p, [at(u0, d, top), at(u0, 0, top), at(u0, d / 2, ridge)], wall)
            if L == 0:
                crate(p, u0, d / 2 - 0.004, u1, d / 2 + 0.004, ridge - 0.004, ridge + 0.005, ("concrete", 0.2, 0.3), ("concrete", 0.2, 0.3), at=at)
        if L == 2:
            continue
        # The shop, its awning, and what has been hung on the front.
        a, b = u0 + 0.008, u1 - 0.008
        v = recess - 0.002
        skinned(p, [at(a, v, 0.0), at(b, v, 0.0), at(b, v, 0.052), at(a, v, 0.052)], cell(*SHOPS[shop]))
        if cloth is not None:
            skin = cell("cloth", cloth, 16) if isinstance(cloth, int) else cloth
            (slab if L == 0 else skinned)(p, [at(a, -0.036, 0.046), at(b, -0.036, 0.046), at(b, 0, 0.060), at(a, 0, 0.060)], skin)
        for j in range(n - 1):
            z = GROUND + sh * j
            if front == "cage" and (j != i % 3 or n < 4):
                cage(p, at, u0 + 0.008, u1 - 0.008, z + 0.006, sh * 0.68, skin=("rail", 0.09, 0.1 * j) if (i + j) % 3 else cell("panes", 5, 16))
            elif front == "ledge":
                ledge(p, at, u0 + 0.004, u1 - 0.004, z, wall)
            elif front == "half":
                cage(p, at, u0 + 0.006, (u0 + u1) / 2 + 0.004, z + 0.006, sh * 0.66)
                cooler(p, at, u1 - 0.026, z + 0.004)
            elif front == "plain":
                cooler(p, at, u0 + 0.026 + (j % 2) * (u1 - u0 - 0.052), z + 0.003)
    if recess:
        skinned(p, [at(total, 0, GROUND), at(0, 0, GROUND), at(0, recess, GROUND), at(total, recess, GROUND)], SOFFIT)
        for i, u in enumerate([s[0] for s in spots] + [total]):
            if L and i % 2:
                continue
            c = min(max(u, 0.006), total - 0.006)
            crate(p, c - 0.006, 0.0, c + 0.006, 0.011, -0.03, GROUND, plain(p, houses[min(i, len(houses) - 1)][4], 0.012, GROUND), skip="b" if L else "", at=at)
    return at, spots


def shophouses(p):
    """Two rows back to back over a lane: covered pavement and shops to the main street, workshops behind; no two houses equally tall."""
    L = p.level
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "concrete")
    tin, rust = ("roof", 0.12, 0.05), ("roof", 0.12, 0.6)
    main = [  # wide, deep, storeys, storey, wall, windows, shop, awning, front, roof
        (0.155, 0.360, 4, 0.058, "sandrender", 2, "open", 10, "cage", "flat"),
        (0.130, 0.330, 3, 0.056, "ochre", 2, "timber", None, "plain", "tile"),
        (0.165, 0.360, 5, 0.060, "cement", 2, "roller", 3, "half", "flat"),
        (0.145, 0.330, 4, 0.054, "tilepink", 2, "open", 9, "ledge", "flat"),
        (0.130, 0.300, 3, 0.054, "colonial", 2, "blue", None, "plain", "kawara"),
        (0.155, 0.360, 5, 0.056, "sky", 2, "glass", 2, "cage", "flat")]
    at, spots = row(p, -0.44, -0.33, "f", main, 0.034)
    rear = [  # as seen from behind
        (0.170, 0.270, 3, 0.056, "cement", 2, "tin", None, "cage", "flat"),
        (0.160, 0.270, 4, 0.056, "limewash", 2, "open", 8, "half", "flat"),
        (0.200, 0.270, 2, 0.056, "greybrick", 3, "blue", tin, "plain", "kawara"),
        (0.170, 0.270, 4, 0.060, "redbrick", 2, "roller", 12, "cage", "flat"),
        (0.180, 0.270, 3, 0.058, "ochre", 2, "open", rust, "ledge", "flat")]
    back, places = row(p, -0.44, 0.345, "b", rear)
    left, right, ends = (-0.44, -0.33, 0.0, 0.03), (0.0, -0.33, 0.44, 0.03), ((0.3, 0.088), (0.3, 0.146), (0.7, 0.204))
    for f, z in ends:  # stairs and bathrooms look out over the neighbour that is not there yet
        window(p, left, "l", f, z, 6, 0.030, 0.026)
        window(p, right, "r", 1 - f, z + 0.010, 7, 0.030, 0.026)
    # Roofs: rooms of tin and board, tanks, pots, washing.
    def on(frame, spot, u, v):
        return frame(spot[0] + u, v, spot[3])[:2]
    s = spots
    hut_on_roof(p, at, s[0][0] + 0.022, 0.150, s[0][1] - 0.012, 0.290, s[0][3], 0.040, "sky", "tin")
    hut_on_roof(p, at, s[2][0] + 0.010, 0.120, s[2][0] + 0.105, 0.330, s[2][3], 0.042, "ochre", "rust")
    hut_on_roof(p, at, s[5][0] + 0.030, 0.050, s[5][1] - 0.008, 0.170, s[5][3], 0.038, "redbrick", "glazed")
    hut_on_roof(p, back, places[1][0] + 0.010, 0.120, places[1][1] - 0.040, 0.250, places[1][3], 0.038, "cement", "rust")
    if L == 0:
        hut_on_roof(p, back, places[3][0] + 0.012, 0.060, places[3][1] - 0.060, 0.180, places[3][3], 0.038, "framed", "tin")
    tank(p, *on(at, s[2], 0.135, 0.250), s[2][3], "steel", 0.019, 0.036, 0.022 if L == 0 else 0.0)
    tank(p, *on(at, s[5], 0.045, 0.270), s[5][3], "blue", 0.019, 0.034)
    if L == 0:
        tank(p, *on(back, places[0], 0.045, 0.180), places[0][3], "steel", 0.019, 0.034)
        tank(p, *on(back, places[3], 0.142, 0.220), places[3][3], "black", 0.016, 0.028)
        aerial(p, *on(at, s[4], 0.065, 0.150), s[4][3] + 0.055, 0.050)
    planter(p, at, s[0][0] + 0.010, s[0][1] - 0.030, 0.007, s[0][3], 0.023)
    planter(p, at, s[2][0] + 0.020, s[2][1] - 0.010, 0.007, s[2][3], 0.024)
    if L == 0:
        planter(p, at, s[3][0] + 0.008, s[3][1] - 0.040, 0.007, s[3][3], 0.022)
        aerial(p, *on(at, s[0], 0.120, 0.080), s[0][3], 0.060)
    planter(p, back, places[0][0] + 0.010, places[0][1] - 0.050, 0.007, places[0][3], 0.022)
    if L == 0:
        laundry(p, on(at, s[3], 0.022, 0.130), on(at, s[3], 0.125, 0.130), s[3][3], 0.034, 2)
    laundry(p, on(back, places[4], 0.030, 0.130), on(back, places[4], 0.150, 0.130), places[4][3], 0.034, 0)
    # The street.
    minitruck(p, 0.200, -0.412, 90)
    if L == 0:
        moped(p, -0.262, -0.392, 8, 2)


# ---------------------------------------------------------------- 02: walk-up flats

def gallery(p, box, side, storeys, sh, skin, deep=0.034, posts=5):
    """Open access galleries along one side of a block, a roof slab over the top one."""
    at, a, _ = facing(box, side)
    h, d = 0.024, 0.003
    for j in range(1, storeys + 1):
        z, last = sh * j, j == storeys
        if p.level == 2:
            if not last:
                skinned(p, [at(0, -deep, z - 0.006), at(a, -deep, z - 0.006), at(a, -deep, z + h), at(0, -deep, z + h)], skin)
                skinned(p, [at(0, -deep, z + h), at(a, -deep, z + h), at(a, 0, z), at(0, 0, z)], "concrete")
            continue
        if last:
            crate(p, 0, -deep - 0.006, a, 0, z - 0.006, z, "concrete", "concrete", "b", at, SOFFIT if p.level == 0 else None)
            continue
        crate(p, 0, -deep, a, 0, z - 0.006, z + h, skin, None, "b", at, SOFFIT if p.level == 0 else None)
        skinned(p, [at(a, d - deep, z), at(0, d - deep, z), at(0, d - deep, z + h), at(a, d - deep, z + h)], skin)
        skinned(p, [at(0, d - deep, z), at(a, d - deep, z), at(a, 0, z), at(0, 0, z)], ("concrete", 0.3, 0.1))
        if p.level == 0:
            skinned(p, [at(0, -deep, z + h), at(a, -deep, z + h), at(a, d - deep, z + h), at(0, d - deep, z + h)], ("concrete", 0.3, 0.1))
            for u, way in ((0.001, 1), (a - 0.001, -1)):
                o = [at(u, -deep, z), at(u, 0, z), at(u, 0, z + h), at(u, -deep, z + h)]
                skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], skin)
    for k in range(posts if p.level == 0 else 0):
        u = 0.006 + (a - 0.012) * k / (posts - 1)
        crate(p, u - 0.004, -deep - 0.003, u + 0.004, 0.004 - deep, -0.03, sh * storeys - 0.006, "concrete", at=at)


def flats(p, box, storeys, sh, wall, side, n, doors, skip=""):
    """Block of flats with windows on its two long sides, doors to the gallery on one; n: windows in a row."""
    L, top = p.level, storeys * sh
    foot, other = (0.0 if L == 0 else -0.03), {"f": "b", "l": "r", "b": "f", "r": "l"}[side]
    if L == 0:
        crate(p, *box, DEEP, 0.0, "concrete")
    for s in "frbl":
        if s in skip:
            continue
        at, a, _ = facing(box, s)
        if s in (side, other):
            for j in range(storeys):
                pane(p, at, 0, a, 0, sh * j if j else foot, sh * (j + 1), wall, n, j)
        else:
            flank(p, lambda u, v, w, at=at: at(v, u, w), 0, 0, a, foot, top, wall, True)
    for j in range(storeys):
        for k in range(1, doors + 1):
            picture(p, box, side, (2 * k - 1) / n, sh * j, 0.026, 0.047, cell("entries", (0, 3, 4, 1, 15, 3, 9, 4)[(k * 3 + j * 2) % 8], 16), 0.001)
    return top


def walk_up(p):
    """Four storeys of small flats round a yard: galleries on the yard side, a stair tower with the tank on it, a lower wing, washing on
    poles, a row of shops to the street and a shed full of bicycles."""
    L, sh = p.level, 0.062
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "concrete")
    slab_, wing = (-0.350, 0.190, 0.440, 0.370), (0.270, -0.400, 0.440, 0.190)
    screen_ = ("screen", 0.9, 0.0)
    top = flats(p, slab_, 4, sh, "sandrender", "f", 8, 4)
    flat_top(p, slab_, top, "sandrender", "screed", 0.012)
    low = flats(p, wing, 3, sh, "sandrender", "l", 6, 3, "b")
    flat_top(p, wing, low, "sandrender", "screed", 0.012)
    gallery(p, (-0.350, 0.190, 0.270, 0.370), "f", 4, sh, screen_, posts=6)
    gallery(p, (0.270, -0.400, 0.440, 0.154), "l", 3, sh, screen_, posts=5)
    # Stair tower, pierced blocks up its front, the big tank on top.
    tower = (-0.445, 0.120, -0.350, 0.330)
    high = top + 0.050
    if L == 0:
        crate(p, *tower, DEEP, 0.0, "concrete")
    walls(p, tower, 0.0 if L == 0 else -0.03, high, "cement", 1, blank="frbl")
    covered(p, [(tower[0], tower[1], high), (tower[2], tower[1], high), (tower[2], tower[3], high), (tower[0], tower[3], high)], "screed")
    for j in range(1, 5):
        picture(p, tower, "f", 0.5, sh * j + 0.004, 0.052, sh - 0.012 if j < 4 else 0.036, ("screen", 0.0625, 0.0), 0.002)
        if j < 4:
            window(p, tower, "l", 0.5, sh * j - 0.016, 5, 0.030, 0.034)
    door(p, tower, "f", 0.5, 10, 0.036, 0.052)
    if L == 0:
        for j in range(4):  # landings divide the screen
            crate(p, tower[0] + 0.016, tower[1] - 0.006, tower[2] - 0.016, tower[1], sh * (j + 1) - 0.003, sh * (j + 1) + 0.003, "concrete", "concrete", "b", under=SOFFIT)
    if L < 2:
        tank(p, -0.398, 0.225, high, "concrete", 0.034, 0.034)
    else:
        crate(p, -0.425, 0.195, -0.370, 0.255, high, high + 0.034, "concrete", "concrete")
    # Life on the outside: washing on poles, barred balconies, air conditioners.
    out, a, _ = facing(slab_, "b")
    for j in range(1, 4):
        for k in range(8):
            u = a * (k + 0.5) / 8
            if (k * 3 + j) % 6 == 0:
                cage(p, out, u - 0.036, u + 0.036, sh * j + 0.010, 0.042)
            elif (k + j * 2) % 3 != 0:
                pole(p, out, u + 0.036, sh * j + 0.050, k + j)
            else:
                cooler(p, out, u + 0.026, sh * j + 0.006)
    out, a, _ = facing(wing, "r")
    for j in range(1, 3):
        for k in range(6):
            u = a * (k + 0.5) / 6
            if (k + j * 2) % 4 == 0:
                cage(p, out, u - 0.038, u + 0.038, sh * j + 0.010, 0.042, 0.016)
            elif (k + j) % 2 == 0:
                cooler(p, out, u + 0.028, sh * j + 0.006)
    # Roofs.
    base = lambda u, v, w: (u, v, w)
    hut_on_roof(p, base, 0.060, 0.255, 0.200, 0.345, top, 0.042, "cement", "rust")
    hut_on_roof(p, base, 0.330, 0.060, 0.425, 0.170, low, 0.042, "sky", "tin")
    laundry(p, (-0.260, 0.270), (-0.120, 0.270), top, 0.036, 0)
    laundry(p, (0.355, -0.350), (0.355, -0.200), low, 0.036, 3)
    tank(p, 0.330, 0.290, top, "steel", 0.022, 0.036, 0.020 if L == 0 else 0.0)
    if L == 0:
        tank(p, 0.385, 0.290, top, "steel", 0.022, 0.036, 0.020)
        aerial(p, -0.040, 0.300, top, 0.060)
    # Shops of one storey along the street, a gate beside them.
    shops = (-0.440, -0.390, 0.060, -0.270)
    roof = block(p, shops, "redbrick", 2, "screed", "rl", 0.058, 0.012)
    for k, (kind, cloth) in enumerate((("open", 9), ("blue", None), ("open", 3), ("roller", 10))):
        f = (k + 0.5) / 4
        picture(p, shops, "f", f, 0.0, 0.105, 0.048, cell(*SHOPS[kind]))
        if cloth:
            awning(p, shops, "f", f - 0.115, f + 0.115, 0.058, 0.040, cloth, False)
    planter(p, base, -0.420, -0.250, -0.300, roof, 0.020)
    if L < 2:
        laundry(p, (-0.180, -0.330), (0.030, -0.330), roof, 0.036, 5)
    for j in range(1, 4):  # the blind ends get a window each floor
        window(p, slab_, "r", 0.5, sh * j + 0.020, 6, 0.036, 0.028)
        if j < 3 and L == 0:
            window(p, wing, "f", 0.5, sh * j + 0.020, 6, 0.036, 0.028)
    # The yard: bicycles under a tin roof, trees.
    leanto(p, (-0.430, -0.225, -0.345, 0.075), "r", 0.036, 0.046, None, "tin", open=True)
    if L == 0:
        for y in (-0.221, 0.071):
            rod(p, (-0.426, y, -0.03), (-0.426, y, 0.046), 0.008, "wood")
        for k in range(6):
            bicycle(p, -0.362, -0.200 + k * 0.049, (3, 1, 8, 2)[k % 4])
    tree(p, 0.120, -0.130, 0.075, 1)
    tree(p, -0.190, -0.080, 0.068, 2)
    car(p, 0.150, -0.330, 8, 2)


def bicycle(p, x, y, k):
    """Two thin wheels and a frame, all flat, along x."""
    at = stand(x, y, 90)
    for v in (-0.013, 0.013):
        for s in (0.0008, -0.0008):
            wheel(p, at, s, v, 0.0085, 0)
    for u, v in ((0.0006, 0.009), (-0.0006, -0.009)):
        skinned(p, [at(u, -v, 0.010), at(u, v, 0.010), at(u, v, 0.021), at(u, -v, 0.021)], coat(k))


def build(variant):
    """Homes of a middling family in an East or Southeast Asian town: shophouses, or a flat in a walk-up block."""
    def one(sheet, level):
        p = Part(sheet, level)
        (shophouses, walk_up)[variant - 1](p)
        return p.done()
    return one
