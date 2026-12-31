"""The model power_wind, built by tools/3d/villages.py, which also paints its texture."""
from villages import *

# x, y, height of the hub, length of a blade, turn of the head, angle of the first blade. The wind comes from the front, so all
# of them look about the same way and players see the rotors open; the parked rotors stand at different angles.
TURBINES = ((-0.610, -0.200, 0.600, 0.315, -14, 90),
            (0.030, 0.120, 0.630, 0.320, -20, 38),
            (0.625, -0.120, 0.560, 0.300, -10, 68),
            (0.480, 0.690, 0.600, 0.305, -22, 8))
OLD = (-0.480, 0.660, 0.440, 0.190, -16, 52)
SHELL = ("coats", 0.030, 7.25 / 16, (0.50, 0.66))  # white paint, its darker half: the brightest rows glare in the game
TIP = ("coats", 0.030, 0.25 / 16, (0.15, 0.80))
YARD = (0.110, -0.900, 0.480, -0.600)  # substation
# Share of the length, chord, thickness, twist in degrees. Wider than in life, or nothing of a blade is left on the map.
BLADES = (((0.030, 0.014, 0.0140, 26), (0.220, 0.040, 0.0110, 17), (0.520, 0.028, 0.0075, 9), (0.830, 0.018, 0.0050, 4), (1, 0, 0, 2)),
          ((0.030, 0.016, 0.0160, 18), (0.230, 0.041, 0.0140, 12), (0.830, 0.020, 0.0080, 5), (1, 0, 0, 5)),
          ((0.030, 0.034, 0.0140, 10), (0.830, 0.022, 0.0090, 5), (1, 0, 0, 5)))


# ---------------------------------------------------------------- the turbines

def loft(p, rings, skins):
    """Skin over rings of equally many corners; a ring of one point closes the end. Every face is turned outwards by itself,
    because blades and heads lie at any angle. skins: one for each length between two rings, or one for all."""
    rings = [[np.array(q, float) for q in ring] for ring in rings]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        skin = skins[i] if isinstance(skins, list) else skins
        strip, repeat, s, (t0, t1) = skin
        middle = (sum(a) / len(a) + sum(b) / len(b)) / 2
        n = max(len(a), len(b))
        for k in range(n):
            j = (k + 1) % n
            o = [a[k], a[j], b[j], b[k]] if len(a) == len(b) else [a[k], a[j], b[0]] if len(b) == 1 else [a[0], b[j], b[k]]
            uv = [(s, t1), (s + repeat, t1), (s + repeat, t0), (s, t0)][:len(o)]
            if np.cross(o[1] - o[0], o[2] - o[0]) @ (sum(o) / len(o) - middle) < 0:
                o, uv = o[::-1], uv[::-1]
            p.face([tuple(q) for q in o], [p.sheet.uv(strip, *q) for q in uv])


def rotor(p, at, long, start, shell=SHELL, tip=TIP, wide=1.0):
    """Three twisted blades round the axis v = 0 of the frame at. A closed body, so it is seen from both sides."""
    sections = BLADES[p.level]
    for blade in range(3):
        a = math.radians(start + 120 * blade)
        way, across = np.array((math.cos(a), 0, math.sin(a))), np.array((math.sin(a), 0, -math.cos(a)))
        rings = []
        for f, chord, thick, twist in sections:
            t = math.radians(twist)
            c = across * math.cos(t) - np.array((0, math.sin(t), 0))
            n = across * -math.sin(t) - np.array((0, math.cos(t), 0))
            o = way * long * f
            ring = [o + c * chord * wide * 0.32, o + n * thick / 2 + c * chord * 0.05, o - c * chord * wide * 0.68, o - n * thick / 2 + c * chord * 0.05]
            rings.append([at(*o)] if not chord else [at(*q) for q in (ring if p.level == 0 else ring[:3])])
        loft(p, rings, [shell] * (len(sections) - 2) + [tip])


