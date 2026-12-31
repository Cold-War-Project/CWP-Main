"""Mesh tools for the glasses: smooth outlines, strips between two outlines, tubes along a path, discs, and shading normals.

A Part is a patch of points and triangles with a flat chart of its own (u, v in the same unit as the points), so that a
texel is a place on the real thing. Nothing here knows about heads or about the game's files.
"""
import numpy as np


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


# ---------------------------------------------------------------- outlines
def curve(control, n=720, closed=True):
    """Cubic B-spline of a control polygon. It never leaves the polygon and has no wiggles, as a bent rim has none.
    An open curve starts and ends in the polygon's own end points."""
    c = np.asarray(control, float)
    if closed:
        c = np.concatenate([c[-1:], c, c[:2]])
    else:
        c = np.concatenate([2 * c[:1] - c[1:2], c, 2 * c[-1:] - c[-2:-1]])
    m = len(c) - 3
    t = np.linspace(0, m, n, endpoint=not closed)
    i = np.minimum(t.astype(int), m - 1)
    f = (t - i)[:, None]
    w = [(1 - f) ** 3, 3 * f ** 3 - 6 * f ** 2 + 4, -3 * f ** 3 + 3 * f ** 2 + 3 * f + 1, f ** 3]
    return sum(w[k] * c[i + k] for k in range(4)) / 6


def length(p, closed=False):
    """Distance along a line of points; closed: with the way back to the start as the last entry."""
    q = np.concatenate([p, p[:1]]) if closed else p
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]


def at(p, s, closed=False):
    """Points at the distances s along a line."""
    a = length(p, closed)
    q = np.concatenate([p, p[:1]]) if closed else p
    s = np.mod(s, a[-1]) if closed else np.clip(s, 0, a[-1])
    return np.stack([np.interp(s, a, q[:, k]) for k in range(p.shape[1])], -1)


def bend(p, closed=False, wide=3):
    """Turning of a line for each unit of length."""
    if closed:
        a, b, c = np.roll(p, wide, 0), p, np.roll(p, -wide, 0)
    else:
        i = np.arange(len(p))
        a, b, c = p[np.maximum(i - wide, 0)], p, p[np.minimum(i + wide, len(p) - 1)]
    u, v = unit(b - a), unit(c - b)
    turn = np.arccos(np.clip((u * v).sum(1), -1, 1))
    return turn / np.maximum((np.linalg.norm(b - a, axis=1) + np.linalg.norm(c - b, axis=1)) / 2, 1e-9)


def spaced(p, n, closed=False, flat=80.0):
    """n points on a line, closer together where it bends, so that the corners of a wire show nowhere more than elsewhere."""
    q = at(p, np.linspace(0, length(p, closed)[-1], 1200, endpoint=not closed), closed)
    dense = np.sqrt(bend(q, closed, 14) + 1 / flat)
    from scipy.ndimage import gaussian_filter1d
    dense = gaussian_filter1d(dense, 12, mode="wrap" if closed else "nearest")
    c = np.r_[0, np.cumsum((dense + np.roll(dense, -1)) / 2)]
    c = c if closed else c[:-1]
    t = np.interp(np.linspace(0, c[-1], n, endpoint=not closed), c, np.arange(len(c)))
    q = np.concatenate([q, q[:1]]) if closed else q
    return np.stack([np.interp(t, np.arange(len(q)), q[:, k]) for k in range(q.shape[1])], -1)


