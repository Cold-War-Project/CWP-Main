"""From the fine grids of a hat to the mesh the game loads: far fewer points, all of them points of the fine surface, and a flat place
for each in the textures.

Crown, brim and bound edge lie in the texture as a disc and as rings, whole, so felt and straw have no seam anywhere. `grain` is a second
flat place in centimetres, along which the game lays its pattern of felt, straw or ribbed ribbon.
"""
import numpy as np
from scipy.spatial import Delaunay

from blocked import TURN, unit
import hatview                                                       # noqa: F401  (makes the common tools importable)
import layout
import thin


class Part:
    def __init__(self, piece, rc, tri, flat, grain, size=1.0):
        self.piece, self.name, self.kind = piece, piece.name, piece.kind
        self.rc, self.tri, self.flat, self.grain, self.size = np.asarray(rc), np.asarray(tri), np.asarray(flat, float), np.asarray(grain, float), size
        r, c = self.rc.T
        self.p, self.n = piece.P[r, c], piece.n[r, c]
        k = np.cross(self.p[self.tri[:, 1]] - self.p[self.tri[:, 0]], self.p[self.tri[:, 2]] - self.p[self.tri[:, 0]])
        full = np.linalg.norm(k, axis=1) > 1e-7
        self.tri, k = self.tri[full], k[full]
        back = (k * self.n[self.tri].sum(1)).sum(1) < 0              # every triangle faces the way its normals point
        self.tri[back] = self.tri[back][:, ::-1]


def cells(rows, cols):
    """Triangles of a grid of rows x cols points."""
    g = np.arange(rows * cols).reshape(rows, cols)
    a, b, c, d = g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]
    even = (np.add.outer(np.arange(rows - 1), np.arange(cols - 1)) % 2 == 0)[..., None]
    t1 = np.where(even, np.stack([a, b, c], -1), np.stack([a, b, d], -1))
    t2 = np.where(even, np.stack([a, c, d], -1), np.stack([b, c, d], -1))
    return np.concatenate([t1.reshape(-1, 3), t2.reshape(-1, 3)])


def pick(P, n, bend=3.0, axis=0):
    """n rows (or columns) of a grid that keep its section best: close together where it bends."""
    P = np.asarray(P) if axis == 0 else np.asarray(P).swapaxes(0, 1)
    d = np.diff(P, axis=0)
    L = np.linalg.norm(d, axis=-1)
    u = d / np.maximum(L[..., None], 1e-9)
    turn = np.arccos(np.clip((u[1:] * u[:-1]).sum(-1), -1, 1))
    k = np.r_[0, np.cumsum((L + bend * (np.r_[turn, turn[-1:]] + np.r_[turn[:1], turn]) / 2 * np.sqrt(np.maximum(L, 1e-4))).mean(1))]
    at = np.unique(np.abs(k[None] - np.linspace(0, k[-1], n)[:, None]).argmin(1))
    return at


def lengths(P):
    """Way along each column from the first row."""
    return np.r_[np.zeros((1, P.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]


def ring(piece, rows, step, start=None, inwards=False, size=1.0, seam=0, twist=False):
    """A band round the hat laid out as a flat ring. start: distance of its first row from the foot of the crown. The grain runs along
    the ring if `twist` (a ribbon on the edge), else straight across the sheet it was cut from."""
    P = piece.P
    C = P.shape[1] - 1
    cols = np.r_[(np.arange(0, C, step) + seam) % C, seam % C]
    cols[-1] = cols[0] if seam else C
    t = np.linspace(0, TURN, C + 1)
    s = lengths(P) * (-1 if inwards else 1) + (start or 0.0)
    a, b = piece.base
    foot, out = np.stack([a * np.sin(t), -b * np.cos(t)], -1), unit(np.stack([np.sin(t) / a, -np.cos(t) / b], -1))
    flat = foot + out * s[..., None]
    r, c = np.meshgrid(rows, np.arange(len(cols)), indexing="ij")
    rc = np.stack([r, cols[c]], -1).reshape(-1, 2)
    if twist:
        edge = np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=-1)
        way = np.r_[0, np.cumsum(edge)]
        x = (way[cols] - way[cols[0]]) % way[-1]
        x[-1] = way[-1]
        grain = np.stack([np.broadcast_to(x, r.shape), lengths(P)[r, cols[c]]], -1).reshape(-1, 2)
    else:
        grain = flat[rc[:, 0], rc[:, 1]]
    part = Part(piece, rc, cells(len(rows), len(cols)), flat[rc[:, 0], rc[:, 1]], grain, size)
    return part if twist else welded(part)


def welded(part):
    """The last column of a closed ring is its first one: joins them where nothing tells them apart."""
    key = np.round(np.c_[part.p, part.flat, part.grain], 5)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    order = np.sort(first)
    num = np.searchsorted(order, first)[np.ravel(inv)]
    part.p, part.n, part.flat, part.grain, part.rc = (a[order] for a in (part.p, part.n, part.flat, part.grain, part.rc))
    part.tri = num[part.tri]
    part.tri = part.tri[(part.tri[:, 0] != part.tri[:, 1]) & (part.tri[:, 1] != part.tri[:, 2]) & (part.tri[:, 0] != part.tri[:, 2])]
    return part


def strip(piece, rows, cols, size=1.0, turn=False):
    """A piece laid out straight: its columns along x."""
    P = piece.P
    r, c = np.meshgrid(rows, cols, indexing="ij")
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0))]
    mid = np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=-1)
    along = np.r_[0, np.cumsum(np.maximum(mid, along[1:] - along[:-1]))]
    flat = np.stack([np.broadcast_to(along, P.shape[:2]), lengths(P)], -1)
    rc = np.stack([r, c], -1).reshape(-1, 2)
    f = flat[rc[:, 0], rc[:, 1]]
    return Part(piece, rc, cells(len(rows), len(cols)), f, f, size)