def head(p, at, size, shell=SHELL):
    """Nacelle behind the rotor, with its spinner; the rotor turns in the plane v = 0."""
    L = p.level

    def ring(v, w, h, n, lift=0.0):
        turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
        f = 1 / math.cos(math.pi / n)
        return [at(size * w * f * math.cos(a), size * v, size * (lift + h * f * math.sin(a))) for a in turns]

    n = (6, 4, 4)[L]
    if L == 2:
        return loft(p, [[at(0, -size * 0.022, 0)], ring(0.030, 0.019, 0.019, 4), [at(0, size * 0.125, 0)]], shell)
    loft(p, [[at(0, size * 0.012, 0)], ring(0.012, 0.013, 0.014, n), ring(0.030, 0.016, 0.018, n, 0.001), ring(0.085, 0.015, 0.017, n, 0.002), ring(0.106, 0.010, 0.011, n, 0.005), [at(0, size * 0.106, size * 0.005)]]
         if L == 0 else [[at(0, size * 0.012, 0)], ring(0.012, 0.014, 0.015, n), ring(0.104, 0.013, 0.015, n, 0.003), [at(0, size * 0.104, size * 0.003)]], shell)
    m = (6, 5)[L]
    loft(p, [ring(0.014, 0.0110, 0.0110, m), ring(-0.010, 0.012, 0.012, m), [at(0, -size * 0.026, 0)]] if L == 0 else
         [ring(0.013, 0.0105, 0.0105, m), [at(0, -size * 0.026, 0)]], shell)
    if L == 0:  # cooler on the back, wind vane and lamp
        crate(p, -0.011 * size, 0.080 * size, 0.011 * size, 0.092 * size, 0.012 * size, 0.030 * size, coat(5), coat(5), at=at)
        rod(p, at(0, 0.066 * size, 0.016 * size), at(0, 0.066 * size, 0.036 * size), 0.003, "steel")


def turbine(p, x, y, hub, long, turn, start):
    """Modern machine on a tapered steel tower. Its foot stands on one spot of the terrain, so hills do not bend it."""
    L = p.level
    n = (8, 5, 3)[L]
    foot, top = 0.0215, 0.0115
    if L == 0:
        lathe(p, x, y, [(0.050, -0.06), (0.050, 0.004), (0.020, 0.012)], 8, "concrete", 0.3)
    profile = [(foot, DEEP), (foot * 0.80, hub * 0.40), (top, hub - 0.012)] if L == 0 else [(foot, -0.03), (top * (1 + 0.15 * L), hub - 0.010)]
    lathe(p, x, y, profile, n, "coats", 0.030, 7.25 / 16, SHELL[3], turn=0.3)
    if L == 0:  # flange between two sections of the tower, door with its steps
        for f in (0.52,):
            r = foot + (top - foot) * f
            lathe(p, x, y, [(r + 0.0014, hub * f - 0.003), (r + 0.0014, hub * f + 0.003)], 8, "coats", 0.030, 5.25 / 16, (0.4, 0.8), turn=0.3)
        at = stand(x, y, 24)
        crate(p, -0.007, -0.0235, 0.007, -0.012, 0.012, 0.042, coat(5), coat(5), "b", at)
        crate(p, -0.008, -0.036, 0.008, -0.020, -0.01, 0.012, "steel", "steel", "b", at)
    at = stand(x, y, turn, hub)
    front = -0.046
    head(p, lambda u, v, w: at(u, v + front, w), 1.0)
    rotor(p, lambda u, v, w: at(u, v + front, w), long, start)


def old_turbine(p, x, y, hub, long, turn, start):
    """Machine of the 1980s on a lattice tower: small, with straight blades and a rust-red head."""
    L, r0, r1, top = p.level, 0.052, 0.010, hub - 0.012
    legs = ((-1, -1), (1, -1), (1, 1), (-1, 1))

    def leg(k, f):
        r = r0 + (r1 - r0) * f
        return x + legs[k % 4][0] * r, y + legs[k % 4][1] * r, top * f

    for k in range(4) if L < 2 else (0, 2):
        a, b = leg(k, 0), leg(k, 1)
        rod(p, (*a[:2], -0.03), b, (0.0065, 0.009, 0.013)[L], "steel")
        stops = (0.02, 0.30, 0.54, 0.75, 0.93) if L == 0 else (0.05, 0.62) if L == 1 else ()
        for i, (f, g) in enumerate(zip(stops, stops[1:])):
            c, d = (k, k + 1) if i % 2 else (k + 1, k)
            rod(p, leg(c, f), leg(d, g), 0.0045 + 0.002 * L, "steel")
            if L == 0 and i % 2:
                rod(p, leg(k, g), leg(k + 1, g), 0.0040, "steel")
    at = stand(x, y, turn, hub)
    front = -0.034
    head(p, lambda u, v, w: at(u, v + front, w), 0.72, ("coats", 0.030, 8.25 / 16, (0.1, 0.8)))
    rotor(p, lambda u, v, w: at(u, v + front, w), long, start, SHELL, SHELL, 0.72)


