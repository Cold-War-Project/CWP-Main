"""Quick look at a finished garment in Blender (Cycles, on the graphics card): front, both three-quarters, side and back,
with vanilla's coat in a second row, in a named pose and body shape.
    python3 blender_preview.py ENTITY [--pose idle8_1] [--frame 40] [--shape fat=1,old=0.4] [--out x.png]
        --beside A,B,C   the entities of the second row; "none": no second row
        --row 0..1       the character's random number (row of the colour palette); --pattern N: which of the variation's patterns
        --camera NAME    camera of portrait_cameras.txt; --zoom F, --lift CM (higher or lower), --size WxH, --views 0,40,...
        --clay           grey cloth: shape and relief only
Files, pose, body shapes, camera, lights and tone curve come from gameview.py. What differs: light and shadow are traced and all
of the game's lights are taken as distant, and the relief of the weave's own pattern texture is left out. So it is for shape and
folds; gameview.py stays the measure for the game's own look.
CWP_BLENDER names the program, if it is neither on the PATH nor in its usual folder.
CWP_CLOTHES_THREADS: at most so many processor threads (default: all).
"""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # Blender does not look there by itself
import threads  # before numpy                                       # noqa: E402
import numpy as np                                                   # noqa: E402

VIEWS = (0, 40, -40, 90, 180)
VANILLA = "male_waistcoat_european_02_entity,male_civilian_coat_european_02_entity,male_legwear_european_01_entity"


