#!/usr/bin/env python3
"""Goods for the corner of the building prints, modelled and rendered with Blender.

    python3 -m venv ~/blender && ~/blender/bin/pip install bpy
    ~/blender/bin/python goods_models.py [good ...]        # all of them take about two minutes

Writes scenes/goods/<good>.webp (320 x 320, transparent), which look/mod_icons.py lays over the scenes. They stand in
for the goods that the mod shows with the game's own pictures, because those may not be repainted here.
One function per good; sizes are in Blender's units, z is up, the camera frames whatever is there.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

OUT = Path(__file__).resolve().parent / "scenes" / "goods"
SIDE = 320
GOODS = {}


def good(f):
    GOODS[f.__name__] = f
    return f


# --- materials and shapes ---------------------------------------------------------------------------------
def mat(colour, rough=0.5, metal=0.0, coat=0.0, second=None, grain=4.0, bump=0.0, bump_scale=30.0, glow=0.0, alpha=1.0, sss=0.0):
    """A plain material; "second" is a colour that clouds of the size 1/grain mix in, "bump" roughens the surface."""
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links.new
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    for key, value in {"Base Color": (*colour, 1), "Roughness": rough, "Metallic": metal, "Coat Weight": coat, "Alpha": alpha,
                       "Subsurface Weight": sss, "Emission Color": (*colour, 1), "Emission Strength": glow}.items():
        p.inputs[key].default_value = value
    if second or bump:
        where = n.new("ShaderNodeTexCoord").outputs["Object"]
    if second:
        cloud, ramp = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
        cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = grain, 6
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.42, 0.62
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*colour, 1), (*second, 1)
        link(where, cloud.inputs["Vector"])
        link(cloud.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], p.inputs["Base Color"])
    if bump:
        rough_, up = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        rough_.inputs["Scale"].default_value, rough_.inputs["Detail"].default_value = bump_scale, 5
        up.inputs["Strength"].default_value, up.inputs["Distance"].default_value = bump, 0.05
        link(where, rough_.inputs["Vector"])
        link(rough_.outputs[0], up.inputs["Height"])
        link(up.outputs[0], p.inputs["Normal"])
    return m


def put(verts, faces, material, at=(0, 0, 0), turn=(0, 0, 0), smooth=False, bevel=0.0, thick=0.0):
    me = bpy.data.meshes.new("x")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    ob = bpy.data.objects.new("x", me)
    bpy.context.collection.objects.link(ob)
    ob.matrix_world = Matrix.LocRotScale(Vector(at), Euler([math.radians(t) for t in turn]), None)
    for m in material if isinstance(material, (list, tuple)) else [material]:
        me.materials.append(m)
    for face in me.polygons:
        face.use_smooth = smooth
    if thick:
        ob.modifiers.new("t", "SOLIDIFY").thickness = thick
    if bevel:
        b = ob.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    return ob


def prism(outline, length, material, **kw):
    """An outline in x and z, drawn out along y."""
    n = len(outline)
    verts = [(x, y, z) for y in (-length / 2, length / 2) for x, z in outline]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return put(verts, faces, material, **kw)


def box(w, d, h, material, **kw):
    return prism([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], d, material, **kw)


def lathe(profile, material, seg=64, **kw):
    """Turns a line of (radius, height) round the z axis. A third number in a point picks the material from there on."""
    kw.setdefault("smooth", True)
    verts, faces = [], []
    for p in profile:
        verts += [(max(p[0], 1e-4) * math.cos(2 * math.pi * i / seg), max(p[0], 1e-4) * math.sin(2 * math.pi * i / seg), p[1]) for i in range(seg)]
    for k in range(len(profile) - 1):
        faces += [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for i in range(seg)]
    ob = put(verts, faces, material, **kw)
    for k in range(len(profile) - 1):
        for i in range(seg):
            ob.data.polygons[k * seg + i].material_index = profile[k][2] if len(profile[k]) > 2 else 0
    return ob


def ball(r, material, scale=(1, 1, 1), **kw):
    n = 20
    ob = lathe([(r * math.sin(math.pi * i / n), -r * math.cos(math.pi * i / n)) for i in range(n + 1)], material, seg=36, **kw)
    ob.matrix_world = ob.matrix_world @ Matrix.Diagonal((*scale, 1))
    return ob


def tube(points, radius, material, tips=None, **kw):
    """A round bar along points; "tips" is a list of factors for the radius."""
    curve = bpy.data.curves.new("c", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", radius, 6, True
    s = curve.splines.new("NURBS")
    s.points.add(len(points) - 1)
    s.use_endpoint_u, s.order_u = True, 4
    for i, p in enumerate(points):
        s.points[i].co, s.points[i].radius = (*p, 1), tips[i] if tips else 1
    ob = bpy.data.objects.new("c", curve)
    bpy.context.collection.objects.link(ob)
    curve.materials.append(material)
    ob.matrix_world = Matrix.LocRotScale(Vector(kw.get("at", (0, 0, 0))), Euler([math.radians(t) for t in kw.get("turn", (0, 0, 0))]), None)
    return ob


def rock(r, material, seed, bevel=0.03, flat=0.8, **kw):
    """A broken lump: the hull of a few random points."""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    for _ in range(16):
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * r * rnd.uniform(0.85, 1.1)
        bm.verts.new((v.x, v.y, v.z * flat))
    hull = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in hull["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=0.30, verts=bm.verts, edges=bm.edges)
    bm.verts.ensure_lookup_table()
    index = {v: i for i, v in enumerate(bm.verts)}
    verts, faces = [v.co.copy() for v in bm.verts], [tuple(index[v] for v in f.verts) for f in bm.faces]
    bm.free()
    return put(verts, faces, material, bevel=bevel, **kw)


def heap(material, seeds, spread=0.55, r=0.5):
    for i, s in enumerate(seeds):
        a = 2 * math.pi * i / 5
        low = i < 5
        rock(r if low else r * 0.92, material, s, at=(math.cos(a) * spread, math.sin(a) * spread * 0.85, r * 0.7) if low else (0.02, 0, r * 1.75))


def roll(r, length, turns, material, thick=0.05, **kw):
    """A sheet rolled up: cloth or steel."""
    n = int(turns * 40)
    line = []
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        k = 0.10 + (r - 0.10) * i / n
        line.append((k * math.cos(a), k * math.sin(a)))
    verts = [(x, y, z) for x, z in line for y in (-length / 2, length / 2)]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
    return put(verts, faces, material, smooth=True, thick=thick, **kw)


# --- the goods --------------------------------------------------------------------------------------------
@good
def grain():
    straw = mat((0.62, 0.36, 0.07), 0.6)
    kernel = mat((0.80, 0.45, 0.08), 0.42, second=(0.62, 0.30, 0.04), grain=1.5)
    foot = Vector((-0.95, 0, -1.15))
    for lean, height, seed in ((58, 2.35, 1), (36, 2.75, 2), (14, 2.45, 3), (76, 1.75, 4)):
        rnd = random.Random(seed)
        d = Vector((math.sin(math.radians(lean)), 0.10 * (seed - 2), math.cos(math.radians(lean))))
        side = Vector((d.z, 0, -d.x))
        tube([foot, foot + d * height * 0.5, foot + d * height], 0.035, straw)
        for k in range(9):
            base = foot + d * (height * 0.52 + k * 0.145)
            for s, out in ((-1, 0), (1, 0.07), (0, 0.035)):
                tip = (d + side * 0.42 * s + Vector((0, -0.35 if s == 0 else 0, 0))).normalized()
                ob = ball(0.115, kernel, (0.72, 0.62, 1.75), at=base + d * out + side * 0.085 * s + Vector((0, -0.05 if s == 0 else 0, 0)))
                ob.matrix_world = Matrix.LocRotScale(ob.matrix_world.translation, Vector((0, 0, 1)).rotation_difference(tip), Vector((0.72, 0.62, 1.75)))
                a = base + d * out + tip * 0.2
                tube([a, a + (tip + d).normalized() * (0.42 + 0.1 * rnd.random())], 0.010, straw, tips=[1, 0.2])
    leaf = [(-0.02, 0), (0.10, 0.45), (0.42, 0.95), (0.95, 1.05)]
    put([(x - w, 0.05, z) for (x, z), w in zip(leaf, (0.05, 0.10, 0.08, 0))] + [(x + w, -0.05, z - w) for (x, z), w in zip(leaf, (0.05, 0.10, 0.08, 0))],
        [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], straw, at=foot, thick=0.015, smooth=True)


@good
def coffee():
    china = mat((0.86, 0.84, 0.78), 0.22, coat=0.6)
    line = mat((0.05, 0.22, 0.14), 0.25, coat=0.6)
    lathe([(0.0, 0.10), (0.55, 0.10), (0.98, 0.22), (1.05, 0.27, 1), (1.02, 0.29), (0.56, 0.16), (0.0, 0.16)], [china, line])
    lathe([(0.0, 0.16), (0.34, 0.16), (0.40, 0.24), (0.60, 0.42), (0.68, 0.66), (0.70, 0.86, 1), (0.70, 0.93), (0.71, 1.0), (0.65, 1.0), (0.63, 0.86), (0.6, 0.5), (0, 0.4)], [china, line])
    lathe([(0.0, 0.88), (0.64, 0.88)], mat((0.045, 0.016, 0.006), 0.08))
    tube([(0.66, 0, 0.85), (1.05, 0, 0.92), (1.12, 0, 0.62), (0.86, 0, 0.42), (0.58, 0, 0.44)], 0.075, china, turn=(0, 0, -25))
    skin, groove = mat((0.16, 0.055, 0.018), 0.30, coat=0.3), mat((0.03, 0.010, 0.004), 0.6)
    for x, y, a, t in ((-1.05, -0.95, 30, 12), (-0.45, -1.25, -35, -8), (0.25, -1.20, 70, 15), (-0.35, -0.80, 10, 30)):
        turn = Euler((math.radians(t), 0, math.radians(a)))
        at = Vector((x, y, 0.16 + (0.13 if t == 30 else 0)))
        ball(0.27, skin, (1.0, 0.70, 0.52), at=at, turn=(t, 0, a))
        curve = [Vector((-0.27 + 0.09 * i, 0.028 * math.sin(i * 1.05), 0.135 * math.sqrt(max(0.0, 1 - ((-0.27 + 0.09 * i) / 0.275) ** 2)))) for i in range(7)]
        tube([at + turn.to_matrix() @ p for p in curve], 0.022, groove)


@good
def fabric():
    for x, z, r, length, colour, a in ((-0.52, 0.5, 0.48, 2.5, (0.62, 0.52, 0.36), 0), (0.52, 0.5, 0.48, 2.5, (0.10, 0.19, 0.33), 0), (0.0, 1.32, 0.46, 2.5, (0.45, 0.07, 0.05), 0)):
        roll(r, length, 6, mat(colour, 0.9, bump=0.12, bump_scale=90), thick=0.045, at=(x, 0, z), turn=(0, 60 + 200 * x, a))


@good
def ferroalloys():
    heap(mat((0.30, 0.32, 0.36), 0.28, metal=1, second=(0.52, 0.53, 0.55), grain=3, bump=0.25, bump_scale=9), (3, 11, 27, 5, 8, 19))


@good
def uranium():
    heap(mat((0.30, 0.52, 0.03), 0.42, second=(0.09, 0.10, 0.06), grain=2.2, bump=0.5, bump_scale=8, glow=0.10), (4, 12, 23, 6, 9, 31))


@good
def fish():
    n, seg = 44, 28
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        h = 0.43 * math.sin(math.pi * min(1, t ** 0.72 * 0.93 + 0.035)) ** 0.85 * (1 - 0.42 * t) + 0.06 * t
        for k in range(seg):
            a = 2 * math.pi * k / seg
            verts.append((-1.45 + 2.35 * t, 0.46 * h * math.cos(a), h * math.sin(a) * (1.0 if math.sin(a) > 0 else 1.12) + 0.10 * t))
    for i in range(n):
        faces += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    faces += [tuple(range(seg)), tuple(range(n * seg, n * seg + seg))]
    skin = mat((0.60, 0.62, 0.62), 0.28, metal=0.25, coat=0.5)
    nodes, link = skin.node_tree.nodes, skin.node_tree.links.new
    p = next(x for x in nodes if x.type == "BSDF_PRINCIPLED")
    where, split, ramp = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeSeparateXYZ"), nodes.new("ShaderNodeValToRGB")
    spread = nodes.new("ShaderNodeMapRange")
    spread.inputs[1].default_value, spread.inputs[2].default_value = -0.4, 0.4
    link(where.outputs["Object"], split.inputs[0])
    link(split.outputs[2], spread.inputs[0])
    link(spread.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.36, (0.90, 0.90, 0.86, 1), 0.86, (0.09, 0.19, 0.24, 1)
    link(ramp.outputs[0], p.inputs["Base Color"])
    scales, up = nodes.new("ShaderNodeTexVoronoi"), nodes.new("ShaderNodeBump")
    scales.inputs["Scale"].default_value, up.inputs["Strength"].default_value, up.inputs["Distance"].default_value = 17, 0.55, 0.03
    link(where.outputs["Object"], scales.inputs["Vector"])
    link(scales.outputs[0], up.inputs["Height"])
    link(up.outputs[0], p.inputs["Normal"])
    put(verts, faces, skin, smooth=True)
    fin = mat((0.20, 0.30, 0.34), 0.45, coat=0.3)
    put([(0.78, 0, 0.18), (1.45, 0, 0.66), (1.22, 0, 0.12), (1.45, 0, -0.46), (0.78, 0, 0.0)], [(0, 1, 2), (0, 2, 4), (2, 3, 4)], fin, thick=0.03)
    put([(-0.55, 0, 0.34), (-0.25, 0, 0.72), (0.30, 0, 0.42), (0.35, 0, 0.26)], [(0, 1, 2, 3)], fin, thick=0.03)
    put([(-0.10, 0, -0.36), (0.12, 0, -0.62), (0.32, 0, -0.26)], [(0, 1, 2)], fin, thick=0.03)
    put([(-0.62, -0.20, -0.08), (-0.18, -0.36, 0.04), (-0.12, -0.34, -0.16), (-0.42, -0.24, -0.22)], [(0, 1, 2, 3)], fin, thick=0.02)
    ball(0.075, mat((0.75, 0.62, 0.20), 0.2, coat=1), at=(-1.17, -0.115, 0.10))
    ball(0.05, mat((0.005, 0.005, 0.005), 0.1, coat=1), at=(-1.18, -0.165, 0.10))
    tube([(-0.86, -0.185, 0.24), (-0.76, -0.205, 0.02), (-0.86, -0.175, -0.22)], 0.012, mat((0.05, 0.05, 0.05), 0.6))


@good
def fruit():
    peel = mat((0.86, 0.55, 0.035), 0.38, second=(0.78, 0.60, 0.10), grain=1.2, coat=0.15)
    tip = mat((0.06, 0.035, 0.012), 0.7)
    for k, (lean, out) in enumerate(((-30, 0.00), (-8, 0.16), (14, 0.10), (36, -0.05))):
        line = []
        for i in range(9):
            a = math.radians(158 - 116 * i / 8)
            line.append(Vector((1.25 * math.cos(a) + 0.95, 0, -1.25 * math.sin(a) * 1.0 + 1.0)))
        turn = Euler((0, 0, math.radians(lean))).to_matrix()
        line = [turn @ p + Vector((-0.05 * k, 0, out)) for p in line]
        tube(line, 0.20, peel, tips=[0.38, 0.62, 0.94, 1.05, 1.08, 1.05, 0.98, 0.74, 0.34])
        tube([line[-1], line[-1] + (line[-1] - line[-2]) * 0.18], 0.075, tip)
    tube([(-0.30, 0, 0.62), (-0.40, 0, 0.90)], 0.17, tip, tips=[1, 0.7])


@good
def glass():
    pane, edge = mat((0.42, 0.62, 0.66), 0.04, coat=1, alpha=0.62), mat((0.25, 0.66, 0.56), 0.10, coat=1, glow=0.35)
    for x, a in ((-0.42, 0), (0.0, 0), (0.42, 0)):
        turn = (0, 16, a)
        box(0.06, 1.75, 2.15, pane, at=(x, 0, 0), turn=turn)
        r = Euler([math.radians(t) for t in turn]).to_matrix()
        for one, two in (((0, -0.875, 0), (0, -0.875, 2.15)), ((0, -0.875, 2.15), (0, 0.875, 2.15)), ((0, -0.875, 0), (0, 0.875, 0))):
            tube([Vector((x, 0, 0)) + r @ Vector(one), Vector((x, 0, 0)) + r @ Vector(two)], 0.034, edge)


def bar(material, at, turn=0):
    ob = prism([(-0.42, 0), (0.42, 0), (0.30, 0.42), (-0.30, 0.42)], 1.9, material, at=at, turn=(0, 0, turn), bevel=0.05)
    for v in ob.data.vertices:
        if v.co.z > 0.2:
            v.co.y *= 0.90
    return ob


@good
def gold():
    m = mat((1.0, 0.60, 0.13), 0.20, metal=1, bump=0.05, bump_scale=5)
    for at in ((-0.90, 0, 0), (0, 0, 0), (0.90, 0, 0), (-0.45, 0, 0.44), (0.45, 0, 0.44)):
        bar(m, at)
    bar(m, (0, 0, 0.88))


@good
def iron():
    m = mat((0.09, 0.085, 0.085), 0.42, metal=1, second=(0.26, 0.105, 0.045), grain=2.4, bump=0.35, bump_scale=12)
    for x in (-0.55, 0.55):
        bar(m, (x, 0, 0))
    for y in (-0.50, 0.50):
        bar(m, (0, y, 0.43), 90)
    bar(m, (0.05, 0, 0.86), 18)


@good
def steel():
    m = mat((0.50, 0.53, 0.58), 0.27, metal=1, bump=0.06, bump_scale=20)
    beam = [(-0.42, 0), (0.42, 0), (0.42, 0.13), (0.07, 0.17), (0.07, 0.83), (0.42, 0.87), (0.42, 1.0), (-0.42, 1.0), (-0.42, 0.87), (-0.07, 0.83), (-0.07, 0.17), (-0.42, 0.13)]
    prism(beam, 3.0, m, at=(-0.50, 0, 0), bevel=0.025)
    prism(beam, 3.0, m, at=(0.50, 0.25, 0), bevel=0.025)
    prism(beam, 3.0, m, at=(0.02, 0.1, 1.02), turn=(0, 0, 0), bevel=0.025)


@good
def wood():
    bark = mat((0.115, 0.058, 0.026), 0.9, second=(0.21, 0.115, 0.055), grain=5, bump=1.0, bump_scale=10)
    light, ring = mat((0.62, 0.38, 0.17), 0.7), mat((0.42, 0.22, 0.085), 0.7)
    for x, z, r, y in ((-0.88, 0.44, 0.44, 0), (0.0, 0.42, 0.42, -0.12), (0.86, 0.45, 0.45, 0.06), (-0.44, 1.19, 0.43, -0.05), (0.42, 1.20, 0.42, 0.08)):
        lathe([(r, -1.25), (r * 1.02, -0.4), (r * 0.98, 0.5), (r, 1.25)], bark, at=(x, y, z), turn=(90, 0, 0))
        rings = [i / 7 * r * 0.95 for i in range(8)]
        for i in range(7):
            lathe([(rings[i], 1.252), (rings[i + 1] - 0.018, 1.252), (rings[i + 1] - 0.018, 1.2521, 1), (rings[i + 1], 1.2521)], [light, ring], at=(x, y, z), turn=(90, 0, 0), smooth=False)


@good
def wine():
    dark = mat((0.010, 0.045, 0.018), 0.07, coat=1)
    paper, foil = mat((0.78, 0.72, 0.55), 0.75), mat((0.30, 0.012, 0.025), 0.35, metal=0.4)
    lathe([(0, 0), (0.40, 0), (0.43, 0.05), (0.43, 0.42), (0.434, 0.42, 1), (0.434, 1.12, 1), (0.43, 1.12), (0.43, 1.42), (0.38, 1.62), (0.19, 1.88), (0.145, 2.05), (0.15, 2.05, 2), (0.15, 2.62, 2), (0.17, 2.62, 2), (0.17, 2.72, 2), (0, 2.72, 2)],
          [dark, paper, foil], at=(-0.35, 0.35, 0))
    skin = mat((0.115, 0.016, 0.115), 0.25, coat=0.5, second=(0.20, 0.045, 0.20), grain=2)
    rnd = random.Random(5)
    for row, count in enumerate((1, 3, 5, 6, 5)):
        for i in range(count):
            a = 2 * math.pi * i / max(1, count) + row * 0.7
            k = 0.0 if count == 1 else 0.13 + 0.068 * count * 0.82
            ball(0.205 + 0.012 * rnd.random(), skin, at=(0.62 + k * math.cos(a) + row * 0.045, -0.42 + k * 0.8 * math.sin(a), 0.22 + row * 0.27))
    stalk = mat((0.17, 0.12, 0.03), 0.8)
    tube([(0.80, -0.42, 1.35), (0.84, -0.40, 1.62), (0.72, -0.40, 1.80)], 0.045, stalk)
    leaf = [(0, 0), (0.16, -0.24), (0.42, -0.20), (0.40, 0.02), (0.66, 0.14), (0.40, 0.27), (0.36, 0.50), (0.14, 0.38), (-0.06, 0.48), (-0.05, 0.20)]
    put([(x, y, 0.10 * math.sin(3 * x)) for x, y in leaf], [tuple(range(len(leaf)))], mat((0.06, 0.20, 0.03), 0.5, second=(0.12, 0.27, 0.05), grain=6), at=(0.74, -0.72, 1.44), turn=(48, 8, 10), thick=0.025)


@good
def liquor():
    stave, hoop = mat((0.24, 0.105, 0.035), 0.6, second=(0.13, 0.052, 0.018), grain=3, bump=0.3, bump_scale=16), mat((0.07, 0.07, 0.075), 0.4, metal=1)
    n = 12
    edge = lambda z: 0.60 + 0.16 * math.cos(math.pi * z / 2.1)
    lathe([(0, -0.93), (0.60, -0.93), (0.62, -1.0)] + [(edge(-1.0 + 2.0 * i / n), -1.0 + 2.0 * i / n) for i in range(n + 1)] + [(0.54, 1.0), (0.54, 0.92), (0, 0.92)], stave, at=(-0.55, 0.35, 1.0))
    for z in (-0.93, -0.55, 0.55, 0.93):
        lathe([(edge(z - 0.06) + 0.004, z - 0.06), (edge(z - 0.06) + 0.024, z - 0.06), (edge(z + 0.06) + 0.024, z + 0.06), (edge(z + 0.06) + 0.004, z + 0.06)], hoop, at=(-0.55, 0.35, 1.0), smooth=False)
    amber, paper, cap = mat((0.52, 0.17, 0.015), 0.06, coat=1, glow=0.18), mat((0.80, 0.74, 0.58), 0.75), mat((0.02, 0.02, 0.02), 0.4)
    lathe([(0, 0), (0.36, 0), (0.40, 0.05), (0.40, 0.25), (0.404, 0.25, 1), (0.404, 0.86, 1), (0.40, 0.86), (0.40, 1.02), (0.34, 1.20), (0.14, 1.36), (0.125, 1.62), (0.155, 1.62, 2), (0.155, 1.84, 2), (0, 1.84, 2)], [amber, paper, cap], at=(0.62, -0.60, 0))


@good
def literature():
    paper = mat((0.80, 0.74, 0.60), 0.85, bump=0.0)
    z = 0
    for w, d, h, colour, a in ((1.75, 2.35, 0.46, (0.24, 0.025, 0.025), 0), (1.60, 2.20, 0.36, (0.03, 0.075, 0.17), 14), (1.50, 2.0, 0.42, (0.05, 0.15, 0.075), -9)):
        cover, gilt = mat(colour, 0.5, bump=0.1, bump_scale=60), mat((0.75, 0.50, 0.14), 0.3, metal=1)
        t = Matrix.Rotation(math.radians(a), 3, "Z")
        box(w - 0.10, d - 0.14, h - 0.10, paper, at=Vector((0, 0, z + 0.05)) + t @ Vector((0.03, 0, 0)), turn=(0, 0, a))
        for lift in (0, h - 0.055):
            box(w, d, 0.055, cover, at=(0, 0, z + lift), turn=(0, 0, a), bevel=0.012)
        box(0.07, d, h, cover, at=Vector((0, 0, z)) + t @ Vector((-w / 2, 0, 0)), turn=(0, 0, a), bevel=0.03)
        for y in (-0.36, 0.36):
            box(0.082, 0.05, h * 0.99, gilt, at=Vector((0, 0, z)) + t @ Vector((-w / 2, y * d, 0)), turn=(0, 0, a))
        z += h


@good
def sugar():
    m = mat((0.93, 0.91, 0.86), 0.6, sss=0.25, bump=0.5, bump_scale=38)
    for x, y, z, a in ((-0.80, 0.1, 0, 6), (0.02, 0.0, 0, -4), (0.84, 0.12, 0, 9), (-0.40, -0.82, 0, 18), (0.48, -0.80, 0, -12), (-0.36, 0.02, 0.76, 24), (0.42, 0.0, 0.76, -8), (0.02, 0.0, 1.52, 38)):
        box(0.74, 0.74, 0.74, m, at=(x, y, z), turn=(0, 0, a), bevel=0.06)


@good
def furniture():
    frame, cushion = mat((0.30, 0.125, 0.040), 0.35, coat=0.3, second=(0.22, 0.085, 0.025), grain=3), mat((0.42, 0.055, 0.035), 0.85, bump=0.12, bump_scale=70)
    box(1.45, 1.40, 0.26, cushion, at=(0, 0, 0.92), turn=(4, 0, 0), bevel=0.11)
    box(1.45, 0.26, 1.10, cushion, at=(0, 0.66, 1.18), turn=(-16, 0, 0), bevel=0.11)
    for s in (-1, 1):
        tube([(0.86 * s, -0.92, 0), (0.80 * s, -0.72, 1.36)], 0.070, frame, tips=[0.6, 1.1])
        tube([(0.86 * s, 1.05, 0), (0.80 * s, 0.70, 1.0), (0.80 * s, 0.98, 1.95)], 0.070, frame, tips=[0.6, 1.1, 0.8])
        tube([(0.82 * s, -0.86, 1.38), (0.86 * s, -0.2, 1.46), (0.80 * s, 0.90, 1.42)], 0.090, frame, tips=[0.9, 1.1, 0.8])
        tube([(0.80 * s, -0.72, 0.84), (0.80 * s, 0.76, 0.78)], 0.060, frame)
    tube([(-0.8, -0.72, 0.86), (0.8, -0.72, 0.86)], 0.060, frame)


@good
def fertilizer():
    n, seg = 26, 48
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        pinch = max(0.0, (t - 0.80) / 0.20)
        belly = 1 + 0.10 * math.sin(math.pi * min(1, t * 1.15)) - 0.10 * (1 - min(1, t * 8)) ** 2
        for k in range(seg):
            a = 2 * math.pi * k / seg
            c, s = math.cos(a), math.sin(a)
            e = 0.42
            verts.append((0.80 * belly * (1 + 0.06 * pinch) * math.copysign(abs(c) ** e, c), 0.44 * belly * (1 - 0.90 * pinch) * math.copysign(abs(s) ** e, s), 2.15 * t))
    for i in range(n):
        faces += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    faces.append(tuple(range(seg))[::-1])
    paper, green = mat((0.72, 0.64, 0.48), 0.8, bump=0.3, bump_scale=5), mat((0.045, 0.20, 0.055), 0.6)
    ob = put(verts, faces, [paper, green], smooth=True)
    for i in list(range(3, 5)) + list(range(17, 19)):
        for k in range(seg):
            ob.data.polygons[i * seg + k].material_index = 1
    for s in (-1, 1):
        leaf = [(0, 0), (0.17, 0.04), (0.33, 0.20), (0.40, 0.44), (0.20, 0.38), (0.05, 0.22)]
        put([(s * x, 0, z) for x, z in leaf], [tuple(range(6))], green, at=(0, -0.500, 0.98), thick=0.02)
    tube([(0, -0.495, 0.62), (0, -0.505, 1.02)], 0.028, green)
    rnd, corn = random.Random(3), mat((0.80, 0.78, 0.70), 0.5)
    for _ in range(90):
        a, r = rnd.uniform(-1.2, 1.2), abs(rnd.gauss(0, 0.36))
        ball(0.062, corn, at=(0.62 + r * math.sin(a), -0.72 - 0.25 * r * math.cos(a) + rnd.uniform(-0.12, 0.12), 0.05 + max(0, 0.32 - r * 0.62) * rnd.random()))


@good
def explosives():
    red, end, band = mat((0.40, 0.028, 0.018), 0.55, bump=0.08, bump_scale=40), mat((0.60, 0.42, 0.24), 0.8), mat((0.015, 0.015, 0.015), 0.5)
    r = 0.30
    spots = [(0, 0)] + [(2 * r * math.cos(math.radians(60 * i)), 2 * r * math.sin(math.radians(60 * i))) for i in range(6)]
    for i, (x, y) in enumerate(spots):
        lathe([(0, 0, 1), (r - 0.03, 0), (r, 0.03), (r, 2.27), (r - 0.03, 2.30, 1), (0, 2.30, 1)], [red, end], at=(x, y, 0))
    ring = [(3 * r * math.cos(math.radians(a)), 3 * r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    outline = []
    for (x0, y0), i in zip(ring, range(6)):
        c = spots[i + 1]
        outline += [(c[0] + (r + 0.012) * math.cos(math.radians(60 * i + t)), c[1] + (r + 0.012) * math.sin(math.radians(60 * i + t))) for t in (-30, -15, 0, 15, 30)]
    for z in (0.42, 1.62):
        m = len(outline)
        put([(x, y, zz) for zz in (z, z + 0.24) for x, y in outline], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], band, thick=0.03)
    tube([(0, 0, 2.28), (0.02, -0.05, 2.62), (0.30, -0.15, 2.80), (0.42, -0.10, 3.10), (0.72, -0.05, 3.12)], 0.045, mat((0.42, 0.38, 0.28), 0.9))
    ball(0.10, mat((1.0, 0.55, 0.12), 0.5, glow=6), at=(0.76, -0.05, 3.12))


@good
def services():
    brass, black = mat((0.95, 0.62, 0.22), 0.13, metal=1), mat((0.012, 0.012, 0.012), 0.25, coat=0.6)
    lathe([(0, 0), (1.05, 0), (1.10, 0.06), (1.10, 0.20), (1.02, 0.30), (0, 0.30)], black, bevel=0.0)
    dome = [(1.02, 0.36), (1.06, 0.38), (1.05, 0.44)] + [(1.02 * math.cos(math.radians(a)), 0.44 + 0.86 * math.sin(math.radians(a))) for a in range(6, 88, 6)]
    lathe(dome + [(0.10, 1.31), (0.10, 1.40), (0.17, 1.42), (0.19, 1.48), (0.17, 1.55), (0, 1.58)], brass)


# --- the photographer --------------------------------------------------------------------------------------
# degrees round the good, degrees above it, and degrees that it is tilted
VIEW = {"gold": (32, 24), "iron": (38, 28), "steel": (32, 20), "wood": (28, 18), "fabric": (30, 22), "glass": (-58, 14), "fish": (0, 8, -24), "grain": (0, 0),
        "fertilizer": (-20, 14), "literature": (-38, 26), "furniture": (32, 20), "wine": (6, 12), "liquor": (6, 14), "explosives": (-20, 18), "fruit": (10, 28)}


def shoot(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GOODS[name]()
    scene = bpy.context.scene
    turn, down, tilt = (math.radians(v) for v in (*VIEW.get(name, (12, 24)), 0)[:3])
    back = Vector((math.sin(turn) * math.cos(down), -math.cos(turn) * math.cos(down), math.sin(down)))
    look = back.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), tilt)
    right, up = look @ Vector((1, 0, 0)), look @ Vector((0, 1, 0))
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    flat = []
    for ob in list(scene.objects):
        e = ob.evaluated_get(graph)
        me = e.to_mesh()
        flat += [(right.dot(e.matrix_world @ v.co), up.dot(e.matrix_world @ v.co)) for v in me.vertices]
        e.to_mesh_clear()
    (x0, x1), (y0, y1) = [(min(p[i] for p in flat), max(p[i] for p in flat)) for i in (0, 1)]
    centre = right * (x0 + x1) / 2 + up * (y0 + y1) / 2
    size = max(x1 - x0, y1 - y0)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale, scene.camera = "ORTHO", size * 1.03, cam
    cam.matrix_world = Matrix.LocRotScale(centre + back * 20, look, None)

    # The ring of lamps above and in front on the left, a cool edge from behind on the right
    for x, y, z, power, wide, colour in ((-0.9, 1.3, 1.0, 34, 1.1, (1, 0.93, 0.82)), (0.9, 0.35, 1.0, 9, 1.4, (0.86, 0.93, 1)), (0.9, 0.9, -0.9, 34, 0.8, (0.85, 0.92, 1))):
        lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
        scene.collection.objects.link(lamp)
        at = centre + (right * x + up * y + back * z) * size * 1.4
        lamp.data.energy, lamp.data.size, lamp.data.color = power * size * size, wide * size, colour
        lamp.matrix_world = Matrix.LocRotScale(at, (at - centre).to_track_quat("Z", "Y"), None)
    world = bpy.data.worlds.new("w")
    scene.world, world.use_nodes = world, True
    n, link = world.node_tree.nodes, world.node_tree.links.new
    where, split, ramp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.03, 0.03, 0.035, 1), 0.9, (0.75, 0.72, 0.68, 1)
    link(where.outputs["Generated"], split.inputs[0])
    link(split.outputs[2], ramp.inputs[0])
    link(ramp.outputs[0], next(x for x in n if x.type == "BACKGROUND").inputs[0])

    r = scene.render
    r.engine, r.film_transparent, r.resolution_x, r.resolution_y = "CYCLES", True, SIDE, SIDE
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.device = 96, True, "CPU"
    scene.view_settings.view_transform = "Standard"
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.quality = "WEBP", "RGBA", 92
    r.filepath = str(OUT / f"{name}.webp")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or GOODS:
        shoot(name)
