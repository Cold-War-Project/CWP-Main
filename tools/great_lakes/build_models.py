#!/usr/bin/env python3
"""Canal models for the Great Lakes and the St. Lawrence, drawn along routes.json: stone banks, locks, water.

    python3 tools/great_lakes/build_models.py

Writes cwp_canal_<name>.mesh and .asset to gfx/models/buildings/canals and the locators to
gfx/map/map_object_data/cwp_canal_locators.txt. The measures and the way the model sticks to the ground are Matti's
(tested in game, December 2026); his script needs Blender and an add-on, this one only numpy. The textures are the port
sheet of tools/3d/docks.py. Everything follows the terrain: banks by PDX_MESH_SNAP_VERTICES_TO_TERRAIN, water by the
game's water_canal shader. In the .mesh, x is east, y up, z north, around the locator.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
sys.path.insert(0, str(MOD / "tools/3d"))
import pdxdata  # noqa: E402

MAP_H = 3616
CANALS = {"st_lawrence": 6, "welland": 2, "st_marys": 2, "detroit_river": 0}  # name: locks
WIDTH = 1.0
BANK = 0.35
TOP, FOOT, WATER = 0.3, -0.15, 0.06
SHEET = 1024
STRIPS = {"deck": (0, 72), "quay": (72, 42), "house": (610, 34), "steel": (498, 18)}  # rows in the port sheet
SHAPE = "cwp_canal_%s_%sShape"


def smooth(points, reach):
    """The route with its pixel steps rounded off, a point every map unit; the ends stay."""
    p = np.array(points, float)
    walked = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, walked[-1], max(2, round(walked[-1])) * 2 + 1)
    p = np.stack([np.interp(at, walked, p[:, k]) for k in (0, 1)], 1)
    n = len(p)
    q = p.copy()
    for i in range(n):
        r = min(reach * 2, i, n - 1 - i)
        q[i] = p[i - r:i + r + 1].mean(0)
    walked = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.linspace(0, walked[-1], max(2, round(walked[-1])) + 1)
    return np.stack([np.interp(at, walked, q[:, k]) for k in (0, 1)], 1), at


class Shape:
    def __init__(self):
        self.p, self.n, self.t, self.uv, self.tri = [], [], [], [], []

    def quad(self, a, b, c, d, uvs, out):
        """a, b, c, d go round the face; out is roughly the way it looks. Flat shading."""
        pts = [np.array(q, float) for q in (a, b, c, d)]
        normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        if np.dot(normal, out) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
            normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        normal /= np.linalg.norm(normal)
        e1, e2 = pts[1] - pts[0], pts[2] - pts[0]
        d1, d2 = np.subtract(uvs[1], uvs[0]), np.subtract(uvs[2], uvs[0])
        det = d1[0] * d2[1] - d1[1] * d2[0]
        tangent, along_v = (e1 * d2[1] - e2 * d1[1]) / det, (e2 * d1[0] - e1 * d2[0]) / det
        tangent -= normal * np.dot(normal, tangent)
        tangent /= np.linalg.norm(tangent)
        sign = 1.0 if np.dot(np.cross(normal, tangent), along_v) >= 0 else -1.0
        first = len(self.p)
        self.p += pts
        self.uv += uvs
        self.n += [normal] * 4
        self.t += [(*tangent, sign)] * 4
        self.tri += [first, first + 1, first + 2, first, first + 2, first + 3]

    def add_to(self, holder, name, textures):
        pos = np.array(self.p)
        low, high = pos.min(0), pos.max(0)
        mid = (low + high) / 2
        mesh = holder.add(name).set("lod", "i", [0]).add("mesh")
        # a collision shape has positions only, as in vanilla
        for key, values in (("p", pos), ("n", self.n), ("ta", self.t), ("u0", self.uv))[:None if textures else 1]:
            mesh.set(key, "f", np.array(values).ravel().tolist())
        mesh.set("tri", "i", self.tri)
        mesh.set("boundingsphere", "f", [*mid.tolist(), float(np.linalg.norm(pos - mid, axis=1).max())])
        mesh.add("aabb").set("min", "f", low.tolist()).set("max", "f", high.tolist())
        material = mesh.add("material").set("shader", "s", ["standard" if textures else "Collision"])
        for key, texture in zip(("diff", "n", "spec"), textures or ()):
            material.set(key, "s", [texture])
        assert len(pos) < 65536
        return len(self.tri) // 3


def rows(strip):
    top, pixels = STRIPS[strip]
    return top / SHEET, (top + pixels) / SHEET


def build(name, locks, route):
    line, walked = smooth(route, 5 if len(route) > 10 else 1)
    line = np.stack([line[:, 0], MAP_H - line[:, 1]], 1)  # east, north
    centre = (line.min(0) + line.max(0)) / 2
    line = line - centre
    along = np.gradient(line, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    right = np.stack([along[:, 1], -along[:, 0]], 1)

    def at(i, off, y, ahead=0.0):
        q = line[i] + right[i] * off + along[i] * ahead
        return (q[0], y, q[1])

    def flat(v, y=0.0):
        return (v[0], y, v[1])

    stone, water = Shape(), Shape()
    half = WIDTH / 2
    for i in range(len(line) - 1):
        j, s0, s1 = i + 1, walked[i] * 0.5, walked[i + 1] * 0.5
        for side in (-1, 1):
            inner, outer = side * half, side * (half + BANK)
            for strip, a, b, look in (
                ("quay", (inner, TOP), (inner, FOOT), flat(-side * right[i])),
                ("deck", (inner, TOP), (outer, TOP), (0, 1, 0)),
                ("quay", (outer, TOP), (outer, FOOT), flat(side * right[i])),
            ):
                v0, v1 = rows(strip)
                stone.quad(at(i, *a), at(j, *a), at(j, *b), at(i, *b), [(s0, v0), (s1, v0), (s1, v1), (s0, v1)], look)
        for k, (a, b) in enumerate(((-half, 0), (0, half))):
            u0, u1, v0, v1 = walked[i] * 0.1, walked[i + 1] * 0.1, k * 0.5, k * 0.5 + 0.5
            water.quad(at(i, a, WATER), at(j, a, WATER), at(j, b, WATER), at(i, b, WATER),
                       [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 1, 0))

    def box(i, a0, a1, d0, d1, y0, y1, wall, lid):
        corner = [(d0, a0), (d0, a1), (d1, a1), (d1, a0)]
        v0, v1 = rows(wall)
        mid = np.array(at(i, (d0 + d1) / 2, 0, (a0 + a1) / 2))
        for (p, q), (r, s) in zip(corner, corner[1:] + corner[:1]):
            a, b, c, d = at(i, p, y1, q), at(i, r, y1, s), at(i, r, y0, s), at(i, p, y0, q)
            look = (np.array(a) + b) / 2 - mid
            wide = math.dist(a, b) * 0.5
            stone.quad(a, b, c, d, [(0, v0), (wide, v0), (wide, v1), (0, v1)], (look[0], 0, look[2]))
        v0, v1 = rows(lid)
        stone.quad(*(at(i, p, y1, q) for p, q in corner), [(0, v0), (0.3, v0), (0.3, v1), (0, v1)], (0, 1, 0))

    for k in range(locks):
        i = round((len(line) - 1) * (k + 1) / (locks + 1))
        box(i, -0.2, 0.2, -half, half, 0.0, TOP + 0.08, "steel", "deck")
        box(i, -0.5, 0.5, half + 0.5, half + 1.3, -0.1, 0.65, "house", "deck")

    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    holder = root.add("object")
    holder.set("lodperc", "f", [0.0])
    port = ["cwp_port_01_%s.dds" % k for k in ("diffuse", "normal", "properties")]
    faces = stone.add_to(holder, SHAPE % (name, "stone"), port)
    faces += water.add_to(holder, SHAPE % (name, "water"), ["nodiffuse.dds", "nonormal.dds", "nospec.dds"])
    # no trees here: the building's clear_collision_mesh_area goes by this shape (the left bank, the right bank with its huts)
    clear = Shape()
    left, right_side, low, high = -half - 0.7, half + 1.4, 0.05, 1.5
    for i in range(len(line) - 1):
        j = i + 1
        for a, b, look in (
            ((left, high), (right_side, high), (0, 1, 0)), ((left, low), (right_side, low), (0, -1, 0)),
            ((left, high), (left, low), flat(-right[i])), ((right_side, high), (right_side, low), flat(right[i])),
        ):
            clear.quad(at(i, *a), at(j, *a), at(j, *b), at(i, *b), [(0, 0), (1, 0), (1, 1), (0, 1)], look)
    for i, way in ((0, -1), (len(line) - 1, 1)):
        clear.quad(at(i, left, high), at(i, right_side, high), at(i, right_side, low), at(i, left, low),
                   [(0, 0), (1, 0), (1, 1), (0, 1)], flat(way * along[i]))
    clear.add_to(holder, SHAPE % (name, "col"), None)
    root.add("locator")
    print("%s: %d triangles, %.0f map units long, centre %.2f %.2f" % (name, faces, walked[-1], *centre))
    return pdxdata.serialise(root), centre


ASSET = """# Cold War Project: generated by tools/great_lakes/build_models.py
pdxmesh = {
	name = "cwp_canal_%(name)s_mesh"
	file = "cwp_canal_%(name)s.mesh"

	meshsettings = {
		name = "cwp_canal_%(name)s_stoneShape"
		index = 0
		texture_diffuse = "cwp_port_01_diffuse.dds"
		texture_normal = "cwp_port_01_normal.dds"
		texture_specular = "cwp_port_01_properties.dds"
		shader = "standard"
		shader_file = "gfx/FX/pdxmesh.shader"
		additional_shader_defines = { "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" }
	}

	meshsettings = {
		name = "cwp_canal_%(name)s_waterShape"
		index = 0
		texture_diffuse = "nodiffuse.dds"
		texture_normal = "nonormal.dds"
		texture_specular = "nospec.dds"
		shader = "water_canal"
		shader_file = "gfx/FX/pdxwater.shader"
		subpass = Water
		shadow_shader = ""
	}
}

