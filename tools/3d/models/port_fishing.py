"""The model port_fishing, built by tools/3d/docks.py, which also paints its texture.

A small harbour basin: the quay with its sheds at the landward end, a curved breakwater with a light on the left,
timber jetties in the middle and a boat slip on the right. Boats lie along y, bow at -y before the turn (degrees).
A piece resets the frame of p.
"""
from docks import *
from models.port_docks import (slab, lane, picture_box, roll, strut, disc, pitched, cells, bollard, fender, quay_ladder,
                               lighthouse, lorry_1950, heap, ventilator)

X, FRONT, SEA = 0.50, -0.80, -2.05
JETTY = 0.066  # height of the timber decks
SLIP = (0.300, 0.465, -0.36, -0.035)  # sides, landward end, height of its foot at the quay's front
WHITE, RED, PLAIN = (0.58, 0.67), (0.43, 0.58), (0.15, 0.85)  # plain bands of house, hull_red and most others
# Paint of a boat: rows of its topsides, strip and rows below the waterline
PAINTS = {"hull": ((0, 0.66), "hull", (0.66, 1)), "hull_blue": ((0, 0.60), "hull_blue", (0.60, 1)), "hull_red": ((0, 0.60), "hull_red", (0.60, 1)),
          "house": (WHITE, "hull_blue", (0.60, 1)), "plates": ((0.02, 0.72), "hull_red", (0.72, 0.92))}
OTHER = (PLAIN, "hull_red", (0.60, 1))


# Small things

def planks(p, x0, y0, x1, y1, z, wide=0.013):
    """Timber deck with its planks across the longer side."""
    ring = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    p.quad(ring if x1 - x0 > y1 - y0 else ring[1:] + ring[:1], "timber", max(x1 - x0, y1 - y0) / wide / 64, x0 + y0)


def pile(p, level, x, y, top, r=0.009):
    if level < 2:
        roll(p, (x, y, DEEP / 2), (x, y, top), r, 4 if level == 0 else 3, "timber", cap="deck", rows=(0.3, 0.7), caps="b" if level == 0 else "")


def lamp(p, level, x, y, turn=0, high=0.17, z=QUAY):
    """Post with one lit head that hangs over local +x."""
    if level:
        return
    p.at(x, y, z, turn)
    strut(p, (0, 0, 0), (0, 0, high), 0.009, "green")
    slab(p, -0.004, -0.007, 0.030, 0.007, high - 0.010, high, "lamp", "green")
    p.at()


def boxes(p, x, y, turn, spec, z=QUAY):
    """Stacks of fish boxes: (dx, dy, height, kind). kind 0 to 9 are mixed ones, a name is the colour of a uniform stack."""
    p.at(x, y, z, turn)
    for k, (a, b, high, kind) in enumerate(spec):
        w, d = 0.019, 0.013
        if isinstance(kind, str):
            slab(p, a - w, b - d, a + w, b + d, 0, high, kind, "stained" if k % 2 else None, PLAIN, offset=0.012 + 0.1 * k)
        else:
            picture_box(p, a - w, b - d, a + w, b + d, 0, high, "fish", 32, kind * 3 + k, "stained" if kind % 2 else None)
    p.at()


def pots(p, x, y, turn, spots, z=QUAY):
    """Lobster pots with round backs at (dx, dy, dz) of spots."""
    p.at(x, y, z, turn)
    for k, (a, b, c) in enumerate(spots):
        w, d, h = 0.017, 0.011, 0.020
        ring = [(-d, 0), (-d * 0.75, h * 0.75), (d * 0.75, h * 0.75), (d, 0)]
        for (e, f), (g, i) in zip(ring, ring[1:]):
            p.quad([(a - w, b + g, c + i), (a - w, b + e, c + f), (a + w, b + e, c + f), (a + w, b + g, c + i)][::-1], "net", 0.05, 0.004 + 0.03 * k, (0.25, 1))
        for s in (-1, 1):
            points = [(a + s * w, b + s * e, c + f) for e, f in ring]
            p.face(points[::-1], [p.sheet.uv("net", 0.01 + e, 1 - f * 30) for e, f in ring[::-1]])
    p.at()


def casks(p, x, y, spots, strip="timber", z=QUAY, r=0.010, high=0.026):
    for a, b in spots:
        roll(p, (x + a, y + b, z), (x + a, y + b, z + high), r, 5, strip, cap=strip, around=0.12, rows=(0.1, 0.9))


def gulls(p, spots):
    for k, (x, y, z) in enumerate(spots):
        a = k * 2.4
        c, s, r = math.cos(a) * 0.010, math.sin(a) * 0.010, 0.4
        foot = [(x + c, y + s, z + 0.007), (x - s * r, y + c * r, z), (x - c, y - s, z + 0.004), (x + s * r, y - c * r, z)]
        for i in range(4):
            p.face([foot[i], foot[(i + 1) % 4], (x, y, z + 0.011)], [p.sheet.uv("house", 0.01 * i, t) for t in (0.66, 0.66, 0.60)])


def rack(p, level, x, y, long, strip, rows=PLAIN, turn=0, high=0.085):
    """Drying rack along y with a net over it."""
    p.at(x, y, QUAY, turn)
    h, foot = long / 2, 0.026
    for s in (-1, 1):
        a, b = -s * (h - 0.010), s * (h - 0.010)
        p.panel([(s * foot, a, 0.014), (s * foot, b, 0.006), (0, b, high), (0, a, high)], strip, 0.012, rows)
    if level == 0:
        for k in (-1, 0, 1):
            strut(p, (0, k * h, 0), (0, k * h, high + 0.010), 0.008, "timber")
        strut(p, (0, -h - 0.008, high), (0, h + 0.008, high), 0.008, "timber")
    p.at()


def tilted(p, y, z, slope, draw):
    """Take over what draw(part) builds, turned so that it rises towards +y, with its origin at y, z."""
    t = Part(p.sheet)
    draw(t)
    c, s, base = math.cos(slope), math.sin(slope), len(p.verts)
    p.verts += [(a, y + c * b - s * h, z + s * b + c * h) for a, b, h in t.verts]
    p.faces += [tuple(i + base for i in f) for f in t.faces]
    p.uvs += t.uvs


# Boats

TRAWLER = ((0, 0.86, 0.02, 0.72), (0.14, 1, 0.15, 0.96), (0.62, 1, 0.61, 0.97), (0.84, 0.72, 0.81, 0.48), (1, 0.03, 0.95, 0.02))
CUTTER = ((0, 0.52, 0.06, 0.22), (0.13, 0.90, 0.17, 0.74), (0.45, 1, 0.45, 0.98), (0.76, 0.80, 0.74, 0.62), (1, 0.03, 0.93, 0.02))


