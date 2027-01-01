"""Move static meshes between Blender and Clausewitz .mesh files (run inside Blender).

Blender is right-handed with z up, the game left-handed with y up, so a point (x, y, z)
in Blender is (x, z, y) in the game. Vehicles face -y in Blender (-z in the game).
Skeletons and animation are not written.
"""
import math
import ctypes
import os
from pathlib import Path

import bpy
import numpy as np

import pdxdata

if os.name == "nt" and bpy.app.background:
    # Builds and renders often run a dozen at a time: they give way to whatever else the PC is doing.
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    kernel.SetPriorityClass(ctypes.c_void_p(kernel.GetCurrentProcess()), 0x4000)  # below normal


def _corners(obj):
    """Position, normal, uv for each triangle corner, in game space and winding."""
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    co = np.array([obj.matrix_world @ v.co for v in mesh.vertices])
    turn = obj.matrix_world.to_3x3().inverted().transposed()
    normals = np.array([(turn @ n.vector).normalized() for n in mesh.corner_normals])
    uvs = np.array([d.uv for d in mesh.uv_layers.active.data])
    loops = np.array([t.loops for t in mesh.loop_triangles])[:, [0, 2, 1]]
    verts = np.array([loop.vertex_index for loop in mesh.loops])[loops]
    pos, nor, uv = co[verts][..., [0, 2, 1]], normals[loops][..., [0, 2, 1]], uvs[loops]
    uv = np.stack([uv[..., 0], 1 - uv[..., 1]], -1)
    obj.to_mesh_clear()
    return pos, nor, uv


def _build(objects):
    parts = [_corners(o) for o in objects]
    pos, nor, uv = (np.concatenate([p[i] for p in parts]) for i in range(3))
    area = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)
    keep = area > 1e-10
    pos, nor, uv = pos[keep], nor[keep], uv[keep]
    e1, e2 = pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    flat = np.abs(det) < 1e-12
    safe = np.where(flat, 1, det)[:, None]
    tangent = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / safe
    bitangent = (e2 * d1[:, :1] - e1 * d2[:, :1]) / safe
    tangent[flat] = e1[flat]
    sign = np.sign((np.cross(nor[:, 0], tangent) * bitangent).sum(1))
    sign[sign == 0] = 1

    # One vertex per distinct position, normal, uv and tangent sign.
    corner = np.concatenate([pos.reshape(-1, 3), nor.reshape(-1, 3), uv.reshape(-1, 2),
                             np.repeat(sign, 3)[:, None]], 1)
    _, first, index = np.unique(np.round(corner, 5), axis=0, return_index=True, return_inverse=True)
    index = index.reshape(-1)
    data = corner[first]
    summed = np.zeros((len(data), 3))
    np.add.at(summed, index, np.repeat(tangent / (np.linalg.norm(tangent, axis=1)[:, None] + 1e-20), 3, 0))
    n = data[:, 3:6]
    summed -= n * (summed * n).sum(1)[:, None]
    weak = np.linalg.norm(summed, axis=1) < 1e-6
    summed[weak] = np.cross(n[weak], np.where(np.abs(n[weak][:, :1]) < 0.9, [[1, 0, 0]], [[0, 1, 0]]))
    summed /= np.linalg.norm(summed, axis=1)[:, None]
    return data, np.concatenate([summed, data[:, 8:9]], 1), index


