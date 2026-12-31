"""The model lighthouse, built by tools/3d/waterfront.py on the port sheet.

build(1) is a round tower with red bands, keeper's house, fog signal and wireless mast, as most coasts kept them after
1945; build(2) an unmanned steel frame light of the 1970s with radar, solar panels and a pad for the helicopter.
Vanilla's lighthouse is 2.40 high in a world whose storeys are 0.064, so houses and rails are drawn 1.5 to 2 times
larger than elsewhere: at their true size they would vanish beside the tower. Its beam turns about (0, 0, LAMP), and
both lanterns are built round that point. The ground is an uneven shore that the mesh does not follow, hence FOOT.
"""
from docks import *
from models.port_docks import slab, lane, roll, strut, cells, pitched, ventilator

LAMP, TOP, FOOT, YARD = 2.1175, 2.40, -0.30, 0.040  # height of vanilla's light and of its tip, foot of the walls, level of the yard
PALE, RED, CONCRETE = (0.70, 0.77), (0.43, 0.58), (0.30, 0.64)  # plain bands of the strips house, hull_red and deck


# Pieces

def drum(p, z0, z1, r0, r1, n, strip, rows=(0, 1), step=0.02, first=0.0, gap=0.0, turn=0.0):
    """Upright round wall. Every side shows step of the strip and starts gap after the last one's end."""
    for k in range(n):
        a, b = (2 * math.pi * j / n + turn for j in (k, k + 1))
        c, d, e, f = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        p.quad([(r0 * c, r0 * d, z0), (r0 * e, r0 * f, z0), (r1 * e, r1 * f, z1), (r1 * c, r1 * d, z1)], strip, step, first + k * (step + gap), rows)


def plaster(p, z0, z1, r0, r1, n, first=0):
    """The same from blank pictures of the strip render, without the pilasters at their edges."""
    drum(p, z0, z1, r0, r1, n, "render", (0.15, 0.78), 0.8 / 24, (0.12 + 3 * first) / 24, 2.2 / 24)


def ring_rail(p, z, r, n, high, posts, rails=(1.0,), strip="steel", wide=0.010, turn=0.0):
    at = [(r * math.cos(2 * math.pi * k / n + turn), r * math.sin(2 * math.pi * k / n + turn)) for k in range(n)]
    for f in rails:
        for a, b in zip(at, at[1:] + at[:1]):
            strut(p, (*a, z + high * f), (*b, z + high * f), wide, strip)
    for k in range(0, n, posts) if posts else ():
        strut(p, (*at[k], z), (*at[k], z + high), wide, strip)


