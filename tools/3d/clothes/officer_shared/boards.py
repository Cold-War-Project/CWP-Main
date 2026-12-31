"""Stiff Soviet shoulder boards: their shape on the shoulder, and the lace with its stripes painted on them."""
import numpy as np

from surface import grid_normals, unit

# Middle line (x, z) at the sleeve and at the collar, half width, where the point begins (share of the length): beside a stand collar,
# and beside one that lies down on the shoulder
BOARD = (21.75, -4.0), (9.15, -3.2), 2.95, 0.885
SHORTER = (21.75, -4.0), (12.05, -3.35), 2.85, 0.855
STRIPES = 1.05, 0.25                                                 # two of a senior officer: how far from the middle, half width
STARS = (0.225, 1.05), (0.225, -1.05), (0.49, 0.0)                   # three of a colonel: share of the length, distance from the middle
STAR = 1.0                                                           # their radius
BUTTON = 0.885                                                       # share of the length
THICK, BOW = 0.36, 0.34                                              # how thick a board is, how far its long edges bend down


def board(skin, s, cut=BOARD):
    """A shoulder board: rows from the sleeve's seam to its point at the collar, columns from front to back. It is stiff: a single
    even curve that touches the shoulder where that is highest. skin: that side of the coat; s: 1 left, -1 right."""
    (x0, z0), (x1, z1), wide, bend = cut
    u, w = np.r_[np.linspace(0, bend, 34), np.linspace(bend, 1, 9)[1:]], np.linspace(-1, 1, 25)
    half = wide * np.where(u > bend, 1 - 0.95 * (u - bend) / (1 - bend), 1)
    X, Z = np.broadcast_to((x0 + (x1 - x0) * u)[:, None], (len(u), 25)), (z0 + (z1 - z0) * u)[:, None] + half[:, None] * w
    P = np.stack([np.minimum(X, 21.2) * s, np.interp(X, [8, 21.4], [147.4, 143.4]), Z], -1)
    q = P.reshape(-1, 3)
    for _ in range(8):                                               # straight up or down until it lies on the cloth
        h, n = skin.height(q)
        q = q - np.outer(h / np.maximum(n[:, 1], 0.5), [0, 1.0, 0])
    y = q[:, 1]
    a, b = ((X - 15) / 6).ravel(), ((Z - z0) / 3).ravel()
    A = np.stack([np.ones_like(a), a, b, a * a, a * b, 0 * b], 1)
    fit = A @ np.linalg.lstsq(A, y, rcond=None)[0] - (BOW * (w * half[:, None] / wide) ** 2).ravel()
    lack = np.percentile(y - fit, 97)
    print("board %s: lies %.2f cm above its own mean height, up to %.2f cm off the shoulder" % ("lr"[s < 0], lack, (fit + lack - y).max()))
    y = (fit + lack + THICK).reshape(X.shape)
    return np.stack([X * s, y, Z], -1)


