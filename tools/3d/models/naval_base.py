"""The model naval_base, built by tools/3d/civic.py, which also paints its texture."""
from civic import *

HULL = ("hull", 0.4, 0.1, (0.0, 1.0))
SHIP, DECK = tone("ship"), tone("grey")


# ---------------------------------------------------------------- pieces

def patrol_boat(p, x, y, turn, z, s=1.0):
    """Fast patrol boat, bow to -u, keel z above the ground. About 190 triangles, 60 at level 1, 20 at level 2."""
    L, base = p.level, stand(x, y, turn, 0)
    at = lambda u, v, w: base(u * s, v * s, z + w * s)
    # Along the hull: place, half width at the deck, half width and height at the chine, height of the deck.
    ribs = [(-0.30, 0.004, 0.002, 0.050, 0.094), (-0.20, 0.044, 0.020, 0.026, 0.086), (-0.06, 0.060, 0.044, 0.020, 0.078), (0.28, 0.054, 0.046, 0.022, 0.070)]
    ribs = ribs if L < 2 else [ribs[0], ribs[2], ribs[3]]
    keel = [0.030, 0.004, 0.0, 0.006] if L < 2 else [0.030, 0.0, 0.006]
    uv = p.sheet.uv
    for (a, b, c, d, e), (f, g, h, i, j), k, m in zip(ribs, ribs[1:], keel, keel[1:]):
        for w in (1, -1):
            for quad, rows in (([(a, b, e), (f, g, j), (f, h, i), (a, c, d)], (0.0, 0.68)), ([(a, c, d), (f, h, i), (f, 0, m), (a, 0, k)], (0.70, 1.0))):
                points = [at(u, -v * w, q) for u, v, q in quad]
                uvs = [uv("hull", 0.4 * u, t) for (u, _, _), t in zip(quad, (rows[0], rows[0], rows[1], rows[1]))]
                p.face(points[::-1] if w == 1 else points, uvs[::-1] if w == 1 else uvs)
        p.face([at(a, -b, e), at(f, -g, j), at(f, g, j), at(a, b, e)], [uv("tones", DECK[2] + 0.001 * k_, 0.5) for k_ in range(4)])
    u, b, c, d, e = ribs[-1]
    p.face([at(u, -b, e), at(u, -c, d), at(u, 0, keel[-1]), at(u, c, d), at(u, b, e)], [uv("hull", 0.1 + t * 0.1, q) for t, q in ((0, 0), (0, 0.6), (0.2, 0.7), (0.4, 0.6), (0.4, 0))])

    def block(u0, u1, w, z0, z1, lean=0.0, side=SHIP):
        low = [(u0, -w), (u1, -w), (u1, w), (u0, w)]
        high = [(u0 + lean, -w * 0.88), (u1, -w * 0.88), (u1, w * 0.88), (u0 + lean, w * 0.88)]
        for k in range(4):
            n = (k + 1) % 4
            skinned(p, [at(*low[k], z0), at(*low[n], z0), at(*high[n], z1), at(*high[k], z1)], side)
        skinned(p, [at(*q, z1) for q in high], SHIP)

    block(-0.10, 0.10, 0.036, 0.068, 0.118, 0.030)
    if L == 2:
        return
    block(-0.050, 0.030, 0.028, 0.116, 0.146, 0.012, tone("glass"))
    skinned(p, [at(-0.042, -0.029, 0.152), at(0.036, -0.029, 0.152), at(0.036, 0.029, 0.152), at(-0.042, 0.029, 0.152)], tone("white"))
    girder(p, at(0.045, 0, 0.115), at(0.055, 0, 0.225), 0.016 * s, "truss")
    block(-0.190, -0.150, 0.017, 0.080, 0.106, 0.010)
    bar(p, at(-0.185, 0, 0.098), at(-0.245, 0, 0.108), 0.007, SHIP)
    if L:
        return
    skinned(p, [at(0.035, -0.035, 0.226), at(0.035, 0.035, 0.226), at(0.035, 0.035, 0.244), at(0.035, -0.035, 0.244)][::-1], ("mesh", 0.12, 0))
    skinned(p, [at(0.038, 0.035, 0.226), at(0.038, -0.035, 0.226), at(0.038, -0.035, 0.244), at(0.038, 0.035, 0.244)][::-1], ("mesh", 0.12, 0))
    lathe(p, *at(0.015, 0, 0)[:2], [(0.013, z + 0.147 * s), (0.014, z + 0.160 * s), (0, z + 0.176 * s)], 6, "plaster", 0.1)
    for v in (-0.040, 0.040):  # torpedo tubes, turned a little outwards
        spun(p, at(0.005, v * 1.25, 0.092), at(0.150, v, 0.088), [(0, 0.0), (0, 0.0105), (1, 0.0105), (1, 0)], 6, SHIP)
    block(0.200, 0.235, 0.014, 0.070, 0.094)
    bar(p, at(0.225, 0, 0.088), at(0.270, 0, 0.096), 0.006, SHIP)
    for v in (-1, 1):  # rails
        bar(p, at(-0.285, 0.010 * v, 0.108), at(-0.19, 0.046 * v, 0.103), 0.0035, tone("white"))
        for u, w in ((-0.27, 0.014), (-0.23, 0.030), (-0.19, 0.045)):
            bar(p, at(u, w * v, 0.085), at(u, w * v, 0.105), 0.003, tone("white"))


