"""Rotary desk telephone that lies on the table under the paper map, in place of vanilla's brass compass.

    blender --background --factory-startup --python tools/3d/desk_telephone.py -- [OUT_DIR]

OUT_DIR is the folder cwp_desk; the .asset goes into the folder above it, where vanilla has its own.

Original model and texture. The game draws the things on the map table with FLATLIGHT: no sun, no shine, the colour on
screen is the diffuse texture as it is. So all light has to be in the texture. The telephone is therefore modelled with
real materials under a window light, and Cycles bakes what the player's camera sees into cwp_desk_telephone_01_diffuse.dds.
The shadow on the table is a flat square of its own with a black texture whose alpha is the baked shadow, as in vanilla.

Units are those of papermap_items_locators.txt, which scales by 100. z up, the player looks from -y.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

import dds
import look
import pdxblender

NAME = "cwp_desk_telephone_01"
VANILLA = "papermap_object_compass"  # its .asset is overwritten; the themes in common/themes ask for these mesh and entity names
SIZE, SHADOW = 1024, 512
PLACE = Matrix.Translation((-0.45, 3.1, 0)) @ Matrix.Rotation(math.radians(-13), 4, "Z")  # turned a little towards the map
FIELD = (-12.5, -9.5, 13.5, 16.5)  # square of the shadow
SLOPE = math.atan2(3.9, 5.0)  # of the front, which carries the dial
DIAL = Matrix.Translation((0, -2.7, 3.25)) @ Matrix.Rotation(SLOPE, 4, "X")
HOLES = [math.radians(65 + 26.5 * k) for k in range(10)]
STOP = math.radians(-27)

# Linear colour, roughness, metal, size of the rounding that the bake gives to every edge
PAINT = {"red": ((0.235, 0.019, 0.014), 0.25, 0, 0.12), "deep": ((0.130, 0.012, 0.010), 0.34, 0, 0.05), "foot": ((0.018, 0.016, 0.015), 0.6, 0, 0.03),
         "steel": ((0.56, 0.54, 0.50), 0.27, 1, 0.03), "card": ((0.50, 0.44, 0.31), 0.5, 0, 0), "plate": ((0.55, 0.50, 0.38), 0.4, 0, 0), "cord": ((0.165, 0.015, 0.012), 0.4, 0, 0)}


class Piece:
    """Faces with a paint each. weight is how many more texels per unit it gets than the rest."""

    def __init__(self, name, weight=1.0):
        self.name, self.weight = name, weight
        self.verts, self.faces, self.paints, self.uvs = [], [], [], []

    def add(self, points, faces, paint, frame=None, uvs=None):
        base = len(self.verts)
        self.verts += [tuple(frame @ Vector(p)) if frame else tuple(p) for p in points]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.paints += [paint] * len(faces)
        self.uvs += uvs or [None] * len(faces)

    def loft(self, rings, paint, frame=None, start=False, end=True):
        """Skin over closed rings, each anticlockwise seen from the side the rings grow towards."""
        n = len(rings[0])
        faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rings) - 1) for i in range(n)]
        if start:
            faces.append(tuple(range(n))[::-1])
        if end:
            faces.append(tuple((len(rings) - 1) * n + i for i in range(n)))
        self.add([p for ring in rings for p in ring], faces, paint, frame)

    def lathe(self, profile, sides, paint, frame=None, end=True):
        """profile: (radius, height) from the foot to the top."""
        self.loft([[(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)] for r, z in profile], paint, frame, end=end)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for paint in PAINT:
            mesh.materials.append(bpy.data.materials[paint])
        for face, paint in zip(mesh.polygons, self.paints):
            face.material_index = list(PAINT).index(paint)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        layer = mesh.uv_layers.new(name="u0")
        if self.uvs[0]:
            for face, uv in zip(mesh.polygons, self.uvs):
                for loop, value in zip(face.loop_indices, uv):
                    layer.data[loop].uv = value
        else:
            only(obj)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0.0)
            bpy.ops.object.mode_set(mode="OBJECT")
        # Same share of the sheet for the same area, times the weight.
        uv = np.array([d.uv for d in layer.data])
        mesh.calc_loop_triangles()
        loops = np.array([t.loops for t in mesh.loop_triangles])
        a, b = uv[loops[:, 1]] - uv[loops[:, 0]], uv[loops[:, 2]] - uv[loops[:, 0]]
        flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
        scale = self.weight * math.sqrt(sum(f.area for f in mesh.polygons) / flat) / 40
        for d in layer.data:
            d.uv = d.uv * scale
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(42))
        return obj


def only(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


# ---------------------------------------------------------------- shape

def slab(x, front, back, r, z, n=6):
    """Rounded rectangle at height z, corner by corner."""
    out = []
    for cx, cy, turn in ((x - r, front + r, -90), (x - r, back - r, 0), (r - x, back - r, 90), (r - x, front + r, 180)):
        out += [(cx + r * math.cos(math.radians(turn + 90 * i / (n - 1))), cy + r * math.sin(math.radians(turn + 90 * i / (n - 1))), z) for i in range(n)]
    return out


def housing():
    p = Piece("housing")
    p.loft([slab(5.05, -5.35, 5.25, 1.5, 0.0), slab(5.05, -5.35, 5.25, 1.5, 0.28)], "foot", end=False)
    p.loft([slab(5.30, -5.62, 5.50, 1.7, 0.24), slab(5.32, -5.64, 5.52, 1.7, 0.75), slab(5.18, -5.48, 5.42, 1.6, 1.08), slab(4.96, -5.00, 5.30, 1.5, 1.46),
            slab(4.10, -0.42, 4.90, 1.2, 5.03), slab(3.92, 0.02, 4.76, 1.1, 5.28), slab(3.55, 0.40, 4.40, 0.9, 5.40)], "red")
    # Cradle: two saddles whose horns stand up on both sides of the handle.
    side = [(0.35, 5.2), (4.05, 5.2), (3.92, 6.95), (3.62, 7.22), (3.36, 7.05), (3.16, 6.55), (1.24, 6.55), (1.04, 7.05), (0.78, 7.22), (0.48, 6.95)]
    for x in (-2.75, 2.75):
        n = len(side)
        p.add([(x + dx, y, z) for dx in (0.5, -0.5) for y, z in side],
              [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(1, n)], "red")
    return p.finish()


def dial():
    p = Piece("dial", 1.6)
    p.lathe([(3.02, -0.1), (3.02, 0.16), (2.90, 0.28), (2.74, 0.28), (2.66, 0.14)], 32, "red", DIAL, end=False)
    ring = np.linspace(0, 2 * math.pi, 32, endpoint=False)
    p.add([(2.70 * math.cos(a), 2.70 * math.sin(a), 0.15) for a in ring], [tuple(range(32))], "plate", DIAL)
    # Finger wheel with ten real holes.
    loops = [[(2.36 * math.cos(a), 2.36 * math.sin(a)) for a in ring]]
    for h in HOLES:
        loops.append([(1.80 * math.cos(h) + 0.36 * math.cos(a), 1.80 * math.sin(h) + 0.36 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)])
    points = [Vector(q) for loop in loops for q in loop]
    edges, base = [], 0
    for loop in loops:
        edges += [(base + i, base + (i + 1) % len(loop)) for i in range(len(loop))]
        base += len(loop)
    flat, _, tris, *_ = delaunay_2d_cdt(points, edges, [], 1, 1e-5)
    centres = [(1.80 * math.cos(h), 1.80 * math.sin(h)) for h in HOLES]
    kept = []
    for t in tris:
        x, y = sum(flat[i][0] for i in t) / 3, sum(flat[i][1] for i in t) / 3
        if min(math.hypot(x - a, y - b) for a, b in centres) > 0.335:
            area = (flat[t[1]] - flat[t[0]]).cross(flat[t[2]] - flat[t[0]])
            kept.append(tuple(t) if area > 0 else tuple(t)[::-1])
    p.add([(*q, 0.46) for q in flat], kept, "steel", DIAL)
    for k, loop in enumerate(loops):
        n = len(loop)
        quads = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        p.add([(*q, z) for z in (0.16, 0.46) for q in loop], quads if k == 0 else [q[::-1] for q in quads], "steel", DIAL)
    p.lathe([(1.02, 0.44), (1.02, 0.56), (0.92, 0.62), (0.84, 0.58)], 20, "steel", DIAL, end=False)
    p.lathe([(0.86, 0.585), (0.86, 0.59)], 20, "card", DIAL)
    for y, x0, x1 in ((0.30, -0.42, 0.40), (0.02, -0.58, 0.58), (-0.26, -0.58, 0.58)):  # empty lines for a number nobody wrote down
        p.add([(x0, y - 0.018, 0.596), (x1, y - 0.018, 0.596), (x1, y + 0.018, 0.596), (x0, y + 0.018, 0.596)], [(0, 1, 2, 3)], "foot", DIAL)
    # Finger stop, a bent strip of steel from the rim over the wheel.
    c, s = math.cos(STOP), math.sin(STOP)
    rings = [[(r * c - w * s, r * s + w * c, z) for w, z in ((-wide, low), (-wide, high), (wide, high), (wide, low))]
             for r, wide, low, high in ((2.98, 0.17, 0.05, 0.34), (2.78, 0.17, 0.5, 0.74), (2.2, 0.14, 0.56, 0.72), (1.52, 0.09, 0.52, 0.66))]
    p.loft([q[::-1] for q in rings[::-1]], "steel", DIAL, start=True, end=False)
    return p.finish()


def handset():
    p = Piece("handset", 1.15)
    half = [(0.0, 0.95, 0.62, 7.72), (1.7, 0.97, 0.64, 7.62), (3.3, 1.03, 0.67, 7.36), (4.6, 1.20, 0.72, 7.10), (5.6, 1.42, 0.72, 6.92), (6.6, 1.38, 0.62, 6.76), (7.3, 1.00, 0.40, 6.62), (7.6, 0.50, 0.18, 6.52)]
    rings = []
    for x, w, h, z in [(-a, *more) for a, *more in half[:0:-1]] + half:
        ring = []
        for a in np.linspace(0, 2 * math.pi, 12, endpoint=False) + math.pi / 12:
            c, s = math.cos(a), math.sin(a)
            ring.append((x, 2.2 + w * math.copysign(abs(c) ** 0.75, c), z + h * math.copysign(abs(s) ** 0.75, s)))
        rings.append(ring)
    p.loft(rings, "red", start=True)
    for side in (-1, 1):  # ear and mouthpiece, tipped a little towards the face
        frame = Matrix.Translation((side * 6.02, 2.2, 5.05)) @ Matrix.Rotation(side * math.radians(9), 4, "Y")
        p.lathe([(1.45, 0.0), (1.86, 0.16), (1.96, 0.42), (1.94, 0.98)], 22, "red", frame, end=False)
        p.lathe([(1.86, 0.98), (1.80, 1.35), (1.50, 1.74), (0.85, 1.98)], 22, "red", frame)
        p.lathe([(1.94, 0.98), (1.86, 0.98)], 22, "deep", frame, end=False)  # joint of the screwed cap
    return p.finish()


def curve(points, count):
    """Catmull-Rom line through points, count points at equal distances."""
    points = [np.array(q, float) for q in points]
    points = [2 * points[0] - points[1]] + points + [2 * points[-1] - points[-2]]
    fine = []
    for a, b, c, d in zip(points, points[1:], points[2:], points[3:]):
        for t in np.linspace(0, 1, 30, endpoint=False):
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine = np.array(fine + [points[-2]])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, far[-1], count), far, fine[:, k]) for k in range(3)], 1), far[-1]


def tube(p, line, radius, sides, paint, cut):
    """Round cord along line. Every cut segments start a new row of the texture."""
    ahead = np.gradient(line, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    up = np.cross(ahead[0], (0.3, 0.2, 1.0))
    rings = []
    for q, d in zip(line, ahead):
        up = up - d * (up @ d)
        up /= np.linalg.norm(up)
        other = np.cross(d, up)
        rings += [tuple(q + radius * (math.cos(a) * up + math.sin(a) * other)) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
    step, around = np.linalg.norm(line[1] - line[0]), 2 * math.pi * radius / sides
    faces, uvs = [], []
    for r in range(len(line) - 1):
        row, col = divmod(r, cut)
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((r * sides + i, r * sides + j, (r + 1) * sides + j, (r + 1) * sides + i))
            u, v = col * step, row * around * (sides + 1)
            uvs.append([(u, v + i * around), (u, v + (i + 1) * around), (u + step, v + (i + 1) * around), (u + step, v + i * around)])
    p.add(rings, faces, paint, uvs=uvs)


def cords():
    p = Piece("cords")
    turns, steps, r = 24, 7, 0.42
    path, _ = curve([(-6.35, 0.95, 5.35), (-6.75, -0.5, 3.6), (-7.05, -2.4, 1.2), (-6.95, -4.4, 0.62), (-5.9, -6.5, 0.60), (-4.0, -7.35, 0.60), (-2.2, -6.9, 0.60), (-1.7, -5.3, 0.60)], turns * steps + 1)
    ahead = np.gradient(path, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    side = np.cross(ahead, (0, 0, 1.0))
    side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, ahead)
    angle = 2 * math.pi * np.arange(len(path)) / steps
    wide = r * np.clip(np.minimum(np.arange(len(path)), np.arange(len(path))[::-1]) / steps, 0.15, 1)
    coil = path + wide[:, None] * (np.cos(angle)[:, None] * side + np.sin(angle)[:, None] * up)
    tube(p, coil, 0.17, 3, "cord", steps)
    line, _ = curve([(2.4, 5.2, 0.45), (2.8, 6.4, 0.17), (4.4, 7.1, 0.16), (6.0, 6.2, 0.16), (6.4, 4.4, 0.16), (5.9, 2.9, 0.16), (4.9, 2.2, 0.16)], 21)  # slack, tucked under the foot again
    tube(p, line, 0.16, 3, "foot", 8)
    return p.finish()


# ---------------------------------------------------------------- light and paint

def dial_face():
    """Number plate, seen through the holes: a few dark strokes and three specks at each, nothing that can be read."""
    n = 512
    y, x = np.mgrid[n - 1:-1:-1, 0:n] / (n / 2) - 1
    ink = np.zeros((n, n))
    rng = random.Random(4)
    for h in HOLES:
        cx, cy = 1.80 / 2.7 * math.cos(h), 1.80 / 2.7 * math.sin(h)
        strokes = [(0, dy, 0.024, 0.007) for dy in rng.sample((-0.056, -0.020, 0.016), 2)] + [(rng.choice((-0.018, 0.018)), rng.choice((-0.038, -0.002)), 0.007, 0.020), (rng.choice((-0.018, 0, 0.018)), -0.020, 0.007, 0.038)]
        for dx, dy, w, t in strokes + [(d, 0.058, 0.009, 0.012) for d in (-0.034, 0, 0.034)]:
            edge = np.maximum(abs(x - cx - dx) - w, abs(y - cy - dy) - t)
            ink = np.maximum(ink, np.clip(0.5 - edge * 70, 0, 1))
    colour = np.array(PAINT["plate"][0]) * (1 - ink[..., None]) + np.array((0.02, 0.02, 0.022)) * ink[..., None]
    picture = bpy.data.images.new("plate", n, n, float_buffer=True)
    picture.colorspace_settings.name = "Non-Color"
    picture.pixels[:] = np.concatenate([colour, np.ones((n, n, 1))], 2)[::-1].ravel()
    return picture


def materials():
    for name, (colour, rough, metal, bevel) in PAINT.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*colour, 1)
        shader.inputs["Metallic"].default_value = metal
        # Fingers and years: the gloss is uneven, and the colour a little.
        noise, spread = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeMapRange")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 0.9, 7
        spread.inputs["From Min"].default_value, spread.inputs["From Max"].default_value = 0.35, 0.7
        spread.inputs["To Min"].default_value, spread.inputs["To Max"].default_value = rough * 0.8, rough * 1.5
        where = nodes.new("ShaderNodeNewGeometry")
        links.new(where.outputs["Position"], noise.inputs["Vector"])
        links.new(noise.outputs[0], spread.inputs["Value"])
        links.new(spread.outputs[0], shader.inputs["Roughness"])
        if bevel:
            node = nodes.new("ShaderNodeBevel")
            node.samples, node.inputs["Radius"].default_value = 8, bevel
            links.new(node.outputs[0], shader.inputs["Normal"])
        if name == "plate":
            place, picture = nodes.new("ShaderNodeVectorMath"), nodes.new("ShaderNodeTexImage")
            picture.image = dial_face()
            back = (PLACE @ DIAL).inverted()
            axes = []
            for row in (0, 1):  # world position back to the plate's own 0..1
                dot, add = nodes.new("ShaderNodeVectorMath"), nodes.new("ShaderNodeMath")
                dot.operation, add.operation = "DOT_PRODUCT", "MULTIPLY_ADD"
                dot.inputs[1].default_value = back[row][:3]
                links.new(where.outputs["Position"], dot.inputs[0])
                links.new(dot.outputs["Value"], add.inputs[0])
                add.inputs[1].default_value, add.inputs[2].default_value = 1 / 5.4, back[row][3] / 5.4 + 0.5
                axes.append(add)
            nodes.remove(place)
            joined = nodes.new("ShaderNodeCombineXYZ")
            for i, node in enumerate(axes):
                links.new(node.outputs[0], joined.inputs[i])
            links.new(joined.outputs[0], picture.inputs["Vector"])
            links.new(picture.outputs[0], shader.inputs["Base Color"])


def studio():
    """A window behind and to the left, as vanilla's shadows on this table have it, and a dim room."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    look.graphics_card(scene)
    world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.95, 0.85, 0.72, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.42
    scene.world = world
    middle = Vector((-0.5, 3.0, 2.5))
    for at, size, power, colour in (((-13, 25, 30), (11, 15), 13500, (1.0, 0.90, 0.76)), ((-24, -10, 22), (8, 14), 3200, (0.86, 0.92, 1.0))):
        lamp = bpy.data.lights.new("window", "AREA")
        lamp.shape, lamp.size, lamp.size_y, lamp.energy, lamp.color = "RECTANGLE", *size, power, colour
        obj = bpy.data.objects.new("window", lamp)
        obj.location = at
        obj.rotation_euler = (middle - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(obj)
    lens = bpy.data.cameras.new("player")
    cam = bpy.data.objects.new("player", lens)
    cam.location = middle + Vector((0, -math.cos(math.radians(62)), math.sin(math.radians(62)))) * 90
    cam.rotation_euler = (middle - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    table = bpy.context.object
    mat = bpy.data.materials.new("table")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.10, 0.055, 0.03, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    table.data.materials.append(mat)
    return table


def to_srgb(a):
    a = np.clip(a, 0, 1)
    return 255 * np.where(a < 0.0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - 0.055)


def bake(phone, folder):
    scene = bpy.context.scene
    target = bpy.data.images.new("bake", 2 * SIZE, 2 * SIZE, float_buffer=True, alpha=True)
    target.pixels[:] = np.zeros(16 * SIZE * SIZE)
    for mat in phone.data.materials:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = target
        mat.node_tree.nodes.active = node
    scene.cycles.samples = 160
    scene.render.bake.view_from = "ACTIVE_CAMERA"
    scene.render.bake.margin = 12
    only(phone)
    bpy.ops.object.bake(type="COMBINED", use_clear=False)
    data = np.array(target.pixels[:]).reshape(2 * SIZE, 2 * SIZE, 4)[::-1]  # twice as fine, for clean edges
    painted = data[..., 3] > 0.5
    colour = data[..., :3]
    print("sheet used: %.0f %%, mean light %s, highest %.2f" % (100 * painted.mean(), colour[painted].mean(0).round(3), colour[painted].max()))
    colour = np.where(colour > 0.6, 0.6 + 0.4 * np.tanh((colour - 0.6) / 0.4), colour)  # soft shoulder for the shine
    colour[~painted] = colour[painted].mean(0)  # so that the small mip levels do not turn dark at the seams
    colour = colour.reshape(SIZE, 2, SIZE, 2, 3).mean((1, 3))
    dds.save(folder / (NAME + "_diffuse.dds"), to_srgb(colour), "DXT1")


def bake_shadow(phone, table, folder):
    """Look straight down on a white table with the telephone unseen: what is missing of the light is the shadow."""
    scene = bpy.context.scene
    x0, y0, x1, y1 = FIELD
    phone.visible_camera = False
    white = table.data.materials[0].node_tree.nodes["Principled BSDF"]
    white.inputs[0].default_value, white.inputs["Roughness"].default_value = (0.5, 0.5, 0.5, 1), 1
    white.inputs["Specular IOR Level"].default_value = 0
    lens = bpy.data.cameras.new("above")
    lens.type, lens.ortho_scale = "ORTHO", x1 - x0
    cam = bpy.data.objects.new("above", lens)
    cam.location = ((x0 + x1) / 2, (y0 + y1) / 2, 80)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x = scene.render.resolution_y = SHADOW
    scene.cycles.samples, scene.cycles.use_denoising = 256, True
    scene.render.image_settings.file_format, scene.render.image_settings.color_depth = "OPEN_EXR", "32"
    path = folder / "shadow_tmp.exr"
    pictures = []
    for hidden in (False, True):
        phone.hide_render = hidden
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        picture = bpy.data.images.load(str(path))
        pictures.append(np.array(picture.pixels[:]).reshape(SHADOW, SHADOW, 4)[::-1, :, 1])
        bpy.data.images.remove(picture)
    path.unlink()
    phone.hide_render, phone.visible_camera = False, True
    alpha = np.clip(1 - pictures[0] / pictures[1], 0, 1)
    down, across = np.mgrid[0:SHADOW, 0:SHADOW] / (SHADOW - 1)
    rim = np.minimum(np.minimum(across, 1 - across), np.minimum(down, 1 - down))
    alpha = np.clip((alpha - 0.03) * 1.12, 0, 1) * np.clip(rim / 0.10, 0, 1)
    print("shadow at the rim of its square: %.3f" % alpha[rim < 0.005].max())
    out = np.zeros((SHADOW, SHADOW, 4))
    out[..., 3] = 255 * alpha
    dds.save(folder / (NAME + "_shadow_diffuse.dds"), out, "DXT5")


SETTING = """
	meshsettings = {
		name = "%s"
		index = 0
		texture_diffuse = "cwp_desk/%s_diffuse.dds"
		texture_normal = "nonormal.dds"
		texture_specular = "noproperties.dds"
		shader = "%s"
		additional_shader_defines = { "FLATLIGHT" }
	}
"""


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    folder = Path(args[0]) if args else HERE.parent.parent / "gfx/models/papermap/cwp_desk"
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    parts = [housing(), dial(), handset(), cords()]
    only(parts[0])
    for obj in parts:
        obj.select_set(True)
    bpy.ops.object.join()
    phone = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.004, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    phone.data.transform(PLACE)
    table = studio()
    bake(phone, folder)
    bake_shadow(phone, table, folder)

    x0, y0, x1, y1 = FIELD
    mesh = bpy.data.meshes.new("shadow")
    mesh.from_pydata([(x0, y0, 0.045), (x1, y0, 0.045), (x1, y1, 0.045), (x0, y1, 0.045)], [], [(0, 1, 2, 3)])
    for d, uv in zip(mesh.uv_layers.new(name="u0").data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        d.uv = uv
    shadow = bpy.data.objects.new("shadow", mesh)
    bpy.context.scene.collection.objects.link(shadow)
    shapes = [(NAME + "Shape", 0, [phone], [NAME + "_diffuse.dds", "nonormal.dds", "noproperties.dds"], "standard"),
              (NAME + "_shadowShape", 0, [shadow], [NAME + "_shadow_diffuse.dds", "nonormal.dds", "noproperties.dds"], "standard_alpha_blend")]
    pdxblender.export_shapes(folder / (NAME + ".mesh"), shapes, (0.0,))
    text = "# Cold War Project: generated by tools/3d/desk_telephone.py. Takes the place of vanilla's file of the same name.\n\n"
    text += "pdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"cwp_desk/%s.mesh\"\n" % (VANILLA, NAME)
    text += SETTING % (NAME + "Shape", NAME, "standard") + SETTING % (NAME + "_shadowShape", NAME + "_shadow", "standard_alpha_blend")
    text += "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n}\n" % (VANILLA, VANILLA)
    (folder.parent / (VANILLA + ".asset")).write_bytes(text.encode("utf-8"))
    co = np.array([v.co for v in phone.data.vertices])
    print("reach", co.min(0).round(2), co.max(0).round(2))


if __name__ == "__main__":
    main()
