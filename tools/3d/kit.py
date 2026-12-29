"""Shared parts for the building scripts in this folder (run inside Blender).

Space: x right, y back, z up, in game units; the front of a building faces -y. The map
scatters buildings on a grid whose cell is 1 x 1.

Textures are trim sheets. A `Sheet` is a square texture cut into full-width horizontal
strips; every strip must tile left to right, so a wall of any length can repeat it. A wall
is built one storey at a time, because strips do not tile from top to bottom.
"""
import importlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

import dds
import pdxblender

NIGHT = 0.5  # the painters' light values, brought down to vanilla's: lit windows there average about 50 of 255


class Sheet:
    """A diffuse, properties, night-light and height texture painted strip by strip."""

    def __init__(self, size=512, seed=1):
        self.size = size
        self.colour = np.full((size, size, 3), 110.0)
        self.props = np.zeros((size, size, 4))
        self.props[:] = (0, 105, 0, 175)
        self.light = np.zeros((size, size))
        self.height = np.zeros((size, size))
        self.strips = {}
        self.rng = np.random.default_rng(seed)
        self._next = 0

    def strip(self, name, pixels, colour, rough=175, spec=105, metal=0, grain=0.03):
        """Reserve the next strip and fill it. Returns a Strip to paint on."""
        if self._next + pixels > self.size:
            raise ValueError("sheet is full at strip %r" % name)
        self.strips[name] = (self._next, pixels)
        strip = Strip(self, self._next, pixels)
        self._next += pixels
        strip.rect(0, 0, 1, 1, colour, rough, spec, metal)
        noise = self.rng.normal(0, grain, (pixels, self.size))
        strip.colour *= (1 + noise)[..., None]
        return strip

    def uv(self, name, s, t):
        """s counts repeats of the strip, t runs from 0 (top) to 1 (bottom)."""
        top, pixels = self.strips[name]
        return s, 1 - (top + 1 + t * (pixels - 2)) / self.size

    def save(self, folder, name):
        folder = Path(folder)
        dds.save(folder / (name + "_diffuse.dds"), self.colour, "DXT1")
        dds.save(folder / (name + "_properties.dds"), self.props, "DXT5")
        slope_u = (np.roll(self.height, -1, 1) - np.roll(self.height, 1, 1)) / 2
        slope_v = np.gradient(self.height, axis=0)
        length = np.sqrt(slope_u ** 2 + slope_v ** 2 + 1)
        normal = np.zeros((self.size, self.size, 4))
        normal[..., 0] = normal[..., 1] = 127.5 - 127.5 * slope_u / length
        normal[..., 3] = 127.5 + 127.5 * slope_v / length
        normal[..., 2] = self.light * NIGHT
        dds.save(folder / (name + "_normal.dds"), normal, "DXT5")


class Strip:
    """Paints one strip. s and t run 0..1 across and down it."""

    def __init__(self, sheet, top, pixels):
        self.sheet = sheet
        view = slice(top, top + pixels)
        self.colour, self.props = sheet.colour[view], sheet.props[view]
        self.light, self.height = sheet.light[view], sheet.height[view]
        self.pixels = pixels

    def _box(self, s0, t0, s1, t1):
        w, h = self.sheet.size, self.pixels
        x0, x1 = int(round(s0 * w)), max(int(round(s1 * w)), int(round(s0 * w)) + 1)
        y0, y1 = int(round(t0 * h)), max(int(round(t1 * h)), int(round(t0 * h)) + 1)
        return slice(max(y0, 0), min(y1, h)), slice(max(x0, 0), min(x1, w))

    def rect(self, s0, t0, s1, t1, colour, rough=None, spec=None, metal=None, light=None, height=None):
        """Fill a rectangle. height is in texels: below 0 is sunk, above 0 stands out."""
        box = self._box(s0, t0, s1, t1)
        self.colour[box] = colour
        for channel, value in ((3, rough), (1, spec), (2, metal)):
            if value is not None:
                self.props[box + (channel,)] = value
        if light is not None:
            self.light[box] = light
        if height is not None:
            self.height[box] = height

    def shade(self, s0, t0, s1, t1, factor):
        self.colour[self._box(s0, t0, s1, t1)] *= factor

    def window(self, s0, t0, s1, t1, frame=(150, 148, 140), panes=2, lit=0.6, glass=(38, 46, 54), edge=0.012):
        """Glazed opening, sunk into the wall. lit is the chance that it shines at night."""
        light = 170 if self.sheet.rng.random() < lit else 0
        self.rect(s0, t0, s1, t1, frame, 150, 105, 0, 0, -1)
        tall = edge * self.sheet.size / self.pixels
        width = (s1 - s0 - edge * (panes + 1)) / panes
        for k in range(panes):
            left = s0 + edge + k * (width + edge)
            tone = self.sheet.rng.uniform(0.8, 1.25)
            self.rect(left, t0 + tall, left + width, t1 - tall, np.array(glass) * tone, 45, 130, 0, light, -2)
        self.shade(s0, t1, s1, min(t1 + tall * 1.5, 1), 0.8)  # dirt and shadow under the sill


