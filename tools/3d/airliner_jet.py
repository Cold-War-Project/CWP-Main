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
import pdxblender

NAME = "cwp_airliner_jet_01"
SKIN = "cwp_airliner_01"  # textures, shared with airliner_prop.py
SIZE = 512
LENGTH = 3.0

# Fuselage stations: share of length from the nose, radius, height of the centre line.
HULL = [(0.0, 0.004, -0.030), (0.006, 0.030, -0.029), (0.022, 0.061, -0.023), (0.048, 0.092, -0.013),
        (0.085, 0.118, -0.004), (0.13, 0.133, 0.0), (0.18, 0.136, 0.0), (0.62, 0.136, 0.0),
        (0.72, 0.124, 0.008), (0.82, 0.095, 0.026), (0.91, 0.058, 0.048), (0.97, 0.030, 0.062),
        (1.0, 0.006, 0.068)]
# Aerofoil outline: share of chord, share of thickness. Runs over the top, then underneath.
FOIL = [(0.0, 0.0), (0.04, 0.32), (0.30, 0.55), (0.70, 0.28), (1.0, 0.0), (0.70, -0.20), (0.30, -0.40), (0.04, -0.26)]
FOIL_FAR = [(0.0, 0.0), (0.30, 0.50), (1.0, 0.0), (0.30, -0.45)]

# Texture regions: u0, v0, u1, v1 with v counted from the top of the picture.
R_HULL = (0.0, 0.0, 1.0, 0.5)
R_WING_TOP = (0.0, 0.5, 0.6, 0.75)
R_WING_LOW = (0.0, 0.75, 0.6, 1.0)
R_FIN = (0.6, 0.5, 0.8, 0.75)
R_TAIL = (0.6, 0.75, 0.8, 1.0)
R_POD = (0.8, 0.5, 1.0, 0.75)
R_DARK = (0.8, 0.75, 0.9, 1.0)
R_PYLON = (0.9, 0.75, 1.0, 1.0)


def place(region, s, t):
    """Point (s, t) of a region as a Blender uv, kept two texels inside its edges."""
    u0, v0, u1, v1 = region
    edge = 2.0 / SIZE
    return (u0 + edge + s * (u1 - u0 - 2 * edge), 1 - (v0 + edge + t * (v1 - v0 - 2 * edge)))


class Builder:
    def __init__(self):
        self.verts, self.faces, self.uvs = [], [], []

    def face(self, points, uvs):
        base = len(self.verts)
        self.verts.extend(points)
        self.faces.append(tuple(range(base, base + len(points))))
        self.uvs.extend(uvs)

    def finish(self, name, sharp=35):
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
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        return obj


def tube(name, stations, sides, region, centre=(0, 0, 0), start=0.0):
    """Closed body of revolution along y. v runs round the ring, starting underneath."""
    b = Builder()
    rings = []
    for share, radius, lift in stations:
        ring = []
        for k in range(sides + 1):
            turn = 2 * math.pi * k / sides - math.pi / 2
            ring.append((centre[0] + radius * math.cos(turn), centre[1] + start + share, centre[2] + lift + radius * math.sin(turn)))
        rings.append(ring)
    low, high = stations[0][0], stations[-1][0]
    for i in range(len(stations) - 1):
        s0, s1 = ((stations[j][0] - low) / (high - low) for j in (i, i + 1))
        for k in range(sides):
            t0, t1 = k / sides, (k + 1) / sides
            b.face([rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]],
                   [place(region, s0, t0), place(region, s0, t1), place(region, s1, t1), place(region, s1, t0)])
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

    half = len(foil) // 2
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


def wing_stations(count):
    # The first station lies inside the hull, also when the hull has only six sides.
    full = [(0.02, -0.39, -0.078, 0.68, 0.085), (0.50, -0.05, -0.035, 0.40, 0.050),
            (0.95, 0.27, 0.010, 0.27, 0.032), (1.42, 0.60, 0.060, 0.15, 0.016)]
    return full if count == 4 else [full[0], full[1], full[3]]


