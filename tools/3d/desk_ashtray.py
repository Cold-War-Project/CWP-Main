"""The ashtray on the map table (run inside Blender): what lies there instead of the cigar box.

    blender --background --factory-startup --python tools/3d/desk_ashtray.py -- [OUT_DIR]

When the player zooms far out, the map becomes a sheet of paper on a table with five objects on it.
The game draws those WITHOUT ANY LIGHT ("FLATLIGHT" in pdxmesh.shader: the colour on screen is the
diffuse texture and nothing else), so light, reflections, the look through the glass and the soft
shadow must all be in the texture. This script therefore builds the still life, lights it as vanilla's
objects are lit (a lamp to the upper left, shadows falling to the lower right), and bakes what an eye above the table
sees. The normal and properties textures say nothing and are tiny for that reason.

Written to OUT_DIR (gfx/models/papermap/cwp_desk): the .mesh and four .dds. Written beside that folder:
papermap_cigarbox_01.asset, which has vanilla's file, mesh and entity names and so takes the box's place.

Size: 1 unit is about 14 mm. The cigar box is 16 x 13.9 and 3.5 high, its shadow lies at height 0.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np
from mathutils import Matrix, Vector

import dds
import kit
import look
import pdxblender

NAME = "cwp_desk_ashtray_01"
VANILLA = "papermap_cigarbox_01"
SIZE, SHADOW_SIZE = 1024, 256
SHADOW = (-12.0, -13.0, 26.0)  # left, front and side of the square with the shadow
SAMPLES = 384
TRAY = Vector((-3.9, 0.6, 0))
SEGMENTS = 48
REST = 41  # the column of the rim where the burning cigarette lies
SMOKE = 0.285  # radius of a cigarette
WHITE, CORK, LIPSTICK, ENDS = range(4)  # rows of the cigarette picture
rng = np.random.default_rng(1957)


# ---------------------------------------------------------------- pictures on the things

def picture(name, pixels):
    """A picture for the materials below; pixels has its first row at the top, 0..255."""
    tall, wide = pixels.shape[:2]
    image = bpy.data.images.new(name, wide, tall)
    full = np.ones((tall, wide, 4))
    full[..., :3] = np.clip(pixels[::-1] / 255, 0, 1)
    image.pixels[:] = full.ravel()
    image.pack()
    return image


def blotches(tall, wide, cells):
    """Soft noise, -1 to 1."""
    grid = rng.uniform(-1, 1, (cells + 1, cells + 1))
    y, x = np.linspace(0, cells - 1e-6, tall), np.linspace(0, cells - 1e-6, wide)
    j, i = y.astype(int), x.astype(int)
    fy, fx = (y - j)[:, None], (x - i)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return ((grid[j][:, i] * (1 - fx) + grid[j][:, i + 1] * fx) * (1 - fy)
            + (grid[j + 1][:, i] * (1 - fx) + grid[j + 1][:, i + 1] * fx) * fy)


def paint_cigarettes():
    """Three rows run from the mouth end (left) to the burnt end (right); the fourth has round ends."""
    row, wide = 64, 1024
    art = np.zeros((row * 4, wide, 3))
    x = np.linspace(0, 1, wide)[None, :, None]
    for k in (WHITE, CORK, LIPSTICK):
        band = np.ones((row, wide, 3)) * (226, 220, 204)
        band *= 1 + 0.03 * blotches(row, wide, 14)[..., None]
        band[:, ::9] *= 0.965  # the fine ribs of cigarette paper
        if k != WHITE:
            tip = int(wide * 0.27)
            band[:, :tip] = (190, 128, 66)
            specks = rng.random((row // 2, tip // 3)).repeat(2, 0).repeat(3, 1)[:, :tip]
            band[:, :specks.shape[1]] *= np.where(specks > 0.88, 1.14, np.where(specks < 0.1, 0.8, 1))[..., None]
            band[:, tip - 12:tip - 6] = (188, 152, 78)
        if k == LIPSTICK:
            print_ = np.clip(1.25 - x[..., 0] / 0.12 + 0.5 * blotches(row, wide, 22), 0, 1)[..., None] * 0.8
            band = band * (1 - print_) + np.array((150, 22, 34)) * print_
        burn = np.clip((x[..., 0] - 0.86 + 0.018 * blotches(row, wide, 26)) / 0.07, 0, 1)[..., None]
        band = band * (1 - burn) + np.array((92, 56, 30)) * burn
        char = np.clip((x[..., 0] - 0.93 + 0.012 * blotches(row, wide, 40)) / 0.012, 0, 1)[..., None]
        band = band * (1 - char) + np.array((26, 23, 22)) * (1 + 0.5 * blotches(row, wide, 90)[..., None]) * char
        art[k * row:(k + 1) * row] = band
    grain = rng.random((row, wide))[..., None]
    ends = art[ENDS * row:]
    ends[:, :256] = np.array((205, 190, 158)) * (0.9 + 0.15 * grain[:, :256])  # filter
    ends[:, 256:512] = np.array((118, 74, 36)) * (0.45 + grain[:, 256:512])  # tobacco
    ends[:, 512:768] = np.array((58, 54, 52)) * (0.4 + grain[:, 512:768])  # burnt out
    ends[:, 768:] = (22, 18, 15)  # dark inside of the packet
    return picture("cigarettes", art)


PACK = (3.9, 5.9, 1.5)  # width, length, thickness
ROUND = 2 * (PACK[0] + PACK[2])  # way round the packet, near enough


def paint_packet():
    """The paper of an invented brand without a name: u runs round the packet with the front in the
    middle, v from the bottom of the packet (0) to its top."""
    wide, tall = 1024, 512
    art = np.ones((tall, wide, 3)) * (24, 62, 70)
    x = (np.arange(wide) / wide - 0.5)[None] * ROUND
    y = (1 - np.arange(tall) / tall)[:, None] * PACK[1]
    x, y = np.broadcast_to(x, (tall, wide)), np.broadcast_to(y, (tall, wide))
    cream, rust, gold = (214, 200, 166), (168, 60, 32), (176, 138, 66)
    art[(y > 1.55) & (y < 3.35)] = cream
    for low in (1.42, 3.42):
        art[(y > low) & (y < low + 0.07)] = gold
    lozenge = np.abs(x) / 1.35 + np.abs(y - 2.45) / 0.78
    art[lozenge < 1] = rust
    art[(lozenge < 0.84) & (lozenge > 0.76)] = cream
    for k in range(-1, 2):  # three small lozenges where other makers would put a word
        art[np.abs(x - k * 0.42) / 0.17 + np.abs(y - 2.45) / 0.26 < 1] = cream
    for k in range(9):  # sunbeams over the band
        angle = math.radians(18 * (k + 1))
        away = np.abs(x * math.sin(angle) - (y - 3.55) * math.cos(angle))
        along = x * math.cos(angle) + (y - 3.55) * math.sin(angle)
        art[(away < 0.035) & (along > 0.35) & (along < 1.35) & (y > 3.55)] = gold
    stamp = (np.abs(x + 0.75) < 0.42) & (y > 4.75)  # the tax stamp over the top
    art[stamp] = (150, 166, 178)
    art[stamp & (np.abs(np.abs(x + 0.75) - 0.34) < 0.025)] = (62, 84, 112)
    art[stamp & (np.sin(y * 60) > 0.5) & (np.abs(x + 0.75) < 0.26)] = (92, 114, 138)
    side = np.abs(np.abs(x) - PACK[0] / 2 - PACK[2] / 2) < 0.42
    art[side & (y > 0.6) & (y < 4.9) & (np.sin(y * 30) > 0.72)] = (120, 134, 130)
    crease = np.abs(blotches(tall, wide, 9) + 0.5 * blotches(tall, wide, 23))
    art = art * (1 + 0.07 * blotches(tall, wide, 60)[..., None])
    line = np.clip(1 - crease / 0.018, 0, 1)[..., None] * 0.28  # the paper has been in a pocket
    art = art * (1 - line) + np.array((190, 180, 158)) * line
    rub = np.clip(1 - np.abs(np.abs(x) - PACK[0] / 2 + 0.03) / 0.09 + 0.8 * blotches(tall, wide, 50), 0, 1)[..., None] * 0.45
    art = art * (1 - rub) + np.array((196, 186, 162)) * rub
    return picture("packet", art)


# ---------------------------------------------------------------- materials

def material(name, colour=(0.5, 0.5, 0.5), image=None, rough=0.5, metal=0.0, **more):
    """A material for the bake. An image is laid on by the "paint" coordinates."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value, shader.inputs["Metallic"].default_value = rough, metal
    for key, value in more.items():
        shader.inputs[key.replace("_", " ")].default_value = value
    if image:
        where, texture = nodes.new("ShaderNodeUVMap"), nodes.new("ShaderNodeTexImage")
        where.uv_map, texture.image = "paint", image
        links.new(where.outputs[0], texture.inputs[0])
        links.new(texture.outputs[0], shader.inputs["Base Color"])
    return mat


