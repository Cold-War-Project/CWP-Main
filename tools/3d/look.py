"""Render a built model as one picture with several views, for a look while working on it.

    blender --background --factory-startup --python tools/3d/look.py -- FOLDER NAME OUT.png [LEVEL] [VIEWS] [backs]

FOLDER holds NAME.mesh, NAME.asset and the textures. VIEWS is a list of x,y,z[,zoom[,shift[,height]]] directions
separated by semicolons, seen from outside; zoom 3 shows a third of the model, shift (-0.5 to 0.5) moves
along it, -0.5 being the bow or front; height 0 aims at the foot, 1 at the top of the masts. Warships stand on the sea with their guns in place.
"backs" paints the back of every face magenta: the game does not draw backs, so magenta there means a hole.
"""
import ctypes
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np
from mathutils import Matrix, Vector

import pdxblender
import pdxdata
import preview

NAVY = HERE.parent.parent / "gfx/models/military/cwp_navy"
VIEWS = "-1,-1.1,0.7;1,1.2,0.6;-1,0,0.12;-1,-0.8,0.6,3,-0.25;-1,0.8,0.6,3,0.25"
TURRETS = {"battleship": "mount_turret_heavy", "battlecruiser": "mount_turret_twin", "cruiser_gun": "mount_turret_medium"}
TWINS = ("destroyer_gun", "frigate_gun", "corvette_gun", "carrier_fleet", "carrier_escort")
ARMS = ("cruiser_missile", "destroyer_missile", "frigate_missile", "cruiser_aviation", "carrier_super", "carrier_ultra")


