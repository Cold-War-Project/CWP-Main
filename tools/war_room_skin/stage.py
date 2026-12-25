"""Pieces of the skin as real objects: built from outlines and heights, lit by the ring of lamps, photographed
from the front. Needs Blender as a Python module (pip install bpy); everything else of the skin works without it.

    s = Stage(38, 38)                                          # size of the picture in texture pixels
    s.loft(rect(3, 3, 35, 35, 4), [(0, 0), (0, 5), (3, 8)], paint("#272928", 0.3))
    pic = s.shoot()                                            # (h, w, 4), 0 to 1, ready for paint.Tex or dds

The room is the same for every piece: a ring of lamps hangs above and in front of it. Its light comes from
directions, not from places, so an edge looks the same along its whole length and may be stretched or tiled.
Where a picture shows the lamps themselves (window titles), they are objects in the scene and light it.

Coordinates are texture pixels, x to the right, y down, z towards the player. Colours are given as they shall
look on a face that lies flat; edges and slopes come out brighter or darker by themselves.
"""
import contextlib
import math
import os
from collections import namedtuple

import numpy as np

from paint import rgb

EXPOSURE = 0.42
LAMP_TINT = (1.0, 0.955, 0.87)
RING = 62.0             # degrees above the line of sight to the middle of the ring of lamps
SPREAD = (52.0, 17.0)   # half width and half height of the ring as the pieces see it, in degrees


# --- outlines: functions of the inset, always with the same number of points -----------------------
def rect(x0, y0, x1, y1, r=0.0, k=8):
    """Rectangle with round corners. A list of four radii: top right, top left, bottom left, bottom right."""
    radii = [r] * 4 if np.isscalar(r) else list(r)

    def at(o=0.0):
        out = []
        for (cx, cy, sx, sy), a, q in zip(((x1, y0, -1, 1), (x0, y0, 1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)),
                                          (0, 90, 180, 270), radii):
            q = max(q - o, 0.02)
            mx, my = cx + sx * (o + q), cy + sy * (o + q)
            for t in np.radians(np.linspace(a, a + 90, k)):
                out.append((mx + q * math.cos(t), my - q * math.sin(t)))
        return np.array(out)
    return at


def disc(cx, cy, r, k=128):
    t = np.linspace(0, 2 * math.pi, k, endpoint=False)
    return lambda o=0.0: np.stack([cx + max(r - o, 0.02) * np.cos(t), cy - max(r - o, 0.02) * np.sin(t)], 1)


def outline(points):
    """Any closed outline, counterclockwise on the screen. The inset moves every side by the same distance."""
    p = np.array(points, np.float64)
    a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    n1, n2 = (np.stack([v[:, 1], -v[:, 0]], 1) / np.maximum(np.hypot(*v.T), 1e-9)[:, None] for v in (a, b))
    m = n1 + n2
    m /= np.maximum((m * n1).sum(1), 0.2)[:, None]
    return lambda o=0.0: p + m * o


def arch(cx, cy, rx, ry, n=2.0, a0=0.0, a1=360.0, k=240):
    """Points of a superellipse: flat in the middle, round at the ends (n = 2 is an ellipse)."""
    t = np.radians(np.linspace(a0, a1, k))
    r = (np.abs(np.cos(t)) ** n + np.abs(np.sin(t)) ** n) ** (-1 / n)
    return np.stack([cx + rx * r * np.cos(t), cy - ry * r * np.sin(t)], 1)


# --- materials -------------------------------------------------------------------------------------
Material = namedtuple("Material", "color rough metal coat glow grain stretch bump sheen")


def paint(color, rough=0.45, coat=0.0, bump=0.0, grain=3.0, stretch=(1, 1), glow=0.0):
    """Lacquer, bakelite, concrete, glass over a colour. rough: 0.05 mirror, 0.6 dull. coat: clear varnish.
    bump, grain: strength and size in pixels of an uneven surface. glow: lit from inside."""
    return Material(rgb(color), rough, 0, coat, glow, grain, stretch, bump, 0)


def metal(color="#A6A5A0", rough=0.3, bump=0.0, grain=1.5, stretch=(40, 1)):
    """color: of the metal itself, not as it looks lying flat: it shows the dark room."""
    return Material(rgb(color), rough, 1, 0, 0, grain, stretch, bump, 0)


