"""The ushanka as the game gets it: which points its mesh keeps, the cards of loose hair at its outline, and how fur is painted.

Vanilla's fur-lined hat (male_headgear_central_asian_01_low) is the model: a painted body, and over it cards of strands whose alpha becomes
coverage. Its hair is long and lies in locks; this fur is shorn, so the cards here stand up from the skin, in rows that face the front, and
only their thin tips show, where the outline runs. They are lit like the fur they grow from.
"""
from copy import copy

import numba as nb
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

import lowpoly as L
import paint
from blocked import soft, unit
from ushanka import fur_top
from felt import named
from paint import FELT, RIBBON
import dds

RIM, STRIP, TOP = 12 / 1024, 48 / 1024, 72 / 1024                    # an empty rim, the row of strands, and where the hat's own places begin; an empty rim below them too
HAIR = 0.62                                                          # height of the strands in cm
LEVELS = (1.12, 1.03, 1.03, 0.94, 0.94, 0.84, 0.72, 0.58)            # tufts side by side in the strip, each as light as some part of the fur
TUFTS = len(LEVELS)


# ---------------------------------------------------------------- mesh
def disc(piece, rows, step):
    """A polar grid whose first row is one point: that point, then rings."""
    C = piece.P.shape[1] - 1
    cols = np.arange(0, C, step)
    n = len(cols)
    rc = np.array([(0, 0)] + [(r, c) for r in rows[1:] for c in cols])
    tri = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(rows) - 2):
        a, b = 1 + k * n, 1 + (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            tri += [(a + i, b + i, b + j), (a + i, b + j, a + j)] if (i + k) % 2 else [(a + i, b + i, a + j), (b + i, b + j, a + j)]
    flat = piece.flat[rc[:, 0], rc[:, 1]]
    part = L.Part(piece, rc, np.array(tri), flat, flat)
    part.disc = True
    return part


def covered(P, n, over, gap=0.15):
    """Points that lie under one of the pieces `over`."""
    out = np.zeros(len(P), bool)
    for q in over:
        V = q.P[::2, ::3].reshape(-1, 3)
        d, i = cKDTree(V).query(P, 12)
        out |= (((V[i] - P[:, None]) * n[:, None]).sum(-1).max(1) > gap) & (d[:, 0] < 2.2)
    return out


def split(piece, rows, cols):
    """Triangles of a grid like lowpoly.cells, each square cut along the diagonal that lies nearer to the fine piece: at the front edge of an
    ear flap, where it turns to the top, the other one leaves a triangle that looks into the hat, and in the game a hole."""
    P = piece.P[rows][:, cols]
    r, c = (rows[:-1] + rows[1:]) // 2, (cols[:-1] + cols[1:]) // 2
    M, N = piece.P[r][:, c], piece.n[r][:, c]
    one, two = (np.abs(((x + y) / 2 - M) * N).sum(-1) for x, y in ((P[:-1, :-1], P[1:, 1:]), (P[1:, :-1], P[:-1, 1:])))
    g = np.arange(len(rows) * len(cols)).reshape(len(rows), len(cols))
    a, b, c, d = (q[..., None] for q in (g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]))
    k = (one < two)[..., None]
    return np.concatenate([np.where(k, np.concatenate(t, -1), np.concatenate(s, -1)).reshape(-1, 3) for t, s in (((a, b, c), (a, b, d)), ((a, c, d), (b, c, d)))])


