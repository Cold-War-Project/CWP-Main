"""Paint a loading screen from the mod's own models: build a scene, render it, then lay brush strokes over it.

    blender --background --factory-startup --python tools/3d/loading_screen.py -- SCENE OUT.png [WIDTH] [COPY.dds ...]

SCENE is a name in loading_scenes.SCENES. An OUT ending in .dds is written as DXT5, like the files in gfx/loadingscreens;
each COPY is the same picture at half the size in DXT1, for the files that stand in front of DLC screens.

Everything in the picture comes from the models in gfx/models, shaders written here and random strokes;
there is no photo, no outside art and no generated image in it.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np
from mathutils import Matrix, Vector

import dds
import pdxblender
import preview

MODELS = HERE.parent.parent / "gfx/models"
# What a scene may change before it builds anything
MOOD = dict(
    haze=(0.52, 0.33, 0.27), sun=(0.90, -0.42, 0.34), sun_colour=(1.0, 0.62, 0.33), sun_power=6.5, exposure=0.95, lamps=0.9, sky_power=0.95,
    sky=[(0.0, (0.95, 0.44, 0.17)), (0.08, (0.90, 0.50, 0.25)), (0.17, (0.42, 0.38, 0.38)), (0.32, (0.10, 0.20, 0.32)), (1.0, (0.03, 0.08, 0.18))],
    clouds=[(0.46, (1.15, 0.66, 0.34)), (0.56, (0.70, 0.36, 0.26)), (0.70, (0.17, 0.17, 0.23))], cover=(0.44, 0.62), cloud_size=0.62, near=14, far=75)
materials, meshes = {}, {}


def nodes_of(block):
    if block.node_tree is None:
        block.use_nodes = True
    return block.node_tree.nodes, block.node_tree.links


def add_haze(mat, near=None, far=None, most=0.93):
    """Fade a material into the evening air with distance from the camera."""
    nodes, links = nodes_of(mat)
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    old = out.inputs[0].links[0].from_socket
    camera = nodes.new("ShaderNodeCameraData")
    near, far = near or MOOD["near"], far or MOOD["far"]
    scale = nodes.new("ShaderNodeMapRange")
    scale.inputs[1].default_value, scale.inputs[2].default_value, scale.inputs[4].default_value = near, far, most
    air = nodes.new("ShaderNodeEmission")
    air.inputs[0].default_value = (*MOOD["haze"], 1)
    mix = nodes.new("ShaderNodeMixShader")
    links.new(camera.outputs["View Distance"], scale.inputs[0])
    links.new(scale.outputs[0], mix.inputs[0])
    links.new(old, mix.inputs[1])
    links.new(air.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs[0])


def plain(name, colour, rough=0.9):
    mat = bpy.data.materials.new(name)
    nodes, _ = nodes_of(mat)
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = rough
    return mat


def texture_file(path, texture, part):
    file = path.with_name("%s_%s.dds" % (texture, part))
    return file if file.exists() else path.with_name("%s_%s_01.dds" % (texture, part))  # the airliners come in liveries


def model(name, texture):
    """The LOD 0 shapes of a model, without decals, each as (mesh, floats)."""
    if (name, texture) in meshes:
        return meshes[name, texture]
    path = next(MODELS.rglob(name + ".mesh"))
    if texture not in materials:
        mat = preview.material(*[str(texture_file(path, texture, part)) for part in ("diffuse", "normal", "properties")])
        mat.use_backface_culling = False
        next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = MOOD["lamps"]
        add_haze(mat)
        materials[texture] = mat
    kept = []
    for obj in pdxblender.import_mesh(str(path)):
        if obj["lod"] == 0 and "decal" not in obj.name.lower():
            obj.data.materials.append(materials[texture])
            kept.append((obj.name, obj.data))
        bpy.data.objects.remove(obj)
    meshes[name, texture] = kept
    return kept


def put(name, texture, x, y, z=0.0, turn=0.0, scale=1.0, pick=None):
    for i, (_, mesh) in enumerate(model(name, texture)):
        if pick is not None and i != pick:
            continue
        obj = bpy.data.objects.new(name, mesh)
        obj.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(scale, 4)
        bpy.context.scene.collection.objects.link(obj)


def sheet_of(name, half, z, mat, cuts=0, height=None, centre=(0, 0)):
    n = cuts + 2
    xs = np.linspace(-half[0], half[0], n) + centre[0]
    ys = np.linspace(-half[1], half[1], n) + centre[1]
    verts = [(x, y, z + (height(x, y) if height else 0)) for y in ys for x in xs]
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.shade_smooth()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, mesh))


def water(colour=(0.012, 0.040, 0.048), grain=1.0, waves=1.0, half=300):
    mat = plain("water", colour, 0.10)
    nodes, links = nodes_of(mat)
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    place = nodes.new("ShaderNodeNewGeometry")
    normal = None
    for size, strength in ((0.8 / grain, 0.30 * waves), (3.2 / grain, 0.22 * waves), (11.0 / grain, 0.10 * waves)):
        stretch = nodes.new("ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = (size * 0.55, size, size)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = 0.5 / size
        links.new(place.outputs["Position"], stretch.inputs[0])
        links.new(stretch.outputs[0], noise.inputs["Vector"])
        links.new(noise.outputs[0], bump.inputs["Height"])
        if normal:
            links.new(normal, bump.inputs["Normal"])
        normal = bump.outputs[0]
    links.new(normal, shader.inputs["Normal"])
    add_haze(mat, MOOD["near"] * 1.8, MOOD["far"] * 1.75)
    sheet_of("water", (half, half), 0.0, mat)


def sky():
    world = bpy.data.worlds.new("sky")
    nodes, links = nodes_of(world)
    back = next(n for n in nodes if n.type == "BACKGROUND")
    where = nodes.new("ShaderNodeNewGeometry")  # incoming points from the sky to the eye
    part = nodes.new("ShaderNodeSeparateXYZ")
    links.new(where.outputs["Incoming"], part.inputs[0])

    def maths(kind, a, b):
        n = nodes.new("ShaderNodeMath")
        n.operation = kind
        for socket, value in zip(n.inputs, (a, b)):
            if isinstance(value, (int, float)):
                socket.default_value = value
            else:
                links.new(value, socket)
        return n.outputs[0]

    def ramp(source, stops):
        n = nodes.new("ShaderNodeValToRGB")
        while len(n.color_ramp.elements) < len(stops):
            n.color_ramp.elements.new(0.5)
        for e, (at, colour) in zip(n.color_ramp.elements, stops):
            e.position, e.color = at, (*colour, 1)
        links.new(source, n.inputs[0])
        return n.outputs[0]

    up = maths("MULTIPLY", part.outputs[2], -1.0)
    base = ramp(up, MOOD["sky"])
    flat = maths("ADD", maths("MAXIMUM", up, 0.0), 0.10)
    spot = nodes.new("ShaderNodeCombineXYZ")
    links.new(maths("DIVIDE", part.outputs[0], flat), spot.inputs[0])
    links.new(maths("DIVIDE", part.outputs[1], flat), spot.inputs[1])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = MOOD["cloud_size"]
    noise.inputs["Detail"].default_value = 7
    noise.inputs["Roughness"].default_value = 0.56
    noise.inputs["Distortion"].default_value = 0.5
    links.new(spot.outputs[0], noise.inputs["Vector"])
    cover = ramp(noise.outputs[0], [(MOOD["cover"][0], (0, 0, 0)), (MOOD["cover"][1], (1, 1, 1))])
    tone = ramp(noise.outputs[0], MOOD["clouds"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(maths("MULTIPLY", cover, 0.85), mix.inputs[0])
    links.new(base, mix.inputs[6])
    links.new(tone, mix.inputs[7])
    links.new(mix.outputs[2], back.inputs[0])
    back.inputs[1].default_value = MOOD["sky_power"]
    bpy.context.scene.world = world


def render(build, path, width, height=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    eye, target, lens = build()
    sky()
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy, lamp.color, lamp.angle = MOOD["sun_power"], MOOD["sun_colour"], math.radians(1.5)
    sun = bpy.data.objects.new("sun", lamp)
    sun.rotation_euler = Vector(MOOD["sun"]).to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = lens
    cam.data.clip_end = 20000
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    cards = bpy.context.preferences.addons["cycles"].preferences
    try:
        cards.compute_device_type = "OPTIX"
        cards.get_devices()
        for device in cards.devices:
            device.use = device.type == "OPTIX"
        scene.cycles.device = "GPU"
    except TypeError:
        scene.cycles.device = "CPU"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = MOOD["exposure"]
    scene.render.resolution_x, scene.render.resolution_y = width, height or width * 9 // 16
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def load(path):
    image = bpy.data.images.load(str(path))
    w, h = image.size
    data = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(h, w, 4)[::-1, :, :3].copy()


def save(data, path):
    h, w = data.shape[:2]
    image = bpy.data.images.new("out", w, h)
    full = np.ones((h, w, 4), np.float32)
    full[..., :3] = np.clip(data, 0, 1)
    image.pixels.foreach_set(full[::-1].ravel())
    image.filepath_raw, image.file_format = str(path), "PNG"
    image.save()


def blur(a, r):
    r = max(1, int(round(r)))
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0)] * a.ndim
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
            n = a.shape[axis]
            a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis) - np.take(c, np.arange(n), axis)) / (2 * r + 1)).astype(np.float32)
    return a


def paint(picture, seed=3, unit=None):
    """Lay strokes from a broad brush to a fine one, each along the form below it, finer ones only where detail asks for them."""
    rng = np.random.default_rng(seed)
    h, w = picture.shape[:2]
    unit = unit or w / 1920
    grey = picture @ np.float32((0.3, 0.59, 0.11))
    soft = blur(grey, 1.5 * unit)
    gy, gx = np.gradient(soft)
    xx, yy, xy = (blur(v, 5 * unit) for v in (gx * gx, gy * gy, gx * gy))
    angle = 0.5 * np.arctan2(2 * xy, xx - yy) + math.pi / 2
    clear = np.hypot(xx - yy, 2 * xy) / (xx + yy + 1e-7)
    drift = blur(rng.standard_normal((h, w)).astype(np.float32), 60 * unit)
    drift *= 0.35 / drift.std()
    angle = np.where(clear * np.sqrt(xx + yy) > 0.002, angle, drift)  # flat areas: loose, mostly level strokes

    canvas = blur(picture, 24 * unit) * 0.92
    relief = np.zeros((h, w), np.float32)
    for wide, long, limit, wobble in ((30, 130, 0, 0.030), (15, 72, 0.026, 0.030), (8, 40, 0.028, 0.028), (4, 22, 0.024, 0.025), (2.2, 11, 0.022, 0.015)):
        wide, long = wide * unit, long * unit
        reference = blur(picture, max(wide * 0.22, 0.6)) if wide > 2.5 * unit else picture
        step = max(wide * 0.52, 1)
        ys, xs = np.meshgrid(np.arange(0, h, step), np.arange(0, w, step), indexing="ij")
        ys = np.clip(ys.ravel() + rng.uniform(-step, step, ys.size) * 0.6, 0, h - 1).astype(int)
        xs = np.clip(xs.ravel() + rng.uniform(-step, step, xs.size) * 0.6, 0, w - 1).astype(int)
        if limit:
            gap = blur(np.abs(canvas - reference).mean(-1), max(wide * 0.3, 1))
            keep = gap[ys, xs] > limit
            ys, xs = ys[keep], xs[keep]
        order = rng.permutation(len(ys))
        nl, nw = max(int(long * 1.3), 4), max(int(wide * 1.5), 3)
        u, v = np.meshgrid(np.linspace(-0.5, 0.5, nl), np.linspace(-0.5, 0.5, nw), indexing="ij")
        for start in range(0, len(order), 4000):
            pick = order[start:start + 4000]
            y, x = ys[pick], xs[pick]
            turn = angle[y, x] + rng.normal(0, 0.10, len(pick))
            size = rng.uniform(0.55, 1.1, len(pick))
            c, s = np.cos(turn), np.sin(turn)
            bend = rng.normal(0, 0.10, len(pick))
            ends = rng.uniform(0.34, 0.5, (len(pick), 1, nw))  # ragged ends
            along = u[None] * (long * size)[:, None, None]
            across = v[None] * wide * (0.8 + 0.4 * size)[:, None, None] + (u[None] ** 2) * (long * bend)[:, None, None]
            px = np.rint(x[:, None, None] + along * c[:, None, None] - across * s[:, None, None]).astype(int)
            py = np.rint(y[:, None, None] + along * s[:, None, None] + across * c[:, None, None]).astype(int)
            good = (np.abs(u)[None] < ends) & (px >= 0) & (px < w) & (py >= 0) & (py < h)
            bristle = rng.normal(0, 1, (len(pick), 1, nw)) * (0.6 + 0.8 * (u[None] + 0.5))
            colour = reference[y, x] * (1 + rng.normal(0, wobble, (len(pick), 1)) + rng.normal(0, wobble * 0.22, (len(pick), 3)))
            shade = 1 + bristle * wobble * 0.7
            where = (py * w + px)[good]
            tint = (colour[:, None, None, :] * shade[..., None])[good]
            canvas.reshape(-1, 3)[where] = tint * 0.88 + canvas.reshape(-1, 3)[where] * 0.12
            relief.reshape(-1)[where] = np.broadcast_to((bristle * 0.5 + (0.5 - np.abs(v))[None] * 2), good.shape)[good]
    canvas = canvas * 0.80 + picture * 0.20  # keeps thin lines such as rigging readable
    relief = blur(relief, max(0.7 * unit, 1))
    dy, dx = np.gradient(relief)
    canvas *= (1 + np.clip((dx + dy) * 0.10 * unit, -0.10, 0.10))[..., None]
    weave = blur(rng.standard_normal((h, w)).astype(np.float32), 1)
    canvas *= (1 + weave / weave.std() * 0.010)[..., None]
    y, x = np.mgrid[0:h, 0:w]
    canvas *= (1.03 - 0.22 * ((x / w - 0.5) ** 2 * 2 + (y / h - 0.5) ** 2 * 2))[..., None]
    return canvas


def finish(picture, unit=None):
    """From render to painting; unit: how many pixels stand for one of a 1920 wide picture."""
    picture = picture + (picture * picture * (3 - 2 * picture) - picture) * 0.55  # contrast
    grey = picture.mean(-1, keepdims=True)
    return np.clip(paint(np.clip(grey + (picture - grey) * 1.22, 0, 1), unit=unit), 0, 1)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    sys.modules["loading_screen"] = sys.modules["__main__"]  # one set of moods and materials
    import loading_scenes
    out = Path(args[1])
    width = int(args[2]) if len(args) > 2 else 3840
    raw = out.with_name(out.stem + "_raw.png")
    render(loading_scenes.SCENES[args[0]], raw, width)
    done = finish(load(raw))
    if out.suffix == ".dds":
        full = np.full((*done.shape[:2], 4), 255, np.uint8)
        full[..., :3] = np.rint(done * 255)
        dds.save(out, full, "DXT5", mips=False)
        save(done, out.with_suffix(".png"))
        half = (done[::2, ::2] + done[1::2, ::2] + done[::2, 1::2] + done[1::2, 1::2]) / 4 * 255
        for copy in args[3:]:
            dds.save(copy, half, "DXT1", mips=False)
        raw.unlink()
    else:
        save(done, out)


if __name__ == "__main__":
    main()