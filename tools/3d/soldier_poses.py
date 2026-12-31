"""Pose skinned soldiers with the game's own animations and render them, with the rifle in the hand.

    blender --background --factory-startup -t 5 --python tools/3d/soldier_poses.py -- GAME_DIR OUT.png SHOT [SHOT ...]

GAME_DIR is the game folder of Victoria 3; its animations are read, never copied. A SHOT is
    mesh,weapon,animation,share,level,view[,zoom[,height[,x]]]   or   ...,view,zoom,bone
mesh and weapon are paths of .mesh files without the ending ("-" for no weapon; a path that starts with "game:" lies in
the game's gfx/models/military), animation is a file name without military_infantry_ and .anim ("bind" for the pose the
mesh is modelled in), share 0..1 the moment within it, view a direction "x:y:z" seen from outside. zoom 1 shows 1.25
units of height, height is where it aims; a bone name instead aims at that bone. Shots stand side by side, "+" as a shot starts a new row. WEAPON_BONE in the
environment names another bone than r_hand_attach.
"""
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import pdxdata

SWAP = [0, 2, 1]  # the game's y is Blender's z


def turned(q):
    x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def animation(path):
    """Bone names and [frame][bone] position, rotation, scale relative to the parent bone."""
    tree = pdxdata.parse(Path(path).read_bytes())
    info, samples = tree.child("info"), tree.child("samples")
    frames = info.get("sa")[0]
    out = []
    for key, wide in (("t", 3), ("q", 4), ("s", 1)):
        moving = [key in bone.get("sa")[0] for bone in info.children]
        track = np.repeat(np.array([bone.get(key)[:wide] for bone in info.children])[None], frames, 0)
        if any(moving):
            track[:, moving] = np.array(samples.get(key)).reshape(frames, sum(moving), -1)[..., :wide]
        out.append(track)
    return [bone.name for bone in info.children], out


def skeleton(path):
    """Names, parents and inverse bind matrices of a skinned mesh's bones."""
    shape = pdxdata.parse(Path(path).read_bytes()).child("object").children[0]
    bones = shape.child("skeleton").children
    inverse = np.tile(np.eye(4), (len(bones), 1, 1))
    inverse[:, :3] = np.array([b.get("tx") for b in bones]).reshape(-1, 4, 3).swapaxes(1, 2)
    return [b.name for b in bones], [(b.get("pa") or [-1])[0] for b in bones], inverse


def pose(names, parents, track, frame):
    """World matrix of each bone in the order of the mesh."""
    listed, (t, q, s) = track
    world = np.tile(np.eye(4), (len(names), 1, 1))
    for i, (name, parent) in enumerate(zip(names, parents)):
        k = listed.index(name)
        local = np.eye(4)
        local[:3, :3], local[:3, 3] = turned(q[frame, k]) * s[frame, k], t[frame, k]
        world[i] = local if parent < 0 else world[parent] @ local
    return world


def read(path, level):
    """Position, normal, uv, triangles, bone numbers and weights of one level."""
    parts = []
    for shape in pdxdata.parse(Path(path).read_bytes()).child("object").children:
        if (shape.get("lod") or [0])[0] == level:
            for m in (c for c in shape.children if c.name == "mesh"):
                skin = m.child("skin")
                parts.append([np.array(m.get("p")).reshape(-1, 3), np.array(m.get("n")).reshape(-1, 3), np.array(m.get("u0")).reshape(-1, 2),
                              np.array(m.get("tri")).reshape(-1, 3), np.array(skin.get("ix")).reshape(-1, 4) if skin else None,
                              np.array(skin.get("w")).reshape(-1, 4) if skin else None])
    base = np.cumsum([0] + [len(p[0]) for p in parts])
    for p, b in zip(parts, base):
        p[3] = p[3] + b
    return [None if parts[0][i] is None else np.concatenate([p[i] for p in parts]) for i in range(6)]


def skinned(mesh, matrices):
    p, n, uv, tri, ix, w = mesh
    use = np.where(ix < 0, 0, w)[..., None, None] * matrices[np.maximum(ix, 0)]
    use = use.sum(1)
    n = np.einsum("nij,nj->ni", use[:, :3, :3], n)
    return np.einsum("nij,nj->ni", use[:, :3, :3], p) + use[:, :3, 3], n / np.linalg.norm(n, axis=1)[:, None], uv, tri