def underside(p):
    """The lower face of a finished board: the game draws nothing from behind, and from there one looked through it at the shoulder."""
    from pieces import Piece
    nr, nw = p.core
    at = np.s_[p.r0:p.r0 + nr, p.c0:p.c0 + nw]
    Q = p.P[at] - p.n[at] * (THICK - 0.03)
    for axis, n in ((1, nw), (0, nr)):                               # as far as the turned edges, which stand 0.1 cm out
        way = unit(np.take(Q, -1, axis) - np.take(Q, 0, axis)) if axis else np.tile(unit(Q[-1, nw // 2] - Q[0, nw // 2]), (nw, 1))
        t = np.linspace(-1, 1, n)
        Q = Q + 0.10 * (way[:, None] * t[None, :, None] if axis else way[None] * t[:, None, None])
    r = p.r[(p.r >= p.r0) & (p.r <= p.r0 + nr - 1)] - p.r0
    return Piece("under" + p.name[-2:], "lining", Q, grid_normals(Q, -p.flip), None, r, [0, (nw - 1) / 2, nw - 1], side=p.side, K=1, flip=-p.flip, dense=0.45)


def on_board(P, u, across, s, cut=BOARD):
    """A point of the board, the way out of it and the way along it."""
    (x0, _), (x1, _), wide, _ = cut
    i = np.abs(np.abs(P[:, 12, 0]) - (x0 + (x1 - x0) * u)).argmin()
    j = np.interp(across, [-wide, wide], [0, 24])
    n = grid_normals(P)[i, int(round(j))]
    j0 = int(j)
    return P[i, j0] + (P[i, min(j0 + 1, 24)] - P[i, j0]) * (j - j0), n * np.sign(n[1]), unit(P[i + 1, 12] - P[i - 1, 12])


def plate(P, s):
    """Lace woven in zigzags over cloth, which shows as an edge all round and as two stripes. P: the garment's paint; s: the board's sheet."""
    from bake import bump, edges, smooth
    p, e = s.p, edges(s)
    nr, nw = p.core
    d = np.minimum.reduce([s.line(e[k])[0] for k in ("first", "last", "top", "bottom")])
    inside = (s.r > p.r0) & (s.r < p.r0 + nr - 1) & (s.c > p.c0) & (s.c < p.c0 + nw - 1)
    d = np.where(inside, d, -d)
    mid = np.stack([np.linspace(p.r0, p.r0 + nr - 1, 120), np.full(120, p.c0 + (nw - 1) / 2)], 1)
    off, way, side = s.line(mid)
    from_stripe = np.abs(off - STRIPES[0]) - STRIPES[1]
    lace = smooth(0.24, 0.29, d) * smooth(-0.02, 0.03, from_stripe)
    P.trim[s.m] = lace
    P.h[s.m] += 0.035 * lace + 0.10 * np.sqrt(np.clip(1 - ((d - 0.12) / 0.15) ** 2, 0, 1)) * (d > -0.05)
    weave = 0.5 + 0.5 * np.cos(2 * np.pi * (way / 0.30 + 0.55 * np.abs((off * side / 0.52) % 1 - 0.5) * 2))
    P.h[s.m] += lace * 0.020 * weave
    P.dark[s.m] += 0.35 * bump(d - 0.27, 0.05) + 0.22 * bump(from_stripe, 0.05) + 0.16 * lace * (1 - weave)


def in_stripes(out, parts, pieces, stripes, braid_rows, repeat, piped=()):
    """Shifts the pattern coordinates (cm on the cloth) of what is trimmed into the middle of its stripe of the trimmings' patterns: boards
    and ties across it, tabs and a piped collar along it, sleeves with the piping of their cuffs, trousers with that of their side seams. A
    trouser leg is wider than a stripe and therefore pressed together a little; it has no pattern."""
    middle = lambda name: np.array([0, (stripes[name] + 0.5) / 4 * repeat])
    centre = lambda q: q - (q.min(0) + q.max(0)) / 2
    for d, p in zip(parts, pieces):
        q, flat = out[p.name], d["flat"]
        if p.name.startswith("star"):
            out[p.name] = centre(flat) + middle("stars")
        elif p.kind == "button":
            out[p.name] = centre(flat) + middle("metal")
        elif p.name.startswith("strap"):
            out[p.name] = centre(flat[:, ::-1] * [1, -1]) + middle("edging")
        elif p.name.startswith("tab"):
            out[p.name] = centre(flat) + middle("cuff")
        elif p.name.startswith("tie"):
            out[p.name] = centre(flat[:, ::-1] * [1, -1]) + middle("stars")
        elif p.name in piped:
            out[p.name] = centre(flat) + middle("cuff")
        elif p.name.startswith("trousers"):
            q = centre(flat[:, ::-1] * [1, -1])
            out[p.name] = q * [1, min(1, 5.6 / np.abs(q[:, 1]).max())] + middle("legs")
        elif p.name.startswith("sleeve"):
            a, b = braid_rows(p)
            r, v = d["rc"][:, 0], q[:, 1]
            m = np.abs(r - (a + b) / 2) < 25
            v = v[m] - np.polyval(np.polyfit(r[m], v[m], 1), r[m]) + np.polyval(np.polyfit(r[m], v[m], 1), (a + b) / 2)
            out[p.name] = q + middle("cuff") - [0, v.mean()]
        if p.name.startswith(("strap", "tab", "tie", "trousers")) or p.name in piped:
            print("  %s: within %.1f cm of its stripe's middle" % (p.name, np.ptp(out[p.name][:, 1]) / 2))
    return out
