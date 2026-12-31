"""Foot soldiers for the fronts, and their rifles: skinned to the game's infantry skeleton, moved by its animations.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/soldiers.py -- [OUT_DIR] [mesh names]

A soldier is an altered copy of one of the game's own, read from the installed game (CWP_VICTORIA, or the usual Steam
folder): head, hands, body, skeleton, weights and uvs come from there; what dates him is cut away, reshaped and repainted,
and kit of ours is added. Map units: 1 m is about 0.594, front at -y, feet on z = 0, his left at +x.
The texture has two squares side by side: left the game's layout, right our kit. soldier_poses.py shows the result in motion.

    Base    the game's soldier as loose triangles in named parts, to cut, bend and paint over
    Body    collects the surfaces of the kit with uvs and bone weights, one Body for each level of detail
    Paint   a square of the texture, painted by place: every texel knows the point and the normal of the surface it covers
    Gun     a rifle built from outlines; the same outlines paint its side of the texture
"""
import importlib
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import dds
import pdxdata

GAME = Path(os.environ.get("CWP_VICTORIA") or "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game")
OUT = HERE.parent.parent / "gfx/models/military/cwp_infantry"
SOLDIERS = {"cwp_infantry_1950": ("soldier_1950", "cwp_rifle_battle_entity")}
RIFLES = {"cwp_rifle_battle": "rifle_battle", "cwp_rifle_curved": "rifle_curved"}
ARMS = "cwp_infantry_arms_01"
SWAP = [0, 2, 1]          # the game's y is Blender's z
FINE = 2                  # the atlas is painted this much larger and then shrunk
PERCENT = (0.0, 5.0, 3.0)  # as vanilla's infantry


