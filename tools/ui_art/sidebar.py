#!/usr/bin/env python3
"""Models and renders the sidebar pictures (raw renders; build.py turns them into textures).

    PYTHONPATH=<folder with bpy> python3 -B sidebar.py --raw <folder> [--res 448] [--samples 96] [names]
"""
import argparse
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bl  # noqa: E402
from bl import (TAU, area, bevel, box, bronze, camera, circle, empty, enamel, glow, gold, lathe,  # noqa: E402
                mesh_from, obj, painted, plate, rad, ring, sphere, steel, subdivide, tube, world)
from mathutils import Matrix, Vector  # noqa: E402


def base(ortho=2.5, key=430, fill=50, **w):
    bl.reset()
    world(**w)
    bl.studio(key, fill)
    camera(ortho)


# ---------------------------------------------------------------- orgs: wire globe, olive branches

def leaf(length, width, mat, parent, loc, direction, lift=0.0, twist=0.0):
    """A folded olive leaf lying in the picture plane, tip pointing along `direction` (degrees)."""
    n = 9
    verts, faces = [], []
    for i in range(n):
        t = i / (n - 1)
        w = width * math.sin(math.pi * min(1, t * 0.98 + 0.02) ** 0.80) ** 0.9 if 0 < t < 1 else 0.004
        y = -0.05 * math.sin(math.pi * t) * length / 0.3 - lift * t
        verts += [(t * length, y + 0.02, -w), (t * length, y - 0.030, 0), (t * length, y + 0.02, w)]
    for i in range(n - 1):
        a = i * 3
        faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    o = obj('leaf', mesh_from(verts, faces), mat, parent, auto=None)
    bl.solidify(o, 0.022)
    subdivide(o, 1)
    o.matrix_local = (Matrix.Translation(loc) @ Matrix.Rotation(rad(-direction), 4, 'Y')
                      @ Matrix.Rotation(rad(twist), 4, 'X'))
    return o


def orgs():
    base(2.6, key=520, fill=120)
    wire = painted('wire', (1.0, 0.60, 0.16), 0.82, 0.36, brush=0.08, crease=0.35, edge=0.0)
    air = bl.Nodes('air')
    p = air.new('BsdfPrincipled')
    air.set(p, Base_Color=(0.10, 0.155, 0.165), Roughness=0.35, Alpha=0.66, Coat_Weight=0.3)
    glass = air.out(p.outputs[0])
    mid = Vector((0, 0, 0.10))
    r = 0.80
    g = empty('globe', loc=mid, rot=(24, 20, 0))
    for i in range(2):
        ring(r, 0.052, wire, rot=(90, 0, i * 90 + 38), parent=g)
    ring(r * 1.005, 0.058, wire, parent=g)
    for lat in (42, -42):
        ring(r * math.cos(rad(lat)), 0.046, wire, loc=(0, 0, r * math.sin(rad(lat))), parent=g)
    sphere(0.085, wire, (0, 0, r), g)
    sphere(r * 0.95, glass, mid)
    ring(r, 0.058, wire, loc=mid + Vector((0, 0.03, 0)), rot=(90, 0, 0))
    k = {'metallic': 0.25, 'roughness': 0.45, 'brush': 0.2, 'edge': 0.0, 'crease': 0.75, 'dist': 0.2}
    green = painted('leaf', (0.60, 0.60, 0.19), **k)        # warm olive: the game's round buttons are green
    green2 = painted('leaf2', (0.42, 0.45, 0.14), **k)
    stem = bronze('stem', (0.60, 0.38, 0.15))
    for side in (-1, 1):
        pts, rr = [], []
        for i in range(25):
            t = i / 24
            a = rad(-97 + 104 * t)
            q = 1.02 + 0.03 * math.sin(t * math.pi)
            pts.append((side * q * math.cos(a), -0.10, 0.07 + q * math.sin(a)))
            rr.append(1.0 - 0.5 * t)
        tube(pts, 0.050, stem, radii=rr)
        n = 4
        for k in range(n):
            t = 0.16 + 0.74 * k / (n - 1)
            i = int(t * 24)
            q = Vector(pts[i])
            d = Vector(pts[min(24, i + 1)]) - Vector(pts[i - 1])
            along = math.degrees(math.atan2(d.z, d.x))
            size = 0.56 - 0.035 * k
            leaf(size, 0.135, green, None, q + Vector((0, -0.05, 0)), along - side * 40, 0.02, 12)
            leaf(size * 0.80, 0.115, green2, None, q + Vector((0, -0.12, 0)), along + side * 24, 0.10, -10)
        leaf(0.52, 0.125, green, None, Vector(pts[-1]) + Vector((0, -0.05, 0)), 90 + side * 2, 0.02)
    knot = gold('knot', (0.95, 0.58, 0.2), 0.35)
    box((0.30, 0.18, 0.16), knot, (0, -0.16, -0.95), bevelled=0.05)


