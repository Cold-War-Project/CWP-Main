"""Postwar warships for the fleet graphics, with the gun and missile mounts they fire from.

    blender --background --factory-startup --python tools/3d/warships.py -- [OUT_DIR]

Original models and textures. Lengths follow the vanilla ship whose foam, damage and sinking effects each
type uses in gfx/map/fleet_entities; bow at -y (game -z), starboard at -x, waterline at z = 0.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import docks
import kit
import pdxblender
import ships

TEXTURE = "cwp_warship_01"
LEAN = ((0, 0.80, 0.50), (0.05, 0.86, 0.66), (0.16, 0.95, 0.86), (0.32, 1, 1), (0.56, 0.98, 0.94), (0.70, 0.86, 0.72),
        (0.82, 0.66, 0.44), (0.91, 0.40, 0.20), (0.97, 0.16, 0.07), (1, 0.03, 0.02))
LEANER = (tuple(LEAN), tuple(LEAN[i] for i in (0, 2, 4, 6, 8, 9)), tuple(LEAN[i] for i in (0, 3, 5, 7, 9)))
BLUFF = ((0, 0.90, 0.55), (0.08, 1, 0.86), (0.30, 1, 1), (0.66, 1, 0.92), (0.80, 0.92, 0.62), (0.90, 0.72, 0.34), (0.97, 0.42, 0.10), (1, 0.12, 0.03))
BLUFFER = (tuple(BLUFF), tuple(BLUFF[i] for i in (0, 2, 3, 5, 7)), tuple(BLUFF[i] for i in (0, 3, 5, 7)))


def paint():
    sheet = kit.Sheet(1024, seed=1947)
    rng = sheet.rng

    def plates(name, colour, pixels, rough=150, runs=16):
        s = sheet.strip(name, pixels, colour, rough=rough)
        for i in range(4):
            for k in range(16):
                s.shade(k / 16, i / 4, (k + 1) / 16, (i + 1) / 4, rng.uniform(0.95, 1.04))
            s.shade(0, i / 4, 1, i / 4 + 0.015, 0.88)
        for _ in range(runs):
            x, long = rng.random() * 0.99, rng.uniform(0.15, 0.6)
            s.shade(x, 0.03, x + rng.uniform(0.002, 0.005), long, 0.82)
        return s

    s = plates("side", (128, 137, 143), 88)
    s.rect(0, 0.93, 1, 1, (32, 33, 36))
    s = sheet.strip("boot", 32, (112, 44, 38), rough=170, grain=0.05)
    s.rect(0, 0, 1, 0.22, (32, 33, 36))
    s = sheet.strip("deck", 56, (88, 94, 98), rough=200, grain=0.05)
    for k in range(16):
        s.shade(k / 16, 0, k / 16 + 0.002, 1, 0.8)
    s = sheet.strip("flight", 120, (66, 69, 72), rough=215, grain=0.06)
    for _ in range(26):  # tyre marks and patches
        x, y = rng.random(), rng.random()
        s.shade(x, y, min(1, x + rng.uniform(0.05, 0.25)), min(1, y + rng.uniform(0.01, 0.05)), rng.uniform(0.74, 0.92))
    for name, colour, pixels in (("house", (140, 149, 154), 72), ("house_plain", (142, 151, 156), 40)):
        s = plates(name, colour, pixels, runs=6)
        s.shade(0, 0.95, 1, 1, 0.75)
        if name == "house":
            for k in range(20):
                if k % 5 == 2:
                    s.rect(k / 20 + 0.012, 0.36, k / 20 + 0.030, 0.94, (112, 120, 126), height=-1)
                elif k % 5 == 4:
                    s.rect(k / 20 + 0.004, 0.25, k / 20 + 0.036, 0.55, (84, 90, 95), height=-1)
                    for j in range(4):
                        s.rect(k / 20 + 0.004, 0.28 + j * 0.07, k / 20 + 0.036, 0.30 + j * 0.07, (120, 128, 133))
                elif k % 2:
                    s.window(k / 20 + 0.014, 0.42, k / 20 + 0.024, 0.58, frame=(120, 128, 133), panes=1, lit=0.6, edge=0.002)
    s = sheet.strip("bridge", 40, (140, 149, 154), rough=140)
    for k in range(24):
        s.window(k / 24 + 0.002, 0.22, k / 24 + 0.040, 0.58, frame=(104, 111, 116), panes=1, lit=0.7, edge=0.002)
    s = sheet.strip("array", 48, (140, 149, 154), rough=150)
    for k in range(8):  # flat radar faces, one each eighth of the strip
        for grow, tone in ((0.0, (104, 111, 114)), (0.006, (170, 172, 160))):
            s.rect(k / 8 + 0.036 + grow, 0.12 + grow * 9, k / 8 + 0.089 - grow, 0.88 - grow * 9, tone, height=1)
    s = sheet.strip("cells", 40, (98, 105, 109), rough=170)
    for k in range(32):  # launcher hatches
        for j in range(2):
            s.rect(k / 32 + 0.004, j / 2 + 0.09, k / 32 + 0.027, j / 2 + 0.41, (122, 130, 134), height=1)
            s.rect(k / 32 + 0.004, j / 2 + 0.24, k / 32 + 0.027, j / 2 + 0.26, (70, 75, 78), height=-1)
    sheet.strip("white", 24, (206, 207, 200), rough=150)
    sheet.strip("yellow", 16, (200, 164, 60), rough=180)
    sheet.strip("dark", 20, (46, 48, 51), rough=190)
    sheet.strip("steel", 20, (112, 119, 124), rough=130, metal=50)
    s = sheet.strip("lattice", 40, (74, 79, 83), rough=170)
    for k in range(32):
        s.rect(k / 32 + 0.005, 0.18, k / 32 + 0.027, 0.82, (118, 126, 131), height=1)
    s = sheet.strip("raft", 16, (204, 200, 186), rough=150)
    for k in range(32):
        s.rect(k / 32, 0, k / 32 + 0.004, 1, (110, 112, 110))
    s = sheet.strip("sub", 88, (38, 41, 45), rough=165, grain=0.05)
    for k in range(48):
        s.shade(k / 48, 0, k / 48 + 0.0015, 1, 0.75)
    for i in range(6):
        s.shade(0, i / 6, 1, i / 6 + 0.012, 0.8)
    s.shade(0, 0, 1, 0.22, 1.25)
    s = sheet.strip("jet", 40, (150, 158, 164), rough=130)
    s.shade(0, 0.8, 1, 1, 0.8)
    s = sheet.strip("navy", 24, (52, 66, 92), rough=130)
    sheet.strip("glass", 16, (34, 44, 54), rough=60)
    s = sheet.strip("funnel", 48, (138, 147, 152), rough=160)
    s.rect(0, 0, 1, 0.22, (40, 41, 44))
    return sheet


# Pieces

def hull(p, long, wide, deck, stations, sheer):
    """ships.hull with a bottom; p.rise(y) then tells how far the deck has risen at y."""
    def rise(y):
        t = 0.5 - y / long
        for (a, *_), (b, *_) in zip(stations, stations[1:]):
            if a <= t <= b:
                high = [sheer * max(0, (s - 0.7) / 0.3) ** 1.5 + sheer * 0.3 * max(0, (0.12 - s) / 0.12) for s in (a, b)]
                return high[0] + (high[1] - high[0]) * (t - a) / (b - a)
        return 0
    p.rise = rise
    keel = [(wide / 2 * water * 0.75, long / 2 - t * long) for t, _, water in stations]
    for (wa, ya), (wb, yb) in zip(keel, keel[1:]):
        p.panel([(-wa, ya, ships.KEEL), (wa, ya, ships.KEEL), (wb, yb, ships.KEEL), (-wb, yb, ships.KEEL)], "boot")
    return ships.hull(p, long, wide, deck, "side", "deck", stations, sheer)


def rise(p, y):
    return p.rise(y) if hasattr(p, "rise") else 0


def block(p, y0, y1, w, z0, z1, w1=None, a=0.0, b=0.0, side="house", top="deck", x=0.0):
    """Deckhouse centred on x whose walls may lean in: w to w1 wide, the front by a, the back by b."""
    w, v = w / 2, (w if w1 is None else w1) / 2
    low = [(x - w, y0, z0), (x + w, y0, z0), (x + w, y1, z0), (x - w, y1, z0)]
    high = [(x - v, y0 + a, z1), (x + v, y0 + a, z1), (x + v, y1 - b, z1), (x - v, y1 - b, z1)]
    names = side if isinstance(side, tuple) else (side,) * 4
    for i in range(4):
        j = (i + 1) % 4
        p.panel([low[i], low[j], high[j], high[i]], names[i])
    p.flat(x - v, y0 + a, x + v, y1 - b, z1, top)


def slab(p, outline, z0, z1, top, side):
    """Flat plate of any outline, seen from above and below."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    ring = list(outline) if area > 0 else list(outline)[::-1]
    uv, scale = p.sheet.uv, 1 / 16.0
    low = min(q[0] for q in ring)
    wide = max(q[0] for q in ring) - low
    marks = [uv(top, q[1] * scale + 0.5, (q[0] - low) / wide) for q in ring]
    p.face([(x, y, z1) for x, y in ring], marks)
    p.face([(x, y, z0) for x, y in ring[::-1]], [uv("dark", 0.1 * i, 0.5) for i in range(len(ring))])
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.wall_of(a, b, z0, z1, side)