def cloth(color="#17382A", bump=0.35, grain=2.0):
    return Material(rgb(color), 1.0, 0, 0, 0, grain, (1, 1), bump, 0.35)


def light(power=20.0, color=LAMP_TINT):
    return Material(np.array(color, np.float32), 0, 0, 0, power, 0, (1, 1), 0, 0)


# --- light -----------------------------------------------------------------------------------------
def toward(up, side):
    """Direction to a point `up` degrees above and `side` degrees beside the line of sight."""
    u, s = np.radians(up), np.radians(side)
    return np.stack(np.broadcast_arrays(np.sin(s), np.cos(s) * np.sin(u), np.cos(s) * np.cos(u)), -1)


def room(w=1024, h=512, lamps=36, power=90.0, fill=0.55, dark=0.012):
    """What a piece sees when it looks around, as brightness: black walls, the lit ceiling, the lamps."""
    v, u = np.mgrid[0:h, 0:w].astype(np.float32)
    lat, lon = (0.5 - (v + 0.5) / h) * math.pi, ((u + 0.5) / w - 0.5) * 2 * math.pi
    d = np.stack([-np.cos(lat) * np.cos(lon), -np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    away = np.degrees(np.arccos(np.clip(d @ toward(RING, 0), -1, 1)))
    out = dark + fill * np.exp(-np.square(away / 42))
    for t in np.arange(0.5, lamps) * 2 * math.pi / lamps:
        c = d @ toward(RING + SPREAD[1] * math.sin(t), SPREAD[0] * math.cos(t))
        out += power * np.clip((2.1 - np.degrees(np.arccos(np.clip(c, -1, 1)))) / 0.35 + 0.5, 0, 1)
    area = np.cos(lat) * (math.pi / h) * (2 * math.pi / w)
    return out, d, area


_room = None


def lying_flat(rough, coat=0.0):
    """How bright a flat white face gets, and how bright the shine on a flat black one."""
    global _room
    _room = _room or room()
    light_, d, area = _room
    cos = np.maximum(d[..., 2], 0)

    def shine(r):
        a2 = max(r * r, 0.02) ** 2
        half = np.sqrt((1 + cos) / 2)
        spread = a2 / (math.pi * np.square(half * half * (a2 - 1) + 1))
        k = max(r * r, 0.02) / 2
        return float((light_ * area * 0.04 * spread * cos / (cos * (1 - k) + k) / 4 * (cos > 0)).sum())
    s = shine(rough) + coat * shine(0.06)
    return float((light_ * cos * area).sum() / math.pi) * (0.96 - 0.04 * coat), s


def stored(x):
    """Light to picture: soft shoulder, then the curve of a screen."""
    x = np.maximum(x * EXPOSURE, 0)
    x = np.clip(x * (1 + x / 36) / (1 + x), 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)


def amount(c):
    """The light behind a stored value."""
    c = np.asarray(c, np.float64)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    b = 1 - c
    return 18 * (-b + np.sqrt(b * b + c / 9)) / EXPOSURE


# --- the stage -------------------------------------------------------------------------------------
class Stage:
    def __init__(self, w, h, zoom=2, lamps_only=False):
        """zoom: pictures up to 200 pixels are photographed larger and scaled down, for clean thin lines.
        lamps_only: no light but that of the lamps in the scene and a trace of the room."""
        with quiet():
            import bpy
        self.bpy, self.w, self.h, self.zoom, self.known = bpy, w, h, zoom, {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.scene = bpy.context.scene
        s.render.engine, s.cycles.device = "CYCLES", "CPU"
        s.cycles.use_denoising, s.cycles.denoiser = True, "OPENIMAGEDENOISE"
        s.cycles.max_bounces, s.cycles.pixel_filter_type, s.cycles.filter_width = 6, "BLACKMAN_HARRIS", 1.5
        s.cycles.sample_clamp_indirect = 8
        s.render.film_transparent = True
        s.render.resolution_x, s.render.resolution_y = w * zoom, h * zoom
        s.view_settings.view_transform = "Raw"
        cam = bpy.data.cameras.new("eye")
        cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", max(w, h) / 100, 200
        eye = self.add("eye", cam)
        eye.location, s.camera = (w / 200, -h / 200, 100), eye
        self.surround(0.10 if lamps_only else 1.0)

    def surround(self, strength):
        global _room
        _room = _room or room()
        bpy, a = self.bpy, _room[0]
        im = bpy.data.images.new("room", a.shape[1], a.shape[0], float_buffer=True)
        px = np.ones(a.shape + (4,), np.float32)
        px[..., :3] = a[..., None] * np.array(LAMP_TINT, np.float32)
        im.pixels.foreach_set(px[::-1].ravel())
        world = self.scene.world = bpy.data.worlds.new("room")
        world.use_nodes = True
        tree = world.node_tree
        sky = tree.nodes.new("ShaderNodeTexEnvironment")
        sky.image = im
        tree.links.new(sky.outputs[0], tree.nodes["Background"].inputs[0])
        tree.nodes["Background"].inputs[1].default_value = strength

    def add(self, name, data):
        o = self.bpy.data.objects.new(name, data)
        self.scene.collection.objects.link(o)
        return o

    def material(self, m):
        k = tuple(tuple(np.ravel(x)) if isinstance(x, (np.ndarray, tuple)) else x for x in m)
        if k in self.known:
            return self.known[k]
        out = self.known[k] = self.bpy.data.materials.new("m")
        out.use_nodes = True
        tree = out.node_tree
        if m.glow and not m.rough:
            tree.nodes.clear()
            e, o = tree.nodes.new("ShaderNodeEmission"), tree.nodes.new("ShaderNodeOutputMaterial")
            e.inputs[0].default_value, e.inputs[1].default_value = (*map(float, m.color), 1), m.glow
            tree.links.new(e.outputs[0], o.inputs[0])
            return out
        b = tree.nodes["Principled BSDF"].inputs
        if m.metal:
            base = np.where(m.color <= 0.04045, m.color / 12.92, ((m.color + 0.055) / 1.055) ** 2.4)
        else:
            face, shine = lying_flat(m.rough, m.coat)
            base = np.clip((amount(m.color) / np.array(LAMP_TINT) - shine) / face, 0.0005, 0.95)
        b["Base Color"].default_value = (*map(float, base), 1)
        b["Metallic"].default_value, b["Roughness"].default_value = m.metal, m.rough
        b["Coat Weight"].default_value, b["Coat Roughness"].default_value = m.coat, 0.05
        if m.sheen:
            b["Sheen Weight"].default_value, b["Sheen Roughness"].default_value = m.sheen, 0.5
            b["Sheen Tint"].default_value = (*(float(x) for x in np.clip(base * 6, 0, 1)), 1)
        if m.glow:
            b["Emission Color"].default_value = (*map(float, amount(m.color) / max(amount(m.color).max(), 1e-6)), 1)
            b["Emission Strength"].default_value = m.glow
        if m.bump:
            node, link = tree.nodes.new, tree.links.new
            at, scale = node("ShaderNodeTexCoord"), node("ShaderNodeMapping")
            noise, bump = node("ShaderNodeTexNoise"), node("ShaderNodeBump")
            scale.inputs["Scale"].default_value = (100 / m.grain / m.stretch[0], 100 / m.grain / m.stretch[1], 1)
            noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 1, 3
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = m.bump, 0.02
            link(at.outputs["Object"], scale.inputs[0])
            link(scale.outputs[0], noise.inputs["Vector"])
            link(noise.outputs[0], bump.inputs["Height"])
            link(bump.outputs[0], b["Normal"])
        return out

    def mesh(self, points, faces, m, smooth=40):
        """points in texture pixels. smooth: edges flatter than this many degrees are rounded off in the light."""
        me = self.bpy.data.meshes.new("mesh")
        p = np.asarray(points, np.float64) * (0.01, -0.01, 0.01)
        me.from_pydata(p.tolist(), [], faces)
        me.materials.append(self.material(m))
        if smooth:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(smooth))
        return self.add("mesh", me)

    def loft(self, shape, profile, m, cap=True, smooth=40):
        """The basic piece. shape: an outline as a function of the inset. profile: (inset, height) from the foot
        to the middle; the last ring is closed with a flat face, or left open."""
        if cap:     # one more ring keeps the face flat in the light up to its edge
            profile = [*profile, (profile[-1][0] + 0.3, profile[-1][1])]
        rings = [np.c_[shape(o), np.full(len(shape(o)), z)] for o, z in profile]
        n, faces = len(rings[0]), []
        for i in range(len(rings) - 1):
            a, b = i * n, i * n + n
            faces += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
        if cap:
            faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        return self.mesh(np.concatenate(rings), faces, m, smooth)

    def tube(self, points, r, m, closed=False):
        """Round bar along a line of points (x, y, z)."""
        c = self.bpy.data.curves.new("tube", "CURVE")
        c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r / 100, 8
        s = c.splines.new("POLY")
        s.points.add(len(points) - 1)
        for a, p in zip(s.points, points):
            a.co = (p[0] / 100, -p[1] / 100, p[2] / 100, 1)
        s.use_cyclic_u, s.use_smooth = closed, True
        c.materials.append(self.material(m))
        return self.add("tube", c)

    def ball(self, x, y, z, rx, ry, rz, m, k=48):
        """Ellipsoid; half sunk into its ground it is a lens, a bulb or the cap of a round key."""
        a, b = np.meshgrid(np.linspace(0, 2 * math.pi, k, endpoint=False), np.linspace(0, math.pi, k // 2 + 1))
        p = np.stack([x + rx * np.sin(b) * np.cos(a), y + ry * np.sin(b) * np.sin(a), z + rz * np.cos(b)], -1)
        faces = [(i * k + j, i * k + k + j, i * k + k + (j + 1) % k, i * k + (j + 1) % k)
                 for i in range(k // 2) for j in range(k)]
        return self.mesh(p.reshape(-1, 3), faces, m, 180)

    def ground(self, m=None, z=0.0):
        """Endless face under the pieces. Without a material it only takes their shadows."""
        a, w, h = 4000, self.w, self.h
        o = self.mesh([(-a, h + a, z), (w + a, h + a, z), (w + a, -a, z), (-a, -a, z)], [(0, 1, 2, 3)],
                      m or paint("#808080", 1.0), 0)
        o.is_shadow_catcher = m is None
        return o

    def spot(self, x, y, z, w, h, power, at, color=LAMP_TINT):
        """A lit panel of w by h pixels outside the picture that looks at the point `at`."""
        from mathutils import Vector
        d = self.bpy.data.lights.new("spot", "AREA")
        d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", w / 100, h / 100, power, color
        o = self.add("spot", d)
        o.location = (x / 100, -y / 100, z / 100)
        o.rotation_euler = (Vector((at[0] / 100, -at[1] / 100, at[2] / 100)) - o.location).to_track_quat("-Z", "Y").to_euler()
        return o

    def shoot(self, samples=96, raw=False):
        """The picture: stored values with straight alpha. raw: light as numbers, before the curve."""
        s = self.scene
        s.cycles.samples = samples
        path = os.path.join(self.bpy.app.tempdir, "shot.exr")
        f = s.render.image_settings
        f.file_format, f.color_mode, f.color_depth = "OPEN_EXR", "RGBA", "32"
        s.render.filepath = path
        with quiet():
            self.bpy.ops.render.render(write_still=True)
        im = self.bpy.data.images.load(path)
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(self.h, self.zoom, self.w, self.zoom, 4)[::-1, ::-1]
        self.bpy.data.images.remove(im)
        os.remove(path)
        alpha = a[..., 3:]
        c = a[..., :3] / np.maximum(alpha, 1e-4)
        if raw:
            a = np.concatenate([c, alpha], -1)
            return a.mean((1, 3))
        c = stored(c) * alpha
        alpha, c = alpha.mean((1, 3)), c.mean((1, 3))
        return np.concatenate([np.clip(c / np.maximum(alpha, 1e-4), 0, 1), np.clip(alpha, 0, 1)], -1).astype(np.float32)


@contextlib.contextmanager
def quiet():
    """Blender writes to the terminal directly."""
    keep = [os.dup(1), os.dup(2)]
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1), os.dup2(null, 2)
    try:
        yield
    finally:
        for i, k in enumerate(keep):
            os.dup2(k, i + 1)
            os.close(k)
        os.close(null)