def thinned(piece, start, step, target, gap=0.24, join=None, counts=None):
    """The crown from the row `start` up, thinned to `target` triangles where it bends least: row and column of its corners, its triangles,
    and the corners' places on a disc. join: a row that stays a closed line of edges, where a seam shall run. counts: how much the shape
    matters at each point of the grid."""
    P = piece.P[start:]
    R, C = P.shape[0] - 1, P.shape[1] - 1                            # the last row is a single point
    # to begin with an even spread of points: towards the middle of the top, where all columns meet, fewer and fewer of them
    wide = np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(1)
    join = -9 if join is None else join - start
    rc = [(0, c) for c in range(0, C, step)]                        # the rim: an even row of corners that stay
    for r in range(1, R):
        k = 1
        while wide[r] * k < gap and C % (2 * k) == 0 and k < C // 9:
            k *= 2
        if r == join:
            rc += [(r, c) for c in range(0, C, 4)]
        elif wide[r] * k > 0.55 * gap and abs(r - join) > 3:         # nothing close to a seam, or its corners would not be neighbours
            rc += [(r, c) for c in range((k // 2) * (r % 2), C, k)]
    rc = np.array(rc + [(R, 0)])
    s, t = lengths(P[::-1])[::-1], np.linspace(0, TURN, C + 1)
    polar = np.stack([np.sin(t[rc[:, 1]]), -np.cos(t[rc[:, 1]])], -1) * s[rc[:, 0], rc[:, 1], None]
    tri = Delaunay(polar).simplices
    rim = rc[:, 0] == 0
    tri = tri[~rim[tri].all(1)].astype(np.int64)                     # what fills hollows outside the rim
    V = P[rc[:, 0], rc[:, 1]]
    weight = np.ones(len(V)) if counts is None else counts[start:][rc[:, 0], rc[:, 1]]
    T, before = tri, 0
    while len(T) > target and len(T) != before:                      # an edge refused once is not tried again, so it starts anew from what it left
        before = len(T)
        T, left = thin.net(V, polar, 1e9, T, rim.astype(np.int64) + 8 * (rc[:, 0] == join), rim, weight, target, 6e-4)
        T = T[left]
    keep, inv = np.unique(T, return_inverse=True)
    return rc[keep] + [start, 0], inv.reshape(-1, 3), polar[keep]


def seen(P, hollows=()):
    """How much the shape matters at each point of a crown's fine grid: the ridges beside the dent draw the outline from the side and count
    double, what lies down in the dent is hardly seen. hollows: middles of dents in the wall that shall be round and not folded: (x, y, z, size)."""
    z = np.round(P[..., 2] * 2).astype(int)
    top = {k: P[..., 1][z == k].max() for k in np.unique(z)}
    deep = np.vectorize(top.get)(z) - P[..., 1]
    high = np.arange(len(P))[:, None] > 0.5 * len(P)
    w = np.where(high & (deep < 0.25), 2.0, np.where(high & (np.abs(P[..., 0]) < 3.6) & (deep > 0.8), 0.25, 1.0))
    for *at, size in hollows:
        w = np.maximum(w, 1 + 2 * np.exp(-((np.linalg.norm(P - at, axis=-1) / size) ** 2)))
    return w


def dome(piece, start, step, target, size=1.0, gap=0.24, counts=None):
    """The crown from the row `start` up as one flat disc."""
    rc, T, polar = thinned(piece, start, step, target, gap, counts=counts)
    flat = layout.flatten(piece.P[rc[:, 0], rc[:, 1]], T, polar * 0.9)
    return Part(piece, rc, T, flat - (flat.min(0) + flat.max(0)) / 2, flat, size)


def tucked(m, name, inwards, up, behind=None, texel=1 / 1024):
    """Leads the sheet `name` on from its innermost row to behind the hat's lining: the two have different corners, and from below one could
    look through between them. By so many cm from that row, or from the lowest line of the lining `behind`. The new triangles take
    their colour from the sheet's edge, so the textures stay as they are."""
    if behind is not None:
        line = behind.P[behind.P[..., 1].mean(1).argmin()][:-1]
        angle = lambda P: np.arctan2(P[:, 0], -P[:, 2]) % TURN
        line = line[np.argsort(angle(line))]
    for q, first in zip(m.parts, m.first):
        if q.name.rstrip("2") != name:
            continue
        rows = np.unique(q.rc[:, 0])
        a, b = (first + np.nonzero(q.rc[:, 0] == k)[0][np.argsort(q.rc[q.rc[:, 0] == k, 1])] for k in rows[:2])
        T = q.tri + first
        if ((T == a[0]).any(1) & (T == a[-1]).any(1)).any():         # a closed ring
            a, b = np.r_[a, a[0]], np.r_[b, b[0]]
        way, step, old = unit(m.p[a] * [1, 0, 1]), m.uv[a] - m.uv[b], m.p[a]
        if behind is not None:
            old = np.stack([np.interp(angle(old), angle(line), line[:, i], period=TURN) for i in range(3)], -1)
        c = len(m.p) + np.arange(len(a))
        tri = np.concatenate([np.stack([a[:-1], a[1:], c[1:]], -1), np.stack([a[:-1], c[1:], c[:-1]], -1)])
        m.p, m.n, m.grain = np.r_[m.p, old - way * inwards + [0, up, 0]], np.r_[m.n, m.n[a]], np.r_[m.grain, m.grain[a]]
        m.uv = np.r_[m.uv, m.uv[a] + unit(step) * 1.5 * texel]

        def turn(T):
            u, v = m.uv[T[..., 1]] - m.uv[T[..., 0]], m.uv[T[..., 2]] - m.uv[T[..., 0]]
            return np.sign(u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0])

        flip = turn(tri) != turn(T[(q.rc[q.tri, 0] <= rows[1]).all(1)][0])      # it goes on facing the way the sheet does: both turn the same way on the square
        tri[flip] = tri[flip][:, ::-1]
        m.tri = np.r_[m.tri, tri]
    return m


def pack(parts, seed=1, tries=60, cells=256):
    """Places all parts on the texture's square; returns each part's uv and the texture's scale (squares to a centimetre)."""
    charts, tris = [q.flat * q.size for q in parts], [q.tri for q in parts]
    k, place = layout.packed(charts, tris, seed, cells=cells, tries=tries)
    return [layout.turned(c, turns) * k + shift for c, (turns, shift) in zip(charts, place)], k


def upright(parts, seed=1, tries=60, cells=256, gap=1):
    """pack() without quarter turns, for a stuff whose rows must run along x."""
    charts, tris = [q.flat * q.size for q in parts], [q.tri for q in parts]

    def attempt(scale, order, cells=cells, gap=gap):
        taken, place = np.zeros((2 * cells, 2 * cells), np.float32), [None] * len(charts)
        taken[cells - 1 :], taken[:, cells - 1 :] = 1, 1
        for i in order:
            lo = charts[i].min(0)
            q = (charts[i] - lo) * scale * cells + 1 + gap
            w, h = np.ceil(q.max(0)).astype(int) + 2 + gap
            if max(w, h) >= cells:
                return None
            m = layout.fill(np.zeros((h, w), bool), q[tris[i]])
            K = np.zeros_like(taken)
            K[:h, :w] = m
            for _ in range(gap):
                K = np.maximum.reduce([K, np.roll(K, 1, 0), np.roll(K, -1, 0)])
                K = np.maximum.reduce([K, np.roll(K, 1, 1), np.roll(K, -1, 1)])
            hit = np.fft.irfft2(np.fft.rfft2(taken) * np.conj(np.fft.rfft2(K)), s=taken.shape)
            y, x = np.nonzero(hit[: cells - h, : cells - w] < 0.5)
            if not len(y):
                return None
            b = np.argmin(y + h + 0.02 * x)
            taken[y[b] : y[b] + h, x[b] : x[b] + w] += m
            place[i] = np.array([x[b] + 1 + gap, y[b] + 1 + gap]) / cells - lo * scale
        return place

    rng, rough = np.random.default_rng(seed), (cells // 2, 0)
    order = list(np.argsort([-np.ptp(c, 0).prod() for c in charts]))
    s = 0.4 / max(np.ptp(c, 0).max() for c in charts)
    while attempt(s * 1.01, order, *rough):
        s *= 1.01
    for _ in range(tries):
        a = list(order)
        i = a.pop(int(rng.random() * len(a)))
        a.insert(int(rng.random() * (len(a) + 1)), i)
        if attempt(s, a, *rough):
            order = a
            while attempt(s * 1.003, a, *rough):
                s *= 1.003
    place = attempt(s, order)
    while place is None:
        s *= 0.985
        place = attempt(s, order)
    return [c * s + shift for c, shift in zip(charts, place)], s