def pair(inner, outer, n, even=0.35, flat=80.0):
    """n pairs of points that belong together on two open outlines: neither crossing nor fanning out, closer together where a line
    turns. Both lines run the same way and begin and end at places that belong together. even: how much of an even spacing is
    mixed in, so that no point gets several partners."""
    closed = False
    a, b = (at(p, np.linspace(0, length(p, closed)[-1], 361), closed) for p in (inner, outer))
    da, db = (length(p)[-1] / 360 for p in (a, b))
    d = ((a[:, None] - b[None]) ** 2).sum(-1)
    m = len(a)
    cost, step = np.full((m, m), np.inf), np.zeros((m, m), int)
    cost[0, 0] = 0
    for i in range(m):                                               # cheapest way through all pairs (dynamic time warping)
        for j in range(m):
            for k, (x, y, w) in enumerate(((1, 1, da + db), (1, 0, da), (0, 1, db))):
                if i >= x and j >= y and i + j and cost[i - x, j - y] + d[i, j] * w < cost[i, j]:
                    cost[i, j], step[i, j] = cost[i - x, j - y] + d[i, j] * w, k
    way, i, j = [], m - 1, m - 1
    while i or j:
        way.append((i, j))
        x, y = ((1, 1), (1, 0), (0, 1))[step[i, j]]
        i, j = i - x, j - y
    way = np.array([(0, 0)] + way[::-1], float)
    from scipy.ndimage import gaussian_filter1d
    k = np.linspace(0, len(way) - 1, 1441)
    ends = "nearest"
    s = np.stack([np.interp(k, np.arange(len(way)), way[:, c]) for c in (0, 1)], 1)
    line = np.linspace(0, m - 1, len(s))[:, None]
    s = line + gaussian_filter1d(s - line, 40, axis=0, mode="wrap" if closed else ends)
    if not closed:
        s = s - (1 - line / (m - 1)) * s[:1] - line / (m - 1) * (s[-1:] - (m - 1))
    s = np.maximum.accumulate(np.clip(s, 0, m - 1), 0) * (1 - even) + line * even
    A, B = (np.stack([np.interp(s[:, c], np.arange(m), q[:, e]) for e in range(q.shape[1])], -1) for c, q in ((0, a), (1, b)))
    dense = 0
    for q in (A, B):
        way = np.linalg.norm(np.diff(q, axis=0), axis=1)
        turn = bend(q, False, 12)[1:]
        dense = dense + way * np.sqrt(turn + 1 / flat)
    c = np.r_[0, np.cumsum(gaussian_filter1d(dense, 6, mode="wrap" if closed else ends))]
    t = np.interp(np.linspace(0, c[-1], n, endpoint=not closed), c, np.arange(len(c)))
    pick = lambda q: np.stack([np.interp(t, np.arange(len(q)), q[:, e]) for e in range(q.shape[1])], -1)
    return pick(A), pick(B)


# ---------------------------------------------------------------- parts
class Part:
    """points (n, 3), chart (n, 2), triangles; `kind` is the material, `chart` the name of the patch on the texture,
    `along` (n,) a number of the maker's own for each point (for a temple: how far back it is, 0 to 1); `draw` (n, 3) its place in the
    drawing, where a painter finds rivets and plaques: on a front x, y, depth; on a tube length, up, sideways."""

    def __init__(self, p, uv, tri, kind, chart, zone="front", along=None, crease=62.0, info=None, draw=None):
        self.p, self.uv, self.tri = np.asarray(p, float), np.asarray(uv, float), np.asarray(tri, int)
        self.kind, self.chart, self.zone, self.crease, self.info = kind, chart, zone, crease, info or {}
        self.along = np.zeros(len(self.p)) if along is None else np.asarray(along, float)
        self.draw = self.p if draw is None else np.asarray(draw, float)
        self.side, self.n = 1, None

    def like(self, p=None, tri=None):
        q = Part.__new__(Part)
        q.__dict__.update(self.__dict__)
        if p is not None:
            q.p = p
        if tri is not None:
            q.tri = tri
        return q

    def mirrored(self):
        q = self.like(self.p * [-1, 1, 1], self.tri[:, ::-1])
        q.side = -1
        return q


def quads(rows, cols, close_rows=False, flip=False):
    """Two triangles for each cell of a grid; close_rows: the last row meets the first."""
    g = np.arange(rows * cols).reshape(rows, cols)
    a, b = (g, np.roll(g, -1, 0)) if close_rows else (g[:-1], g[1:])
    q = np.stack([a[:, :-1], b[:, :-1], b[:, 1:], a[:, 1:]], -1).reshape(-1, 4)
    t = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return t[:, ::-1] if flip else t