def bumps(mat, scale, strength, distance=0.05, stretch=(1, 1, 1), colours=None, detail=6):
    """Noise as relief and, with two colours, as colour too."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    where, turn = nodes.new("ShaderNodeUVMap"), nodes.new("ShaderNodeMapping")
    where.uv_map = "paint"
    turn.inputs["Scale"].default_value = stretch
    noise, bump = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, detail
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = strength, distance
    links.new(where.outputs[0], turn.inputs[0])
    links.new(turn.outputs[0], noise.inputs["Vector"])
    links.new(noise.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    if colours:
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.36, 0.64
        for stop, colour in zip(ramp.color_ramp.elements, colours):
            stop.color = (*colour, 1)
        links.new(noise.outputs[0], ramp.inputs[0])
        links.new(ramp.outputs[0], shader.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------- shapes

class Things:
    """Collects faces with a material and with "paint" coordinates."""

    def __init__(self):
        self.verts, self.faces, self.paint, self.slots, self.mats = [], [], [], [], []
        self.place = Matrix()

    def face(self, points, paint, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        start = len(self.verts)
        self.verts += [self.place @ Vector(p) for p in points]
        self.faces.append(range(start, start + len(points)))
        self.paint += paint
        self.slots.append(self.mats.index(mat))

    def skin(self, rings, us, mat, v0=0.0, v1=1.0, closed=True, inside=False):
        """Faces between rings of as many points each; us gives the paint u of the start and end of each step."""
        count = len(rings[0])
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            u0, u1 = us[k]
            for i in range(count if closed else count - 1):
                j = (i + 1) % count
                f, g = v0 + (v1 - v0) * i / count, v0 + (v1 - v0) * (i + 1) / count
                points, paint = [a[i], a[j], b[j], b[i]], [(u0, f), (u0, g), (u1, g), (u1, f)]
                if inside:
                    points, paint = points[::-1], paint[::-1]
                self.face(points, paint, mat)

    def lid(self, ring, mat, centre=(0.5, 0.5), radius=(0.1, 0.1), flip=False):
        n = len(ring)
        paint = [(centre[0] + radius[0] * math.cos(2 * math.pi * i / n), centre[1] + radius[1] * math.sin(2 * math.pi * i / n))
                 for i in range(n)]
        self.face(ring[::-1] if flip else ring, paint[::-1] if flip else paint, mat)

    def object(self, name, sharp=35):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], [list(f) for f in self.faces])
        for mat in self.mats:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.slots)
        layer = mesh.uv_layers.new(name="paint")
        layer.data.foreach_set("uv", np.array(self.paint, float).ravel())
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        choose(obj)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-4)
        bpy.ops.object.mode_set(mode="OBJECT")
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        return obj


def choose(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def tube(path, radii, sides=10):
    """Rings round a line of points. radii: one number, or (across, upright) for something squashed."""
    path = [Vector(p) for p in path]
    rings = []
    for k, p in enumerate(path):
        along = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        across = along.cross(Vector((0, 0, 1))).normalized()
        up = across.cross(along)
        r = radii[k] if isinstance(radii[k], tuple) else (radii[k], radii[k])
        rings.append([p + across * (r[0] * math.cos(a)) - up * (r[1] * math.sin(a))
                      for a in (2 * math.pi * i / sides for i in range(sides))])
    return rings


def cigarette(things, mat, path, radii, us, row, near, far, sides=12):
    """near and far: quarter of the picture's last row for the two ends, None for an end that nobody sees."""
    rings = tube(path, radii, sides)
    high = 1 - row / 4 - 0.02
    things.skin(rings, us, mat, high, high - 0.21)
    for ring, kind, flip in ((rings[0], near, True), (rings[-1], far, False)):
        if kind is not None:
            things.lid(ring, mat, ((kind + 0.5) / 4, 0.125), (0.05, 0.1), flip)