class Part:
    """Collects faces with uvs, then becomes a Blender object."""

    def __init__(self, sheet):
        self.sheet = sheet
        self.verts, self.faces, self.uvs = [], [], []

    def face(self, points, uvs):
        base = len(self.verts)
        self.verts.extend(tuple(p) for p in points)
        self.faces.append(tuple(range(base, base + len(points))))
        self.uvs.extend(uvs)

    def quad(self, points, strip, repeat=1.0, offset=0.0, rows=(0.0, 1.0)):
        """Points anticlockwise seen from outside, starting bottom left."""
        t0, t1 = rows
        uv = self.sheet.uv
        self.face(points, [uv(strip, offset, t1), uv(strip, offset + repeat, t1),
                           uv(strip, offset + repeat, t0), uv(strip, offset, t0)])

    def wall(self, a, b, z0, z1, strip, repeat=1.0, storeys=1, offset=0.0, shift=0.0):
        """Upright wall from a to b, seen from outside with a on the left. shift moves the strip
        along on every storey, so that lit windows do not stand in columns."""
        step = (z1 - z0) / storeys
        for i in range(storeys):
            low, high = z0 + i * step, z0 + (i + 1) * step
            self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, repeat, offset + i * shift)

    def block(self, x0, y0, x1, y1, z0, z1, front, side=None, back=None, top=None,
              front_repeat=1.0, side_repeat=1.0, storeys=1, top_repeat=1.0, shift=0.0):
        """Box with walls of the named strips and a flat top. Leave top out for no lid. shift works
        as in wall(), on the front strip only."""
        side, back = side or front, back or front
        self.wall((x0, y0), (x1, y0), z0, z1, front, front_repeat, storeys, shift=shift)
        self.wall((x1, y0), (x1, y1), z0, z1, side, side_repeat, storeys, shift=shift if side == front else 0)
        self.wall((x1, y1), (x0, y1), z0, z1, back, front_repeat, storeys, shift=shift if back == front else 0)
        self.wall((x0, y1), (x0, y0), z0, z1, side, side_repeat, storeys, shift=shift if side == front else 0)
        if top:
            self.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, top_repeat)

    def cylinder(self, x, y, z0, z1, r0, r1, sides, strip, repeat=1.0, cap=None, rows=1):
        """Upright round body with radius r0 below and r1 above (chimneys, tanks, masts)."""
        for i in range(rows):
            f0, f1 = i / rows, (i + 1) / rows
            zs = (z0 + (z1 - z0) * f0, z0 + (z1 - z0) * f1)
            rs = (r0 + (r1 - r0) * f0, r0 + (r1 - r0) * f1)
            for k in range(sides):
                a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
                ring = [(x + r * math.cos(a), y + r * math.sin(a), z)
                        for r, z, a in ((rs[0], zs[0], a0), (rs[0], zs[0], a1), (rs[1], zs[1], a1), (rs[1], zs[1], a0))]
                self.quad(ring, strip, repeat / sides, k * repeat / sides)
        if cap:
            self.face([(x + r1 * math.cos(2 * math.pi * k / sides), y + r1 * math.sin(2 * math.pi * k / sides), z1)
                       for k in range(sides)],
                      [self.sheet.uv(cap, 0.5 + 0.1 * math.cos(2 * math.pi * k / sides),
                                     0.5 + 0.4 * math.sin(2 * math.pi * k / sides)) for k in range(sides)])

    def beam(self, a, b, width, strip, repeat=1.0):
        """Square bar between two points (crane legs and jibs, masts, pipes)."""
        a, b = np.array(a, float), np.array(b, float)
        along = (b - a) / np.linalg.norm(b - a)
        guide = np.array([0, 0, 1.0]) if abs(along[2]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(along, guide)
        u *= width / 2 / np.linalg.norm(u)
        v = np.cross(along, u)
        ring = [u + v, v - u, -u - v, u - v]
        for k in range(4):
            c, d = ring[k], ring[(k + 1) % 4]
            self.quad([a + c, a + d, b + d, b + c], strip, repeat)

    def finish(self, name, sharp=40):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        layer = mesh.uv_layers.new(name="u0")
        for loop, uv in zip(layer.data, self.uvs):
            loop.uv = uv
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-5)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)
        split_ground(mesh)
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        return obj


GROUND_STEP = 0.25
GROUND_LIFT = 0.018  # the ground decals are drawn at 0.01 (world) and 0.02 (local); paving must clear both