def hull(p, level, long, wide, high, paint, stations, sheer, z=0.0, bulwark=0.012, fore=9, keel=False):
    """Hull in the current frame. stations: place of the deck edge from stern 0 to bow 1, its share of the width, place
    and share of the waterline. From station fore on the deck lies at the rail. Without keel it ends just below the water."""
    upper, strip, lower = PAINTS.get(paint, OTHER)
    if level == 2:
        stations = [stations[k] for k in (0, 2, 4)]
    elif level == 1:
        stations = [stations[k] for k in (0, 1, 3, 4)]
    rows, uv = [], p.sheet.uv
    scale = p.sheet.strips[paint][1] * (upper[1] - upper[0]) / (p.sheet.size * high)
    foot = 0.0 if keel else -0.025
    if not keel:
        upper = (upper[0], min(upper[0] + (upper[1] - upper[0]) * (high - foot) / high, WHITE[1] if paint == "house" else 0.97))
    for t, w, tw, ww in stations:
        rim = high + sheer * max(0, (t - 0.4) / 0.6) ** 2 + sheer * 0.45 * max(0, (0.35 - t) / 0.35) ** 2
        rows.append(((long / 2 - t * long, wide / 2 * w, z + rim), (long / 2 - tw * long, wide / 2 * ww, z + foot), (long / 2 - tw * long, wide * 0.18 * ww, z - 0.05)))
    bands = ((0, 1, paint, upper), (1, 2, strip, lower))[:2 if keel else 1]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):  # b lies nearer the bow
        for hi, lo, name, (t0, t1) in bands:
            for s in (1, -1):
                ring = [b[lo], a[lo], a[hi], b[hi]]
                points = [(s * w, y, h) for y, w, h in ring]
                marks = [uv(name, 0.32 - q[0] * scale, t) for q, t in zip(ring, (t1, t1, t0, t0))]
                p.face(points if s > 0 else points[::-1], marks if s > 0 else marks[::-1])
        flat = level or i >= fore
        sink, inset = (0.001, 0.0) if flat else (bulwark, 0.005)
        (ya, wa, za), (yb, wb, zb) = a[0], b[0]
        ia, ib = max(wa - inset, 0.001), max(wb - inset, 0.001)
        ring = [(ib, yb, zb - sink), (ia, ya, za - sink), (-ia, ya, za - sink), (-ib, yb, zb - sink)]
        p.quad(ring, "timber", wide / 0.012 / 64, i * 0.17)
        if not flat:
            for s in (1, -1):
                ring = [(s * ia, ya, za - sink), (s * ib, yb, zb - sink), (s * wb, yb, zb), (s * wa, ya, za)]
                p.panel(ring if s > 0 else [ring[1], ring[0], ring[3], ring[2]], "house", 0, WHITE)
            for y, w, h, s, there in ((ya, ia, za, 1, i == 0), (yb, ib, zb, -1, i == min(fore, len(rows) - 1) - 1)):  # ends of the well
                if there:
                    p.panel([(-s * w, y, h - sink), (s * w, y, h - sink), (s * w, y, h), (-s * w, y, h)], "house", 0, WHITE)
    a = rows[0]
    for hi, lo, name, band in bands:
        p.panel([(a[lo][1], a[lo][0], a[lo][2]), (-a[lo][1], a[lo][0], a[lo][2]), (-a[hi][1], a[hi][0], a[hi][2]), (a[hi][1], a[hi][0], a[hi][2])], name, 0.3, band)


def trawler(p, level, x, y, turn=0, paint="hull_blue", net="box_green", long=0.42, wide=0.120):
    """Stern trawler: wheelhouse forward, net drum, gallows and ramp aft."""
    p.at(x, y, 0, turn)
    hull(p, level, long, wide, 0.052, paint, TRAWLER, 0.034, fore=3)
    deck = 0.040 if level == 0 else 0.050
    if level == 2:
        slab(p, -0.036, -0.100, 0.036, -0.012, deck, 0.110, "house", "stained")
        p.bar((0, 0.165, deck), (0, 0.165, 0.145), 0.070, "ochre", 0.012)
        return p.at()
    slab(p, -0.038, -0.098, 0.038, 0.000, deck - 0.002, 0.088, "house", "green")  # superstructure and bridge
    slab(p, -0.030, -0.092, 0.030, -0.040, 0.088, 0.112, "cab" if level == 0 else "house", "stained")
    for s in (-1, 1):  # gallows
        p.bar((s * 0.050, 0.172, deck), (s * 0.036, 0.166, 0.140), 0.010, "ochre")
    p.bar((-0.042, 0.166, 0.142), (0.042, 0.166, 0.142), 0.012, "ochre", caps=level == 0)
    if level:
        p.bar((0, -0.05, 0.11), (0, -0.05, 0.21), 0.012, "ochre")
        slab(p, -0.030, 0.105, 0.030, 0.145, deck, 0.080, net)
        slab(p, -0.030, 0.030, 0.030, 0.080, deck, 0.066, "box_ochre")
        return p.at()
    slab(p, -0.034, -0.097, 0.034, -0.036, 0.112, 0.116, "house", "stained", WHITE)
    roll(p, (0.018, -0.016, 0.086), (0.018, -0.014, 0.126), 0.010, 6, "ochre", 0.009, cap="dark", around=0.4, rows=(0.2, 0.8))
    slab(p, -0.032, -0.034, -0.014, -0.004, 0.088, 0.098, "box_ochre", "house", PLAIN)  # raft
    strut(p, (0, -0.055, 0.114), (0, -0.055, 0.215), 0.009, "ochre", 0.007)
    strut(p, (-0.020, -0.055, 0.165), (0.020, -0.055, 0.165), 0.007, "ochre")
    slab(p, -0.014, -0.064, 0.014, -0.058, 0.128, 0.134, "house", rows=WHITE)  # radar
    for s in (-1, 1):  # stays to the gallows, otter boards
        strut(p, (0, -0.055, 0.205), (s * 0.034, 0.166, 0.144), 0.006, "dark")
        slab(p, s * 0.0615 - 0.003, 0.120, s * 0.0615 + 0.003, 0.160, 0.034, 0.066, "box_red", rows=PLAIN)
    roll(p, (-0.028, 0.021, 0.050), (0.028, 0.021, 0.050), 0.011, 6, "rope", caps="ab", cap="ochre")  # winch
    slab(p, -0.019, 0.046, 0.019, 0.080, deck, 0.052, "green", "timber")  # hatch, boxes beside it
    for a, b, h, k in ((-0.040, 0.060, 0.026, "box_blue"), (0.040, 0.050, 0.022, 3), (0.040, 0.078, 0.016, "box_ochre")):
        slab(p, a - 0.012, b - 0.012, a + 0.012, b + 0.012, deck, deck + h, k if isinstance(k, str) else "fish", "stained", PLAIN if isinstance(k, str) else (0, 1))
    roll(p, (-0.030, 0.124, 0.064), (0.030, 0.124, 0.064), 0.019, 6, net, caps="", rows=PLAIN)  # net drum
    for s, a, b in ((-1, "X", "x"), (1, "x", "X")):
        disc(p, s * 0.031, 0.124, 0.064, 0.024, 7, "ochre", a)
    heap(p, 0.0, 0.176, 0.030, 0.016, 0.018, net, deck, 5, local=True)
    p.quad([(0.020, long / 2 + 0.002, 0.004), (-0.020, long / 2 + 0.002, 0.004), (-0.020, long / 2 + 0.002, 0.060), (0.020, long / 2 + 0.002, 0.060)], "dark")  # ramp
    p.at()