def rounded(width, thick, corner, steps=2, sag=0.0):
    """Outline of a flat box, seen from its end, anticlockwise from the middle of the underside; it stands on 0.
    sag lifts the middle of the upper side, as a full packet bulges."""
    points = [(0.0, 0.0)]
    for cx, cz, start in ((width / 2 - corner, corner, -90), (width / 2 - corner, thick - corner, 0),
                          (corner - width / 2, thick - corner, 90), (corner - width / 2, corner, 180)):
        points += [(cx + corner * math.cos(math.radians(start + 90 * k / steps)),
                    cz + corner * math.sin(math.radians(start + 90 * k / steps))) for k in range(steps + 1)]
        if start == 0:
            points.append((0.0, thick + sag))
    return points


def loft(things, outlines, mat, vs):
    """Skin along y through (y, outline) pairs. Paint: u round the body, v along it."""
    for k, ((y0, a), (y1, b)) in enumerate(zip(outlines, outlines[1:])):
        way = [0.0]
        for p, q in zip(a, a[1:] + a[:1]):
            way.append(way[-1] + math.dist(p, q))
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            u0, u1 = way[i] / way[-1], way[i + 1] / way[-1]
            things.face([(a[i][0], y0, a[i][1]), (b[i][0], y1, b[i][1]), (b[j][0], y1, b[j][1]), (a[j][0], y0, a[j][1])],
                        [(u0, vs[k]), (u0, vs[k + 1]), (u1, vs[k + 1]), (u1, vs[k])], mat)