def clip(ring, y, side):
    """The part of a ring above (side 1) or below (side -1) the line at y."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        da, db = side * (a[1] - y), side * (b[1] - y)
        if da >= -1e-9:
            out.append(a)
        if da * db < -1e-12:
            f = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * f, y))
    return out


def yard(p, level, ring, rocks, seed):
    """Paved top on walls that go deep into the slope, with boulders heaped against them. ring runs anticlockwise."""
    n = len(ring)
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        p.quad([(*a, FOOT), (*b, FOOT), (*b, YARD), (*a, YARD)], "deck", math.dist(a, b) / 1.3, 0.13 * k, CONCRETE)
    # The strip is only some 20 texels high without its wheel tracks, so the top is cut into lanes that each show all of them.
    y0, y1 = min(q[1] for q in ring), max(q[1] for q in ring)
    lanes = (4, 2, 1)[level]
    wide = (y1 - y0) / lanes
    for k in range(lanes):
        low = y0 + k * wide
        part = clip(clip(ring, low, 1), low + wide, -1)
        p.face([(*q, YARD) for q in part], [p.sheet.uv("deck", 0.23 * k + q[0] * 0.10 / wide * 0.22, CONCRETE[1] - (q[1] - low) / wide * (CONCRETE[1] - CONCRETE[0])) for q in part])
    if level:
        return
    rng, uv = np.random.default_rng(seed), p.sheet.uv
    for k, (x, y, r, top) in enumerate(rocks):
        n = 5
        turn = rng.uniform(0, 6)
        low, high = [], []
        for i in range(n):
            a = turn + 2 * math.pi * i / n
            s, h = r * rng.uniform(0.85, 1.15), r * rng.uniform(0.25, 0.62)
            low.append((x + s * math.cos(a), y + s * math.sin(a), -0.16))
            high.append((x + h * math.cos(a), y + h * math.sin(a), top * rng.uniform(0.6, 1.15)))
        for i in range(n):
            j = (i + 1) % n
            p.face([low[i], low[j], high[j], high[i]], [uv("deck", 0.1 * k + 0.04 * i + d, t) for d, t in ((0, 0.62), (0.04, 0.62), (0.03, 0.34), (0.01, 0.34))])
        p.face(high, [uv("deck", 0.1 * k + 0.02 * math.cos(1.26 * i), 0.47 + 0.12 * math.sin(1.26 * i)) for i in range(n)])


# 1: the round tower

def radius(z):
    """Outline of the tower: a spreading foot, then a slight taper."""
    return 0.112 + 0.042 * (1.86 - z) / 1.82 + 0.038 * max(0, 1 - (z - YARD) / 0.34) ** 2


def round_tower(p, level):
    n = (12, 8, 6)[level]
    cuts = [YARD, 0.18, 0.40, 0.69, 0.98, 1.27, 1.56, 1.86] if level == 0 else [YARD, 0.40, 0.69, 0.98, 1.27, 1.56, 1.86]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if (len(cuts) - k) % 2:  # red below the gallery, then every other band
            plaster(p, a, b, radius(a), radius(b), n, k)
        else:
            drum(p, a, b, radius(a), radius(b), n, "hull_red", RED, 0.02, 0.1 * k)
    deck, wide = 1.945, 0.205
    if level == 2:
        drum(p, 1.86, deck, 0.112, wide, n, "deck", CONCRETE, 0.03)
    else:
        drum(p, 1.86, deck - 0.022, 0.112, wide - 0.015, n, "deck", CONCRETE, 0.03)
        drum(p, deck - 0.022, deck, wide, wide, n, "deck", (0.1, 0.2), 0.03)
    if level == 0:  # the rim stands out over the corbel
        drum(p, deck - 0.022, deck - 0.0215, wide - 0.015, wide, n, "dark")
    turns = [2 * math.pi * k / n for k in range(n)]
    p.face([(wide * math.cos(a), wide * math.sin(a), deck) for a in turns], [p.sheet.uv("deck", 0.3 + 0.03 * math.cos(a), 0.47 + 0.15 * math.sin(a)) for a in turns])
    # lantern: an open cage of bars round the lens, because the sheet has no glass to look through
    sill, head = LAMP - 0.085, LAMP + 0.095
    drum(p, deck, sill, 0.104, 0.104, n, "house", PALE, 0.02)
    m = (8, 6, 4)[level]
    if level == 2:
        drum(p, sill, head, 0.090, 0.090, n, "lamp", step=0.02)
    else:
        lane(p, -0.070, -0.070, 0.070, 0.070, sill + 0.001, "dark")
        p.face([(0.104 * math.cos(a), 0.104 * math.sin(a), sill) for a in turns], [p.sheet.uv("steel", 0.02 + 0.005 * math.cos(a), 0.5) for a in turns])
        for a, b, r, s in ((sill, LAMP - 0.045, 0.045, 0.066), (LAMP - 0.045, LAMP + 0.045, 0.066, 0.066), (LAMP + 0.045, head, 0.066, 0.045)) if level == 0 else ((sill, head, 0.066, 0.066),):
            drum(p, a, b, r, s, m, "lamp", step=0.02)
        for k in range(m):
            a = 2 * math.pi * k / m + 0.2
            x, y = 0.099 * math.cos(a), 0.099 * math.sin(a)
            strut(p, (x, y, sill), (x, y, head), 0.011 if level == 0 else 0.015, "green")
        if level == 0:
            ring_rail(p, LAMP, 0.099, m, 0, 0, (0,), "green", 0.009, 0.2)
        p.face([(0.122 * math.cos(a), 0.122 * math.sin(a), head) for a in turns[::-1]], [p.sheet.uv("dark", 0.02 + 0.005 * math.cos(a), 0.5) for a in turns])
    if level == 2:
        drum(p, head, head + 0.095, 0.122, 0.010, n, "hull_red", RED, 0.02)
    else:
        drum(p, head, head + 0.050, 0.122, 0.084, n, "hull_red", RED, 0.02)
        drum(p, head + 0.050, head + 0.090, 0.084, 0.012, n, "hull_red", RED, 0.02, 0.4)
        roll(p, (0, 0, head + 0.080), (0, 0, head + 0.122), 0.017, 6 if level == 0 else 4, "steel", cap="steel")
        strut(p, (0, 0, head + 0.085), (0, 0, TOP), 0.012, "dark", 0.007)
        ring_rail(p, deck, wide - 0.012, n, 0.062, 2 if level == 0 else 0, (0.5, 1.0) if level == 0 else (1.0,), "steel", 0.009 if level == 0 else 0.012)
    # stair windows wind up the shaft; the porch looks to the front right
    for k, z in enumerate((0.52, 0.80, 1.09, 1.38, 1.66)[::1 if level == 0 else 2] if level < 2 else ()):
        p.at(0, 0, 0, (-20, 55, 150, 250, 10)[k] if level == 0 else (-20, 40, 10)[k])
        w, h, out = 0.019, 0.034, 0.003
        a, b = -radius(z - h) - out, -radius(z + h) - out
        if level == 0:
            slab(p, -w - 0.007, b - 0.008, w + 0.007, b + 0.02, z + h, z + h + 0.009, "deck", rows=(0.1, 0.2), sides="frl")
        p.quad([(-w, a, z - h), (w, a, z - h), (w, b, z + h), (-w, b, z + h)], "cab", 0.9 / 32, (5 * k + 2.05) / 32)
    p.at(0, 0, 0, 40)
    if level < 2:
        slab(p, -0.042, -0.225, 0.042, -0.130, YARD, 0.190, "house", "hull_red", PALE)
        p.quad([(-0.028, -0.2265, YARD), (0.028, -0.2265, YARD), (0.028, -0.2265, 0.160), (-0.028, -0.2265, 0.160)], "render", 26 / 1024, (1 / 24 + 9 / 1024), (0.46, 0.98))
    p.at()


def keeper_house(p, level, x, y, long, wide, high=0.120, rise=0.085):
    """Single-storey house, its long front to -y."""
    w, d, top = long / 2, wide / 2, YARD + high
    if level == 2:
        slab(p, x - w, y - d, x + w, y + d, YARD, top, "render", "", offset=2 / 24)
    else:
        for a, b, pattern, first in (((-w, -d), (w, -d), "wdww", 1), ((w, -d), (w, d), "ww", 3), ((w, d), (-w, d), "wbww", 5), ((-w, d), (-w, -d), "bw", 2)):
            cells(p, (x + a[0], y + a[1]), (x + b[0], y + b[1]), YARD, top, pattern, first)
    p.at(x, y, 0, 90)
    pitched(p, -d, -w, d, w, top, top + rise, "roof", "render", 0.018, over=0.012, plain=True)
    if level == 0:  # soffits: the eaves stand out far enough to look under
        drop = 0.018 * rise / d
        for s in (-1, 1):
            e, f = s * (w + 0.012), 0.003  # just under the roof, or the two would flicker
            ring = [(s * d, -e, top - f), (s * (d + 0.018), -e, top - drop - f), (s * (d + 0.018), e, top - drop - f), (s * d, e, top - f)]
            p.panel(ring[::-1], "dark")
    p.at()
    if level < 2:
        for s in (-1, 1) if level == 0 else (-1,):
            a = x + s * w * 0.62
            slab(p, a - 0.018, y - 0.014, a + 0.018, y + 0.014, top + rise * 0.6, top + rise + 0.045, "brick", "dark", (0.86, 1))


def fog_signal(p, level, x0, y0, x1, y1, high=0.115):
    """Engine room with two trumpets on its roof that point out to sea, and its air tanks behind."""
    top, m = YARD + high, (x0 + x1) / 2
    if level == 2:
        slab(p, x0, y0, x1, y1, YARD, top, "render", "stained", (0.15, 0.78), offset=0.004)
    else:
        for a, b, pattern in (((x0, y0), (x1, y0), "wd"), ((x1, y0), (x1, y1), "bw"), ((x1, y1), (x0, y1), "bb"), ((x0, y1), (x0, y0), "wb")):
            cells(p, a, b, YARD, top, pattern, 4)
        e = 0.010
        slab(p, x0 - e, y0 - e, x1 + e, y1 + e, top, top + 0.012, "deck", "stained", (0.1, 0.2))
        if level == 0:
            p.panel([(x0 - e, y1 + e, top), (x1 + e, y1 + e, top), (x1 + e, y0 - e, top), (x0 - e, y0 - e, top)], "dark")
        top += 0.012
    for s in (-1, 1) if level < 2 else (0,):
        a, z = m + s * 0.048, top + 0.050
        roll(p, (a, y1 - 0.03, z), (a, y0 - 0.02, z), 0.010, (7, 4, 4)[level], "ochre", 0.040, "b", "dark", around=0.2, rows=(0.3, 0.7))
        if level == 0:
            strut(p, (a, y1 - 0.06, top), (a, y1 - 0.06, z), 0.016, "steel")
            strut(p, (a, y0 + 0.03, top), (a, y0 + 0.03, z - 0.015), 0.012, "steel")
    if level == 0:
        roll(p, (m, y1 - 0.028, top), (m, y1 - 0.028, top + 0.052), 0.024, 6, "green", cap="green", around=0.2, rows=(0.3, 0.7))
    if level < 2:
        for k in range(2 if level == 0 else 1):
            y = y1 + 0.040 + k * 0.056
            roll(p, (x0 + 0.02, y, YARD + 0.034), (x1 - 0.01, y, YARD + 0.034), 0.024 if level == 0 else 0.030, 6 if level == 0 else 5, "green", caps="ab", around=0.2, rows=(0.3, 0.7))


def wireless_mast(p, level, x, y, high, stays, to):
    """Lattice mast with stays; its aerial runs to the gallery at to."""
    p.bar((x, y, YARD), (x, y, high), (0.040, 0.046, 0.050)[level], "lattice" if level < 2 else "hull_red", width_b=0.024 if level else 0.020)
    if level == 2:
        return
    strut(p, (x, y, high - 0.01), (x, y, high + 0.12), 0.010, "hull_red")
    if level == 0:
        slab(p, x - 0.036, y - 0.036, x + 0.036, y + 0.036, YARD, YARD + 0.030, "deck", rows=(0.1, 0.2))
        for a, b in stays:
            strut(p, (a, b, YARD), (x, y, high * 0.74), 0.007, "dark")
        strut(p, (x - 0.07, y + 0.05, high * 0.94), (x + 0.07, y - 0.05, high * 0.94), 0.010, "steel")
    strut(p, (x, y, high - 0.02), to, 0.007 if level == 0 else 0.010, "dark")


def first(p, level):
    ring = ((-0.43, -0.43), (0.08, -0.445), (0.415, -0.34), (0.435, 0.0), (0.38, 0.35), (0.10, 0.43), (-0.36, 0.38), (-0.43, 0.10))
    yard(p, level, ring if level < 2 else (ring[0], ring[1], ring[2], ring[4], ring[5], ring[6]), (
        (0.330, -0.382, 0.056, 0.030), (0.392, 0.215, 0.054, 0.058), (0.245, 0.385, 0.062, 0.050),
        (-0.385, 0.255, 0.060, 0.056), (-0.130, 0.395, 0.052, 0.062)), 5)
    round_tower(p, level)
    keeper_house(p, level, -0.195, -0.315, 0.42, 0.20)
    fog_signal(p, level, 0.200, -0.300, 0.400, -0.120)
    wireless_mast(p, level, 0.285, 0.215, 1.22, ((0.41, 0.30), (0.20, 0.38), (0.39, 0.07)), (0.150, 0.110, 1.93))
    # brick store with the paint and the oil behind the tower
    x0, y0, x1, y1, top = -0.345, 0.170, -0.165, 0.350, YARD + 0.095
    slab(p, x0, y0, x1, y1, YARD, top, "brick", "", offset=0.0)
    pitched(p, x0, y0, x1, y1, top, top + 0.055, "roof_grey", "brick", 0.012, plain=True)
    if level == 0:
        for k in range(3):
            roll(p, (-0.125 + 0.036 * k, 0.33, YARD), (-0.125 + 0.036 * k, 0.33, YARD + 0.042), 0.015, 6, "drums", cap="dark", around=6 / 64, phase=k)


# 2: the steel frame

BASE, NECK, CABIN = 0.150, 0.072, 1.800  # half width of the frame at the yard and under the cabin, height of the cabin's floor


def frame(p, level):
    """Four legs with bracing round a stair tube in red and white."""
    tiers = 5 if level == 0 else 4
    # the bays get lower as the frame gets narrower
    zs = [YARD + (CABIN - YARD) * (1 - (1 - k / tiers) ** 1.25) for k in range(tiers + 1)]
    half = lambda z: BASE + (NECK - BASE) * (z - YARD) / (CABIN - YARD)
    corner = lambda i, z: (((-1, -1), (1, -1), (1, 1), (-1, 1))[i % 4][0] * half(z), ((-1, -1), (1, -1), (1, 1), (-1, 1))[i % 4][1] * half(z), z)
    for i in range(4):
        if level == 0:
            p.bar(corner(i, YARD), corner(i, CABIN), 0.024, "steel", width_b=0.018)
        else:
            strut(p, corner(i, YARD), corner(i, CABIN), 0.034, "steel", 0.028)
        if level == 0:
            x, y, _ = corner(i, YARD)
            slab(p, x - 0.028, y - 0.028, x + 0.028, y + 0.028, YARD, YARD + 0.028, "deck", rows=(0.1, 0.2))
        for k in range(tiers):
            a, b = zs[k], zs[k + 1]
            if k and (level < 2 or k == 2):
                strut(p, corner(i, a), corner(i + 1, a), (0.012, 0.015, 0.022)[level], "steel")
            if level < 2:
                pairs = ((i, i + 1), (i + 1, i)) if level == 0 else ((i, i + 1),) if (i + k) % 2 else ((i + 1, i),)
                for c, d in pairs:
                    strut(p, corner(c, a), corner(d, b), (0.009, 0.013)[level], "steel")
    n, bands = (8, 5, 4)[level], (YARD, 0.40, 0.75, 1.10, 1.45, CABIN) if level < 2 else (YARD, 0.60, 1.20, CABIN)
    for k, (a, b) in enumerate(zip(bands, bands[1:])):
        if k % 2:
            drum(p, a, b, 0.046, 0.046, n, "house", PALE, 0.02, 0.1 * k)
        else:
            drum(p, a, b, 0.046, 0.046, n, "hull_red", RED, 0.02, 0.1 * k)


def steel_head(p, level):
    """Cabin, platform with the lantern, and the radar on its own post behind."""
    w, floor = 0.112, 1.950
    slab(p, -w, -w, w, w, CABIN, floor - 0.018, "hull_red", "", RED)
    p.panel([(-w, w, CABIN), (w, w, CABIN), (w, -w, CABIN), (-w, -w, CABIN)], "dark")
    if level < 2:  # window band to all sides
        for k in range(4):
            p.at(0, 0, 0, 90 * k)
            p.quad([(-0.088, -w - 0.002, CABIN + 0.056), (0.088, -w - 0.002, CABIN + 0.056), (0.088, -w - 0.002, CABIN + 0.108), (-0.088, -w - 0.002, CABIN + 0.108)], "cab", 4 / 32, 5 * k / 32)
        p.at()
    e = 0.165
    slab(p, -e, -e, e, e, floor - 0.018, floor, "deck", "stained", (0.1, 0.2))
    p.panel([(-e, e, floor - 0.018), (e, e, floor - 0.018), (e, -e, floor - 0.018), (-e, -e, floor - 0.018)], "dark")
    if level < 2:
        ring_rail(p, floor, (e - 0.010) * math.sqrt(2), 4, 0.060, 1 if level == 0 else 0, (0.5, 1.0) if level == 0 else (1.0,), "ochre", 0.010 if level == 0 else 0.013, math.pi / 4)
    n = (8, 6, 4)[level]
    drum(p, floor, LAMP - 0.060, 0.058, 0.050, n, "house", PALE, 0.02)
    drum(p, LAMP - 0.060, LAMP + 0.060, 0.074, 0.074, n, "lamp", step=0.02)
    if level == 0:
        roll(p, (0, 0, LAMP - 0.0605), (0, 0, LAMP - 0.060), 0.074, n, "steel", caps="a")
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            strut(p, (0.078 * math.cos(a), 0.078 * math.sin(a), LAMP - 0.060), (0.078 * math.cos(a), 0.078 * math.sin(a), LAMP + 0.060), 0.008, "dark")
    roll(p, (0, 0, LAMP + 0.060), (0, 0, LAMP + 0.090), 0.092, n, "hull_red", 0.030, "ab" if level < 2 else "b", around=0.2, rows=RED)
    # radar: its scanner turns clear of the lantern
    y, z = 0.128, 2.300
    if level == 2:
        strut(p, (0, y, floor), (0, y, z + 0.03), 0.034, "steel")
    else:
        p.bar((0, y, floor), (0, y, z), 0.030, "steel", width_b=0.022)
    p.at(0, y, 0, 24)
    if level == 0:
        roll(p, (0, 0, z - 0.012), (0, 0, z + 0.026), 0.026, 6, "steel", caps="ab")
    slab(p, -0.165, -0.014, 0.165, 0.014, z + 0.024, z + 0.060, "house", rows=PALE)
    p.panel([(-0.165, 0.014, z + 0.024), (0.165, 0.014, z + 0.024), (0.165, -0.014, z + 0.024), (-0.165, -0.014, z + 0.024)], "dark")
    p.at()
    if level == 0:
        for x, high in ((-0.150, TOP),):
            strut(p, (x, 0.150, floor), (x, 0.150, high), 0.008, "dark", 0.006)
        # dish of the link to the shore, half way up
        z = 1.33
        roll(p, (0.10, 0, z), (0.140, 0, z), 0.016, 5, "steel")
        roll(p, (0.140, 0, z), (0.172, 0, z), 0.022, 8, "house", 0.060, "b", "house", around=0.2, rows=PALE)


def helipad(p, level, x, y, r, z):
    """Round deck on legs with a yellow ring and lamps at the edge. No letter on it."""
    p.at(x, y)
    n = (12, 8, 6)[level]
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    at = lambda s, h, order=1: [(s * math.cos(a), s * math.sin(a), h) for a in turns[::order]]
    p.face(at(r, z), [p.sheet.uv("asphalt", 0.3 + 0.10 * math.cos(a), 0.55 + 0.3 * math.sin(a)) for a in turns])
    p.face(at(r, z - 0.018, -1), [p.sheet.uv("dark", 0.02, 0.5)] * n)
    drum(p, z - 0.018, z, r, r, n, "ochre", (0.3, 0.7), 0.03, turn=math.pi / n)
    if level < 2:  # painted ring
        for k in range(n):
            a, b = turns[k], turns[(k + 1) % n]
            p.quad([(s * math.cos(c), s * math.sin(c), z + 0.002) for s, c in ((r * 0.76, a), (r * 0.76, b), (r * 0.60, b), (r * 0.60, a))], "ochre", 0.03, 0.1, (0.3, 0.7))
    if level == 2:
        strut(p, (0, 0, FOOT), (0, 0, z - 0.018), 0.090, "deck")
    for k in range(4 if level < 2 else 0):
        a = math.pi / 4 + k * math.pi / 2
        c, d = 0.68 * r * math.cos(a), 0.68 * r * math.sin(a)
        strut(p, (c, d, FOOT), (c, d, z - 0.018), 0.020, "steel")
    if level == 0:
        for k in range(0, n, 3):
            c, d = (r - 0.010) * math.cos(turns[k]), (r - 0.010) * math.sin(turns[k])
            slab(p, c - 0.006, d - 0.006, c + 0.006, d + 0.006, z, z + 0.012, "lamp")
    p.at()


def solar_rack(p, level, x, y, wide, deep):
    """Tilted panels on a frame; they look to -y."""
    p.at(x, y, YARD)
    w, d, z0, z1 = wide / 2, deep / 2, 0.028, 0.028 + deep * 0.62
    p.quad([(-w, -d, z0), (w, -d, z0), (w, d, z1), (-w, d, z1)], "cab", 6 / 32, 0.0, (0.08, 0.92))
    p.panel([(w, -d, z0 - 0.004), (-w, -d, z0 - 0.004), (-w, d, z1 - 0.004), (w, d, z1 - 0.004)], "steel")
    if level == 0:
        for s in (-1, 1):
            strut(p, (s * w, -d, z0), (s * w, d, z1), 0.009, "steel")
            strut(p, (s * w * 0.8, d - 0.01, 0), (s * w * 0.8, d - 0.01, z1), 0.010, "steel")
            strut(p, (s * w * 0.8, -d + 0.01, 0), (s * w * 0.8, -d + 0.01, z0), 0.010, "steel")
        strut(p, (-w, 0, (z0 + z1) / 2 + 0.001), (w, 0, (z0 + z1) / 2 + 0.001), 0.007, "steel")
    p.at()


def second(p, level):
    ring = ((-0.44, -0.40), (-0.12, -0.44), (0.18, -0.24), (0.29, -0.03), (0.40, 0.15), (0.36, 0.42), (-0.06, 0.445), (-0.42, 0.40))
    yard(p, level, ring if level < 2 else ring[:3] + ring[4:7:2] + ring[7:], ((0.060, -0.345, 0.062, 0.050), (0.365, 0.075, 0.062, 0.030), (-0.385, 0.020, 0.058, 0.058), (0.330, 0.380, 0.066, 0.056)), 9)
    frame(p, level)
    steel_head(p, level)
    helipad(p, level, 0.272, -0.272, 0.172, 0.150)
    # batteries and the spare generator
    x0, y0, x1, y1, top = -0.400, 0.170, -0.140, 0.360, YARD + 0.110
    if level == 2:
        slab(p, x0, y0, x1, y1, YARD, top, "render", "stained", (0.15, 0.78), offset=0.004)
    else:
        for a, b, pattern in (((x0, y0), (x1, y0), "bdw"), ((x1, y0), (x1, y1), "wb"), ((x1, y1), (x0, y1), "bbw"), ((x0, y1), (x0, y0), "bw")):
            cells(p, a, b, YARD, top, pattern, 2)
        if level:
            lane(p, x0, y0, x1, y1, top, "stained")
        else:
            slab(p, x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, top, top + 0.014, "hull_red", "stained", RED)
            p.panel([(x0 - 0.012, y1 + 0.012, top), (x1 + 0.012, y1 + 0.012, top), (x1 + 0.012, y0 - 0.012, top), (x0 - 0.012, y0 - 0.012, top)], "dark")
            ventilator(p, x0 + 0.06, y1 - 0.05, top + 0.014)
    for k, y in enumerate((-0.305, -0.175) if level < 2 else (-0.24,)):
        solar_rack(p, level, -0.305, y, 0.23, 0.095 if level < 2 else 0.20)
    if level < 2:
        roll(p, (0.10, 0.31, YARD + 0.045), (0.27, 0.31, YARD + 0.045), 0.040, (8, 5)[level], "stained", caps="ab", around=0.4)  # fuel
    if level == 0:
        for x in (0.13, 0.24):
            slab(p, x - 0.010, 0.275, x + 0.010, 0.345, YARD, YARD + 0.020, "deck", rows=(0.1, 0.2))
        # steps from the yard up to the pad
        a, b = np.array((0.215, -0.015)), np.array((0.255, -0.105))
        for s in (-0.022, 0.022):
            strut(p, (a[0] + s, a[1], YARD), (b[0] + s, b[1], 0.150), 0.010, "steel")
        p.quad([(b[0] - 0.02, b[1], 0.147), (a[0] - 0.02, a[1], YARD - 0.001), (a[0] + 0.02, a[1], YARD - 0.001), (b[0] + 0.02, b[1], 0.147)], "green", 0.14, 0.822, (0.22, 0.78))
        p.quad([(b[0] + 0.02, b[1], 0.148), (a[0] + 0.02, a[1], YARD), (a[0] - 0.02, a[1], YARD), (b[0] - 0.02, b[1], 0.148)], "green", 0.14, 0.822, (0.22, 0.78))


def build(variant):
    def one(sheet, level):
        p = Part(sheet)
        (first if variant == 1 else second)(p, level)
        return p, None
    return one
