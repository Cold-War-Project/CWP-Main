"""Portraits as the game draws them, from the finished files: .asset, .mesh, .dds, pose, body shapes, camera.

Used to judge our garments and to draw vanilla's beside them with the same light and camera.
    CWP_PORTRAITS   unpacked game/gfx/models/portraits (reference only)
    CWP_GARMENTS    more folders with .asset files, if the garments are unpacked elsewhere (reference only); ':' between them, on Windows ';'
    from gameview import *;  c = Character("idle1_1", 60, {"old": .4}); c.wear(asset, entity)
    picture([c], "camera_body", (700, 875)).save("x.png")
"""
import threads  # before numpy
import math
import os
import re
import sys
from pathlib import Path

sys.path += [p for p in (str(Path(__file__).parent), str(Path(__file__).parent.parent)) if p not in sys.path]

import numpy as np
from PIL import Image

import gamerender as gr
from body import ROOT, anim, world
from gamefiles import dds, every, first, numbers, read_mesh, script

GAME = Path(ROOT).parents[2]                      # .../game
MOD = Path(__file__).resolve().parents[3]
PORTRAITS = GAME / "gfx/portraits"
GARMENTS = [Path(p) for p in os.environ.get("CWP_GARMENTS", "").split(os.pathsep) if p]


def lin(c):
    return np.asarray(c, float) ** 2.2


# ---------------------------------------------------------------- lookups
_assets = {}


def find_asset(entity, roots=None):
    """(folder, parsed .asset, entity block) for an entity name."""
    if entity in _assets:
        return _assets[entity]
    for root in roots or (MOD / "gfx/models/portraits/cwp_clothes", Path(ROOT), *GARMENTS):
        for path in sorted(Path(root).rglob("*.asset")):
            if '"%s"' % entity in path.read_text(encoding="utf-8-sig", errors="replace"):
                return wear_file(path, entity)
    raise KeyError(entity)


def wear_file(path, entity=None):
    tree = script(path)
    for e in every(tree, "pdxmesh") + every(tree, "entity"):
        _assets[first(e, "name")] = (Path(path).parent, tree, e)
    return _assets[entity or first(every(tree, "entity")[0], "name")]


_variations = None


def variation(name):
    """(slots, palettes) of an accessory variation; slot = texture paths + layout numbers."""
    global _variations
    if _variations is None:
        _variations = dict(tex={}, lay={}, var={})
        for folder in (PORTRAITS / "accessory_variations", MOD / "gfx/portraits/accessory_variations",
                       MOD / "tools/3d/clothes/accessory_variations"):
            for path in sorted(folder.glob("*.txt")) if folder.is_dir() else []:
                for key, block in script(path):
                    if key in ("pattern_textures", "pattern_layout", "variation"):
                        _variations[{"pattern_textures": "tex", "pattern_layout": "lay", "variation": "var"}[key]][first(block, "name")] = block
    return _variations["var"][name], _variations["tex"], _variations["lay"]


def game_path(p):
    for root in (MOD, GAME, *(q for g in GARMENTS for q in g.parents)):
        if (root / p).exists():
            return root / p
    raise FileNotFoundError(p)


def environment(name):
    raw = (PORTRAITS / "environments/portrait_environments.txt").read_text(encoding="utf-8-sig")
    var = dict(re.findall(r"^(@\w+)\s*=\s*([-\d.]+)", raw, re.M))
    tree = script(PORTRAITS / "environments/portrait_environments.txt")
    num = lambda x: float(var.get(x, x))
    env = first(tree, name)
    lights = []
    for _, L in first(env, "lights"):
        g = lambda k, d="0": num(first(L, k, d))
        h, s, v = [num(k) for k, _ in first(L, "color")[0][1]]
        R, H, A = [num(k) for k, _ in first(L, "position")[0][1]]
        lights.append(dict(kind={"directional_light": 1, "spot_light": 2, "point_light": 3}[first(L, "type")],
                           shadow=first(L, "affected_by_shadow") == "yes", hsv=(h, s, v), pos=(R, H, A),
                           look=numbers(first(L, "look_at")), node=first(L, "look_at_node"), radius=g("radius"),
                           falloff=g("falloff"), outer=g("outer_cone_angle"), inner=g("inner_cone_angle")))
    s = first(env, "shadow_camera")
    shadow = dict(pos=[num(k) for k, _ in first(s, "position")[0][1]], look=numbers(first(s, "look_at")),
                  fov=num(first(s, "fov")))
    return dict(cube=first(env, "cubemap"), cint=num(first(env, "cubemap_intensity")), lights=lights, shadow=shadow)