# ---------------------------------------------------------------- what stands at their feet

def cabin(p, x, y, turn, k=1):
    """Transformer kiosk beside a tower: green sheet steel, louvred doors."""
    at, L = stand(x, y, turn), p.level
    if L == 2:
        return
    crate(p, -0.026, -0.017, 0.026, 0.017, DEEP if L == 0 else -0.03, 0.040, coat(k), None if L == 0 else coat(k), at=at)
    if L == 0:
        crate(p, -0.029, -0.020, 0.029, 0.020, 0.040, 0.045, coat(5), coat(5), at=at, under=coat(5))
        skinned(p, [at(-0.020, -0.0180, 0.004), at(0.020, -0.0180, 0.004), at(0.020, -0.0180, 0.036), at(-0.020, -0.0180, 0.036)], cell("entries", 15, 16))


def portal(p, x0, x1, y, high):
    """Steel gantry that carries the busbars."""
    for x in (x0, x1):
        rod(p, (x, y, -0.03), (x, y, high), 0.008, "steel")
    rod(p, (x0 - 0.008, y, high - 0.004), (x1 + 0.008, y, high - 0.004), 0.008, "steel")


def transformer(p, x, y):
    """Main transformer: grey-green tank with radiators and three bushings."""
    L = p.level
    crate(p, x - 0.030, y - 0.020, x + 0.030, y + 0.020, 0.004 if L == 0 else -0.03, 0.050, coat(14), coat(14))
    if L:
        return
    crate(p, x - 0.040, y - 0.030, x + 0.040, y + 0.030, -0.03, 0.006, "concrete", "concrete")
    for s in (-1, 1):
        a, b = sorted((y + s * 0.022, y + s * 0.034))
        crate(p, x - 0.024, a, x + 0.024, b, 0.012, 0.044, cell("entries", 15, 16), coat(5))
    rod(p, (x - 0.034, y + 0.012, 0.066), (x + 0.012, y + 0.012, 0.066), 0.016, "silo")
    for k in range(3):
        rod(p, (x - 0.018 + 0.018 * k, y - 0.008, 0.050), (x - 0.018 + 0.018 * k, y - 0.012, 0.078), 0.006, "coats")


def substation(p):
    L = p.level
    x0, y0, x1, y1 = YARD
    patch(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "gravel", 0.003, far=True)
    hall = (x0 + 0.030, y0 + 0.175, x0 + 0.165, y0 + 0.255)
    house(p, hall, "newbrick", "slate", rise=0.42, high=0.056, blank="rbl")
    door(p, hall, "f", 0.5, 5, 0.030, 0.044)
    if L == 2:
        return
    transformer(p, x1 - 0.075, y0 + 0.140)
    high = 0.112
    gantries = (x0 + 0.040, x1 - 0.135)
    for y in (y0 + 0.055, y0 + 0.140) if L == 0 else (y0 + 0.095,):
        portal(p, *gantries, y, high)
    if L == 0:
        for k in range(3):
            x = gantries[0] + 0.022 + (gantries[1] - gantries[0] - 0.044) * k / 2
            rod(p, (x, y0 + 0.055, high - 0.008), (x, y0 + 0.140, high - 0.008), 0.0026, "steel")
            crate(p, x - 0.006, y0 + 0.092, x + 0.006, y0 + 0.104, -0.02, 0.040, coat(5), coat(5))  # breaker
            rod(p, (x, y0 + 0.098, 0.040), (x, y0 + 0.098, high - 0.008), 0.004, "coats")
    # Chain-link would need holes in the picture: a low mesh of rails has to do.
    ring = [(x1, y1), (x0, y1), (x0, y0), (x1, y0), (x1, y1)]
    for a, b in zip(ring, ring[1:]):
        for u, v in (beside(a, b, 0.0006), beside(b, a, 0.0006)):
            if L == 0:
                upright(p, u, v, 0.030, 0.034, ("steel", 0.2, 0.1, (0.2, 0.6)))
                upright(p, u, v, 0.013, 0.017, ("steel", 0.2, 0.3, (0.2, 0.6)))
            else:
                upright(p, u, v, 0.018, 0.030, ("steel", 0.2, 0.1, (0.2, 0.6)))
        for k in range(3) if L == 0 else ():
            rod(p, (*along(a, b, k / 3), -0.03), (*along(a, b, k / 3), 0.038), 0.005, "steel")
    # The line that takes the current away.
    poles = (0.570, -0.760), (0.860, -0.830)
    for x, y in poles[:2 - L]:
        rod(p, (x, y, -0.03), (x, y, 0.150), 0.0085, "bark")
        rod(p, (x + 0.007, y - 0.026, 0.138), (x - 0.007, y + 0.026, 0.138), 0.007, "wood")
    if L == 0:
        for d in (-0.022, 0.022):
            stops = [(x1 - 0.075, y0 + 0.140 + d, 0.080), *((x, y + d, 0.143) for x, y in poles)]
            for a, b in zip(stops, stops[1:]):
                middle = [(u + v) / 2 - 0.012 * (i == 2) for i, (u, v) in enumerate(zip(a, b))]
                pipe(p, (a, middle, b), 0.0014, 3, "steel")