def cutter(p, level, x, y, turn=0, paint="hull_red", net="box_blue", sail=None, long=0.30, wide=0.092, z=0.0, keel=False):
    """Wooden cutter: wheelhouse aft, mast with a derrick before the hold; sail is the strip of a steadying sail."""
    p.at(x, y, z, turn)
    k = long / 0.30
    hull(p, level, long, wide, 0.042, paint, CUTTER, 0.030, bulwark=0.011, fore=3, keel=keel)
    deck = 0.032 if level == 0 else 0.041
    if level == 2:
        slab(p, -0.024, 0.040 * k, 0.024, 0.090 * k, deck, 0.095, "house", "timber")
        p.bar((0, -0.050 * k, deck), (0, -0.050 * k, 0.19), 0.013, "ochre")
        return p.at()
    y0, y1 = 0.036 * k, 0.082 * k
    if level:
        slab(p, -0.024, y0, 0.024, y1, deck, 0.094, "house", "timber")
        p.bar((0, -0.050 * k, deck), (0, -0.050 * k, 0.19), 0.011, "ochre")
        slab(p, -0.020, -0.030 * k, 0.020, 0.012 * k, deck, 0.056, net)
        return p.at()
    slab(p, -0.024, y0, 0.024, y1 + 0.016, deck - 0.002, 0.062, "house", "timber", WHITE)
    slab(p, -0.021, y0 + 0.002, 0.021, y1, 0.062, 0.083, "cab", "")
    slab(p, -0.026, y0 - 0.005, 0.026, y1 + 0.004, 0.083, 0.088, "house", "green", WHITE)
    roll(p, (0.012, y1 + 0.009, 0.060), (0.012, y1 + 0.009, 0.104), 0.005, 5, "dark", cap="dark")
    m = -0.050 * k
    roll(p, (0, m, deck), (0, m, 0.205), 0.0062, 5, "ochre", 0.004, caps="b", rows=(0.2, 0.8))
    strut(p, (0, m, 0.075), (0.012, y0 - 0.012, 0.135), 0.0075, "ochre")
    strut(p, (0, m, 0.195), (0.012, y0 - 0.012, 0.135), 0.006, "dark")
    strut(p, (0, m, 0.196), (0, -long / 2 + 0.010, 0.072), 0.006, "dark")
    slab(p, -0.017, -0.028 * k, 0.017, 0.002 * k, deck, 0.046, "timber", "box_grey", (0.3, 1))  # hold
    heap(p, 0.0, 0.018 * k, 0.024, 0.012, 0.022, net, deck, 4, local=True)
    slab(p, 0.022, -0.040 * k, 0.038, -0.016 * k, deck, 0.052, "fish", "stained")
    if sail:  # mizzen
        a = 0.108 * k
        strut(p, (0, a, deck), (0, a, 0.170), 0.008, "ochre", 0.006)
        ring = [(0.001, a + 0.004, 0.066), (0.001, a + 0.052, 0.072), (0.001, a + 0.004, 0.164)]
        uvs = [p.sheet.uv(sail, u, t) for u, t in ((0.012, 0.85), (0.06, 0.85), (0.012, 0.15))]
        p.face(ring, uvs)
        p.face([(-0.001, *q[1:]) for q in ring[::-1]], uvs[::-1])
    p.at()


def open_boat(p, level, x, y, turn=0, paint="box_red", load=None, long=0.100, wide=0.038):
    """Open boat with thwarts; load is the strip of a net in it."""
    if level == 2:
        return
    p.at(x, y, 0, turn)
    a, w, h = long / 2, wide / 2, 0.018
    uv, rows = p.sheet.uv, WHITE if paint == "house" else PLAIN
    rim = [(0, -a, h * 1.5), (w * 0.86, -a * 0.35, h * 1.05), (w, a * 0.35, h), (w * 0.66, a, h * 1.15), (-w * 0.66, a, h * 1.15), (-w, a * 0.35, h), (-w * 0.86, -a * 0.35, h * 1.05)]
    foot = [(b * 0.7, c * 0.86, -0.012) for b, c, _ in rim]
    for k in range(7):
        j = (k + 1) % 7
        p.face([foot[k], foot[j], rim[j], rim[k]], [uv(paint, 0.012 + (k + i) * 0.012, t) for i, t in ((0, rows[1]), (1, rows[1]), (1, rows[0]), (0, rows[0]))])
    p.face(rim, [uv("house", q[1], 0.62) for q in rim])
    if level == 0:
        inner = [(b * 0.74, c * 0.86, d + 0.0015) for b, c, d in rim]
        p.face(inner, [uv("dark", q[1], 0.5) for q in inner])
        for k, b in enumerate((-0.25, 0.40)):
            t = w * (0.78, 0.82)[k]
            p.quad([(-t, b * a - 0.004, h * 1.32), (t, b * a - 0.004, h * 1.32), (t, b * a + 0.004, h * 1.32), (-t, b * a + 0.004, h * 1.32)], "crate", 0.02, 0.012, (0.35, 0.6))
        if load:
            heap(p, 0, a * 0.32, w * 0.72, a * 0.30, 0.016, load, h * 1.05, 5, local=True)
        elif paint in ("house", "green"):
            slab(p, -0.006, a * 0.94, 0.006, a * 1.12, 0.012, 0.036, "dark", "hull_red", (0.2, 0.8))  # outboard engine
    p.at()


# The harbour

PATH = ((-0.420, -0.80), (-0.420, -1.20), (-0.412, -1.45), (-0.384, -1.64), (-0.328, -1.79), (-0.235, -1.90), (-0.110, -1.957), (0.060, -1.970))
SECTION = ((0.040, -0.04), (0.040, QUAY), (-0.018, QUAY), (-0.018, 0.108), (-0.034, 0.108), (-0.040, 0.050), (-0.062, -0.04))  # towards the basin +, height