def end(things, y, outline, mat, front, paint=(0.875, 0.125)):
    ring = [(x, y, z) for x, z in outline]
    things.lid(ring if front else ring[::-1], mat, paint, (0.05, 0.05))


# ---------------------------------------------------------------- the still life

def rest_height(column):
    """How deep the rim is cut at a column: four rests, each as wide as a cigarette."""
    away = (column - REST) % 12
    return 0.62 if away in (0, 1) else 0.12 if away in (2, 11) else 0.0


def ashtray(things, glass):
    """Heavy pressed glass, its outside cut into flutes. Returns the hidden underside, which only the bake needs."""
    # radius, height, depth of the flutes, whether the rests cut into this ring
    profile = [(4.4, 0.0, 0.07, 0), (4.85, 0.5, 0.12, 0), (4.95, 1.7, 0.12, 0), (4.68, 2.2, 0.02, 1), (3.92, 2.2, 0, 1),
               (3.62, 1.85, 0, 1), (3.25, 0.8, 0, 0), (2.75, 0.45, 0, 0)]
    rings = []
    for r, z, flute, cut in profile:
        ring = []
        for k in range(SEGMENTS):
            angle = 2 * math.pi * k / SEGMENTS
            wide = r - (flute if k % 2 else 0)
            low = z - (rest_height(k) * (0.6 if r == 3.62 else 1) if cut else 0)
            ring.append(TRAY + Vector((wide * math.cos(angle), wide * math.sin(angle), low)))
        rings.append(ring)
    things.skin(rings, [(0, 1)] * 7, glass)
    things.lid(rings[-1], glass)
    under = Things()
    under.lid([p.copy() for p in rings[0]], glass, flip=True)
    return under.object("underside")