# ---------------------------------------------------------------- space: the first satellite

def space():
    base(4.0, key=640, fill=110, horizon=(0.30, 0.34, 0.40), floor=(0.105, 0.066, 0.042), soft=0.12)
    shell = steel('shell', (0.74, 0.78, 0.83), 0.17, brush=0.07, crease=0.5, dist=0.1, edge=0.0)
    dark = steel('seam', (0.34, 0.36, 0.39), 0.35)
    rod = painted('rod', (0.86, 0.88, 0.91), 0.75, 0.45, brush=0.04, crease=0.2, edge=0.0)
    brass = gold('brass', (1.0, 0.62, 0.20))
    g = empty('sat', loc=(0.52, 0, 0.46))
    # local axis: +X is the nose, pointing up right and a little to the viewer
    g.rotation_mode = 'QUATERNION'
    nose = Vector((0.74, -0.34, 0.60)).normalized()
    g.rotation_quaternion = nose.to_track_quat('X', 'Z')
    r = 0.70
    sphere(r, shell, (0, 0, 0), g, 96, 48)
    # seam with bolts
    ring(r * 1.0, 0.042, dark, rot=(0, 90, 0), parent=g)
    for i in range(16):
        a = TAU * i / 16
        sphere(0.034, brass, (0.065, r * 1.01 * math.cos(a), r * 1.01 * math.sin(a)), g, 12, 8)
    # four antennas in pairs, fixed to the front half, swept back
    for a, length in ((38, 2.30), (142, 2.30), (222, 2.05), (318, 2.05)):
        out = Vector((0, math.cos(rad(a)), math.sin(rad(a))))
        base_dir = (Vector((0.30, 0, 0)) + out).normalized()
        foot = base_dir * r
        d = (Vector((-1, 0, 0)) * math.cos(rad(20)) + out * math.sin(rad(20))).normalized()
        p1 = foot + base_dir * 0.08
        tube([foot - base_dir * 0.05, p1], 0.095, dark, g)
        sphere(0.105, brass, p1, g, 24, 12)
        pts = [p1 + d * (length * i / 10) for i in range(11)]
        tube(pts, 0.076, rod, g, radii=[1.15 - 0.40 * i / 10 for i in range(11)])
        sphere(0.070, rod, pts[-1], g, 16, 8)
    # small warm light from the lower right: the glint
    area((2.0, -2.6, -0.9), (0.52, 0, 0.46), size=0.6, power=60, colour=(1.0, 0.50, 0.16))


# ---------------------------------------------------------------- nuclear: enamel sign

def scratched(colour, under=(0.36, 0.35, 0.33), amount=0.5, seed=0.0):
    def make(n):
        c = n.new('RGB')
        c.outputs[0].default_value = (*colour, 1)
        co = n.new('TexCoord').outputs['Object']
        mp = n.new('Mapping')
        mp.inputs['Rotation'].default_value = (0, rad(38), 0)
        mp.inputs['Scale'].default_value = (1.1, 1, 26)
        mp.inputs['Location'].default_value = (seed, 0, seed * 0.7)
        n.link(co, mp.inputs[0])
        t = n.new('TexNoise')
        n.set(t, Vector=mp.outputs[0], Scale=1.6, Detail=2.0, Roughness=0.4)
        s = n.ramp(t.outputs[0], [(0.695, 0.0), (0.72, 1.0)])
        chips = n.ramp(n.noise(5.2, 6, None, 0.7), [(0.66, 0.0), (0.69, 1.0)])
        f = n.math('MULTIPLY', n.math('MAXIMUM', s, chips), amount, clamp=True)
        return n.mix(f, c.outputs[0], under)
    return make


def trefoil(outer=0.80, inner=0.245, hub=0.165):
    shapes = [circle(hub, 40)]  # hub first, then the three blades
    for k in range(3):
        mid = 90 + 180 + 120 * k   # one blade points straight down, as on real signs
        a, b = mid - 30, mid + 30
        shapes.append(circle(outer, 24, a, b) + circle(inner, 12, b, a))
    return shapes