def grid(P, kind, chart, u=None, v=None, **more):
    """A part from a grid of points (rows, columns, 3). Its chart is unrolled: u down the rows, v across the columns."""
    P = np.asarray(P, float)
    r, c = P.shape[:2]
    if u is None:
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]
    if v is None:
        v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))]
    uv = np.stack(np.meshgrid(u, v, indexing="ij"), -1)
    flip = more.pop("flip", False)
    along = more.pop("along", None)
    if along is not None:
        along = np.repeat(np.asarray(along, float), c)
    return Part(P.reshape(-1, 3), uv.reshape(-1, 2), quads(r, c, flip=flip), kind, chart, along=along, **more)


def fan(ring, kind, chart, towards, **more):
    """A flat cap over a ring of points, looking the way `towards`."""
    ring = np.asarray(ring, float)
    c = ring.mean(0)
    x = unit(ring[0] - c)
    n = unit(np.cross(ring[0] - c, ring[len(ring) // 4] - c))
    uv = np.stack([(ring - c) @ x, (ring - c) @ np.cross(n, x)], -1)
    k = np.arange(1, len(ring) - 1)
    t = np.stack([0 * k, k, k + 1], 1)
    return facing(Part(ring, uv - uv.min(0), t, kind, chart, **more), towards)


def tube(path, shape, up, kind, chart, closed=False, caps=(True, True), taper=None, **more):
    """A bar along a path. shape: outline of its section as (sideways, upwards) points, or a function of 0..1 along the path;
    up: the direction (or one for each point of the path) that `upwards` leans to. The last point of a section is its first
    again, that is the seam."""
    path = np.asarray(path, float)
    n = len(path)
    d = (np.roll(path, -1, 0) - np.roll(path, 1, 0)) if closed else np.gradient(path, axis=0)
    d = unit(d)
    up = np.broadcast_to(np.asarray(up, float), path.shape)
    up = unit(up - d * (up * d).sum(1, keepdims=True))
    side = np.cross(up, d)
    s = length(path, closed)
    k = np.arange(n)
    S = np.stack([np.asarray(shape(s[i] / s[-1]) if callable(shape) else shape, float) for i in k])
    S = np.concatenate([S, S[:, :1]], 1)
    P = path[:, None] + side[:, None] * S[..., :1] + up[:, None] * S[..., 1:]
    along = more.pop("along", None)
    if closed:
        P = np.concatenate([P, P[:1]])
        along = None if along is None else np.r_[along, along[:1]]
    x, y = S[n // 2, :, 0], S[n // 2, :, 1]
    round_ = (x[:-1] * y[1:] - x[1:] * y[:-1]).sum() > 0             # which way its section runs decides which side is out
    draw = np.stack([np.broadcast_to(s[: len(P), None], P.shape[:2]), np.r_[S[..., 1], S[:1, :, 1]][: len(P)], np.r_[S[..., 0], S[:1, :, 0]][: len(P)]], -1)
    out = [grid(P, kind, chart, u=s if closed else None, along=along, flip=round_, draw=draw.reshape(-1, 3), **more)]
    if not closed:
        for end, on in ((0, caps[0]), (n - 1, caps[1])):
            if on:
                a = None if along is None else np.full(P.shape[1] - 1, along[end])
                out.append(fan(P[end, :-1], kind, chart + "_cap%d" % (end > 0), d[end] * (1 if end else -1), along=a, draw=draw[end, :-1], **more))
    return out


def ellipse(w, h, n=6, turn=0.0):
    """Section of a wire w wide and h high."""
    a = turn + np.arange(n) * 2 * np.pi / n
    return np.stack([np.cos(a) * w / 2, np.sin(a) * h / 2], 1)


def slab(w, h, soft=0.8):
    """Section of a milled bar: eight corners, w wide, h high, edges broken by `soft`."""
    x, y, c = w / 2, h / 2, min(soft, 0.45 * w, 0.45 * h)
    return np.array([(x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c)])


def disc(ring, surface, kind, chart, rings=(1.0, 0.55), **more):
    """A lens: rings of points inside an outline, laid on surface(xy) -> xyz. Its chart is the front view."""
    ring = np.asarray(ring, float)
    c = ring.mean(0)
    xy, tri, start, n = [], [], [], len(ring)
    for f in rings:
        start.append(sum(map(len, xy)))
        xy.append(c + (ring - c) * f)
    k = np.arange(n)
    for a, b in zip(start[:-1], start[1:]):
        tri += [np.stack([a + k, a + (k + 1) % n, b + (k + 1) % n], 1), np.stack([a + k, b + (k + 1) % n, b + k], 1)]
    xy.append(c[None])
    tri.append(np.stack([start[-1] + k, start[-1] + (k + 1) % n, np.full(n, len(rings) * n)], 1))
    xy = np.concatenate(xy)
    return Part(surface(xy), xy - ring.min(0), np.concatenate(tri), kind, chart, **more)


# ---------------------------------------------------------------- shading normals
def facing(part, towards):
    """Turns an open part so that its triangles look the way `towards`."""
    a, b, c = (part.p[part.tri[:, i]] for i in range(3))
    if np.cross(b - a, c - a).sum(0) @ np.asarray(towards, float) < 0:
        part.tri = part.tri[:, ::-1]
    return part


def outward(part):
    """Turns a closed part inside out if its triangles face inwards."""
    a, b, c = (part.p[part.tri[:, i]] - part.p.mean(0) for i in range(3))
    if (np.cross(a, b) * c).sum() < 0:
        part.tri = part.tri[:, ::-1]
    return part


def shade(parts):
    """Smooth normals, weighted by the size of the faces: broad faces stay flat and the narrow bevels take the bend, as on
    polished plastic. Faces that meet at more than the part's `crease` keep an edge; points there are doubled.
    Works on several parts at once, so that halves which touch have no seam. Returns new parts."""
    P = np.concatenate([q.p for q in parts])
    first = np.r_[0, np.cumsum([len(q.p) for q in parts])]
    T = np.concatenate([q.tri + o for q, o in zip(parts, first)])
    crease = np.concatenate([np.full(len(q.tri), q.crease) for q in parts])
    e = np.stack([P[T[:, (i + 1) % 3]] - P[T[:, i]] for i in range(3)], 1)
    N = np.cross(e[:, 0], e[:, 1])
    good = np.linalg.norm(N, axis=1) > 1e-9
    F = unit(N)
    corner = np.stack([np.arccos(np.clip((unit(e[:, i]) * unit(-e[:, (i + 2) % 3])).sum(1), -1, 1)) for i in range(3)], 1)
    W = N[:, None] * corner[..., None] * good[:, None, None]
    spot = np.unique(np.round(P, 4), axis=0, return_inverse=True)[1].ravel()
    around = [[] for _ in range(spot.max() + 1)]
    for t in np.nonzero(good)[0]:
        for i in range(3):
            around[spot[T[t, i]]].append((t, i))
    out, o = [], 0
    for q, a in zip(parts, first):
        p, n, uv, al, dr, tri, seen = [], [], [], [], [], [], {}
        for t in range(o, o + len(q.tri)):
            if not good[t]:
                continue
            row = []
            for i in range(3):
                near = around[spot[T[t, i]]]
                v = sum(W[s, j] for s, j in near if (F[s] * F[t]).sum() > np.cos(np.radians(min(crease[t], crease[s]))))
                v = unit(v)
                k = T[t, i] - a
                key = (spot[T[t, i]], *np.round(q.uv[k], 4), *np.round(v, 2))
                if key not in seen:
                    seen[key] = len(p)
                    p.append(q.p[k]), n.append(v), uv.append(q.uv[k]), al.append(q.along[k]), dr.append(q.draw[k])
                row.append(seen[key])
            tri.append(row)
        o += len(q.tri)
        r = q.like(np.array(p), np.array(tri))
        r.n, r.uv, r.along, r.draw = np.array(n), np.array(uv), np.array(al), np.array(dr)
        out.append(r)
    return out