def aircraft(level):
    """All parts of one level of detail."""
    sides = (16, 10, 6)[level]
    foil = FOIL if level == 0 else FOIL_FAR
    hull = HULL if level == 0 else [HULL[i] for i in ((0, 2, 4, 6, 7, 9, 11, 12) if level == 1 else (0, 3, 6, 7, 10, 12))]
    parts = [tube("hull%d" % level, [(s * LENGTH, r, z) for s, r, z in hull], sides, R_HULL, start=-LENGTH / 2)]
    fin = [(0.08, 0.90, 0, 0.50, 0.050), (0.56, 1.29, 0, 0.21, 0.022)]
    parts.append(surface("fin%d" % level, fin, foil, R_FIN, R_FIN, upright=True))
    for side in (-1, 1):
        parts.append(surface("wing%d_%d" % (level, side), wing_stations(4 if level == 0 else 3), foil, R_WING_TOP, R_WING_LOW, side))
        tail = [(0.02, 1.10, 0.055, 0.30, 0.030), (0.52, 1.42, 0.095, 0.13, 0.014)]
        parts.append(surface("tail%d_%d" % (level, side), tail, foil, R_TAIL, R_TAIL, side))
        for out, lead, height in ((0.46, -0.08, -0.140), (0.90, 0.235, -0.100)):
            pod(parts, level, side * out, lead, height)
    return parts


def pod(parts, level, x, lead, z):
    sides = (12, 8, 5)[level]
    y = lead - 0.20
    shape = [(0.0, 0.046, 0), (0.02, 0.054, 0), (0.14, 0.056, 0), (0.25, 0.044, 0), (0.33, 0.026, 0)]
    if level:
        shape = [shape[0], shape[2], shape[4]]
    parts.append(tube("pod%d" % level, shape, sides, R_POD, centre=(x, y, z)))
    b = Builder()
    disc(b, x, y, z, 0.046, sides, R_DARK)
    front = b.finish("intake%d" % level)
    front.data.flip_normals() if front.data.polygons[0].normal.y > 0 else None
    parts.append(front)
    b = Builder()
    disc(b, x, y + 0.33, z, 0.026, sides, R_DARK)
    back = b.finish("exhaust%d" % level)
    back.data.flip_normals() if back.data.polygons[0].normal.y < 0 else None
    parts.append(back)
    # Pylon: a thin box from the pod up into the wing, ending under its upper surface.
    b = Builder()
    w = 0.009 if level < 2 else 0.014
    y0, y1, z0, z1 = y + 0.08, y + 0.32, z + 0.03, z + 0.092
    corners = [(y0, z0), (y1, z0), (y1 + 0.05, z1), (y0 + 0.13, z1)]
    uv = [place(R_PYLON, *p) for p in ((0, 1), (1, 1), (1, 0), (0, 0))]
    b.face([(x - w, *c) for c in corners], uv)
    b.face([(x + w, *c) for c in corners], uv)
    for i in range(4):
        c0, c1 = corners[i], corners[(i + 1) % 4]
        b.face([(x - w, *c0), (x + w, *c0), (x + w, *c1), (x - w, *c1)], uv)
    parts.append(b.finish("pylon%d" % level))


LIVERIES = {  # upper hull, stripe, thin line, fin
    "01": ((236, 237, 234), (32, 62, 122), (196, 160, 74), (32, 62, 122)),
    "02": ((232, 234, 235), (58, 122, 168), (240, 240, 240), (226, 229, 230)),
    "03": ((238, 235, 228), (150, 34, 36), (224, 176, 70), (150, 34, 36)),
}
METAL = (168, 173, 178)


def grid(region):
    """Slices of a region, with s (along u) and t (along v) for each texel."""
    x0, y0, x1, y1 = (int(round(c * SIZE)) for c in region)
    s = (np.arange(x1 - x0) + 0.5) / (x1 - x0)
    t = (np.arange(y1 - y0) + 0.5) / (y1 - y0)
    return (slice(y0, y1), slice(x0, x1)), *np.meshgrid(s, t)


