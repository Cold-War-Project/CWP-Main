"""gameview.py for things worn on the head: head sliders, expressions, hair and beards, and lenses one can see through.

    from headview import *
    c = Head({"head_width": 1, "nose_size": -1}, clip="idle1_1", frame=60);  c.hair("male_hair_european_03_entity")
    c.wear("props_glasses_02_entity");  picture([c], FACE, (600, 600)).save("x.png")
Sliders are the genes of common/genes/01_genes_morph.txt without "gene_", from -1 to 1 (0 is the plain head); a name of
an attribute ("head_bs_old_1", "head_bs_fat_head") works too, with the attribute's own value. random_head(seed) draws a
head as the game does, from common/ethnicities.

How the game does it: 38 sliders are additive animations of the head's 61 bones (seven frames, the fourth is the plain head),
the others are blend shapes of the head mesh. An attachment follows the bones by its weights; it follows a blend shape
only if its own .asset has one under the same attribute name.
"""
import math
import os
import random
import re
import sys
from pathlib import Path

sys.path += [p for p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[2])) if p not in sys.path]

import numba as nb
import numpy as np

import gamerender as gr
import gameview as gv
from body import ROOT, q2m
from gamefiles import dds, every, first, numbers, read_mesh, script
from gameview import GAME, MOD, PORTRAITS, animation, lin, parents, picture, sheet  # noqa: F401

OURS = [MOD / "gfx/models/portraits" / d for d in ("cwp_glasses", "cwp_hats", "cwp_clothes")]
SAMPLES = 8          # steps of alpha that alpha-to-coverage can show (the game's anti-aliasing: 4 or 8 samples)
FACE = dict(pos=(120, 0, 0), node="bn_h_head_mid", look=(0, 0, 0), lnode="bn_h_head_mid", fov=14)
KINDS = {}


def sex_root(sex):
    return ROOT + "%s_head/%s_head" % (sex, sex), ROOT + "%s_body/%s_body" % (sex, sex)


# ---------------------------------------------------------------- sliders
_genes = {}


def genes(sex="male"):
    """{gene without gene_: [(attribute, function of the slider's 0..1)]} for the genes with a single template."""
    if sex not in _genes:
        path = GAME / "common/genes/01_genes_morph.txt"
        raw = path.read_text(encoding="utf-8-sig")
        var = {k: float(v) for k, v in re.findall(r"^(@\w+)\s*=\s*([-\d.]+)", raw, re.M)}
        num = lambda x: var[x] if x in var else float(x)
        out = {}
        for gene, body in first(script(path), "morph_genes"):
            templates = [b for k, b in body if isinstance(b, list)]
            if not gene.startswith("gene_") or len(templates) != 1:
                continue
            block = first(templates[0], sex)
            if not isinstance(block, list):
                continue
            rows = []
            for s in every(block, "setting"):
                v, c = first(s, "value"), first(s, "curve")
                if v:
                    lo, hi = num(first(v, "min")), num(first(v, "max"))
                    rows.append((first(s, "attribute"), (lambda lo, hi: lambda x: lo + (hi - lo) * x)(lo, hi)))
                elif c:
                    pts = [[num(k) for k, _ in p] for _, p in c]
                    rows.append((first(s, "attribute"), (lambda X, Y: lambda x: float(np.interp(x, X, Y)))(*zip(*pts))))
            out[gene[5:]] = rows
        _genes[sex] = out
    return _genes[sex]


def attributes(sliders, sex="male"):
    """Sliders (-1..1) to attribute values."""
    out = {}
    for k, v in (sliders or {}).items():
        if k in genes(sex):
            for a, f in genes(sex)[k]:
                out[a] = out.get(a, 0) + f(v / 2 + 0.5)
        else:
            out[k] = out.get(k, 0) + v
    return out


_people = None