def split_ground(mesh, step=GROUND_STEP, height=0.08, lift=GROUND_LIFT):
    """Raise all that stands above ground by lift, then cut low, flat faces along a common grid.

    PDX_MESH_SNAP_VERTICES_TO_TERRAIN lifts every vertex to the terrain below it, so a large flat
    face only follows the ground at its corners: hills poke through it, and paving laid over it
    sinks into it. Cutting all layers along the same lines keeps them on the ground and in order.
    """
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for v in bm.verts:
        if v.co.z > -0.02:
            v.co.z += lift
    bm.normal_update()
    for axis in (0, 1):
        normal = tuple(1.0 if i == axis else 0.0 for i in range(3))
        values = [v.co[axis] for v in bm.verts]
        for k in range(math.ceil(min(values) / step), math.floor(max(values) / step) + 1):
            faces = []
            for f in bm.faces:
                if abs(f.normal.z) > 0.95 and max(v.co.z for v in f.verts) < height:
                    side = [v.co[axis] - k * step for v in f.verts]
                    if min(side) < -1e-4 and max(side) > 1e-4:
                        faces.append(f)
            if faces:
                parts = {e for f in faces for e in f.edges} | {v for f in faces for v in f.verts}
                bmesh.ops.bisect_plane(bm, geom=faces + list(parts), dist=1e-5,
                                       plane_co=tuple(k * step * n for n in normal), plane_no=normal)
    bm.to_mesh(mesh)
    bm.free()


GROUND_CELL = None  # widest cell of a decal; for footprints over two cells, where one square would cut through a hill


def ground(name, half, z):
    """Flat square for a decal, with the whole texture on it."""
    n = max(round(2 * half / GROUND_CELL), 1) if GROUND_CELL else 1
    line = [-half + 2 * half * k / n for k in range(n + 1)]
    rows = [line if j % 2 == 0 else line[::-1] for j in range(n + 1)]  # back and forth, so one cell keeps its old corners
    at = lambda i, j: j * (n + 1) + (i if j % 2 == 0 else n - i)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, y, z) for y, row in zip(line, rows) for x in row], [],
                     [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for j in range(n) for i in range(n)])
    layer = mesh.uv_layers.new(name="u0")
    for loop, uv in zip(mesh.loops, layer.data):
        x, y, _ = mesh.vertices[loop.vertex_index].co
        uv.uv = round((x / half + 1) / 2, 6), round((y / half + 1) / 2, 6)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# Vanilla decal textures, used by file name; none of them is copied into the mod.
WORLD_DECAL = "european_city_worlddecal"  # worn city ground that fades into the terrain
YARDS = {"home": "decal_urban_residential_01", "factory": "m_localdecal_factory_01"}

SETTING = """
	meshsettings = {{
		name = "{shape}"
		index = 0
		texture_diffuse = "{texture}_diffuse.dds"
		texture_normal = "{texture}_normal.dds"
		texture_specular = "{texture}_properties.dds"
{shading}
	}}
"""
BUILDING = """		shader = "standard"
		additional_shader_defines = { "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" "EMISSIVE_NIGHT" "EMISSIVE_NIGHT_RANDOM" "SOL_VISUALS" "HUB_BUILDING" }
		shader_file = "gfx/FX/pdxmesh.shader\""""
LOCAL = """		shader = "decal_local"
		shader_file = "gfx/FX/pdxmesh_decal.shader"
		subpass = "LocalDecals\""""
WORLD = """		texture = { file = "worlddecal_mask_01.dds" index = 3 }
		shader = "decal_world"
		shader_file = "gfx/FX/pdxmesh_decal.shader"
		subpass = "Decals\""""


def publish(folder, name, texture, lods, percent=(0.0, 12.0, 6.0), yard=None, yard_half=0.5, world_half=0.75,
            locators=None, attach=None, source=""):
    """Write <name>.mesh and <name>.asset.

    lods     one list of Blender objects per level of detail, finest first
    texture  base name given to Sheet.save; several meshes may share it
    yard     key of YARDS, or None for no ground of its own
    locators {name: (x, y, z)} in Blender space
    attach   {locator name: entity name}, for example smoke on a chimney
    """
    folder = Path(folder)
    shapes, settings = [], []
    for level, objects in enumerate(lods):
        parts = [("mesh", objects, texture, BUILDING)]
        if yard:
            parts.append(("decal", [ground("yard", yard_half, 0.004)], YARDS[yard], LOCAL))
        if world_half:
            parts.append(("worlddecal", [ground("world", world_half, 0.0)], WORLD_DECAL, WORLD))
        for label, members, texture_name, shading in parts:
            shape = "%s_LOD_%d_%sShape" % (name, level, label)
            shader = {"mesh": "standard", "decal": "decal_local", "worlddecal": "decal_world"}[label]
            files = ["%s_%s.dds" % (texture_name, end) for end in ("diffuse", "normal", "properties")]
            shapes.append((shape, level, members, files, shader))
            settings.append(SETTING.format(shape=shape, texture=texture_name, shading=shading))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent[:len(lods)], locators)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent[:len(lods)]) if i)
    text = "# Cold War Project: generated by tools/3d/%s\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (source, name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" if levels else ""
    text += "".join(settings) + "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n" % (name, name)
    if attach:
        text += "\n" + "".join("\tattach = { %s = \"%s\" }\n" % pair for pair in attach.items())
    (folder / (name + ".asset")).write_bytes((text + "}\n").encode("utf-8"))


def start():
    """Empty scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def model(name):
    """The build function in models/<name>.py. Every model has its own file, so that several can be worked on at once."""
    return lambda *args: importlib.import_module("models." + name).build(*args)


def wanted(name):
    """Names given after the output folder limit the run to these models."""
    names = sys.argv[sys.argv.index("--") + 2:] if "--" in sys.argv else []
    return not names or name in names