def nuclear():
    base(2.45, key=470, fill=95)
    g = empty('sign', rot=(-7, 11, 16))
    yellow = enamel('yellow', (0.86, 0.47, 0.012), 0.24, brush=0.14, crease=0.55, dist=0.14, edge=0.0,
                    coat=0.35, colour_socket=scratched((0.86, 0.47, 0.012), (0.30, 0.17, 0.05), 0.85))
    black = painted('black', (0.012, 0.012, 0.014), 0.0, 0.42, brush=0.05, crease=0.0, edge=0.0, spec=0.35,
                    colour_socket=scratched((0.012, 0.012, 0.014), (0.36, 0.30, 0.20), 0.45, 3.1))
    rim = steel('rim', (0.52, 0.55, 0.58), 0.26, brush=0.10, dist=0.1)
    # slightly domed plate, turned to face the viewer
    prof = [(0.0001, 0.115), (0.3, 0.108), (0.6, 0.088), (0.8, 0.066), (0.93, 0.045), (0.94, -0.06),
            (0.0001, -0.06)]
    lathe(prof, yellow, rot=(90, 0, 0), parent=g)
    lathe([(0.90, 0.035), (0.905, 0.075), (0.94, 0.108), (0.99, 0.115), (1.035, 0.085), (1.05, 0.02),
           (1.045, -0.07), (0.90, -0.07)], rim, rot=(90, 0, 0), parent=g)
    for i, s in enumerate(trefoil()):
        o = plate(s, 0.05, black, (0, -0.085 if i else -0.105, 0), parent=g, bevelled=0.012, seg=2)
        o.name = 'blade%d' % i
    for a in (45, 135, 225, 315):
        x, z = 0.845 * math.cos(rad(a)), 0.845 * math.sin(rad(a))
        sphere(0.036, rim, (x, -0.06, z), g, 20, 10, (1, 0.7, 1))


# ---------------------------------------------------------------- coldwar: one globe, two halves

def lonlat(lon, lat, r=1.0):
    """Longitude 0 looks at the viewer, east is right."""
    a, b = rad(lon), rad(lat)
    return Vector((r * math.cos(b) * math.sin(a), -r * math.cos(b) * math.cos(a), r * math.sin(b)))


# very rough outlines of the continents (longitude, latitude), drawn by hand
LAND = {
    'north_america': [(-165, 62), (-150, 70), (-125, 70), (-95, 72), (-80, 70), (-65, 60), (-56, 52), (-66, 44),
                      (-76, 35), (-81, 26), (-90, 30), (-97, 25), (-92, 16), (-83, 9), (-95, 15), (-106, 22),
                      (-117, 32), (-124, 42), (-130, 54), (-150, 59)],
    'south_america': [(-79, 8), (-62, 10), (-50, 0), (-35, -7), (-40, -22), (-55, -34), (-66, -45), (-70, -54),
                      (-75, -46), (-71, -20), (-81, -5)],
    'greenland': [(-55, 82), (-22, 80), (-22, 70), (-43, 60), (-53, 68)],
    'africa': [(-16, 15), (-8, 34), (10, 37), (32, 31), (43, 11), (51, 11), (40, -5), (36, -22), (20, -34),
               (12, -17), (9, 3), (-8, 5)],
    'eurasia': [(-9, 37), (-9, 44), (-1, 48), (6, 53), (10, 58), (6, 62), (20, 70), (45, 67), (70, 73), (105, 77),
                (140, 73), (178, 68), (160, 58), (140, 53), (128, 40), (121, 30), (108, 20), (105, 9), (97, 17),
                (88, 22), (78, 8), (71, 21), (58, 25), (52, 16), (43, 13), (36, 29), (36, 36), (26, 38), (16, 40),
                (8, 44), (0, 38)],
    'australia': [(114, -22), (131, -12), (143, -12), (153, -27), (146, -38), (130, -32), (116, -34)],
}