def helicopter(p, x, y, turn, body="white"):
    """Standing helicopter, nose to -y before the turn. About 90 triangles, 40 at level 1."""
    if p.level == 2:
        return
    at, skin, L = stand(x, y, turn, HIGH), tone(body), p.level
    spun(p, at(0, -0.085, 0.030), at(0, 0.055, 0.036), [(0, 0), (0.16, 0.017), (0.42, 0.026), (0.80, 0.022), (1, 0.010)][::1 + L], (6, 4)[L], skin)
    spun(p, at(0, 0.040, 0.040), at(0, 0.155, 0.046), [(0, 0.012), (1, 0.005), (1, 0)], (5, 3)[L], skin)
    for w in (1, -1):
        skinned(p, [at(0.002 * w, 0.140 * 1, 0.044), at(0.002 * w, 0.160, 0.044), at(0.002 * w, 0.172, 0.080), at(0.002 * w, 0.156, 0.080)][::w], tone("red"))
    for k in range(4 if L == 0 else 3):
        a = 2 * math.pi * k / (4 if L == 0 else 3) + 0.5
        c, s = math.cos(a), math.sin(a)
        skinned(p, [at(0.004 * s, -0.01 - 0.004 * c, 0.071), at(0.115 * c + 0.004 * s, -0.01 + 0.115 * s - 0.004 * c, 0.066), at(0.115 * c - 0.004 * s, -0.01 + 0.115 * s + 0.004 * c, 0.066), at(-0.004 * s, -0.01 + 0.004 * c, 0.071)], tone("dark"))
    if L:
        return
    crate(p, -0.013, -0.030, 0.013, 0.030, 0.052, 0.066, skin, tone("grey"), at=at)
    crate(p, -0.018, -0.070, 0.018, -0.045, 0.034, 0.047, tone("glass"), tone("glass"), at=at)
    for v in (-0.022, 0.022):
        bar(p, at(v, -0.055, 0.003), at(v, 0.045, 0.003), 0.004, tone("dark"))
        for w in (-0.03, 0.025):
            bar(p, at(v, w, 0.003), at(v * 0.6, w, 0.022), 0.004, tone("dark"))