def breakwater(p, level):
    """Mole with a parapet and a slope of boulders on the sea side; round head with the light."""
    path = [np.array(q) for q in PATH]
    if level:
        path = [path[k] for k in ((0, 1, 3, 4, 5, 7) if level == 1 else (0, 2, 4, 7))]
    dirs = [(b - a) / np.linalg.norm(b - a) for a, b in zip(path, path[1:])]
    norms = []
    for k in range(len(path)):
        d = dirs[max(k - 1, 0)] + dirs[min(k, len(dirs) - 1)]
        d /= np.linalg.norm(d)
        norms.append(np.array((-d[1], d[0])) / max(d @ dirs[min(k, len(dirs) - 1)], 0.5))
    section = SECTION if level < 2 else (SECTION[0], SECTION[1], (-0.034, QUAY), SECTION[-1])
    looks = (("quay", (0, 1)), ("deck", (0.05, 0.45)), ("quay", (0.2, 0.5)), ("quay", (0, 0.15)), ("deck", (0.1, 0.4)), ("coal", (0, 1))) if level < 2 else (("quay", (0, 1)), ("deck", (0.05, 0.45)), ("deck", (0.1, 0.9)))
    for k in range(len(path) - 1):
        for (o, z), (u, h), (strip, rows) in zip(section, section[1:], looks):
            a, b, c, d = ((*(path[i] + norms[i] * w), e) for i, w, e in ((k, o, z), (k + 1, o, z), (k + 1, u, h), (k, u, h)))
            p.panel([b, a, d, c] if h > z else [d, c, b, a], strip, k * 0.21, rows)
    if level == 2:
        slab(p, 0.03, -2.04, 0.15, -1.91, -0.04, QUAY + 0.012, "quay", "deck")
        slab(p, 0.070, -2.000, 0.110, -1.955, QUAY + 0.012, 0.19, "house", "", WHITE)
        slab(p, 0.070, -2.000, 0.110, -1.955, 0.19, 0.30, "hull_red", rows=RED)
        slab(p, 0.076, -1.994, 0.104, -1.961, 0.30, 0.335, "lamp", "dark")
        return
    p.panel([(-0.438, FRONT, 0.075), (-0.461, FRONT, 0.075), (-0.454, FRONT, 0.108), (-0.438, FRONT, 0.108)], "quay", 0, (0.2, 0.5))
    x, y, n = 0.095, -1.975, 10 if level == 0 else 6
    roll(p, (x, y, -0.06), (x, y, QUAY + 0.004), 0.072, n, "quay", 0.066, cap="deck", around=0.36)
    lighthouse(p, level, x, y, QUAY + 0.004, 0.265, 0.027)
    rng = np.random.default_rng(11)

    def rock(x, y, top, r, face):
        """Block that leans on the mole; face is the direction of the sea. Its hidden side is left out."""
        turn, uv = face + rng.uniform(-0.35, 0.35), p.sheet.uv
        c, s, long = math.cos(turn), math.sin(turn), r * rng.uniform(1.0, 1.4)
        out = [(x + c * a - s * b, y + s * a + c * b, h) for a, b, h in (
            (-r, -long, -0.03), (r, -long, -0.03), (r * 1.1, long, -0.03), (-r, long, -0.03),
            (-r, -long * 0.8, top + 0.010), (r * 0.6, -long * 0.7, top - rng.uniform(0, 0.008)), (r * 0.5, long * 0.8, top - rng.uniform(0.004, 0.014)), (-r, long * 0.7, top + 0.006))]
        u, t = rng.uniform(0, 1), rng.choice((0.06, 0.32, 0.56, 0.80))
        for ring in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7)):
            p.face([out[k] for k in ring], [uv("deck", u + d, t + e) for d, e in ((0, 0.12), (0.03, 0.12), (0.03, 0), (0, 0))])

    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        count = max(round(np.linalg.norm(b - a) / (0.046 if level == 0 else 0.085)), 2)
        for i in range(count):
            f = (i + 0.5) / count
            o, top, r = ((0.046, 0.050, 0.019), (0.058, 0.016, 0.020))[i % 2] if level == 0 else (0.052, 0.034, 0.024)
            q, m = a + (b - a) * f, norms[k] * (1 - f) + norms[k + 1] * f
            rock(*(q - m * o), top + rng.uniform(-0.008, 0.008), r, math.atan2(-m[1], -m[0]))
    if level:
        return
    for k in range(4):
        a = -1.60 + k * 0.72
        rock(x + 0.066 * math.cos(a), y + (0.050 if math.sin(a) < 0 else 0.066) * math.sin(a), 0.020, 0.018, a)
    for x, y, turn in ((-0.426, -1.02, 0), (-0.420, -1.40, 8), (-0.300, -1.835, 50)):
        lamp(p, level, x, y, turn)
    for x, y in ((-0.390, -0.95), (-0.390, -1.37)):
        bollard(p, level, x, y)
    # gear of the boats laid out along the mole
    heap(p, -0.408, -1.140, 0.024, 0.050, 0.024, "box_ochre", sides=6)
    boxes(p, -0.400, -1.480, 82, ((-0.022, 0, 0.026, "box_blue"), (0.022, 0.002, 0.036, 2)))
    pots(p, -0.268, -1.876, -40, ((-0.020, 0, 0), (0.018, 0, 0), (0, 0, 0.015)))
    for k, (x, y, face) in enumerate(((-0.379, -1.06, "x"), (-0.379, -1.16, "x"), (-0.378, -1.26, "x"))):
        disc(p, x, y, 0.036, 0.016, 6, "tyres", face, (k, 40))
    quay_ladder(p, -0.380, -0.88, "r")


def slipway(p, level):
    """Ramp in a notch of the quay with a cutter hauled up for painting."""
    x0, x1, top, foot = SLIP
    m = (x0 + x1) / 2
    p.panel([(x0, FRONT, foot), (x1, FRONT, foot), (x1, top, QUAY), (x0, top, QUAY)], "deck", 0.1)
    if level == 2:
        slab(p, m - 0.035, -0.68, m + 0.035, -0.44, 0.03, 0.12, "hull_red", "timber", (0, 0.6))
        return
    slope = math.atan2(QUAY - foot, top - FRONT)

    def draw(t):
        if level == 0:
            for s in (-1, 1):  # rails and cradle
                slab(t, m + s * 0.030 - 0.004, -0.170, m + s * 0.030 + 0.004, 0.215, 0, 0.005, "steel", sides="rl")
            for y in (-0.085, 0.0, 0.085):
                slab(t, m - 0.044, y - 0.008, m + 0.044, y + 0.008, 0.005, 0.019, "timber", rows=(0.3, 1), sides="frbl")
                for s in (-1, 1) if y else ():
                    strut(t, (m + s * 0.041, y, 0.014), (m + s * 0.036, y, 0.076), 0.008, "timber")
            roll(t, (m, 0.137, 0.030), (m, 0.129, 0.030), 0.012, 6, "ochre", caps="ab")  # screw
        cutter(t, level, m, 0, 180, "plates", "box_ochre", z=0.066, keel=level == 0)

    tilted(p, -0.590, foot + (0.21) * (QUAY - foot) / (top - FRONT), slope, draw)
    if level:
        return
    for x, s in ((x0 - 0.010, 1), (x1 + 0.012, -1)):  # railings beside the notch
        strut(p, (x, -0.78, QUAY + 0.026), (x, top, QUAY + 0.026), 0.007, "steel")
        for k in range(3):
            y = -0.778 + 0.207 * k
            strut(p, (x, y, QUAY), (x, y, QUAY + 0.026), 0.007, "steel")
    slab(p, m - 0.022, -0.352, m + 0.022, -0.328, QUAY, QUAY + 0.022, "green", "dark")  # winch
    roll(p, (m - 0.018, -0.352, QUAY + 0.020), (m + 0.018, -0.352, QUAY + 0.020), 0.011, 6, "rope", caps="ab")
    casks(p, x0 - 0.030, -0.44, ((0, 0), (-0.002, -0.024)), "box_red", r=0.008, high=0.016)