def low(pieces):
    q = {p.name: p for p in pieces}
    f, e = q["front"], q["flaps"]
    R = len(f.P) - 9
    parts = [disc(f, np.array([0, int(R * 0.22), int(R * 0.45), int(R * 0.63), int(R * 0.78), int(R * 0.90), R, len(f.P) - 1]), 10)]
    rows = np.r_[L.pick(e.P[: len(e.P) - 2], 9, 2.2), len(e.P) - 1]
    cols = np.arange(0, e.P.shape[1], 10)
    r, c = np.meshgrid(rows, cols, indexing="ij")
    rc = np.stack([r, c], -1).reshape(-1, 2)
    flat = e.flat[rc[:, 0], rc[:, 1]]
    parts.append(L.Part(e, rc, split(e, rows, cols), flat, flat))
    t = q["top"]
    t.base = (1.0, 1.0)
    top = L.ring(t, np.array([0, 10, 22, 34, 45, 54, 60]), 12, size=0.75)
    # the crown between the flaps as seen from above; what they hide goes
    top.flat = top.grain = top.p[:, [0, 2]] * 1.15
    top = L.welded(top)
    side = np.degrees(np.abs(np.arctan2(top.p[:, 0], -top.p[:, 2])))
    hidden = covered(top.p, top.n, (e,), 0.80) & (side > 62) & (side < 150) | (top.p[:, 1] < 6.5) & (side > 62)
    keep = ~hidden[top.tri].all(1)
    ix, inv = np.unique(top.tri[keep], return_inverse=True)
    top.p, top.n, top.flat, top.grain, top.rc, top.tri = top.p[ix], top.n[ix], top.flat[ix], top.grain[ix], top.rc[ix], inv.reshape(-1, 3)
    parts.append(top)
    for i, name in enumerate(("lining", "lining2")):
        parts.append(named(L.strip(q["lining"], np.array([0, 5, 9, 14, 20, 32]), np.arange(144 * i, 144 * (i + 1) + 1, 8), size=0.5), name))
    for name in ("end1", "end2"):
        a = L.strip(q[name], np.array([0, 3, 6]), np.array([0, 3, 6, 9, 12]), size=0.8)
        k, a.front = len(a.p), len(a.tri)                            # seen from both sides
        a.p, a.n, a.flat, a.grain, a.rc = np.r_[a.p, a.p], np.r_[a.n, -a.n], np.r_[a.flat, a.flat], np.r_[a.grain, a.grain], np.r_[a.rc, a.rc]
        a.tri = np.r_[a.tri, a.tri[:, ::-1] + k]
        parts.append(a)
    parts.append(L.strip(q["tie"], np.array([0, 2, 6, 10, 12]), np.array([0, 2, 6, 10, 12]), size=0.8))
    return parts


INSIDE = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8      # places all over a triangle