def camera(name):
    raw = (PORTRAITS / "cameras/portrait_cameras.txt").read_text(encoding="utf-8-sig")
    var = dict(re.findall(r"^(@\w+)\s*=\s*([-\d.]+)", raw, re.M))
    c = first(first(script(PORTRAITS / "cameras/portrait_cameras.txt"), name), "camera")
    return dict(pos=[float(var.get(k, k)) for k, _ in first(c, "position")[0][1]], node=first(c, "position_node"),
                look=[float(var.get(k, k)) for k, _ in first(c, "look_at")], lnode=first(c, "look_at_node"),
                fov=float(var.get(first(c, "fov"), first(c, "fov"))))


def cylindrical(r, h, a):
    a = math.radians(a)
    return np.array([r * math.sin(a), h, -r * math.cos(a)])


def hsv(h, s, v):
    p = np.abs(np.mod(h + np.array([1, 2 / 3, 1 / 3]), 1) * 6 - 3)
    return v * (1 + (np.clip(p - 1, 0, 1) - 1) * s)


# ---------------------------------------------------------------- characters
def inverse_bind(skeleton):
    out = []
    for b in skeleton.c:
        t = np.asarray(b.p["tx"], float).reshape(4, 3)
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = t[:3].T, t[3]
        out.append(m)
    return np.array(out)


def parents(skeleton):
    names = [b.name.split(":")[-1] for b in skeleton.c]
    return {n: (names[int(b.p["pa"][0])] if "pa" in b.p else None) for n, b in zip(names, skeleton.c)}


_anims = {}


def animation(path):
    if path not in _anims:
        n, t, q, s = anim(str(path))
        _anims[path] = ([x.split(":")[-1] for x in n], t, q, s)
    return _anims[path]


BODY = read_mesh(ROOT + "male_body/male_body.mesh")[0]
HEAD = read_mesh(ROOT + "male_head/male_head.mesh")[0]
SHAPES = ("fat", "gaunt", "infant", "old", "thick", "thin")


def pose_matrices(clip, frame):
    """World matrix of every torso and head bone."""
    names, t, q, s = animation(ROOT + "male_body/male_body_%s.anim" % clip)
    f = min(frame, len(t) - 1)
    idx, w = world(names, t[f:f + 1], q[f:f + 1], s[f:f + 1], parents(BODY.skeleton))
    m = {n: w[0, i] for n, i in idx.items()}
    path = ROOT + "male_head/male_head_%s.anim" % clip
    if not os.path.exists(path):
        path = ROOT + "male_head/male_head_idle1_1.anim"
    names, t, q, s = animation(path)
    f = min(frame, len(t) - 1)
    idx, w = world(names, t[f:f + 1], q[f:f + 1], s[f:f + 1], parents(HEAD.skeleton))
    root = m["bn_sp_thoracic"] @ np.linalg.inv(w[0, idx["head_root"]])
    for n, i in idx.items():
        m[n] = root @ w[0, i]
    m["bn_h_l_clavicle"], m["bn_h_r_clavicle"] = m["bn_l_clavicle"], m["bn_r_clavicle"]
    return m