def random_head(seed, sex="male", age=True):
    """Sliders drawn from one of vanilla's ethnicities, with some of the ageing and body-shape blend shapes on top."""
    global _people
    if _people is None:
        _people, base = {}, {}
        for path in sorted((GAME / "common/ethnicities").glob("0*.txt")):
            if "debug" in path.name or "promethean" in path.name:
                continue
            raw = path.read_text(encoding="utf-8-sig", errors="replace")
            var = {k: float(v) for k, v in re.findall(r"(@\w+)\s*=\s*([-\d.]+)", raw)}
            for name, body in script(path):
                if not isinstance(body, list):
                    continue
                own = dict(base.get(first(body, "template"), {}))
                for gene, rows in body:
                    if gene.startswith("gene_") and isinstance(rows, list):
                        pick = []
                        for w, r in rows:
                            rng = first(r, "range") if isinstance(r, list) else None
                            if rng:
                                pick.append((float(w), [var.get(k, None) if k.startswith("@") else float(k) for k, _ in rng]))
                        if pick and all(None not in p[1] for p in pick):
                            own[gene[5:]] = pick
                base[name] = own
                if first(body, "template") or len(own) > 30:
                    _people[name] = own
    r = random.Random(seed)
    who = r.choice(sorted(_people))
    out = {}
    for g, rows in sorted(_people[who].items()):
        if g in genes(sex):
            lo, hi = r.choices([x[1] for x in rows], [max(x[0], 0) + 1e-9 for x in rows])[0]
            out[g] = 2 * r.uniform(lo, hi) - 1
    out["head_bs_" + r.choice(["fat_head", "gaunt_head"])] = r.choice([0, 0, r.random()])
    if age and r.random() < 0.5:
        a = r.random()
        for k in ("old_1", "old_ears_01", "old_nose_0%d" % r.randint(1, 3), "old_eyes_0%d" % r.randint(1, 3), "old_forehead_0%d" % r.randint(1, 3)):
            out["head_bs_" + k] = a
    return out


# ---------------------------------------------------------------- pose with sliders
def _mul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0)
    bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def head_matrices(attr, clip, frame, sex="male"):
    """World matrix of every bone, the additive animations of the sliders applied to the pose."""
    head, body = sex_root(sex)
    BODY, HEAD = read_mesh(body + ".mesh")[0], read_mesh(head + ".mesh")[0]
    names, t, q, s = animation("%s_%s.anim" % (body, clip))
    f = min(frame, len(t) - 1)
    from body import world
    idx, w = world(names, t[f:f + 1], q[f:f + 1], s[f:f + 1], parents(BODY.skeleton))
    m = {n: w[0, i] for n, i in idx.items()}
    path = "%s_%s.anim" % (head, clip)
    names, t, q, s = animation(path if os.path.exists(path) else head + "_idle1_1.anim")
    f = min(frame, len(t) - 1)
    T, Q, S = t[f].copy(), q[f] / np.linalg.norm(q[f], axis=-1, keepdims=True), s[f].copy()
    at = {n: i for i, n in enumerate(names)}
    for a, v in attr.items():
        p = "%s_%s.anim" % (head, a[5:] if a.startswith("head_") else a)
        if a.startswith("head_bs_") or not os.path.exists(p):
            continue
        n2, t2, q2, s2 = animation(p)
        x = min(max((v + 0.5) * (len(t2) - 1), 0), len(t2) - 1)
        i, g = min(int(x), len(t2) - 2), x - min(int(x), len(t2) - 2)
        mid = len(t2) // 2
        mix = lambda A: A[i] * (1 - g) + A[i + 1] * g
        same = np.sign((q2[i] * q2[i + 1]).sum(-1, keepdims=True))
        qx = q2[i] * (1 - g) + q2[i + 1] * same * g
        qx /= np.linalg.norm(qx, axis=-1, keepdims=True)
        ref = q2[mid] / np.linalg.norm(q2[mid], axis=-1, keepdims=True) * [-1, -1, -1, 1]
        dt, dq, ds = mix(t2) - t2[mid], _mul(ref, qx), mix(s2) / s2[mid]
        for k, b in enumerate(n2):
            if b in at:
                j = at[b]
                T[j] += dt[k]
                Q[j] = _mul(Q[j], dq[k])
                S[j] = S[j] * ds[k]
    idx, w = world(names, T[None], Q[None], S[None], parents(HEAD.skeleton))
    root = m["bn_sp_thoracic"] @ np.linalg.inv(w[0, idx["head_root"]])
    for n, i in idx.items():
        m[n] = root @ w[0, i]
    m["bn_h_l_clavicle"], m["bn_h_r_clavicle"] = m["bn_l_clavicle"], m["bn_r_clavicle"]
    return m