# ================================================================ inside Blender
def inside(folder):
    import bpy
    d = json.loads((folder / "scene.json").read_text(encoding="utf-8"))
    A = np.load(folder / "scene.npz")
    s = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)

    def image(name, a, data):
        im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True, float_buffer=True, is_data=data)
        im.colorspace_settings.name = "Non-Color" if data else "Linear Rec.709"
        im.alpha_mode = "CHANNEL_PACKED"
        im.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel())
        im.update()
        return im

    def material(i):
        m = bpy.data.materials.new("m%d" % i)
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        new, link = t.nodes.new, t.links.new

        def tex(kind, data):
            n = new("ShaderNodeTexImage")
            n.image = image("%s%d" % (kind, i), A["%s%d" % (kind, i)].astype(np.float32), data)
            return n

        def attribute(name):
            n = new("ShaderNodeAttribute")
            n.attribute_name = name
            return n.outputs["Vector"]

        def split(n):
            c = new("ShaderNodeSeparateColor")
            link(n.outputs["Color"], c.inputs[0])
            return c.outputs

        dif, nrm, prp = tex("dif", False), tex("nrm", True), tex("prp", True)
        b = new("ShaderNodeBsdfPrincipled")
        link(dif.outputs["Color"], b.inputs["Base Color"])
        p, q = split(prp), split(nrm)
        link(p[0], b.inputs["Roughness"])
        link(p[1], b.inputs["Specular IOR Level"])
        link(p[2], b.inputs["Metallic"])
        total = None
        for k, name in enumerate("tbn"):                                 # the game's own tangents, not Blender's
            v = new("ShaderNodeVectorMath")
            v.operation = "SCALE"
            link(attribute(name), v.inputs[0])
            link(q[k], v.inputs["Scale"])
            if total is not None:
                a = new("ShaderNodeVectorMath")
                link(total, a.inputs[0])
                link(v.outputs[0], a.inputs[1])
                v = a
            total = v.outputs[0]
        unit = new("ShaderNodeVectorMath")
        unit.operation = "NORMALIZE"
        link(total, unit.inputs[0])
        link(unit.outputs[0], b.inputs["Normal"])
        # the game draws no cloth from behind
        clear, mix, geo, out = new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader"), new("ShaderNodeNewGeometry"), new("ShaderNodeOutputMaterial")
        link(b.outputs[0], mix.inputs[1])
        link(clear.outputs[0], mix.inputs[2])
        if d["cut"][i]:
            hole = new("ShaderNodeMath")
            hole.operation = "LESS_THAN"
            link(dif.outputs["Alpha"], hole.inputs[0])
            link(hole.outputs[0], mix.inputs[0])
        else:
            # nor does it cast a shadow, as seen from the light: a shadow ray comes from the other side
            ray, side = new("ShaderNodeLightPath"), new("ShaderNodeMath")
            side.operation = "COMPARE"                                   # a - b within c: 1 where both are the same
            side.inputs[2].default_value = 0.5
            turned = new("ShaderNodeMath")
            turned.operation = "SUBTRACT"
            turned.inputs[0].default_value = 1
            link(geo.outputs["Backfacing"], side.inputs[0])
            link(ray.outputs["Is Shadow Ray"], side.inputs[1])
            link(side.outputs[0], turned.inputs[1])
            link(turned.outputs[0], mix.inputs[0])
        link(mix.outputs[0], out.inputs[0])
        return m

    figures = []
    for i, figure in enumerate(d["figure"]):
        P, T, U = A["p%d" % i], A["tri%d" % i], A["uv%d" % i]
        me = bpy.data.meshes.new("g%d" % i)
        me.from_pydata(P.tolist(), [], T.tolist())
        me.uv_layers.new(name="UV").data.foreach_set("uv", U[T].astype(np.float32).ravel())
        for name in "tbn":
            me.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", A["%s%d" % (name, i)].astype(np.float32).ravel())
        me.shade_smooth()
        me.materials.append(material(i))
        o = bpy.data.objects.new("g%d" % i, me)
        s.collection.objects.link(o)
        figures.append((o, figure))

    from mathutils import Matrix, Vector
    for l in d["lights"]:
        L = bpy.data.lights.new("sun", "SUN")
        L.energy, L.color, L.angle = l["energy"], l["colour"], math.radians(1.5)
        L.use_shadow = l["shadow"]
        o = bpy.data.objects.new("sun", L)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector(l["dir"]).to_track_quat("Z", "Y")     # a sun shines along its own -z
        s.collection.objects.link(o)
    w = s.world or bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    env, back, out = t.nodes.new("ShaderNodeTexEnvironment"), t.nodes.new("ShaderNodeBackground"), t.nodes.new("ShaderNodeOutputWorld")
    env.image = image("sky", A["sky"], False)
    t.links.new(env.outputs[0], back.inputs[0])
    t.links.new(back.outputs[0], out.inputs[0])

    c = bpy.data.cameras.new("c")
    cam = bpy.data.objects.new("c", c)
    s.collection.objects.link(cam)
    s.camera = cam
    c.sensor_fit, c.angle = "VERTICAL", d["fov"]
    c.clip_start = 0.05
    r = s.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = *d["size"], 100
    r.film_transparent = True
    r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.color_mode = "OPEN_EXR", "32", "RGBA"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces, s.cycles.transparent_max_bounces = d["samples"], True, 3, 32
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        cards = [x for x in prefs.devices if x.type == kind]
        if cards:
            for x in prefs.devices:
                x.use = x.type == kind
            s.cycles.device = "GPU"
            print("preview: %s on %s" % (kind, cards[0].name), flush=True)
            break
    else:
        print("preview: no graphics card found, drawing on the processor", flush=True)
    for f, views in enumerate(d["cameras"]):
        for o, figure in figures:
            o.hide_render = figure != f
        for v, m in enumerate(views):
            cam.matrix_world = Matrix(m)
            r.filepath = str(folder / ("%d_%d.exr" % (f, v)))
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(r.filepath)
            a = np.empty(len(im.pixels), np.float32)
            im.pixels.foreach_get(a)
            np.save(folder / ("%d_%d.npy" % (f, v)), a.reshape(im.size[1], im.size[0], 4)[::-1])


# ================================================================ outside
def blender():
    import shutil
    for p in (os.environ.get("CWP_BLENDER"), shutil.which("blender")):
        if p:
            return p
    number = lambda p: [int(k) for k in p.parent.name.split()[-1].split(".") if k.isdigit()]
    found = sorted(Path(os.environ.get("ProgramFiles", "/nowhere")).glob("Blender Foundation/Blender */blender.exe"), key=number)
    if not found:
        raise SystemExit("Blender not found: name it in CWP_BLENDER")
    return str(found[-1])