class Character:
    """A male body in a pose. clip = name of male_body_<clip>.anim; shapes = body-shape weights."""

    def __init__(self, clip="idle1_1", frame=0, shapes=None, skin=(0.62, 0.42), head="01", dx=0.0, bare=False, matrices=None):
        self.shapes, self.dx, self.parts, self.tags = dict(shapes or {}), dx, [], set()
        self.m = matrices or pose_matrices(clip, frame)
        pal = dds(str(PORTRAITS / "skin_palette.dds"))[0][0]
        tone = lin(pal[int(skin[1] * (pal.shape[0] - 1)), int(skin[0] * (pal.shape[1] - 1)), :3])
        self.skin, self.head = tone, head
        if not bare:
            b, h = ROOT + "male_body/male_body_01_", ROOT + "male_head/male_head_"
            self.body_tex = dict(diffuse=b + "diffuse.dds", normal=b + "normal.dds", properties=b + "properties.dds", ssao=b + "ssao_color.dds")
            self.parts.append(("body", None))
            self.parts.append(("head", dict(diffuse=h + head + "_diffuse.dds", normal=h + "01_normal.dds", properties=h + "01_properties.dds", ssao=h + "01_ssao_color.dds")))

    def wear(self, entity, tags=("shrink_arms", "shrink_chest", "shrink_belly", "shrink_legs"), row=0.0, palette=0, folder=None, pattern=0):
        """row: 0..1, the random number that picks the palette row. pattern: which of the variation's patterns."""
        self.parts.append(("entity", (entity, row, palette, folder, pattern)))
        self.tags |= set(tags)
        return self

    def hair(self, entity, colour=(0.1, 0.55)):
        self.parts.append(("hair", (entity, colour)))
        return self

    def mesh(self, m, moved):
        """vertex shader: blend shapes, then skinning with normals"""
        pos, nor, tan = m.p.copy(), m.n.copy(), (m.ta[:, :3].copy() if m.ta is not None else np.tile([1.0, 0, 0], (len(m.p), 1)))
        for path, weight in moved:
            b = read_mesh(str(path))[0]
            pos += weight * (b.p - m.p)
            nor += weight * (b.n - m.n)
            if m.ta is not None and b.ta is not None:
                tan += weight * (b.ta[:, :3] - m.ta[:, :3])
        unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
        nor, tan = unit(nor), unit(tan)
        sign = (m.ta[:, 3:] if m.ta is not None else np.ones((len(m.p), 1)))
        if m.ix is None:
            return pos + [self.dx, 0, 0], nor, tan, unit(np.cross(nor, tan)) * sign
        inv = inverse_bind(m.skeleton)
        mats = np.array([self.m.get(b, np.eye(4)) @ i for b, i in zip(m.bones, inv)])
        ix = np.clip(m.ix, 0, None)
        w = np.where(m.ix < 0, 0, m.w)
        w = np.c_[w[:, :3], 1 - w[:, :3].sum(1)]
        P, N, T, B = (np.zeros_like(pos) for _ in range(4))
        for k in range(4):
            M = mats[ix[:, k]]
            sq = np.maximum((M[:, :3, :3] ** 2).sum(1), 1e-12)
            P += w[:, k:k + 1] * (np.einsum("vij,vj->vi", M[:, :3, :3], pos) + M[:, :3, 3])
            n = np.einsum("vij,vj->vi", M[:, :3, :3], nor / sq)
            t = np.einsum("vij,vj->vi", M[:, :3, :3], tan / sq)
            b = np.cross(n, t) * sign
            N += w[:, k:k + 1] * unit(n)
            T += w[:, k:k + 1] * unit(t)
            B += w[:, k:k + 1] * unit(b)
        return P + [self.dx, 0, 0], unit(N), unit(T), unit(B)


class Batch:
    """Everything of a picture in flat arrays for the renderer."""

    def __init__(self):
        self.v, self.t, self.mat, self.n = [], [], [], 0
        self.materials, self.levels, self.tex_id = [], [], {}
        self.nearest = set()

    def texture(self, path, srgb):
        key = (str(path), srgb)
        if key not in self.tex_id:
            lv = [np.array(a) for a in dds(str(path))[0]]
            if srgb:
                for a in lv:
                    a[..., :3] = a[..., :3] ** 2.2
            self.tex_id[key] = len(self.levels)
            self.levels.append(lv)
        return self.tex_id[key]

    def add(self, geo, m, material):
        self.v.append((*geo, m.uv[0], m.uv[1] if len(m.uv) > 1 else np.zeros_like(m.uv[0])))
        self.t.append(m.tri + self.n)
        self.mat.append(np.full(len(m.tri), len(self.materials)))
        self.materials.append(material)
        self.n += len(m.p)