def buoy(p, x, y, k, r=0.030):
    """Mooring or channel buoy ashore."""
    if p.level == 2:
        return
    skin = ("tones", 0.012, tone(("red", "green", "ochre", "red")[k % 4])[2], (0.2, 0.8))
    n = (8, 5)[p.level]
    lathe(p, x, y, [(r * 0.6, 0.0), (r, 0.012), (r, 0.036), (r * 0.45, 0.050)][p.level:], n, *skin[:3], rows=skin[3], cap="tones")
    if k % 2 == 0:
        lathe(p, x, y, [(r * 0.55, 0.048), (r * 0.18, 0.110), (0, 0.112)][::1 + p.level], 4, *skin[:3], rows=skin[3])
        if p.level == 0:
            lathe(p, x, y, [(0, 0.110), (0.007, 0.118), (0, 0.126)], 4, "tones", 0.004, tone("lamp")[2], (0.3, 0.7))
    elif p.level == 0:
        lathe(p, x, y, [(0.010, 0.048), (0.012, 0.060), (0, 0.062)], 5, "steel", 0.05)


def anchor(p, x, y, turn, s=1.0):
    if p.level:
        return
    at, w = stand(x, y, turn, LOW), 0.009 * s
    bar(p, at(0, -0.055 * s, 0.006), at(0, 0.055 * s, 0.012), w, tone("black"), 4, caps=True)
    bar(p, at(-0.022 * s, -0.040 * s, 0.008), at(0.022 * s, -0.040 * s, 0.008), w * 0.7, tone("black"), 4)
    for v in (-1, 1):
        bar(p, at(0, 0.055 * s, 0.010), at(0.036 * v * s, 0.030 * s, 0.014), w, tone("black"), 4, w * 1.8, True)


def scanner(p, x, y, z, turn, wide=0.17, high=0.075, tilt=0.35):
    """Large turning radar: a curved mesh reflector on a pedestal, its horn in front of it."""
    at, n = stand(x, y, turn, z), (6, 3, 1)[p.level]
    lathe(p, x, y, [(0.030, z), (0.022, z + 0.035)], (8, 5, 4)[p.level], *tone("ship")[:3], rows=(0.3, 0.7), cap="tones")

    def spot(k, up):
        f = 2 * k / n - 1
        return f * wide / 2 * (1 - 0.16 * (2 * up - 1) ** 2), -0.050 * f * f + 0.022 - tilt * high * (up - 0.5), 0.038 + high * up

    rows = (0.0, 0.5, 1.0) if p.level == 0 else (0.0, 1.0)
    for k in range(n):
        for a, b in zip(rows, rows[1:]):
            q = [spot(k, a), spot(k + 1, a), spot(k + 1, b), spot(k, b)]
            p.quad([at(*c) for c in q], "mesh", 0.25 / n, 0.25 * k / n, (1 - b, 1 - a))
            back = [(u, v + 0.004, w) for u, v, w in q]
            p.quad([at(*c) for c in (back[1], back[0], back[3], back[2])], "mesh", 0.25 / n, 0.25 * k / n, (1 - b, 1 - a))
    if p.level == 0:
        bar(p, at(0, 0.010, 0.034), at(0, -0.075, 0.050), 0.007, SHIP)
        crate(p, -0.014, -0.084, 0.014, -0.070, 0.046, 0.062, tone("dark"), tone("dark"), at=at, under=tone("dark"))
        for u in (-0.05, 0.05):
            bar(p, at(0, 0.012, 0.030), at(u, 0.020, 0.085), 0.006, SHIP)