def inside(poly, x, y):
    hit = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[i - 1]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def crack(z):
    """Sideways position of the crack at height z (-1..1): a coarse zigzag."""
    pts = [(-1.1, 0.10), (-0.70, -0.10), (-0.42, 0.17), (-0.10, -0.15), (0.16, 0.15), (0.46, -0.13),
           (0.74, 0.13), (1.1, -0.04)]
    for (z0, x0), (z1, x1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return pts[-1][1]


def land_mask(w=1440, h=720):
    """Equirectangular picture of the land outlines above: red = land, green = coast line."""
    import numpy as np
    lat = 90 - (np.arange(h) + 0.5) * 180 / h
    lon = -180 + (np.arange(w) + 0.5) * 360 / w
    lon, lat = np.meshgrid(lon, lat)
    land = np.zeros((h, w), bool)
    for poly in LAND.values():
        hit = np.zeros((h, w), bool)
        for i in range(len(poly)):
            (x0, y0), (x1, y1) = poly[i], poly[i - 1]
            if y0 == y1:
                continue
            hit ^= ((y0 > lat) != (y1 > lat)) & (lon < (x1 - x0) * (lat - y0) / (y1 - y0) + x0)
        land |= hit
    land = land.astype(np.float32)

    def soft(a, r):
        k = np.hanning(2 * r + 3)[1:-1]
        k /= k.sum()
        a = np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, 'wrap'), k, 'valid'), 1, a)
        return np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, 'edge'), k, 'valid'), 0, a)
    smooth = np.clip((soft(land, 14) - 0.5) * 6 + 0.5, 0, 1)
    coast = np.clip(1 - np.abs(soft(smooth, 5) - 0.5) * 2.6, 0, 1)
    img = bl.bpy.data.images.new('land', w, h, float_buffer=True, is_data=True)
    px = np.ones((h, w, 4), np.float32)
    px[..., 0], px[..., 1] = smooth[::-1], coast[::-1]
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def globe_enamel(name, sea, land, coast, img, view):
    def colour(n):
        co = n.new('SeparateXYZ')
        n.link(n.new('TexCoord').outputs['Object'], co.inputs[0])
        x, y, z = co.outputs
        lon = n.math('ARCTAN2', x, n.math('MULTIPLY', y, -1.0))
        lat = n.math('ARCSINE', z, None)
        u = n.math('ADD', n.math('DIVIDE', lon, TAU), 0.5 + view / 360.0)
        v = n.math('ADD', n.math('DIVIDE', lat, math.pi), 0.5)
        c = n.new('CombineXYZ')
        n.link(u, c.inputs[0])
        n.link(v, c.inputs[1])
        t = n.new('TexImage', image=img)
        n.link(c.outputs[0], t.inputs[0])
        s = n.new('SeparateColor')
        n.link(t.outputs[0], s.inputs[0])
        return n.mix(n.math('MULTIPLY', s.outputs[1], 0.8), n.mix(s.outputs[0], sea, land), coast)
    return enamel(name, sea, 0.24, brush=0.16, brush_scale=3.2, crease=0.55, edge=0.0, coat=0.45, dist=0.12,
                  colour_socket=colour)


def coldwar():
    base(2.5, key=470, fill=110)
    view = -24.0          # longitude in the middle of the picture
    img = land_mask()
    blue = globe_enamel('blue', (0.014, 0.080, 0.33), (0.13, 0.40, 0.78), (0.006, 0.025, 0.12), img, view)
    red = globe_enamel('red', (0.36, 0.010, 0.010), (0.86, 0.16, 0.06), (0.12, 0.004, 0.004), img, view)
    wire = gold('wire', (0.95, 0.66, 0.26), 0.3, edge=0.0)
    hot = glow('hot', (1.0, 0.78, 0.38), 7.0)
    for side, mat in ((-1, blue), (1, red)):
        g = empty('half', loc=(side * 0.055, 0, 0), rot=(0, side * 3.5, 0))
        n = 220
        verts, faces = [], []
        for j in range(n + 1):
            z = -0.9995 + 1.999 * j / n
            w = math.sqrt(1 - z * z)
            c = max(-w * 0.999, min(w * 0.999, crack(z)))
            for i in range(61):
                x = c + (side * w - c) * math.sin(i / 60 * math.pi / 2)
                verts.append((x, -math.sqrt(max(0, w * w - x * x)), z))
        for j in range(n):
            for i in range(60):
                k = j * 61 + i
                faces.append((k, k + 1, k + 62, k + 61))
        me = bl.bpy.data.meshes.new('half')
        me.from_pydata(verts, [], faces)
        me.update()
        bm = bl.bmesh.new()
        bm.from_mesh(me)
        bl.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        for f in bm.faces:
            if f.normal.dot(f.calc_center_median()) < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()
        o = obj('half%d' % side, me, mat, g, auto=None)
        bl.solidify(o, 0.10, -1.0)
        for lat in (-42, 0, 42):
            z, w = math.sin(rad(lat)), math.cos(rad(lat))
            a0 = math.degrees(math.asin(max(-1, min(1, crack(z) / w))))
            pts = []
            for i in range(33):
                a = rad(a0 + (side * 90 - a0) * i / 32)
                pts.append((w * math.sin(a) * 1.004, -w * math.cos(a) * 1.004, z * 1.004))
            tube(pts, 0.024, wire, g)
        for lon in (side * 38,):
            tube([lonlat(lon, -80 + 160 * i / 32, 1.004) for i in range(33)], 0.024, wire, g)
        # rim of the globe
        tube([(side * math.cos(rad(a)), 0.0, math.sin(rad(a))) for a in range(-84, 85, 4)], 0.026, wire, g)
    # light inside, seen through the crack
    pts = []
    for i in range(-37, 38):
        z = i / 40
        x = crack(z)
        pts.append((x, -math.sqrt(max(0.0025, 0.90 ** 2 - x * x - z * z)), z))
    tube(pts, 0.085, hot, radii=[0.55 + 0.45 * math.cos(p[2] * 1.5) for p in pts])