def fill(batch, c):
    bs = ROOT + "male_body/blendshapes/male_body_bs_%s.mesh"
    for kind, arg in c.parts:
        if kind == "body":
            moved = [(bs % k, w) for k, w in c.shapes.items()] + [(bs % k, 1.0) for k in c.tags]
            t = c.body_tex
            batch.add(c.mesh(BODY, moved), BODY, dict(kind=1, tex=[batch.texture(t["diffuse"], True), batch.texture(t["normal"], False), batch.texture(t["properties"], False), batch.texture(t["ssao"], True), -1], pal=c.skin))
        elif kind == "head":
            neck = [(ROOT + "male_head/blendshapes/male_head_bs_%s_body.mesh" % k, c.shapes[k]) for k in ("fat", "gaunt", "infant") if c.shapes.get(k)]
            batch.add(c.mesh(HEAD, neck), HEAD, dict(kind=1, tex=[batch.texture(arg["diffuse"], True), batch.texture(arg["normal"], False), batch.texture(arg["properties"], False), batch.texture(arg["ssao"], True), -1], pal=c.skin))
            entity(batch, c, "male_eyes_entity", 3, pal=lin(dds(str(PORTRAITS / "eye_palette.dds"))[0][0][128, 60, :3]))
            entity(batch, c, "male_teeth_entity", 1, pal=np.ones(3))
        elif kind == "hair":
            pal = dds(str(PORTRAITS / "hair_palette.dds"))[0][0]
            entity(batch, c, arg[0], 2, pal=lin(pal[int(arg[1][1] * (pal.shape[0] - 1)), int(arg[1][0] * (pal.shape[1] - 1)), :3]))
        else:
            entity(batch, c, arg[0], 0, row=arg[1], palette=arg[2], folder=arg[3], pattern=arg[4])


def entity(batch, c, name, kind, pal=None, row=0.0, palette=0, folder=None, pattern=0):
    folder, tree, e = wear_file(folder, name) if folder else find_asset(name)
    if first(e, "pdxmesh") not in [first(p, "name") for p in every(tree, "pdxmesh")]:      # an entity of ours on a mesh of the game's
        folder, tree, _ = find_asset(first(e, "pdxmesh"), [Path(ROOT), *GARMENTS])
    px = next(p for p in every(tree, "pdxmesh") if first(p, "name") == first(e, "pdxmesh"))
    files = {first(b, "id"): folder / first(b, "type") for b in every(px, "blend_shape")}
    moved = [(files[first(a, "blend_shape")], c.shapes[first(a, "name")[8:]]) for a in every(e, "attribute")
             if first(a, "blend_shape") in files and first(a, "name", "").startswith("body_bs_") and c.shapes.get(first(a, "name")[8:])]
    settings = every(px, "meshsettings")
    for k, m in enumerate(read_mesh(str(folder / first(px, "file")))):
        s = settings[min(k, len(settings) - 1)]
        p = lambda key: folder / first(s, key)
        tex = [batch.texture(p("texture_diffuse"), True), batch.texture(p("texture_normal"), False), batch.texture(p("texture_specular"), False), -1, -1]
        mat = dict(kind=kind, tex=tex, shader=first(s, "shader"), cut=kind == 2)
        if pal is not None:
            mat["pal"] = pal
        user = first(first(e, "game_data", []), "portrait_entity_user_data", [])
        acc = first(user, "portrait_accessory")
        if first(user, "color_mask_remap_interval"):
            mat["interval"] = numbers(first(first(user, "color_mask_remap_interval"), "interval"))
        if acc and "pattern" in mat["shader"]:
            var, texs, lays = variation(first(acc, "variation"))
            tex[4] = batch.texture(game_path(first(acc, "pattern_mask")), False)
            mat["pat"] = np.zeros((4, 8))
            pats = every(var, "pattern")
            pat = pats[pattern % len(pats)]
            for i, ch in enumerate("rgba"):
                slot = first(pat, ch)
                if not slot:
                    continue
                x, l = texs[first(slot, "textures")], lays[first(slot, "layout")]
                rng = lambda b: (float(first(b, "min")) + float(first(b, "max"))) / 2 if isinstance(b, list) else float(b)
                off = first(l, "offset")
                mat["pat"][i] = [rng(first(l, "scale")), math.radians(rng(first(l, "rotation"))), rng(first(off, "x")), rng(first(off, "y")),
                                 batch.texture(game_path(first(x, "colormask")), False), batch.texture(game_path(first(x, "normal")), False),
                                 batch.texture(game_path(first(x, "properties")), False), 0]
                for j in (4, 5, 6):
                    lv = batch.levels[int(mat["pat"][i][j])]
                    if lv[0].shape[:2] != (512, 512) or len(lv) != 10:
                        print("  warning: a pattern of %s is %d x %d with %d mips; the game wants 512 x 512 with ten" % (name, *lv[0].shape[1::-1], len(lv)))
            pals = every(var, "color_palette")
            im = dds(str(game_path(first(pals[palette % len(pals)], "texture"))))[0][0]
            r = im[min(im.shape[0] - 1, int(row * im.shape[0]))]
            cols = r[np.minimum((np.arange(16) + 0.5) / 16 * r.shape[0], r.shape[0] - 1).astype(int), :3]
            mat["row"] = lin(cols)
        batch.add(c.mesh(m, moved), m, mat)