def gantry(p, x0, x1, y0, y1, high):
    """Travelling gantry crane across x; its legs run on rails along y."""
    L, y = p.level, (y0 + y1) / 2
    for x in (x0, x1):
        if L < 2:
            skinned(p, [(x - 0.007, y0, MID), (x + 0.007, y0, MID), (x + 0.007, y1, MID), (x - 0.007, y1, MID)], tone("grey"))
        for v in (-0.055, 0.055):
            bar(p, (x, y + v, 0.0), (x, y + v * 0.45, high), 0.016, tone("yellow"), 4 if L == 0 else 3)
        crate(p, x - 0.012, y - 0.070, x + 0.012, y + 0.070, 0.004, 0.022, tone("ochre"), tone("ochre")) if L < 2 else None
    girder(p, (x0 - 0.05, y, high), (x1 + 0.05, y, high), 0.042, "lattice", wide=0.034)
    if L == 2:
        return
    x = x0 + (x1 - x0) * 0.42
    crate(p, x - 0.024, y - 0.028, x + 0.024, y + 0.028, high + 0.018, high + 0.045, tone("ochre"), tone("grey"))
    if L == 0:
        for end in (x0 - 0.05, x1 + 0.05):  # end plates
            crate(p, end - 0.004, y - 0.019, end + 0.004, y + 0.019, high - 0.023, high + 0.023, tone("yellow"), tone("yellow"))
        crate(p, x0 + 0.020, y - 0.045, x0 + 0.055, y - 0.018, high - 0.055, high - 0.020, tone("glass"), tone("yellow"), under=tone("yellow"))
        bar(p, (x, y, high - 0.10), (x, y, high - 0.02), 0.004, tone("dark"))
        crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, high - 0.115, high - 0.098, tone("yellow"), tone("yellow"), under=tone("yellow"))


# ---------------------------------------------------------------- the base

def grounds(p):
    plot(p)
    floor(p, -EDGE, -0.17, EDGE, -0.03, "asphalt", MID, (0.52, 1.0), 0.14)
    floor(p, -0.11, -EDGE, 0.03, -0.17, "asphalt", MID, (0.52, 1.0), 0.14, True)
    floor(p, 0.08, -0.90, 0.90, -0.20, "concrete", MID, (0.1, 0.9), 0.23)
    if p.level < 2:
        floor(p, -0.89, -0.89, -0.15, -0.21, "grass", MID)
        floor(p, -0.89, 0.60, -0.40, 0.89, "grass", MID)
    if p.level < 2:
        p.disc(-0.55, -0.55, HIGH, 0.235, 2, (16, 10)[p.level])
    marks(p, -0.80, -0.02, -0.18, 0.045, 11, 0.005)


