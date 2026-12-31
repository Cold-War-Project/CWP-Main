"""The panama as the game gets it. Its shape is blocked.py's, its textures are painted by felt.py; what differs is how the mesh lies in them.

Felt has no direction, so the other hats lie in the texture as discs and rings. Straw is woven round the hat in rows, and the game lights a
pattern's relief along the axes of the hat's own texture. So crown and brim lie unrolled, as bands with the rows along x, none of them
turned, and a whole number of tiles goes round. Only the middle of the top is a flat piece of weave, as it is on a real one, where the
weaver begins with it; the seam between the two is a closed line of edges within the dent.
"""
import numpy as np

import lowpoly as L
from blocked import pieces
from felt import named, rolled

TILE = 13.5                                                          # cm of one repeat of the pattern
ROUND = {"crown": 4, "brim": 6, "under": 6}                          # repeats once round: rows keep their height, floats are a little longer at the edge
JOIN = 0.60                                                          # how far up the crown its middle piece begins, as a share of the way
RINGS = (52, int(JOIN * 171)), (34, 60)                              # rows of the fine grids of crown and brim where more strands begin
QUARTER = 72                                                         # columns: the bands are cut at the wearer's ears, half under the bow


def halves(piece, rows, step, tiles, size=1.0):
    """A ring as two bands, front and back."""
    w = rolled(piece, 3 * QUARTER)
    s, C = L.lengths(w.P), w.P.shape[1] - 1
    long = np.linalg.norm(np.diff(w.P[rows].mean(0), axis=0), axis=-1).sum()
    out = []
    for i in (0, 1):
        r, c = np.meshgrid(rows, np.arange(i * C // 2, (i + 1) * C // 2 + 1, step), indexing="ij")
        r, c = r.ravel(), c.ravel()
        flat = lambda k: np.stack([c / C * k, s[r, c]], -1)
        out.append(L.Part(w, np.stack([r, c], -1), L.cells(len(rows), len(r) // len(rows)), flat(long), flat(tiles * TILE), size))
    return out


def seen(P):
    """The ridges beside the dent draw the outline from the side and count double; what lies down in the dent is hardly seen."""
    z = np.round(P[..., 2] * 2).astype(int)
    top = {k: P[..., 1][z == k].max() for k in np.unique(z)}
    deep = np.vectorize(top.get)(z) - P[..., 1]
    high = np.arange(len(P))[:, None] > 0.5 * len(P)
    return np.where(high & (deep < 0.25), 2.0, np.where(high & (np.abs(P[..., 0]) < 3.6) & (deep > 0.8), 0.25, 1.0))


def crown(piece, start, step, target):
    """Its wall as two bands and the middle of the top."""
    C, join = piece.P.shape[1] - 1, int(JOIN * len(piece.P))
    rc, T, polar = L.thinned(piece, start, step, target, join=join, counts=seen(piece.P))
    s, r = L.lengths(piece.P), rc[:, 0]
    wall = (r[T] <= join).all(1) & (r[T] < join).any(1)
    col = (rc[:, 1] - 3 * QUARTER) % C
    tri, c = T[wall], col[T[wall]]
    c = np.where((np.ptp(c, axis=1) > C / 2)[:, None] & (c < C / 2), c + C, c)      # triangles over the place where it closes
    c -= C * (c.mean(1) >= C)[:, None]
    back = c.mean(1) >= C / 2
    long = np.linalg.norm(np.diff(piece.P[start : join + 1], axis=1), axis=-1).sum(1).mean()
    out = []
    for half in (~back, back):
        key, inv = np.unique(np.stack([tri[half].ravel(), c[half].ravel()], -1), axis=0, return_inverse=True)
        at = rc[key[:, 0]]
        flat = lambda k: np.stack([key[:, 1] / C * k, s[at[:, 0], at[:, 1]]], -1)
        out.append(L.Part(piece, at, np.ravel(inv).reshape(-1, 3), flat(long), flat(ROUND["crown"] * TILE)))
    keep, inv = np.unique(T[~wall], return_inverse=True)
    at, tri = rc[keep], inv.reshape(-1, 3)
    p = polar[keep]
    flat = L.layout.flatten(piece.P[at[:, 0], at[:, 1]], tri, p * 0.9)
    turn = np.angle(((flat - flat.mean(0)) @ [1, 1j] * np.conj((p - p.mean(0)) @ [1, 1j])).sum()) + np.pi / 2      # its rows run front to back, as beside the seam at the ridges
    flat = (flat - flat.mean(0)) @ np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])
    return out + [L.Part(piece, at, tri, flat, flat * 1.2, 0.8)]      # as narrow as the weave at the top of the wall


def low(h, target=740, step=8, fine=6):
    """The parts of the game's mesh, as felt.low() makes them for felt."""
    q = {p.name: p for p in pieces(h)}
    C, U = q["crown"].P, q["brim"].P
    start = int(np.nonzero((C[..., 1] - C[:1, :, 1]).max(1) > h.band - 0.30)[0][0])      # the band hides what is lower
    parts = crown(q["crown"], start, step, target)
    w = L.lengths(U).mean(1)
    end = int(np.searchsorted(w, w[-1] - h.bound + 0.15))
    parts += halves(q["brim"], L.pick(U[: end + 1], 4), fine, ROUND["brim"])
    parts += halves(q["under"], L.pick(q["under"].P[: end + 1], 4), fine, ROUND["under"], 0.7)
    edge = rolled(q["binding"], 144)
    parts += [L.strip(edge, L.pick(edge.P, 6, 6.0), np.arange(72 * i, 72 * (i + 1) + 1, fine)) for i in range(4)]
    r = rolled(q["ribbon"], int(round(h.bow[0] / 360 * 288 / step)) * step)      # it ends under the knot
    rows = np.unique(np.r_[np.linspace(0, 40, h.pleats + 1).astype(int), 43, 46])
    parts += [named(L.strip(r, rows, np.arange(144 * i, 144 * (i + 1) + 1, step)), "ribbon") for i in (0, 1)]
    parts.append(L.strip(q["knot"], np.array([0, 1, 6, 14, 19, 20]), np.array([0, 1, 4, 7, 10, 13, 15, 16])))
    parts += [L.strip(q["sweatband"], L.pick(q["sweatband"].P, 5, 1.0), np.arange(144 * i, 144 * (i + 1) + 1, 12), size=0.6) for i in (0, 1)]
    return list(q.values()), parts