# ---------------------------------------------------------------- arms: jet fighter over a crate

def jet(parent, body, dark, glass, accent):
    """Small swept-wing fighter, nose along +X, wings along Y, up is Z."""
    # fuselage: rings of ellipses
    sec = [(-1.00, 0.115, 0.115, 0.0), (-0.86, 0.15, 0.15, 0.0), (-0.5, 0.185, 0.19, 0.0), (0.0, 0.20, 0.205, 0.0),
           (0.45, 0.185, 0.195, 0.0), (0.78, 0.155, 0.16, -0.005), (0.98, 0.125, 0.125, -0.01),
           (1.02, 0.105, 0.105, -0.01), (1.00, 0.085, 0.085, -0.01), (0.80, 0.07, 0.07, -0.01)]
    n = 40
    verts, faces = [], []
    for x, ry, rz, dz in sec:
        for i in range(n):
            a = TAU * i / n
            verts.append((x, ry * math.cos(a), dz + rz * math.sin(a)))
    for j in range(len(sec) - 1):
        for i in range(n):
            k = (i + 1) % n
            faces.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    faces.append(tuple(range(n)))
    faces.append(tuple(range((len(sec) - 1) * n, len(sec) * n)))
    obj('fuselage', mesh_from(verts, faces), body, parent, auto=45)
    sphere(0.075, dark, (0.80, 0, -0.01), parent, 20, 10)
    lathe([(0.10, 0), (0.085, -0.12), (0.0001, -0.12)], dark, (-0.99, 0, 0), (0, -90, 0), parent)

    def wing(points, thick, mat, tip=0.35):
        """points: (x, y, z) root front, tip front, tip back, root back."""
        top, bottom = [], []
        for i, p in enumerate(points):
            t = thick * (tip if i in (1, 2) else 1.0)
            top.append(Vector(p) + Vector((0, 0, t)))
            bottom.append(Vector(p) - Vector((0, 0, t)))
        v = top + bottom
        m = len(points)
        f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
        f += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
        o = obj('wing', mesh_from(v, f), mat, parent)
        bevel(o, thick * 0.6, 2)
        return o

    for s in (-1, 1):
        wing([(0.42, s * 0.10, -0.04), (-0.42, s * 1.02, -0.02), (-0.72, s * 1.02, -0.02), (-0.30, s * 0.10, -0.04)],
             0.036, body)
        wing([(-0.72, s * 0.03, 0.36), (-1.10, s * 0.46, 0.37), (-1.27, s * 0.46, 0.37), (-1.08, s * 0.03, 0.36)],
             0.022, body)
        # wing tip bands
        wing([(-0.325, s * 0.915, -0.02), (-0.42, s * 1.022, -0.02), (-0.72, s * 1.022, -0.02),
              (-0.675, s * 0.915, -0.02)], 0.030, accent, 0.7)
    # fin: a wing standing up
    v = [(-0.52, 0.030, 0.12), (-1.02, 0.018, 0.66), (-1.27, 0.018, 0.66), (-0.98, 0.030, 0.12)]
    vv = v + [(x, -y, z) for x, y, z in v]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    bevel(obj('fin', mesh_from(vv, f), accent, parent), 0.012, 2)
    sphere(1.0, glass, (0.36, 0, 0.165), parent, 40, 20, (0.27, 0.105, 0.125))
    tube([(0.36 - 0.27, 0, 0.17), (0.36, 0, 0.297), (0.36 + 0.26, 0, 0.17)], 0.012, body, parent, smooth=True)