def settled(m, clear=0.04):
    """Lets the tape down onto the mesh. It is painted where it lies on the full shape, but the mesh cuts the round edges of the flaps off, and
    there it would hang 6 mm over the fur. Where an edge of the mesh would come through it, it goes up again."""
    T = m.p[m.tri[np.isin(m.of, [i for i, q in enumerate(m.parts) if q.name in ("flaps", "top")])]]
    top = fur_top(T[(T[..., 1] > 9).all(1)])
    for q, a in zip(m.parts, m.first):
        if q.kind != "tape":
            continue
        k, tri = a + np.arange(len(q.p)), a + q.tri
        m.p[k, 1] = top(m.p[k, 0], m.p[k, 2]) + q.piece.over[q.rc[:, 0], q.rc[:, 1]]
        if not hasattr(q, "front"):                                  # the knot keeps its shape
            continue
        for _ in range(12):
            P = INSIDE @ m.p[tri]
            low = np.maximum(top(P[..., 0], P[..., 2]) + clear - P[..., 1], 0)
            up = np.zeros(len(m.p))
            np.maximum.at(up, tri, (low[..., None] * INSIDE).max(1))
            half = len(k) // 2                                       # both sides stay together
            m.p[k, 1] += np.tile(np.maximum(up[k[:half]], up[k[half:]]), 2)
        n = np.zeros_like(m.p)
        P = m.p[tri]
        for i in range(3):
            np.add.at(n, tri[:, i], np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
        m.n[k] = unit(n[k])


# ---------------------------------------------------------------- cards of strands
def cards(pieces, grain, tone, seed=40, apart=1.62, wide=1.65):    # this seed leaves the outlines least bare
    """Small upright cards all over the places where the outline can run while he turns his head up to 40 degrees: points, normals, uv,
    grain and triangles. They stand at random, for in rows they show as stripes. grain(P): the flat place of the fur they grow from;
    tone(P): how light it is (1 = as it is dyed), for a tuft lighter than its surroundings shows as a line. None grow in the dark creases."""
    rng = np.random.default_rng(seed)
    q = {p.name: p for p in pieces}
    R = len(q["front"].P) - 9
    P, N = (np.concatenate([getattr(q["front"], k)[4 : R + 4, :-1].reshape(-1, 3), getattr(q["flaps"], k)[2:-3].reshape(-1, 3), getattr(q["top"], k)[20:56, :-1].reshape(-1, 3)]) for k in ("P", "n"))
    of = np.repeat([0, 1, 2], [(R) * (q["front"].P.shape[1] - 1), q["flaps"].P[2:-3].shape[0] * q["flaps"].P.shape[1], 36 * (q["top"].P.shape[1] - 1)])
    out = ~np.where(of == 0, False, covered(P, N, [q["front"]], 0.25)) & ~np.where(of == 2, covered(P, N, [q["flaps"]], 0.25), False)
    views = np.array([[np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)] for a in np.radians((-42, -21, 0, 21, 42)) for b in np.radians((-6, 10))])
    out &= (np.abs(N @ views.T).min(1) < 0.20) & ~((of == 0) & (N[:, 2] > 0.20))      # none behind the front flap, where it is dark,
    out &= ~((N[:, 1] < -0.25) & (P[:, 2] > -4.0))                   # nor under the edge behind, where they would hang in the air for him who looks from the front
    out &= of != 2                                                   # nor on the crown between the flaps: no outline runs there, and from above they look like combs
    out &= cKDTree(np.concatenate([q[k].P.reshape(-1, 3) for k in ("end1", "end2", "tie")])).query(P)[0] > 0.9      # they would stand on the tape
    ix = rng.permutation(len(P))                                     # the order first: then a small change of the shape changes few cards
    ix = ix[out[ix]]
    light = tone(P[ix])
    ix, light = ix[light > 0.50], light[light > 0.50]
    # as many as fit with this distance between them
    tree, alive, chosen = cKDTree(P[ix]), np.ones(len(ix), bool), []
    for i in range(len(ix)):
        if alive[i]:
            chosen.append((ix[i], light[i]))
            alive[tree.query_ball_point(P[ix[i]], apart)] = False
    full = cKDTree(P)
    pts, nrm, uv, tri, o = [], [], [], [], 0
    down = lambda n: unit(np.array([0, -1.0, 0]) + n[1] * n)
    levels = np.array(LEVELS)
    for i, bright in chosen:
        n = N[i]
        face = np.array([0, 0, -1.0]) - n * -n[2]                    # it looks to the front as far as it can while it stands upright
        if np.linalg.norm(face) < 0.25:
            continue
        a = 0.45 * rng.normal()
        face = unit(face)
        face = face * np.cos(a) + np.cross(n, face) * np.sin(a)
        along = np.cross(n, face)
        ends = P[i] + along * wide * np.array([[-1.0], [1.0]]) * (0.85 + 0.3 * rng.random())
        d, j = full.query(ends)
        if d.max() > 0.5:                                            # it would hang over an edge
            ends = P[i] + (ends - P[i]) * 0.5
            d, j = full.query(ends)
        tall = HAIR * (0.80 + 0.35 * rng.random())
        flat = max(0.0, -n[2])                                       # where they face him who looks at them they lie down along the fur
        lean = (0.30 + 1.6 * flat) * down(n) * (abs(n[1]) < 0.9) + 0.18 * rng.normal(size=3)
        A, m = P[j] - 0.10 * N[j], N[j]
        B = P[j] + (unit(N[j] + lean)) * tall
        u0 = np.argmin(np.abs(levels - bright) + 0.05 * rng.random(TUFTS)) / TUFTS
        u0, u1 = (u0, u0 + 1 / TUFTS)[:: 1 if rng.random() < 0.5 else -1]
        pts.append(np.r_[A, B]), nrm.append(np.r_[m, m])
        uv.append([(u0, RIM + STRIP * 0.94), (u1, RIM + STRIP * 0.94), (u0, RIM + STRIP * 0.04), (u1, RIM + STRIP * 0.04)])
        T = np.array([(0, 1, 2), (1, 3, 2)])
        V = np.r_[A, B]
        k = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        T = np.where(((k @ face) < 0)[:, None], T[:, ::-1], T)
        tri.append(T + o)
        o += 4
    p = np.concatenate(pts)
    return p, np.concatenate(nrm), np.concatenate(uv), grain(p), np.concatenate(tri)