def jetties(p, level):
    """Timber decks on piles: a long one with a head, a finger across it for the open boats."""
    low = JETTY - 0.014
    decks = ((-0.036, -1.610, 0.036, FRONT), (-0.090, -1.680, 0.370, -1.610), (0.036, -1.330, 0.360, -1.285))
    for x0, y0, x1, y1 in decks[:3 if level < 2 else 2]:
        planks(p, x0, y0, x1, y1, JETTY)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            if a[1] != b[1] or a[1] not in (FRONT, -1.610) or x1 > 0.3 and level < 2:
                p.panel([(*a, low), (*b, low), (*b, JETTY), (*a, JETTY)], "timber", 0, (0.3, 0.7))
    if level == 2:
        return
    for k in range(6 if level == 0 else 3):
        y = -0.90 - k * (0.128 if level == 0 else 0.30)
        for s in (-1, 1):
            pile(p, level, s * 0.040, y, JETTY + (0.022 if k % 2 == 0 else 0.0))
    for k in range(4 if level == 0 else 2):
        x = -0.07 + k * (0.140 if level == 0 else 0.42)
        for y in (-1.685, -1.606) if level == 0 else (-1.685,):
            pile(p, level, x, y, JETTY + 0.022)
    for x, y in ((0.190, -1.335), (0.355, -1.335), (0.355, -1.280)) if level == 0 else ((0.355, -1.335),):
        pile(p, level, x, y, JETTY + 0.020)
    if level:
        slab(p, 0.250, -1.670, 0.340, -1.625, JETTY, JETTY + 0.030, "box_blue")
        slab(p, -0.030, -1.200, 0.002, -1.140, JETTY, JETTY + 0.030, "box_ochre")
        return
    for x, y, turn in ((-0.024, -1.02, 0), (0.024, -1.44, 180)):
        lamp(p, level, x, y, turn, 0.15, JETTY)
    boxes(p, -0.018, -1.170, 90, ((-0.022, 0, 0.034, "box_ochre"), (0.021, 0, 0.026, "box_blue")), JETTY)
    boxes(p, 0.270, -1.645, 0, ((-0.022, 0.012, 0.036, "box_blue"), (0.022, 0.012, 0.028, 1), (0.0, -0.018, 0.018, "box_red")), JETTY)
    pots(p, 0.140, -1.648, 0, ((-0.020, 0.004, 0), (0.020, 0.004, 0), (0, 0.004, 0.015)), JETTY)
    heap(p, 0.010, -1.640, 0.036, 0.024, 0.024, "box_green", JETTY, 6)
    heap(p, 0.014, -1.530, 0.018, 0.036, 0.020, "box_red", JETTY, 5)
    for k, (x, y, face) in enumerate(((-0.0375, -0.965, "X"), (-0.0375, -1.090, "X"), (0.0375, -0.965, "x"), (0.0375, -1.090, "x"), (0.12, -1.6815, "Y"), (0.26, -1.6815, "Y"))):
        disc(p, x, y, 0.044, 0.015, 6, "tyres", face, (k * 3, 40))


def quay(p, level):
    x0, x1, top, foot = SLIP
    corners = ((-X, FRONT), (x0, FRONT), (x0, top), (x1, top), (x1, FRONT), (X, FRONT), (X, 0), (-X, 0), (-X, FRONT))
    for k, (a, b) in enumerate(zip(corners, corners[1:])):
        if k != 2:
            p.wall_of(a, b, -0.04, QUAY, "quay", k * 0.13)
    slab(p, -X + 0.02, FRONT + 0.02, X - 0.02, -0.02, DEEP, -0.038, "dark", "")
    lanes = ((-X, FRONT, x0, -0.700, "deck", (0, 0.5)), (-X, -0.700, x0, -0.455, "deck", (0.5, 1)), (-X, -0.455, x0, top, "asphalt", (0, 1)),
             (-X, top, X, -0.18, "deck", (0.5, 1)), (-X, -0.18, X, 0, "deck", (0, 0.5)), (x1, FRONT, X, top, "deck", (0.1, 0.4)))
    if level == 2:
        lanes = ((-X, FRONT, x0, top, "deck", (0, 1)), (-X, top, X, 0, "deck", (0, 1)), lanes[-1])
    for k, (a, b, c, d, strip, rows) in enumerate(lanes):
        lane(p, a, b, c, d, QUAY, strip, rows, k * 0.23)
    if level:
        return
    slab(p, -0.380, FRONT, x0, FRONT + 0.012, QUAY, QUAY + 0.006, "quay", None, (0, 0.15), "bf")
    for x in (-0.345, -0.215, 0.085, 0.245):
        bollard(p, level, x, FRONT + 0.022)
    for k, x in enumerate((-0.270, -0.160, 0.270)):
        disc(p, x, FRONT - 0.003, 0.040, 0.016, 6, "tyres", "Y", (k * 5, 40))
    quay_ladder(p, 0.130, FRONT, "f")
    for x, y in ((-X, -0.25), (-X, -0.55), (X, -0.20)):
        fender(p, x, y, "l" if x < 0 else "r")