def arms():
    base(3.2, key=520, fill=110)
    body = painted('body', (0.33, 0.37, 0.41), 0.75, 0.42, brush=0.14, dist=0.16, edge=0.35,
                   edge_colour=(0.85, 0.90, 0.94), crease=0.7)
    dark = steel('dark', (0.06, 0.06, 0.07), 0.45, edge=0.2)
    glass = painted('canopy', (0.05, 0.20, 0.30), 0.3, 0.08, coat=1.0, edge=0.0, crease=0.2)
    accent = enamel('accent', (0.62, 0.045, 0.030), 0.3, edge=0.4, edge_colour=(1.0, 0.55, 0.40))
    wood = painted('wood', (0.31, 0.225, 0.095), 0.0, 0.6, brush=0.24, stretch=(1.0, 1.0, 9.0), brush_scale=3.0,
                   edge=0.7, edge_colour=(0.72, 0.60, 0.36), crease=0.85, dist=0.14)
    plank = painted('plank', (0.47, 0.36, 0.165), 0.0, 0.55, brush=0.22, brush_scale=5.0, edge=0.8,
                    edge_colour=(0.88, 0.76, 0.48), crease=0.8, dist=0.14)
    iron = bronze('iron', (0.55, 0.34, 0.16), 0.4)
    # crate
    c = empty('crate', loc=(-0.02, 0, -0.62), rot=(20, 0, 32))
    L, D, H = 1.42, 1.05, 0.78
    box((L, D, H), wood, parent=c, bevelled=0.01)
    t = 0.10
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.17, 0.17, H + 0.06), plank, (sx * (L / 2 - 0.045), sy * (D / 2 - 0.045), 0), parent=c, bevelled=0.02)
    for sz in (-1, 1):
        for sy in (-1, 1):
            box((L + 0.02, t, 0.15), plank, (0, sy * (D / 2 + 0.0), sz * (H / 2 - 0.045)), parent=c, bevelled=0.02)
        for sx in (-1, 1):
            box((t, D + 0.02, 0.15), plank, (sx * (L / 2 + 0.0), 0, sz * (H / 2 - 0.045)), parent=c, bevelled=0.02)
    for i in range(4):
        box((L - 0.02, D / 4 - 0.03, 0.05), plank, (0, -D / 2 + D / 8 + i * D / 4, H / 2 + 0.03), parent=c, bevelled=0.012)
    for sx in (-1, 1):
        box((0.10, D + 0.06, 0.04), iron, (sx * L * 0.30, 0, H / 2 + 0.065), parent=c, bevelled=0.01)
        box((0.10, 0.04, H + 0.04), iron, (sx * L * 0.30, -D / 2 - 0.055, 0), parent=c, bevelled=0.01)
    # jet above it, climbing to the upper right, seen from the side and above
    g = empty('jet', loc=(0.06, -0.9, 0.44), scale=1.14)
    m = Matrix.Rotation(rad(-24), 4, 'Y') @ Matrix.Rotation(rad(52), 4, 'X') @ Matrix.Rotation(rad(0), 4, 'Z')
    g.rotation_euler = m.to_euler()
    jet(g, body, dark, glass, accent)


# ---------------------------------------------------------------- intel: hat, glasses, collar