entity = {
	name = "cwp_canal_%(name)s_entity"
	pdxmesh = "cwp_canal_%(name)s_mesh"
}
"""

LOCATOR = """game_object_locator={
	name="cwp_canal_%s_locator"
	clamp_to_water_level=no
	render_under_water=yes
	generated_content=no
	layer="static"
	instances={
		{
			id=1
			position={ %.6f 0.000000 %.6f }
			rotation={ 0.000000 0.000000 0.000000 1.000000 }
			scale={ 1.000000 1.000000 1.000000 }
		}
	}
}
"""


def main():
    routes = json.loads((HERE / "routes.json").read_text())
    folder = MOD / "gfx/models/buildings/canals"
    places = "# Cold War Project: generated by tools/great_lakes/build_models.py\n"
    for name, locks in CANALS.items():
        data, centre = build(name, locks, routes[name])
        (folder / ("cwp_canal_%s.mesh" % name)).write_bytes(data)
        (folder / ("cwp_canal_%s.asset" % name)).write_text(ASSET % {"name": name}, encoding="utf-8", newline="\n")
        places += LOCATOR % (name, *centre)
    (MOD / "gfx/map/map_object_data/cwp_canal_locators.txt").write_bytes(("\ufeff" + places).encode("utf-8"))


if __name__ == "__main__":
    main()
