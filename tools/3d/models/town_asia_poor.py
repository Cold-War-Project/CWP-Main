"""The models town_asia_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.town_asia_mid import bicycle, pane, pole
from models.village_asia_poor import canoe

UNDER = ("wood", 0.1, 0.2)
WATER = ("coats", 0.030, 11.25 / 16, (0.82, 0.98))  # olive paint, the lower part, stands in for foul water
TARP = cell("cloth", 12, 16)


# ---------------------------------------------------------------- pieces

def skin_of(p, wall, long, high):
    """Skin of a wall without windows: a bare wall of the sheet, sheet iron, matting or planks."""
    if wall in p.sheet.walls:
        return plain(p, wall, long, high)
    return cover_skin(p, wall, long, high, long * 3) if wall in p.sheet.covers else (wall, min(long * 1.4, 0.9), long * 5 % 1)


def shack(p, x, y, turn, wide, deep, floors, cover, rise=0.018, fall="b", lean=(0.0, 0.0), z=0.0, door=9, minor=False, light=9, hide=""):
    """Home put together from what there was. x, y: middle of its front. floors: (wall, high, jut) each, jut being how far the front
    hangs over the ground line. fall: the low side of the roof, f or b, or u and v for a ridge along or across the front. lean: shift for
    each unit of height. minor: gone at level 2. hide: walls (r, b, l) of the lowest floor that neighbours cover, left out from further away; capitals:
    covered to the eaves, left out at level 2 too. Returns its frame, the height of its eaves and spot(s, t, lift) on its (front) slope."""
    base, L, h = stand(x, y, turn), p.level, wide / 2

    def at(u, v, w):
        return base(u + lean[0] * max(w, 0), v + lean[1] * max(w, 0), w)

    top = z + sum(f[1] for f in floors)
    if L == 2:
        if minor:
            return at, top, None
        floors = [(floors[-1][0], top - z, 0.0)]  # one picture for the whole height
    low = z
    for j, (wall, high, jut) in enumerate(floors):
        last, foot = j == len(floors) - 1, -0.03 if j == 0 and z == 0 else low
        ends = {"b": (rise, 0), "f": (0, rise)}.get(fall, (0, 0)) if last else (0, 0)
        o = [(-h, -jut, ends[0]), (h, -jut, ends[0]), (h, deep, ends[1]), (-h, deep, ends[1])]
        up = low + high
        for i in range(4):
            if L == 1 and j == 0 and "frbl"[i] in hide.lower() or L == 2 and "FRBL"[i] in hide:
                continue
            (a, b, e), (c, d, f) = o[i], o[(i + 1) % 4]
            long = wide if i % 2 == 0 else deep + jut
            if wall in p.sheet.walls and i % 2 == 0:
                strip, first, count, _ = p.sheet.walls[wall]
                n = min(max(1, round(long / 0.066)), count)
                skin = (strip, n / 16, (first + (j + i + round(x * 40)) % (count - n + 1)) / 16)
            else:
                skin = skin_of(p, wall, long, high)
            skinned(p, [at(a, b, foot), at(c, d, foot), at(c, d, up + f), at(a, b, up + e)], sunk(skin, foot, high))
        if jut and L == 0:
            skinned(p, [at(-h, 0, low), at(h, 0, low), at(h, -jut, low), at(-h, -jut, low)], UNDER)
        if j and jut < floors[j - 1][2] and L < 2:  # a smaller room leaves a terrace in front of it
            out = floors[j - 1][2]
            skinned(p, [at(-h, -out, low), at(h, -out, low), at(h, -jut, low), at(-h, -jut, low)], ("wood", 0.12, 0.3))
        # Openings: walls of the sheet bring their windows along, tin and matting do not.
        if j == 0 and door is not None and L < 2:
            u = (-0.25 if round(x * 100) % 2 else 0.25) * wide
            skinned(p, [at(u - 0.015, -jut - 0.003, low), at(u + 0.015, -jut - 0.003, low), at(u + 0.015, -jut - 0.003, low + 0.045), at(u - 0.015, -jut - 0.003, low + 0.045)],
                    cell("entries", door, 16))
        if wall not in p.sheet.walls:
            both = ((-jut - 0.003, 1), (deep + 0.003, -1)) if L == 0 else ((-jut - 0.003, 1),) if L == 1 and j else ()
            for v, way in both:
                for f in (-0.25, 0.25) if j else (0.25 if round(x * 100) % 2 else -0.25,):
                    u, w = f * wide, high * 0.36
                    skinned(p, [at(u - 0.016 * way, v, low + w), at(u + 0.016 * way, v, low + w), at(u + 0.016 * way, v, low + w + 0.022), at(u - 0.016 * way, v, low + w + 0.022)],
                            cell("panes", light if (f > 0) == (way > 0) else 10, 16))
        low = up
    # Roof.
    wall, _, jut = floors[-1]
    e = 0.010 if L < 2 else 0.003
    v0, v1, m = -jut - e, deep + e, (deep - jut) / 2
    if fall in "bf":
        zs = (top + rise, top) if fall == "b" else (top, top + rise)
        slopes = [[at(-h - e, v0, zs[0]), at(h + e, v0, zs[0]), at(h + e, v1, zs[1]), at(-h - e, v1, zs[1])]]
        if fall == "b":  # the picture runs down the slope
            slopes[0] = slopes[0][2:] + slopes[0][:2]
    elif fall == "u":
        slopes = [[at(-h - e, v0, top - 0.004), at(h + e, v0, top - 0.004), at(h + e, m, top + rise), at(-h - e, m, top + rise)],
                  [at(h + e, v1, top - 0.004), at(-h - e, v1, top - 0.004), at(-h - e, m, top + rise), at(h + e, m, top + rise)]]
        ends = [at(h, -jut, top), at(h, deep, top), at(h, m, top + rise)], [at(-h, deep, top), at(-h, -jut, top), at(-h, m, top + rise)]
    else:
        slopes = [[at(h + e, v0, top - 0.004), at(h + e, v1, top - 0.004), at(0, v1, top + rise), at(0, v0, top + rise)],
                  [at(-h - e, v1, top - 0.004), at(-h - e, v0, top - 0.004), at(0, v0, top + rise), at(0, v1, top + rise)]]
        ends = [at(-h, -jut, top), at(h, -jut, top), at(0, -jut, top + rise)], [at(h, deep, top), at(-h, deep, top), at(0, deep, top + rise)]
    if fall in "uv":
        for o in ends:
            strip, repeat, s, *rows = skin_of(p, wall, wide, 0.05)
            t0, t1 = rows[0] if rows else (0, 1)
            p.face(o, [p.sheet.uv(strip, *q) for q in ((s, t1), (s + repeat, t1), (s + repeat / 2, t0))])
    for o in slopes:
        covered(p, o, cover)
        if L == 0:
            skinned(p, [(q[0], q[1], q[2] - 0.0014) for q in (o[1], o[0], o[3], o[2])], UNDER)
    q = [np.array(c) for c in slopes[0]]

    def spot(s, t, lift=0.0):
        c = (q[0] * (1 - s) + q[1] * s) * (1 - t) + (q[3] * (1 - s) + q[2] * s) * t
        return c[0], c[1], c[2] + lift
    return at, top, spot


def sink(p):
    """Runs the walls down into the slope of a hill, close up too. The ground is laid after it: its banks must not run on."""
    if p.level == 0:
        p.deepen(DEEP)


def mend(p, spot, s0, t0, s1, t1, cover):
    """A newer sheet, or a tarpaulin, laid over part of a roof."""
    if p.level == 2:
        return
    o = [spot(s0, t0, 0.0022), spot(s1, t0, 0.0022), spot(s1, t1, 0.0022), spot(s0, t1, 0.0022)]
    covered(p, o, cover) if isinstance(cover, str) else skinned(p, o, cover)


def weights(p, spot, places):
    """Stones and old tyres that keep the tin from flying off."""
    for k, (s, t) in enumerate(places if p.level == 0 else ()):
        x, y, z = spot(s, t)
        crate(p, -0.005, -0.004, 0.005, 0.004, -0.003, 0.0055, ("concrete", 0.02, 0.1 * k), ("concrete", 0.02, 0.2), at=stand(x, y, k * 37, z))


def batten(p, spot, t):
    """Plank nailed across a roof."""
    if p.level == 0:
        rod(p, spot(0.02, t, 0.002), spot(0.98, t, 0.002), 0.006, "wood")


def perch(p, at, u0, u1, v, deep, z, posts=True, skin=("rail", 0.12, 0.0)):
    """Wooden balcony on poles in front of an upper floor."""
    if p.level == 2:
        return
    a, b, out = at(u0, v, z)[:2], at(u1, v, z)[:2], v - deep
    crate(p, u0, out, u1, v, z - 0.005, z, "wood", "wood", "b", at, UNDER if p.level == 0 else None)
    for d in (0.0, 0.0012):
        o = [at(u0, out + d, z), at(u1, out + d, z), at(u1, out + d, z + 0.022), at(u0, out + d, z + 0.022)]
        skinned(p, o if not d else [o[1], o[0], o[3], o[2]], skin)
    if p.level == 0:
        for u in (u0 + 0.003, u1 - 0.003):
            rod(p, at(u, out + 0.004, -0.03 if posts else z), at(u, out + 0.004, z + 0.024), 0.006, "wood")


def jars(p, places, r=0.010):
    """Glazed water jars at a door."""
    if p.level == 0:
        for x, y in places:
            lathe(p, x, y, [(r * 0.7, -0.01), (r, 0.014), (r * 0.65, 0.024)], 5, "coats", 0.05, 13.1 / 16, cap="coats")


def pole_and_wires(p, x, y, high, ends):
    if p.level:
        return
    rod(p, (x, y, -0.03), (x, y, high), 0.008, "wood")
    rod(p, (x - 0.020, y, high - 0.012), (x + 0.020, y, high - 0.012), 0.005, "wood")
    for q in ends:
        a = np.array((x, y, high - 0.010))
        b = np.array(q)
        pipe(p, [a, (a + b) / 2 - (0, 0, 0.012), b], 0.0011, 3, "bark")


def briquettes(p, x, y, turn, long=0.034, high=0.016):
    """Pressed coal, stacked against a wall, with a board on it."""
    if p.level < 2:
        crate(p, -long / 2, -0.008, long / 2, 0.008, -0.01, high, coat(6), "wood", at=stand(x, y, turn))


# ---------------------------------------------------------------- 01: shanties on a canal

def canal_lane(p):
    """Two-storey shanties of board, tin and matting in three crooked rows: over a canal with its plank walk, along the lane
    behind, and back to back with that; a few low huts on the other bank."""
    L = p.level
    # Along the water, the upper floors over the walk.
    a1, t1, r1 = shack(p, -0.350, -0.140, 3, 0.142, 0.150, [("timber", 0.056, 0), ("rust", 0.052, 0.026)], "rust", 0.020, "b", (0.05, 0), door=10, hide="r")
    a2, t2, r2 = shack(p, -0.212, -0.145, -2, 0.130, 0.140, [("cement", 0.058, 0), ("timber", 0.056, 0.020)], "tin", 0.036, "u", (-0.06, 0), door=2, hide="rL")
    a3, t3, r3 = shack(p, -0.078, -0.135, 5, 0.112, 0.120, [("mats", 0.056, 0)], "rust", 0.020, "f", door=9)
    a4, t4, r4 = shack(p, 0.062, -0.145, -2, 0.140, 0.150, [("timber", 0.056, 0), ("sky", 0.056, 0.030), ("tin", 0.046, 0.006)], "rust", 0.020, "b", (0.05, 0), door=3, hide="r")
    a5, t5, r5 = shack(p, 0.208, -0.140, 4, 0.122, 0.140, [("redbrick", 0.056, 0), ("colonial", 0.052, 0.022)], "tin", 0.022, "f", (0.07, 0), door=4, hide="rl")
    a6, t6, r6 = shack(p, 0.350, -0.142, -3, 0.140, 0.150, [("tin", 0.054, 0), ("mats", 0.050, 0.016)], "thatch", 0.040, "v", (-0.04, 0), door=9, hide="L")
    # The lane, looking to the front.
    b1, u1, s1 = shack(p, -0.334, 0.085, -3, 0.165, 0.145, [("timber", 0.056, 0), ("ochre", 0.054, 0.018)], "tin", 0.022, "b", (-0.03, 0), door=6, hide="rB")
    b2, u2, s2 = shack(p, -0.182, 0.095, 4, 0.140, 0.130, [("rust", 0.054, 0), ("sky", 0.050, 0.020)], "rust", 0.034, "v", (0.06, 0), door=10, hide="RbL")
    b3, u3, s3 = shack(p, -0.020, 0.085, -2, 0.165, 0.140, [("cement", 0.058, 0), ("tin", 0.050, 0.016), ("mats", 0.040, -0.030)], "tin", 0.018, "f", (0.03, 0), door=1, hide="rbl")
    b4, u4, s4 = shack(p, 0.148, 0.100, 5, 0.140, 0.120, [("timber", 0.058, 0)], "rust", 0.020, "f", door=3, minor=True)
    b5, u5, s5 = shack(p, 0.320, 0.085, -4, 0.175, 0.145, [("greybrick", 0.056, 0), ("timber", 0.056, 0.020)], "kawara", 0.044, "u", (-0.03, 0), door=6, hide="Bl")
    # Backs to the lane houses, fronts to the next street.
    c1, v1, q1 = shack(p, -0.346, 0.410, 177, 0.150, 0.175, [("cement", 0.058, 0), ("tin", 0.048, 0.016)], "rust", 0.020, "f", (0.04, 0), door=5, hide="bl")
    c2, v2, q2 = shack(p, -0.195, 0.415, 182, 0.150, 0.180, [("timber", 0.058, 0), ("rust", 0.050, 0.018)], "tin", 0.036, "u", (-0.05, 0), door=10, hide="RBl")
    c3, v3, q3 = shack(p, -0.030, 0.405, 176, 0.150, 0.165, [("mats", 0.058, 0)], "tin", 0.022, "b", door=9)
    c4, v4, q4 = shack(p, 0.140, 0.412, 183, 0.165, 0.180, [("redbrick", 0.058, 0), ("limewash", 0.054, 0.020)], "rust", 0.022, "b", (0.04, 0), door=4, hide="rbl")
    c5, v5, q5 = shack(p, 0.326, 0.408, 178, 0.180, 0.170, [("tin", 0.056, 0), ("timber", 0.054, 0.016)], "tin", 0.034, "v", (-0.04, 0), door=3, hide="Rb")
    # The far bank: a food stall and huts with their backs to the water.
    d1, w1, h1 = shack(p, -0.335, -0.418, 3, 0.150, 0.080, [("tin", 0.050, 0)], "rust", 0.014, "b", door=None)
    d2, w2, h2 = shack(p, -0.195, -0.416, -5, 0.100, 0.075, [("mats", 0.046, 0)], "tin", 0.012, "f", door=9, minor=True)
    d3, w3, h3 = shack(p, 0.312, -0.416, -3, 0.180, 0.085, [("ochre", 0.054, 0)], "tin", 0.016, "b", door=3)
    if L < 2:  # the stall, open and lit, under its cloth
        skinned(p, [d1(-0.060, -0.003, 0.004), d1(0.060, -0.003, 0.004), d1(0.060, -0.003, 0.046), d1(-0.060, -0.003, 0.046)], cell("wide", 4, 8))
        o = [d1(-0.068, -0.026, 0.044), d1(0.068, -0.026, 0.044), d1(0.068, 0.0, 0.058), d1(-0.068, 0.0, 0.058)]
        slab(p, o, cell("cloth", 9, 16)) if L == 0 else skinned(p, o, cell("cloth", 9, 16))

    # Roofs: newer sheets, tarpaulins, planks and stones.
    mend(p, r1, 0.10, 0.25, 0.55, 1.0, "tin")
    mend(p, r4, 0.45, 0.0, 0.98, 0.62, "tin")
    mend(p, s1, 0.05, 0.1, 0.42, 0.8, "rust")
    mend(p, s4, 0.30, 0.15, 0.90, 0.85, TARP)
    mend(p, q1, 0.50, 0.0, 0.95, 0.7, "tin")
    mend(p, q4, 0.10, 0.2, 0.45, 0.9, "tin")
    if L == 0:
        mend(p, q3, 0.05, 0.2, 0.50, 1.0, "rust")
        mend(p, r3, 0.55, 0.1, 0.95, 0.9, ("mats", 0.05, 0.1))
    for spot, places in ((r1, ((0.75, 0.3), (0.3, 0.6))), (r5, ((0.25, 0.3), (0.7, 0.55))), (s3, ((0.2, 0.4), (0.8, 0.3))), (q1, ((0.2, 0.3),)), (q4, ((0.7, 0.4), (0.8, 0.8)))):
        weights(p, spot, places)
    for spot, t in ((r4, 0.8), (r3, 0.5), (s4, 0.08), (q3, 0.12), (h3, 0.5)):
        batten(p, spot, t)

    # Plank walk over the water, each family's piece at its own height, on poles.
    x, k = -0.440, 0
    for long in (0.150, 0.125, 0.140, 0.120, 0.150, 0.110, 0.085) if L == 0 else (0.275, 0.260, 0.345) if L == 1 else (0.880,):
        z, y = 0.022 + 0.004 * (k % 3), -0.208 + 0.006 * (k * 2 % 3)
        crate(p, x + 0.002, y, x + long, -0.142, z - 0.006 if L < 2 else -0.01, z, "wood", ("wood", long * 1.6, k * 0.23), "b" if L < 2 else "brl")
        if L == 0:
            rod(p, (x + 0.012, y + 0.004, -0.03), (x + 0.012, y + 0.004, z + (0.026 if k % 2 else 0.0)), 0.007, "wood")
        x, k = x + long, k + 1
    # Footbridge: a hump of planks.
    if L < 2:
        ys, zs = (-0.352, -0.300, -0.245, -0.200), (0.008, 0.040, 0.040, 0.024)
        for i in range(3):
            slab(p, [(0.128, ys[i], zs[i]), (0.160, ys[i], zs[i]), (0.160, ys[i + 1], zs[i + 1]), (0.128, ys[i + 1], zs[i + 1])], ("wood", 0.05, i * 0.3))
        for u in (0.129, 0.159) if L == 0 else ():
            pipe(p, [(u, y, z + 0.022) for y, z in zip(ys, zs)], 0.0022, 3, "wood")
            for y, z in list(zip(ys, zs))[1:3]:
                rod(p, (u, y, -0.02), (u, y, z + 0.022), 0.006, "wood")
    # Boats: one roofed with matting, somebody's home, and a dug-out.
    with grown(p, (-0.060, -0.285), f=1.55):
        canoe(p, -0.060, -0.285, 84)
    if L < 2:
        at = stand(-0.060, -0.285, 84)
        ring = [(-0.017, 0.022), (-0.011, 0.042), (0.011, 0.042), (0.017, 0.022)]
        for (a, b), (c, d) in zip(ring, ring[1:]):
            o = [at(a, 0.035, b), at(a, -0.030, b), at(c, -0.030, d), at(c, 0.035, d)]
            (slab if L == 0 else skinned)(p, o, ("mats", 0.06, 0.2))
    if L == 0:
        with grown(p, (0.300, -0.270), f=1.1):
            canoe(p, 0.300, -0.270, 97)
    # Privy on poles over the water.
    if L == 0:
        outhouse(p, -0.255, -0.318, 0, "timber", "rust")

    # Balconies, washing on poles and lines, jars, and one pole with everybody's wires.
    for at, wide_ in ((b1, 0.070), (b5, 0.075)) if L == 0 else ():
        perch(p, at, -wide_, wide_, -0.018, 0.026, 0.058)
    perch(p, c4, -0.070, 0.070, -0.020, 0.024, 0.060)
    for at, u, z, k in ((a1, 0.050, 0.098, 0), (a2, -0.045, 0.106, 1), (a4, 0.050, 0.104, 2), (a5, -0.040, 0.100, 3), (a6, 0.045, 0.096, 5)):
        pole(p, lambda a, b, c, at=at, u=u: at(2 * u - a, b - 0.026, c), u, z, k)  # mirrored: its cloths face outwards then
    if L == 0:
        laundry(p, (0.095, 0.045), (0.230, 0.050), 0.006, 0.046, 1)
        laundry(p, (-0.030, 0.255), (0.090, 0.250), 0.052, 0.030, 4)
    jars(p, ((-0.118, 0.062), (0.400, 0.055), (-0.262, 0.432)))
    woodpile(p, (0.225, 0.080, 0.262 - 0.015, 0.105), 0.034)
    pole_and_wires(p, 0.228, 0.030, 0.215, [a4(0.0, 0.10, t4 + 0.010), a6(0.0, 0.02, t6 + 0.036), b5(0.0, 0.05, u5 + 0.040), b3(0.0, 0.02, u3), c4(0.0, 0.15, v4 + 0.006)])
    aerial(p, *a2(0.030, 0.060, t2 + 0.030), 0.050)
    aerial(p, *c5(0.0, 0.080, v5 + 0.030), 0.050)
    palm_tree(p, 0.020, -0.400, 0.150, 0.075)
    tree(p, 0.120, -0.405, 0.042, 1)
    sink(p)
    # Banks and foul water. The banks slope into it by themselves.
    patch(p, [(-0.425, -0.135), (0.425, -0.135), (0.425, 0.425), (-0.425, 0.425)], "earth", 0.006, far=True)
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, -0.345), (-0.425, -0.345)], "earth", 0.006, far=True)
    skinned(p, [(-0.440, -0.355, 0.001), (0.440, -0.355, 0.001), (0.440, -0.125, 0.001), (-0.440, -0.125, 0.001)], WATER)


# ---------------------------------------------------------------- 02: the crowded courtyard

def crowded_court(p):
    """Grey courtyard house of a family long gone: a household in every room, their kitchens and sheds in the court, the north-east
    corner rebuilt with a cement room on top."""
    L = p.level
    foot = -0.03

    def wing(box, high, up, front, turn=False, wall="greybrick", lattice="timber", grand=False):
        """Range under one tiled roof, its lattice front to the court."""
        walls(p, box, foot, high, wall, blank="frbl".replace(front, ""), skip=front)
        walls(p, box, foot, high, lattice, skip="frbl".replace(front, ""))
        (sweeping if grand else gable_roof)(p, box, high, high + up, "kawara", wall, turn, 0.014)
        if L < 2 and not grand:  # the plastered ridge
            m = (box[0] + box[2]) / 2 if turn else (box[1] + box[3]) / 2
            b = (m - 0.004, box[1] - 0.012, m + 0.004, box[3] + 0.012) if turn else (box[0] - 0.012, m - 0.004, box[2] + 0.012, m + 0.004)
            crate(p, *b, high + up - 0.005, high + up + 0.005, ("concrete", 0.3, 0.1), ("concrete", 0.3, 0.1), "" if L == 0 else "fb" if turn else "rl")

    north, west, east = (-0.235, 0.235, 0.235, 0.390), (-0.425, -0.215, -0.290, 0.195), (0.290, -0.215, 0.425, 0.195)
    wing(north, 0.074, 0.064, "f", grand=True)
    wing(west, 0.060, 0.050, "r", True)
    wing(east, 0.060, 0.050, "l", True)
    wing((-0.425, 0.255, -0.240, 0.380), 0.058, 0.044, "f", lattice="greybrick")
    south = (-0.425, -0.415, 0.150, -0.295)
    wing(south, 0.058, 0.044, "b")
    for k, f in enumerate((0.14, 0.38, 0.62, 0.86)):  # holes knocked through to the street
        window(p, south, "f", f, 0.022, (0, 6, 7, 0)[k], 0.030, 0.026)
    door(p, south, "f", 0.50, 3)
    for box, side, places in ((west, "l", (0.16, 0.42, 0.80)), (east, "r", (0.22, 0.55, 0.84)), (north, "b", (0.15, 0.42, 0.74))) if L == 0 else ():
        for k, f in enumerate(places):
            window(p, box, side, f, 0.028, (10, 7, 0)[k], 0.026, 0.022)
    gate = (0.155, -0.420, 0.250, -0.290)
    walls(p, gate, foot, 0.074, "greybrick", blank="frbl")
    gable_roof(p, gate, 0.074, 0.124, "kawara", "greybrick", lip=0.014)
    picture(p, gate, "f", 0.5, 0.0, 0.052, 0.062, cell("entries", 6, 16))
    picture(p, gate, "b", 0.5, 0.0, 0.050, 0.058, cell("entries", 9, 16))
    wing((0.255, -0.415, 0.425, -0.295), 0.056, 0.040, "f", lattice="redbrick")
    # The rebuilt corner.
    corner = (0.245, 0.235, 0.425, 0.390)
    roof = block(p, corner, "redbrick", 1, "screed", "r", 0.066, 0.010)
    room = (0.285, 0.265, 0.425, 0.385)
    walls(p, room, roof, roof + 0.058, "cement", 1, "b")
    x0, y0, x1, y1 = room
    top = roof + 0.058
    e = 0.010
    crate(p, x0 - e, y0 - e, x1 + e, y1 + e, top, top + 0.007, "concrete", ("flat", 0.10, 0.05), under=UNDER if L == 0 else None)
    picture(p, room, "f", 0.22, roof, 0.028, 0.046, cell("entries", 4, 16))
    tank(p, x1 - 0.030, y1 - 0.034, top + 0.007, "black", 0.017, 0.028)
    aerial(p, x0 + 0.030, y0 + 0.030, top + 0.007, 0.055)
    if L == 0:  # iron stair up to it
        slab(p, [(0.258, 0.120, 0.0), (0.282, 0.120, 0.0), (0.282, 0.238, roof), (0.258, 0.238, roof)], ("wood", 0.04, 0.2))
        for u in (0.258, 0.282):
            rod(p, (u, 0.120, 0.022), (u, 0.238, roof + 0.022), 0.004, "steel")
    # What the families have put into the court.
    sheds = (  # x, y, turn, wide, deep, wall, high, roof, rise, fall, door, small
        (-0.160, 0.130, 2, 0.120, 0.100, "redbrick", 0.046, "tin", 0.016, "f", 3, False),
        (0.030, 0.150, -2, 0.095, 0.080, "wood", 0.044, "rust", 0.014, "f", 2, True),
        (0.180, 0.140, 3, 0.110, 0.090, "cement", 0.048, "screed", 0.008, "f", 0, False),
        (-0.190, 0.050, 90, 0.110, 0.095, "infill", 0.046, "rust", 0.016, "f", 1, False),
        (-0.180, -0.075, 86, 0.095, 0.105, "tin", 0.042, "tin", 0.014, "f", 2, True),
        (0.190, 0.010, -92, 0.120, 0.095, "redbrick", 0.046, "rust", 0.016, "f", 4, False),
        (0.200, -0.125, -87, 0.110, 0.085, "greybrick", 0.044, "tin", 0.014, "f", 3, True),
        (-0.215, -0.205, 180, 0.120, 0.088, "cement", 0.046, "tin", 0.016, "f", 1, True),
        (-0.070, -0.195, 183, 0.130, 0.095, "redbrick", 0.050, "screed", 0.008, "f", 3, False),
        (0.070, -0.215, 177, 0.090, 0.078, "wood", 0.042, "rust", 0.012, "f", 2, True),
        (-0.050, -0.060, 8, 0.100, 0.095, "redbrick", 0.048, "tin", 0.030, "v", 4, False),
        (0.062, 0.035, 80, 0.095, 0.080, "timber", 0.044, "rust", 0.014, "b", None, True))
    spots = []
    for x, y, turn, wide_, deep, wall, high, cover, rise, fall, k, small in sheds:
        spots.append(shack(p, x, y, turn, wide_, deep, [(wall, high, 0)], cover, rise, fall, door=k, minor=small, light=0))
    mend(p, spots[0][2], 0.50, 0.05, 0.95, 0.8, "rust")
    mend(p, spots[3][2], 0.08, 0.2, 0.60, 0.95, TARP)
    mend(p, spots[6][2], 0.35, 0.1, 0.80, 0.9, "rust")
    mend(p, spots[7][2], 0.10, 0.0, 0.45, 0.8, cell("cloth", 11, 16))
    for i, places in ((0, ((0.2, 0.3), (0.3, 0.7))), (4, ((0.25, 0.4), (0.7, 0.6))), (5, ((0.2, 0.5), (0.75, 0.3), (0.6, 0.8))), (6, ((0.15, 0.6),)), (1, ((0.5, 0.5),))):
        weights(p, spots[i][2], places)
    # Old roofs, patched where they leaked.
    for box, f0, f1, cover in ((west, 0.10, 0.34, TARP), (east, 0.52, 0.80, "tin")) if L < 2 else ():
        x0, y0, x1, y1 = box
        m, a, b = (x0 + x1) / 2, y0 + (y1 - y0) * f0, y0 + (y1 - y0) * f1
        for s in (1, -1):
            u, z = m + s * (x1 - x0) * 0.40, 0.110 - 0.050 * 0.80 + 0.002
            o = [(u, a, z), (u, b, z), (m + s * 0.005, b, 0.1105), (m + s * 0.005, a, 0.1105)]
            o = o if s > 0 else [o[1], o[0], o[3], o[2]]
            covered(p, o, cover) if isinstance(cover, str) else skinned(p, o, cover)
    # Stove pipes and chimneys, coal, bicycles, washing, the old tree.
    stack(p, -0.330, 0.317, 0.09, 0.128, "greybrick", 0.009)
    stack(p, -0.130, -0.355, 0.09, 0.126, "greybrick", 0.009)
    stack(p, 0.357, -0.060, 0.10, 0.134, "redbrick", 0.008)
    for x, y, z in ((-0.095, 0.128, 0.030), (0.120, 0.137, 0.030), (0.186, 0.060, 0.030), (-0.010, -0.190, 0.030)) if L == 0 else ():
        pipe(p, [(x, y + 0.004, z), (x, y - 0.010, z), (x, y - 0.010, z + 0.046)], 0.0028, 3, "steel")
    for x, y, turn in ((-0.085, 0.112, 0), (0.100, 0.124, 0), (0.176, -0.045, 90), (-0.168, 0.105, 90), (-0.300, -0.426, 0), (0.300, -0.426, 0)):
        briquettes(p, x, y, turn)
    tree(p, 0.090, -0.050, 0.074, 2)
    laundry(p, (-0.110, 0.080), (0.040, 0.095), 0.0, 0.052, 1)
    laundry(p, (0.268, 0.258), (0.268, 0.375), roof, 0.036, 3)
    if L == 0:
        bicycle(p, 0.130, -0.170, 6)
        bicycle(p, -0.120, -0.150, 1)
        bicycle(p, 0.275, -0.434, 2)
        jars(p, ((-0.020, 0.140), (0.150, 0.075)))
        aerial(p, -0.357, 0.050, 0.108, 0.060)
        aerial(p, 0.357, 0.120, 0.108, 0.050)
        aerial(p, -0.300, -0.355, 0.100, 0.055)
    pole_and_wires(p, 0.438, -0.432, 0.190, [(0.357, -0.215, 0.110), (0.202, -0.355, 0.124), (-0.100, -0.355, 0.102)])
    coal_cart(p, 0.020, -0.446, 90)
    sink(p)
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "earth")


def coal_cart(p, x, y, turn):
    """Tricycle with the week's briquettes."""
    if p.level == 2:
        return
    at = stand(x, y, turn)
    crate(p, -0.013, 0.0, 0.013, 0.034, 0.012 if p.level == 0 else -0.01, 0.028, coat(6) if p.level == 0 else coat(3), coat(6), at=at)
    if p.level:
        return
    crate(p, -0.014, -0.002, 0.014, 0.036, 0.010, 0.016, coat(3), at=at)
    for u, v in ((-0.015, 0.018), (0.015, 0.018), (0.001, -0.026)):
        for d in (0.0006, -0.0006):
            wheel(p, at, u + d, v, 0.0085, 0)
    rod(p, at(0, 0, 0.014), at(0, -0.026, 0.018), 0.003, "steel")
    rod(p, at(-0.009, -0.020, 0.026), at(0.009, -0.020, 0.026), 0.003, "steel")


def build(variant):
    """Homes of the poor in East and Southeast Asian towns: shanties on a canal, or a courtyard house shared by a dozen families."""
    def one(sheet, level):
        p = Part(sheet, level)
        (canal_lane, crowded_court)[variant - 1](p)
        return p.done()
    return one
