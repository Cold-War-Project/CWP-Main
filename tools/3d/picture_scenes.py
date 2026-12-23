"""Scenes for the smaller painted pictures of the interface; pictures.py renders them. In metres, like loading_scenes.py.

No people, no real insignia, no real flags and no particular real place are shown.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

from loading_screen import MOOD, plain, put, water
from loading_scenes import (ARTIC, CAR, CITY, DAY, FLATS, LORRY, NIGHT, OFFICES, SALOONS, SHIP, add, ball, beam, box, conifers, glowing,
                            ground, hazed, headlamps, hills, light, rod, shape, smoke, town, trees)

WAR = 16.5  # metres in one unit of the warship models


class Pile:
    """Collects simple solids into one mesh for each material, so that a building or a tank is a few objects."""

    def __init__(self):
        self.parts = {}

    def add(self, mat, verts, faces, smooth=False):
        v, f, s = self.parts.setdefault(mat.name, (mat, [], [], []))[1:]
        n = len(v)
        v += [tuple(q) for q in verts]
        f += [tuple(i + n for i in face) for face in faces]
        s += [smooth] * len(faces)

    def box(self, mat, x0, y0, z0, x1, y1, z1):
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        self.add(mat, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def prism(self, mat, outline, x0, x1, axis="x", top=None):
        """Outline in the other two axes, pushed along axis; top is the outline at the far end."""
        n = len(outline)

        def at(a, b, c):
            return {"x": (c, a, b), "y": (a, c, b), "z": (a, b, c)}[axis]
        v = [at(a, b, x0) for a, b in outline] + [at(a, b, x1) for a, b in (top or outline)]
        self.add(mat, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

    def tube(self, mat, a, b, r, r2=None, sides=10):
        a, b = Vector(a), Vector(b)
        along = (b - a).normalized()
        u = along.cross((0, 0, 1) if abs(along.z) < 0.9 else (1, 0, 0)).normalized()
        w = along.cross(u)
        ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        v = [p + (u * c + w * s) * q for p, q in ((a, r), (b, r if r2 is None else r2)) for c, s in ring]
        self.add(mat, v, [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)], True)
        self.add(mat, v, [tuple(range(sides)), tuple(range(sides, 2 * sides))])

    def dome(self, mat, x, y, z, rx, ry, rz, sides=18, rows=7, power=1.0):
        v = []
        for j in range(rows + 1):
            t = j / rows * math.pi / 2
            for k in range(sides):
                a = 2 * math.pi * k / sides
                v.append((x + rx * math.cos(t) ** power * math.cos(a), y + ry * math.cos(t) ** power * math.sin(a), z + rz * math.sin(t)))
        self.add(mat, v, [(j * sides + k, j * sides + (k + 1) % sides, (j + 1) * sides + (k + 1) % sides, (j + 1) * sides + k) for j in range(rows) for k in range(sides)], True)

    def finish(self):
        self.meshes = []
        for mat, v, f, s in self.parts.values():
            mesh = shape("pile", v, f, mat)
            mesh.polygons.foreach_set("use_smooth", s)
            self.meshes.append(mesh)
        return self

    def place(self, x=0, y=0, z=0, turn=0, scale=1.0, lean=(0, 0)):
        for mesh in self.meshes:
            obj = bpy.data.objects.new("pile", mesh)
            obj.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean[0]), 4, "X") @ Matrix.Rotation(math.radians(lean[1]), 4, "Y") @ Matrix.Scale(scale, 4)
            bpy.context.scene.collection.objects.link(obj)


# Things to put in the pictures

def tank(modern=False, colour=(0.075, 0.085, 0.045), gun_up=3.0, turret=0.0):
    """Front at -y. The older one has a cast dome for a turret, the modern one flat wedges and side skirts."""
    p = Pile()
    paint, dark = hazed("tank paint", colour, 0.55), hazed("tank dark", tuple(c * 0.45 for c in colour), 0.7)
    steel, rubber, glass = hazed("track", (0.085, 0.078, 0.068), 0.5), hazed("tyre", (0.028, 0.028, 0.028), 0.8), hazed("glass", (0.04, 0.06, 0.07), 0.1)
    half, w = (3.75, 1.78) if modern else (3.15, 1.62)
    low, high = 0.45, 1.42 if modern else 1.30
    p.prism(paint, [(-half, low + 0.42), (-half + 0.55, low), (half - 0.5, low), (half, low + 0.35), (half - 0.1, high), (-half + (1.7 if modern else 1.25), high), (-half + 0.05, low + 0.55)], -w + 0.62, w - 0.62)
    r = 0.33 if modern else 0.40
    count = 7 if modern else 5
    wheels = np.linspace(-half + 1.05, half - 1.05, count)
    for s in (-1, 1):
        a, b = s * (w - 0.60), s * w
        x0, x1 = min(a, b), max(a, b)
        # Track: outer and inner loop with a link every 16 cm
        loop = [(-half + 0.95, 0.06), (half - 0.85, 0.06), (half - 0.12, 0.62), (half - 0.10, 0.92), (half - 0.40, 1.10), (-half + 0.42, 1.10), (-half + 0.10, 0.92), (-half + 0.12, 0.66)]
        points = []
        for (ya, za), (yb, zb) in zip(loop, loop[1:] + loop[:1]):
            n = max(1, int(math.hypot(yb - ya, zb - za) / 0.16))
            points += [(ya + (yb - ya) * k / n, za + (zb - za) * k / n) for k in range(n)]
        for (ya, za), (yb, zb) in zip(points, points[1:] + points[:1]):
            c, d = (yb - ya), (zb - za)
            long = math.hypot(c, d)
            ny, nz = d / long, -c / long
            g = 0.10
            ya, za, yb, zb = ya + c * g, za + d * g, yb - c * g, zb - d * g
            p.prism(steel, [(ya, za), (yb, zb), (yb - ny * 0.07, zb - nz * 0.07), (ya - ny * 0.07, za - nz * 0.07)], x0, x1)
        for y in wheels:
            p.tube(rubber, (x0 + 0.06, y, r + 0.10), (x1 - 0.06, y, r + 0.10), r, sides=20)
            p.tube(paint, (x0 + 0.03, y, r + 0.10), (x1 - 0.03, y, r + 0.10), r * 0.78, sides=20)
            p.tube(dark, (x0, y, r + 0.10), (x1, y, r + 0.10), r * 0.26, sides=10)
        for y, q in ((-half + 0.50, 0.30), (half - 0.48, 0.32)):
            p.tube(dark, (x0 + 0.04, y, 0.76), (x1 - 0.04, y, 0.76), q, sides=16)
        p.box(paint, x0 - 0.03, -half + 0.12, 1.16, x1 + 0.03, half - 0.1, 1.21)
        p.prism(paint, [(-half + 0.13, 1.21), (-half - 0.14, 0.98), (-half - 0.12, 0.94), (-half + 0.13, 1.16)], x0 - 0.03, x1 + 0.03)
        if modern:
            for k in range(7):
                y = -half + 0.35 + k * (2 * half - 0.6) / 7
                p.box(paint, x1 - 0.01 if s > 0 else x0 - 0.05, y + 0.015, 0.62, x1 + 0.05 if s > 0 else x0 + 0.01, y + (2 * half - 0.6) / 7 - 0.015, 1.18)
        else:
            for y in (-1.2, 0.2, 1.5):
                p.box(paint, x0 + 0.04, y, 1.21, x1 - 0.04, y + 1.05, 1.42)
        p.tube(dark, (s * (w - 0.85), -half + (1.1 if modern else 0.55), high - 0.10), (s * (w - 0.85), -half + (1.0 if modern else 0.45), high - 0.10), 0.12)
        p.tube(glass, (s * (w - 0.85), -half + (1.0 if modern else 0.45), high - 0.10), (s * (w - 0.85), -half + (0.98 if modern else 0.43), high - 0.10), 0.10)
    for k in range(6):
        p.box(dark, -w + 0.75, half - 1.5 + k * 0.20, high, w - 0.75, half - 1.42 + k * 0.20, high + 0.035)

    q = Pile()  # turret, turned on its own
    up = math.tan(math.radians(gun_up))
    if modern:
        low_ring = [(-1.45, -0.6), (-0.55, -1.75), (0.55, -1.75), (1.45, -0.6), (1.50, 1.4), (1.2, 2.2), (-1.2, 2.2), (-1.50, 1.4)]
        top_ring = [(-1.25, -0.2), (-0.55, -0.55), (0.55, -0.55), (1.25, -0.2), (1.32, 1.4), (1.08, 2.1), (-1.08, 2.1), (-1.32, 1.4)]
        q.prism(paint, low_ring, high + 0.03, high + 0.78, "z", top_ring)
        muzzle, z = 5.4, high + 0.40
        q.tube(paint, (0, -1.0, z), (0, -1.9, z + 0.9 * up), 0.20, 0.17, 14)
        q.tube(paint, (0, -1.9, z + 0.9 * up), (0, -1.0 - muzzle, z + muzzle * up), 0.088, 0.080, 14)
        q.tube(paint, (0, -4.0, z + 3.0 * up), (0, -4.8, z + 3.8 * up), 0.135, 0.135, 14)
        for x in (-0.95, 0.95):
            q.box(dark, x - 0.22, 1.5, high + 0.78, x + 0.22, 2.05, high + 0.98)
        q.box(paint, 0.35, -0.35, high + 0.78, 0.80, 0.15, high + 1.12)
        q.box(glass, 0.42, -0.37, high + 0.86, 0.73, -0.34, high + 1.06)
        for s in (-1, 1):
            for k in range(3):
                q.tube(dark, (s * 1.42, 0.55 + k * 0.17, high + 0.52), (s * 1.62, 0.40 + k * 0.17, high + 0.66), 0.055)
        hatch, roof = ((-0.55, 0.45), (0.55, 0.65)), high + 0.78
    else:
        q.dome(paint, 0, 0, high, 1.28, 1.42, 0.86, 26, 8, 0.72)
        muzzle, z = 5.6, high + 0.42
        q.tube(paint, (0, -0.9, z), (0, -1.75, z + 0.85 * up), 0.24, 0.15, 14)
        q.tube(paint, (0, -1.7, z + 0.8 * up), (0, -0.9 - muzzle, z + muzzle * up), 0.080, 0.070, 14)
        q.tube(paint, (0, -0.35 - muzzle, z + (muzzle - 0.55) * up), (0, -0.9 - muzzle, z + muzzle * up), 0.115, 0.115, 14)
        q.tube(paint, (0.5, -1.02, high + 0.62), (0.5, -1.30, high + 0.62), 0.17, sides=14)
        q.tube(glass, (0.5, -1.30, high + 0.62), (0.5, -1.31, high + 0.62), 0.14, sides=14)
        q.tube(dark, (-1.05, 0.9, high + 0.55), (0.75, 1.35, high + 0.55), 0.17)
        hatch, roof = ((-0.50, 0.12), (0.48, 0.18)), high + 0.72
    for x, y in hatch:
        q.tube(paint, (x, y, roof - 0.1), (x, y, roof + 0.20), 0.34, 0.31, 16)
        q.tube(dark, (x, y, roof + 0.20), (x, y, roof + 0.24), 0.25, sides=16)
    x, y = hatch[0]
    q.tube(dark, (x, y, roof + 0.2), (x, y - 0.1, roof + 0.48), 0.035)
    q.box(dark, x - 0.06, y - 0.42, roof + 0.46, x + 0.06, y + 0.35, roof + 0.58)
    q.tube(dark, (x, y - 0.4, roof + 0.53), (x, y - 1.35, roof + 0.58), 0.024)
    q.box(dark, x + 0.07, y - 0.2, roof + 0.40, x + 0.25, y + 0.05, roof + 0.58)
    for x in ((-0.9, 1.0) if modern else (-0.8,)):
        q.tube(dark, (x, 1.3, high + 0.5), (x * 1.05, 1.5, high + 3.2), 0.018, 0.008, 5)
    p.finish()
    q.finish()

    def place(x, y, z=0.0, turn=0.0, lean=(0, 0), aim=turret):
        p.place(x, y, z, turn, 1.0, lean)
        q.place(x, y, z, turn + aim, 1.0, lean)
    return place


def stealth_jet():
    """Twin-tailed fighter with flat, angular sides; front at -y."""
    p = Pile()
    skin, dark, canopy = hazed("skin", (0.135, 0.15, 0.17), 0.38), hazed("intake", (0.012, 0.012, 0.014), 0.6), hazed("canopy", (0.16, 0.10, 0.03), 0.06)
    seam = hazed("seam", (0.095, 0.108, 0.125), 0.45)
    rows = [(-8.6, 0.02, 0.02, 0.02, 0.0), (-7.2, 0.50, 0.24, 0.20, 0.0), (-5.6, 0.92, 0.46, 0.36, 0.0), (-4.0, 1.30, 0.66, 0.52, 0.02), (-2.6, 1.95, 0.72, 0.66, 0.04), (0.0, 2.25, 0.70, 0.74, 0.05), (3.0, 2.15, 0.60, 0.66, 0.06), (5.4, 1.75, 0.46, 0.42, 0.08), (6.6, 1.45, 0.30, 0.26, 0.10)]
    v, f = [], []
    for y, w, up, down, z in rows:
        v += [(-w, y, z), (-w * 0.52, y, z + up), (w * 0.52, y, z + up), (w, y, z), (w * 0.58, y, z - down), (-w * 0.58, y, z - down)]
    for j in range(len(rows) - 1):
        f += [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for i in range(6)]
    p.add(skin, v, f)
    p.dome(canopy, 0, -4.4, 0.44, 0.50, 1.65, 0.62, 20, 8, 0.9)
    for s in (-1, 1):
        for outline, z, thick in ((((1.9, -1.9), (6.4, 2.5), (6.4, 3.5), (5.9, 3.9), (1.9, 3.4)), 0.04, 0.12), (((1.4, 4.6), (3.9, 6.4), (3.9, 7.1), (3.3, 7.5), (1.4, 6.6)), 0.06, 0.09)):
            p.prism(skin, [(s * a, b) for a, b in outline], z - thick / 2, z + thick / 2, "z")
        p.prism(seam, [(s * 2.1, 2.75), (s * 5.9, 3.02), (s * 5.9, 3.06), (s * 2.1, 2.80)], 0.10, 0.112, "z")
        a, b, c = Vector((s * 1.35, 3.0, 0.45)), Vector((s * 2.35, 4.7, 2.7)), Vector((s * 0.10, 0, 0.03))
        tail = [a, a + Vector((0, 2.9, 0)), b + Vector((0, 1.55, 0)), b]
        p.add(skin, [q + c for q in tail] + [q - c for q in tail], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        p.add(dark, [(s * 1.42, -3.62, 0.02), (s * 2.0, -2.70, 0.06), (s * 1.30, -2.72, -0.63), (s * 0.95, -3.60, -0.52)], [(0, 1, 2, 3)])
        p.tube(dark, (s * 0.62, 6.0, 0.10), (s * 0.62, 7.3, 0.12), 0.52, 0.40, 14)
    return p.finish()


def flags(places, colours, high=9.0, size=(3.4, 2.0)):
    """Plain coloured flags without a design."""
    pole = hazed("pole", (0.45, 0.45, 0.44), 0.4)
    for i, (x, y, z) in enumerate(places):
        rod(pole, (x, y, z), (x, y, z + high), 0.12)
        v = [(x + size[0] * t / 8, y + 0.35 * math.sin(t * 0.9 + i) * t / 8, z + high - 0.1 - size[1] * u - 0.35 * (t / 8) ** 2) for t in range(9) for u in (0, 1)]
        add("flag", shape("flag", v, [(2 * t, 2 * t + 2, 2 * t + 3, 2 * t + 1) for t in range(8)], hazed("cloth", colours[i % len(colours)], 0.8), True))


def palm(x, y, z, high, lean, rng, bark, frond):
    spine = [Vector((x + lean * (t / 6) ** 2, y, z + high * t / 6)) for t in range(7)]
    for a, b in zip(spine, spine[1:]):
        rod(bark, a, b, 0.42)
    top = spine[-1]
    for k in range(17):
        a, drop, long = k * 2.4 + rng.uniform(-0.2, 0.2), rng.uniform(0.2, 1.2), rng.uniform(2.6, 3.7)
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        line = [top + out * long * s + Vector((0, 0, 1.2 * s - (1.2 + 2.2 * drop) * s * s)) for s in (0, 0.3, 0.6, 0.85, 1.0)]
        v = [q + side * w * e + Vector((0, 0, -abs(w * e) * 0.6)) for q, w in zip(line, (0.07, 0.50, 0.52, 0.34, 0.03)) for e in (-1, 0, 1)]
        add("frond", shape("frond", v, [(j * 3 + e, j * 3 + e + 1, j * 3 + e + 4, j * 3 + e + 3) for j in range(4) for e in (0, 1)], frond))


def arches(p, mat, x0, x1, y, z1, bays, pillar=0.7, depth=0.7, pointed=False):
    """Arcade in the plane y, from the ground to z1."""
    step = (x1 - x0) / bays
    for k in range(bays):
        a, b = x0 + k * step + pillar / 2, x0 + (k + 1) * step - pillar / 2
        r = (b - a) / 2
        spring = z1 - r * (1.25 if pointed else 1.0) - 0.45
        curve = []
        for j in range(13):
            t = math.pi * j / 12
            rise = math.sin(t) * r if not pointed else r * 1.22 * (1 - abs(math.cos(t)) ** 1.6)
            curve.append((a + r - r * math.cos(t), spring + rise))
        for (xa, za), (xb, zb) in zip(curve, curve[1:]):
            p.prism(mat, [(xa, za), (xb, zb), (xb, z1), (xa, z1)], y, y + depth, "y")
        p.box(mat, a - pillar / 2, y, 0, a, y + depth, z1)
        p.box(mat, b, y, 0, b + pillar / 2, y + depth, z1)
        p.box(mat, a - pillar / 2 - 0.06, y - 0.08, spring - 0.16, a + 0.06, y + depth, spring)
        p.box(mat, b - 0.06, y - 0.08, spring - 0.16, b + pillar / 2 + 0.06, y + depth, spring)


def house(wall, wide, floors, trim=None, base="shops", bays=None, deep=12.0, storey=3.6, first=4.6, shutters=None, balcony=(), roof="flat", tiles=None,
          lit=0.0, bow=(), seed=0, awning=None, snow=None, glow=1.6):
    """Street house in the plane y = 0 facing -y, x from 0 to wide."""
    rng = np.random.default_rng(seed + 100)
    p = Pile()
    stone, trim = hazed("wall %s" % (wall,), wall), hazed("trim %s" % (trim or wall,), trim or tuple(min(1, c * 1.25) for c in wall))
    glass, dark = hazed("pane", (0.030, 0.038, 0.045), 0.12), hazed("shade", (0.022, 0.020, 0.018))
    warm, iron = glowing("lit pane", (1.0, 0.62, 0.28), glow), hazed("iron", (0.05, 0.055, 0.055), 0.5)
    leaf = hazed("shutter %s" % (shutters,), shutters) if shutters else None
    bays = bays or max(2, int(wide / 3.4))
    step, high = wide / bays, first + storey * floors
    p.box(stone, 0, 0.0 if base == "shops" else 3.0, 0, wide, deep, first)
    p.box(stone, 0, 0, first, wide, deep, high)
    if base in ("arches", "pointed"):
        arches(p, stone, 0, wide, 0.0, first, bays, 0.75, 0.6, base == "pointed")
        for k in range(bays):
            p.box(warm if rng.random() < lit else dark, (k + 0.25) * step, 2.95, 0.1, (k + 0.75) * step, 3.0, 2.8)
    else:
        for k in range(bays):
            x = (k + 0.5) * step
            p.box(trim, x - step * 0.40, -0.06, 0.2, x + step * 0.40, 0.05, first - 0.75)
            p.box(warm if rng.random() < lit * 1.6 else glass if k % 3 else dark, x - step * 0.36, -0.09, 0.35 if k % 3 else 0.0, x + step * 0.36, 0, first - 0.95)
            for a in (-0.18, 0, 0.18):
                p.box(trim, x + step * a - 0.035, -0.12, 0.35, x + step * a + 0.035, 0, first - 0.95)
            p.box(trim, x - step * 0.36, -0.12, first - 1.75, x + step * 0.36, 0, first - 1.67)
            if awning and k % 2 == 0:
                cloth = hazed("awning %s" % (awning[k // 2 % len(awning)],), awning[k // 2 % len(awning)])
                p.add(cloth, [(x - step * 0.45, -0.05, first - 0.7), (x + step * 0.45, -0.05, first - 0.7), (x + step * 0.45, -1.9, first - 1.6), (x - step * 0.45, -1.9, first - 1.6), (x + step * 0.45, -1.9, first - 1.85), (x - step * 0.45, -1.9, first - 1.85)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    p.box(trim, -0.05, -0.22, first - 0.12, wide + 0.05, 0.1, first + 0.16)
    for i in range(floors):
        z = first + storey * i
        for k in range(bays):
            x = (k + 0.5) * step
            if (i, k) in bow or (i, -1) in bow and k % 3 == 1:  # closed wooden balcony
                wood = hazed("wood", (0.12, 0.070, 0.038))
                p.box(wood, x - 0.95, -1.0, z + 0.35, x + 0.95, 0, z + 3.0)
                p.prism(wood, [(-1.15, z + 3.0), (0, z + 3.0), (0, z + 3.35)], x - 1.1, x + 1.1)
                p.prism(wood, [(-0.95, z + 0.35), (0, z + 0.35), (0, z - 0.35)], x - 0.8, x + 0.8)
                for a in (-0.62, 0, 0.62):
                    p.box(dark, x + a - 0.23, -1.03, z + 1.25, x + a + 0.23, -0.99, z + 2.65)
                continue
            tall = 0.15 if i in balcony else 0.95
            p.box(trim, x - 0.72, -0.10, z + tall - 0.12, x + 0.72, 0.02, z + 2.85)
            p.box(warm if rng.random() < lit else glass, x - 0.55, -0.12, z + tall, x + 0.55, -0.02, z + 2.70)
            p.box(trim, x - 0.03, -0.14, z + tall, x + 0.03, -0.1, z + 2.70)
            p.box(trim, x - 0.85, -0.22, z + 2.85, x + 0.85, 0.02, z + 3.0)
            if leaf:
                for s in (-1, 1):
                    p.box(leaf, x + s * 0.86 - 0.28, -0.09, z + tall, x + s * 0.86 + 0.28, 0, z + 2.70)
            if snow:
                p.box(snow, x - 0.8, -0.24, z + tall - 0.14, x + 0.8, -0.02, z + tall - 0.03)
        if i in balcony:
            p.box(trim, 0.4, -1.15, z - 0.05, wide - 0.4, 0, z + 0.12)
            p.box(iron, 0.4, -1.12, z + 1.02, wide - 0.4, -1.06, z + 1.08)
            for x in np.arange(0.4, wide - 0.38, 0.22):
                p.box(iron, x - 0.015, -1.10, z + 0.1, x + 0.015, -1.07, z + 1.04)
    p.box(trim, -0.15, -0.45, high - 0.30, wide + 0.15, 0.2, high)
    cover = hazed("tiles %s" % (tiles,), tiles) if tiles else trim
    if roof == "flat":
        p.box(stone, 0, -0.05, high, wide, 0.25, high + 0.75)
        p.box(trim, -0.08, -0.15, high + 0.75, wide + 0.08, 0.35, high + 0.90)
    elif roof == "mansard":
        p.prism(cover, [(-0.2, high), (deep, high), (deep - 1.6, high + 3.2), (1.4, high + 3.2)], 0, wide)
        for k in range(bays):
            x = (k + 0.5) * step
            p.box(trim, x - 0.65, 0.05, high + 0.35, x + 0.65, 1.5, high + 2.3)
            p.box(warm if rng.random() < lit else glass, x - 0.45, 0.0, high + 0.6, x + 0.45, 0.1, high + 2.0)
        for x in (0.8, wide - 0.8):
            p.box(stone, x - 0.5, deep * 0.4, high + 2.5, x + 0.5, deep * 0.4 + 1.6, high + 5.0)
        if snow:
            p.prism(snow, [(1.2, high + 3.2), (deep - 1.4, high + 3.2), (deep - 1.8, high + 3.45), (1.6, high + 3.45)], 0, wide)
    elif roof == "gable":
        p.prism(cover, [(-1.0, high - 0.15), (deep + 1, high - 0.15), (deep / 2, high + 2.7)], -0.4, wide + 0.4)
    elif roof == "eaves":  # hipped roof with a curved, raised edge
        eaves(p, cover, trim, -1.5, wide + 1.5, -1.9, deep + 1.5, high - 0.2, 3.0)
    return p.finish(), high


def eaves(p, tile, wood, x0, x1, y0, y1, z, rise):
    n = 6
    cx, cy, half, deep = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    ridge = max(half - deep, half * 0.25)
    rings = []
    for j in range(n + 1):
        t = j / n
        h = z + rise * (t ** 1.7)
        ring = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for e in range(8):
                u = e / 8
                ax, ay = {(-1, -1): (-1 + 2 * u, -1), (1, -1): (1, -1 + 2 * u), (1, 1): (1 - 2 * u, 1), (-1, 1): (-1, 1 - 2 * u)}[sx, sy]
                corner = (abs(ax) * abs(ay)) ** 6 * 0.75 * (1 - t) ** 2
                ring.append((cx + ax * (half + (ridge - half) * t), cy + ay * deep * (1 - t * 0.97), h + corner))
        rings.append(ring)
    m = len(rings[0])
    p.add(tile, [q for ring in rings for q in ring], [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n) for i in range(m)])
    p.add(wood, [(a, b, c - 0.18) for a, b, c in rings[0]] + rings[0], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m))[::-1]])
    p.box(tile, cx - ridge - 0.3, cy - 0.22, z + rise - 0.1, cx + ridge + 0.3, cy + 0.22, z + rise + 0.35)
    for k in np.arange(x0 + 0.5, x1 - 0.4, 0.62):  # tile rolls on the street side
        inner = max(-1, min(1, (k - cx) / half))
        line = [(cx + inner * (half + (ridge - half) * t), cy - deep * (1 - t * 0.97), z + rise * t ** 1.7 + 0.03) for t in np.linspace(0, 1, 6)]
        for a, b in zip(line, line[1:]):
            p.tube(tile, a, b, 0.085, sides=5)


def row(houses, x, y, turn, gap=0.0):
    """Places houses side by side along a street; turn 90 faces +x, -90 faces -x."""
    along = 0.0
    for (pile, _), wide in houses:
        a = math.radians(turn)
        pile.place(x + along * math.cos(a), y + along * math.sin(a), 0, turn)
        along += wide + gap


def street(tar, kerb, half=5.0, walk=3.2, long=400):
    ground(kerb, (half + walk, long), (0, long - 60), 0.12)
    ground(tar, (half, long), (0, long - 60), 0.14)


# State pictures

WARM = dict(DAY, haze=(0.80, 0.66, 0.50), sun=(-0.55, -0.45, 0.55), sun_colour=(1.0, 0.82, 0.58), sun_power=5.2, exposure=0.15, near=60, far=900)


def urban_african():
    MOOD.update(WARM, haze=(0.66, 0.66, 0.66), exposure=0.55)
    rng = np.random.default_rng(11)
    ground(hazed("laterite", (0.33, 0.15, 0.075)))
    street(hazed("road", (0.27, 0.15, 0.09)), hazed("verge", (0.36, 0.19, 0.11)), 5.5, 3.5)
    walls = ((0.62, 0.44, 0.22), (0.66, 0.60, 0.50), (0.40, 0.52, 0.50), (0.58, 0.30, 0.20))
    cloth = ((0.65, 0.40, 0.06), (0.55, 0.10, 0.06), (0.08, 0.25, 0.32))
    tin = (0.34, 0.20, 0.15)
    for s, x, turn in ((-1, -9.2, 90), (1, 9.2, -90)):
        for k in range(-2, 7):
            w = 15.0
            h = house(walls[(k + (s > 0)) % 4], w, 1 if k % 3 else 2, (0.75, 0.70, 0.60), "arches" if k % 2 == 0 else "shops", 4, shutters=(0.10, 0.24, 0.20), balcony=(0,), roof="gable" if k % 2 else "flat", tiles=tin, awning=cloth, seed=k + 3 * s)
            h[0].place(x, (k * 16.5 + 5) if turn == 90 else (k * 16.5 + 5 + w), 0, turn)
    bark, frond = hazed("palm", (0.20, 0.15, 0.10)), hazed("frond", (0.060, 0.12, 0.030))
    for x, y, hgt in ((-7.0, 17, 10), (7.6, 27, 12), (-7.4, 44, 13), (7.2, 62, 10), (-7, 78, 12)):
        palm(x, y, 0, hgt, rng.uniform(-1.5, 1.5), rng, bark, frond)
    for x, y, c in ((-6.8, 9.5, 0), (7.4, 14, 1), (-6.6, 25, 2), (7.0, 34, 0)):  # market parasols and stalls
        rod(bark, (x, y, 0), (x, y, 2.7), 0.09)
        q = Pile()
        q.tube(hazed("cloth %d" % c, cloth[c]), (0, 0, 2.3), (0, 0, 3.0), 1.6, 0.05, 10)
        q.box(bark, -0.8, -0.5, 0.1, 0.8, 0.5, 0.95)
        for a in range(5):
            q.dome(hazed("fruit %d" % (a % 2), ((0.65, 0.30, 0.04), (0.25, 0.35, 0.05))[a % 2]), -0.6 + a * 0.3, 0, 0.95, 0.16, 0.35, 0.16, 8, 3)
        q.finish().place(x, y, 0.1, 15 * c)
    put(SALOONS[0], "cwp_vehicle_01", 2.6, 11, 0.14, 172, CAR)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", -2.6, 24, 0.14, 4, LORRY)
    put(SALOONS[2], "cwp_vehicle_01", 2.7, 41, 0.14, 180, CAR)
    town(rng, OFFICES + FLATS, range(-260, 300, 105), (240, 350, 460), CITY)
    trees([(rng.choice([-1, 1]) * rng.uniform(24, 90), rng.uniform(100, 200)) for _ in range(40)], rng)
    return (-1.2, -10, 3.4), (0.5, 24, 4.6), 26


def urban_arabic():
    MOOD.update(WARM, haze=(0.86, 0.66, 0.42), sun=(0.42, -0.70, 0.48), sun_colour=(1.0, 0.72, 0.40), exposure=0.6)
    rng = np.random.default_rng(12)
    ground(hazed("sand", (0.46, 0.33, 0.20)))
    street(hazed("road", (0.33, 0.26, 0.18)), hazed("paving", (0.50, 0.40, 0.27)), 4.6, 2.6)
    walls = ((0.62, 0.47, 0.29), (0.70, 0.57, 0.38), (0.55, 0.38, 0.22), (0.72, 0.63, 0.47))
    for s, x, turn in ((-1, -7.4, 90), (1, 7.4, -90)):
        for k in range(-2, 8):
            w = 13.0
            h = house(walls[(k * 3 + (s > 0)) % 4], w, 2 + (k * 7 + (s > 0)) % 3, None, "pointed" if (k + (s > 0)) % 2 else "arches", 4, bow={(0, -1), (1, -1)} if k % 2 else {(1, 0), (1, 2), (2, 1)}, roof="flat", seed=k + 9 * s)
            h[0].place(x, (k * 13.2 + 4) if turn == 90 else (k * 13.2 + 4 + w), 0, turn)
    p = Pile()  # mosque at the end of the street
    stone, lead = hazed("mosque", (0.72, 0.62, 0.45)), hazed("dome", (0.20, 0.36, 0.33), 0.4)
    p.box(stone, -16, 0, 0, 16, 26, 13)
    arches(p, stone, -13, 13, -0.8, 11, 5, 1.0, 0.8, True)
    for k in range(-15, 16, 2):
        p.box(stone, k - 0.6, -0.1, 13, k + 0.6, 0.5, 14.1)
    p.tube(stone, (0, 13, 13), (0, 13, 17), 8.4, sides=24)
    p.dome(lead, 0, 13, 17, 8.6, 8.6, 9.0, 28, 9)
    p.tube(lead, (0, 13, 26), (0, 13, 28.5), 0.22, 0.05)
    for x in (-19, 19):
        p.box(stone, x - 2.2, 1, 0, x + 2.2, 5.4, 17)
        p.tube(stone, (x, 3.2, 17), (x, 3.2, 32), 1.7, 1.5, 12)
        p.tube(stone, (x, 3.2, 29.5), (x, 3.2, 31), 1.6, 2.5, 12)
        p.tube(stone, (x, 3.2, 31), (x, 3.2, 38), 1.1, 1.0, 12)
        p.dome(lead, x, 3.2, 38, 1.4, 1.4, 2.8, 12, 6)
    p.finish().place(0, 104, 0, 0, 1.15)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 2.3, 25, 0.14, 180, LORRY)
    put(SALOONS[1], "cwp_vehicle_01", -2.4, 13, 0.14, 6, CAR)
    put(SALOONS[2], "cwp_vehicle_01", -2.4, 42, 0.14, 0, CAR)
    wood = hazed("crate", (0.26, 0.17, 0.09))
    for x, y, h in ((-5.6, 8.5, 1.1), (-5.5, 10, 0.8), (6.0, 15, 1.0), (5.8, 32, 1.2)):
        box(wood, x - 0.55, y - 0.55, 0.1, x + 0.55, y + 0.55, h, 12)
    for y, c in ((13, (0.50, 0.10, 0.06)), (33, (0.62, 0.50, 0.30))):  # cloth shades across the street
        v = [(-7.4 + 14.8 * a / 10, y + b * 5, 9.6 - 1.4 * math.sin(math.pi * a / 10)) for a in range(11) for b in (0, 1)]
        add("shade", shape("shade", v, [(2 * a, 2 * a + 2, 2 * a + 3, 2 * a + 1) for a in range(10)], hazed("shade %d" % y, c), True))
    town(rng, FLATS, (-300, -190, 190, 300), (260, 380), CITY)
    return (1.0, -9.5, 3.2), (-0.2, 24, 5.8), 26


def urban_asian():
    MOOD.update(NIGHT, lamps=1.6, exposure=1.35, haze=(0.075, 0.070, 0.105), near=40, far=600,
                sky=[(0.0, (0.34, 0.17, 0.17)), (0.08, (0.19, 0.13, 0.19)), (0.22, (0.060, 0.075, 0.140)), (0.5, (0.016, 0.030, 0.075)), (1.0, (0.006, 0.012, 0.035))])
    rng = np.random.default_rng(13)
    ground(hazed("ground", (0.05, 0.05, 0.05), 0.4))
    street(hazed("wet road", (0.035, 0.036, 0.040), 0.10), hazed("paving", (0.09, 0.09, 0.09), 0.25), 4.6, 2.4)
    walls = ((0.24, 0.15, 0.10), (0.36, 0.33, 0.28), (0.18, 0.11, 0.075), (0.30, 0.20, 0.14))
    signs = ((1.0, 0.16, 0.08), (0.20, 0.80, 0.85), (1.0, 0.62, 0.12), (0.95, 0.25, 0.50), (0.90, 0.88, 0.75))
    paper = glowing("lantern", (1.0, 0.16, 0.035), 0.55)
    frame = hazed("sign frame", (0.04, 0.04, 0.045))
    for s, x, turn in ((-1, -7.2, 90), (1, 7.2, -90)):
        for k in range(-2, 9):
            w = 11.0
            h, high = house(walls[(k * 3 + (s > 0)) % 4], w, 1 + (k + (s > 0)) % 2, (0.10, 0.055, 0.035), "shops", 3, storey=3.2, first=3.9, balcony=(0,) if k % 2 else (), roof="eaves", tiles=(0.060, 0.075, 0.085), lit=0.55, seed=k + 5 * s, glow=0.22)
            y = k * 14.2 + 3
            h.place(x, y if turn == 90 else y + w, 0, turn)
            light((s * 5.6, y + 5.5, 2.4), (1.0, 0.58, 0.26), 70, 0.6)
            for j in range(2):  # blank upright signs
                c = signs[int(rng.integers(5))]
                sy, z, tall = y + 1.5 + j * 7.5, 4.6 + rng.uniform(0, 0.8), rng.uniform(2.2, 3.2)
                box(frame, s * 6.9 - 0.65, sy - 0.12, z - 0.1, s * 6.9 + 0.45, sy + 0.12, z + tall + 0.1)
                box(glowing("sign %d" % signs.index(c), c, 0.42), s * 6.9 - 0.55, sy - 0.15, z, s * 6.9 + 0.35, sy + 0.15, z + tall)
            for j in range(4):
                add("lantern", ball("lantern", paper, 2), (s * 6.0, y + 1.8 + j * 2.4, 3.35), 0, (0.26, 0.26, 0.34))
    wire = hazed("wire", (0.02, 0.02, 0.02))
    for y in range(6, 110, 21):
        rod(wire, (-5.4, y, 0), (-5.4, y, 9), 0.22)
        rod(wire, (-6.5, y, 8.2), (-4.3, y, 8.2), 0.12)
        for a in (-6.3, -5.0, -4.5):
            rod(wire, (a, y, 8.3), (a, y + 10.5, 7.6), 0.04)
            rod(wire, (a, y + 10.5, 7.6), (a, y + 21, 8.3), 0.04)
    for x, y, turn, name in ((2.3, 12, 180, 1), (-2.3, 27, 0, 0), (2.3, 38, 180, 2)):
        put(SALOONS[name], "cwp_vehicle_01", x, y, 0.14, turn, CAR)
        headlamps(x, y, turn)
    p = Pile()  # tiered gate tower beyond
    wood, tile, red = hazed("tower wood", (0.12, 0.06, 0.04)), hazed("tower tile", (0.05, 0.07, 0.08)), hazed("tower red", (0.30, 0.06, 0.035))
    for k in range(4):
        half, z = 9 - k * 1.7, k * 6.5
        p.box(red, -half, -half, z, half, half, z + 5)
        for a in np.linspace(-half + 0.8, half - 0.8, 5):
            p.box(glowing("tower pane", (1.0, 0.55, 0.22), 0.25), a - 0.6, -half - 0.05, z + 1.4, a + 0.6, -half, z + 3.8)
        eaves(p, tile, wood, -half - 2.4, half + 2.4, -half - 2.4, half + 2.4, z + 5, 2.4)
    p.finish().place(-9, 165, 0, 0)
    town(rng, FLATS, range(-300, 340, 110), (300, 420), CITY)
    return (-0.8, -9.0, 2.7), (0.4, 24, 4.6), 26


def urban_european():
    MOOD.update(DAY, haze=(0.70, 0.70, 0.70), sun=(-0.6, -0.5, 0.40), sun_colour=(1.0, 0.86, 0.68), sun_power=2.4, exposure=0.35, near=50, far=750,
                sky=[(0.0, (0.80, 0.76, 0.70)), (0.12, (0.66, 0.68, 0.70)), (0.35, (0.46, 0.52, 0.60)), (1.0, (0.28, 0.36, 0.46))])
    rng = np.random.default_rng(14)
    snow = hazed("snow", (0.74, 0.77, 0.82), 0.7)
    ground(snow)
    street(hazed("slush", (0.21, 0.20, 0.20), 0.35), snow, 6.5, 4.0)
    rail = hazed("rail", (0.10, 0.10, 0.10), 0.3)
    for x in (-3.0, -1.5):
        box(rail, x - 0.05, -60, 0.14, x + 0.05, 500, 0.165)
    walls = ((0.42, 0.37, 0.29), (0.40, 0.22, 0.15), (0.50, 0.46, 0.38), (0.36, 0.34, 0.30))
    for s, x, turn in ((-1, -10.6, 90), (1, 10.6, -90)):
        for k in range(-2, 7):
            w = 19.0
            h = house(walls[(k + 2 * (s > 0)) % 4], w, 3 + k % 2, (0.56, 0.52, 0.44), "arches" if (k + (s > 0)) % 2 else "shops", 6, balcony=(0,) if k % 2 else (), roof="mansard", tiles=(0.10, 0.11, 0.125), lit=0.13, snow=snow, seed=k + 7 * s)
            h[0].place(x, (k * 19 + 3) if turn == 90 else (k * 19 + 3 + w), 0, turn)
    bark = hazed("bare tree", (0.075, 0.062, 0.052))
    for s in (-1, 1):
        for y in range(6, 130, 13):
            def limb(a, way, long, thick, depth):
                b = a + way * long
                rod(bark, a, b, thick)
                if depth:
                    for _ in range(3):
                        turn = Vector(rng.normal(0, 0.55, 3))
                        turn.z = abs(turn.z) * 0.6
                        limb(b, (way + turn).normalized(), long * 0.68, thick * 0.6, depth - 1)
            limb(Vector((s * 8.2, y, 0)), Vector((0, 0, 1)), 2.6, 0.26, 4)
    lamp, post = glowing("lamp", (1.0, 0.80, 0.50), 9), hazed("post", (0.05, 0.055, 0.055), 0.5)
    for y in range(12, 120, 22):
        for s in (-1, 1):
            rod(post, (s * 7.2, y, 0), (s * 7.2, y, 4.6), 0.13)
            add("lamp", ball("lamp", lamp, 2), (s * 7.2, y, 4.8), 0, (0.24, 0.24, 0.32))
    p = Pile()  # tram
    cream, red, pane = hazed("tram cream", (0.62, 0.55, 0.38), 0.4), hazed("tram red", (0.36, 0.045, 0.035), 0.35), hazed("tram pane", (0.05, 0.06, 0.065), 0.1)
    p.box(red, -1.1, -6, 0.55, 1.1, 6, 1.55)
    p.box(cream, -1.1, -6, 1.55, 1.1, 6, 2.95)
    p.prism(cream, [(-1.1, 2.95), (1.1, 2.95), (0.75, 3.35), (-0.75, 3.35)], -5.9, 5.9, "y")
    for s in (-1, 1):
        for k in range(8):
            p.box(pane, s * 1.12 - 0.02, -5.6 + k * 1.42, 1.65, s * 1.12 + 0.02, -4.45 + k * 1.42, 2.65)
        p.box(pane, -0.9, s * 6.02 - 0.02, 1.65, 0.9, s * 6.02 + 0.02, 2.70)
        p.tube(rail, (-0.9, s * 2.4, 0.4), (0.9, s * 2.4, 0.4), 0.38)
    p.dome(lamp, 0, -6.02, 1.1, 0.14, 0.06, 0.14, 10, 4)
    p.tube(rail, (0, 0, 3.35), (0, 1.2, 5.4), 0.03)
    p.tube(rail, (-0.8, 1.2, 5.4), (0.8, 1.2, 5.4), 0.03)
    p.finish().place(-2.25, 27, 0.14, 0)
    rod(rail, (-2.25, -60, 5.42), (-2.25, 400, 5.42), 0.03)
    put(SALOONS[1], "cwp_vehicle_01", 3.4, 13.5, 0.14, 180, CAR)
    put(SALOONS[0], "cwp_vehicle_01", 3.5, 44, 0.14, 180, CAR)
    town(rng, FLATS, range(-300, 340, 110), (260, 380), CITY)
    return (1.6, -11, 3.6), (-0.6, 26, 5.8), 27


def urban_latin_american():
    MOOD.update(DAY, haze=(0.62, 0.70, 0.76), sun=(0.55, -0.62, 0.62), exposure=0.20, near=90, far=1700)
    rng = np.random.default_rng(15)
    ground(hazed("ground", (0.30, 0.26, 0.20)))
    street(hazed("cobbles", (0.17, 0.16, 0.155), 0.7), hazed("paving", (0.42, 0.38, 0.32)), 4.8, 2.6)
    walls = ((0.62, 0.14, 0.085), (0.68, 0.46, 0.12), (0.14, 0.36, 0.42), (0.62, 0.52, 0.42), (0.55, 0.26, 0.26), (0.22, 0.42, 0.26))
    white = (0.76, 0.73, 0.66)
    for s, x, turn in ((-1, -7.6, 90), (1, 7.6, -90)):
        for k in range(-2, 8):
            w = 14.0
            h = house(walls[(k + 3 * (s > 0)) % 6], w, 1 + (k + (s > 0)) % 2, white, "arches" if k % 2 == 0 else "shops", 4, shutters=(0.10, 0.20, 0.18), balcony=(0, 1), roof="flat" if k % 3 else "gable", tiles=(0.46, 0.17, 0.085), seed=k + 11 * s)
            h[0].place(x, (k * 14 + 3) if turn == 90 else (k * 14 + 3 + w), 0, turn)
    p = Pile()  # church
    wall, tile, dark = hazed("church", (0.74, 0.66, 0.50)), hazed("church dome", (0.52, 0.27, 0.10), 0.5), hazed("belfry", (0.05, 0.045, 0.04))
    p.box(wall, -9, 0, 0, 9, 34, 15)
    p.prism(wall, [(-9, 15), (9, 15), (5, 18.5), (0, 20.5), (-5, 18.5)], 0, 1.2, "y")
    p.box(dark, -1.8, -0.1, 0, 1.8, 0.1, 6)
    p.tube(dark, (0, -0.05, 12), (0, 0.1, 12), 1.5, sides=20)
    for x in (-11.5, 11.5):
        p.box(wall, x - 2.8, 0, 0, x + 2.8, 5.6, 20)
        for z in (20, 25.5):
            w = 2.5 if z == 20 else 1.9
            p.box(wall, x - w, 2.8 - w, z, x + w, 2.8 + w, z + 5)
            p.box(dark, x - 0.8, 2.75 - w, z + 0.9, x + 0.8, 2.85 - w, z + 3.9)
            p.box(wall, x - w - 0.3, 2.5 - w, z + 5, x + w + 0.3, 3.1 + w, z + 5.5)
        p.dome(tile, x, 2.8, 31, 2.0, 2.0, 2.6, 16, 6)
    p.tube(wall, (0, 24, 15), (0, 24, 22), 6.6, sides=20)
    p.dome(tile, 0, 24, 22, 6.9, 6.9, 7.2, 24, 8)
    p.tube(wall, (0, 24, 29), (0, 24, 31.5), 1.0)
    p.finish().place(1, 121, 0, 0)
    bark, frond = hazed("palm", (0.22, 0.17, 0.12)), hazed("frond", (0.055, 0.12, 0.030))
    for x, y, hgt in ((-6.3, 21, 9), (6.3, 14, 10), (6.4, 38, 11), (-6.3, 50, 10), (6.2, 66, 9), (-6.2, 78, 11)):
        palm(x, y, 0, hgt, rng.uniform(-1, 1), rng, bark, frond)
    for x, y, turn, name in ((2.5, 12, 176, 0), (-2.5, 24, 0, 2), (3.7, 33, 180, 1), (-2.5, 52, 0, 0)):
        put(SALOONS[name], "cwp_vehicle_01", x, y, 0.14, turn, CAR)
    hills(hazed("mountain", (0.13, 0.20, 0.11)), 1300, 210, 3000, 600, 4.0)
    return (-1.0, -9.5, 3.3), (0.4, 24, 5.0), 26


def docks():
    MOOD.update(DAY, haze=(0.66, 0.60, 0.56), sun=(-0.8, 0.10, 0.22), sun_colour=(1.0, 0.70, 0.46), sun_power=4.6, exposure=0.40, near=120, far=1500,
                sky=[(0.0, (0.95, 0.68, 0.46)), (0.10, (0.72, 0.62, 0.58)), (0.26, (0.34, 0.44, 0.56)), (0.5, (0.14, 0.26, 0.42)), (1.0, (0.06, 0.15, 0.32))])
    rng = np.random.default_rng(16)
    water((0.018, 0.050, 0.060), 8, 0.7, 3000)
    stone, seam = hazed("quay", (0.24, 0.23, 0.21), 0.6), hazed("seam", (0.13, 0.125, 0.115))
    box(stone, 4, -80, -3, 60, 500, 2.4)
    for y in range(-80, 300, 6):
        box(seam, 4, y - 0.05, 2.4, 60, y + 0.05, 2.41)
    put("cwp_ship_freighter_01", "cwp_ship_01", -10, 62, 0, 180, 15)
    put("cwp_ship_container_01", "cwp_ship_01", -14, 215, 0, 180, 17)
    put("cwp_ship_tanker_01", "cwp_ship_01", -125, 250, 0, 60, 15)
    steel, yellow, cab = hazed("crane", (0.13, 0.24, 0.27), 0.5), hazed("crane jib", (0.60, 0.40, 0.06), 0.5), hazed("cab", (0.07, 0.10, 0.11), 0.3)
    for y, turn in ((22, 118), (58, 78), (98, 100), (140, 70)):  # luffing cranes on rails
        p = Pile()
        for a in (-3, 3):
            for b in (-3, 3):
                p.tube(steel, (a, b, 0), (a * 0.6, b * 0.6, 11), 0.28, sides=6)
            p.box(steel, a - 0.5, -3.8, 0, a + 0.5, 3.8, 0.9)
        p.box(steel, -2.4, -2.4, 10.8, 2.4, 2.4, 11.6)
        p.box(cab, -1.9, -2.4, 11.6, 1.9, 3.6, 15)
        for a in (-1.0, 1.0):
            p.tube(yellow, (a, -2, 13), (a * 0.25, -21, 31), 0.16, sides=6)
            p.tube(yellow, (a * 0.7, 0.5, 15), (0, 1.5, 21), 0.14, sides=6)
        for k in range(1, 9):
            t, u = k / 9, (k - 1) / 9
            p.tube(yellow, (1 - 0.75 * u, -2 - 19 * u, 13 + 18 * u), (-1 + 0.75 * t, -2 - 19 * t, 13 + 18 * t), 0.08, sides=5)
        p.tube(cab, (0, 1.5, 21), (0, -21, 31), 0.05, sides=4)
        p.tube(cab, (0, -21, 31), (0, -21, 9), 0.05, sides=4)
        p.box(cab, -0.4, -21.4, 8.2, 0.4, -20.6, 9)
        p.finish().place(10, y, 2.4, turn)
    kinds = [hazed("crate %d" % i, c) for i, c in enumerate(((0.30, 0.20, 0.11), (0.24, 0.17, 0.10), (0.34, 0.25, 0.15), (0.16, 0.20, 0.13)))]
    for k in range(60):
        x, y, s = rng.uniform(16, 24), rng.uniform(4, 190), rng.uniform(0.7, 1.3)
        box(kinds[k % 4], -s, -s, 0, s, s, s * 1.5, rng.uniform(-8, 8), (x, y, 2.4))
    for y in range(-2, 200, 14):
        p = Pile()
        p.tube(cab, (0, 0, 0), (0, 0, 0.7), 0.28, 0.24)
        p.tube(cab, (0, 0, 0.7), (0, 0, 0.85), 0.42, 0.42)
        p.finish().place(5, y, 2.4)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 14.5, 13, 2.42, 8, LORRY)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 14.5, 40, 2.42, 0, LORRY)
    for y in range(20, 260, 62):  # sheds
        put("cwp_factory_light_01", "cwp_factory_01", 46, y, 2.4, 90, 32)
    town(rng, FLATS + OFFICES, range(-500, 500, 110), (560, 700), CITY)
    return (6.8, -22, 7.0), (0.6, 40, 11), 25


def ocean():
    MOOD.update(DAY, haze=(0.30, 0.37, 0.42), sun=(-0.65, 0.40, 0.30), sun_colour=(1.0, 0.80, 0.60), sun_power=2.6, exposure=0.55, near=160, far=1500, cover=(0.36, 0.58),
                sky=[(0.0, (0.62, 0.56, 0.48)), (0.10, (0.38, 0.42, 0.46)), (0.30, (0.18, 0.25, 0.32)), (1.0, (0.08, 0.13, 0.19))],
                clouds=[(0.40, (0.66, 0.60, 0.54)), (0.56, (0.26, 0.30, 0.35)), (0.72, (0.10, 0.13, 0.17))])
    swell(rng := np.random.default_rng(17), 1.0)
    fighting_ship("destroyer_missile", 8, 112, 0.2, -68, (3.0, -4))
    fighting_ship("cruiser_missile", 130, 330, -1.0, -28, (-1.5, 3))
    fighting_ship("frigate_missile", -120, 390, -1.0, -35, (2, -3))
    foam = hazed("foam", (0.70, 0.75, 0.78), 0.9)
    bow = Vector((8 - math.sin(math.radians(68)) * 77, 112 - math.cos(math.radians(68)) * 77, 0.5))
    spray(foam, bow, -68, rng, 0.45)
    return (-62, -24, 8.5), (-14, 90, 17), 30


def swell(rng, power, half=1400):
    """Heavy sea as real relief near the ship."""
    water((0.012, 0.036, 0.048), 6, 1.2, 9000)
    base = bpy.data.materials["water"]

    def height(x, y):
        far = max(0.0, 1 - math.hypot(x, y - 60) / half)
        long = math.sin(x * 0.045 + y * 0.075 + 2.2 * noise.noise((x / 90, y / 90, 0)))
        return power * far * (1.9 * long + 2.4 * noise.noise((x / 26, y / 18, 3)) + 0.9 * noise.noise((x / 8, y / 6, 7))) + 0.6
    ground(base, (420, 420), (0, 300), 0, 420, height)


def fighting_ship(name, x, y, z, turn, lean=(0, 0)):
    """Warship model with its mounts left off; metres, front at -y before the turn."""
    from loading_screen import model
    for _, mesh in model("cwp_warship_" + name, "cwp_warship_01"):
        if "flag" in _:
            continue
        obj = bpy.data.objects.new(name, mesh)
        obj.matrix_world = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean[0]), 4, "X")
                            @ Matrix.Rotation(math.radians(lean[1]), 4, "Y") @ Matrix.Scale(WAR, 4))
        bpy.context.scene.collection.objects.link(obj)


def spray(mat, at, turn, rng, power=1.0):
    """White water thrown up on both sides of a bow."""
    drops = [ball("drop", mat, 2, 0.5, 2.0, s) for s in range(4)]
    a = math.radians(turn)
    ahead, side = Vector((math.sin(a), -math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0))
    for k in range(420):
        s, t = rng.choice((-1, 1)), rng.random()
        out = 1.0 + 15 * t * rng.uniform(0.6, 1.1)
        p = at - ahead * (t * 34 * rng.uniform(0.8, 1.1)) + side * s * out + Vector((0, 0, power * rng.uniform(0, 6.5) * (1 - t) ** 1.5))
        size = rng.uniform(0.2, 0.75) * (1.1 - 0.5 * t)
        add("drop", drops[k % 4], p, rng.uniform(0, 360), (size, size * 1.4, size * 0.55))


# Interface illustrations

def furniture():
    wood, leather = hazed("table", (0.15, 0.075, 0.035), 0.22), hazed("leather", (0.060, 0.030, 0.020), 0.4)
    q = Pile()  # chair, facing -y
    for a in (-0.26, 0.26):
        for b in (-0.25, 0.27):
            q.box(wood, a - 0.03, b - 0.03, 0, a + 0.03, b + 0.03, 0.46)
        q.box(wood, a - 0.03, 0.24, 0.46, a + 0.03, 0.30, 1.12)
        q.box(wood, a - 0.04, -0.25, 0.66, a + 0.04, 0.27, 0.71)
    q.box(leather, -0.27, -0.27, 0.44, 0.27, 0.27, 0.54)
    q.box(leather, -0.24, 0.23, 0.60, 0.24, 0.29, 1.08)
    t = Pile()  # telephone
    black, dial = hazed("bakelite", (0.012, 0.012, 0.013), 0.15), hazed("dial", (0.55, 0.52, 0.45))
    t.prism(black, [(-0.12, 0), (0.12, 0), (0.07, 0.10), (-0.02, 0.10)], -0.10, 0.10)
    t.tube(black, (-0.13, 0.04, 0.14), (0.13, 0.04, 0.14), 0.022)
    for s in (-1, 1):
        t.tube(black, (s * 0.12, 0.04, 0.15), (s * 0.12, 0.04, 0.09), 0.035)
    t.tube(dial, (0, -0.075, 0.055), (0, -0.085, 0.065), 0.045, sides=14)
    lamp = Pile()
    brass, shade = hazed("brass", (0.45, 0.30, 0.10), 0.25), glowing("shade", (0.10, 0.50, 0.22), 1.2)
    lamp.tube(brass, (0, 0, 0), (0, 0, 0.03), 0.10, sides=16)
    lamp.tube(brass, (0, 0, 0.03), (0, 0, 0.36), 0.012)
    lamp.prism(shade, [(-0.09, 0.34), (0.09, 0.34), (0.04, 0.45), (-0.04, 0.45)], -0.17, 0.17)
    return wood, leather, q.finish(), t.finish(), lamp.finish()


def room(wood, wide=7.0, deep=6.0, high=4.2, daylight=True):
    """Panelled room; tall windows in the back wall."""
    wall, plaster = hazed("panelling", (0.12, 0.070, 0.040), 0.45), hazed("plaster", (0.36, 0.34, 0.29))
    p = Pile()
    p.box(wood, -wide, -8, -0.1, wide, deep, 0)
    p.box(plaster, -wide, deep, 1.1, wide, deep + 0.3, high + 1) if not daylight else None
    p.box(wall, -wide, deep - 0.05, 0, wide, deep + 0.25, 1.1)
    for s in (-1, 1):
        p.box(plaster, s * wide - 0.1, -8, 1.1, s * wide + 0.1, deep, high)
        p.box(wall, s * wide - 0.16, -8, 0, s * wide + 0.16, deep, 1.1)
    p.box(plaster, -wide, -8, high, wide, deep + 0.3, high + 0.2)
    curtain = hazed("curtain", (0.20, 0.045, 0.035))
    if daylight:
        bright = glowing("sky outside", (0.80, 0.90, 1.0), 2.2)
        edges = [-wide, -4.9, -3.1, -0.9, 0.9, 3.1, 4.9, wide]
        for a, b in zip(edges[::2], edges[1::2]):
            p.box(plaster, a, deep, 1.1, b, deep + 0.3, high)
        for x in (-4.0, 0, 4.0):
            p.box(plaster, x - 1.0, deep, 3.8, x + 1.0, deep + 0.3, high)
            p.box(bright, x - 1.0, deep + 0.5, 1.0, x + 1.0, deep + 0.52, 3.9)
            for a in (-0.88, -0.3, 0.3, 0.88):
                p.box(plaster, x + a - 0.03, deep + 0.1, 1.1, x + a + 0.03, deep + 0.16, 3.8)
            for z in (1.12, 2.0, 2.9, 3.78):
                p.box(plaster, x - 0.9, deep + 0.1, z - 0.03, x + 0.9, deep + 0.16, z + 0.03)
            for s in (-1, 1):
                for k in range(6):
                    p.tube(curtain, (x + s * (0.92 + k * 0.10), deep - 0.12, 0.1), (x + s * (0.88 + k * 0.11), deep - 0.12, 4.0), 0.07, sides=8)
            beam((x, deep + 0.4, 3.6), (x * 0.6, 0, 0.8), (0.80, 0.90, 1.0), 900, 95)
    p.finish().place()


def papers(rng, places, top):
    sheet, folder = hazed("paper", (0.72, 0.68, 0.58)), hazed("folder", (0.40, 0.27, 0.12))
    for i, (x, y) in enumerate(places):
        for k in range(3):
            mat = folder if k == 0 and i % 2 else sheet
            box(mat, -0.12, -0.16, 0, 0.12, 0.16, 0.003, rng.uniform(-35, 35), (x + rng.uniform(-0.09, 0.09), y + rng.uniform(-0.09, 0.09), top + 0.002 + k * 0.004))


def conference():
    """Opening moves: a negotiating table laid out before the delegations come in."""
    MOOD.update(NIGHT, exposure=1.0, sun_power=0.0, near=30, far=200, haze=(0.10, 0.10, 0.10))
    rng = np.random.default_rng(21)
    wood, leather, chair, phone, lamp = furniture()
    room(wood)
    p = Pile()
    p.box(wood, -3.4, -0.95, 0.72, 3.4, 0.95, 0.80)
    p.box(hazed("baize", (0.035, 0.12, 0.060)), -3.15, -0.72, 0.80, 3.15, 0.72, 0.806)
    for x in (-2.4, 0, 2.4):
        p.box(wood, x - 0.35, -0.4, 0, x + 0.35, 0.4, 0.72)
    p.finish().place()
    for k in range(6):
        x = -2.75 + k * 1.1
        chair.place(x, 1.35, 0, rng.uniform(-6, 6))
        chair.place(x + 0.05, -1.35, 0, 180 + rng.uniform(-6, 6) + (38 if k == 4 else 0))
    papers(rng, [(-2.75 + k * 1.1, s * 0.52) for k in range(6) for s in (-1, 1)], 0.806)
    for x in (-1.7, 1.7):
        lamp.place(x, 0, 0.806, 0)
        light((x, 0, 1.10), (1.0, 0.85, 0.55), 14, 0.08)
    phone.place(0.75, 0.05, 0.806, 25)
    for s, c in ((-1, (0.55, 0.09, 0.07)), (1, (0.10, 0.17, 0.45))):  # two plain table flags
        q = Pile()
        q.tube(hazed("brass", (0.45, 0.30, 0.10), 0.25), (0, 0, 0), (0, 0, 0.42), 0.007)
        q.tube(hazed("brass", (0.45, 0.30, 0.10), 0.25), (0, 0, 0), (0, 0, 0.02), 0.05)
        q.box(hazed("table flag %d" % s, c), 0.0, -0.004, 0.24, 0.22 * s, 0.004, 0.40) if s > 0 else q.box(hazed("table flag %d" % s, c), -0.22, -0.004, 0.24, 0.0, 0.004, 0.40)
        q.finish().place(s * 0.12, -0.05, 0.806)
    light((0, -3, 3.8), (1.0, 0.90, 0.75), 220, 0.8)
    return (-2.3, -4.6, 2.15), (0.25, 0.5, 1.12), 27


def map_table():
    """Diplomatic manoeuvres: a map under a lamp, with counters pushed across it."""
    MOOD.update(NIGHT, exposure=1.0, sun_power=0.0, near=30, far=200, haze=(0.03, 0.03, 0.03))
    rng = np.random.default_rng(22)
    wood, leather, chair, phone, lamp = furniture()
    room(wood, daylight=False)
    sea, land, line = hazed("map sea", (0.34, 0.42, 0.42)), hazed("map land", (0.62, 0.53, 0.35)), hazed("map line", (0.10, 0.08, 0.06))
    p = Pile()
    p.box(wood, -2.0, -1.25, 0.74, 2.0, 1.25, 0.84)
    for x in (-1.8, 1.8):
        for y in (-1.05, 1.05):
            p.box(wood, x - 0.07, y - 0.07, 0, x + 0.07, y + 0.07, 0.74)
    p.box(sea, -1.85, -1.1, 0.84, 1.85, 1.1, 0.843)
    n, m = 150, 90

    def is_land(x, y):
        return noise.noise((x * 1.25 + 4.2, y * 1.25, 0.3)) + 0.45 * noise.noise((x * 3.1, y * 3.1, 5)) + 0.2 * noise.noise((x * 8, y * 8, 9)) > 0.02
    dx, dy = 3.7 / n, 2.2 / m
    for i in range(n):  # imaginary coast
        for j in range(m):
            x, y = -1.85 + i * dx, -1.1 + j * dy
            if is_land(x, y):
                p.add(land, [(x, y, 0.8445), (x + dx, y, 0.8445), (x + dx, y + dy, 0.8445), (x, y + dy, 0.8445)], [(0, 1, 2, 3)])
                if not (is_land(x + dx, y) and is_land(x - dx, y) and is_land(x, y + dy) and is_land(x, y - dy)):
                    p.add(line, [(x, y, 0.845), (x + dx, y, 0.845), (x + dx, y + dy, 0.845), (x, y + dy, 0.845)], [(0, 1, 2, 3)])
    for k in range(1, 8):
        p.box(line, -1.85 + k * 0.4625 - 0.0015, -1.1, 0.8455, -1.85 + k * 0.4625 + 0.0015, 1.1, 0.846)
    for k in range(1, 5):
        p.box(line, -1.85, -1.1 + k * 0.44 - 0.0015, 0.8455, 1.85, -1.1 + k * 0.44 + 0.0015, 0.846)
    p.finish().place()
    red, blue = hazed("red counter", (0.55, 0.045, 0.030), 0.35), hazed("blue counter", (0.045, 0.12, 0.45), 0.35)
    for k in range(26):
        x, y = rng.uniform(-1.6, 1.6), rng.uniform(-0.9, 0.95)
        mat = red if x + rng.normal(0, 0.5) > 0.1 else blue
        q = Pile()
        if is_land(x, y):
            q.box(mat, -0.05, -0.035, 0, 0.05, 0.035, 0.025)
            q.tube(mat, (0, 0, 0.02), (0, 0, 0.055), 0.022)
            q.tube(mat, (0, 0, 0.045), (0, -0.07, 0.05), 0.006)
        else:  # little ships
            q.prism(mat, [(-0.022, 0.09), (0.022, 0.09), (0.022, -0.05), (0, -0.11), (-0.022, -0.05)], 0, 0.022, "z")
            q.box(mat, -0.013, -0.02, 0.022, 0.013, 0.05, 0.045)
            q.tube(mat, (0, 0.01, 0.045), (0, 0.01, 0.085), 0.006)
        q.finish().place(x, y, 0.846, rng.uniform(0, 360), 1.35)
    pointer = hazed("pointer", (0.36, 0.22, 0.10))
    rod(pointer, (-0.5, -1.35, 0.90), (0.62, 0.22, 0.855), 0.016)
    phone.place(1.55, -0.95, 0.846, 150, 1.1)
    phone.place(-1.62, 0.92, 0.846, 30, 1.1)
    papers(rng, [(-1.2, -1.0), (-1.55, -0.6), (1.1, -1.02)], 0.848)
    for x, y, turn in ((-2.6, 0.3, 80), (2.6, 0.4, -85), (-0.9, 1.75, 5), (0.8, 1.8, -12), (1.6, -1.8, 160)):
        chair.place(x, y, 0, turn)
    q = Pile()
    q.tube(hazed("lamp shade", (0.05, 0.07, 0.055), 0.3), (0, 0, 2.45), (0, 0, 2.15), 0.10, 0.48, 24)
    q.tube(hazed("cord", (0.02, 0.02, 0.02)), (0, 0, 2.45), (0, 0, 4.2), 0.012)
    q.finish().place()
    add("bulb", ball("bulb", glowing("bulb", (1.0, 0.85, 0.60), 25), 2), (0, 0, 2.20), 0, (0.07, 0.07, 0.07))
    beam((0, 0, 2.12), (0, 0, 0), (1.0, 0.84, 0.58), 300, 118, 0.6)
    light((0, 0.4, 1.6), (1.0, 0.82, 0.60), 16, 0.5)
    return (-1.65, -3.0, 2.35), (0.12, 0.10, 0.86), 30


def column_road(x):
    return 5.5 * math.sin(x / 55)


def countdown():
    """Countdown to war: armour moving up on a winter road at dusk."""
    MOOD.update(DAY, haze=(0.50, 0.52, 0.56), sun=(0.75, 0.35, 0.16), sun_colour=(1.0, 0.76, 0.52), sun_power=3.0, exposure=0.25, near=50, far=520,
                sky=[(0.0, (0.90, 0.76, 0.60)), (0.12, (0.62, 0.62, 0.64)), (0.35, (0.34, 0.40, 0.48)), (1.0, (0.18, 0.24, 0.32))])
    rng = np.random.default_rng(23)
    snow, mud = hazed("snow", (0.66, 0.69, 0.75), 0.8), hazed("mud", (0.13, 0.11, 0.095), 0.5)

    def land(a, b):
        side = max(0, abs(a - column_road(b)) - 4.5)
        return min(side * 0.14, 1.3) + 0.5 * noise.noise((a / 14, b / 14, 0)) * min(1, side / 4) - 0.02
    ground(snow, (260, 330), (0, 290), 0, 360, land)
    v = [(column_road(y) + s * (3.4 + 0.6 * noise.noise((y / 5, s, 0))), y, 0.10 + 0.05 * noise.noise((y / 2, s, 4))) for y in range(-50, 500, 2) for s in (-1, -0.45, 0, 0.45, 1)]
    n = len(v) // 5
    add("road", shape("road", v, [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(n - 1) for i in range(4)], mud))
    old = tank(False, (0.085, 0.092, 0.060))
    for k, y in enumerate((9, 24, 39, 55, 72, 90, 110)):
        old(column_road(y), y, 0.06, -math.degrees(math.atan(5.5 / 55 * math.cos(y / 55))), aim=(0, 6, -4)[k % 3])
    for k, y in enumerate((134, 150, 166, 184, 203, 224)):
        put("cwp_truck_lorry_01", "cwp_vehicle_01", column_road(y), y, 0.1, -math.degrees(math.atan(0.1 * math.cos(y / 55))), LORRY)
    exhaust = hazed("exhaust", (0.36, 0.35, 0.34), 1.0)
    for y in (9, 24, 39):
        smoke((column_road(y) + 1.2, y + 3.4, 1.3), (2.5, 5, 1.6), 8, 0.15, 0.55, exhaust, rng)
    places = []
    while len(places) < 420:
        x, y = rng.uniform(-150, 150), rng.uniform(4, 420)
        if abs(x - column_road(y)) > 13 + 6 * noise.noise((y / 30, 1, 0)):
            places.append((x, y, land(x, y) - 0.4))
    conifers(places, rng, 0.45)
    post = hazed("post", (0.12, 0.10, 0.085))
    for y in range(-4, 400, 28):
        x = column_road(y) + 7.2
        rod(post, (x, y, 0), (x, y, 7.5), 0.22)
        rod(post, (x - 0.9, y, 6.9), (x + 0.9, y, 6.9), 0.13)
        for a in (-0.8, 0.8):
            rod(post, (x + a, y, 7.0), (column_road(y + 28) + 7.2 + a, y + 28, 7.0), 0.035)
    return (-9.5, -5.5, 3.6), (1.5, 26, 2.9), 28


def ruins(rng, places, mat, dark):
    for x, y, wide, deep, floors in places:
        p = Pile()
        for face in range(4):
            long = wide if face % 2 == 0 else deep
            a = math.pi / 2 * face
            c, s = round(math.cos(a)), round(math.sin(a))
            bays = int(long / 3.2)
            step = long / bays
            for k in range(bays):
                tops = floors * 3.4 * min(1, 0.45 + 0.75 * abs(noise.noise((x + k * 0.35, y, face * 2.0))) * 1.8)
                for f in range(floors):
                    z = f * 3.4
                    if z > tops:
                        break
                    h = min(3.4, tops - z + 0.6)
                    u = -long / 2 + k * step
                    d = -(deep if face % 2 == 0 else wide) / 2
                    for u0, u1, z0, z1 in ((u, u + step * 0.27, z, z + h), (u + step * 0.73, u + step, z, z + h * rng.uniform(0.7, 1)), (u, u + step, z, z + min(h, 0.95)), (u, u + step, z + 2.6, z + h)):
                        if z1 > z0:
                            corners = [(p0 * c - q0 * s, p0 * s + q0 * c, w) for w in (z0, z1) for p0, q0 in ((u0, d), (u1, d), (u1, d + 0.45), (u0, d + 0.45))]
                            p.add(mat, corners, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        for f in range(1, floors):
            p.box(dark, -wide / 2 + 0.4, -deep / 2 + 0.4, f * 3.4 - 0.25, wide / 2 * rng.uniform(-0.2, 0.9), deep / 2 - 0.4, f * 3.4)
        p.finish().place(x, y, 0, rng.uniform(-4, 4))
        for _ in range(26):
            q = rng.uniform(0.3, 1.3)
            box(mat, -q, -q * 0.6, -0.3, q, q * 0.6, q * 0.7, rng.uniform(0, 180), (x + rng.uniform(-0.65, 0.65) * wide, y - deep / 2 - abs(rng.normal(0, 2.0)), 0))


def rough_ground(colour, half=(500, 500), centre=(0, 450), power=1.0, flat=0.0):
    def land(a, b):
        return power * (0.35 * noise.noise((a / 7, b / 7, 0)) + 0.9 * noise.noise((a / 28, b / 28, 2)) + 0.12 * noise.noise((a / 1.6, b / 1.6, 5))) - flat
    ground(hazed("earth", colour, 0.95), half, centre, 0, 400, land)
    return land


def fronts():
    MOOD.update(DAY, haze=(0.46, 0.45, 0.44), sun=(-0.65, 0.35, 0.28), sun_colour=(1.0, 0.82, 0.62), sun_power=3.4, exposure=0.35, near=40, far=420, cover=(0.36, 0.60))
    rng = np.random.default_rng(24)
    land = rough_ground((0.17, 0.145, 0.115), power=0.8)
    stone, dark = hazed("ruin", (0.30, 0.27, 0.23)), hazed("ruin floor", (0.10, 0.09, 0.08))
    ruins(rng, ((-31, 62, 22, 14, 5), (-4, 92, 24, 14, 6), (28, 78, 20, 14, 4), (55, 105, 26, 15, 6), (-62, 100, 24, 16, 5), (-28, 140, 26, 16, 7), (18, 150, 26, 16, 6), (84, 150, 26, 16, 7), (-88, 160, 28, 16, 6)), stone, dark)
    new, old = tank(True, (0.105, 0.10, 0.075)), tank(False, (0.085, 0.09, 0.06))
    new(-6.2, 10, land(-6.2, 10) + 0.05, -148, (1.5, 2), 14)
    new(8.5, 27, land(8.5, 27) + 0.05, -160, (-1, -2), -20)
    old(-19, 38, land(-19, 38) + 0.05, -170, (0, 2), 18)
    old(24, 48, land(24, 48) + 0.05, -178, (0, 0), -6)
    from loading_screen import model
    black = hazed("smoke", (0.055, 0.052, 0.050), 1.0, 900)
    smoke((-4, 95, 14), (55, 30, 95), 46, 3.0, 17, black, rng)
    smoke((55, 108, 12), (60, 30, 80), 40, 2.6, 15, black, rng)
    fire = glowing("fire", (1.0, 0.36, 0.06), 10)
    for x, y, z in ((-4, 86, 8), (52, 98, 6)):
        for _ in range(16):
            s = rng.uniform(0.5, 1.7)
            add("fire", ball("fire", fire, 3, 0.5, 2.0, int(rng.integers(4))), (x + rng.normal(0, 2.4), y + rng.normal(0, 0.8), z + rng.uniform(-3, 3)), 0, (s, s, s * 1.5))
        light((x, y - 3, z), (1.0, 0.45, 0.15), 30000, 2)
    dust = hazed("dust", (0.34, 0.30, 0.25), 1.0)
    smoke((-3, 14, 0.4), (3, 8, 1.0), 16, 0.4, 1.3, dust, rng)
    whirlybird(-15, 46, 22, 150)
    whirlybird(19, 80, 30, 165)
    return (-11.5, -6.5, 2.7), (0.6, 30, 6.4), 26


def whirlybird(x, y, z, turn, tilt=8, scale=1.0):
    """Troop helicopter with one main rotor."""
    p = Pile()
    skin, glass, dark = hazed("helicopter", (0.075, 0.085, 0.055), 0.5), hazed("glass", (0.03, 0.04, 0.05), 0.08), hazed("rotor", (0.03, 0.03, 0.03))
    rows = [(-4.4, 0.25, 0.9, 0.7), (-3.6, 0.85, 1.45, 0.25), (-2.2, 1.12, 2.2, 0.0), (1.2, 1.12, 2.2, 0.0), (2.6, 0.7, 2.0, 0.9), (8.2, 0.16, 1.95, 1.55)]
    v, f = [], []
    for a, w, top, low in rows:
        v += [(-w, a, low + (top - low) * 0.2), (-w, a, top - (top - low) * 0.25), (-w * 0.6, a, top), (w * 0.6, a, top), (w, a, top - (top - low) * 0.25), (w, a, low + (top - low) * 0.2), (w * 0.6, a, low), (-w * 0.6, a, low)]
    for j in range(5):
        f += [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for i in range(8)]
    p.add(skin, v, f + [tuple(range(8))])
    p.dome(glass, 0, -3.0, 1.05, 0.98, 1.25, 1.0, 14, 5)
    for s in (-1, 1):
        p.box(dark, s * 1.13 - 0.02, -1.6, 0.5, s * 1.13 + 0.02, 0.4, 1.8)
        p.tube(dark, (s * 1.2, -3.2, -0.5), (s * 1.2, 1.4, -0.5), 0.05)
        for a in (-2, 0.6):
            p.tube(dark, (s * 0.7, a, 0.05), (s * 1.2, a, -0.5), 0.04)
    p.box(skin, -0.5, -1.4, 2.2, 0.5, 1.4, 2.75)
    p.prism(skin, [(7.3, 1.7), (8.5, 1.7), (9.3, 3.5), (8.6, 3.5)], -0.06, 0.06)
    p.tube(dark, (0, 0, 2.7), (0, 0, 3.2), 0.09)
    for a in (0.35, 0.35 + math.pi):
        c, s = math.cos(a), math.sin(a)
        p.add(dark, [(-s * 0.22, c * 0.22, 3.2), (s * 0.22, -c * 0.22, 3.2), (c * 7.3 + s * 0.22, s * 7.3 - c * 0.22, 3.05), (c * 7.3 - s * 0.22, s * 7.3 + c * 0.22, 3.05)], [(0, 1, 2, 3)])
    p.finish().place(x, y, z, turn, scale, (tilt, 0))


def army():
    """Wide strip: armour crossing a plain."""
    MOOD.update(WARM, sun=(-0.7, -0.25, 0.30), near=70, far=700, exposure=0.1)
    rng = np.random.default_rng(25)
    land = rough_ground((0.36, 0.26, 0.15), power=0.6)
    new, old = tank(True, (0.20, 0.16, 0.095)), tank(False, (0.17, 0.14, 0.085))
    dust = hazed("dust", (0.60, 0.47, 0.32), 1.0)
    for i, (x, y, turn, kind) in enumerate(((-11.5, 17, 52, new), (3.5, 21, 58, old), (17, 28, 50, new), (-25, 36, 55, old), (-6, 44, 57, new), (31, 45, 52, old), (12, 60, 55, old), (-38, 66, 54, new))):
        kind(x, y, land(x, y) + 0.02, turn, (0, 0), (-8, 5, 12)[i % 3])
        a = math.radians(turn)
        smoke((x - math.sin(a) * 3.8, y + math.cos(a) * 3.8, 0.4), (-math.sin(a) * 11, math.cos(a) * 11, 1.5), 16, 0.5, 2.0, dust, rng)
    whirlybird(-20, 60, 13, 60)
    whirlybird(20, 85, 17, 58)
    hills(hazed("mountain", (0.30, 0.22, 0.15)), 900, 190, 2400, 400, 2.0)
    return (0, -13, 4.0), (0, 30, 4.4), 27


def defeat_at_sea():
    MOOD.update(DAY, haze=(0.17, 0.20, 0.21), sun=(-0.4, 0.75, 0.25), sun_colour=(1.0, 0.86, 0.62), sun_power=1.7, exposure=0.65, near=160, far=1100, cover=(0.34, 0.56),
                sky=[(0.0, (0.44, 0.42, 0.34)), (0.12, (0.24, 0.28, 0.27)), (0.35, (0.12, 0.16, 0.17)), (1.0, (0.05, 0.08, 0.09))],
                clouds=[(0.40, (0.48, 0.46, 0.38)), (0.56, (0.16, 0.19, 0.20)), (0.72, (0.06, 0.08, 0.09))])
    swell(rng := np.random.default_rng(26), 1.15)
    fighting_ship("carrier_fleet", 10, 150, -7.5, 48, (-7, 15))
    fighting_ship("destroyer_gun", -118, 300, 0.4, 60, (1, 2))
    black = hazed("smoke", (0.045, 0.043, 0.042), 1.0, 2200)
    smoke((-4, 160, 24), (90, 60, 135), 60, 6, 27, black, rng)
    smoke((38, 122, 18), (90, 50, 95), 44, 4, 21, black, rng)
    fire = glowing("fire", (1.0, 0.34, 0.05), 14)
    for x, y, z in ((-3, 158, 17), (36, 124, 13), (17, 141, 15)):
        for _ in range(20):
            s = rng.uniform(1.0, 3.2)
            add("fire", ball("fire", fire, 3, 0.5, 2.0, int(rng.integers(4))), (x + rng.normal(0, 4), y + rng.normal(0, 4), z + rng.uniform(-1, 6)), 0, (s, s, s * 1.5))
        light((x, y - 8, z + 8), (1.0, 0.42, 0.12), 5.0e5, 5)
    foam = hazed("foam", (0.55, 0.60, 0.62), 0.9)
    drops = [ball("drop", foam, 2, 0.5, 2.0, s) for s in range(3)]
    a = math.radians(48)
    for k in range(320):  # broken water along the low side
        t, s = rng.uniform(-130, 130), rng.uniform(0.3, 1.5)
        off = -19 + rng.normal(0, 3)
        add("drop", drops[k % 3], (10 + t * math.sin(a) + off * math.cos(a), 150 - t * math.cos(a) + off * math.sin(a), 1.3), rng.uniform(0, 360), (s * 1.5, s * 1.5, s * 0.5))
    return (-62, -40, 13), (2, 140, 20), 29


def victory():
    MOOD.update(DAY, haze=(0.74, 0.68, 0.58), sun=(-0.6, -0.55, 0.45), sun_colour=(1.0, 0.84, 0.60), sun_power=4.8, exposure=0.25, near=50, far=600)
    rng = np.random.default_rng(27)
    ground(hazed("ground", (0.26, 0.24, 0.21)))
    street(hazed("avenue", (0.20, 0.19, 0.185), 0.6), hazed("paving", (0.42, 0.39, 0.34)), 11, 6)
    walls = ((0.50, 0.44, 0.34), (0.56, 0.50, 0.40), (0.45, 0.36, 0.28), (0.52, 0.48, 0.42))
    for s, x, turn in ((-1, -17.5, 90), (1, 17.5, -90)):
        for k in range(-2, 7):
            w = 20.0
            h = house(walls[(k + 2 * (s > 0)) % 4], w, 3 + k % 2, (0.62, 0.57, 0.48), "arches", 6, balcony=(0,), roof="mansard", tiles=(0.13, 0.15, 0.17), seed=k + 13 * s)
            h[0].place(x, (k * 20 + 2) if turn == 90 else (k * 20 + 2 + w), 0, turn)
    arch = Pile()  # triumphal gate
    stone = hazed("gate", (0.60, 0.54, 0.43))
    arches(arch, stone, -14, 14, 0, 17, 3, 2.6, 8)
    arch.box(stone, -14.6, -0.6, 17, 14.6, 8.6, 18)
    arch.box(stone, -13.4, 0.2, 18, 13.4, 7.8, 22.5)
    arch.box(stone, -14.2, -0.3, 22.5, 14.2, 8.3, 23.3)
    arch.finish().place(0, 118)
    old = tank(False, (0.10, 0.11, 0.065))
    for r, y in enumerate((12, 27, 42, 57, 73, 90)):
        for x in (-4.4, 4.4):
            old(x, y + (1.5 if x > 0 else 0), 0.14, 0, aim=0)
    red, blue, gold = (0.60, 0.055, 0.040), (0.07, 0.16, 0.42), (0.68, 0.50, 0.10)
    for s in (-1, 1):  # plain banners on the lamp posts and houses
        flags([(s * 13.0, y, 0) for y in range(6, 110, 12)], (red, gold, blue, gold) if s < 0 else (gold, red, gold, blue), 9.5, (3.2, 2.0))
    scraps = [hazed("paper %d" % i, c) for i, c in enumerate((red, blue, gold, (0.75, 0.73, 0.68)))]
    for k in range(900):  # confetti
        q = (rng.uniform(-13, 13), rng.uniform(-4, 80), rng.uniform(0.3, 15))
        box(scraps[k % 4], -0.055, -0.04, 0, 0.055, 0.04, 0.004, rng.uniform(0, 180), q)
    return (-1.2, -10, 4.4), (0.4, 30, 6.4), 26


# Unit illustrations, square

def tank_portrait(modern, colour, earth):
    rng = np.random.default_rng(31 + modern)
    land = rough_ground(earth, (300, 300), (0, 270), 0.45, 0.05)
    tank(modern, colour, 4.0)(0, 6, land(0, 6) + 0.02, 74, (1.0, 1.5), -16)
    dust = hazed("dust", tuple(min(1, c * 1.9) for c in earth), 1.0)
    a = math.radians(74)
    smoke((-math.sin(a) * 4, 6 + math.cos(a) * 4, 0.3), (-9, 3, 1.0), 22, 0.3, 1.1, dust, rng)
    for _ in range(140):  # clods
        x, y, q = rng.uniform(-9, 9), rng.uniform(-4, 22), rng.uniform(0.03, 0.14)
        box(bpy.data.materials["earth"], -q, -q, -q, q, q, q * 0.8, rng.uniform(0, 90), (x, y, land(x, y)))
    return rng


def main_battle_tank():
    MOOD.update(DAY, sun=(0.25, -0.75, 0.50), sun_power=4.6, exposure=0.35, near=60, far=700)
    rng = tank_portrait(False, (0.095, 0.115, 0.055), (0.20, 0.155, 0.095))
    conifers([(rng.uniform(-90, 90), rng.uniform(70, 170), 0) for _ in range(260)], rng)
    return (6.4, -6.0, 2.0), (0.35, 5.7, 1.75), 50


def modern_battle_tank():
    MOOD.update(WARM, sun=(0.25, -0.75, 0.45), near=60, far=800, sky=DAY["sky"], clouds=DAY["clouds"], haze=(0.70, 0.62, 0.52))
    tank_portrait(True, (0.36, 0.28, 0.17), (0.42, 0.31, 0.185))
    hills(hazed("mountain", (0.34, 0.26, 0.19)), 700, 150, 1800, 320, 6.0)
    return (7.0, -6.6, 2.0), (0.35, 5.7, 1.75), 48


def stealth_aircraft():
    MOOD.update(DAY, haze=(0.62, 0.74, 0.86), sun=(-0.50, -0.45, 0.60), sun_power=4.6, exposure=0.20, near=400, far=7000, cover=(0.62, 0.80))
    rng = np.random.default_rng(33)
    ground(hazed("sea", (0.030, 0.085, 0.15), 0.4), (20000, 20000), (0, 9000), -1500)
    stealth_jet().place(0, 24, 0, 38, 1.0, (4, -24))
    puffs = [ball("puff", hazed("cloud", (0.86, 0.87, 0.90), 1.0), 4, 0.6, 1.7, s) for s in range(6)]
    for _ in range(70):
        x, y = rng.uniform(-2600, 2600), rng.uniform(900, 7500)
        for _ in range(9):
            s = rng.uniform(60, 190)
            add("puff", puffs[int(rng.integers(6))], (x + rng.normal(0, 190), y + rng.normal(0, 150), -900 + rng.uniform(0, 90)), rng.uniform(0, 360), (s * 1.3, s * 1.3, s * 0.6))
    return (9, 0, 7.5), (0.2, 24, 1.2), 50


SCENES = dict(urban_african=urban_african, urban_arabic=urban_arabic, urban_asian=urban_asian, urban_european=urban_european, urban_latin_american=urban_latin_american,
              docks=docks, ocean=ocean, conference=conference, map_table=map_table, countdown=countdown, fronts=fronts, army=army,
              defeat_at_sea=defeat_at_sea, victory=victory, main_battle_tank=main_battle_tank, modern_battle_tank=modern_battle_tank, stealth_aircraft=stealth_aircraft)