def rooted(p, n, m):
    """The cards too are placed on the full shape: every root goes along its normal onto the mesh, and its tip with it. Otherwise tufts hang in
    the air at the round edges beside the groove. A card right across the groove keeps the half that stands on something.
    p, n: root, root, tip, tip of each card; both are changed."""
    T = m.p[m.tri[: len(m.of)][np.isin(m.of, [i for i, q in enumerate(m.parts) if q.name in ("front", "flaps", "top")])]]
    a, e, f = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    near = cKDTree((INSIDE @ T).reshape(-1, 3))

    def over(P, N, most=0.9):
        """How far a point lies over the mesh, along its normal; nan where there is no mesh under it or it lies deep in the fur."""
        o, h = P + 0.4 * N, np.cross(-N, f)
        with np.errstate(divide="ignore", invalid="ignore"):
            det = (e * h).sum(1)
            k = np.cross(o - a, e)
            u, v, t = ((o - a) * h).sum(1) / det, (k @ -N) / det, (f * k).sum(1) / det
        t = t[(u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 0.4 + most)]
        return t.min() - 0.4 if len(t) else np.nan

    def put(j):
        x = over(p[j], n[j])
        if x == x:
            p[[j, j + 2]] -= n[j] * (x + 0.10)                       # 1 mm into the fur, as cards() sets them

    for i in range(0, len(p), 4):
        put(i), put(i + 1)
        N = unit(n[i] + n[i + 1])
        hang = [min(np.nan_to_num(over(q, N)), near.query(q)[0]) for q in (p[i] * (1 - x) + p[i + 1] * x for x in (0.25, 0.75))]
        if max(hang) > 0.3:
            j = i + int(np.argmax(hang))                             # this end comes to the middle
            p[[j, j + 2]] = (p[[i, i + 2]] + p[[i + 1, i + 3]]) / 2
            n[[j, j + 2]] = N
            put(j)


def strands(S, height, seed=7, over=4):
    """The strip of TUFTS tufts side by side: alpha and lightness, `height` x S texels. Each is highest in its middle, so that no card
    shows where it ends; hairs stand apart down to the skin, or cards seen from the front would look like combs."""
    rng = np.random.default_rng(seed)
    W, H = S * over, height * over
    a, s = np.zeros((H, W)), np.zeros((H, W))
    up = 1 - ((np.arange(H) + 0.5) / H / 0.94)                       # 0 at the root, 1 at the longest tips
    each = W // TUFTS
    for tuft in range(TUFTS):
        for _ in range(230):
            x0 = 0.07 + 0.86 * rng.random()
            tall = (1 - 0.70 * abs(2 * x0 - 1) ** 4) * (0.34 + 0.66 * rng.beta(2.0, 1.7))
            x = (x0 + ((x0 - 0.5) * 0.10 + 0.035 * rng.normal()) * np.clip(up, 0, 1) ** 1.5) * each
            w = (0.0085 + 0.0095 * rng.random()) * each * np.sqrt(np.clip(1 - up / tall, 0, 1)) + 0.35
            light = LEVELS[tuft] * (0.93 + 0.10 * up + 0.07 * rng.normal())
            for i in np.nonzero((up < tall) & (up > -0.02))[0]:
                c = np.arange(int(x[i] - w[i]) - 1, int(x[i] + w[i]) + 2)
                v = np.clip(w[i] + 0.5 - np.abs(c + 0.5 - x[i]), 0, 1)
                ok = (c >= 0) & (c < each) & (v > a[i, np.clip(c, 0, each - 1) + tuft * each])
                a[i, c[ok] + tuft * each], s[i, c[ok] + tuft * each] = v[ok], light[i]
    n = (a > 0).reshape(height, over, S, over).sum((1, 3))
    a, w = a.reshape(height, over, S, over).mean((1, 3)), (s * (a > 0)).reshape(height, over, S, over).sum((1, 3)) / np.maximum(n, 1)
    near = distance_transform_edt(n == 0, return_indices=True)[1]
    up = 1 - (np.arange(height) + 0.5) / height / 0.94
    return a * soft(-0.02, 0.32, up)[:, None], w[tuple(near)]       # they come out of the fur, not out of a line on it