def unit(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def ease(x, low=0.0, high=1.0):
    t = np.clip((np.asarray(x, float) - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- skeleton
class Skeleton:
    def __init__(self):
        source = GAME / "gfx/models/military/infantry/european/military_infantry_european_t3.mesh"
        bones = pdxdata.parse(source.read_bytes()).child("object").children[0].child("skeleton").children
        self.names = [b.name for b in bones]
        self.parents = [(b.get("pa") or [-1])[0] for b in bones]
        self.inverse = [b.get("tx") for b in bones]
        self.at = {}
        for name, tx in zip(self.names, self.inverse):
            turn = np.array(tx).reshape(4, 3).T
            self.at[name] = (-np.linalg.inv(turn[:, :3]) @ turn[:, 3])[SWAP]

    def write(self, node):
        holder = node.add("skeleton")
        for i, (name, parent, tx) in enumerate(zip(self.names, self.parents, self.inverse)):
            bone = holder.add(name).set("ix", "i", [i])
            if parent >= 0:
                bone.set("pa", "i", [parent])
            bone.set("tx", "f", tx)


# ---------------------------------------------------------------- the game's soldier
class Base:
    """One level of the game's soldier as loose triangles: pos, nor (n, 3, 3), uv (n, 3, 2), share (n, 3, bones), part (n,)."""

    charts, size = {}, 512

    def __init__(self, source, bones, level, name):
        """name(points, uv of one uv island) gives the part's name, or None to leave it out."""
        self.path, self.level = GAME / "gfx/models/military/infantry" / (source + ".mesh"), level
        shape = next(c for c in pdxdata.parse(self.path.read_bytes()).child("object").children if (c.get("lod") or [0])[0] == level)
        mesh = shape.child("mesh")
        get = lambda node, key, wide: np.array(node.get(key)).reshape(-1, wide)
        p, n, uv, tri = get(mesh, "p", 3)[:, SWAP], get(mesh, "n", 3)[:, SWAP], get(mesh, "u0", 2), get(mesh, "tri", 3)
        ix, w = get(mesh.child("skin"), "ix", 4), get(mesh.child("skin"), "w", 4)
        share = np.zeros((len(p), len(bones.names)))
        for k in range(4):
            np.add.at(share, (np.arange(len(p)), np.maximum(ix[:, k], 0)), np.where(ix[:, k] < 0, 0, w[:, k]))
        island = np.unique(np.round(np.concatenate([p, uv], 1), 4), axis=0, return_inverse=True)[1].reshape(-1)
        while True:  # the smallest number spreads over each island
            least = np.arange(island.max() + 1)
            np.minimum.at(least, island[tri].ravel(), np.repeat(island[tri].min(1), 3))
            if (least[island] == island).all():
                break
            island = least[island]
        tri = tri[:, ::-1]
        self.pos, self.nor, self.uv, self.share = p[tri], n[tri], uv[tri], share[tri]
        self.part = np.full(len(tri), "", object)
        for number in np.unique(island):
            mine = island[tri[:, 0]] == number
            self.part[mine] = name(self.pos[mine].reshape(-1, 3), self.uv[mine].reshape(-1, 2)) or ""
        self.keep(self.part != "")

    def keep(self, which):
        for key in ("pos", "nor", "uv", "share", "part"):
            setattr(self, key, getattr(self, key)[which])

    def on(self, *names):
        return np.isin(self.part, names)

    def cut(self, names, height):
        """Split the triangles of these parts where they cross a level plane; place, uv and weights are interpolated."""
        z = self.pos[..., 2] - height
        z[np.abs(z) < 1e-5] = 0
        crossing = np.flatnonzero(self.on(*names) & (z.min(1) < 0) & (z.max(1) > 0))
        pieces = {key: [] for key in ("pos", "nor", "uv", "share", "part")}
        for t in crossing:
            sides = {1: [], -1: []}
            for k in range(3):
                m = (k + 1) % 3
                corner = [getattr(self, key)[t, k] for key in ("pos", "nor", "uv", "share")]
                for side in (1, -1):
                    if z[t, k] * side >= 0:
                        sides[side].append(corner)
                if z[t, k] * z[t, m] < 0:
                    # the same share from both sides, so that neighbours meet
                    a, b = (k, m) if z[t, k] < z[t, m] else (m, k)
                    f = z[t, a] / (z[t, a] - z[t, b])
                    new = [getattr(self, key)[t, a] * (1 - f) + getattr(self, key)[t, b] * f for key in ("pos", "nor", "uv", "share")]
                    for side in (1, -1):
                        sides[side].append(new)
            for ring in sides.values():
                for k in range(1, len(ring) - 1):
                    for i, key in enumerate(("pos", "nor", "uv", "share")):
                        pieces[key].append([ring[0][i], ring[k][i], ring[k + 1][i]])
                    pieces["part"].append(self.part[t])
        if len(crossing):
            rest = np.ones(len(self.pos), bool)
            rest[crossing] = False
            self.keep(rest)
            for key, new in pieces.items():
                setattr(self, key, np.concatenate([getattr(self, key), np.array(new, object if key == "part" else float)]))

    def close(self, names, inside):
        """Fill the hole in these parts whose middle passes inside(point) with a fan; its uvs lie within the hole's outline."""
        mine = np.flatnonzero(self.on(*names))
        spot = np.unique(np.round(self.pos[mine].reshape(-1, 3), 4), axis=0, return_inverse=True)[1].reshape(-1, 3)
        edges = {(trio[k], trio[(k + 1) % 3]): (t, k) for t, trio in enumerate(spot) for k in range(3)}
        after = {b: (a, *edges[a, b]) for a, b in edges if (b, a) not in edges}  # walked backwards, so that the fan faces outwards
        while after:
            ring, at = [], next(iter(after))
            while at in after:
                at, t, k = after.pop(at)
                ring.append((mine[t], k))
            corner = [np.array([getattr(self, key)[t, k] for t, k in ring]) for key in ("pos", "nor", "uv", "share")]
            if len(ring) > 2 and inside(corner[0].mean(0)):
                middle = [c.mean(0) for c in corner]
                middle[1] = unit(middle[1])
                for key, c, m in zip(("pos", "nor", "uv", "share"), corner, middle):
                    setattr(self, key, np.concatenate([getattr(self, key), [[m, c[i], c[(i + 1) % len(ring)]] for i in range(len(ring))]]))
                self.part = np.concatenate([self.part, np.full(len(ring), names[0], object)])

    def smooth(self, names, crease=75):
        """New normals for parts whose shape has changed; parts named together run into each other."""
        mine = np.flatnonzero(self.on(*names))
        p = self.pos[mine]
        face = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        flat, spot = unit(face), np.unique(np.round(p.reshape(-1, 3), 4), axis=0, return_inverse=True)[1].reshape(-1, 3)
        around = {}
        for t, trio in enumerate(spot):
            for s in trio:
                around.setdefault(s, []).append(t)
        for t, trio in enumerate(spot):
            for k, s in enumerate(trio):
                near = np.array(around[s])
                self.nor[mine[t], k] = unit(face[near[flat[near] @ flat[t] > math.cos(math.radians(crease))]].sum(0))

    def hit(self, start, way, names):
        """First point and normal on these parts along a ray."""
        start, way = np.array(start, float), unit(way)
        p = self.pos[self.on(*names)]
        e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
        h = np.cross(way, e2)
        det = (e1 * h).sum(1)
        det = np.where(np.abs(det) < 1e-12, 1e-12, det)
        s = start - p[:, 0]
        q = np.cross(s, e1)
        u, v, far = (s * h).sum(1) / det, q @ way / det, (e2 * q).sum(1) / det
        good = (u > -1e-4) & (v > -1e-4) & (u + v < 1.0001) & (far > 0)
        best = np.flatnonzero(good)[far[good].argmin()]
        n = unit(np.cross(e1[best], e2[best]))
        return start + way * far[best], n if n @ way < 0 else -n

    def corners(self):
        """As Body.corners, for Paint. The right arm and leg lie on the left one's picture."""
        twin = self.on("arm", "shin", "boot", "sole", "hand", "cuff") & (self.pos[..., 0].mean(1) < 0)
        return self.pos, self.nor, self.uv, self.share, list(self.part), ~twin

    def texture(self, end):
        return dds.load(str(self.path)[:-5] + "_%s.dds" % end).astype(float)


# ---------------------------------------------------------------- surfaces
class Ring:
    """Cross section of a tube: half width, reach ahead and behind; power 2 is an ellipse, more is squarer."""

    def __init__(self, keep, centre, wide, fore, back=None, power=2.2, **more):
        self.keep, self.centre = keep, np.array(centre, float)  # keep: the last level of detail that has this ring
        self.wide, self.ahead, self.behind, self.power = wide, fore, fore if back is None else back, power
        self.more = more


class Body:
    """Surfaces of one level of detail. charts: {name: (x, y, width, height)} in texels of a size x size atlas."""

    def __init__(self, bones, charts, size, level):
        self.bones, self.charts, self.size, self.level = bones, charts, size, level
        self.parts = []  # points, corners (n, 3) into them, uv (n, 3, 2), weights (points, bones), crease, chart, first copy

    def add(self, points, faces, uvs, chart, weights, crease=50, mirror=False, flip=False):
        """faces: tuples of point numbers; uvs: one (s, t) for each corner, 0..1 in the chart, t downwards.
        weights: {bone: share}, a list of those for each point, or a function of the points that gives such a list."""
        points = np.array(points, float)
        x, y, w, h = self.charts[chart]
        if callable(weights):
            weights = weights(points)
        if isinstance(weights, dict):
            weights = [weights] * len(points)
        share = np.zeros((len(points), len(self.bones.names)))
        for row, entry in zip(share, weights):
            for bone, value in entry.items():
                row[self.bones.names.index(bone)] += value
        tris, corner = [], []
        for face, uv in zip(faces, uvs):
            for k in range(1, len(face) - 1):
                pick = (0, k + 1, k) if flip else (0, k, k + 1)
                tris.append([face[i] for i in pick])
                corner.append([uv[i] for i in pick])
        tris, corner = np.array(tris), np.array(corner, float)
        edge = 0.75  # stay clear of the neighbours
        corner = (np.array([x + edge, y + edge]) + corner * np.array([w - 2 * edge, h - 2 * edge])) / self.size
        a, b, c = (points[tris[:, i]] for i in range(3))
        real = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-9
        tris, corner = tris[real], corner[real]
        self.parts.append((points, tris, corner, share, crease, chart, True))
        if mirror:
            other = [self.bones.names.index({"l_": "r_", "r_": "l_"}.get(n[:2], n[:2]) + n[2:]) for n in self.bones.names]
            self.parts.append((points * [-1, 1, 1], tris[:, ::-1], corner[:, ::-1], share[:, other], crease, chart, False))

    def tube(self, chart, rings, sides, weights, across=(1, 0, 0), ahead=(0, -1, 0), seam=math.pi, bend=None, crease=60, mirror=False,
             caps=(False, False), angles=None):
        """Surface through the rings. Angles run from ahead towards across; the chart is cut open at seam.
        across and ahead may differ for each ring (ring.more). bend(point, angle, ring) moves points."""
        shown = [r for r in rings if r.keep >= self.level]
        if angles is None:
            angles = [seam - 2 * math.pi + 2 * math.pi * k / sides for k in range(sides + 1)]
        start, span = angles[0], angles[-1] - angles[0]
        way = [0.0]
        for a, b in zip(rings, rings[1:]):  # t follows all rings, so that every level uses the same picture
            size = abs(a.wide - b.wide) + abs(a.ahead - b.ahead)
            way.append(way[-1] + max(np.linalg.norm(a.centre - b.centre), 0.5 * size, 1e-4))
        rows = {id(r): w / way[-1] for r, w in zip(rings, way)}
        points, spots = [], []
        for ring in shown:
            u, f = unit(ring.more.get("across", across)), unit(ring.more.get("ahead", ahead))
            for angle in angles:
                s, c = math.sin(angle), math.cos(angle)
                e = 2 / ring.power
                p = ring.centre + u * ring.wide * math.copysign(abs(s) ** e, s) + f * (ring.ahead if c > 0 else ring.behind) * math.copysign(abs(c) ** e, c)
                points.append(bend(p, angle, ring) if bend else p)
                spots.append(((angle - start) / span, rows[id(ring)]))
        n = len(angles)
        faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(shown) - 1) for i in range(n - 1)]
        for end, j in zip(caps, (0, len(shown) - 1)):
            if end:
                ring = list(range(j * n, j * n + n - 1))
                faces.append(tuple(ring if j else ring[::-1]))
        points = np.array(points)
        turn = 0  # outwards is away from the rings' middles
        for f in faces[:(len(shown) - 1) * (n - 1)]:
            a, b, c, d = (points[i] for i in f)
            turn += np.cross(c - a, d - b) @ ((a + b + c + d) / 4 - (shown[f[0] // n].centre + shown[f[2] // n].centre) / 2)
        flip = turn < 0
        if callable(weights) or isinstance(weights, dict):
            shares = weights
        else:  # one entry for each ring
            shares = [entry for ring, entry in zip(rings, weights) if ring.keep >= self.level for _ in angles]
        if flip:
            body = (len(shown) - 1) * (n - 1)
            faces = [f if k < body else f[::-1] for k, f in enumerate(faces)]
        self.add(points, faces, [[spots[i] for i in f] for f in faces], chart, shares, crease, mirror, flip)

    def box(self, chart, centre, right, up, out, wide, high, deep, weights, taper=0.86, lid=1.0, mirror=False, back=False, crease=35):
        """Bag or pouch: back at centre, front smaller by taper, its upper edge at lid of the depth. The chart shows it unfolded:
        front in the middle, sides, top and bottom around it."""
        centre, right, up, out = np.array(centre, float), unit(right), unit(up), unit(out)
        w, h = wide / 2, high / 2
        base = [centre + right * a * w + up * b * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        face = [centre + right * a * w * taper + up * b * h * taper + out * deep * (lid if b > 0 else 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s0, t0 = deep / (wide + 2 * deep), deep / (high + 2 * deep)
        inner = [(s0, 1 - t0), (1 - s0, 1 - t0), (1 - s0, t0), (s0, t0)]
        outer = [[(s0, 1), (1 - s0, 1)], [(1, 1 - t0), (1, t0)], [(1 - s0, 0), (s0, 0)], [(0, t0), (0, 1 - t0)]]
        faces, uvs = [(4, 5, 6, 7)], [inner]
        for k in range(4):
            m = (k + 1) % 4
            faces.append((k, m, 4 + m, 4 + k))
            uvs.append([outer[k][0], outer[k][1], inner[m], inner[k]])
        if back:
            faces.append((3, 2, 1, 0))
            uvs.append([inner[2], inner[3], inner[0], inner[1]])
        flip = np.cross(right, up) @ out < 0
        self.add(base + face, faces, uvs, chart, weights, crease, mirror, flip)

    def ribbon(self, chart, line, normals, wide, thick, weights, mirror=False):
        """Strap along a line of points on a surface, with sloping edges."""
        line, normals = np.array(line, float), unit(normals)
        ahead = unit(np.gradient(line, axis=0))
        side = unit(np.cross(ahead, normals))
        way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        way /= way[-1]
        across = ((-0.5, -0.6, 0), (-0.42, 1, 0.14), (0.42, 1, 0.86), (0.5, -0.6, 1))
        points = [p + side[i] * wide * a + normals[i] * thick * b for i, p in enumerate(line) for a, b, _ in across]
        faces, uvs = [], []
        for i in range(len(line) - 1):
            for k in range(3):
                faces.append((i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4))
                uvs.append([(way[i], across[k][2]), (way[i], across[k + 1][2]), (way[i + 1], across[k + 1][2]), (way[i + 1], across[k][2])])
        a, b, c = (np.array(points[faces[1][i]]) for i in range(3))
        self.add(points, faces, uvs, chart, weights, 30, mirror, np.cross(b - a, c - a) @ normals[0] < 0)

    # -------------------------------------------------------- the finished level
    def corners(self):
        """Everything as loose triangles: position, normal, uv (n, 3, ...), weights, chart name and first copy for each triangle."""
        out = []
        for points, tris, uv, share, crease, chart, first in self.parts:
            p = points[tris]
            face = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            flat = unit(face)
            _, spot = np.unique(np.round(points, 5), axis=0, return_inverse=True)
            spot = spot.reshape(-1)[tris]
            normal = np.zeros_like(p)
            around = {}
            for t, trio in enumerate(spot):
                for s in trio:
                    around.setdefault(s, []).append(t)
            limit = math.cos(math.radians(crease))
            for t, trio in enumerate(spot):
                for k, s in enumerate(trio):
                    near = np.array(around[s])
                    near = near[flat[near] @ flat[t] > limit]
                    normal[t, k] = face[near].sum(0)
            out.append((p, unit(normal), uv, share[tris], [chart] * len(tris), [first] * len(tris)))
        return [np.concatenate([o[i] for o in out]) for i in range(4)] + [np.array(sum((o[i] for o in out), [])) for i in (4, 5)]

    def count(self):
        return sum(len(p[1]) for p in self.parts)


def merge(pos, nor, uv, share=None):
    """Loose triangles in Blender space to the game's vertices: position, normal, tangent, uv, triangles, four bones and weights."""
    pos, nor = pos[:, ::-1][..., SWAP], nor[:, ::-1][..., SWAP]  # left-handed, so the winding turns round
    uv = uv[:, ::-1]
    e1, e2, d1, d2 = pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0], uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    flat = np.abs(det) < 1e-12
    q = np.where(flat, 1, det)[:, None]
    tangent, down = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / q, (e2 * d1[:, :1] - e1 * d2[:, :1]) / q
    tangent[flat] = e1[flat]
    sign = np.sign((np.cross(nor.mean(1), tangent) * down).sum(1))
    sign[sign == 0] = 1
    columns = [pos.reshape(-1, 3), nor.reshape(-1, 3), uv.reshape(-1, 2), np.repeat(sign, 3)[:, None]]
    if share is not None:
        share = share[:, ::-1].reshape(len(pos) * 3, -1)
        columns.append(share)
    data = np.concatenate(columns, 1)
    _, first, index = np.unique(np.round(data, 5), axis=0, return_index=True, return_inverse=True)
    index, data = index.reshape(-1), data[first]
    summed = np.zeros((len(data), 3))
    np.add.at(summed, index, np.repeat(unit(tangent), 3, 0))
    n = data[:, 3:6]
    summed -= n * (summed * n).sum(1)[:, None]
    weak = np.linalg.norm(summed, axis=1) < 1e-6
    summed[weak] = np.cross(n[weak], np.where(np.abs(n[weak][:, :1]) < 0.9, [[1, 0, 0]], [[0, 1, 0]]))
    out = [data[:, :3], n, np.concatenate([unit(summed), data[:, 8:9]], 1), data[:, 6:8], index]
    if share is None:
        return out + [None, None]
    share = data[:, 9:]
    order = np.argsort(-share, axis=1, kind="stable")[:, :4]
    top = np.take_along_axis(share, order, 1)
    top[top < 0.01] = 0
    top /= top.sum(1, keepdims=True)
    return out + [np.where(top > 0, order, -1), top]


def write_mesh(path, levels, texture, bones=None, locators=None, percent=PERCENT):
    """levels: for each level of detail what merge() returns. Returns the shape names."""
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    holder = root.add("object").set("lodperc", "f", percent[:len(levels)])
    names = []
    for level, (p, n, ta, uv, tri, ix, w) in enumerate(levels):
        names.append("%s_LOD_%dShape" % (path.stem, level))
        shape = holder.add(names[-1]).set("lod", "i", [level])
        mesh = shape.add("mesh")
        for key, kind, values in (("p", "f", p), ("n", "f", n), ("ta", "f", ta), ("u0", "f", uv), ("tri", "i", tri)):
            mesh.set(key, kind, np.asarray(values).ravel().tolist())
        low, high = p.min(0), p.max(0)
        middle = (low + high) / 2
        mesh.set("boundingsphere", "f", [*middle.tolist(), float(np.linalg.norm(p - middle, axis=1).max())])
        mesh.add("aabb").set("min", "f", low.tolist()).set("max", "f", high.tolist())
        look = mesh.add("material").set("shader", "s", ["standard"])
        for key, end in (("diff", "diffuse"), ("n", "normal"), ("spec", "properties")):
            look.set(key, "s", ["%s_%s.dds" % (texture, end)])
        if ix is not None:
            mesh.add("skin").set("bones", "i", [4]).set("ix", "i", ix.ravel().tolist()).set("w", "f", w.ravel().tolist())
            bones.write(shape)
        print("%s: %d vertices, %d triangles" % (names[-1], len(p), len(tri) // 3), flush=True)
    spots = root.add("locator")
    for name, (x, y, z) in (locators or {}).items():
        spots.add(name).set("p", "f", [x, y, z]).set("q", "f", [0, 0, 0, -1]).set("tx", "f", [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1])
    path.write_bytes(pdxdata.serialise(root))
    return names


# ---------------------------------------------------------------- painting
def blurred(a, radius, times=2):
    """Box blur, repeated."""
    r = int(radius)
    for _ in range(times if r else 0):
        for axis in (0, 1):
            pad = [(0, 0)] * a.ndim
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis)
            n = c.shape[axis]
            a = (np.take(c, range(2 * r + 1, n), axis) - np.take(c, range(0, n - 2 * r - 1), axis)) / (2 * r + 1)
    return a


class Paint:
    """Square atlas over a Body (level 0). Colour 0..255, height in map units, rough, spec, metal 0..255, tint 0..1 for each of
    the country's three colours. Fields p, n, s, t give the point, the normal and the place in the chart of every texel."""

    def __init__(self, body, seed=1):
        self.size = size = body.size * FINE
        self.body, self.rng = body, np.random.default_rng(seed)
        self.p, self.n = np.zeros((size, size, 3)), np.zeros((size, size, 3))
        self.chart = np.zeros((size, size), int)
        self.names = list(body.charts) or sorted(set(body.part))
        self.s, self.t = np.zeros((size, size)), np.zeros((size, size))
        pos, nor, uv, _, chart, first = body.corners()
        for p, n, q, name in ((pos[i], nor[i], uv[i] * size, chart[i]) for i in np.flatnonzero(first)):
            self._lay(p, n, q, self.names.index(name) + 1)
        inside = self.chart > 0
        self.inside = inside.copy()
        for name, (x, y, w, h) in body.charts.items():
            part = slice(y * FINE, (y + h) * FINE), slice(x * FINE, (x + w) * FINE)
            row, column = np.mgrid[0:h * FINE, 0:w * FINE]
            self.s[part], self.t[part] = (column + 0.5) / (w * FINE), (row + 0.5) / (h * FINE)
        for _ in range(10):  # bleed, for the coarser mips
            empty = self.chart == 0
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                near = np.roll(self.chart, (dy, dx), (0, 1))
                take = empty & (near > 0)
                for a in (self.p, self.n):
                    a[take] = np.roll(a, (dy, dx), (0, 1))[take]
                self.chart[take] = near[take]
                empty &= ~take
        self.colour = np.zeros((size, size, 3)) + (90, 88, 64)
        self.height, self.tint = np.zeros((size, size)), np.zeros((size, size, 3))
        self.rough, self.spec, self.metal = np.full((size, size), 216.0), np.full((size, size), 100.0), np.zeros((size, size))

    def _lay(self, p, n, q, number):
        low, high = np.floor(q.min(0) - 1).astype(int), np.ceil(q.max(0) + 1).astype(int)
        low, high = np.maximum(low, 0), np.minimum(high, self.size - 1)
        x, y = np.meshgrid(np.arange(low[0], high[0] + 1) + 0.5, np.arange(low[1], high[1] + 1) + 0.5)
        a, b, c = q
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            return
        v = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        share = np.stack([1 - v - w, v, w], -1)
        hit = share.min(-1) > -1e-6
        yy, xx = y[hit].astype(int), x[hit].astype(int)
        self.p[yy, xx], self.n[yy, xx], self.chart[yy, xx] = share[hit] @ p, unit(share[hit] @ n), number

    def on(self, *names):
        return np.isin(self.chart, [self.names.index(n) + 1 for n in names])

    def noise(self, scale, seed=0, stretch=(1, 1, 1)):
        """Smooth noise over the surface's place in space, about -1..1; scale in map units."""
        rng = np.random.default_rng(seed)
        q = self.p / np.array(stretch) / scale + 100
        cell = np.floor(q).astype(int)
        f = q - cell
        f = f * f * (3 - 2 * f)
        table = rng.uniform(-1, 1, 4096)
        out = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    key = ((cell[..., 0] + dx) * 73856093 ^ (cell[..., 1] + dy) * 19349663 ^ (cell[..., 2] + dz) * 83492791) % 4096
                    out = out + table[key] * np.where(dx, f[..., 0], 1 - f[..., 0]) * np.where(dy, f[..., 1], 1 - f[..., 1]) * np.where(dz, f[..., 2], 1 - f[..., 2])
        return out

    def mix(self, share, colour, rough=None, spec=None, metal=None):
        share = np.asarray(share, float)
        self.colour += (np.asarray(colour, float) - self.colour) * share[..., None]
        for field, value in ((self.rough, rough), (self.spec, spec), (self.metal, metal)):
            if value is not None:
                field += (value - field) * share

    def shade(self, share, factor):
        self.colour *= (1 + (factor - 1) * np.asarray(share, float))[..., None]

    @staticmethod
    def rect(a, b, a0, a1, b0, b1, round_=0.0):
        """Distance to the edge of a rectangle in two fields: below 0 inside."""
        da, db = np.abs(a - (a0 + a1) / 2) - (a1 - a0) / 2 + round_, np.abs(b - (b0 + b1) / 2) - (b1 - b0) / 2 + round_
        return np.hypot(np.maximum(da, 0), np.maximum(db, 0)) + np.minimum(np.maximum(da, db), 0) - round_

    def patch(self, where, d, lift=0.0016, stitch=0.0035, shade=0.62, soft=0.0012):
        """Sewn-on piece: raised inside d < 0, dark line around it, seam within."""
        self.height += np.where(where, lift * (1 - ease(d, -soft, soft)), 0)
        self.shade(np.where(where, np.exp(-((d - soft * 0.6) / (soft * 1.1)) ** 2), 0), shade)
        if stitch:
            self.groove(where, np.abs(d + stitch), 0.0008, 0.0004, 0.88)

    def groove(self, where, d, wide=0.001, deep=0.0008, shade=0.75):
        """Furrow along the line d = 0."""
        g = np.where(where, np.exp(-(d / wide) ** 2), 0)
        self.height -= deep * g
        self.shade(g, shade)

    def dot(self, where, d, radius, colour, lift=0.0015, **look):
        """Button or stud; d is the distance from its middle."""
        inside = np.where(where, 1 - ease(d, radius * 0.75, radius * 1.1), 0)
        self.shade(np.where(where, np.exp(-((d - radius * 1.1) / (radius * 0.45)) ** 2), 0), 0.6)
        self.mix(inside, colour, **look)
        self.height += inside * lift

    def fold(self, where, line, wide, high):
        """Crease along a line in space: a ridge with a hollow beside it, fading out at both ends."""
        line = np.array(line, float)
        spots = self.p[where]
        near, along = np.full(len(spots), 1e9), np.zeros(len(spots))
        n = len(line) - 1
        for i in range(n):
            a, d = line[i], line[i + 1] - line[i]
            f = np.clip((spots - a) @ d / (d @ d), 0, 1)
            off = np.linalg.norm(spots - a - f[:, None] * d, axis=1)
            closer = off < near
            near[closer], along[closer] = off[closer], ((i + f) / n)[closer]
        x = near / wide
        self.height[where] += high * np.sin(np.pi * along) ** 0.7 * (np.exp(-x ** 2) - 0.45 * np.exp(-((x - 1.7) / 0.8) ** 2))

    def limb_folds(self, where, a, b, across, radius, folds):
        """Folds on a limb from a to b: (place 0..1, turn in degrees, change of place, change of turn, width, height).
        Turn 0 is across, 90 is a quarter round it."""
        a, b = np.array(a, float), np.array(b, float)
        along = unit(b - a)
        u = unit(np.array(across, float) - along * (np.array(across, float) @ along))
        v = np.cross(along, u)
        for place, turn, dp, dt, wide, high in folds:
            line = []
            for k in range(6):
                f = k / 5 - 0.5
                q = math.radians(turn + dt * f)
                line.append(a + (b - a) * (place + dp * f) + radius * (u * math.cos(q) + v * math.sin(q)))
            self.fold(where, line, wide, high)

    def occlusion(self, bodies, rays=48, reach=0.22, step=4):
        """Share of open sky for each texel, 0..1, from rays against the whole soldier."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        pos = np.concatenate([b.corners()[0] for b in bodies])
        tree = BVHTree.FromPolygons(pos.reshape(-1, 3).tolist(), np.arange(len(pos) * 3).reshape(-1, 3).tolist())
        k = np.arange(rays) + 0.5
        turn, lift = np.pi * (1 + 5 ** 0.5) * k, np.sqrt(1 - k / rays)
        flat = np.sqrt(1 - lift ** 2)
        dome = np.stack([flat * np.cos(turn), flat * np.sin(turn), lift], 1)
        half = step // 2
        seen, points, normals = self.chart[half::step, half::step] > 0, self.p[half::step, half::step], self.n[half::step, half::step]
        light = np.zeros(seen.shape)
        for i, j in zip(*np.nonzero(seen)):
            n = normals[i, j]
            u = unit(np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)))
            aim = dome[:, :1] * u + dome[:, 1:2] * np.cross(n, u) + dome[:, 2:] * n
            start = Vector(points[i, j] + n * 0.0035)
            got = 0.0
            for ray in aim.tolist():
                far = tree.ray_cast(start, Vector(ray), reach)[3]
                got += 1 if far is None else (far / reach) ** 0.7
            light[i, j] = got / rays
        share = seen.astype(float)
        wide = [np.repeat(np.repeat(a, step, 0), step, 1) for a in (light, share)]
        same = np.where(self.chart > 0, 1.0, 0)
        light, share = (blurred(a, 2) for a in (wide[0], wide[1]))
        return np.where(same > 0, light / np.maximum(share, 1e-3), 1)

    def finish(self, occlusion, relief=1.0, light=(0.0, -0.35, 0.9), own=1.0, slopes=None):
        """Bake the shape's own shading into the colours, as vanilla's units have it: diffuse, normal, properties, masks.
        own: 1 where the picture is all ours, 0 where the game's, with its shading, shows through; slopes: the game's relief."""
        slope = []
        for axis in (1, 0):
            dp = (np.roll(self.p, -1, axis) - np.roll(self.p, 1, axis)) / 2
            dh = (np.roll(self.height, -1, axis) - np.roll(self.height, 1, axis)) / 2
            wide = np.linalg.norm(dp, axis=-1)
            same = (np.roll(self.chart, -1, axis) == self.chart) & (np.roll(self.chart, 1, axis) == self.chart) & (wide > 1e-6) & (wide < 0.02)
            slope.append((np.where(same, np.clip(dh / np.maximum(wide, 1e-5), -1.6, 1.6), 0) * relief, np.where(same[..., None], dp / np.maximum(wide, 1e-6)[..., None], 0)))
        (sx, tx), (sy, ty) = slope
        bent = unit(self.n - sx[..., None] * tx - sy[..., None] * ty)
        light = unit(light)
        glow = 0.96 + 0.12 * (self.n @ light) * own + 0.34 * ((bent - self.n) @ light)
        hollow = self.height - blurred(self.height, 5)
        glow *= 1 + np.clip(hollow / 0.0040, -0.3, 0.15)
        glow *= 1 + (0.5 * np.clip(occlusion, 0, 1) ** 0.9 * 1.06 - 0.5) * (0.55 + 0.45 * own)
        colour = np.clip(self.colour * np.clip(glow, 0.25, 1.4)[..., None], 0, 255)
        half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
        colour, sx, sy = half(colour), half(sx), half(sy)
        soft = (blurred(colour, 1, 1))
        colour = np.clip(colour + (colour - soft) * 0.35, 0, 255)
        if slopes is not None:
            sx, sy = sx + slopes[0], sy + slopes[1]
        length = np.sqrt(sx ** 2 + sy ** 2 + 1)
        normal = np.zeros(colour.shape[:2] + (4,))
        normal[..., 0] = normal[..., 1] = 127.5 - 127.5 * sx / length
        normal[..., 3] = 127.5 + 127.5 * sy / length
        looks = np.stack([np.zeros_like(sx), half(self.spec), half(self.metal), half(self.rough)], -1)
        return colour, normal, looks, half(self.tint) * 255


def filled(image, hole, known):
    """The image with a hole closed smoothly from the known texels around it."""
    known = known & ~hole
    out, done = image.copy(), known.astype(float)
    for radius in (2, 4, 8, 16, 32, 64):
        weight = blurred(done, radius)
        new = blurred(out * done[..., None], radius) / np.maximum(weight, 1e-6)[..., None]
        take = hole & (done == 0) & (weight > 0.02)
        out[take], done[take] = new[take], 1
    for _ in range(12):
        weight = blurred((known | hole).astype(float), 3)
        soft = blurred(out * (known | hole)[..., None], 3) / np.maximum(weight, 1e-6)[..., None]
        out[hole] = soft[hole]
    return out


# ---------------------------------------------------------------- rifles
class Gun:
    """Rifle in the space of the hand: (z, y) as in the game, muzzle at -z, y up, the grip of the right hand at 0.

    Pieces are outlines in the side view, a little thinner at the edge than in the middle. The same outlines are filled in on the
    arms' texture, so the side view is the picture, and the narrow faces take the colour of the outline's edge."""

    def __init__(self, box, scale=600.0):
        self.x, self.y, self.w, self.h = box  # place on the texture; box's middle row is y = 0 minus offset
        self.scale = scale
        self.pieces, self.marks = [], []
        self.z0, self.top = -0.52, 0.09       # the picture's left edge and upper edge

    def spot(self, z, y):
        return self.x + (z - self.z0) * self.scale, self.y + (self.top - y) * self.scale

    def piece(self, outline, thick, material, keep=1, edge=0.6, x=0.0):
        """outline: (z, y) points of a convex shape; thick in the middle, edge of it at the outline (1 = a plain slab)."""
        shape = np.array(outline, float)
        after = np.roll(shape, -1, 0)
        if (shape[:, 0] * after[:, 1] - after[:, 0] * shape[:, 1]).sum() < 0:
            shape = shape[::-1]
        self.pieces.append((shape, thick, material, keep, edge, x))

    def rod(self, z0, z1, y, radius, material, keep=1, sides=6):
        self.pieces.append(((z0, z1, y, radius, sides), None, material, keep, None, 0.0))

    def mark(self, kind, *numbers):
        """Drawing on the side: ("line", z0, y0, z1, y1, width, factor) or ("dot", z, y, radius, factor)."""
        self.marks.append((kind, numbers))

    def triangles(self, level, size):
        pos, nor, uvs = [], [], []

        def face(points, spots, normals=None):
            for k in range(1, len(points) - 1):
                trio = [points[i] for i in (0, k, k + 1)]
                n = np.cross(np.subtract(trio[1], trio[0]), np.subtract(trio[2], trio[0]))
                if np.linalg.norm(n) > 1e-9:
                    pos.append(trio)
                    nor.append([unit(n)] * 3 if normals is None else [normals[i] for i in (0, k, k + 1)])
                    uvs.append([spots[i] for i in (0, k, k + 1)])

        for shape, thick, _, keep, edge, x in self.pieces:
            if keep < level:
                continue
            if thick is None:
                z0, z1, y, r, sides = shape
                if level:
                    sides = 4
                for k in range(sides):
                    a, b = (2 * math.pi * (k + i + 0.5) / sides for i in (0, 1))
                    order = ((z0, b), (z0, a), (z1, a), (z1, b))
                    ring = [(r * math.cos(q), z, y + r * math.sin(q)) for z, q in order]
                    around = [(math.cos(q), 0, math.sin(q)) for _, q in order]
                    face(ring, [self.spot(p[1], p[2]) for p in ring], around)
                end = [(r * math.cos(2 * math.pi * (k + 0.5) / sides), z0, y + r * math.sin(2 * math.pi * (k + 0.5) / sides)) for k in range(sides)]
                face(end, [self.spot(z0 + 0.004, y)] * sides)
                continue
            n = len(shape)
            middle = shape.mean(0)
            inner = shape + (middle - shape) * np.minimum(0.0055 / np.maximum(np.linalg.norm(middle - shape, axis=1), 1e-6), 0.6)[:, None]
            for side in (1, -1):
                rim = [(x + side * thick / 2 * edge, z, y) for z, y in shape]
                top = [(x + side * thick / 2, z, y) for z, y in inner]
                turn = (lambda q: q) if side > 0 else (lambda q: q[::-1])
                if edge < 1 and level == 0:
                    face(turn(top), turn([self.spot(p[1], p[2]) for p in top]))
                    for k in range(n):
                        m = (k + 1) % n
                        ring = [rim[k], rim[m], top[m], top[k]]
                        face(turn(ring), turn([self.spot(p[1], p[2]) for p in ring]))
                else:
                    rim = [(x + side * thick / 2 * (1 + edge) / 2, z, y) for z, y in shape]
                    face(turn(rim), turn([self.spot(p[1], p[2]) for p in rim]))
            half = thick / 2 * (edge if edge < 1 and level == 0 else (1 + edge) / 2)
            for k in range(n):
                a, b = shape[k], shape[(k + 1) % n]
                ring = [(x - half, *a), (x - half, *b), (x + half, *b), (x + half, *a)]
                pull = [self.spot(*(p + (middle - p) * 0.06)) for p in (a, b, b, a)]
                face(ring, pull)
        return np.array(pos, float), np.array(nor, float), np.array(uvs, float) / np.array(size)

    def paint(self, sheet):
        """Fill the outlines, back to front in the order of the pieces."""
        colour, height, looks, size = sheet
        part = slice(self.y, self.y + self.h), slice(self.x, self.x + self.w)
        row, column = np.mgrid[0:self.h, 0:self.w] + 0.5
        z, y = self.z0 + column / self.scale, self.top - row / self.scale
        rng = np.random.default_rng(self.y + 5)
        grain = blurred(rng.normal(size=(self.h, self.w)), 1, 1)
        streak = np.repeat(rng.normal(size=(self.h, self.w // 16 + 1)), 16, 1)[:, :self.w]
        streak = blurred(streak, 3, 1)
        c, h, k = np.zeros((self.h, self.w, 3)), np.zeros((self.h, self.w)), np.zeros((self.h, self.w, 4))
        filled = np.zeros((self.h, self.w), bool)
        for shape, thick, material, *_ in self.pieces:
            if thick is None:
                z0, z1, mid, r, _ = shape
                d = np.maximum(np.abs(y - mid) - r, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2)
                bulge = np.sqrt(np.clip(1 - ((y - mid) / r) ** 2, 0, 1)) * r
            else:
                d = np.full(z.shape, 1e9)
                odd = np.zeros(z.shape, bool)
                for a, b in zip(shape, np.roll(shape, -1, 0)):
                    e = b - a
                    f = np.clip(((z - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1)
                    d = np.minimum(d, np.hypot(z - a[0] - f * e[0], y - a[1] - f * e[1]))
                    with np.errstate(divide="ignore", invalid="ignore"):
                        odd ^= ((a[1] > y) != (b[1] > y)) & (z < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
                d = np.where(odd, -d, d)
                bulge = np.clip(-d, 0, 0.006)
            inside = d < 0.0012
            tone, rough, spec, metal, wood = MATERIALS[material]
            base = np.array(tone, float) * (1 + 0.05 * grain[..., None])
            if wood:
                base = base * (1 + 0.11 * streak[..., None])
            up = np.gradient(bulge, axis=0) * self.scale / 1.0
            base = base * np.clip(1 + 0.30 * up / 1.2, 0.6, 1.35)[..., None]
            rim = np.exp(-((d + 0.0012) / 0.0011) ** 2)[..., None]  # bright worn edges
            worn = 0.15 if wood else 0.32
            base = base * (1 - worn * rim) + (np.array(tone) * 1.65 + 12) * worn * rim
            c[inside], h[inside] = base[inside], bulge[inside] * 600
            k[inside] = (0, spec, metal, rough)
            ring = (d > 0.0012) & (d < 0.004) & filled  # shadow on what lies behind
            c[ring] *= 0.62
            filled |= inside
        for kind, q in self.marks:
            if kind == "line":
                a, b = np.array(q[:2]), np.array(q[2:4]) - np.array(q[:2])
                f = np.clip(((z - a[0]) * b[0] + (y - a[1]) * b[1]) / (b @ b), 0, 1)
                share = 1 - ease(np.hypot(z - a[0] - f * b[0], y - a[1] - f * b[1]), q[4] * 0.6, q[4] * 1.2)
            else:
                share = 1 - ease(np.hypot(z - q[0], y - q[1]), q[2] * 0.7, q[2] * 1.2)
            c *= (1 + (q[-1] - 1) * share)[..., None]
            h += share * (0.8 if q[-1] > 1 else -0.8)
        for _ in range(24):  # no background at the edges
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                near = np.roll(filled, (dy, dx), (0, 1))
                take = ~filled & near
                for a in (c, h, k):
                    a[take] = np.roll(a, (dy, dx), (0, 1))[take]
                filled |= take
        c[~filled], k[~filled] = (50, 46, 42), (0, 100, 40, 190)
        colour[part], height[part], looks[part] = c, h, k


MATERIALS = {  # colour, rough, specular, metal, grain
    "steel": ((56, 57, 60), 120, 120, 120, False), "black": ((40, 40, 42), 165, 90, 40, False),
    "wood": ((98, 66, 42), 175, 90, 0, True), "dark_wood": ((82, 55, 36), 175, 90, 0, True),
    "magazine": ((66, 66, 66), 135, 120, 130, False), "worn": ((96, 96, 96), 110, 130, 170, False),
}


# ---------------------------------------------------------------- .asset files
SETTING = """
	meshsettings = {{
		name = "{shape}"
		index = 0
		texture_diffuse = "{texture}_diffuse.dds"
		texture_normal = "{texture}_normal.dds"
		texture_specular = "{texture}_properties.dds"
{more}		shader = "standard"
		shader_file = "gfx/FX/pdxmesh.shader"
	}}
"""
TINT = """		texture = {{ file = "{texture}_masks.dds" index = 6 }}
		additional_shader_defines = {{ "UNIT_COLOR" }}
"""
MOVES = ("blunderbuss_idle_01", "blunderbuss_idle_02", "blunderbuss_walk_01", "blunderbuss_victory_01", "blunderbuss_defeat_01", "blunderbuss_defeat_02",
         "blunderbuss_scout_01", "blunderbuss_scout_02", "chauchat_defensive", "chauchat_aggressive", "tommygun_defensive", "tommygun_aggressive")
SOUND = "event:/SFX/Animation/generic/infantry/anm_%s"
# The states that vanilla's squad has at the front: name, animation, loops, chance, weapon's state, offset, own sound
STATES = (("idle", "blunderbuss_idle_01", True, 0, "idle", False, True), ("walk", "blunderbuss_walk_01", True, 0, "idle", False, True),
          ("victory", "blunderbuss_victory_01", True, 0, None, True, True), ("defeat", "blunderbuss_defeat_01", False, 1, "idle", False, True),
          ("defeat", "blunderbuss_defeat_02", False, 1, "idle", False, True), ("defend", "chauchat_defensive", True, 0, "fire_defensive_01", True, False),
          ("advance", "chauchat_aggressive", True, 0, "fire_aggressive_01", True, False))
WEAPON = "event:/SFX/Animation/weapons/infantry/chauchat/"
SHOTS = (("fire_defensive_01", (1.466, 6.5, 11.566), "arms/chauchat_defensive", "wpn_infantry_chauchat_burst_4rounds", "anm_fire_defensive_chauchat_01"),
         ("fire_aggressive_01", (0.8, 6.8), "arms/chauchat", "wpn_infantry_chauchat_burst_8rounds", "anm_fire_aggressive_chauchat_01"))


def call(move):
    """Vanilla's name for an animation, so that its states fit our mesh."""
    gun, _, way = move.partition("_")
    return "infantry_%s_animation" % (move if gun == "blunderbuss" else "%s_fire_%s" % (gun, way))


def head(name, texture, shapes, source, tint, percent):
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent[:len(shapes)]) if i)
    text = "# Cold War Project: generated by tools/3d/%s\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n\tlod_percentages = {\n%s\t}\n" % (source, name, name, levels)
    return text + "".join(SETTING.format(shape=s, texture=texture, more=TINT.format(texture=texture) if tint else "") for s in shapes)


def soldier_asset(name, shapes, weapon):
    text = head(name, name, shapes, "soldiers.py", True, PERCENT) + "\n\t# the game's own animations\n"
    text += "\tanimation = { id = \"bind_pose_animation\" type = \"../infantry/animation/military_infantry_european_body_t1_bind_pose.anim\" }\n"
    for move in MOVES:
        text += "\tanimation = { id = \"%s\" type = \"../infantry/animation/military_infantry_%s.anim\" }\n" % (call(move), move)
    text += "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\tattach = { name = weapon r_hand_attach = \"%s\" }\n\n" % (name, name, weapon)
    text += "\tget_state_from_parent = yes\n\tdefault_state = \"walk\"\n"
    for state, move, loops, chance, gun, offset, sound in STATES:
        text += "\n\tstate = { name = \"%s\"\n" % state
        text += "\t\tchance = %d\n" % chance if chance else ""
        text += "\t\ttime_offset = { 0.0 10.0 }\n" if offset else ""
        text += "\t\tanimation = \"%s\"\n\t\tlooping = %s\n" % (call(move), "yes" if loops else "no")
        text += "\t\tpropagate_state = { weapon = \"%s\" }\n" % gun if gun else ""
        text += "\t\tevent = { time = 0.0 keep_sound = no sound = { soundeffect = \"%s\" } }\n" % (SOUND % call(move)) if sound else ""
        text += "\t}\n"
    return text + "}\n"


def rifle_asset(name, shapes):
    text = head(name, ARMS, shapes, "soldiers.py", False, (0.0, 4.0)) + "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n" % (name, name)
    text += "\tdefault_state = \"idle\"\n\tstate = { name = \"idle\" state_time = 5 looping = yes }\n"
    for state, times, flash, bang, handling in SHOTS:
        text += "\n\tstate = { name = \"%s\"\n" % state
        for time in times:
            text += "\t\tevent = { time = %s node = \"loc_vfx\" particle = \"%s\" trigger_once = no keep_particle = no keep_sound = no sound = { soundeffect = \"%s%s\" } }\n" % (time, flash, WEAPON, bang)
        text += "\t\tevent = { time = 0 node = \"loc_vfx\" trigger_once = no keep_particle = no keep_sound = no sound = { soundeffect = \"%s%s\" } }\n\t}\n" % (WEAPON, handling)
    return text + "}\n"


# ---------------------------------------------------------------- building
def model(name):
    return importlib.import_module("models." + name)


def build_soldier(folder, name):
    shape, weapon = SOLDIERS[name]
    maker, bones = model(shape), Skeleton()
    levels, bases, bodies = [], [], []
    for level in range(3):
        base, body = maker.base(bones, level), Body(bones, maker.CHARTS, maker.SIZE, level)
        maker.build(body, base)
        kit = body.corners()
        uv = np.concatenate([np.clip(base.uv, 0, 0.9985) * (0.5, 1), kit[2] * (0.5, 1) + (0.5, 0)])
        levels.append(merge(np.concatenate([base.pos, kit[0]]), np.concatenate([base.nor, kit[1]]), uv, np.concatenate([base.share, kit[3]])))
        bases.append(base)
        bodies.append(body)
    shapes = write_mesh(folder / (name + ".mesh"), levels, name, bones)
    (folder / (name + ".asset")).write_bytes(soldier_asset(name, shapes, weapon).encode("utf-8"))
    if "NOPAINT" not in os.environ:
        whole = [bases[0], bodies[0]]
        left, right = Paint(bases[0], seed=5), Paint(bodies[0], seed=6)
        own, slopes = maker.paint_base(left, bases[0])
        maker.paint_kit(right)
        sheets = zip(left.finish(left.occlusion(whole), own=own, slopes=slopes), right.finish(right.occlusion(whole)))
        for end, kind, pair in zip(("diffuse", "normal", "properties", "masks"), ("DXT1", "DXT5", "DXT5", "DXT1"), sheets):
            dds.save(folder / ("%s_%s.dds" % (name, end)), np.concatenate(pair, 1), kind)


def build_rifles(folder, names):
    """Both rifles lie on one texture, so it is always painted whole."""
    wide, high = 512, 256
    colour, height, looks = np.zeros((high, wide, 3)) + 50, np.zeros((high, wide)), np.zeros((high, wide, 4)) + (0, 100, 40, 190)
    for name, shape in RIFLES.items():
        gun, muzzle = model(shape).build()
        gun.paint((colour, height, looks, (wide, high)))
        if name not in names:
            continue
        levels = [merge(*gun.triangles(level, (wide, high))) for level in (0, 1)]
        shapes = write_mesh(folder / (name + ".mesh"), levels, ARMS, None, {"loc_vfx": (0, muzzle[1], muzzle[0])}, (0.0, 4.0))
        (folder / (name + ".asset")).write_bytes(rifle_asset(name, shapes).encode("utf-8"))
    sx, sy = np.gradient(blurred(height, 1, 1), axis=1) * 0.5, np.gradient(blurred(height, 1, 1), axis=0) * 0.5
    length = np.sqrt(sx ** 2 + sy ** 2 + 1)
    normal = np.zeros((high, wide, 4))
    normal[..., 0] = normal[..., 1] = 127.5 - 127.5 * sx / length
    normal[..., 3] = 127.5 + 127.5 * sy / length
    dds.save(folder / (ARMS + "_diffuse.dds"), colour, "DXT1")
    dds.save(folder / (ARMS + "_normal.dds"), normal, "DXT5")
    dds.save(folder / (ARMS + "_properties.dds"), looks, "DXT5")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    folder = Path(args[0]) if args else OUT
    folder.mkdir(parents=True, exist_ok=True)
    wanted = args[1:] or [*SOLDIERS, *RIFLES]
    if any(n in RIFLES for n in wanted):
        build_rifles(folder, wanted)
    for name in SOLDIERS:
        if name in wanted:
            build_soldier(folder, name)


if __name__ == "__main__":
    main()