class Head(gv.Character):
    """A character with head sliders. Everything of gameview.Character works (wear, hair, dx, skin, head texture)."""

    def __init__(self, sliders=None, clip="idle1_1", frame=60, shapes=None, sex="male", **more):
        self.sex, self.attr = sex, attributes(sliders, sex)
        more.setdefault("matrices", head_matrices(self.attr, clip, frame, sex))
        bare = more.pop("bare", False)
        super().__init__(clip, frame, shapes, bare=True, **more)
        if not bare:
            h, b = sex_root(sex)
            tex = lambda base, no: dict(diffuse="%s_%s_diffuse.dds" % (base, no), normal=base + "_01_normal.dds",
                                        properties=base + "_01_properties.dds", ssao=base + "_01_ssao_color.dds")
            self.parts = [("skin", (b, tex(b, "01"))), ("skin", (h, tex(h, self.head)))]
            self.parts += [("eyes", None), ("teeth", None)]

    def head_mesh(self):
        """Points and normals of the head as it stands, and its mesh (for measuring)."""
        h = sex_root(self.sex)[0]
        m = read_mesh(h + ".mesh")[0]
        return self.mesh(m, self.head_shapes(h))[:2] + (m,)

    def head_shapes(self, h):
        out = []
        for a, v in self.attr.items():
            p = "%s/blendshapes/%s_%s.mesh" % (os.path.dirname(h), os.path.basename(h), a[5:])
            if a.startswith("head_bs_") and v and os.path.exists(p):
                out.append((p, v))
        for k in ("fat", "gaunt", "infant"):
            if self.shapes.get(k):
                out.append(("%s/blendshapes/%s_bs_%s_body.mesh" % (os.path.dirname(h), os.path.basename(h), k), self.shapes[k]))
        return out

    def worn(self, entity, folder=None):
        """[(mesh, points, normals)] of an attachment as it sits on this head."""
        out = []
        for m, moved, *_ in pieces(self, entity, folder):
            p, n = self.mesh(m, moved)[:2]
            out.append((m, p, n))
        return out


def pieces(c, name, folder=None):
    folder, tree, e = gv.wear_file(folder, name) if folder else find(name)
    px = next(p for p in every(tree, "pdxmesh") if first(p, "name") == first(e, "pdxmesh"))
    files = {first(b, "id"): folder / first(b, "type") for b in every(px, "blend_shape")}
    moved = []
    for a in every(e, "attribute"):
        key, bs = first(a, "name", ""), first(a, "blend_shape")
        v = c.shapes.get(key[8:]) if key.startswith("body_bs_") else getattr(c, "attr", {}).get(key)
        if bs in files and v:
            moved.append((files[bs], v))
    settings = every(px, "meshsettings")
    meshes = read_mesh(str(folder / first(px, "file")))
    for k, m in enumerate(meshes):
        # blend shape files list their objects in the same order as the mesh
        yield m, Several(moved, k), settings[min(k, len(settings) - 1)], e, folder


class Several(list):
    """Blend shapes for object number k of a mesh with several objects."""

    def __init__(self, moved, k):
        super().__init__(moved)
        self.k = k


def find(entity):
    return gv.find_asset(entity, [*OURS, Path(ROOT), *gv.GARMENTS])


def _mesh(self, m, moved):
    k = getattr(moved, "k", 0)
    if k == 0:
        return _plain_mesh(self, m, moved)
    q = _Copy(m)
    for path, w in moved:
        b = read_mesh(str(path))[k]
        q.p, q.n = q.p + w * (b.p - m.p), q.n + w * (b.n - m.n)
    return _plain_mesh(self, q, [])


class _Copy:
    def __init__(self, m):
        self.__dict__.update(m.__dict__)


_plain_mesh = gv.Character.mesh
Head.mesh = _mesh