def lane(p, a, b, wide=0.026, z=0.001, far=True):
    """Gravel track from a to b."""
    c, d = beside(a, b, wide)
    e, f = beside(b, a, wide)
    q = [c, d, e, f]
    patch(p, q, "gravel", z, turn=abs(b[0] - a[0]) > abs(b[1] - a[1]), edge=False, far=far)


def ground(p):
    # One spine from the road at the front, a spur to every tower. Each lies a little higher than the last, so none flickers.
    lane(p, (0.030, -0.940), (-0.020, -0.330))
    lane(p, (-0.020, -0.350), (0.080, 0.060), z=0.0016)
    lane(p, (0.080, 0.040), (0.450, 0.640), z=0.0022, far=False)
    lane(p, (-0.010, -0.300), (-0.560, -0.250), z=0.0028)
    lane(p, (0.040, -0.250), (0.590, -0.190), z=0.0034)
    if p.level == 2:
        return
    if p.level == 0:
        lane(p, (0.090, 0.110), (-0.420, 0.600), 0.018, 0.0040)
    for x, y, *_ in TURBINES:  # where the crane stood
        patch(p, [(x - 0.075, y - 0.095), (x + 0.070, y - 0.095), (x + 0.080, y + 0.050), (x - 0.070, y + 0.055)], "gravel", 0.005, edge=False)


def pastures(p):
    L = p.level
    if L == 2:
        return
    west = [(-0.920, -0.880), (-0.120, -0.900), (-0.110, -0.400), (-0.900, -0.390), (-0.920, -0.880)]
    fence(p, west, 0.034, 0.25, span=0.5)
    east = [(0.310, 0.050), (0.900, 0.080), (0.880, 0.500), (0.560, 0.480), (0.310, 0.050)]
    fence(p, east, 0.034, 0.25, span=0.5)
    herd(p, -0.820, -0.800, -0.220, -0.490, (5, 4)[L], 2, 4)
    herd(p, 0.500, 0.180, 0.820, 0.400, (3, 3)[L], 0, 9)
    crate(p, -0.330, -0.450, -0.250, -0.428, -0.03, 0.016, "concrete", coat(10))  # trough
    for a, b in (((-0.920, -0.300), (-0.930, 0.300)), ((-0.900, 0.420), (-0.660, 0.880))):
        hedge(p, a, b, 0.030, 0.024)
    trees(p, [(-0.870, 0.120), (-0.790, 0.340), (-0.090, 0.860), (0.860, 0.860)], 0.056)
    if L == 0:
        for x, y in ((-0.180, 0.810), (0.560, -0.560)):
            shrub(p, x, y, 0.020)


def build(sheet, level):
    """Wind farm on grazing land, about 1995 to 2046: four large machines and one that is left of the first years."""
    p = Part(sheet, level)
    ground(p)
    for t in TURBINES:
        turbine(p, *t)
    old_turbine(p, *OLD)
    for i, (x, y, *_) in enumerate(TURBINES):
        cabin(p, x + 0.075, y + 0.015, 12 - 9 * i)
    substation(p)
    pastures(p)
    pickup(p, -0.500, -0.268, 80, 7)
    return p.done()