def line(p, a, b, z, width, strip="white", dash=0.0):
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    along = (b - a) / long
    side = np.array([along[1], -along[0]]) * width / 2
    spans = [(0, long)] if not dash else [(s, min(s + dash, long)) for s in np.arange(0, long, dash * 2)]
    for s, e in spans:
        q, r = a + along * s, a + along * e
        p.panel([(*(q + side), z), (*(r + side), z), (*(r - side), z), (*(q - side), z)][::1], strip)


def blade(p, points, strip):
    """Thin flat part with both faces."""
    n = np.cross(np.subtract(points[1], points[0]), np.subtract(points[2], points[0]))
    n = n / np.linalg.norm(n) * 0.004
    quad = list(points) + [points[-1]] * (4 - len(points))
    for s in (1, -1):
        q = [tuple(np.add(v, n * s)) for v in (points if s > 0 else points[::-1])]
        uv = p.sheet.uv
        p.face(q, [uv(strip, 0.02 + 0.05 * i, (0.2, 0.2, 0.7, 0.7)[i % 4]) for i in range(len(q))])


def jet(p, level, x, y, z, turn, size=0.80, strip="jet", swept=True):
    if level == 2:
        return
    p.at(x, y, z, turn)
    s = size
    p.bar((0, 0.46 * s, 0.10 * s), (0, -0.28 * s, 0.10 * s), 0.13 * s, strip, 0.12 * s, caps=True)
    p.bar((0, -0.28 * s, 0.10 * s), (0, -0.52 * s, 0.085 * s), 0.12 * s, strip, 0.11 * s, width_b=0.02 * s)
    if level == 0:
        p.bar((0, -0.16 * s, 0.165 * s), (0, -0.32 * s, 0.150 * s), 0.07 * s, "glass", 0.05 * s, width_b=0.03 * s, caps=True)
    if level == 0:
        for u, v in ((0, -0.30), (-0.05, 0.14), (0.05, 0.14)):  # undercarriage
            p.box((u - 0.012) * s, (v - 0.02) * s, (u + 0.012) * s, (v + 0.02) * s, 0, 0.06 * s, "dark")
    back = 0.34 if swept else 0.10
    for side in (-1, 1):
        wing = [(side * 0.05 * s, -0.12 * s, 0.09 * s), (side * 0.36 * s, (back - 0.12) * s, 0.09 * s), (side * 0.36 * s, (back + 0.02) * s, 0.09 * s), (side * 0.05 * s, 0.24 * s, 0.09 * s)]
        blade(p, wing, strip)
        tail = [(side * 0.05 * s, 0.30 * s, 0.10 * s), (side * 0.20 * s, 0.42 * s, 0.10 * s), (side * 0.20 * s, 0.50 * s, 0.10 * s), (side * 0.05 * s, 0.48 * s, 0.10 * s)]
        blade(p, tail, strip)
    for f in ((-0.055, 0.055) if swept and level == 0 else (0,)):
        blade(p, [(f * s, 0.26 * s, 0.14 * s), (f * 1.5 * s, 0.40 * s, 0.32 * s), (f * 1.5 * s, 0.50 * s, 0.32 * s), (f * s, 0.46 * s, 0.14 * s)], strip)
    if not swept and level == 0:
        blade(p, [(-0.13 * s, -0.525 * s, 0.09 * s), (0.13 * s, -0.525 * s, 0.09 * s), (0.13 * s, -0.525 * s, 0.11 * s), (-0.13 * s, -0.525 * s, 0.11 * s)], "dark")
    p.at()