def paint(livery):
    """Return diffuse (rgb), properties (rgba) and light (one channel)."""
    upper, stripe, line, fin = (np.array(c, float) for c in LIVERIES[livery])
    rng = np.random.default_rng(7)
    colour = np.empty((SIZE, SIZE, 3))
    colour[:] = METAL
    props = np.empty((SIZE, SIZE, 4))
    props[:] = (255, 110, 90, 120)  # no map tint, satin metal
    light = np.zeros((SIZE, SIZE))

    where, s, t = grid(R_HULL)
    area, prop, glow = colour[where], props[where], light[where]
    lift = 1 - np.abs(t - 0.5) * 2  # 0 under the belly, 1 on the spine
    area[lift > 0.52] = upper
    prop[lift > 0.52] = (255, 120, 0, 95)
    band = (lift > 0.50) & (lift < 0.62)
    area[band] = stripe
    prop[band] = (255, 120, 0, 95)
    area[(lift > 0.465) & (lift <= 0.50)] = line
    windows = (lift > 0.545) & (lift < 0.59) & (s > 0.13) & (s < 0.76) & ((s * 72) % 1 < 0.55)
    area[windows] = (24, 28, 34)
    prop[windows] = (255, 150, 0, 40)
    glow[windows & (rng.random(72)[np.minimum((s * 72).astype(int), 71)] < 0.75)] = 210
    cockpit = (lift > 0.60) & (lift < 0.80) & (s > 0.026) & (s < 0.050)
    area[cockpit] = (20, 24, 30)
    prop[cockpit] = (255, 150, 0, 40)
    for door in (0.115, 0.775):
        edge = (lift > 0.47) & (lift < 0.68) & (np.abs(np.abs(s - door) - 0.009) < 0.0016)
        area[edge] = area[edge] * 0.55
    area[((s * 26) % 1 < 0.035) & ~windows] *= 0.93  # panel joints
    area[s < 0.006] = (60, 62, 66)

    for region, shade in ((R_WING_TOP, 1.04), (R_WING_LOW, 0.86)):
        where, s, t = grid(region)
        area, prop = colour[where], props[where]
        area[:] = np.array(METAL) * shade
        area[t < 0.07] *= 1.13  # polished leading edge
        area[np.abs(t - 0.74) < 0.012] *= 0.55  # flaps and ailerons
        area[(t > 0.74) & (np.abs((s * 5) % 1 - 0.5) > 0.485)] *= 0.55
        area[(np.abs((s * 14) % 1 - 0.5) > 0.47) & (t < 0.74)] *= 0.93
        area[s > 0.985] = (150, 40, 40)

    where, s, t = grid(R_FIN)
    area, prop = colour[where], props[where]
    area[:] = fin
    prop[:] = (255, 120, 0, 95)
    area[(s > 0.44) & (s < 0.60)] = upper if livery != "02" else stripe
    area[(s > 0.49) & (s < 0.55)] = line if livery != "02" else upper
    area[np.abs(t - 0.70) < 0.012] *= 0.6

    where, s, t = grid(R_TAIL)
    area = colour[where]
    area[t < 0.08] *= 1.1
    area[np.abs(t - 0.68) < 0.012] *= 0.55

    where, s, t = grid(R_POD)
    area, prop = colour[where], props[where]
    area[:] = np.array(METAL) * 0.97
    area[s < 0.08] = (205, 208, 212)
    area[(s > 0.72)] = (96, 92, 90)
    area[np.abs(s - 0.42) < 0.012] *= 0.6

    where, s, t = grid(R_DARK)
    colour[where] = (26, 27, 30)
    props[where] = (255, 40, 0, 210)

    colour *= 1 + rng.normal(0, 0.012, (SIZE, SIZE, 1))
    return colour, props, light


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
        colour, props, light = paint(livery)
        dds.save(out / ("%s_diffuse_%s.dds" % (SKIN, livery)), colour, "DXT1")
    normal = np.full((SIZE, SIZE, 4), 128.0)
    normal[..., 2] = light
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
    produce(NAME, aircraft, "airliner_jet.py")