def main():
    import bpy
    from mathutils import Vector

    import dds
    import look as studio
    import preview

    args = sys.argv[sys.argv.index("--") + 1:]
    army = Path(args[0]) / "gfx/models/military"
    out = Path(args[1])
    place = lambda text: army / text[5:] if text.startswith("game:") else Path(text)
    rows = [[]]
    for shot in args[2:]:
        rows.append([]) if shot == "+" else rows[-1].append(shot.split(","))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    paints, tracks = {}, {}

    def paint(path):
        """The mesh's textures; the country's colours are laid on where the mask says so, as in pdxmesh.shader."""
        text = path.with_suffix(".asset").read_text(encoding="utf-8-sig")
        base = text.split('texture_diffuse = "')[1].split('_diffuse.dds"')[0]
        key = path.with_name(base)
        if key not in paints:
            files = [path.with_name(base + "_%s.dds" % end) for end in ("diffuse", "normal", "properties")]
            mat = paints[key] = preview.material(*map(str, files))
            node = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and "diffuse" in n.image.name)
            mask = path.with_name(base + "_masks.dds")
            if mask.exists():
                share = dds.load(mask)[::-1] / 255
                pixels = np.array(node.image.pixels[:]).reshape(*share.shape)
                linear = pixels[..., :3] ** 2.2
                for c, colour in enumerate(((20, 40, 110), (110, 130, 160), (40, 40, 40))):
                    m = share[..., c:c + 1]
                    linear = linear * (1 - m) + linear * (np.array(colour) / 255) ** 2.2 * m * m
                pixels[..., :3] = linear ** (1 / 2.2)
                node.image.pixels[:] = pixels.ravel()
        return paints[key]

    def build(name, p, n, uv, tri, mat, away):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata((p[:, SWAP] + away).tolist(), [], tri[:, SWAP].tolist())
        layer = mesh.uv_layers.new(name="u0")
        corner = np.zeros(len(mesh.loops), int)
        mesh.loops.foreach_get("vertex_index", corner)
        layer.data.foreach_set("uv", np.stack([uv[corner, 0], 1 - uv[corner, 1]], 1).ravel())
        mesh.normals_split_custom_set_from_vertices(n[:, SWAP].tolist())
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)

    bpy.ops.mesh.primitive_plane_add(size=4000)
    mud = bpy.data.materials.new("ground")
    mud.use_nodes = True
    mud.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.13, 0.12, 0.07, 1)
    mud.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    bpy.context.object.data.materials.append(mud)
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.5, 0.6, 1)
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(42), 0, math.radians(-50))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 24, True
    studio.graphics_card(scene)
    scene.render.threads_mode, scene.render.threads = "FIXED", 2
    side = int(os.environ.get("SIDE", 420))
    scene.render.resolution_x = scene.render.resolution_y = side

    pictures, number = [], 0
    for row in rows:
        strip = []
        for body, weapon, move, share, level, view, *more in row:
            bone = more.pop() if more and more[-1][0].isalpha() else None
            zoom, height, across = (list(map(float, more)) + [1, 0.5, 0][len(more):])[:3]
            path = place(body).with_suffix(".mesh")
            names, parents, inverse = skeleton(path)
            if move == "bind":
                bones = np.linalg.inv(inverse)
            else:
                file = army / "infantry/animation" / ("military_infantry_%s.anim" % move)
                if file not in tracks:
                    tracks[file] = animation(file)
                bones = pose(names, parents, tracks[file], int(float(share) * (len(tracks[file][1][0]) - 1)))
            away = np.array([number * 60.0, 0, 0])
            p, n, uv, tri = skinned(read(path, int(level)), bones @ inverse)
            print("%s %s %s: lowest %.3f, highest %.3f, %d triangles" % (path.stem, move, share, p[:, 1].min(), p[:, 1].max(), len(tri)))
            build("body", p, n, uv, tri, paint(path), away)
            if weapon != "-":
                gun = place(weapon).with_suffix(".mesh")
                hand = bones[names.index(os.environ.get("WEAPON_BONE", "r_hand_attach"))]
                levels = {(c.get("lod") or [0])[0] for c in pdxdata.parse(gun.read_bytes()).child("object").children}
                gp, gn, guv, gtri, _, _ = read(gun, min(int(level), max(levels)))
                build("gun", gp @ hand[:3, :3].T + hand[:3, 3], gn @ hand[:3, :3].T, guv, gtri, paint(gun), away)
            look = Vector([float(v) for v in view.split(":")]).normalized()
            cam.data.ortho_scale = 1.25 / zoom
            aim = bones[names.index(bone)][:3, 3][SWAP].tolist() if bone else (across, 0, height)
            cam.location = Vector(away) + Vector(aim) + look * 20
            cam.rotation_euler = (-look).to_track_quat("-Z", "Y").to_euler()
            file = out.with_name("%s_%d.png" % (out.stem, number))
            scene.render.filepath = str(file)
            bpy.ops.render.render(write_still=True)
            shown = bpy.data.images.load(str(file))
            strip.append(np.array(shown.pixels[:]).reshape(side, side, 4))
            file.unlink()
            number += 1
        pictures.append(np.concatenate(strip, 1))
    wide = max(p.shape[1] for p in pictures)
    sheet = np.concatenate([np.pad(p, ((0, 0), (0, wide - p.shape[1]), (0, 0))) for p in pictures[::-1]])
    image = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
    image.pixels[:] = sheet.ravel()
    image.filepath_raw, image.file_format = str(out), "PNG"
    image.save()


if __name__ == "__main__":
    main()
