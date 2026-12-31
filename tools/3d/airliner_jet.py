"""Build the four-engined jet airliner of the late 1950s and 1960s flown on the map's air routes.

    blender --background --factory-startup --python tools/3d/airliner_jet.py -- [OUT_DIR]

Original model and textures, made by this script. The shape is a generic swept-wing
narrow-body of the period; the liveries belong to no airline. Default OUT_DIR is the mod's
gfx/models/infrastructure/planes.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import dds
import kit
import pdxblender

NAME = "cwp_airliner_jet_01"
SKIN = "cwp_airliner_01"  # textures, shared with airliner_prop.py
SIZE = 1024
LENGTH = 3.0

# Fuselage sections: share of length from the nose, half width, height of the widest line, reach above and below it.
HULL = [(0.0, 0.011, -0.030, 0.011, 0.011), (0.005, 0.030, -0.030, 0.029, 0.030), (0.014, 0.049, -0.028, 0.046, 0.046),
        (0.030, 0.075, -0.022, 0.064, 0.068), (0.052, 0.098, -0.014, 0.098, 0.088), (0.085, 0.119, -0.005, 0.120, 0.113),
        (0.13, 0.133, 0.0, 0.133, 0.133), (0.18, 0.136, 0.0, 0.136, 0.136), (0.50, 0.136, 0.0, 0.136, 0.136),
        (0.62, 0.136, 0.0, 0.136, 0.136), (0.69, 0.130, 0.004, 0.130, 0.129), (0.76, 0.114, 0.015, 0.114, 0.113),
        (0.83, 0.091, 0.029, 0.091, 0.090), (0.90, 0.062, 0.046, 0.062, 0.061), (0.96, 0.036, 0.059, 0.035, 0.036),
        (0.99, 0.018, 0.066, 0.017, 0.018), (1.0, 0.006, 0.068, 0.006, 0.006)]
# Aerofoil outline: share of chord, share of thickness. Runs over the top, then underneath.
FOIL = [(0.0, 0.0), (0.04, 0.32), (0.30, 0.55), (0.70, 0.28), (1.0, 0.0), (0.70, -0.20), (0.30, -0.40), (0.04, -0.26)]
FOIL_FINE = [(0.0, 0.0), (0.015, 0.20), (0.06, 0.37), (0.18, 0.51), (0.38, 0.54), (0.68, 0.30), (1.0, 0.0),
             (0.70, -0.18), (0.35, -0.40), (0.08, -0.30), (0.015, -0.15)]
FOIL_FAR = [(0.0, 0.0), (0.30, 0.50), (1.0, 0.0), (0.30, -0.45)]

# Texture regions: u0, v0, u1, v1 with v counted from the top of the picture.
R_HULL = (0.0, 0.0, 1.0, 0.5)  # one side only, used for both: see hull_place()
R_WING_TOP = (0.0, 0.5, 0.6, 0.75)  # s from the root to the tip, t from the leading to the trailing edge
R_WING_LOW = (0.0, 0.75, 0.6, 1.0)
R_FIN = (0.6, 0.5, 0.8, 0.75)
R_TAIL = (0.6, 0.75, 0.8, 1.0)
R_POD = (0.8, 0.5, 1.0, 0.75)  # s along the engine, t round it from below; behind s 0.7 the hot end
R_FAN = (0.8, 0.75, 0.9, 0.85)  # round pictures for disc()
R_EXHAUST = (0.9, 0.75, 1.0, 0.85)
R_DARK = (0.8, 0.85, 0.9, 0.95)  # a radial engine in its cowling
R_PYLON = (0.9, 0.85, 1.0, 0.95)
# Plain patches, for swatch()
PATCHES = ("red", "green", "white", "beacon", "metal", "black", "upper", "stripe")


def place(region, s, t):
    """Point (s, t) of a region as a Blender uv, kept two texels inside its edges."""
    u0, v0, u1, v1 = region
    edge = 2.0 / SIZE
    return (u0 + edge + s * (u1 - u0 - 2 * edge), 1 - (v0 + edge + t * (v1 - v0 - 2 * edge)))


def hull_place(s, lift, rear):
    """The hull lies in two rows: s 0..0.5 above, the rear half below. lift is 0 under the belly, 0.5 at the
    side, 1 on the spine; both sides share it."""
    return place((0.0, 0.25, 1.0, 0.5) if rear else (0.0, 0.0, 1.0, 0.25), s * 2 - (1 if rear else 0), 1 - lift)


def swatch(name):
    k = PATCHES.index(name)
    return place((0.8 + 0.025 * k, 0.95, 0.825 + 0.025 * k, 1.0), 0.5, 0.5)


class Builder:
    def __init__(self):
        self.verts, self.faces, self.uvs = [], [], []

    def face(self, points, uvs):
        base = len(self.verts)
        self.verts.extend(points)
        self.faces.append(tuple(range(base, base + len(points))))
        self.uvs.extend(uvs)

    def finish(self, name, sharp=35, closed=True):
        """closed: turn the faces outwards; open sheets keep the winding they were given."""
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
        if closed:
            bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        return obj


def tube(name, stations, sides, region, centre=(0, 0, 0), start=0.0):
    """Closed body of revolution along y. v runs round the ring, starting underneath."""
    b = Builder()
    low, high = stations[0][0], stations[-1][0]
    middle = (low + high) / 2
    if region is R_HULL and all(abs(st[0] - middle) > 1e-6 for st in stations):  # the texture changes rows here
        cut = [float(np.interp(middle, [st[0] for st in stations], column)) for column in zip(*stations)]
        stations = sorted([*stations, tuple(cut)])

    def spot(s, t, rear):
        return hull_place(s, 1 - abs(2 * t - 1), rear) if region is R_HULL else place(region, s, t)
    rings = []
    for share, radius, lift in stations:
        ring = []
        for k in range(sides + 1):
            turn = 2 * math.pi * k / sides - math.pi / 2
            ring.append((centre[0] + radius * math.cos(turn), centre[1] + start + share, centre[2] + lift + radius * math.sin(turn)))
        rings.append(ring)
    for i in range(len(stations) - 1):
        s0, s1 = ((stations[j][0] - low) / (high - low) for j in (i, i + 1))
        for k in range(sides):
            t0, t1 = k / sides, (k + 1) / sides
            b.face([rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]],
                   [spot(s, t, s0 > 0.4999) for s, t in ((s0, t0), (s0, t1), (s1, t1), (s1, t0))])
    if region is R_HULL:  # close both ends
        for ring, s in ((rings[0], 0.0), (rings[-1], 1.0)):
            b.face(ring[:-1], [spot(s, k / sides, s > 0.5) for k in range(sides)])
    return b.finish(name)


def disc(b, x, y, z, radius, sides, region):
    ring = [(x + radius * math.cos(2 * math.pi * k / sides - math.pi / 2), y,
             z + radius * math.sin(2 * math.pi * k / sides - math.pi / 2)) for k in range(sides)]
    b.face(ring, [place(region, 0.5 + 0.4 * math.cos(2 * math.pi * k / sides),
                        0.5 + 0.4 * math.sin(2 * math.pi * k / sides)) for k in range(sides)])


def surface(name, stations, foil, top, low, side=1, upright=False):
    """Loft a wing. stations: distance out, leading edge y, height, chord, thickness."""
    b = Builder()
    reach = stations[-1][0] - stations[0][0]

    def point(st, share, thick):
        out, lead, height, chord, depth = st
        if upright:
            return (thick * depth, lead + share * chord, out)
        return (side * out, lead + share * chord, height + thick * depth)

    half = [share for share, _ in foil].index(1.0)
    for a, c in zip(stations, stations[1:]):
        s0, s1 = (a[0] - stations[0][0]) / reach, (c[0] - stations[0][0]) / reach
        for k in range(len(foil)):
            f0, f1 = foil[k], foil[(k + 1) % len(foil)]
            region = top if k < half else low
            b.face([point(a, *f0), point(a, *f1), point(c, *f1), point(c, *f0)],
                   [place(region, s0, f0[0]), place(region, s0, f1[0]), place(region, s1, f1[0]), place(region, s1, f0[0])])
    b.face([point(stations[-1], *f) for f in foil],
           [place(top, 1.0, f[0]) for f in foil])
    return b.finish(name)


LIVERIES = {  # upper hull, stripe, thin line, fin
    "01": ((236, 237, 234), (32, 62, 122), (196, 160, 74), (32, 62, 122)),
    "02": ((232, 234, 235), (58, 122, 168), (240, 240, 240), (226, 229, 230)),
    "03": ((238, 235, 228), (150, 34, 36), (224, 176, 70), (150, 34, 36)),
}
METAL = (168, 173, 178)


class Area:
    """One region of the picture. s and t are the coordinates that place() takes; soft masks (0..1) are made
    from them and laid on with lay(). Widths of lines and radii of corners are in texels."""

    def __init__(self, wide, tall, edge=2, halves=1):
        def axis(n):
            return ((np.arange(n) + 0.5) - edge) / (n - 2 * edge)
        row = axis(wide // halves) / halves
        self.s, self.t = np.meshgrid(np.concatenate([row + k / halves for k in range(halves)]), axis(tall))
        self.ps, self.pt = 1 / (wide - 2 * edge * halves), 1 / (tall - 2 * edge)
        self.colour = np.full((tall, wide, 3), 110.0)
        self.props = np.full((tall, wide, 4), 255.0)
        self.light, self.height = np.zeros((tall, wide)), np.zeros((tall, wide))

    def lay(self, mask, colour=None, tone=None, rough=None, spec=None, metal=None, light=None, height=None):
        share = np.broadcast_to(mask, self.s.shape)
        if colour is not None:
            self.colour += (np.array(colour, float) - self.colour) * share[..., None]
        if tone is not None:
            self.colour *= (1 + (tone - 1) * share)[..., None]
        for layer, value in ((self.props[..., 3], rough), (self.props[..., 1], spec), (self.props[..., 2], metal),
                             (self.light, light), (self.height, height)):
            if value is not None:
                layer += (value - layer) * share

    def band(self, low, high, up=False):
        """Between two values of t, or of s if up. The limits may be arrays."""
        v, step = (self.s, self.ps) if up else (self.t, self.pt)
        return np.clip(np.minimum(v - low, high - v) / step + 0.5, 0, 1)

    def box(self, s0, t0, s1, t1, corner=0.0, grow=0.0):
        x = np.abs(self.s - (s0 + s1) / 2) / self.ps - (s1 - s0) / 2 / self.ps + corner - grow
        y = np.abs(self.t - (t0 + t1) / 2) / self.pt - (t1 - t0) / 2 / self.pt + corner - grow
        far = np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - corner
        return np.clip(0.5 - far, 0, 1)

    def seam(self, mask, tone=0.62, height=-1.0):
        self.lay(mask, tone=tone, height=height)

    def level(self, t, s0=0.0, s1=1.0, wide=1.6, tone=0.62):
        self.seam(self.band(t - wide / 2 * self.pt, t + wide / 2 * self.pt) * self.band(s0, s1, True), tone)

    def upright(self, s, t0=0.0, t1=1.0, wide=1.6, tone=0.62):
        self.seam(self.band(s - wide / 2 * self.ps, s + wide / 2 * self.ps, True) * self.band(t0, t1), tone)

    def frame(self, s0, t0, s1, t1, corner=2.0, wide=1.6, tone=0.55):
        """Joint round a door or hatch."""
        self.seam(self.box(s0, t0, s1, t1, corner, wide / 2) * (1 - self.box(s0, t0, s1, t1, corner, -wide / 2)), tone)

    def shape(self, corners, grow=0.0, scale=1.0):
        """Convex polygon of (s, t) corners in either direction; scale: texels of t per texel of s on the model."""
        points = [(a / self.ps, b / self.pt * scale) for a, b in corners]
        x, y = self.s / self.ps, self.t / self.pt * scale
        turn = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(points, points[1:] + points[:1]))
        inside = np.full(x.shape, 1e9)
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            far = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / math.hypot(bx - ax, by - ay)
            inside = np.minimum(inside, far if turn > 0 else -far)
        return np.clip(inside + grow + 0.5, 0, 1)

    def patchwork(self, rng, across, down, tone=0.05, rough=14):
        """Sheets of bare metal, each with its own shade and polish."""
        cell = (np.searchsorted(down, self.t), np.searchsorted(across, self.s))
        pick = lambda: rng.uniform(-1, 1, (len(down) + 1, len(across) + 1))[cell]
        self.colour *= (1 + tone * pick())[..., None]
        self.props[..., 3] += rough * pick()


def paint_hull(rng, upper, stripe, line):
    a = Area(SIZE * 2, SIZE // 4, halves=2)
    s, lift = a.s, 1 - a.t
    row = lambda low, high: a.band(1 - high, 1 - low)  # limits as lift
    a.lay(1, METAL, rough=92, spec=120, metal=140)
    a.patchwork(rng, np.arange(1, 24) / 24, (0.60, 0.72, 0.86), 0.06)
    run = np.interp(s[0], np.linspace(0, 1, 260), rng.uniform(0, 1, 260))
    a.lay(row(-1, 0.46) * (0.75 + 0.25 * run) * np.clip((0.42 - lift) * 3, 0, 1), tone=0.84, rough=130)  # oil and dust below
    # Cheat line: runs to a point under the cockpit and thins out along the tail cone.
    low = np.interp(s, (0.012, 0.06, 0.13, 0.80, 0.97), (0.50, 0.475, 0.505, 0.505, 0.60))
    high = np.interp(s, (0.012, 0.06, 0.13, 0.80, 0.97), (0.50, 0.555, 0.610, 0.610, 0.66))
    gloss = dict(rough=62, spec=135, metal=0)
    a.lay(row(low - 0.012, 2), upper, **gloss)
    a.lay(row(low, high), stripe, **gloss)
    a.lay(row(low - 0.014 - np.interp(s, (0.03, 0.12), (-0.003, 0.022)), low - 0.014), line, **gloss)
    a.lay(row(high + 0.014, high + 0.026) * a.band(0.150, 2, True), stripe, **gloss)
    # Skin: joints at the frames, lap joints along the body, rows of rivets beside them.
    for k in range(1, 24):
        a.upright(k / 24, wide=1.4, tone=0.80)
        a.lay(a.band(k / 24 + 3 * a.ps, k / 24 + 4 * a.ps, True) * (np.sin(lift * 380) > 0), tone=0.94)
    for t in (0.14, 0.28, 0.40, 0.72, 0.86):
        a.level(t, 0.09, 0.93, 1.3, 0.80)
        a.lay(a.band(t + 2 * a.pt, t + 3 * a.pt) * a.band(0.09, 0.93, True) * (np.sin(s * 3200) > 0), tone=0.94)
    a.lay(a.band(-1, 0.016, True), upper, tone=0.97, **gloss)  # radome
    a.upright(0.016, wide=2.0, tone=0.6)
    a.lay(a.band(0.0165, 0.0315, True) * row(0.80, 2), (44, 47, 50), rough=190, spec=90, metal=0)  # anti-glare panel
    # Cockpit: windscreen, side windows and eyebrows, as corners of s and degrees above the horizon.
    for corners in (((0.0325, 88), (0.0325, 52), (0.0505, 47), (0.0505, 88)), ((0.0335, 47), (0.0405, 20), (0.0500, 17), (0.0530, 42)),
                    ((0.0525, 16), (0.0665, 12), (0.0690, 32), (0.0560, 41)), ((0.0560, 74), (0.0560, 54), (0.0635, 52), (0.0635, 72))):
        pane = [(x, 0.5 - deg / 180) for x, deg in corners]
        a.lay(a.shape(pane, 3), (118, 122, 125), rough=110, metal=30, height=0.3)
        a.lay(a.shape(pane), (26, 32, 38), rough=30, spec=165, metal=0, light=45, height=-0.6)
        top, foot = min(t for _, t in pane), max(t for _, t in pane)
        a.lay(a.shape(pane) * np.clip((foot - a.t) / (foot - top), 0, 1) ** 2 * 0.45, (96, 116, 130))
    # Doors, with a small window; holds and hatches in the belly.
    pitch, first, count = 0.0111, 0.162, 52
    for x in (0.137, 0.758):
        for grow in (3.5, 1.5):  # bright frame
            a.lay(a.box(x - 0.0088, 0.29, x + 0.0088, 0.545, 5, grow) - a.box(x - 0.0088, 0.29, x + 0.0088, 0.545, 5, grow - 1.5), tone=1.12)
        a.frame(x - 0.0088, 0.29, x + 0.0088, 0.545, 5, 2.2, 0.42)
        a.lay(a.box(x - 0.0022, 0.395, x + 0.0022, 0.435, 3), (30, 36, 42), rough=35, metal=0, light=190, height=-0.8)
        a.lay(a.box(x + 0.0040, 0.462, x + 0.0070, 0.474, 1), (196, 198, 200), rough=60, metal=180, height=1)
        a.lay(a.box(x - 0.0088, 0.548, x + 0.0088, 0.562, 0), (150, 152, 152), rough=130, metal=90)
    # Cabin windows: metal rim, sunk pane, some with the blind half down.
    for k in range(count):
        x = first + k * pitch
        lit, shut = rng.random() < 0.78, rng.random() < 0.22
        t0, t1 = 0.408, 0.462
        a.lay(a.box(x - 0.0026, t0, x + 0.0026, t1, 4, 1.8), (176, 180, 184), rough=80, metal=150, height=0.8)
        a.lay(a.box(x - 0.0026, t0, x + 0.0026, t1, 4), (25, 31, 38), rough=30, spec=165, metal=0, light=215 if lit else 0, height=-1)
        a.lay(a.box(x - 0.0020, t0 + 0.004, x + 0.0004, t0 + 0.020, 1), (74, 90, 102))
        if shut:
            a.lay(a.box(x - 0.0024, t0, x + 0.0024, t0 + 0.026, 2), (150, 146, 134), rough=120, light=120 if lit else 0)
    for k in (25, 28):  # emergency exits over the wing
        x = first + k * pitch
        a.frame(x - 0.0050, 0.385, x + 0.0050, 0.520, 4, 1.8, 0.5)
    for x0, t0, x1, t1 in ((0.215, 0.66, 0.255, 0.80), (0.69, 0.66, 0.72, 0.78), (0.085, 0.88, 0.120, 0.99), (0.745, 0.83, 0.76, 0.90)):
        a.frame(x0, t0, x1, t1, 4, 2.0, 0.5)
        a.lay(a.box((x0 + x1) / 2 - 0.0015, t1 - 0.03, (x0 + x1) / 2 + 0.0015, t1 - 0.018, 1), (60, 62, 64), height=-1)
    a.frame(0.41, 0.80, 0.56, 1.05, 3, 2.2, 0.45)  # main wheel bays
    a.level(0.93, 0.41, 0.56, 2.0, 0.5)
    for x in (0.345, 0.365):  # air intakes and outlets
        a.lay(a.box(x, 0.86, x + 0.012, 0.90, 3), (30, 31, 33), rough=200, metal=0, height=-2)
    for x, t0, t1, wide in ((0.79, 0.12, 0.20, 0.010), (0.30, 0.02, 0.05, 0.012), (0.24, 0.06, 0.12, 0.006)):
        a.frame(x, t0, x + wide, t1, 3, 1.5, 0.72)
    a.lay(a.band(0.90, 0.985, True) * np.clip((s - 0.90) * 10, 0, 1), tone=0.93, rough=110)
    a.lay(a.band(0.985, 2, True), METAL, rough=100, metal=150)
    return a


def paint_wing(rng, top, wide, tall, tail=False):
    """Wing or tailplane: polished leading edge, grey torsion box, spoilers, flaps and ailerons."""
    a = Area(wide, tall)
    tone = 1.02 if top else 0.88
    a.lay(1, np.array(METAL) * tone, rough=95, spec=120, metal=140)
    ribs = np.arange(1, 7) / 7 if tail else np.arange(1, 18) / 18
    a.patchwork(rng, ribs, (0.13, 0.39, 0.64), 0.045)
    box = a.band(0.13, 0.64) * a.band(-1, 0.965, True)
    a.lay(box, np.array((143, 148, 151)) * tone, rough=140, spec=100, metal=35)
    for t in (0.26, 0.39, 0.52):
        a.level(t, 0, 0.965, 1.3, 0.84)
    for x in ribs:
        a.upright(x, 0.13, 0.64, 1.3, 0.86)
        a.lay(a.band(x - a.ps / 2, x + a.ps / 2, True) * a.band(0.0, 0.13), tone=0.80)
        a.lay(a.band(x + 3 * a.ps, x + 4 * a.ps, True) * a.band(0.13, 0.64) * (np.sin(a.t * 330) > 0), tone=0.95)
    a.lay(a.band(-1, 0.055), tone=1.14, rough=62, metal=175)
    a.level(0.13, 0, 0.965, 1.8, 0.62)
    a.level(0.64, 0, 0.965, 1.8, 0.62)
    a.upright(0.965, wide=1.8)
    if tail:
        a.level(0.70, 0.08, 0.94, 3.0, 0.40)  # elevator and its tab
        for x in (0.08, 0.94):
            a.upright(x, 0.70, 1.1, 2.4, 0.42)
        a.frame(0.14, 0.88, 0.46, 1.1, 0, 1.8, 0.5)
        for x in (0.3, 0.52, 0.74):
            a.lay(a.box(x - 0.012, 0.67, x + 0.012, 0.73, 2), tone=0.8, height=1)
        return a
    # Moving parts behind the rear spar: s from, s to, where they begin
    for x0, x1, t0 in ((0.115, 0.345, 0.76), (0.355, 0.435, 0.74), (0.445, 0.715, 0.75), (0.735, 0.935, 0.73)):
        a.lay(a.box(x0, t0, x1, 1.1), tone=rng.uniform(0.95, 1.03))
        a.lay(a.band(t0, t0 + 0.05) * a.band(x0, x1, True), tone=1.07)
        a.level(t0, x0, x1, 3.2, 0.36)
        for x in (x0, x1):
            a.upright(x, t0, 1.1, 2.8, 0.38)
    a.level(0.88, 0.115, 0.345, 1.8, 0.6)  # second flap segment
    a.level(0.88, 0.445, 0.715, 1.8, 0.6)
    a.frame(0.76, 0.90, 0.84, 1.1, 0, 1.8, 0.5)  # aileron tab
    if top:
        for x0, x1 in ((0.145, 0.235), (0.245, 0.335), (0.455, 0.54), (0.55, 0.635)):  # spoilers
            a.lay(a.box(x0, 0.655, x1, 0.735), tone=1.05)
            a.frame(x0, 0.655, x1, 0.735, 1, 2.0, 0.48)
        for x0, x1 in ((0.09, 0.335), (0.455, 0.635)):  # walkway lines
            a.lay(a.band(0.595, 0.605) * a.band(x0, x1, True), (52, 54, 56), rough=170, metal=0)
        a.lay(a.band(0.200, 0.210) * a.band(0.09, 0.335, True), (52, 54, 56), rough=170, metal=0)
        a.lay(a.band(0.335, 0.338, True) * a.band(0.20, 0.605), (52, 54, 56), rough=170, metal=0)
        for x in (0.22, 0.40, 0.58, 0.76):  # fuel fillers
            a.lay(a.box(x - 0.005, 0.32, x + 0.005, 0.345, 3), tone=0.7, height=-0.6)
    else:
        for k in range(26):  # oval inspection covers between the spars
            x = 0.17 + k * 0.03
            a.frame(x - 0.008, 0.30, x + 0.008, 0.36, 5, 1.3, 0.74)
            a.frame(x - 0.008, 0.44, x + 0.008, 0.50, 5, 1.3, 0.74)
        a.lay(a.box(0.108, 0.025, 0.118, 0.065, 3), (226, 224, 210), rough=40, metal=0, light=120)  # landing lamps
        for x in (0.315, 0.63):  # soot behind the engines
            a.lay(np.exp(-((a.s - x) / 0.022) ** 2) * a.band(0.3, 1.1) * 0.5, tone=0.78, rough=170)
    return a


def paint_fin(rng, wide, tall, livery, upper, stripe, line, fin):
    a = Area(wide, tall)
    a.lay(1, fin, rough=62, spec=135, metal=0)
    bar = lambda low, high: a.band(low, high, True)
    first, second = (upper, line) if livery != "02" else (stripe, upper)
    a.lay(bar(0.40, 0.56), first)
    a.lay(bar(0.445, 0.515), second)
    a.lay(bar(0.60, 0.635), first)
    a.lay(bar(0.675, 0.69), first)
    for x in np.arange(1, 7) / 7:
        a.upright(x, 0.07, 0.68, 1.3, 0.86)
    for t in (0.24, 0.46):
        a.level(t, 0, 0.95, 1.3, 0.86)
    a.lay(a.band(-1, 0.055), np.array(METAL) * 1.12, rough=66, metal=170)
    a.level(0.06, wide=1.4, tone=0.7)
    a.level(0.69, 0.10, 0.95, 3.0, 0.42)
    for x in (0.10, 0.50, 0.95):
        a.upright(x, 0.69, 1.1, 2.2, 0.48)
    a.frame(0.16, 0.90, 0.44, 1.1, 0, 1.6, 0.55)
    a.lay(a.band(0.97, 2, True), METAL, rough=95, metal=130)
    return a


def paint_pod(rng, wide, tall, stripe):
    a = Area(wide, tall)
    a.lay(1, np.array(METAL) * 1.0, rough=88, spec=125, metal=140)
    a.patchwork(rng, (0.10, 0.34, 0.50), (0.12, 0.30, 0.42, 0.58, 0.70, 0.88), 0.05)
    a.lay(a.band(-1, 0.065, True), (208, 211, 215), rough=55, metal=185)
    a.upright(0.07, wide=2.0, tone=0.55)
    a.lay(a.band(0.12, 0.17, True), stripe, rough=70, metal=0)
    for x in (0.20, 0.34, 0.50):
        a.upright(x, wide=1.6, tone=0.62)
    for t in (0.0, 0.42, 0.58, 1.0):  # hinges above, latches below
        a.level(t, 0.07, 0.62, 2.0, 0.5)
    for x in np.arange(0.23, 0.50, 0.05):
        for t in (0.03, 0.97):
            a.lay(a.box(x - 0.008, t - 0.01, x + 0.008, t + 0.01, 1), (90, 92, 95), height=0.8)
    for t0 in (0.14, 0.62):  # cascades of the thrust reverser
        a.lay(a.box(0.525, t0, 0.625, t0 + 0.24, 2), (58, 60, 62), rough=170, metal=60, height=-1)
        for k in range(8):
            a.lay(a.box(0.53, t0 + 0.012 + k * 0.029, 0.62, t0 + 0.026 + k * 0.029), (140, 144, 147), rough=100, height=0.5)
    a.frame(0.23, 0.72, 0.31, 0.82, 3, 1.5, 0.55)
    a.lay(a.band(0.70, 2, True), (122, 112, 102), rough=120, metal=150)  # hot end
    a.lay(a.band(0.86, 2, True), (92, 84, 80), rough=140)
    for x in (0.70, 0.79, 0.88):
        a.upright(x, wide=2.0, tone=0.5)
    a.lay(a.band(0.66, 0.70, True), (40, 41, 43), rough=200, metal=40)
    return a


def paint_round(kind, wide, tall):
    """Round pictures; disc() shows them up to a radius of 0.4."""
    a = Area(wide, tall)
    far, turn = np.hypot(a.s - 0.5, a.t - 0.5) / 0.4, np.arctan2(a.t - 0.5, a.s - 0.5)
    ring = lambda low, high: np.clip(np.minimum(far - low, high - far) * 0.4 / a.ps + 0.5, 0, 1)
    a.lay(1, (24, 25, 28), rough=200, spec=60, metal=0)
    if kind == "fan":
        blade = 0.5 + 0.5 * np.cos(turn * 22 + far * 2.5)
        a.lay(ring(0.32, 0.97) * blade ** 1.5, (112, 117, 122), rough=100, metal=150)
        a.lay(ring(0.66, 0.70), (70, 73, 77), rough=120, metal=120)
        a.lay(ring(-1, 0.34), (54, 57, 61), rough=100, metal=80)
        a.lay(ring(-1, 0.24), (132, 136, 140), rough=80, metal=140)
    elif kind == "exhaust":
        a.lay(ring(0.80, 2), (74, 66, 60), rough=150, metal=120)
        a.lay(ring(0.45, 0.78) * (np.cos(turn * 12) > 0.75), (56, 50, 46), rough=170, metal=90)
        a.lay(ring(-1, 0.42), (84, 76, 70), rough=140, metal=130)
    else:  # radial engine: two rows of finned cylinders round the gear case
        for shift, tone in ((math.pi / 7, 0.55), (0, 1.0)):
            near = (turn + shift + math.pi) % (2 * math.pi / 7) - math.pi / 7
            cylinder = np.clip((0.15 - np.abs(near) * far) * 0.4 / a.ps + 0.5, 0, 1) * ring(0.34, 0.94)
            a.lay(cylinder, np.array((112, 110, 104)) * tone, rough=150, metal=90)
            a.lay(cylinder * (np.sin(far * 60) > 0.2), tone=0.62)
        a.lay(ring(-1, 0.40), (84, 92, 98), rough=120, metal=60)
        a.lay(ring(0.26, 0.30), tone=0.6)
        a.lay(ring(-1, 0.16), (150, 152, 152), rough=80, metal=140)
    return a


def paint(livery):
    """Return diffuse (rgb), properties (rgba), light at night and relief (one channel each)."""
    upper, stripe, line, fin = (np.array(c, float) for c in LIVERIES[livery])
    rng = np.random.default_rng(7)
    layers = (np.full((SIZE, SIZE, 3), 110.0), np.full((SIZE, SIZE, 4), 255.0), np.zeros((SIZE, SIZE)), np.zeros((SIZE, SIZE)))

    def cut(region):
        x0, y0, x1, y1 = (int(round(c * SIZE)) for c in region)
        return slice(y0, y1), slice(x0, x1)

    def size(region):
        y, x = cut(region)
        return x.stop - x.start, y.stop - y.start

    def store(where, area, part=slice(None)):
        for layer, new in zip(layers, (area.colour, area.props, area.light, area.height)):
            layer[where] = new[:, part]

    hull = paint_hull(rng, upper, stripe, line)
    store(cut((0, 0, 1, 0.25)), hull, slice(0, SIZE))
    store(cut((0, 0.25, 1, 0.5)), hull, slice(SIZE, None))
    store(cut(R_WING_TOP), paint_wing(rng, True, *size(R_WING_TOP)))
    store(cut(R_WING_LOW), paint_wing(rng, False, *size(R_WING_LOW)))
    store(cut(R_FIN), paint_fin(rng, *size(R_FIN), livery, upper, stripe, line, fin))
    store(cut(R_TAIL), paint_wing(rng, True, *size(R_TAIL), tail=True))
    store(cut(R_POD), paint_pod(rng, *size(R_POD), stripe))
    for region, kind in ((R_FAN, "fan"), (R_EXHAUST, "exhaust"), (R_DARK, "radial")):
        store(cut(region), paint_round(kind, *size(region)))
    pylon = Area(*size(R_PYLON))
    pylon.lay(1, METAL, rough=95, spec=120, metal=130)
    for x in (0.3, 0.62):
        pylon.upright(x, wide=1.4, tone=0.75)
    store(cut(R_PYLON), pylon)
    looks = {"red": ((196, 26, 22), 60, 0, 255), "green": ((24, 168, 78), 60, 0, 255), "white": ((240, 238, 226), 60, 0, 255),
             "beacon": ((206, 40, 24), 60, 0, 255), "metal": (METAL, 90, 150, 0), "black": ((30, 31, 33), 190, 0, 0),
             "upper": (upper, 62, 0, 0), "stripe": (stripe, 62, 0, 0)}
    for k, name in enumerate(PATCHES):
        region = (0.8 + 0.025 * k, 0.95, 0.825 + 0.025 * k, 1.0)
        patch = Area(*size(region))
        colour, rough, metal, light = looks[name]
        patch.lay(1, colour, rough=rough, spec=130, metal=metal, light=light)
        store(cut(region), patch)

    colour, props, light, height = layers
    colour *= 1 + rng.normal(0, 0.008, (SIZE, SIZE, 1))
    return colour, props, light, height * 0.6


ASSET_MESH = """pdxmesh = {{
	name = "{name}_mesh"
	file = "{file}.mesh"

	lod_percentages = {{
		lod = {{ index = 1 percent = 12.0 }}
		lod = {{ index = 2 percent = 6.0 }}
	}}
{settings}}}