def helicopter(p, level, x, y, z, turn, size=0.70, strip="jet"):
    if level == 2:
        return
    p.at(x, y, z, turn)
    s = size
    p.bar((0, 0.14 * s, 0.13 * s), (0, -0.34 * s, 0.12 * s), 0.16 * s, strip, 0.18 * s, width_b=0.10 * s, caps=True)
    p.bar((0, 0.14 * s, 0.16 * s), (0, 0.56 * s, 0.17 * s), 0.07 * s, strip, 0.08 * s, width_b=0.03 * s)
    blade(p, [(0, 0.46 * s, 0.17 * s), (0, 0.56 * s, 0.32 * s), (0, 0.62 * s, 0.32 * s), (0, 0.57 * s, 0.17 * s)], strip)
    if level == 0:
        p.box(-0.055 * s, -0.30 * s, 0.055 * s, -0.20 * s, 0.17 * s, 0.215 * s, "glass")
        for a in (0.4, 0.4 + math.pi / 2):
            c, d = math.cos(a) * 0.48 * s, math.sin(a) * 0.48 * s
            p.bar((-c, -d - 0.05 * s, 0.26 * s), (c, d - 0.05 * s, 0.26 * s), 0.035 * s, "dark", 0.010 * s)
        p.bar((0, -0.05 * s, 0.2 * s), (0, -0.05 * s, 0.265 * s), 0.04 * s, "dark")
    p.at()


def pole(p, level, y, z, top, x=0.0, arms=2, strip="steel"):
    p.bar((x, y, z), (x, y, top), 0.055, strip, width_b=0.022)
    if level == 0:
        for k in range(arms):
            h = top - 0.10 - 0.15 * k
            p.bar((x - 0.15 - 0.05 * k, y, h), (x + 0.15 + 0.05 * k, y, h), 0.016, strip)


def lattice(p, level, y, z, top, foot=0.26, head=0.10, x=0.0):
    if level == 0:
        for a in (-1, 1):
            for b in (-1, 1):
                p.bar((x + a * foot / 2, y + b * foot / 2, z), (x + a * head / 2, y + b * head / 2, top), 0.022, "steel")
    p.bar((x, y, z), (x, y, top), foot * 0.72, "lattice", width_b=head * 0.8)