# ---------------------------------------------------------------- drawing
def fill(batch, c):
    global _batch
    _batch = batch
    if not isinstance(c, Head):
        return _plain_fill(batch, c)
    tag = "%s_" % c.sex
    for kind, arg in c.parts:
        if kind == "skin":
            base, t = arg
            m = read_mesh(base + ".mesh")[0]
            if base.endswith("_body"):
                bs = "%s/blendshapes/%s_bs_%%s.mesh" % (os.path.dirname(base), os.path.basename(base))
                moved = [(bs % k, w) for k, w in c.shapes.items()] + [(bs % k, 1.0) for k in c.tags]
            else:
                moved = c.head_shapes(base)
            batch.add(c.mesh(m, moved), m, dict(kind=1, tex=[batch.texture(t["diffuse"], True), batch.texture(t["normal"], False),
                      batch.texture(t["properties"], False), batch.texture(t["ssao"], True), -1], pal=c.skin))
        elif kind == "eyes":
            entity(batch, c, tag + "eyes_entity", 3, pal=lin(dds(str(PORTRAITS / "eye_palette.dds"))[0][0][128, 60, :3]))
        elif kind == "teeth":
            entity(batch, c, tag + "teeth_entity", 1, pal=np.ones(3))
        elif kind == "hair":
            pal = dds(str(PORTRAITS / "hair_palette.dds"))[0][0]
            entity(batch, c, arg[0], 2, pal=lin(pal[int(arg[1][1] * (pal.shape[0] - 1)), int(arg[1][0] * (pal.shape[1] - 1)), :3]))
        else:
            entity(batch, c, arg[0], 0, row=arg[1], palette=arg[2], folder=arg[3], pattern=arg[4])


def beside(folder, name):
    """A texture of an .asset. The game finds it by its name alone: the woman's eyes use the man's, which lie in another folder."""
    here = folder / name
    return here if here.exists() else next(Path(ROOT).glob("*_head/*/" + os.path.basename(name)), here)


def entity(batch, c, name, kind, pal=None, row=0.0, palette=0, folder=None, pattern=0):
    for m, moved, s, e, where in pieces(c, name, folder):
        p = lambda key: beside(where, first(s, key))
        shader = first(s, "shader")
        mat = dict(kind=kind, tex=[batch.texture(p("texture_diffuse"), True), batch.texture(p("texture_normal"), False),
                                   batch.texture(p("texture_specular"), False), -1, -1], shader=shader, cut=kind == 2 or "alpha" in shader)
        if kind == 0 and "alpha" in shader:
            mat["cover"] = True
        if pal is not None:
            mat["pal"] = pal
        user = first(first(e, "game_data", []), "portrait_entity_user_data", [])
        acc = first(user, "portrait_accessory")
        if first(user, "color_mask_remap_interval"):
            mat["interval"] = numbers(first(first(user, "color_mask_remap_interval"), "interval"))
        if acc and "pattern" in shader:
            dyed(batch, mat, acc, row, palette, pattern)
        batch.add(c.mesh(m, moved), m, mat)


def dyed(batch, mat, acc, row, palette, pattern):
    """The accessory variation's four patterns and its palette row (as in gameview.entity)."""
    var, texs, lays = gv.variation(first(acc, "variation"))
    mat["tex"][4] = batch.texture(gv.game_path(first(acc, "pattern_mask")), False)
    mat["pat"] = np.zeros((4, 8))
    pats = every(var, "pattern")
    pat = pats[pattern % len(pats)]
    mid = lambda b: (float(first(b, "min")) + float(first(b, "max"))) / 2 if isinstance(b, list) else float(b)
    for i, ch in enumerate("rgba"):
        slot = first(pat, ch)
        if not slot:
            continue
        x, l = texs[first(slot, "textures")], lays[first(slot, "layout")]
        off = first(l, "offset")
        mat["pat"][i] = [mid(first(l, "scale")), math.radians(mid(first(l, "rotation"))), mid(first(off, "x")), mid(first(off, "y")),
                         *(batch.texture(gv.game_path(first(x, k)), False) for k in ("colormask", "normal", "properties")), 0]
    pals = every(var, "color_palette")
    im = dds(str(gv.game_path(first(pals[palette % len(pals)], "texture"))))[0][0]
    r = im[min(im.shape[0] - 1, int(row * im.shape[0]))]
    mat["row"] = lin(r[np.minimum((np.arange(16) + 0.5) / 16 * r.shape[0], r.shape[0] - 1).astype(int), :3])