entity = {{
	name = "{name}_entity"
	pdxmesh = "{name}_mesh"
	default_state = "moving"

	state = {{
		name = "moving"
		start_event = {{ time = 0 sound = {{ soundeffect = "event:/SFX/Vehicles/zeppelin_2" }} keep_sound = yes }}
	}}
}}
"""
ASSET_SETTING = """
	meshsettings = {{
		name = "{shape}"
		index = 0
		texture_diffuse = "{diffuse}"
		texture_normal = "{file}_normal.dds"
		texture_specular = "{file}_properties.dds"
		shader = "standard"
		additional_shader_defines = {{ "EMISSIVE_NIGHT" }}
		shader_file = "gfx/FX/pdxmesh.shader"
	}}
"""


def produce(name, build, script):
    """Write textures, mesh and asset file for one aircraft in every livery."""
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/planes"
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for livery in LIVERIES:
        colour, props, light, height = paint(livery)
        dds.save(out / ("%s_diffuse_%s.dds" % (SKIN, livery)), colour, "DXT1")
    slope_v, slope_u = np.gradient(height)
    length = np.sqrt(slope_u ** 2 + slope_v ** 2 + 1)
    normal = np.zeros((SIZE, SIZE, 4))
    normal[..., 0] = normal[..., 1] = 127.5 - 127.5 * slope_u / length
    normal[..., 2] = light
    normal[..., 3] = 127.5 + 127.5 * slope_v / length
    dds.save(out / (SKIN + "_normal.dds"), normal, "DXT5")
    dds.save(out / (SKIN + "_properties.dds"), props, "DXT5")

    textures = [SKIN + end for end in ("_diffuse_01.dds", "_normal.dds", "_properties.dds")]
    shapes = pdxblender.export_mesh(out / (name + ".mesh"), name, [build(i) for i in range(3)], textures)
    text = "# Cold War Project: generated by tools/3d/%s. One mesh, three liveries.\n\n" % script
    text += "\n".join(
        ASSET_MESH.format(
            name="%s_%s" % (name, livery), file=name,
            settings="".join(ASSET_SETTING.format(shape=shape, file=SKIN, diffuse="%s_diffuse_%s.dds" % (SKIN, livery))
                             for shape in shapes))
        for livery in LIVERIES)
    (out / (name + ".asset")).write_bytes(text.encode("utf-8"))


if __name__ == "__main__":
    produce(NAME, kit.model("airliner_jet"), "airliner_jet.py")
