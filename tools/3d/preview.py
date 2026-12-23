"""Render a finished .mesh with its .dds textures, read back from disk, for a look before a game test.

    blender --background --factory-startup --python tools/3d/preview.py -- MESH DIFFUSE NORMAL PROPERTIES OUT.png [LOD]

Writes four daylight views and one at night, without the ground decals. An approximation of the game's shading, not a substitute for an in-game check.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
import numpy as np
from mathutils import Vector

import dds
import pdxblender


def image(path, channels, colour):
    data = dds.load(path)
    flat = np.ones_like(data)
    for i, source in enumerate(channels):
        flat[..., i] = data[..., source] / 255
    out = bpy.data.images.new(Path(path).stem + str(channels), data.shape[1], data.shape[0])
    out.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    out.pixels[:] = flat[::-1].ravel()
    return out


def material(diffuse, normal, properties):
    mat = bpy.data.materials.new("preview")
    if mat.node_tree is None:
        mat.use_nodes = True
    mat.use_backface_culling = True  # a hole in the picture means wrong winding
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    base = nodes.new("ShaderNodeTexImage")
    base.image = image(diffuse, (0, 1, 2), True)
    links.new(base.outputs[0], shader.inputs["Base Color"])
    rest = nodes.new("ShaderNodeTexImage")
    rest.image = image(properties, (3, 1, 2), False)  # roughness, specular, metalness
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(rest.outputs[0], split.inputs[0])
    links.new(split.outputs[0], shader.inputs["Roughness"])
    links.new(split.outputs[2], shader.inputs["Metallic"])
    relief = nodes.new("ShaderNodeTexImage")
    relief.image = image(normal, (1, 3), False)  # x and y; the third channel stays 1
    bump = nodes.new("ShaderNodeNormalMap")
    links.new(relief.outputs[0], bump.inputs["Color"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    lamps = nodes.new("ShaderNodeTexImage")
    lamps.image = image(normal, (2, 2, 2), False)
    tint = nodes.new("ShaderNodeMix")
    tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
    tint.inputs[0].default_value = 1
    tint.inputs[7].default_value = (1.0, 0.5, 0.25, 1)
    links.new(lamps.outputs[0], tint.inputs[6])
    links.new(tint.outputs[2], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0
    return mat


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    mesh, diffuse, normal, properties, out = args[:5]
    level = int(args[5]) if len(args) > 5 else 0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mat = material(diffuse, normal, properties)
    objects = [o for o in pdxblender.import_mesh(mesh)]
    shown = [o for o in objects if o["lod"] == level and "decalShape" not in o.name]
    for obj in objects:
        obj.hide_render = obj not in shown
        obj.data.materials.append(mat)
    points = [Vector(c) for o in shown for c in o.bound_box]
    centre = (Vector(map(min, zip(*points))) + Vector(map(max, zip(*points)))) / 2
    size = max((p - centre).length for p in points)

    world = bpy.data.worlds.new("sky")
    if world.node_tree is None:
        world.use_nodes = True
    next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.42, 0.5, 0.6, 1)
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(40), 0, math.radians(-35))
    scene.collection.objects.link(sun)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = size * 2.1
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = 900, 620
    views = {"front": (-1, -1.3, 0.8), "side": (-1, 0.0, 0.12), "top": (0.01, -0.3, 1), "below": (-0.9, -1.0, -0.8), "night": (-1, -1.3, 0.8)}
    for name, direction in views.items():
        if name == "night":
            sun.data.energy = 0.05
            scene.cycles.samples = 6
            next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0.06
            next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 3
        look = Vector(direction).normalized()
        cam.location = centre + look * size * 4
        cam.rotation_euler = (-look).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(Path(out).with_name("%s_%s.png" % (Path(out).stem, name)))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
