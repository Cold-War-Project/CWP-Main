"""Build the four-engined propeller airliner of the 1940s and 1950s flown on the map's air routes.

    blender --background --factory-startup --python tools/3d/airliner_prop.py -- [OUT_DIR]

Original model, made by this script; it shares the texture layout and liveries of
airliner_jet.py. The shape is a generic straight-wing transport of the period.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import airliner_jet as jet

NAME = "cwp_airliner_prop_01"
LENGTH = 2.35
HULL = [(0.0, 0.004, -0.024), (0.008, 0.036, -0.022), (0.03, 0.068, -0.016), (0.065, 0.096, -0.007),
        (0.11, 0.117, 0.0), (0.16, 0.124, 0.0), (0.22, 0.125, 0.0), (0.60, 0.125, 0.0),
        (0.71, 0.112, 0.010), (0.82, 0.083, 0.028), (0.91, 0.050, 0.046), (0.97, 0.024, 0.058),
        (1.0, 0.006, 0.063)]
WING = [(0.02, -0.28, -0.080, 0.46, 0.085), (0.46, -0.24, -0.050, 0.38, 0.062), (0.90, -0.19, -0.008, 0.28, 0.042),
        (1.32, -0.12, 0.034, 0.15, 0.020)]


def engine(parts, level, x, lead, z):
    """Radial engine nacelle running back over the wing, with a four-bladed propeller."""
    sides = (12, 8, 5)[level]
    y = lead - 0.17
    shape = [(0.0, 0.034, 0), (0.015, 0.047, 0), (0.09, 0.050, 0), (0.24, 0.042, 0), (0.40, 0.012, 0)]
    if level:
        shape = [shape[0], shape[2], shape[4]]
    parts.append(jet.tube("nacelle%d" % level, shape, sides, jet.R_POD, centre=(x, y, z)))
    b = jet.Builder()
    jet.disc(b, x, y, z, 0.034, sides, jet.R_DARK)
    front = b.finish("cowl%d" % level)
    if front.data.polygons[0].normal.y > 0:
        front.data.flip_normals()
    parts.append(front)
    if level == 2:
        return
    b = jet.Builder()
    for k in range(4):
        turn = math.pi / 2 * k + 0.4 + x
        along, across = (math.cos(turn), math.sin(turn)), (-math.sin(turn), math.cos(turn))
        reach, half = 0.105, 0.010
        corners = [(0.0, -half * 0.6), (reach, -half), (reach, half), (0.0, half * 0.6)]
        points = [(x + r * along[0] + s * across[0], y - 0.016 + s * 0.35, z + r * along[1] + s * across[1]) for r, s in corners]
        uv = [jet.place(jet.R_PYLON, *p) for p in ((0, 1), (1, 1), (1, 0), (0, 0))]
        b.face(points, uv)
        b.face([(px, py + 0.003, pz) for px, py, pz in reversed(points)], uv)
    blades = bpy_object(b, "propeller%d" % level)
    parts.append(blades)


def bpy_object(builder, name):
    """Like Builder.finish, but keeps the given winding, because blades are open sheets."""
    import bpy
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(builder.verts, [], builder.faces)
    layer = mesh.uv_layers.new(name="u0")
    for loop, uv in zip(layer.data, builder.uvs):
        loop.uv = uv
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def aircraft(level):
    sides = (16, 10, 6)[level]
    foil = jet.FOIL if level == 0 else jet.FOIL_FAR
    keep = range(13) if level == 0 else ((0, 2, 4, 6, 7, 9, 11, 12) if level == 1 else (0, 3, 6, 7, 10, 12))
    hull = [HULL[i] for i in keep]
    parts = [jet.tube("hull%d" % level, [(s * LENGTH, r, z) for s, r, z in hull], sides, jet.R_HULL, start=-LENGTH / 2)]
    fin = [(0.06, 0.74, 0, 0.40, 0.045), (0.46, 0.96, 0, 0.19, 0.020)]
    parts.append(jet.surface("fin%d" % level, fin, foil, jet.R_FIN, jet.R_FIN, upright=True))
    for side in (-1, 1):
        wing = WING if level == 0 else [WING[0], WING[1], WING[3]]
        parts.append(jet.surface("wing%d_%d" % (level, side), wing, foil, jet.R_WING_TOP, jet.R_WING_LOW, side))
        tail = [(0.02, 0.86, 0.050, 0.27, 0.030), (0.50, 0.96, 0.066, 0.15, 0.014)]
        parts.append(jet.surface("tail%d_%d" % (level, side), tail, foil, jet.R_TAIL, jet.R_TAIL, side))
        for out, lead, height in ((0.42, -0.24, -0.052), (0.80, -0.20, -0.016)):
            engine(parts, level, side * out, lead, height)
    return parts


if __name__ == "__main__":
    jet.produce(NAME, aircraft, "airliner_prop.py")