def ash(things, mat):
    """A bed of ash with a ragged edge, and crumbs."""
    rings, sides = [], 36
    shore = [0.9 + 0.07 * math.sin(3 * a + 1) + 0.06 * math.sin(5 * a) + rng.uniform(-0.03, 0.03)
             for a in (2 * math.pi * k / sides for k in range(sides))]
    for r, z in ((2.95, 0.5), (2.5, 0.62), (1.6, 0.78), (0.7, 0.74)):
        rings.append([TRAY + Vector((q * math.cos(a), q * math.sin(a), z + (rng.uniform(-0.09, 0.12) if r < 2.9 else 0)))
                      for q, a in ((r * shore[k], 2 * math.pi * k / sides) for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            points = [a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]]
            things.face(points, [(p.x, p.y) for p in points], mat)
    things.face(rings[-1], [(p.x, p.y) for p in rings[-1]], mat)
    for _ in range(20):
        angle, r = rng.uniform(0, 6.28), rng.uniform(0.6, 2.6)
        spot, size = TRAY + Vector((r * math.cos(angle), r * math.sin(angle), 0.72)), rng.uniform(0.1, 0.24)
        base = [spot + Vector((size * math.cos(a), size * 0.7 * math.sin(a), 0)) for a in (0.3, 2.2, 4.4)]
        for i in range(3):
            points = [base[i], base[(i + 1) % 3], spot + Vector((0, 0, size * 0.4))]
            things.face(points, [(p.x + p.z, p.y) for p in points], mat)


def stubs(things, mat):
    """Seven stubs: where the mouth end lies, which way it points, its length, how it is crushed."""
    for x, y, z, turn, length, bend, row in ((-2.3, 1.1, 1.0, 12, 1.9, 0.35, CORK), (-0.5, 2.35, 1.0, -48, 1.75, -0.3, LIPSTICK),
                                             (2.25, 0.75, 1.02, 118, 2.0, 0.3, CORK), (-1.05, -2.2, 1.0, 68, 1.6, -0.3, WHITE),
                                             (0.55, -2.3, 1.0, 152, 1.9, 0.3, CORK), (-2.4, -0.55, 1.02, -22, 1.6, 0.25, LIPSTICK),
                                             (-0.95, 0.15, 1.42, 38, 2.1, -0.4, CORK)):
        a = math.radians(turn)
        along, across = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        start = TRAY + Vector((x, y, z))
        path = [start, start + along * length * 0.55, start + along * length * 0.78 + across * bend * 0.35 - Vector((0, 0, 0.04)),
                start + along * length + across * bend - Vector((0, 0, 0.12))]
        used = 0.3 + 0.12 * (length - 1.5)
        cigarette(things, mat, path, [SMOKE, SMOKE, (SMOKE * 1.12, SMOKE * 0.8), (SMOKE * 1.3, SMOKE * 0.55)],
                  [(0.0, used), (used, used + 0.06), (0.84, 0.99)], row, 0 if row != WHITE else 1, 2)


def burning(things, paper, cinder, glow):
    """The cigarette in the rest, burning low, with its ash still on."""
    a = 2 * math.pi * (REST + 0.5) / SEGMENTS
    out = Vector((math.cos(a), math.sin(a), 0))
    at = lambda r, drop=0.0: TRAY + out * r + Vector((0, 0, 1.58 + SMOKE + (r - 4.3) * 0.17 - drop))
    cigarette(things, paper, [at(6.9), at(5.3), at(2.75), at(2.4)], [SMOKE] * 4, [(0, 0.27), (0.27, 0.85), (0.85, 0.94)], CORK, 0, None, 12)
    ring = tube([at(2.4), at(2.27)], [SMOKE * 1.01, SMOKE * 0.98], 12)
    things.skin(ring, [(0, 0.2)], glow)
    ash_path = [at(2.27), at(1.95, 0.0), at(1.6, 0.03), at(1.3, 0.1)]
    rings = tube(ash_path, [SMOKE * 0.98, SMOKE * 0.93, SMOKE * 0.97, SMOKE * 0.72], 12)
    for ring in rings[1:]:
        for p in ring:
            p += Vector(rng.uniform(-0.02, 0.02, 3))
    things.skin(rings, [(0, 0.35), (0.35, 0.7), (0.7, 1)], cinder)
    things.lid(rings[-1], cinder)


def packet(things, paper, foil, smokes):
    """Soft packet on its back, torn open at the end near the viewer; +y is its bottom, so v runs down from there."""
    things.place = Matrix.Translation((5.5, 3.75, 0)) @ Matrix.Rotation(math.radians(-17), 4, "Z")
    w, length, t = PACK
    shapes = [(-length / 2, rounded(w * 1.0, t * 0.98, 0.3, 2, 0.05)), (-length / 6, rounded(w, t, 0.26, 2, 0.13)),
              (length / 4, rounded(w * 0.99, t, 0.22, 2, 0.1)), (length / 2 - 0.12, rounded(w * 0.98, t * 0.97, 0.2, 2, 0.02)),
              (length / 2, rounded(w * 0.93, t * 0.84, 0.18, 2, 0.0))]
    ring = rounded(w * 0.965, t * 0.94, 0.27, 2, 0.05)
    loft(things, [(-length / 2, ring), *shapes], paper, [1.0, 1.0, 2 / 3, 0.25, 0.02, 0.0])  # first the edge of the paper, in to the foil
    end(things, length / 2, shapes[-1][1], paper, False, (0.02, 0.1))
    # The torn foil: a ring a little smaller than the paper, drawn out into rags of uneven length; seen from both sides.
    low = -length / 2
    # The outline has fifteen points; the ones over the middle of the front are torn furthest back.
    rags = [0.35 + 0.28 * math.sin(k * 2.4) + rng.uniform(-0.1, 0.1) for k in range(len(ring))]
    for k in range(len(ring)):
        j = (k + 1) % len(ring)
        (x0, z0), (x1, z1) = ring[k], ring[j]
        mid = ((x0 + x1) / 2, low - (rags[k] + rags[j]) / 2 + 0.22 * (-1) ** k, (z0 + z1) / 2)
        rag = [(x0, low + 0.02, z0), (x0, low - rags[k], z0), mid, (x1, low - rags[j], z1), (x1, low + 0.02, z1)]
        flat = [(p[0] * 0.5 + p[2], p[1]) for p in rag]
        things.face(rag[::-1], flat[::-1], foil)
        inner = [(x * 0.998, y, 0.003 + z * 0.996) for x, y, z in rag]  # so close that no gap shows
        things.face(inner, flat, foil)
    end(things, low - 0.02, ring, smokes, True)
    for x, z, beyond in ((-1.25, 0.98, 0.55), (-0.62, 1.02, 1.55), (0.02, 1.0, 0.5), (0.66, 1.02, 0.95), (1.27, 0.98, 0.42), (0.35, 0.42, 0.6), (-0.95, 0.42, 0.5)):
        lean = 0.12 if beyond > 1 else 0.0
        cigarette(things, smokes, [(x - lean, low - beyond, z), (x, low + 0.02, z)], [SMOKE, SMOKE], [(0, beyond / 5.7)], CORK, 0, None)
    things.place = Matrix()


def lighter(things, steel, bright, dark):
    """Petrol lighter on its flat side, lid thrown open."""
    base = Matrix.Translation((6.2, -4.7, 0)) @ Matrix.Rotation(math.radians(31), 4, "Z")
    w, t = 2.65, 0.95

    def shell(far, near, back):
        shapes = [(far, rounded(w * 0.93, t * 0.86, 0.26, 3)), (far + 0.07 * near, rounded(w, t, 0.28, 3)), (back, rounded(w, t, 0.28, 3))]
        order = shapes if near > 0 else shapes[::-1]
        loft(things, order, steel, [y for y, _ in order])
        end(things, far, shapes[0][1], steel, near > 0)
        return shapes[-1][1]

    things.place = base
    rim = shell(-1.6, 1, 1.25)
    end(things, 1.25, rim, dark, False)
    lift = lambda outline, up: [(x, z + up) for x, z in outline]
    core = lift(rounded(w * 0.9, t * 0.8, 0.2, 2), t * 0.1)
    loft(things, [(1.2, core), (1.42, core)], bright, [0, 0.2])
    end(things, 1.42, core, bright, False, (0.5, 0.5))
    # Chimney with its wind holes, and the wheel beside it.
    chimney = [(x - 0.25, z) for x, z in lift(rounded(1.15, 0.62, 0.2, 2), 0.16)]
    loft(things, [(1.42, chimney), (2.3, chimney)], bright, [0, 0.9])
    end(things, 2.3, chimney, dark, False)
    for hx in (-0.6, -0.25, 0.1):
        for hy in (1.67, 2.03):
            things.lid([(hx + 0.105 * math.cos(a), hy + 0.105 * math.sin(a), 0.785) for a in (2 * math.pi * k / 8 for k in range(8))], dark)
    hub = lambda r, z, teeth: [(0.72 + (r - (0.06 if k % 2 and teeth else 0)) * math.cos(a), 1.86 + (r - (0.06 if k % 2 and teeth else 0)) * math.sin(a), z)
                               for k, a in ((k, 2 * math.pi * k / 28) for k in range(28))]
    wheel = [hub(0.42, 0.28, True), hub(0.42, 0.68, True), hub(0.3, 0.68, False), hub(0.26, 0.62, False)]
    things.skin(wheel, [(0, 0.3), (0.3, 0.4), (0.4, 0.5)], bright)
    things.lid(wheel[-1], bright)
    things.lid([(0.72 + 0.1 * math.cos(a), 1.86 + 0.1 * math.sin(a), 0.625) for a in (2 * math.pi * k / 8 for k in range(8))], dark)
    # The lid turns about the edge of the case, in the plane of the table.
    hinge = Matrix.Translation((-w / 2 - 0.02, 1.27, 0))
    things.place = base @ hinge @ Matrix.Rotation(math.radians(118), 4, "Z") @ hinge.inverted()
    rim = shell(2.85, -1, 1.29)
    end(things, 1.29, rim, dark, True)
    things.place = base @ hinge
    pin = [[(0.09 * math.cos(a), y, 0.5 + 0.09 * math.sin(a)) for a in (2 * math.pi * k / 6 for k in range(6))] for y in (-0.5, 0.2)]
    things.skin(pin[::-1], [(0, 0.5)], bright)
    things.lid(pin[0], bright)
    things.lid(pin[1], bright, flip=True)
    things.place = Matrix()


def match(things, wood, dark):
    """A spent match on the table."""
    a, b = Vector((-0.9, -6.05, 0.09)), Vector((1.7, -6.75, 0.09))
    knee = a.lerp(b, 0.72)
    for path, mat, size in (([a, knee], wood, 0.085), ([knee, b, b + (b - a) * 0.05 + Vector((0, 0.05, 0.04))], dark, 0.09)):
        rings = tube(path, [size] * len(path), 5)
        things.skin(rings, [(0, 1)] * (len(path) - 1), mat)
        things.lid(rings[-1], mat)
    things.lid(tube([a, knee], [0.085] * 2, 5)[0], wood, flip=True)


def still_life():
    smokes = bumps(material("cigarette", image=paint_cigarettes(), rough=0.75), 40, 0.15, 0.02)
    glass = material("glass", (0.86, 0.5, 0.17), rough=0.03, Transmission_Weight=1.0, IOR=1.5)
    grey = bumps(material("ash", rough=1), 1.7, 1.0, 0.16, colours=((0.09, 0.085, 0.08), (0.4, 0.385, 0.365)), detail=12)
    cinder = bumps(material("cinder", rough=1), 9, 0.8, 0.05, (1, 2, 1), ((0.1, 0.095, 0.09), (0.5, 0.48, 0.46)))
    glow = material("glow", (0.03, 0.01, 0.005), rough=1, Emission_Color=(1.0, 0.16, 0.02, 1), Emission_Strength=0.75)
    foil = bumps(material("foil", (0.75, 0.74, 0.7), rough=0.28, metal=1), 5, 0.5, 0.06)
    paper = bumps(material("packet", image=paint_packet(), rough=0.38), 16, 0.25, 0.04)
    steel = bumps(material("steel", (0.62, 0.62, 0.6), rough=0.3, metal=1), 6, 0.12, 0.02, (1.5, 30, 1))
    bright = material("bright", (0.5, 0.47, 0.4), rough=0.25, metal=1)
    dark = material("dark", (0.015, 0.013, 0.012), rough=0.8)
    wood = bumps(material("wood", rough=0.8), 8, 0.2, 0.02, (1, 6, 1), ((0.42, 0.28, 0.14), (0.62, 0.45, 0.26)))
    things = Things()
    under = ashtray(things, glass)
    ash(things, grey)
    stubs(things, smokes)
    burning(things, smokes, cinder, glow)
    packet(things, paper, foil, smokes)
    lighter(things, steel, bright, dark)
    match(things, wood, dark)
    return things.object(NAME), under


# ---------------------------------------------------------------- light and bake

def lamp(name, spot, aim, size, power, colour):
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.energy, data.color = "DISK", size, power, colour
    obj = bpy.data.objects.new(name, data)
    obj.location = spot
    obj.rotation_euler = (Vector(aim) - Vector(spot)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(obj)


def light_table(scene):
    """The table, a lamp to the upper left as for the other things on the table, and a dim room for the metal and glass to reflect."""
    left, front, side = SHADOW
    mesh = bpy.data.meshes.new("table")
    far = 60
    mesh.from_pydata([(-far, -far, -0.01), (far, -far, -0.01), (far, far, -0.01), (-far, far, -0.01)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="u0")
    for loop, corner in zip(mesh.loops, layer.data):
        x, y, _ = mesh.vertices[loop.vertex_index].co
        corner.uv = (x - left) / side, (y - front) / side
    table = bpy.data.objects.new("table", mesh)
    scene.collection.objects.link(table)
    mesh.materials.append(material("table", (0.52, 0.45, 0.33), rough=0.9))
    lamp("lamp", (-28, 30, 46), (0, 0, 0), 15, 34000, (1.0, 0.93, 0.8))
    lamp("window", (-14, 48, 26), (0, 0, 0), 22, 9000, (0.75, 0.87, 1.0))
    world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.185, 0.165, 1)
    scene.world = world
    camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))  # what glass and metal show depends on it
    camera.location = (0, -22, 80)
    camera.rotation_euler = (-camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(camera)
    scene.camera = camera
    return table


def bake(obj, size, samples, view="ACTIVE_CAMERA"):
    """Light arriving at the eye from every spot of obj, linear, first row at the top."""
    image = bpy.data.images.new("bake", size, size, float_buffer=True, is_data=True)
    for slot in obj.material_slots:
        nodes = slot.material.node_tree.nodes
        target = nodes.new("ShaderNodeTexImage")
        target.image = image
        for node in nodes:
            node.select = False
        target.select, nodes.active = True, target
    choose(obj)
    scene = bpy.context.scene
    scene.cycles.samples = samples
    scene.render.bake.view_from = view
    bpy.ops.object.bake(type="COMBINED", margin=6, margin_type="EXTEND")
    return np.array(image.pixels[:]).reshape(size, size, 4)[::-1, :, :3]


def screen(linear):
    """Linear light to the 0..255 of the texture. The highlights bend over instead of breaking off."""
    bright = np.where(linear > 0.5, 0.5 + 0.35 * np.tanh((linear - 0.5) / 0.35), np.maximum(linear, 0))
    return 255 * np.where(bright < 0.0031308, 12.92 * bright, 1.055 * np.maximum(bright, 1e-6) ** (1 / 2.4) - 0.055)


def unwrap(obj):
    """Every face gets its own place on the sheet, for the light differs everywhere."""
    layer = obj.data.uv_layers.new(name="u0")
    obj.data.uv_layers.active = layer
    choose(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.4)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.006)
    bpy.ops.object.mode_set(mode="OBJECT")


ASSET = """# Cold War Project: generated by tools/3d/desk_ashtray.py. Takes the place of vanilla's file of the same name.

pdxmesh = {{
	name = "{vanilla}_mesh"
	file = "cwp_desk/{name}.mesh"

	meshsettings = {{
		name = "{name}Shape"
		index = 0
		texture_diffuse = "cwp_desk/{name}_diffuse.dds"
		texture_normal = "cwp_desk/{name}_normal.dds"
		texture_specular = "cwp_desk/{name}_properties.dds"
		shader = "standard"
		additional_shader_defines = {{ "FLATLIGHT" }}
	}}

	meshsettings = {{
		name = "{name}_shadowShape"
		index = 0
		texture_diffuse = "cwp_desk/{name}_shadow_diffuse.dds"
		texture_normal = "cwp_desk/{name}_normal.dds"
		texture_specular = "cwp_desk/{name}_properties.dds"
		shader = "standard_alpha_blend"
		additional_shader_defines = {{ "FLATLIGHT" }}
	}}
}}

entity = {{
	name = "{vanilla}_entity"
	pdxmesh = "{vanilla}_mesh"
}}
"""


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/papermap/cwp_desk"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    look.graphics_card(scene)
    scene.cycles.caustics_refractive = scene.cycles.caustics_reflective = True
    scene.cycles.sample_clamp_indirect = 4
    table = light_table(scene)
    obj, under = still_life()
    unwrap(obj)
    dds.save(out / (NAME + "_diffuse.dds"), screen(bake(obj, SIZE, SAMPLES)), "DXT1")

    # The shadow is what the table loses when the things lie on it.
    with_things = bake(table, SHADOW_SIZE, SAMPLES, "ABOVE_SURFACE")
    obj.hide_render = under.hide_render = True
    without = bake(table, SHADOW_SIZE, SAMPLES, "ABOVE_SURFACE")
    shadow = np.zeros((SHADOW_SIZE, SHADOW_SIZE, 4))
    lost = 1 - with_things.mean(2) / without.mean(2)
    edge = np.minimum(np.arange(SHADOW_SIZE), np.arange(SHADOW_SIZE)[::-1]) / 24
    fade = np.clip(np.minimum(edge[:, None], edge[None]), 0, 1)
    shadow[..., 3] = 255 * np.clip((lost - 0.03) * 0.9, 0, 0.92) * fade
    dds.save(out / (NAME + "_shadow_diffuse.dds"), shadow, "DXT5")
    dds.save(out / (NAME + "_normal.dds"), np.ones((16, 16, 4)) * (127, 127, 0, 127), "DXT5")
    dds.save(out / (NAME + "_properties.dds"), np.ones((16, 16, 4)) * (0, 0, 0, 220), "DXT5")

    left, front, side = SHADOW
    mesh = bpy.data.meshes.new("shadow")
    mesh.from_pydata([(left, front, 0), (left + side, front, 0), (left + side, front + side, 0), (left, front + side, 0)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="u0")
    for corner, uv in zip(layer.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        corner.uv = uv
    plane = bpy.data.objects.new("shadow", mesh)
    scene.collection.objects.link(plane)
    files = [NAME + end_ for end_ in ("_diffuse.dds", "_normal.dds", "_properties.dds")]
    pdxblender.export_shapes(out / (NAME + ".mesh"), [
        (NAME + "Shape", 0, [obj], files, "standard"),
        (NAME + "_shadowShape", 0, [plane], [NAME + "_shadow_diffuse.dds", *files[1:]], "standard_alpha_blend")], [0.0])
    (out.parent / (VANILLA + ".asset")).write_bytes(ASSET.format(name=NAME, vanilla=VANILLA).encode("utf-8"))
    low, high = np.array(obj.bound_box).min(0), np.array(obj.bound_box).max(0)
    print("reach %s to %s" % (np.round(low, 2), np.round(high, 2)))


if __name__ == "__main__":
    main()