def headquarters(p):
    L, x0, x1, y0, y1, top = p.level, -0.84, -0.24, 0.10, 0.31, 0.34
    p.box(x0, y0, x1, y1, -0.03, top, "naval", storeys=4 if L < 2 else 2)
    if L < 2:
        flat_roof(p, x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, top, "plaster", 0.026)
    else:
        flat_roof(p, x0, y0, x1, y1, top)
    # Low wing behind.
    p.box(-0.80, 0.31, -0.56, 0.62, -0.03, 0.17, "naval", storeys=2 if L < 2 else 1)
    flat_roof(p, -0.81, 0.31, -0.55, 0.63, 0.17, "plaster")
    # Signal tower: a plain shaft, a glazed bridge with wings, the big radar on top.
    a, b, c, d, high = -0.25, -0.09, 0.12, 0.29, 0.60
    p.box(a, c, b, d, -0.03, high, "plaster", storeys=(4, 2, 1)[L])
    if L < 2:
        for k in range(5):
            upright(p, (a + 0.055, c - 0.005), (b - 0.055, c - 0.005), 0.10 + 0.10 * k, 0.17 + 0.10 * k, tone("glass"))
            upright(p, (b + 0.005, c + 0.06), (b + 0.005, d - 0.06), 0.10 + 0.10 * k, 0.17 + 0.10 * k, tone("glass")) if L == 0 else None
    slab(p, a - 0.045, c - 0.045, b + 0.045, d + 0.045, high, high + 0.016, "plaster", "roof")
    o = [(a - 0.018, c - 0.018), (b + 0.018, c - 0.018), (b + 0.018, d + 0.018), (a - 0.018, d + 0.018)]
    q = [(a - 0.034, c - 0.034), (b + 0.034, c - 0.034), (b + 0.034, d + 0.034), (a - 0.034, d + 0.034)]
    for i in range(4):  # panes that lean outwards
        j = (i + 1) % 4
        p.quad([(*o[i], high + 0.016), (*o[j], high + 0.016), (*q[j], high + 0.078), (*q[i], high + 0.078)], "naval", 0.25, i * 0.25, (0.22, 0.66))
    z = high + 0.078
    slab(p, a - 0.045, c - 0.045, b + 0.045, d + 0.045, z, z + 0.018, "plaster", "roof")
    x, y = (a + b) / 2, (c + d) / 2
    lathe(p, x, y, [(0.040, z + 0.018), (0.026, z + 0.075)], (8, 6, 4)[L], "plaster", 0.3, cap="steel")
    scanner(p, x, y, z + 0.075, -32, 0.24, 0.095)
    if L == 0:
        e = [(a - 0.043, c - 0.043), (b + 0.043, c - 0.043), (b + 0.043, d + 0.043), (a - 0.043, d + 0.043)]
        for i in range(4):
            bar(p, (*e[i], high + 0.046), (*e[(i + 1) % 4], high + 0.046), 0.004, tone("white"))
            bar(p, (*e[i], high + 0.01), (*e[i], high + 0.048), 0.004, tone("white"))
        mast(p, b + 0.03, d + 0.03, z + 0.018, 0.17, 0.006, "white", ((0.5, 0.035), (0.75, 0.025)))
        mast(p, a - 0.03, c - 0.03, z + 0.018, 0.13, 0.005, "white")
    if L == 2:
        return
    # Entrance, roof gear.
    slab(p, -0.62, 0.030, -0.46, 0.10, 0.076, 0.088, "plaster")
    upright(p, (-0.60, 0.095), (-0.48, 0.095), 0.0, 0.074, cell("doors", 2, 8))
    dish(p, -0.76, 0.235, top + 0.026, 0.060, -1.9, 0.7)
    dish(p, -0.62, 0.240, top + 0.026, 0.044, -2.4, 0.5)
    fan(p, -0.51, 0.24, top, 0.055, 0.045, 0)
    fan(p, -0.43, 0.24, top, 0.055, 0.045, 1)
    fan(p, -0.68, 0.50, 0.17, 0.06, 0.05, 2)
    for x in (-0.80, -0.70, -0.56, -0.38, -0.32)[::1 + L]:  # whip aerials
        bar(p, (x, 0.14, top), (x + 0.02, 0.13, top + 0.20), 0.005, tone("white"), 3, 0.002)
    if L == 0:
        for x in (-0.605, -0.475):
            bar(p, (x, 0.042, 0), (x, 0.042, 0.078), 0.009, tone("white"), 4)
        crate(p, -0.70, 0.40, -0.62, 0.46, 0.17, 0.205, tone("sky"), ("mesh", 0.1, 0))


def stores(p):
    """Two sheds, the radome and the tanks behind."""
    L = p.level
    for k, x in enumerate((0.31, 0.70)):
        house(p, x, 0.47, 90, 0.66, 0.33, 0.150, 0.235, "clad", 1, "corr", "plaster")
        if L < 2:
            for j in range(2):
                a = x - 0.145 + 0.150 * j
                upright(p, (a, 0.135), (a + 0.14, 0.135), 0.0, 0.118, cell("doors", (1, 6, 5, 1)[2 * k + j], 8))
            upright(p, (x - 0.045, 0.134), (x + 0.045, 0.134), 0.150, 0.185, cell("doors", 4, 8))
        if L == 0:
            crate(p, x - 0.022, 0.22, x + 0.022, 0.72, 0.222, 0.258, ("clad", 0.5, 0, (0.1, 0.36)), "corr")
    x, y, r = -0.68, 0.76, 0.095
    lathe(p, x, y, [(r * 0.82, 0), (r * 0.82, 0.055), (r, 0.115), (r * 0.85, 0.175), (r * 0.45, 0.212), (0, 0.222)][:: 1 if L < 2 else 2] + ([(0, 0.222)] if L == 2 else []), (10, 7, 5)[L], "plaster", 1)
    for x in (-0.47, -0.36):  # fuel tanks
        lathe(p, x, 0.77, [(0.046, 0), (0.046, 0.085), (0, 0.098)], (10, 6, 4)[L], "silo", 1)
    if L == 0:
        bar(p, (-0.47, 0.72, 0.03), (-0.36, 0.72, 0.03), 0.010, tone("ochre"), 4)