def air_search(p, level, y, z, wide=0.44, high=0.17, x=0.0, turn=20):
    """Rotating radar aerial, drawn standing still."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    p.bar((0, 0, 0), (0, 0, 0.08), 0.035, "dark")
    p.box(-wide / 2, -0.015, wide / 2, 0.015, 0.06, 0.06 + high, "lattice")
    p.at()


def dome(p, level, x, y, z, r, strip="white"):
    n = (8, 6, 4)[level]
    p.cylinder(x, y, z, z + r * 0.9, r, r, n, strip, 0.2)
    p.cylinder(x, y, z + r * 0.9, z + r * 1.65, r, r * 0.45, n, strip, 0.2, cap=strip)


def close_in(p, level, x, y, z, turn=0):
    """Small automatic gun against missiles."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    p.box(-0.045, -0.045, 0.045, 0.045, 0, 0.055, "steel")
    p.cylinder(0, 0, 0.055, 0.155, 0.036, 0.030, 6, "white", 0.2, cap="white")
    if level == 0:
        p.bar((0, -0.03, 0.075), (0, -0.14, 0.085), 0.020, "dark")
    p.at()


def director(p, level, x, y, z, turn=0):
    """Dish that lights the target for a missile."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    p.box(-0.035, -0.03, 0.035, 0.05, 0, 0.09, "house_plain")
    p.at(x, y, z, turn)
    ring = [(0.075 * math.cos(k * math.pi / 3), -0.055, 0.10 + 0.075 * math.sin(k * math.pi / 3)) for k in range(6)]
    uv = p.sheet.uv
    p.face(ring, [uv("white", 0.02 * k, 0.5) for k in range(6)])
    p.face(ring[::-1], [uv("steel", 0.02 * k, 0.5) for k in range(6)])
    p.at()


def tubes(p, level, x, y, z, side, count=4, long=0.34):
    """Slanted launch canisters, pointing over the side (side = 1 port, -1 starboard)."""
    if level == 2:
        return
    for k in range(count if level == 0 else 1):
        wide = 0.062 if level == 0 else 0.062 * count
        yy = y + (k * 0.070 if level == 0 else 0.035 * (count - 1))
        a, b = (x - side * long * 0.42, yy, z + 0.035), (x + side * long * 0.42, yy, z + 0.035 + long * 0.34)
        p.bar(a, b, wide, "raft", 0.062, caps=True)


def cells(p, x0, y0, x1, y1, z):
    """Vertical launcher: a raised plate full of hatches."""
    top = z + rise(p, y0) + 0.018
    p.box(x0, y0, x1, y1, z, top, "dark", "cells")
    p.plates = getattr(p, "plates", []) + [(x0, y0, x1, y1, top)]


def boat(p, level, x, y, z):
    if level == 0:
        p.box(x - 0.045, y - 0.16, x + 0.045, y + 0.16, z, z + 0.06, "raft", "dark")


def rafts(p, level, x, y0, y1, z):
    if level == 0:
        for y in np.arange(y0, y1, 0.11):
            p.box(x - 0.03, y, x + 0.03, y + 0.085, z, z + 0.05, "raft")


def landing_spot(p, level, y, z, r=0.27, on_hull=True):
    z += rise(p, y + r) + 0.006 if on_hull else 0
    if level < 2:
        n = 10 if level == 0 else 6
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            line(p, (r * math.cos(b), y + r * math.sin(b)), (r * math.cos(a), y + r * math.sin(a)), z + 0.006, 0.025)
        line(p, (0, y - r), (0, y + r), z + 0.006, 0.02)


def funnel(p, level, y, w, long, z0, z1, rake=0.05, x=0.0):
    p.smoke = getattr(p, "smoke", []) + [(x, y + rake * 0.6, z1 + 0.03)]
    block(p, y - long / 2, y + long / 2, w, z0, z1, w * 0.82, rake, -rake * 0.4, "funnel", "dark", x)
    if level == 0:
        for k in (-0.22, 0.22):
            p.box(x - w * 0.26, y + k * long + rake * 0.6 - long * 0.11, x + w * 0.26, y + k * long + rake * 0.6 + long * 0.11, z1, z1 + 0.035, "dark")


# Aircraft carriers

def sponson(p, x, y, deck):
    """Platform below the edge of the flight deck; returns where its mount stands."""
    s = 1 if x > 0 else -1
    a, b, c = x - s * 0.55, x + s * 0.18, x - s * 0.28
    p.box(min(a, b), y - 0.24, max(a, b), y + 0.24, deck - 0.37, deck - 0.31, "steel", "deck")
    p.box(min(a, c), y - 0.20, max(a, c), y + 0.20, deck - 0.31, deck - 0.085, "house_plain")
    return (x, y, deck - 0.31)


def flat_top(p, level, long, outline, deck, runway, boxes, wide):
    hull(p, long * 0.965, wide, deck - 0.30, BLUFFER[level], 0.12)
    slab(p, outline, deck - 0.09, deck, "flight", "side")
    low, high = min(q[0] for q in outline), max(q[0] for q in outline)
    if level < 2:  # hangar between hull and flight deck, with lift openings
        p.box(-wide * 0.42, -long * 0.27, wide * 0.42, long * 0.46, deck - 0.36, deck - 0.085, "house_plain", "dark")
        a, b, half = runway
        a, b = np.array(a, float), np.array(b, float)
        along = (b - a) / np.linalg.norm(b - a)
        side = np.array([along[1], -along[0]]) * half
        line(p, a, b, deck + 0.006, 0.035, "yellow", 0.30)
        for s in (-1, 1):
            line(p, a + side * s, b + side * s, deck + 0.006, 0.030)
        line(p, a - side, a + side, deck + 0.006, 0.06)
        if level == 0:
            for k in range(4):  # arrester wires
                q = a + along * long * (0.07 + 0.022 * k)
                line(p, q - side, q + side, deck + 0.007, 0.012, "dark")
    for x0, y0, x1, y1 in boxes:  # lifts
        if level == 0:
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                line(p, a, b, deck + 0.006, 0.02, "yellow")


def island(p, level, x, y0, y1, w, z, floors, step=0.20, arrays=False):
    for i in range(floors):
        lean = 0.10 * i
        ends = "array" if arrays and i == floors - 1 else "bridge" if i >= floors - 2 else "house"
        block(p, y0 + lean, y1 - lean * 1.3, w - 0.03 * i, z + step * i, z + step * (i + 1), w - 0.03 * i - 0.02, 0.02, 0.02, ends, "deck", x)
    return z + step * floors


# Cruisers, destroyers, frigates, corvettes

def sharp_ship(p, level, long, wide, deck, bridge, stack2=True, cell_rows=0.55, hangar=True):
    """Around 1990 and later: leaning walls, flat radar faces, hatches instead of launchers."""
    k = long / 9.4
    d = hull(p, long, wide, deck, LEANER[level], 0.24 * k)
    w = wide * 0.86
    y0 = -2.05 * k
    block(p, y0, y0 + 1.75 * k, w, d, d + 0.34 * k, w * 0.86, 0.06, 0.02, "house_plain")
    block(p, y0 + 0.08, y0 + 1.55 * k, w * 0.85, d + 0.34 * k, d + 0.64 * k, w * 0.70, 0.08, 0.05, ("array", "array", "house_plain", "array"))
    block(p, y0 + 0.17, y0 + 1.05 * k, w * 0.68, d + 0.64 * k, d + 0.80 * k, w * 0.62, 0.04, 0.03, "bridge")
    top = d + 0.80 * k
    block(p, y0 + 0.62 * k, y0 + 0.98 * k, 0.20 * k, top, top + 0.52 * k, 0.07, 0.10, 0.02, "house_plain", "dark")
    pole(p, level, y0 + 0.88 * k, top + 0.4 * k, top + 0.95 * k, 0, 2)
    funnel(p, level, 0.12 * k, w * 0.52, 0.58 * k, d, d + 0.78 * k, 0.10 * k)
    if stack2:
        funnel(p, level, 1.22 * k, w * 0.52, 0.58 * k, d, d + 0.72 * k, 0.10 * k)
        block(p, 0.45 * k, 0.92 * k, w * 0.62, d, d + 0.26 * k, w * 0.56)
    if hangar:
        block(p, 1.60 * k, 2.72 * k, w * 0.90, d, d + 0.36 * k, w * 0.80, 0.02, 0.02, "house_plain")
        cells(p, -w * 0.25, 1.75 * k, w * 0.25, 2.25 * k, d + 0.36 * k)
        close_in(p, level, 0, 2.52 * k, d + 0.36 * k, 180)
    for y, z in ((y0 + 0.30, top),):
        director(p, level, 0, y, z)
    cells(p, -w * 0.27, -3.05 * k, w * 0.27, -3.05 * k + cell_rows * k, d - 0.01)
    for s in (-1, 1):
        tubes(p, level, s * w * 0.24, 0.52 * k, d + 0.26 * k if stack2 else d, s, 4, 0.30)
        rafts(p, level, s * w * 0.42, 0.95 * k, 1.35 * k, d)
        if level == 0:
            dome(p, 0, s * w * 0.24, y0 + 1.30 * k, d + 0.64 * k, 0.06)
    landing_spot(p, level, 3.62 * k, d, 0.27 * min(k, 1.2))
    return d, k


# Submarines

def body(p, level, long, r, axis, profile):
    """Round hull along y. profile: (0 stern to 1 bow, share of the radius)."""
    n = (14, 9, 6)[level]
    uv = p.sheet.uv
    for (ta, ra), (tb, rb) in zip(profile, profile[1:]):
        ya, yb = long / 2 - ta * long, long / 2 - tb * long
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n

            def at(y, s, t):
                return (r * s * math.sin(t), y, axis + r * s * math.cos(t))
            va, vb = (1 - math.cos(a)) / 2, (1 - math.cos(b)) / 2
            quad = [at(ya, ra, a), at(ya, ra, b), at(yb, rb, b), at(yb, rb, a)]
            marks = [uv("sub", ta * 2, va), uv("sub", ta * 2, vb), uv("sub", tb * 2, vb), uv("sub", tb * 2, va)]
            if ra < 0.02:
                quad, marks = [quad[0], quad[2], quad[3]], [marks[0], marks[2], marks[3]]
            elif rb < 0.02:
                quad, marks = quad[:3], marks[:3]
            p.face(quad, marks)


TEAR = ((0, 0.0), (0.04, 0.16), (0.12, 0.46), (0.24, 0.80), (0.38, 0.97), (0.55, 1), (0.84, 1), (0.93, 0.84), (0.98, 0.48), (1, 0.0))
LONG = ((0, 0.0), (0.05, 0.22), (0.14, 0.62), (0.26, 0.92), (0.36, 1), (0.88, 1), (0.95, 0.80), (0.985, 0.45), (1, 0.0))


def sail(p, level, y0, y1, w, z0, z1, a, b, planes=True):
    """Fairwater with rounded ends, masts and hydroplanes."""
    v, m = w * 0.72, 0.16 * (y1 - y0)
    low = [(0, y0), (w / 2, y0 + m), (w / 2, y1 - m * 1.8), (0, y1), (-w / 2, y1 - m * 1.8), (-w / 2, y0 + m)]
    high = [(0, y0 + a), (v / 2, y0 + a + m), (v / 2, y1 - b - m * 1.8), (0, y1 - b), (-v / 2, y1 - b - m * 1.8), (-v / 2, y0 + a + m)]
    for i in range(6):
        j = (i + 1) % 6
        p.panel([(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)], "sub")
    p.face([(*q, z1) for q in high], [p.sheet.uv("dark", 0.05 * i, 0.5) for i in range(6)])
    y = (y0 + a + y1 - b) / 2
    if planes:
        zz = z0 + (z1 - z0) * 0.62
        for s in (-1, 1):
            blade(p, [(s * w * 0.40, y - 0.15, zz), (s * (w * 0.4 + 0.30), y - 0.10, zz), (s * (w * 0.4 + 0.30), y + 0.06, zz), (s * w * 0.40, y + 0.12, zz)], "sub")
    if level < 2:
        for k, high in enumerate((0.34, 0.22, 0.28)[:3 if level == 0 else 1]):
            p.bar((0, y - 0.14 + 0.13 * k, z1), (0, y - 0.14 + 0.13 * k, z1 + high), 0.030, "steel")


def tail(p, y, r, axis):
    blade(p, [(0, y - 0.42, axis + r * 0.3), (0, y - 0.20, axis + r * 1.45), (0, y, axis + r * 1.45), (0, y - 0.04, axis + r * 0.1)], "sub")
    for s in (-1, 1):
        blade(p, [(s * r * 0.2, y - 0.46, axis), (s * r * 1.5, y - 0.18, axis), (s * r * 1.5, y - 0.02, axis), (s * r * 0.1, y - 0.06, axis)], "sub")


# Auxiliaries

# Gun ships of the 1940s

def small_guns(p, level, x, y, z, side):
    """Twin secondary gun house, fixed, pointing over the side (side = 1 or -1)."""
    if level == 2:
        return
    p.at(x, y, z, 90 * side)
    block(p, -0.12, 0.13, 0.22, 0, 0.17, 0.19, 0.04, 0.01, "house_plain", "house_plain")
    if level == 0:
        for u in (-0.045, 0.045):
            p.bar((u, -0.08, 0.10), (u, -0.36, 0.13), 0.024, "steel", width_b=0.017, caps=True)
    p.at()


def light_guns(p, level, x, y, z, side):
    """Tub with a quadruple anti-aircraft gun."""
    if level == 2:
        return
    p.cylinder(x, y, z, z + 0.075, 0.12, 0.12, (8, 6)[level], "house_plain", 0.3, cap="dark")
    if level == 0:
        for u in (-0.045, -0.015, 0.015, 0.045):
            p.bar((x, y + u, z + 0.09), (x + side * 0.19, y + u, z + 0.17), 0.014, "dark")


def gun_director(p, level, x, y, z, k=1.0):
    """Range finder on its pedestal."""
    n = (10, 6, 4)[level]
    p.cylinder(x, y, z, z + 0.14 * k, 0.13 * k, 0.11 * k, n, "house_plain", 0.3)
    p.box(x - 0.13 * k, y - 0.12 * k, x + 0.13 * k, y + 0.10 * k, z + 0.14 * k, z + 0.27 * k, "house_plain")
    if level < 2:
        p.bar((x - 0.27 * k, y, z + 0.21 * k), (x + 0.27 * k, y, z + 0.21 * k), 0.055 * k, "steel", caps=True)


def barbette(p, level, y, z0, z1, r):
    p.cylinder(0, y, z0, z1, r, r, (16, 10, 6)[level], "house_plain", 0.8, cap="deck")


def tripod(p, level, y, z, top, foot=0.20):
    pole(p, level, y, z, top, 0, 3)
    if level < 2:
        for s in (-1, 1):
            p.bar((s * foot, y + foot * 1.3, z), (0, y, z + (top - z) * 0.72), 0.030, "steel")


# Mounts. The game turns them and starts their fire state; the shot leaves from the locator "gun".

SHADING = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""
FLAG = """
	meshsettings = {
		name = "%s"
		index = 0
		texture_diffuse = "flag_wrinkles_diffuse.dds"
		texture_normal = "flag_wrinkles_normal.dds"
		texture_specular = "flag_wrinkles_properties.dds"
		shader = "standard_flag_basic"
		shader_file = "gfx/FX/pdxmesh.shader"
		additional_shader_defines = { "COA_TEXTURE" }
	}