def cold_store(p, level):
    """White insulated store with an ice tower; the chute runs out over a boat at the quay."""
    x0, y0, x1, y1, top = -0.480, -0.690, -0.225, -0.480, QUAY + 0.135
    slab(p, x0, y0, x1, y1, QUAY, top, "render", "steel" if level else "stained")
    a, b, c, d, high = -0.375, -0.672, -0.260, -0.572, 0.418
    slab(p, a, b, c, d, top, high - (0.030 if level < 2 else 0), "house", "steel", WHITE)
    if level == 2:
        return
    pitched(p, a, b, c, d, high - 0.030, high, "roof_grey", "house", 0.006, plain=True)
    m, end = -0.318, (-0.905, 0.155)
    p.bar((m, b, 0.300), (m, *end), 0.026, "steel", 0.020)
    if level:
        return
    slab(p, x0 - 0.004, y0 - 0.004, x1 + 0.004, y1 + 0.004, top - 0.022, top + 0.006, "hull_blue", "stained", (0.43, 0.58))  # painted band and roof edge
    slab(p, a - 0.003, b - 0.003, c + 0.003, d + 0.003, 0.330, 0.350, "hull_blue", "", (0.43, 0.58))
    p.quad([(c + 0.003, b + 0.035, top + 0.006), (c + 0.003, d - 0.030, top + 0.006), (c + 0.003, d - 0.030, top + 0.070), (c + 0.003, b + 0.035, top + 0.070)], "render", 1 / 24, 4 / 24, (0.4, 1))
    slab(p, m - 0.020, b - 0.030, m + 0.020, b, 0.290, 0.325, "green", rows=PLAIN)  # head of the chute
    roll(p, (m, end[0] + 0.004, end[1] + 0.006), (m, end[0] - 0.006, end[1] - 0.030), 0.012, 6, "dark", 0.010, caps="")
    for s in (-1, 1):  # trestle
        strut(p, (m + s * 0.028, FRONT + 0.030, QUAY), (m + s * 0.012, FRONT + 0.030, 0.212), 0.009, "steel")
    strut(p, (m - 0.026, FRONT + 0.030, QUAY + 0.050), (m + 0.018, FRONT + 0.030, 0.180), 0.007, "steel")
    slab(p, x1, y0 + 0.020, x1 + 0.030, y1 - 0.010, QUAY, QUAY + 0.016, "quay", "deck", (0, 0.5), "frb")  # bank with its canopy
    p.panel([(x1 + 0.036, y0 + 0.012, QUAY + 0.076), (x1 + 0.036, y1 - 0.006, QUAY + 0.076), (x1, y1 - 0.006, QUAY + 0.088), (x1, y0 + 0.012, QUAY + 0.088)], "iron")
    for k in range(2):  # insulated doors
        y = y0 + 0.055 + k * 0.095
        p.quad([(x1 + 0.003, y - 0.022, QUAY + 0.017), (x1 + 0.003, y + 0.022, QUAY + 0.017), (x1 + 0.003, y + 0.022, QUAY + 0.070), (x1 + 0.003, y - 0.022, QUAY + 0.070)], "green", 0.05, 0.01, PLAIN)
    for x in (-0.445, -0.400):  # condensers
        slab(p, x - 0.016, -0.540, x + 0.016, -0.500, top + 0.006, top + 0.030, "box_grey", "dark", PLAIN)
    slab(p, -0.300, -0.545, -0.262, -0.500, top + 0.006, top + 0.024, "box_ochre", "stained", PLAIN)
    boxes(p, -0.205, -0.555, 90, ((0, 0, 0.028, 4),), QUAY + 0.016)


def auction_hall(p, level):
    """Fish market along the quay: arcade to the water, where the catch stands in rows of boxes."""
    cx, cy, back, wall, face, half, bays = 0.045, -0.575, -0.085, 0.020, 0.085, 0.205, 7
    eave, ridge = QUAY + 0.092, QUAY + 0.160
    p.at(cx, cy, 0, -90)  # local x looks to the water, local y runs to the right
    if level == 2:
        slab(p, back, -half, face, half, QUAY, eave, "render", "")
        pitched(p, back, -half, face, half, eave, ridge, "roof", "render", plain=True)
        return p.at()
    step = 2 * half / bays
    cells(p, (back, half), (back, -half), QUAY, eave, "wdwwdww" if level == 0 else "wdww")
    for s in (-1, 1):
        a, b = ((back, -half), (face, -half)) if s < 0 else ((face, half), (back, half))
        cells(p, a, b, QUAY, eave, "bwb"[:3] if level == 0 else "w", s + 2)
    p.panel([(wall, -half, QUAY), (wall, half, QUAY), (wall, half, eave), (wall, -half, eave)], "dark")
    pitched(p, back, -half, face, half, eave, ridge, "roof", "render", 0.014)
    spring, crown = QUAY + 0.058, QUAY + 0.078
    if level:
        p.panel([(face, -half, spring), (face, half, spring), (face, half, eave), (face, -half, eave)], "render", 0.004, (0.55, 0.75))
        for k in range(4):
            y = -half + 0.014 + k * (2 * half - 0.028) / 3
            slab(p, face - 0.02, y - 0.012, face, y + 0.012, QUAY, spring, "render", "", (0.55, 0.75), "frb")
        for k, strip in enumerate(("box_blue", "box_ochre", "box_red")):
            slab(p, face - 0.045, -0.135 + 0.135 * k - 0.04, face - 0.022, -0.135 + 0.135 * k + 0.04, QUAY, QUAY + 0.034, strip, sides="r")
        slab(p, -0.018, -0.018, 0.018, 0.018, ridge - 0.012, ridge + 0.038, "house", "", WHITE)
        roll(p, (0, 0, ridge + 0.038), (0, 0, ridge + 0.072), 0.031, 4, "green", 0.002, "", around=0.4, phase=math.pi / 4)
        return p.at()
    lane(p, wall, -half, face, half, QUAY + 0.006, "deck", (0.05, 0.3))
    uv = p.sheet.uv
    for k in range(bays + 1):
        y = -half + k * step
        a, b = max(y - 0.008, -half + 0.002), min(y + 0.008, half - 0.002)
        slab(p, face - 0.014, a, face, b, QUAY, crown, "render", "", (0.55, 0.75), "frb")
        if k < bays:
            c = min(y + step - 0.008, half)
            p.quad([(face, y, crown), (face, y + step, crown), (face, y + step, eave), (face, y, eave)], "render", 0.03, 0.004, (0.55, 0.75))
            for e, f, order in ((b, b + 0.015, 1), (c, c - 0.015, -1)):  # corners of the arch
                p.face([(face, e, spring), (face, f, crown), (face, e, crown)][::order], [uv("render", 0.01 + u, t) for u, t in ((0, 0.75), (0.01, 0.6), (0, 0.6))][::order])
            slab(p, face - 0.034, y + step / 2 - 0.009, face - 0.018, y + step / 2 + 0.009, eave - 0.014, eave - 0.008, "lamp", sides="r")
    slab(p, face, -half, face + 0.004, half, eave - 0.012, eave - 0.004, "hull_blue", rows=RED, sides="frb")
    # bell turret with lit dials
    slab(p, -0.018, -0.018, 0.018, 0.018, ridge - 0.012, ridge + 0.038, "house", "", WHITE)
    for s, key in ((1, "x"), (-1, "X")):
        disc(p, s * 0.020, 0, ridge + 0.021, 0.0125, 8, "lamp", key)
    roll(p, (0, 0, ridge + 0.038), (0, 0, ridge + 0.072), 0.031, 4, "green", 0.002, "", around=0.4, phase=math.pi / 4)
    p.at()
    kinds = ("box_blue", 1, "box_ochre", 4, "box_red", 2, "box_blue")
    for k in range(bays):
        x = cx - half + (k + 0.5) * step
        own = isinstance(kinds[k], str)  # only the faces that show between the pillars
        slab(p, x - 0.019, -0.652, x + 0.019, -0.628, QUAY + 0.006, QUAY + 0.030 + 0.008 * (k % 3), kinds[k] if own else "fish", "stained", PLAIN if own else (0, 1), "f", 0.012 + 0.1 * k)
    for x, y, turn, spec in ((-0.090, -0.700, 0, ((-0.040, 0, 0.018, 0), (0, 0.002, 0.030, "box_ochre"), (0.040, 0, 0.018, 3))),
                             (0.135, -0.696, 3, ((-0.040, 0, 0.034, "box_blue"), (0, 0, 0.022, 1), (0.040, 0.002, 0.034, "box_red"))),
                             (0.222, -0.722, 84, ((0, 0, 0.026, "box_ochre"),))):
        boxes(p, x, y, turn, spec)