def boatyard(p):
    L = p.level
    x, y = 0.52, -0.34
    patrol_boat(p, x, y, 0, 0.036, 1.12)
    gantry(p, 0.13, 0.84, y - 0.13, y + 0.13, 0.33)
    if L < 2:  # cradle
        for u in (-0.17, 0.0, 0.17, 0.27):
            crate(p, x + u - 0.010, y - 0.065, x + u + 0.010, y + 0.065, 0, 0.034, tone("brown"), tone("wood"))
    if L == 2:
        return
    for k in range(4):
        buoy(p, 0.16 + 0.085 * k, -0.80 + 0.02 * (k % 2), k)
    if L == 0:
        anchor(p, 0.175, -0.655, 20, 1.25)
        anchor(p, 0.275, -0.665, -15, 1.25)
        anchor(p, 0.375, -0.655, 5, 1.1)
        for k in range(3):  # cable drums
            lathe(p, 0.47 + 0.055 * k, -0.67, [(0.022, 0.0), (0.022, 0.006), (0.013, 0.008), (0.013, 0.028), (0.022, 0.030), (0.022, 0.036)], 7, *tone("wood")[:3], cap="tones")
    # Torpedoes on racks under a crane rail.
    for k in range(5 if L == 0 else 3):
        v = -0.83 + 0.032 * k * (1 if L == 0 else 2)
        spun(p, (0.60, v, 0.036), (0.80, v, 0.036), [(0, 0), (0.04, 0.011), (0.88, 0.011), (1, 0.003)], (6, 4)[L], tone("silver" if k % 2 else "teal"))
    for u in (0.64, 0.75):
        crate(p, u - 0.007, -0.855, u + 0.007, -0.68, 0, 0.026, tone("dark"), tone("dark"))
    for k in range(3):
        stock(p, 0.86, -0.82 + 0.075 * k, (1, 9, 5)[k], turn=90)


def yard(p):
    e = 0.915
    wire(p, [(0.05, -e), (e, -e), (e, e), (-e, e), (-e, -e), (-0.13, -e)], 0.052, 0.62)
    gatehouse(p, -0.17, -0.83, 0, 0.15)
    helicopter(p, -0.55, -0.545, 20, "orange")
    if p.level == 2:
        return
    lorry(p, -0.02, -0.52, 180, 0, 1)
    lorry(p, 0.29, 0.03, -10, 1, 1)
    lorry(p, 0.62, -0.10, 90, 3, 3)
    lorry(p, -0.42, -0.10, -90, 2, 2)
    for k in range(9):
        if k not in (3, 6):
            motor(p, -0.77 + 0.062 * k, 0.005, k * 3 % 28, 0, MID)
    for x, y in ((-0.83, -0.83), (-0.73, -0.86), (-0.27, -0.84), (-0.84, -0.30), (-0.25, -0.28), (-0.46, 0.55), (-0.38, 0.60), (-0.30, 0.55), (-0.85, 0.66)):
        tree(p, x, y, 0.046)
    mast(p, -0.30, -0.42, 0, 0.42, 0.010, "white", ((0.62, 0.06), (0.75, 0.04)), 3, 0.09)
    if p.level == 0:
        for q in ((-0.14, -0.20), (0.06, -0.22), (0.90, -0.18), (-0.88, -0.19)):
            lamp(p, *q, 0.13)
        for k in range(3):
            stock(p, 0.20 + 0.42 * (k > 0) + 0.07 * k, 0.075, (0, 5, 9)[k])


def build(sheet, level):
    p = Part(sheet, level)
    grounds(p)
    headquarters(p)
    stores(p)
    boatyard(p)
    yard(p)
    return p.done()