def grid(fn, nu, nv, closed_u=False):
    verts = [fn(i / (nu if closed_u else nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)]
    faces = []
    for j in range(nv - 1):
        for i in range(nu if closed_u else nu - 1):
            k = (i + 1) % nu
            faces.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    return mesh_from(verts, faces)


def intel_hat():
    base(2.7, key=560, fill=130)
    felt = painted('felt', (0.165, 0.135, 0.120), 0.0, 0.75, brush=0.24, brush_scale=5, edge=0.0,
                   crease=0.75, dist=0.25, spec=0.25)
    band = painted('band', (0.36, 0.022, 0.018), 0.0, 0.5, brush=0.12, edge=0.0)
    coat = painted('coat', (0.47, 0.29, 0.125), 0.0, 0.72, brush=0.22, brush_scale=4, edge=0.8,
                   edge_colour=(0.92, 0.74, 0.44), crease=0.85, dist=0.25, spec=0.25)
    void = painted('void', (0.012, 0.012, 0.016), 0.0, 0.8, brush=0, edge=0, crease=0, spec=0.10)
    lens = painted('lens', (0.012, 0.050, 0.075), 0.0, 0.10, brush=0, edge=0, crease=0, coat=1.0, spec=1.0)
    frame = gold('frame', (0.95, 0.66, 0.30), 0.30, edge=0.0)
    hat = empty('hat', loc=(0, 0, 0.36), rot=(-6, 8, 0))

    def crown(u, v):
        a = TAU * u
        rx, ry, h = 0.62, 0.70, 0.80
        if v < 0.62:
            s = v / 0.62
            r, z = 1.0 - 0.13 * s ** 1.6, h * 0.86 * s
        else:
            s = (v - 0.62) / 0.38
            r, z = 0.87 * math.cos(s * math.pi / 2) ** 0.62, h * (0.86 + 0.14 * math.sin(s * math.pi / 2))
        x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        # crease along the top and two dents in front
        z -= 0.20 * math.exp(-(x / 0.16) ** 2) * max(0, (z / h) - 0.55) / 0.45
        front = max(0, -y / ry)
        y += 0.20 * math.exp(-((abs(x) - 0.38) / 0.17) ** 2) * front * max(0, z / h - 0.25)
        return x, y, z

    subdivide(obj('crown', grid(crown, 96, 40, True), felt, hat, auto=None), 1)

    def brim(u, v):
        a = TAU * u
        r = 0.60 + 0.58 * v
        x, y = r * math.cos(a), (r * 0.98 + 0.08) * math.sin(a)
        z = 0.12 * v ** 1.6 * abs(math.cos(a)) ** 2.5 - 0.20 * v ** 1.4 * max(0, -math.sin(a)) ** 1.5
        return x, y, z

    o = obj('brim', grid(brim, 96, 12, True), felt, hat, auto=None)
    bl.solidify(o, 0.055)
    subdivide(o, 1)
    b = lathe([(0.632, 0.0), (0.650, 0.02), (0.640, 0.22), (0.610, 0.235)], band, parent=hat, auto=None)
    b.scale = (1.0, 0.70 / 0.62, 1.0)
    # darkness instead of a face
    sphere(1.0, void, (0, 0.06, -0.12), None, 48, 24, (0.56, 0.46, 0.66))
    sphere(1.0, void, (0, 0.10, -0.75), None, 48, 24, (0.62, 0.42, 0.42))
    # glasses
    for s in (-1, 1):
        at, turn = (s * 0.285, -0.60, 0.02), (90 + 8, 0, s * 9)
        lathe([(0.0001, 0.070), (0.12, 0.055), (0.225, 0.0), (0.0001, -0.02)], lens, at, turn, scale=(1.08, 1, 1))
        o = ring(0.235, 0.034, frame, at, turn)
        o.scale = (1.08, 1, 1)
    tube([(-0.075, -0.655, 0.06), (0, -0.68, 0.095), (0.075, -0.655, 0.06)], 0.032, frame)
    # shoulders of the coat, cut off below
    for s in (-1, 1):
        def shoulder(u, v, s=s):
            x = s * (0.02 + 1.10 * u)
            top = -0.72 - 0.10 * u - 0.36 * u ** 3.2
            z = top + (-1.26 - top) * v
            y = -0.50 + 0.42 * u ** 1.7 - 0.10 * math.sin(math.pi * min(1, v * 0.8 + 0.1))
            return x, y, z
        o = obj('shoulder', grid(shoulder, 40, 14), coat, None, auto=None)
        bl.solidify(o, 0.07)
        bevel(o, 0.025, 2)
        # upturned collar: a leaf that stands beside the jaw and folds back over the shoulder
        outline = [(0.10, -1.16), (0.36, -0.62), (0.60, -0.20), (0.74, -0.22), (0.98, -0.60), (0.86, -0.78),
                   (0.52, -0.98)]
        plate([(s * x, z) for x, z in outline], 0.10, coat, (0, -0.60, 0), (0, 0, 0), None, 0.035, 3)
        # lapel
        lap = [(0.03, -1.27), (0.08, -1.12), (0.50, -0.97), (0.72, -0.88), (0.66, -1.10), (0.40, -1.27)]
        plate([(s * x, z) for x, z in lap], 0.08, coat, (0, -0.68, 0), (0, 0, 0), None, 0.025, 3)


def intel_dossier():
    base(2.7, key=520, fill=95)
    red = painted('card', (0.36, 0.022, 0.018), 0.0, 0.48, brush=0.20, brush_scale=4, edge=0.7,
                  edge_colour=(0.95, 0.36, 0.24), crease=0.8, dist=0.16, coat=0.15)
    red2 = painted('card2', (0.24, 0.013, 0.012), 0.0, 0.5, brush=0.18, edge=0.7, edge_colour=(0.9, 0.32, 0.22),
                   crease=0.8, dist=0.16)
    paper = painted('paper', (0.78, 0.70, 0.54), 0.0, 0.7, brush=0.10, edge=0.4, crease=0.7, dist=0.1)
    brass = gold('brass', (0.86, 0.56, 0.18), 0.28, crease=0.7)
    hole = painted('hole', (0.006, 0.005, 0.005), 0.0, 0.9, brush=0, edge=0, crease=0, spec=0.0)
    strap = painted('strap', (0.075, 0.045, 0.030), 0.0, 0.6, brush=0.15, edge=0.7, edge_colour=(0.5, 0.33, 0.2))
    g = empty('file', rot=(-16, 0, -24), loc=(0.0, 0, 0.02))
    w, h = 0.78, 0.98
    # back cover with a tab
    back = [(-w, -h), (w, -h), (w, h * 0.86), (w * 0.72, h * 0.86), (w * 0.60, h * 1.05), (-w * 0.02, h * 1.05),
            (-w * 0.14, h * 0.86), (-w, h * 0.86)]
    plate(back, 0.05, red2, (0, 0.17, 0), parent=g, bevelled=0.015)
    for i, (dx, dz) in enumerate(((0.02, 0.00), (-0.015, 0.03), (0.03, -0.02))):
        plate([(-w * 0.94, -h * 0.95), (w * 0.95, -h * 0.95), (w * 0.95, h * 0.84), (-w * 0.94, h * 0.84)], 0.035,
              paper, (dx, 0.115 - i * 0.045, dz), parent=g, bevelled=0.006)
    front = [(-w, -h), (w, -h), (w, h * 0.78), (-w, h * 0.78)]
    plate(front, 0.06, red, (0, -0.05, 0), parent=g, bevelled=0.02)
    box((0.10, 0.31, 2 * h * 0.89), red2, (-w - 0.01, 0.055, -h * 0.11), parent=g, bevelled=0.04)
    # strap across and lock with a keyhole
    box((2 * w + 0.03, 0.035, 0.17), strap, (0, -0.095, -0.12), parent=g, bevelled=0.012)
    s = 0.40
    lock = [(-s, -s * 0.86), (-s * 0.80, -s * 1.06), (s * 0.80, -s * 1.06), (s, -s * 0.86), (s, s * 0.86),
            (s * 0.80, s * 1.06), (-s * 0.80, s * 1.06), (-s, s * 0.86)]
    plate(lock, 0.10, brass, (0, -0.14, -0.12), parent=g, bevelled=0.03)
    key = circle(0.125, 32, -62, 242, 0, 0.095) + [(-0.115, -0.25), (0.115, -0.25)]
    plate(key, 0.03, hole, (0, -0.197, -0.12), parent=g)
    for x in (-1, 1):
        for z in (-1, 1):
            sphere(0.036, brass, (x * s * 0.78, -0.195, -0.12 + z * s * 0.82), g, 16, 8)


OBJECTS = {'orgs': orgs, 'space': space, 'nuclear': nuclear, 'coldwar': coldwar, 'arms': arms,
           'intel_hat': intel_hat, 'intel_dossier': intel_dossier}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('names', nargs='*', default=[])
    ap.add_argument('--raw', required=True)
    ap.add_argument('--res', type=int, default=448)
    ap.add_argument('--samples', type=int, default=96)
    a = ap.parse_args()
    for name in a.names or OBJECTS:
        random.seed(7)
        OBJECTS[name]()
        bl.render(os.path.join(a.raw, name + '.npz'), a.res, a.samples)
        print('rendered', name)