"""
SOUND = "event:/SFX/Animation/vehicles/naval/fleet/%s/anm_ship_%s_%s"
MOUNT = """
entity = {
	name = "%s_entity"
	pdxmesh = "%s_mesh"

	state = { name = "fire" state_time = 1 time_offset = { 0.0 0.4 } looping = no
		event = { time = 0.4 node = "gun" particle = "%s" trigger_once = yes keep_particle = yes sound = { soundeffect = "%s" } }
	}
}
"""


def flag(name, at, size=(0.36, 0.22)):
    """Ensign streaming aft; the game draws the country's flag on it."""
    import bpy
    x, y, z = at
    verts, faces, marks = [], [], []
    n = 5
    for face, side in ((0, 0.003), (1, -0.003)):
        for k in range(n + 1):
            t = k / n
            wave = 0.030 * math.sin(t * 5.5) * t
            verts += [(x + side + wave, y + size[0] * t, z), (x + side + wave, y + size[0] * t, z + size[1])]
            marks += [(t, 0), (t, 1)]
        o = face * 2 * (n + 1)
        for k in range(n):
            q = (o + 2 * k, o + 2 * k + 2, o + 2 * k + 3, o + 2 * k + 1)
            faces.append(q if face == 0 else q[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="u0")
    for loop, data in zip(mesh.loops, layer.data):
        data.uv = marks[loop.vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def publish(folder, name, build, sheet, sound, ensign, percent=(0.0, 10.0, 5.0)):
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    cloth = ["flag_wrinkles_%s.dds" % end for end in ("diffuse", "normal", "properties")]
    shapes, settings, spots = [], [], None
    levels = 3 if sound else 1
    for level in range(levels):
        part, found = build(sheet, level)
        if level == 0:
            spots, deck = found, part
        if ensign and level < 2:
            y, z = ensign
            part.bar((0, y, z - 0.5), (0, y, z + 0.24), 0.018, "steel")
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [part.finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=SHADING))
        if ensign and level < 2:
            shape = "%s_LOD_%d_flagShape" % (name, level)
            shapes.append((shape, level, [flag(shape, (0, ensign[0] + 0.01, ensign[1]))], cloth, "standard_flag_basic"))
            settings.append(FLAG % shape)
    if sound:
        for spot, (x, y, z, *turn) in spots.items():  # onto the rising deck or the launcher plate
            on = [q[4] for q in getattr(deck, "plates", []) if q[0] <= x <= q[2] and q[1] <= y <= q[3]]
            spots[spot] = (x, y, on[0] + 0.002 if on else z + rise(deck, y), *turn)
    thick = SMOKE.get(name[len("cwp_warship_"):])
    if thick:
        spots.update({"funnel_%d" % i: at for i, at in enumerate(deck.smoke, 1)})
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent[:levels], dict(spots, root=(0, 0, 0)))
    text = "# Cold War Project: generated by tools/3d/warships.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    if sound:
        text += "\tlod_percentages = {\n" + "".join("\t\tlod = { index = %d percent = %s }\n" % (i, q) for i, q in enumerate(percent) if i) + "\t}\n"
    text += "".join(settings) + "}\n"
    if sound:
        text += "\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\t# Every flagship needs this point; postwar ships hide the ornament inside the hull\n\tlocator = { name = \"loc_figurehead\" position = { 0.0 -0.5 0.0 } scale = 0.01 }\n\n\tdefault_state = \"move\"\n\n" % (name, name)
        for state, first in (("idle", "idle"), ("move", "moving"), ("move_local", "moving_local"), ("move_ship_viewer", "moving_ship_viewer"), ("combat", "combat"), ("destroyed", "destroyed")):
            text += "\tstate = { name = \"%s\"\n\t\tevent = { time = 0 keep_sound = yes sound = { soundeffect = \"%s\" } }\n" % (state, SOUND % (*sound, first))
            if state in ("move", "move_local"):
                text += "\t\tevent = { time = 0 trigger_once = yes keep_sound = no sound = { soundeffect = \"%s\" } }\n" % (SOUND % (*sound, "moving_start"))
            drift = {"idle": "idle", "move": "worldspace", "move_local": "local", "move_ship_viewer": "viewer"}.get(state)
            for i in range(1, len(deck.smoke) + 1 if thick and drift else 1):
                how = "trigger_once = yes keep_particle = yes" if state == "move" else "skip_forward = 10.0 trigger_once = yes keep_particle = no"
                text += "\t\tevent = { time = 0 node = \"funnel_%d\" particle = \"navy/funnel_smoke_%s_%s\" %s }\n" % (i, thick, drift, how)
            text += "\t}\n"
        text += "}\n"
    else:
        shot = "event:/SFX/Animation/vehicles/naval/shared/attachments/wpn_attachment_gun_"
        kind = SHOTS.get(name[len("cwp_warship_"):], ("navy/small_moderate_single_turret", "2inch_shot"))
        kind = (kind[0], shot + kind[1])
        text += MOUNT % (name, name, *kind)
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