@nb.njit(parallel=True, cache=True, fastmath=True)
def _raster(sx, sy, iw, tri, mat, alpha_tex, cover, uv, tex, toff, tdim, w, h, bands, grid, steps):
    """gamerender.raster, but alpha of `cover` materials becomes coverage of the samples, and they have no back faces."""
    ids = np.full((h, w), -1, np.int32)
    zb, b0, b1 = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for band in nb.prange(bands):
        y_lo, y_hi = band * h // bands, (band + 1) * h // bands
        for t in range(tri.shape[0]):
            i, j, k = tri[t, 0], tri[t, 1], tri[t, 2]
            if iw[i] <= 0 or iw[j] <= 0 or iw[k] <= 0:
                continue
            x0, y0, x1, y1, x2, y2 = sx[i], sy[i], sx[j], sy[j], sx[k], sy[k]
            if max(y0, y1, y2) < y_lo or min(y0, y1, y2) > y_hi:
                continue
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            m = mat[t]
            if area == 0 or (area < 0 and (alpha_tex[m] < 0 or cover[m])):
                continue
            inv = 1.0 / area
            if alpha_tex[m] >= 0:                    # mip level from the triangle's size
                ta = abs((uv[j, 0] - uv[i, 0]) * (uv[k, 1] - uv[i, 1]) - (uv[k, 0] - uv[i, 0]) * (uv[j, 1] - uv[i, 1]))
                ta *= tdim[alpha_tex[m], 0] * tdim[alpha_tex[m], 1]
                lod = 0.5 * math.log2(max(ta, 1e-9) / (abs(area) / (grid * grid))) if cover[m] else 0.0
            for y in range(max(y_lo, int(math.floor(min(y0, y1, y2)))), min(y_hi - 1, int(math.ceil(max(y0, y1, y2)))) + 1):
                py = y + 0.5
                for x in range(max(0, int(math.floor(min(x0, x1, x2)))), min(w - 1, int(math.ceil(max(x0, x1, x2)))) + 1):
                    px = x + 0.5
                    l0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) * inv
                    l1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) * inv
                    l2 = 1.0 - l0 - l1
                    if l0 < 0 or l1 < 0 or l2 < 0:
                        continue
                    z = l0 * iw[i] + l1 * iw[j] + l2 * iw[k]
                    if z <= zb[y, x]:
                        continue
                    p0, p1 = l0 * iw[i] / z, l1 * iw[j] / z
                    if alpha_tex[m] >= 0:
                        u = uv[i, 0] * p0 + uv[j, 0] * p1 + uv[k, 0] * (1 - p0 - p1)
                        v = uv[i, 1] * p0 + uv[j, 1] * p1 + uv[k, 1] * (1 - p0 - p1)
                        a = gr._texel(tex, toff, tdim, alpha_tex[m], u, v, lod, 3)
                        if cover[m]:
                            # the same samples of every pixel are covered, as the hardware does it
                            n = grid * grid
                            q = ((y % grid) * grid + x % grid) * 7 % n
                            if (q + 0.5) / n >= math.floor(a * steps + 0.5) / steps:
                                continue
                        elif a < 0.5:
                            continue
                    zb[y, x] = z
                    ids[y, x] = t
                    b0[y, x], b1[y, x] = p0, p1
    return ids, zb, b0, b1


def raster(sx, sy, iw, tri, mat, cut, uv0, tex, toff, tdim, w, h, bands, bias):
    cover = np.array([bool(m.get("cover")) for m in _batch.materials])
    global _tris
    _tris = None
    clear = [i for i, m in enumerate(_batch.materials) if m.get("cover")]
    if clear:                                      # lenses throw no shadow: the shadow pass drops what is under half
        low = np.zeros(len(tri), bool)
        for i in clear:
            a = _batch.levels[_batch.materials[i]["tex"][0]][0][..., 3]
            k = np.nonzero(mat == i)[0]
            u = uv0[tri[k]].mean(1) % 1
            low[k] = a[np.minimum((u[:, 1] * a.shape[0]).astype(int), a.shape[0] - 1), np.minimum((u[:, 0] * a.shape[1]).astype(int), a.shape[1] - 1)] < 0.5
        _tris = {tuple(t) for t in tri[low]}
    return _raster(sx, sy, iw, tri, mat, cut, cover, uv0, tex, toff, tdim, w, h, bands, SS, SAMPLES)


def depth_only(x, y, z, tri, w, h, bands):
    if _tris:
        tri = tri[np.array([tuple(t) not in _tris for t in tri])]
    return _plain_depth(x, y, z, tri, w, h, bands)


_plain_fill, _plain_depth, _plain_picture = gv.fill, gr.depth_only, gv.picture
gv.fill, gr.raster, gr.depth_only = fill, raster, depth_only
SS = 4


def picture(chars, cam=FACE, size=(600, 600), ss=4, **more):  # noqa: F811
    """gameview.picture with four by four samples, so that lenses show in steps of alpha."""
    global SS
    SS = ss
    return _plain_picture(chars, cam, size, ss=ss, **more)