# ---------------------------------------------------------------- fur
@nb.njit(parallel=True, cache=True, fastmath=True)
def _drawn(noise, dx, dy, on, steps):
    """Noise averaged along the lines of a field of directions: hairs that lie that way."""
    S = noise.shape[0]
    out = np.zeros((S, S), np.float32)
    for y in nb.prange(S):
        for x in range(S):
            if not on[y, x]:
                continue
            s, w = noise[y, x], 1.0
            for way in (-1.0, 1.0):
                px, py = float(x), float(y)
                for i in range(1, steps + 1):
                    ix, iy = min(max(int(px + 0.5), 0), S - 1), min(max(int(py + 0.5), 0), S - 1)
                    px += way * dx[iy, ix]
                    py += way * dy[iy, ix]
                    jx, jy = int(np.floor(px)), int(np.floor(py))
                    if jx < 0 or jy < 0 or jx >= S - 1 or jy >= S - 1:
                        break
                    fx, fy = px - jx, py - jy
                    v = (noise[jy, jx] * (1 - fx) + noise[jy, jx + 1] * fx) * (1 - fy) + (noise[jy + 1, jx] * (1 - fx) + noise[jy + 1, jx + 1] * fx) * fy
                    k = 1 - i / (steps + 1)
                    s += v * k
                    w += k
            out[y, x] = s / w
    return out


def lie(tx, noise):
    """Which way the hair lies: down and away from the knot on the top, turned a little here and there."""
    P, N = tx.P, tx.N
    d = np.stack([P[:, 0], 0 * P[:, 0] - 6.0, P[:, 2] + 2.0], -1)
    d = unit(d - (d * N).sum(1, keepdims=True) * N)
    a = 0.60 * noise(P, 4.0) + 0.25 * noise(P, 1.8)
    return d * np.cos(a)[:, None] + np.cross(N, d) * np.sin(a)[:, None], a