def graphics_card(scene):
    """Render on the graphics card where there is one: many models are often looked at side by side."""
    if os.name == "nt":  # a dozen renders at once fill the card's memory and crawl, so two go at a time and the rest queue
        kernel = ctypes.windll.kernel32
        kernel.CreateMutexW.restype = ctypes.c_void_p
        seats = (ctypes.c_void_p * 2)(*(kernel.CreateMutexW(None, False, "cwp_look_%d" % i) for i in range(2)))
        kernel.WaitForMultipleObjects(2, seats, False, 600000)  # given back when this process ends
    settings = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL"):
        try:
            settings.compute_device_type = kind
            settings.refresh_devices()
        except TypeError:
            continue
        cards = [d for d in settings.devices if d.type == kind]
        if cards:
            for d in settings.devices:
                d.use = d in cards
            scene.cycles.device, scene.cycles.denoising_use_gpu = "GPU", True
            return


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    folder, name, out = Path(args[0]), args[1], Path(args[2])
    level = int(args[3]) if len(args) > 3 else 0
    views = [[float(v) for v in view.split(",")] for view in (args[4] if len(args) > 4 else VIEWS).split(";")]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    paint = {}
    backs = "backs" in args[5:]

    def show_backs(mat):
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        mix, side, pink = nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeEmission")
        pink.inputs[0].default_value, pink.inputs[1].default_value = (1, 0, 1, 1), 3
        links.new(side.outputs["Backfacing"], mix.inputs[0])
        links.new(out.inputs[0].links[0].from_socket, mix.inputs[1])
        links.new(pink.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs[0])
        return mat

    def load(where, title, lod):
        # Bridges keep vanilla's file names, so the .asset that names the mesh counts, not one of the same name.
        texts = [f.read_text(encoding="utf-8") for f in [where / (title + ".asset"), *where.glob("*.asset")] if f.exists()]
        text = next(q for q in texts if '"%s.mesh"' % title in q)
        names = [n for n in re.findall(r'texture_diffuse = "(\w+)\.dds"', text) if n.startswith("cwp_")]
        if names[0] not in paint:
            files = [names[0], names[0].split("_diffuse")[0] + "_normal", names[0].split("_diffuse")[0] + "_properties"]
            paint[names[0]] = preview.material(*[str(where / (f + ".dds")) for f in files])
            if backs:
                show_backs(paint[names[0]])
        kept = []
        for obj in pdxblender.import_mesh(str(where / (title + ".mesh"))):
            if obj["lod"] != lod or "decalShape" in obj.name:
                bpy.data.objects.remove(obj)
                continue
            obj.data.materials.append(cloth if "flag" in obj.name else paint[names[0]])
            kept.append(obj)
        return kept

    cloth = bpy.data.materials.new("flag")
    cloth.use_nodes = True
    cloth.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.5, 0.05, 0.05, 1)
    body = load(folder, name, level)
    corners = [o.matrix_world @ Vector(c) for o in body for c in o.bound_box]
    low, high = Vector(map(min, zip(*corners))), Vector(map(max, zip(*corners)))
    ship = name.replace("cwp_warship_", "")
    if ship != name and level == 0:
        root = pdxdata.parse((folder / (name + ".mesh")).read_bytes())
        for spot in [c for o in root.children if o.name == "locator" for c in o.children]:
            if spot.name.startswith(("gun_", "missile_")):
                kind = (TURRETS.get(ship) or ("mount_gun_twin" if ship in TWINS else "mount_gun")) if spot.name.startswith("gun") else "mount_missile" if ship in ARMS else "mount_cell"
                tx = spot.get("tx")
                where = folder if (folder / ("cwp_warship_%s.mesh" % kind)).exists() else NAVY
                for part in load(where, "cwp_warship_" + kind, 0):
                    part.matrix_world = Matrix.Translation((tx[12], tx[14], tx[13])) @ Matrix.Rotation(math.pi if tx[0] < 0 else 0, 4, "Z")

    bpy.ops.mesh.primitive_plane_add(size=400, location=((low.x + high.x) / 2, (low.y + high.y) / 2, 0.0 if ship != name or "ship" in name or "port" in name else low.z - 0.001 if low.z > -0.02 else 0))
    floor = bpy.context.object
    mat = bpy.data.materials.new("floor")
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    sea = ship != name or "ship" in name or "port" in name
    shader.inputs[0].default_value = (0.02, 0.06, 0.08, 1) if sea else (0.16, 0.18, 0.12, 1)
    shader.inputs["Roughness"].default_value = 0.35 if sea else 1
    floor.data.materials.append(mat)
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.5, 0.6, 1)
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(42), 0, math.radians(-60))
    scene.collection.objects.link(sun)
    lens = bpy.data.cameras.new("cam")
    lens.type = "ORTHO"
    cam = bpy.data.objects.new("cam", lens)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 16, True
    graphics_card(scene)
    scene.render.threads_mode, scene.render.threads = "FIXED", 5
    box = [Vector((x, y, z)) for x in (low.x, high.x) for y in (low.y, high.y) for z in (max(low.z, -0.05), high.z)]
    rows = []
    for number, (x, y, z, *more) in enumerate(views):
        look = Vector((x, y, z)).normalized()
        turn = (-look).to_track_quat("-Z", "Y")
        flat = [turn.to_matrix().transposed() @ p for p in box]
        a, b = Vector(map(min, zip(*flat))), Vector(map(max, zip(*flat)))
        centre = turn.to_matrix() @ ((a + b) / 2)
        zoom = more[0] if more else 1
        if len(more) > 1:
            centre.y = (low.y + high.y) / 2 + more[1] * (high.y - low.y)
            centre.x = (low.x + high.x) / 2
        if len(more) > 2:
            centre.z = max(low.z, 0) + more[2] * (high.z - max(low.z, 0))
        wide, tall = b.x - a.x, b.y - a.y
        floor.hide_render = z < 0
        scene.render.resolution_x = 1400
        scene.render.resolution_y = int(min(900, max(260, 1400 * tall / wide * 1.05))) if zoom == 1 else 700
        lens.ortho_scale = max(wide, tall * 1400 / scene.render.resolution_y, scene.render.resolution_y / 1400 * wide) * 1.03 / zoom
        cam.location, cam.rotation_euler = centre + look * 60, turn.to_euler()
        lens.clip_end = 500
        path = out.with_name("%s_%d.png" % (out.stem, number))
        scene.render.filepath = str(path)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError:  # the card's memory is full
            scene.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        picture = bpy.data.images.load(str(path))
        rows.append(np.array(picture.pixels[:]).reshape(picture.size[1], picture.size[0], 4))
        path.unlink()
    sheet = np.concatenate(rows[::-1])
    picture = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
    picture.pixels[:] = sheet.ravel()
    picture.filepath_raw, picture.file_format = str(out), "PNG"
    picture.save()


if __name__ == "__main__":
    main()