def export_shapes(path, shapes, percent, locators=None):
    """Write a .mesh file.

    shapes   (shape name, level of detail, Blender objects, three texture files, shader)
    percent  share of the screen's height below which each level takes over; 0 for the first
    locators {name: (x, y, z)} in Blender space, facing -y; a fourth value turns one: 180 (aft), "up", or
        ("raised", degrees) for a gun's barrel
    """
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    holder = root.add("object")
    holder.set("lodperc", "f", percent)
    for name, level, objects, textures, shader in shapes:
        data, tangents, tris = _build(objects)
        if len(data) > 65535:
            raise ValueError("%s has %d vertices; keep it under 65536" % (name, len(data)))
        pos = data[:, :3]
        low, high = pos.min(0), pos.max(0)
        centre = (low + high) / 2
        mesh = holder.add(name).set("lod", "i", [level]).add("mesh")
        mesh.set("p", "f", pos.ravel().tolist()).set("n", "f", data[:, 3:6].ravel().tolist())
        mesh.set("ta", "f", tangents.ravel().tolist()).set("u0", "f", data[:, 6:8].ravel().tolist())
        if "flag" in shader:  # the waving and the country's flag read the second set, 0..1 across the cloth from the staff
            mesh.set("u1", "f", data[:, 6:8].ravel().tolist())
        mesh.set("tri", "i", tris.tolist())
        mesh.set("boundingsphere", "f", [*centre.tolist(), float(np.linalg.norm(pos - centre, axis=1).max())])
        mesh.add("aabb").set("min", "f", low.tolist()).set("max", "f", high.tolist())
        material = mesh.add("material").set("shader", "s", [shader])
        for key, texture in zip(("diff", "n", "spec"), textures):
            material.set(key, "s", [texture])
        print("%s: %d vertices, %d triangles" % (name, len(data), len(tris) // 3))
    spots = root.add("locator")
    for name, (x, y, z, *turn) in (locators or {}).items():
        if turn and isinstance(turn[0], tuple):
            half = math.radians(turn[0][1]) / 2
            c, s = math.cos(2 * half), math.sin(2 * half)
            spot = spots.add(name).set("p", "f", [x, z, y]).set("q", "f", [-math.sin(half), 0, 0, -math.cos(half)])
            spot.set("tx", "f", [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, x, z, y, 1])
            continue
        if turn:  # only the matrix, like vanilla's modular warships
            axes = {180: [-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 0], "up": [1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0]}[turn[0]]
            spots.add(name).set("tx", "f", [*axes, x, z, y, 1])
            continue
        spot = spots.add(name).set("p", "f", [x, z, y]).set("q", "f", [0, 0, 0, -1])
        spot.set("tx", "f", [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, z, y, 1])
    Path(path).write_bytes(pdxdata.serialise(root))


def export_mesh(path, name, lods, textures, percent=(0.0, 12.0, 6.0), shader="standard"):
    """One shape per level of detail. lods: a list of objects for each; textures: diffuse,
    normal, properties. Returns the shape names, which the .asset's meshsettings must repeat.
    """
    shapes = [("%s_LOD_%dShape" % (name, i), i, objects, textures, shader) for i, objects in enumerate(lods)]
    export_shapes(path, shapes, percent[:len(lods)])
    return [shape[0] for shape in shapes]


def import_mesh(path):
    """Load every shape of a .mesh file as a Blender object, for checking an export."""
    objects = []
    for holder in pdxdata.parse(Path(path).read_bytes()).children:
        if holder.name != "object":
            continue
        for shape in holder.children:
            for part in (c for c in shape.children if c.name == "mesh"):
                if part.get("n") is None:  # a collision shape: positions only
                    continue
                pos = np.array(part.get("p")).reshape(-1, 3)[:, [0, 2, 1]]
                nor = np.array(part.get("n")).reshape(-1, 3)[:, [0, 2, 1]]
                uv = np.array(part.get("u0")).reshape(-1, 2)
                tris = np.array(part.get("tri")).reshape(-1, 3)[:, [0, 2, 1]]
                mesh = bpy.data.meshes.new(shape.name)
                mesh.from_pydata(pos.tolist(), [], tris.tolist())
                layer = mesh.uv_layers.new(name="u0")
                for loop in mesh.loops:
                    u, v = uv[loop.vertex_index]
                    layer.data[loop.index].uv = (u, 1 - v)
                mesh.normals_split_custom_set_from_vertices(nor.tolist())
                obj = bpy.data.objects.new(shape.name, mesh)
                bpy.context.scene.collection.objects.link(obj)
                obj["lod"] = (shape.get("lod") or [0])[0]
                objects.append(obj)
    return objects