def paint_hat(all_pieces, parts, uvs, stem, head=None, S=1024, seed=6):
    """The hat's own textures; the strip of strands is put in above them."""
    m = paint.Mesh(parts, uvs)
    one = copy(m)                                                    # both sides of the tape share their texels: they are painted as its upper side
    up = np.concatenate([np.arange(len(q.tri)) < getattr(q, "front", len(q.tri)) for q in parts])
    one.tri, one.of = m.tri[up], m.of[up]
    tx = paint.Texels(one, S)
    n, name = len(tx.x), np.array([q.name.rstrip("2") for q in parts])[tx.part]
    ao = paint.shadow(tx, paint.sheet_scene(all_pieces, head), far=7.0)
    noise = paint.Noise(seed)
    P = tx.P
    fur = np.isin(name, ("front", "flaps", "top"))
    way, turned = lie(tx, noise)
    step = np.stack([(tx.J[:, 0] * way).sum(1), (tx.J[:, 1] * way).sum(1)], -1)
    step /= np.maximum(np.linalg.norm(step, axis=1, keepdims=True), 1e-9)
    dx, dy = (tx.spread(step[:, i]) for i in (0, 1))
    rng = np.random.default_rng(seed)
    grid = lambda s, k: _drawn((lambda a: a / a.std())(gaussian_filter(rng.standard_normal((S, S)), s)).astype(np.float32), dx, dy, tx.on, k)[tx.y, tx.x]
    even = lambda a: (a - a[fur].mean()) / a[fur].std()
    hair, lock, tuft = even(grid(0.55, 5)), even(grid(1.3, 8)), even(grid(3.6, 9))
    cloud = 0.75 * noise(P, 4.4) + 0.45 * noise(P, 2.4)
    relief = np.where(fur, 0.0045 * hair + 0.0080 * lock + 0.010 * tuft + 0.03 * noise(P, 2.6), 0)
    tone = np.where(fur, 0.040 * hair + 0.045 * lock + 0.035 * tuft + 0.19 * cloud, 0)
    dark = np.where(fur, np.clip(ao, 0.03, 1) ** 0.62, np.clip(ao, 0.05, 1) ** 0.45)
    x, y = tx.grain.T
    lined = name == "lining"
    quilt = np.minimum(np.abs(((x + y) / 2.4) % 1 - 0.5), np.abs(((x - y) / 2.4) % 1 - 0.5)) * 2.4
    relief[lined] += (0.10 * np.clip(quilt / 0.5, 0, 1) ** 0.5)[lined]
    band = np.isin(name, ("end1", "end", "tie"))
    light = np.where(fur, FELT, RIBBON)
    shade = np.clip(light * dark * (1 + tone), 0, 1)
    return m, tx, ao, dict(shade=shade, relief=relief, fur=fur.astype(float), tape=band.astype(float), lining=lined.astype(float), dark=dark)


def places(uvs):
    """The hat's own flat places moved below the strands."""
    return [q * (1 - TOP - RIM) + [0, TOP] for q in uvs]


def save(tx, stem, look, S):
    """Like paint.save, with alpha, and the strands in their strip. Every texel has a pattern (fur, tape or lining): where one had none, the
    bare light grey would creep into the strands in the small sizes of the mask."""
    r, h, top = (int(round(k * S)) for k in (RIM, STRIP, TOP))
    a, s = strands(S, h)
    n = len(tx.x)
    t = tx.tangent(tx.bend(look["relief"]))
    t[:, 2] = np.maximum(t[:, 2], 0.05)
    t = unit(t)
    grey, alpha = tx.spread(look["shade"]), np.ones((S, S))
    alpha[:top], alpha[-r:] = 0, 0
    grey[:top], grey[-r:] = 0.75 * FELT, 0.75 * FELT
    grey[r : r + h], alpha[r : r + h] = FELT * s, a
    dds.save("%s_diffuse.dds" % stem, np.dstack([grey, grey, grey, alpha]).clip(0, 1) * 255, "DXT5")
    x, y = (tx.spread(t[:, i] * 0.5 + 0.5) for i in (0, 1))
    for q in (x, y):
        q[:top], q[-r:] = 0.5, 0.5
    dds.save("%s_normal.dds" % stem, np.stack([x, x, np.ones_like(x), 1 - y], -1) * 255, "DXT5")
    q = tx.spread(np.c_[np.ones(n), np.tile([0.0, 0.0, 0.90], (n, 1))])
    dds.save("%s_properties.dds" % stem, paint.smaller(q, 4) * 255, "DXT5")
    m = tx.spread(np.c_[look["fur"], look["tape"], look["lining"]])
    m[:top], m[-r:] = (1, 0, 0), (1, 0, 0)
    dds.save("%s_masks.dds" % stem, paint.smaller(np.dstack([m, np.zeros((S, S))]), 4) * 255, "DXT5")