def turn_axes(a):
    """The game's axes (x right, y up, z away) to Blender's (x right, y away, z up)."""
    return np.asarray(a)[..., [0, 2, 1]]


def painted(b, i):
    """Diffuse (dyed as in the game), normal and properties of material i as pictures over its first texture layout."""
    import gamerender as gr
    from scipy.ndimage import distance_transform_edt
    m, (pos, nor, tan, bit, uv0, uv1) = b.materials[i], b.v[i]
    level = lambda k: b.levels[m["tex"][k]][0]
    h, w = level(0).shape[:2]
    tri = b.t[i] - b.start[i]
    corner = tri.ravel()                                                 # every triangle on its own, moved into the picture
    U = uv0[corner].reshape(-1, 3, 2)
    U = (U - np.floor(U.mean(1, keepdims=True))).reshape(-1, 2)
    t = np.arange(len(corner)).reshape(-1, 3)
    cross = lambda P: (P[t[:, 1], 0] - P[t[:, 0], 0]) * (P[t[:, 2], 1] - P[t[:, 0], 1]) - (P[t[:, 2], 0] - P[t[:, 0], 0]) * (P[t[:, 1], 1] - P[t[:, 0], 1])
    S = U * [w, h]
    t = np.where(cross(S)[:, None] < 0, t[:, [0, 2, 1]], t)
    toff, tdim, flat, o = np.zeros((len(b.levels), 14), np.int64), np.ones((len(b.levels), 3), np.int64), [], 0
    used = {k for k in m["tex"] if k >= 0} | ({int(k) for k in m["pat"][:, 4:7].ravel()} if "pat" in m else set())
    for k in used:
        tdim[k] = b.levels[k][0].shape[1], b.levels[k][0].shape[0], len(b.levels[k])
        for j, a in enumerate(b.levels[k]):
            toff[k, j] = o
            flat.append(a.ravel())
            o += a.size
    tex = np.concatenate(flat).astype(np.float32)
    one, zero = np.ones(len(corner)), np.zeros(len(t), np.int64)
    ids, _, b0, b1 = gr.raster(S[:, 0], S[:, 1], one, t, zero, np.array([-1]), U, tex, toff, tdim, w, h, 16, 0.0)
    px = np.maximum(np.abs(cross(S)), 1e-9)
    lod = lambda P: 0.5 * np.log2(np.maximum(np.abs(cross(P)), 1e-14) / px)
    pat = m.get("pat", np.zeros((4, 8)))[None].astype(float).copy()
    pat[:, :, 0] = np.where(pat[:, :, 0] == 0, 1, pat[:, :, 0])
    V1 = uv1[corner]
    take = lambda a: a[corner].astype(float)
    dif = gr.shade(ids, b0, b1, take(pos), take(nor), take(tan), take(bit), U, V1, t, zero, np.array([m["tex"]], np.int64), np.array([m["kind"]], np.int64),
                   np.array([m.get("pal", np.ones(3))], float), np.array([m.get("interval", (0.0, 1.0))], float), pat, np.asarray(m.get("row", np.ones((16, 3))), float)[None],
                   lod(U), lod(V1), tex, toff, tdim, np.zeros(18, np.float32), np.zeros(1, np.int64), 1, 0.0, np.zeros(3), np.zeros((3, 17)),
                   np.zeros((1, 1), np.float32), np.eye(4), 1.0, 0.0, 3)[0]
    near = distance_transform_edt(ids < 0, return_distances=False, return_indices=True)      # carried on past the seams of the layout
    dif = np.dstack([dif[near[0], near[1]], level(0)[..., 3]])
    g = level(1)
    x, y = g[..., 1] * 2 - 1, -(g[..., 3] * 2 - 1)
    nrm = np.dstack([x, y, np.sqrt(np.maximum(0, 1 - x * x - y * y)), np.ones_like(x)])
    prp = level(2).copy()
    if "pat" in m:                                                       # the pattern's own properties replace the garment's: their mean
        mask = level(4)
        mask = mask[(np.arange(prp.shape[0]) * mask.shape[0]) // prp.shape[0]][:, (np.arange(prp.shape[1]) * mask.shape[1]) // prp.shape[1]]
        for k in range(4):
            if mask[..., k].any() and m["pat"][k].any():
                mean = b.levels[int(m["pat"][k, 6])][0].reshape(-1, 4).mean(0)
                prp += (mean - prp) * mask[..., k:k + 1]
    # Blender's 0.5 is a specular colour of 0.04, the game's is 0.25 x green
    prp = np.dstack([np.clip(prp[..., 3], 0, 1), np.clip(0.25 * prp[..., 1] / 0.08, 0, 1), np.clip(prp[..., 2], 0, 1), np.ones(prp.shape[:2])])
    return dif, nrm, prp


def sky(e, wide=256):
    """The game's cube map as a picture round the figure, in Blender's axes."""
    import gamerender as gr
    from gamefiles import dds
    from gameview import GAME
    cube = dds(str(GAME / e["cube"]))
    lv = min(2, len(cube[0]) - 1)
    a = np.stack([cube[i][lv][..., :3] for i in range(6)]) ** 2.2
    n, flat = a.shape[1], a.ravel().astype(np.float32)
    out = np.ones((wide // 2, wide, 4), np.float32)
    for y in range(wide // 2):
        up = math.sin((0.5 - (y + 0.5) / (wide // 2)) * math.pi)
        for x in range(wide):
            t = ((x + 0.5) / wide - 0.5) * 2 * math.pi                   # Blender's middle of the picture is +x, its left +y
            r = math.sqrt(1 - up * up)
            for c in range(3):
                out[y, x, c] = gr._cube_level(flat, np.zeros(1, np.int64), n, 0, r * math.cos(t), up, -r * math.sin(t), c) * e["cint"]
    return out


def suns(e, n):
    from gameview import cylindrical, hsv
    out = []
    for l in e["lights"][:3]:
        p, t = cylindrical(*l["pos"]), np.array(l["look"], float) + n.get(l["node"], 0)
        far = np.linalg.norm(p - t)
        near = 1.0 if l["kind"] == 1 or not l["falloff"] else min(1.0, max(0.0, (l["radius"] - far) / l["falloff"]))
        c = np.asarray(hsv(*l["hsv"]), float) * near
        if c.max() > 0:
            out.append(dict(dir=turn_axes((p - t) / far).tolist(), energy=float(c.max()), colour=(c / c.max()).tolist(), shadow=bool(l["shadow"])))
    return out


def preview(figures, views=VIEWS, cam="camera_body", size=(500, 625), zoom=1.0, lift=0.0, clay=False, samples=96, bg=(0.20, 0.26, 0.29)):
    """One picture for each figure (a Character of gameview.py) and view: a list of lists."""
    import subprocess
    import tempfile
    from PIL import Image
    import gamerender as gr
    from gameview import CURVE, Batch, camera, cylindrical, environment, fill, look, nodes
    arrays, info = {}, dict(figure=[], cut=[], cameras=[], size=list(size), samples=samples)
    e, k, i = environment("environment_standard"), camera(cam), 0
    for f, c in enumerate(figures):
        b = Batch()
        fill(b, c)
        b.start = np.cumsum([0] + [len(v[0]) for v in b.v])
        for j, (pos, nor, tan, bit, uv0, _) in enumerate(b.v):
            dif, nrm, prp = painted(b, j)
            if clay and b.materials[j]["kind"] == 0:
                dif[..., :3], prp[..., 0], prp[..., 1], prp[..., 2] = 0.13, 0.7, 0.4, 0
            for key, a in (("dif", dif.astype(np.float32)), ("nrm", nrm.astype(np.float32)), ("prp", prp.astype(np.float32)), ("p", turn_axes(pos) / 100), ("n", turn_axes(nor)), ("t", turn_axes(tan)),
                           ("b", turn_axes(bit)), ("uv", np.c_[uv0[:, 0], 1 - uv0[:, 1]]), ("tri", (b.t[j] - b.start[j])[:, [0, 2, 1]])):      # Blender's front is the other way round
                arrays["%s%d" % (key, i)] = a
            info["figure"].append(f), info["cut"].append(bool(b.materials[j].get("cut")))
            i += 1
        n, shots = nodes(c), []
        for turn in views:
            eye = cylindrical(k["pos"][0], k["pos"][1], k["pos"][2] + turn) + n.get(k["node"], 0)
            at = np.array(k["look"], float) + n.get(k["lnode"], 0)
            m = look(eye + [0, lift, 0], at + [0, lift, 0])
            M = np.eye(4)
            M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = turn_axes(m[0, :3]), turn_axes(m[1, :3]), -turn_axes(m[2, :3]), turn_axes(eye + [0, lift, 0]) / 100
            shots.append(M.tolist())
        info["cameras"].append(shots)
    info["fov"] = 2 * math.atan(math.tan(math.radians(k["fov"]) / 2) / zoom)
    info["lights"] = suns(e, nodes(figures[0]))
    arrays["sky"] = sky(e)
    with tempfile.TemporaryDirectory(prefix="cwp_preview_") as tmp:
        tmp = Path(tmp)
        np.savez(tmp / "scene.npz", **arrays)
        (tmp / "scene.json").write_text(json.dumps(info), encoding="utf-8")
        run = subprocess.run([blender(), "--background", "--threads", os.environ.get("CWP_CLOTHES_THREADS", "0"), "--factory-startup", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", "inside", str(tmp)],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        if run.returncode:
            raise SystemExit("Blender stopped:\n" + (run.stdout + run.stderr)[-4000:])
        print("\n".join(l for l in run.stdout.splitlines() if l.startswith("preview:")))
        out = []
        for f in range(len(figures)):
            out.append([])
            for v in range(len(views)):
                a = np.load(tmp / ("%d_%d.npy" % (f, v)))
                cov = np.clip(a[..., 3:], 0, 1)
                img = gr.tone(np.maximum(a[..., :3], 0) / np.maximum(cov, 1e-6), CURVE) * cov + np.asarray(bg) * (1 - cov)
                out[-1].append(Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)))
    return out


def main():
    import argparse
    sys.path[:0] = [p for p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)) if p not in sys.path]
    from gameview import Character, sheet
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("entity")
    for name, kind, value in (("pose", str, "idle1_1"), ("frame", int, 40), ("shape", str, ""), ("beside", str, VANILLA), ("row", float, 0.3), ("pattern", int, 0), ("camera", str, "camera_body"),
                              ("zoom", float, 1.0), ("lift", float, 0.0), ("size", str, "500x625"), ("views", str, ",".join(map(str, VIEWS))), ("samples", int, 96), ("out", str, "preview.png")):
        a.add_argument("--" + name, type=kind, default=value)
    a.add_argument("--clay", action="store_true")
    o = a.parse_args()
    shapes = {k: float(v or 1) for k, _, v in (s.partition("=") for s in o.shape.split(",") if s)}
    figures = []
    for row in [o.entity] + ([o.beside] if o.beside != "none" else []):
        c = Character(o.pose, o.frame, shapes)
        for e in row.split(","):
            c.wear(e, row=o.row, pattern=o.pattern)
        figures.append(c)
    views = [float(v) for v in o.views.split(",")]
    rows = preview(figures, views, o.camera, tuple(int(v) for v in o.size.split("x")), o.zoom, o.lift, o.clay, o.samples)
    Path(o.out).resolve().parent.mkdir(parents=True, exist_ok=True)
    sheet([im for r in rows for im in r], len(views)).save(o.out)
    print("preview: " + o.out)


if __name__ == "__main__":
    if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1] == "inside":
        inside(Path(sys.argv[-1]))
    else:
        main()