def net_lofts(p, level):
    """Three narrow boarded houses, gables to the harbour; nets are hoisted to the lofts."""
    looks = (("box_red", "roof_grey", 0.112), ("box_ochre", "roof", 0.100), ("box_blue", "roof_grey", 0.118))
    for k, (strip, roof, high) in enumerate(looks):
        x0, x1, y0, y1 = -0.480 + 0.112 * k, -0.380 + 0.112 * k, -0.285 + 0.012 * (k % 2), -0.050
        m, eave, ridge = (x0 + x1) / 2, QUAY + high, QUAY + high + 0.062
        slab(p, x0, y0, x1, y1, QUAY, eave, strip, "", PLAIN, offset=0.012)
        pitched(p, x0, y0, x1, y1, eave, ridge, roof, None, 0.008, over=0.010, plain=True)
        for y, a, b in ((y0, x0, x1), (y1, x1, x0)):
            p.face([(a, y, eave), (b, y, eave), (m, y, ridge)], [p.sheet.uv(strip, u, t) for u, t in ((0.012, 0.8), (0.09, 0.8), (0.05, 0.2))])
        if level:
            continue
        for z, w, h, s, n in ((QUAY + 0.002, 0.030, 0.052, 34 / 1024, 68 / 1024), (eave - 0.018, 0.022, 0.040, 34 / 1024, 34 / 1024)):  # doors below and in the loft
            p.quad([(m - w / 2, y0 - 0.002, z), (m + w / 2, y0 - 0.002, z), (m + w / 2, y0 - 0.002, z + h), (m - w / 2, y0 - 0.002, z + h)], "shed", n, s, (28 / 66, 0.94))
        for s in (-1, 1):  # windows, white corner boards
            p.quad([(m + s * 0.032 - 0.009, y0 - 0.002, QUAY + 0.026), (m + s * 0.032 + 0.009, y0 - 0.002, QUAY + 0.026), (m + s * 0.032 + 0.009, y0 - 0.002, QUAY + 0.048), (m + s * 0.032 - 0.009, y0 - 0.002, QUAY + 0.048)], "glass", 2 / 64, k * 0.1, (0.05, 0.9))
            p.quad([(m + s * 0.048 - 0.003, y0 - 0.0025, QUAY), (m + s * 0.048 + 0.003, y0 - 0.0025, QUAY), (m + s * 0.048 + 0.003, y0 - 0.0025, eave), (m + s * 0.048 - 0.003, y0 - 0.0025, eave)], "house", 0.02, 0, WHITE)
        strut(p, (m, y0 + 0.004, ridge - 0.012), (m, y0 - 0.036, ridge - 0.012), 0.009, "timber")
        roll(p, (m + 0.022, -0.105, eave + 0.028), (m + 0.022, -0.105, ridge + 0.022), 0.008, 4, "roof", cap="dark", rows=(0.76, 0.96))
        net = ("net", "box_green", "box_ochre")[k]  # a net hangs from the beam
        a, b, z0, z1 = m - 0.020, m + 0.020, QUAY + 0.030 + 0.010 * k, ridge - 0.018
        ring = [(a, y0 - 0.030, z0), (b, y0 - 0.030, z0), (m + 0.004, y0 - 0.028, z1), (m - 0.004, y0 - 0.028, z1)]
        p.quad(ring, net, 0.08, 0.012, PLAIN)
        p.quad([ring[1], ring[0], ring[3], ring[2]], net, 0.08, 0.012, PLAIN)


def cannery(p, level):
    """Brick cannery with a tall chimney, and two smoke kilns with louvred cowls."""
    x0, y0, x1, y1, eave, ridge = -0.080, -0.300, 0.110, -0.050, QUAY + 0.105, QUAY + 0.165
    for a, b, n in (((x0, y0), (x1, y0), 3), ((x1, y0), (x1, y1), 4), ((x1, y1), (x0, y1), 3), ((x0, y1), (x0, y0), 4)):
        p.quad([(*a, QUAY), (*b, QUAY), (*b, eave), (*a, eave)], "brick", n / 16, n / 16)
    pitched(p, x0, y0, x1, y1, eave, ridge, "roof_grey", "roof")
    cx, cy, n = 0.140, -0.075, (8, 5, 4)[level]
    roll(p, (cx, cy, QUAY), (cx, cy, 0.418), 0.021, n, "roof", 0.014, cap="dark", rows=(0.76, 0.96))
    for k in range(2):
        a, b, c, d = 0.128 + 0.078 * k, -0.300, 0.202 + 0.078 * k, -0.215
        slab(p, a, b, c, d, QUAY, QUAY + 0.090, "brick" if level == 2 else "roof", "", (0.76, 0.96))
        p.at((a + c) / 2, (b + d) / 2)
        w = (c - a) / 2 + 0.005
        roll(p, (0, 0, QUAY + 0.090), (0, 0, QUAY + 0.165), w * 1.45, 4, "iron", 0.017, "b" if level else "", "dark", around=0.4, phase=math.pi / 4)
        if level == 0:
            slab(p, -0.012, -0.012, 0.012, 0.012, QUAY + 0.158, QUAY + 0.182, "dark", "")
            roll(p, (0, 0, QUAY + 0.180), (0, 0, QUAY + 0.198), 0.025, 4, "iron", 0.002, "", around=0.2, phase=math.pi / 4)
            p.quad([(-0.014, -0.0445, QUAY), (0.014, -0.0445, QUAY), (0.014, -0.0445, QUAY + 0.056), (-0.014, -0.0445, QUAY + 0.056)], "shed", 34 / 1024, 34 / 1024, (28 / 66, 0.94))
        p.at()
    if level:
        return
    roll(p, (cx, cy, 0.396), (cx, cy, 0.406), 0.0175, 8, "dark", caps="b", around=0.3)
    m = (x0 + x1) / 2
    p.quad([(m - 0.026, y0 - 0.003, QUAY), (m + 0.026, y0 - 0.003, QUAY), (m + 0.026, y0 - 0.003, QUAY + 0.062), (m - 0.026, y0 - 0.003, QUAY + 0.062)], "shed", 68 / 1024, 34 / 1024, (28 / 66, 0.94))
    slab(p, m - 0.040, y0 - 0.026, m + 0.040, y0, QUAY + 0.072, QUAY + 0.077, "green", sides="frl")
    ventilator(p, m, -0.235, ridge - 0.006)
    casks(p, 0.180, -0.150, ((0, 0), (0.024, 0.004), (0.010, 0.024)))
    heap(p, 0.205, -0.075, 0.030, 0.026, 0.030, "timber", sides=6)  # wood for the kilns


