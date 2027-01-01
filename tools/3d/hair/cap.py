"""The closed cap of a haircut: one sheet on the skull under the locks, even triangles, finer along edge and parting."""
import numpy as np
from scipy.spatial import Delaunay, cKDTree


SHARE = 0.62         # height of the cap, share of the hair's height
OUT = 0.35           # cm the sheet reaches past the drawn edge; the painted hairs end within
MESH = 0.215         # spacing of the points in the plane, radians


def _even(line, step, closed=True):
    q = np.r_[line, line[:1]] if closed else line
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    n = max(3, int(round(s[-1] / step)))
    t = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, s, q[:, i]) for i in range(2)], 1)


def _offset(line, by):
    """A closed line moved outwards in the plane."""
    t = np.roll(line, -4, 0) - np.roll(line, 4, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1, keepdims=True)
    area = (line[:, 0] * np.roll(line[:, 1], -1) - np.roll(line[:, 0], -1) * line[:, 1]).sum()
    return line + n * by * np.sign(area)


def cap(f):
    """Directions, points, triangles, plane positions. The rim lies OUT past the edge of the form f."""
    MESH = getattr(f.cut, "MESH", globals()["MESH"])
    share = getattr(f.cut, "SHARE", SHARE)
    rim = _even(_offset(f.edge, OUT / 10), MESH * 0.52)
    ring = _even(_offset(f.edge, -0.045), MESH * 0.85)
    ring2 = _even(_offset(f.edge, -0.13), MESH * 0.95)
    keep = [rim]
    def add(pts, gap):
        have = np.concatenate(keep)
        d = f.round(pts)
        ok = (f.inside(d) > 0.15) & (cKDTree(have).query(pts)[0] > gap)
        keep.append(pts[ok])
    if f.part is not None:
        p = _even(f.part_flat, MESH * 0.7, False)
        t = np.gradient(p, axis=0)
        n = np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1, keepdims=True)
        add(p, 0.03)
        for by in (0.055, -0.055, 0.14, -0.14):
            add(p + n * by, 0.045)
    add(ring, 0.05)
    add(ring2, 0.07)
    lo, hi = rim.min(0), rim.max(0)
    gy = np.arange(lo[1], hi[1], MESH * 0.866)
    grid = np.array([(x + (j % 2) * MESH / 2, y) for j, y in enumerate(gy) for x in np.arange(lo[0], hi[0], MESH)])
    add(grid, MESH * 0.62)
    q = np.concatenate(keep)
    tri = Delaunay(q).simplices
    m = q[tri].mean(1)
    big = _offset(f.edge, OUT / 10 * 1.02)
    hit = np.zeros(len(m), int)
    for a, b in zip(big, np.roll(big, -1, 0)):
        k = (a[1] > m[:, 1]) != (b[1] > m[:, 1])
        hit[k] += m[k, 0] < (b[0] - a[0]) * (m[k, 1] - a[1]) / (b[1] - a[1]) + a[0]
    tri = tri[hit % 2 == 1]
    used = np.unique(tri)
    new = np.full(len(q), -1)
    new[used] = np.arange(len(used))
    q, tri = q[used], new[tri]
    d = f.round(q)
    p = f.shell(d, np.maximum(f.high(d) * share, 0.06))
    a = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    turn = (a * d[tri].mean(1)).sum(1) < 0
    tri[turn] = tri[turn][:, ::-1]                           # one way round, as vanilla's: the cross product points outwards
    return d, p, tri, q