# ---------------------------------------------------------------- picture
def look(eye, at):
    f = at - eye
    f = f / np.linalg.norm(f)
    r = np.cross([0, 1.0, 0], f)
    r /= np.linalg.norm(r)
    u = np.cross(f, r)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, f
    m[:3, 3] = -m[:3, :3] @ eye
    return m


def nodes(c):
    return {k: c.m[k][:3, 3] + [c.dx, 0, 0] for k in ("camera_torso_look_at", "bn_h_head_mid")}


ENV = {}
CURVE = (0.1, 0.5, 0.5, 1.0, 0.4, 1.0, 2.0)   # jomini_environment.txt; toe numerator and denominator act swapped, as pictures from the game show


def picture(chars, cam="camera_body", size=(700, 875), env="environment_standard", ss=2, bg=(0.20, 0.26, 0.29), show=0,
            turn=0.0, zoom=1.0, shift=(0, 0), wire=False, at=None, raw=False, lift=0.0):
    """cam: a camera of portrait_cameras.txt, or a dict. turn/zoom/shift/lift: change it for a closer look."""
    b = Batch()
    for c in chars:
        fill(b, c)
    V = [np.concatenate([v[i] for v in b.v]) for i in range(6)]
    pos, nor, tan, bit, uv0, uv1 = V
    tri, mat = np.concatenate(b.t), np.concatenate(b.mat)
    k = camera(cam) if isinstance(cam, str) else cam
    n = nodes(chars[0])
    eye = cylindrical(k["pos"][0], k["pos"][1], k["pos"][2] + turn) + n.get(k["node"], 0)
    tgt = np.array(k["look"], float) + n.get(k["lnode"], 0)
    if at is not None:
        eye, tgt = eye + (np.asarray(at, float) - tgt), np.asarray(at, float)
    if lift:
        d = eye - tgt
        R = np.linalg.norm(d)
        eye = tgt + d + [0, lift, 0]
        eye = tgt + (eye - tgt) / np.linalg.norm(eye - tgt) * R
    view = look(eye, tgt)
    w, h = size[0] * ss, size[1] * ss
    f = 1 / math.tan(math.radians(k["fov"]) / 2) * zoom
    q = pos @ view[:3, :3].T + view[:3, 3]
    iw = 1 / q[:, 2]
    sx = (0.5 + 0.5 * f * q[:, 0] * iw * h / w + shift[0]) * w
    sy = (0.5 - 0.5 * f * q[:, 1] * iw + shift[1]) * h
    # textures in one array
    toff = np.zeros((len(b.levels), 14), np.int64)
    tdim = np.zeros((len(b.levels), 3), np.int64)
    flat, o = [], 0
    for i, lv in enumerate(b.levels):
        tdim[i] = lv[0].shape[1], lv[0].shape[0], len(lv)
        for j, a in enumerate(lv):
            toff[i, j] = o
            flat.append(a.ravel())
            o += a.size
    tex = np.concatenate(flat).astype(np.float32)
    M = len(b.materials)
    mtex = np.array([m["tex"] for m in b.materials], np.int64)
    kind = np.array([m["kind"] for m in b.materials], np.int64)
    mpal = np.array([m.get("pal", np.ones(3)) for m in b.materials], float)
    mint = np.array([m.get("interval", (0.0, 1.0)) for m in b.materials], float)
    pat = np.zeros((M, 4, 8))
    pat[:, :, 0] = 1
    row = np.ones((M, 16, 3))
    for i, m in enumerate(b.materials):
        if "pat" in m:
            pat[i], row[i] = m["pat"], m["row"]
    cut = np.array([m["tex"][0] if m.get("cut") else -1 for m in b.materials], np.int64)
    ids, zb, b0, b1 = gr.raster(sx, sy, iw, tri, mat, cut, uv0, tex, toff, tdim, w, h, 16, 0.0)
    S = np.stack([sx, sy], 1) / ss

    def a2(P):
        e, g = P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]
        return np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0])

    px = np.maximum(a2(S), 1e-9)
    tl = lambda U: 0.5 * np.log2(np.maximum(a2(U), 1e-14) / px)
    # lights
    e = environment(env) if isinstance(env, str) else env
    L = np.zeros((3, 17))
    for i, l in enumerate(e["lights"][:3]):
        p = cylindrical(*l["pos"])
        t = np.array(l["look"], float) + n.get(l["node"], 0) * np.array([0 if len(chars) > 1 else 1, 1, 1])
        d = (p - t) / np.linalg.norm(p - t)
        L[i, 0], L[i, 1], L[i, 3:6], L[i, 6:9], L[i, 9:12] = l["kind"], l["shadow"], d, hsv(*l["hsv"]), p
        L[i, 12], L[i, 13] = l["radius"], l["falloff"]
        L[i, 14], L[i, 15] = math.cos(math.radians(l["inner"])), math.cos(math.radians(l["outer"]))
    cube = dds(str(GAME / e["cube"]))
    cf, co, o = [], [], 0
    for lv in range(len(cube[0])):
        a = np.stack([cube[i][lv][..., :3] for i in range(6)]) ** 2.2
        co.append(o)
        cf.append(a.ravel())
        o += a.size
    sc = e["shadow"]
    base = np.array(sc["look"], float) + n["camera_torso_look_at"]
    sview = look(cylindrical(*sc["pos"]) + [base[0] if len(chars) == 1 else 0, 0, 0], base)
    if len(chars) > 1:                          # each character is alone in its own picture in the game
        pass
    sproj = 1 / math.tan(math.radians(sc["fov"]) / 2)
    N = 1536
    q = pos @ sview[:3, :3].T + sview[:3, 3]
    ok = q[:, 2] > 1
    zz = np.where(ok, q[:, 2], 1)
    shadow = gr.depth_only((0.5 + 0.5 * sproj * q[:, 0] / zz) * N, (0.5 - 0.5 * sproj * q[:, 1] / zz) * N, zz, tri[ok[tri].all(1)], N, N, 16)
    rad, ssc = gr.shade(ids, b0, b1, pos, nor, tan, bit, uv0, uv1, tri, mat, mtex, kind, mpal, mint, pat, row, tl(uv0), tl(uv1),
                        tex, toff, tdim, np.concatenate(cf).astype(np.float32), np.array(co), cube[0][0].shape[0], e["cint"], eye, L,
                        shadow, sview, sproj, 0.85, show)
    if raw:
        return rad, ids, zb, tri, mat
    W, H = size
    down = lambda a: a.reshape(H, ss, W, ss, -1).mean((1, 3))
    cov = down((ids >= 0).astype(np.float32)[..., None])
    col = down(rad)
    if show != 3:
        d = np.where(zb > 0, 1 / np.maximum(zb, 1e-9), 1e9).astype(np.float32)[ss // 2::ss, ss // 2::ss]
        ao = gr.ssao(d, 4.0, 10.0, 1.0, 10.0, 0.5, 5.0, 32)
        from scipy.ndimage import gaussian_filter
        fg = (d < 1e8).astype(np.float32)
        ao = gaussian_filter(ao * fg, 1.2) / np.maximum(gaussian_filter(fg, 1.2), 1e-3)
        s = np.clip((1 - ao) * 0.9, 0, 1)[..., None] * down(ssc[..., 3:])
        col *= down(ssc[..., :3]) * s + 1 - s
    img = gr.tone(col / np.maximum(cov, 1e-6), CURVE) if show != 3 else (col / np.maximum(cov, 1e-6)) ** (1 / 2.2)
    img = img * cov + np.asarray(bg) * (1 - cov)
    if wire:
        E = np.unique(np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1), axis=0)
        img = wires(img, ids, tri, sx / ss, sy / ss, zb, ss)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))


def wires(img, ids, tri, sx, sy, zb, ss):
    """Mark the borders between triangles."""
    a = ids
    e = np.zeros(a.shape, bool)
    e[:, 1:] |= a[:, 1:] != a[:, :-1]
    e[1:] |= a[1:] != a[:-1]
    H, W = img.shape[:2]
    c = e.reshape(H, ss, W, ss).mean((1, 3))[..., None]
    return img * (1 - 0.75 * c) + 0.75 * c * np.array([0.95, 0.75, 0.2])


def sheet(images, columns, gap=6, bg=(24, 28, 30)):
    w, h = images[0].size
    rows = (len(images) + columns - 1) // columns
    out = Image.new("RGB", (columns * w + (columns - 1) * gap, rows * h + (rows - 1) * gap), bg)
    for i, im in enumerate(images):
        out.paste(im, ((i % columns) * (w + gap), (i // columns) * (h + gap)))
    return out