def yard(p, level):
    """Net racks, derrick, lorries, fuel pump and the clutter between the houses."""
    racks = ((0.338, -0.170, 0.200, "box_green"), (0.398, -0.170, 0.200, "box_blue"), (0.458, -0.170, 0.200, "box_red"))
    for x, y, long, strip in racks:
        rack(p, level, x, y, long, strip)
    if level == 2:
        return
    # derrick at the head of the quay, swinging a catch ashore
    x, y = 0.180, -0.768
    tip = (x - 0.045, y - 0.105, QUAY + 0.215)
    if level:
        p.bar((x, y, QUAY), (x, y, QUAY + 0.20), 0.016, "ochre")
        p.bar((x, y, QUAY + 0.04), tip, 0.013, "ochre")
        for a, y, turn, strip in ((-0.030, -0.402, 91, "house"), (0.020, -0.742, 87, "box_ochre")):
            lorry_1950(p, level, a, y, turn, strip)
        for a, b, strip in ((-0.090, -0.700, "box_ochre"), (0.135, -0.696, "box_blue"), (0.262, -0.560, "box_red")):
            slab(p, a - 0.05 + 0.03 * (b > -0.6), b - 0.014 - 0.03 * (b > -0.6), a + 0.05 - 0.03 * (b > -0.6), b + 0.014 + 0.03 * (b > -0.6), QUAY, QUAY + 0.030, strip)
        return
    slab(p, x - 0.018, y - 0.018, x + 0.018, y + 0.018, QUAY, QUAY + 0.012, "deck", rows=(0.1, 0.3))
    roll(p, (x, y, QUAY + 0.010), (x, y, QUAY + 0.200), 0.010, 6, "ochre", 0.007, rows=PLAIN)
    p.bar((x, y, QUAY + 0.040), tip, 0.012, "ochre", width_b=0.008)
    strut(p, (x, y, QUAY + 0.194), tip, 0.007, "dark")
    slab(p, x - 0.010, y + 0.008, x + 0.012, y + 0.028, QUAY + 0.024, QUAY + 0.046, "green", "dark", PLAIN)
    strut(p, tip, (tip[0], tip[1], QUAY + 0.082), 0.006, "dark")
    for s in (-1, 1):
        strut(p, (tip[0], tip[1], QUAY + 0.084), (tip[0] + s * 0.016, tip[1], QUAY + 0.060), 0.006, "rope")
    boxes(p, tip[0], tip[1], 0, ((0, 0, 0.024, "box_red"),), QUAY + 0.038)
    # ice lorry and fish lorries
    for x, y, turn, strip, body, rows in ((-0.030, -0.402, 91, "box_blue", "house", WHITE), (0.020, -0.742, 87, "green", "box_ochre", PLAIN)):
        lorry_1950(p, level, x, y, turn, strip, None)
        p.at(x, y, QUAY, turn)
        if body == "house":
            slab(p, -0.021, -0.013, 0.021, 0.063, 0.030, 0.062, body, None, rows)
        else:
            for k, (a, b, h) in enumerate(((-0.010, 0.006, 0.022), (0.010, 0.006, 0.016), (-0.010, 0.040, 0.016), (0.010, 0.040, 0.022))):
                slab(p, a - 0.009, b - 0.015, a + 0.009, b + 0.015, 0.030, 0.030 + h, body if k % 3 else "box_blue", "stained", rows if k % 3 else PLAIN)
        p.at()
    # fuel tank and pump beside the slip
    p.at()
    roll(p, (0.484, -0.500, QUAY + 0.030), (0.484, -0.400, QUAY + 0.030), 0.0145, 7, "house", caps="ab", rows=WHITE)
    for y in (-0.480, -0.420):
        slab(p, 0.474, y - 0.005, 0.494, y + 0.005, QUAY, QUAY + 0.020, "deck", "", (0.1, 0.3))
    slab(p, 0.260, -0.786, 0.276, -0.770, QUAY, QUAY + 0.036, "hull_red", "lamp", RED)
    # clutter
    pots(p, -0.112, -0.200, 90, ((-0.040, 0, 0), (0, 0, 0), (0.040, 0, 0), (-0.020, 0, 0.015)))
    casks(p, -0.115, -0.095, ((0, 0), (0.004, -0.024)), "box_blue")
    boxes(p, 0.262, -0.120, 90, ((-0.030, 0, 0.034, 6), (0.012, 0, 0.024, "box_ochre"), (0.052, 0, 0.034, "box_blue")))
    boxes(p, 0.262, -0.560, 90, ((-0.044, 0, 0.034, "box_red"), (0, 0, 0.040, 5), (0.044, 0, 0.026, "box_blue")))
    for x, y, turn in ((-0.145, -0.780, 0), (0.285, -0.480, 180)):
        lamp(p, level, x, y, turn, 0.18)
    gulls(p, ((-0.060, -0.575, QUAY + 0.158), (0.160, -0.575, QUAY + 0.158), (0.110, -0.572, QUAY + 0.158), (0.015, -0.200, QUAY + 0.163),
              (-0.446, -1.100, 0.107), (-0.444, -1.320, 0.107), (-0.430, -1.560, 0.107), (-0.275, -1.890, 0.107)))


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    quay(p, level)
    breakwater(p, level)
    jetties(p, level)
    slipway(p, level)
    cold_store(p, level)
    auction_hall(p, level)
    net_lofts(p, level)
    cannery(p, level)
    yard(p, level)

    trawler(q, level, -0.305, -1.170, 2, "hull_blue", "box_green")
    trawler(q, level, -0.215, -1.625, 14, "hull", "box_ochre")
    trawler(q, level, 0.240, -1.755, 90, "hull_red", "box_blue")
    for k, (x, y, turn, paint, net, sail, long) in enumerate(((-0.095, -1.050, 1, "green", "box_ochre", None, 0.30), (-0.098, -1.385, 179, "hull_red", "box_blue", "box_red", 0.29), (0.096, -1.015, -1, "house", "box_green", "box_red", 0.30),
                                                              (0.198, -1.045, 178, "hull_blue", "box_red", None, 0.31), (-0.215, -0.858, 90, "ochre", "net", None, 0.27), (0.430, -1.120, 12, "hull_red", "box_green", "box_ochre", 0.28))):
        if level < 2 or k < 4:
            cutter(q, level, x, y, turn, paint, net, sail, long)
    for x, y, turn, paint, load in ((0.090, -1.395, 178, "box_blue", None), (0.152, -1.392, 182, "house", "box_ochre"), (0.216, -1.396, 176, "ochre", None), (0.290, -1.394, 181, "box_red", "box_green"),
                                    (0.310, -1.226, 3, "green", None), (0.075, -1.545, 184, "box_red", None), (0.440, -1.480, -28, "house", None)):
        open_boat(q, level, x, y, turn, paint, load)
    return p, q