SHOTS = {"mount_gun_twin": ("navy/medium_moderate_twin_turret", "6inch_twin_shot"), "mount_turret_medium": ("navy/medium_moderate_twin_turret", "6inch_twin_shot"),
         "mount_turret_heavy": ("navy/large_thin_tripple_turret", "12inch_shot"), "mount_turret_twin": ("navy/large_thin_twin_turret", "12inch_twin_shot")}
# funnel smoke of the ships that burn heavy oil
SMOKE = {"battleship": "large", "battlecruiser": "medium", "cruiser_gun": "medium"}
CAPITAL = ("capital_ships/super_dreadnought", "superdreadnought")
CARRIER, CRUISER, DESTROYER = ("cruisers/aircraft_carrier", "aircraftcarrier"), ("cruisers/armored_cruiser", "armoredcruiser"), ("torpedo_craft/destroyer", "destroyer")
BOAT, SUB, TROOP = ("torpedo_craft/torpedo_boat", "torpedoboat"), ("torpedo_craft/submarine", "submarine"), ("torpedo_craft/troop_ship", "troopship")
# name: builder, sounds, ensign staff (y, foot of the flag)
FLEET = {
    "carrier_super": (kit.model("carrier_super"), CARRIER, (8.0, 1.30)),
    "carrier_ultra": (kit.model("carrier_ultra"), CARRIER, (8.0, 1.33)),
    "carrier_fleet": (kit.model("carrier_fleet"), CARRIER, (7.95, 1.26)),
    "carrier_escort": (kit.model("carrier_escort"), CARRIER, (5.45, 1.02)),
    "battleship": (kit.model("battleship"), CAPITAL, (8.32, 1.14)),
    "battlecruiser": (kit.model("battlecruiser"), CRUISER, (6.72, 0.98)),
    "cruiser_gun": (kit.model("cruiser_gun"), CRUISER, (6.62, 0.90)),
    "cruiser_missile": (kit.model("cruiser_missile"), CRUISER, (6.62, 0.92)),
    "cruiser_modern": (kit.model("cruiser_modern"), CRUISER, (6.62, 0.96)),
    "cruiser_aviation": (kit.model("cruiser_aviation"), CRUISER, (6.70, 1.18)),
    "arsenal": (kit.model("arsenal"), CRUISER, (6.62, 0.80)),
    "destroyer_gun": (kit.model("destroyer_gun"), DESTROYER, (4.62, 0.72)),
    "destroyer_missile": (kit.model("destroyer_missile"), DESTROYER, (4.62, 0.76)),
    "destroyer_modern": (kit.model("destroyer_modern"), DESTROYER, (4.62, 0.80)),
    "frigate_missile": (kit.model("frigate_missile"), DESTROYER, (4.12, 0.72)),
    "frigate_modern": (kit.model("frigate_modern"), DESTROYER, (4.12, 0.76)),
    "frigate_gun": (kit.model("frigate_gun"), DESTROYER, (4.12, 0.70)),
    "corvette_gun": (kit.model("corvette_gun"), BOAT, (2.15, 0.52)),
    "corvette_missile": (kit.model("corvette_missile"), BOAT, (2.10, 0.50)),
    "corvette_modern": (kit.model("corvette_modern"), BOAT, (2.20, 0.52)),
    "submarine_diesel": (kit.model("submarine_diesel"), SUB, None),
    "submarine_attack": (kit.model("submarine_attack"), SUB, None),
    "submarine_nuclear": (kit.model("submarine_nuclear"), SUB, None),
    "submarine_missile": (kit.model("submarine_missile"), SUB, None),
    "landing": (kit.model("landing"), TROOP, (5.02, 0.96)),
    "replenishment": (kit.model("replenishment"), TROOP, (5.02, 0.82)),
    "mount_gun": (kit.model("mount_gun"), None, None),
    "mount_gun_twin": (kit.model("mount_gun_twin"), None, None),
    "mount_turret_heavy": (kit.model("mount_turret_heavy"), None, None),
    "mount_turret_twin": (kit.model("mount_turret_twin"), None, None),
    "mount_turret_medium": (kit.model("mount_turret_medium"), None, None),
    "mount_missile": (kit.model("mount_missile"), None, None),
    "mount_cell": (kit.model("mount_cell"), None, None),
}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/military/cwp_navy"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name, (build, sound, ensign) in FLEET.items():
        if kit.wanted("cwp_warship_%s" % name):
            publish(out, "cwp_warship_%s" % name, build, sheet, sound, ensign)


if __name__ == "__main__":
    main()
