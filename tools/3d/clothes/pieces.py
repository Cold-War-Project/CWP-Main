"""Turns the draped cloth and the parts into finished pieces: every edge gets its thickness, every opening an
inside. A piece is one grid of points; the game mesh, the texture layout and the bake all use the same grid.
Step 3: writes pieces.pkl.

    P       (rows, columns, 3) points on the standing figure, fine enough for the bake
    use     (rows, columns) True where the piece exists
    r, c    positions (in fine rows / columns, fractions allowed) of the game mesh's grid lines
    kind    wool, shirt, tie, button, lining, square (the handkerchief)
    mesh    (points, normals) the game mesh follows instead, if the piece has creases too small for it
"""
import threads  # before numpy
import pickle

import numpy as np
from scipy.ndimage import distance_transform_edt

import folds
import thin
import trousers
from body import WORK
from form import BREAK_Y, HEM_Y
from occlusion import cast
from stand import step
from suit_parts import BAND_DEEP, LOW_BUTTON_Y, SQUARE
from surface import grid_normals, refine, unit

STEPS = np.radians([30, 60, 90])          # rounding of an edge


def edge_out(P, n, side):
    """Unit vectors in the surface pointing out over its last/first column ('c1', 'c0') or row ('r1', 'r0')."""
    if side[0] == "c":
        a, b = (P[:, -1], P[:, -2]) if side[1] == "1" else (P[:, 0], P[:, 1])
        m = n[:, -1] if side[1] == "1" else n[:, 0]
        along = np.gradient(a, axis=0)
    else:
        a, b = (P[-1], P[-2]) if side[1] == "1" else (P[0], P[1])
        m = n[-1] if side[1] == "1" else n[0]
        along = np.gradient(a, axis=0)
    o = np.cross(m, along)
    o = unit(o)
    s = np.sign((o * (a - b)).sum(-1, keepdims=True))
    return o * np.where(s == 0, 1, s), m


def skirt(P, n, side, r, drop):
    """Points of a rounded edge: a quarter circle of radius r, then a wall down to `drop` below the surface."""
    o, m = edge_out(P, n, side)
    a = {"c1": P[:, -1], "c0": P[:, 0], "r1": P[-1], "r0": P[0]}[side]
    drop = np.broadcast_to(np.asarray(drop, float), a.shape[:1])[:, None]
    rings = [a + o * (r * np.sin(t)) - m * (r * (1 - np.cos(t))) for t in STEPS]
    rings += [a + o * r - m * (r + (drop - r) * f) for f in (0.5, 1.0)]
    return np.stack(rings), o, m


def solid(P, flip, r=0.15, drop=0.40, sides=("c1",)):
    """Grid with rounded edges added on the given sides; returns grid and how many lines were added before."""
    n = grid_normals(P, flip)
    k = len(STEPS) + 2
    R, C = P.shape[:2]
    before = [k if "r0" in sides else 0, k if "c0" in sides else 0]
    out = np.full((R + before[0] + (k if "r1" in sides else 0), C + before[1] + (k if "c1" in sides else 0), 3), np.nan)
    r0, c0 = before
    out[r0:r0 + R, c0:c0 + C] = P
    d = lambda s: drop[s] if isinstance(drop, dict) else drop
    done = {}
    for s in sides:
        ring, o, m = skirt(P, n, s, r, d(s))
        done[s] = ring
        if s == "c1":
            out[r0:r0 + R, c0 + C:] = ring.transpose(1, 0, 2)
        elif s == "c0":
            out[r0:r0 + R, :c0] = ring[::-1].transpose(1, 0, 2)
        elif s == "r1":
            out[r0 + R:, c0:c0 + C] = ring
        else:
            out[:r0, c0:c0 + C] = ring[::-1]
    # corners: both edges at once
    for a in ("r0", "r1"):
        for b in ("c0", "c1"):
            if a in sides and b in sides:
                i, j = (0 if a == "r0" else -1), (0 if b == "c0" else -1)
                p = P[i, j]
                for u in range(k):
                    for v in range(k):
                        q = p + (done[a][u][j] - p) + (done[b][v][i] - p)
                        m = n[i, j]
                        h1, h2 = (done[a][u][j] - p) @ m, (done[b][v][i] - p) @ m
                        q = q - m * (h1 + h2) + m * min(h1, h2)
                        o = (q - p) - m * ((q - p) @ m)
                        L = np.linalg.norm(o)
                        if L > r:
                            q = q - o * (1 - r / L)
                        rr = (r0 - 1 - u) if a == "r0" else r0 + R + u
                        cc = (c0 - 1 - v) if b == "c0" else c0 + C + v
                        out[rr, cc] = q
    return out, before


def cloth_normals(J, X, blocks):
    """Normals of the draped cloth for a set of blocks, smooth over their seams."""
    from clay import normals
    from form import triangles
    return normals(X, triangles(J.quads(blocks)))


def fine(J, X, N, grid, k=3, closed=False):
    P = refine(X[grid], k, closed)
    n = unit(refine(N[grid], k, closed))
    return P, n


class Piece:
    def __init__(self, name, kind, P, n, use=None, r=(), c=(), closed=False, dense=1.0, **more):
        self.name, self.kind, self.P, self.n = name, kind, P, n
        self.use = np.isfinite(P).all(-1) if use is None else use & np.isfinite(P).all(-1)
        self.r, self.c, self.closed, self.dense = np.asarray(r, float), np.asarray(c, float), closed, dense
        self.hide = np.zeros(P.shape[:2], bool)                      # covered: cells with all corners here are left out
        self.__dict__.update(more)

    def game(self):
        """The game mesh's part: rows and columns of its points, its cells (four corners each)."""
        R, C = np.meshgrid(self.r, self.c, indexing="ij")
        on = lambda m: self.at(m[..., None].astype(float), R, C)[..., 0]
        u = on(self.use) > 0.999
        h = on(self.hide) > 0.5
        four = lambda m: (m[:-1, :-1], m[1:, :-1], m[1:, 1:], m[:-1, 1:])
        ok = np.all(four(u), 0) & ~np.all(four(h), 0)
        g = np.arange(u.size).reshape(u.shape)
        q = np.stack(four(g), -1)[ok]
        return R, C, q if self.flip > 0 else q[:, ::-1]

    def at(self, a, i, j):
        """Bilinear value of a fine grid at (row, column)."""
        R, C = a.shape[:2]
        i, j = np.clip(i, 0, R - 1), np.clip(j, 0, C - 1)
        i0, j0 = np.minimum(np.floor(i).astype(int), R - 2), np.minimum(np.floor(j).astype(int), C - 2)
        u, v = (i - i0)[..., None], (j - j0)[..., None]
        return a[i0, j0] * (1 - u) * (1 - v) + a[i0 + 1, j0] * u * (1 - v) + a[i0, j0 + 1] * (1 - u) * v + a[i0 + 1, j0 + 1] * u * v


def extended(P, flip, sides, r=0.15, drop=0.40, n=None):
    """solid() with normals, and a map from the plain grid's rows and columns to the new ones."""
    Q, (r0, c0) = solid(P, flip, r, drop, sides)
    use = np.isfinite(Q).all(-1)
    F = np.where(use[..., None], Q, 0)
    # normals by differences that ignore missing corners
    du, dv = np.gradient(np.where(use[..., None], Q, np.nan), axis=0), np.gradient(np.where(use[..., None], Q, np.nan), axis=1)
    m = unit(np.cross(du, dv) * flip)
    R, C = P.shape[:2]
    g = grid_normals(P, flip) if n is None else n
    inner = m[r0:r0 + R, c0:c0 + C]
    bad = ~np.isfinite(m).all(-1)
    core = np.zeros(bad.shape, bool)
    core[r0 + (1 if "r0" in sides else 0):r0 + R - (1 if "r1" in sides else 0), c0 + (1 if "c0" in sides else 0):c0 + C - (1 if "c1" in sides else 0)] = True
    full = np.zeros_like(m)
    full[r0:r0 + R, c0:c0 + C] = g
    m = np.where((core | bad)[..., None], full, m)
    k = len(STEPS) + 2
    # corners of the rounding: take the direction of the nearest good neighbour
    bad = (np.linalg.norm(m, axis=-1) < 0.5) & use
    if bad.any():
        from scipy.spatial import cKDTree
        good = (~bad) & use
        idx = np.argwhere(good)
        _, i = cKDTree(idx).query(np.argwhere(bad))
        m[bad] = m[tuple(idx[i].T)]
    return Q, m, use, r0, c0


def folded(P, n, big, small, flip, sides, drop, use=None):
    """extended() for a part of the trunk with its folds, and the calmer cloth that the game mesh follows: its cells are
    as wide as the small creases, which are left to the normal map."""
    out = []
    for h in (big + small, big):
        Q, m = folds.press(P, n, h, flip)
        out.append(extended(Q if use is None else np.where(use[..., None], Q, np.nan), flip, sides, 0.14, drop, n=m))
    return (*out[0], out[1][:2])


def sign_out(P, centre):
    """+1 or -1: which sign makes grid_normals point away from `centre` (a point, or one for each grid point)."""
    n = grid_normals(P)
    return 1 if np.nanmean((n * (P - centre)).sum(-1)) > 0 else -1


AXIS = np.array([0.0, 0, -4.0])


def spine(P):
    c = np.empty_like(P)
    c[:] = AXIS
    c[..., 1] = P[..., 1]
    return c


def lines(*parts):
    """Grid lines for the game mesh: numbers, sorted and without doubles."""
    a = np.unique(np.round(np.concatenate([np.atleast_1d(p) for p in parts]).astype(float), 3))
    return a


# Grid lines of the game mesh, in steps of the simulated cloth. Neighbours share them, so nothing gapes.
UP_FRONT = np.array([0, 5, 10, 15, 20, 25, 29, 33, 36])         # rows from the armhole line to the shoulder, front
UP_BACK = np.array([0, 6, 12, 18, 24, 29, 33, 36])              # and back
SIDE = np.array([26, 32, 39, 46])                           # columns under the arm
FRONT = np.array([0, 5, 9, 13, 17, 21, 26])                 # columns of the chest, up to the shoulder seam
# Heights at the front edge, close together where it turns: drawn for a hem at 70.8 and a lapel that breaks at 109.5.
HEMS = np.interp([71.4, 72.4, 73.7, 75.5, 78.1, 81.4, 85.0, 88.8, 92.2, 95.4, 98.6, 101.6, 104.2, 106.6, 109.0, 111.9, 114.8, 117.8, 120.6, 123.2],
                 [70.8, 109.0, 125.0], [HEM_Y, BREAK_Y - 0.5, 125.0])


# The facing, the fronts' inner side: its grid lines from the edge inwards. From the side one looks past one front at the inside
# of the other, and the game draws no cloth from behind. (): left out.
FACING = 0, 5, 9, 13
LAP = 0.15                                                  # the lining's edge lies in between front and facing: so many cm further out than the facing
FLAP_LINES = 0.0, 0.36, 0.72, 0.93                          # the flaps' own lines, as shares of their height. The second lies where the front below has one, rather higher than lower:
                                                            # with a raised leg both bend there, and where the front bent first it came through the flap
SINK = 0.75, 0.4, 1.6                                       # under lapels, collar and flaps the cloth lies so deep; it starts so many cm inside their border and is all there from so many on
OVER_SKIN = 1.6                                             # but beside the neck no closer to the skin than this: with arms or shoulders forward the collarbone came through the shirt; None: no limit
TIE_ROOM = 0.35                                             # where the fronts are closed over the tie it lies at least so far behind them, on every build (gamemesh.py)
ASIDE = 0.40                                                # the lower button is open: it lies clear of the left front, whose edge covered part of it
SLEEVE_END = 1.1                                            # past its edge the end of a sleeve runs so many cm up into it to the shirt's cuff: one looks into a dark hollow. 0: straight
#                                                             across, a flat ring in full light, like a washer
SLEEVE_TRIANGLES = 1900
SLEEVE_RELIEF = 0.55                                        # how much of a fold's height the mesh has; its light comes from the normal map
TROUSER_TRIANGLES = 2260                                    # both legs
TROUSER_DENSITY = dict(front=0.80, back=0.50, top=0.22, low=0.22)     # of the texture; no camera comes near the last two


def hemmed(rc, tri, end, columns, rows):
    """Adds the turned edge below row `end` to a thinned grid: strips between the given columns."""
    at = {(int(r), int(c)): i for i, (r, c) in enumerate(rc)}
    above = [at[end, c] for c in columns]
    for r in rows:
        below = np.arange(len(columns)) + len(rc)
        rc = np.r_[rc, np.c_[np.full(len(columns), end + r), columns]]
        q = np.stack([above[:-1], below[:-1], below[1:], above[1:]], -1)
        tri = np.r_[tri, q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        above = below
    return rc, tri


def loop_columns(h):
    """Columns of the sleeve = points of the armhole, in the order of the loop (0 = shoulder point)."""
    return np.unique(np.r_[h.nu - UP_FRONT, h.nu + SIDE - h.nf, h.nu + h.ns + UP_BACK])


def build(d, parts):
    J, X = d["jacket"], d["laid"]
    h = J.h
    out = []
    if "button_1" in parts:
        parts = dict(parts, button_1=parts["button_1"] - np.array([ASIDE, 0, 0]))
    Nb = cloth_normals(J, X, ("low", "front", "back"))
    K = 3
    S = folds.round_the_body(J, X)
    # what lies on the jacket keeps the cloth under it calm
    on_top = [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r", "flap_l", "flap_r", "welt", "button_0", "button_1", "square") if k in parts]
    edge = J.g[1]["low"]
    on_top.append(X[edge[np.abs(X[edge[:, 0], 1] - LOW_BUTTON_Y).argmin(), :5]])      # so does the open buttonhole
    nf, ns, nl, nu, nn, na = h.nf, h.ns, h.nl, h.nu, h.nn, h.na
    # ------------------------------------------------ jacket fronts
    for s, tag in ((1, "l"), (-1, "r")):
        low, fr = J.g[s]["low"], J.g[s]["front"]
        g = np.r_[low[:, :nf + ns + 1], np.c_[fr[1:], np.repeat(fr[1:, -1:], ns, 1)]]
        P, n = fine(J, X, Nb, g, K)
        use = np.ones(P.shape[:2], bool)
        use[nl * K + 1:, nf * K + 1:] = False
        # the armhole line below the arm is a corner of the piece: keep the grid from bending round it
        a, m = fine(J, X, Nb, low[:, :nf + ns + 1], K)
        P[:nl * K + 1], n[:nl * K + 1] = a, m
        a, m = fine(J, X, Nb, np.r_[low[-4:-1, :nf + 1], fr], K)
        P[nl * K:, :nf * K + 1], n[nl * K:, :nf * K + 1] = a[9:], m[9:]
        flip = sign_out(P[:nl * K, :], spine(P[:nl * K, :]))
        at = refine(S[g][..., None], K)[..., 0]
        at, quiet = np.stack([at, P[..., 1]], -1), folds.calm(P, on_top)
        big, small = folds.trunk(at, s, waist=0.6) * quiet, folds.creases(at, use, quiet, s)
        depth = 0.42 if s > 0 else 0.36
        Q, m, use2, r0, c0, mesh = folded(P, n, big, small, flip, ("r0", "c0"), depth, use)
        rb = int(np.round(np.interp(BREAK_Y - 0.5, X[J.g[1]["low"][:, 0], 1], np.arange(nl + 1)))) * K      # above the break the edge is the lapel's fold
        use2[r0 + rb + 1:, :c0] = False
        up = r0 + nl * K
        hems = np.round(np.interp(HEMS, X[J.g[1]["low"][:, 0], 1], np.arange(nl + 1)) * K) / K
        R = lines([0, 3.5], r0 + hems * K, up + UP_FRONT * K)
        C = lines([0, 3.5], c0 + np.r_[FRONT, SIDE] * K)
        out.append(Piece("front_" + tag, "wool", Q, m, use2, R, C, side=s, r0=r0, c0=c0, K=K, up=up, flip=flip, mesh=mesh))
    # ------------------------------------------------ back, both halves
    a, b = J.g[1], J.g[-1]
    j0 = nf + ns
    g = np.r_[np.c_[a["low"][:, j0:], b["low"][:, j0:-1][:, ::-1]], np.c_[a["back"][1:], b["back"][1:, :-1][:, ::-1]]]
    P, n = fine(J, X, Nb, g, K)
    flip = sign_out(P, spine(P))
    q = np.stack([refine(S[g][..., None], K)[..., 0], P[..., 1]], -1)
    half = P.shape[1] // 2
    big = np.c_[folds.trunk(q[:, :half + 1], 1, waist=0.7), folds.trunk(q[:, half + 1:], -1, waist=0.7)]
    q[:, half + 1:, 0] = 2 * q[:, half, :1] - q[:, half + 1:, 0]        # from side seam to side seam
    q[..., 0] += 51 - q[:, half, :1]
    small = folds.creases(q, np.ones(big.shape, bool), folds.calm(P, on_top), 0, back=True)
    Q, m, use, r0, c0, mesh = folded(P, n, big, small, flip, ("r0",), 0.40)
    up = r0 + nl * K
    hems = np.round(np.interp(HEMS, X[a["low"][:, 0], 1], np.arange(nl + 1)) * K) / K
    R = lines([0, 3.5], r0 + hems * K, up + UP_BACK * K)
    half = np.r_[nf - FRONT[::-1], 33, 40]
    C = lines(half * K, (80 - half) * K)
    out.append(Piece("back", "wool", Q, m, use, R, C, side=0, r0=r0, c0=0, K=K, up=up, flip=flip, dense=0.62, mesh=mesh))
    # ------------------------------------------------ sleeves
    for s, tag in ((1, "l"), (-1, "r")):
        cut = (nu + ns) * K                                          # the seam at the back of the arm
        P, plain = (np.concatenate([a[:, cut:], a[:, :cut + 1]], 1) for a in (d["sleeves"][s], d["plain"][s]))
        flip = sign_out(P, np.broadcast_to(P[:, :-1].mean(1, keepdims=True), P.shape))
        out_ = lambda a: grid_normals(np.concatenate([a[:, -4:-1], a, a[:, 1:4]], 1), flip)[:, 3:-3]
        n, low, both = out_(plain), plain + SLEEVE_RELIEF * (P - plain), []
        for a in (P, low):                                           # the cloth, and what the game mesh follows
            m = out_(a)
            m[0] = n[0]                                              # one normal along the armhole
            both.append(extended(a, flip, ("r1",), 0.16, 1.0, n=m))
        (Q, m, use, r0, c0), mesh = both[0], both[1][:2]
        run = P.shape[1] - 1
        head = (loop_columns(h) * K - cut) % run
        wrist = np.round(np.linspace(0, run, 20)[:-1]).astype(int)
        seen = 0.45 + 0.55 * np.clip(0.5 + 1.2 * n[..., 0] * s - 0.9 * n[..., 2], 0, 1)      # fewer triangles between arm and body
        # Triangles must stay short: a sleeve bends far from the pose it is thinned in, and a long edge then cuts through the arm.
        rc, tri = thin.tube(low, SLEEVE_TRIANGLES, head, wrist, weight=seen, slim=1e-2)
        out.append(Piece("sleeve_" + tag, "wool", Q, m, use, side=s, r0=0, c0=0, K=K, flip=flip, cut=cut, wrap=True, dense=0.86, mesh=mesh,
                         free=hemmed(rc, tri, na * K, np.r_[wrist, run], (3 if SLEEVE_END else 2, 5))))
    # ------------------------------------------------ lapels and collar
    for s, tag in ((1, "l"), (-1, "r")):
        L = refine(parts["lapel_" + tag], 3)
        flip = sign_out(L, spine(L))
        t = np.clip(np.arange(len(L)) / 34.0, 0, 1)[:, None, None]   # its lower end sinks into the front edge
        L = L + np.array([0, 0, 1.2]) * (1 - t) ** 2
        Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r1"), 0.17, dict(c0=0.42 + 0.75 * np.clip(np.arange(len(L)) / (0.16 * len(L)), 0, 1), c1=0.42, r1=0.42))
        nr, nw = L.shape[:2]
        G, N_, T_ = parts["marks"]
        kw = int(round(N_ * (nw - 1)))
        use[r0 + nr:, :c0 + kw] = False                              # gorge seam: collar joins here
        row = lambda v: r0 + np.asarray(v, float) * (nr - 1)
        col = lambda v: c0 + np.asarray(v, float) * (nw - 1)
        R = lines(row([0, 0.045, 0.10, 0.17, 0.25, 0.34, 0.43, 0.52, 0.61, 0.70, 0.79, 0.88, 0.95, 1]), row(1) + 1.0, row(1) + 5)
        C = lines([0], c0 - 1.0, c0 + kw, col([0, 0.15, 0.35, 0.91, 1]), col(1) + 1.0, col(1) + 5)
        out.append(Piece("lapel_" + tag, "wool", Q, m, use, R, C, side=s, r0=r0, c0=c0, K=3, flip=flip, kw=kw, dense=1.15, core=(nr, nw)))
    L = np.concatenate([parts["collar_l"], parts["collar_r"][-2::-1]])
    L = refine(L, 3)
    flip = sign_out(L, spine(L))
    Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r0", "r1"), 0.17, dict(c0=1.3, c1=0.42, r0=0.42, r1=0.42))
    nr, nw = L.shape[:2]
    kw = int(round(parts["marks"][1] * (nw - 1)))
    use[:r0, :c0 + kw] = False
    use[r0 + nr:, :c0 + kw] = False
    row = lambda v: r0 + np.asarray(v, float) * (nr - 1)
    col = lambda v: c0 + np.asarray(v, float) * (nw - 1)
    half = np.array([0, 0.03, 0.075, 0.12, 0.165, 0.205, 0.24, 0.275, 0.31, 0.35, 0.40, 0.45, 0.5])
    R = lines([0], r0 - 1.0, row(half), row(1 - half), row(1) + 1.0, row(1) + 5)
    C = lines([0], c0 - 1.0, c0 + kw, col([0, 0.15, 0.35, 0.88, 1]), col(1) + 1.0, col(1) + 5)
    out.append(Piece("collar", "wool", Q, m, use, R, C, side=0, r0=r0, c0=c0, K=3, flip=flip, kw=kw, dense=1.1, core=(nr, nw)))
    line_up(*out[-3:], parts)
    # ------------------------------------------------ pockets, buttons
    for name in [k for k in ("flap_l", "flap_r", "welt", "square") if k in parts]:
        L = refine(parts[name], 3)
        flip = sign_out(L, spine(L))
        deep = 0.36 if name != "square" else 0.30
        Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r0", "r1"), 0.12, dict(c0=deep, c1=deep, r0=deep, r1=deep))
        nr, nw = L.shape[:2]
        row = lambda v: r0 + np.asarray(v, float) * (nr - 1)
        col = lambda v: c0 + np.asarray(v, float) * (nw - 1)
        if name == "welt":
            R, C = lines([0], r0 - 1, row([0.08, 0.92]), row(1) + 1, row(1) + 5), lines([0], c0 - 1, col([0.05, 0.13, 0.35, 0.65, 0.95]), col(1) + 1, col(1) + 5)
        elif name == "square":
            a, b, _ = SQUARE                                     # columns where the welt has them, so that both bend alike
            R, C = lines([0], r0 - 1, row([0.07, 0.55, 1])), lines([0], c0 - 1, col([0.03, (0.35 - a) / (b - a), (0.65 - a) / (b - a), 0.97]), col(1) + 1, col(1) + 5)
        else:
            R, C = lines([0], r0 - 1, row(FLAP_LINES), row(1) + 1, row(1) + 5), lines([0], c0 - 1, col([0.0, 0.10, 0.30, 0.5, 0.7, 0.90, 1.0]), col(1) + 1, col(1) + 5)
        linen = name == "square"
        out.append(Piece(name, "square" if linen else "wool", Q, m, use, R, C, side=-1 if name[-1] == "r" else 1, r0=r0, c0=c0, K=3, flip=flip, core=(nr, nw), dense=1.4 if linen else 1.0))
    for i in (0, 1):
        P = parts["button_%d" % i]
        n0 = unit(P[0, 0] - P[-1].mean(0))
        flip = 1 if np.nanmean((grid_normals(P)[1:4] * n0).sum(-1)) > 0 else -1
        n = grid_normals(np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1), flip)[:, 3:-3]      # its columns run round
        n[0] = n0
        out.append(Piece("button_%d" % i, "button", P, n, None, [0, 5, 8], np.linspace(0, 32, 17), side=1, disc=n0, K=1, flip=flip, dense=1.6))
    # ------------------------------------------------ shirt and tie
    for s, tag in ((1, "l"), (-1, "r")):
        L = refine(parts["shirt_collar_" + tag], 3)
        flip = sign_out(L, spine(L))
        Q, m, use, r0, c0 = extended(L, flip, ("r0", "c1"), 0.10, dict(r0=0.24, c1=0.24))
        nr, nw = L.shape[:2]
        row = lambda v: r0 + np.asarray(v, float) * (nr - 1)
        col = lambda v: c0 + np.asarray(v, float) * (nw - 1)
        R = lines([0], r0 - 1, row([0.0, 0.07, 0.15, 0.24, 0.34, 0.45, 0.57, 0.70, 0.85, 1]))
        C = lines(col([0, 0.12, 0.35, 0.65, 0.92, 1]), col(1) + 1, col(1) + 5)
        out.append(Piece("shirt_collar_" + tag, "shirt", Q, m, use, R, C, side=s, r0=r0, c0=c0, K=3, flip=flip, dense=1.1, core=(nr, nw)))
    P = refine(parts["stand"], 2)
    n = grid_normals(P, -sign_out(P, spine(P)))                      # its inside is what one sees
    nr, nw = P.shape[:2]
    R = lines([0, 0.5 * (nr - 1), nr - 1]) if BAND_DEEP else lines([0.35 * (nr - 1), nr - 1])
    out.append(Piece("stand", "shirt", P, n, None, R, np.linspace(0, nw - 1, 19), side=0, K=2, flip=-sign_out(P, spine(P)), dense=0.45, inside=True))
    P = refine(parts["shirt_front"], 2)
    flip = sign_out(P, spine(P))
    nr, nw = P.shape[:2]
    out.append(Piece("shirt_front", "shirt", P, grid_normals(P, flip), None, np.linspace(0, nr - 1, 11), np.array([0, 0.11, 0.22, 0.32, 0.41, 0.5, 0.59, 0.68, 0.78, 0.89, 1]) * (nw - 1), side=0, K=2, flip=flip, dense=0.8))
    # ------------------------------------------------ trousers: every part of a leg is a piece on the leg's one grid
    game = trousers.thinned({s: parts["trousers_" + t] for s, t in ((1, "l"), (-1, "r"))}, TROUSER_TRIANGLES)
    for s, tag in ((1, "l"), (-1, "r")):
        P, n, *calm = parts["trousers_" + tag]
        for name, use in trousers.parts(P.shape[:2]).items():
            out.append(Piece("trousers_%s_%s" % (name, tag), "wool", P, n, use, side=s, K=1, flip=-s, dense=TROUSER_DENSITY[name], mesh=calm, free=game[s, name]))
    for s, tag in ((1, "l"), (-1, "r")):
        P = refine(parts["cuff_" + tag], 2)
        c = P.mean(1, keepdims=True)
        flip = sign_out(P, np.broadcast_to(c, P.shape))
        Q, m, use, r0, c0 = extended(P, flip, ("r1",), 0.10, 0.7)
        nr, nw = P.shape[:2]
        for a in (Q, m):                                             # the edge closes round the wrist
            a[:, 0] = a[:, -1] = (a[:, 0] + a[:, -1]) / 2
        # behind the edge its inside runs back to the wrist: else one looks through between hand and cuff
        ax = unit(P[-1].mean(0) - P[0].mean(0))
        e = unit(P[-1] - P[-1].mean(0))
        Q[nr + 3] = Q[nr + 2] - e * 0.12 - ax * 0.05
        Q[nr + 4] = P[-1] - e * 1.5 - ax * 2.6
        m[nr + 3:nr + 5] = unit(-e + 0.3 * ax)
        # its first line lies further up than the end of the sleeve reaches, or one sees bare skin between the two; and there is one half way, because
        # a turned hand wrings the cuff, and one long stretch of it got so slim that the wrist came through
        up = np.array((0.35, 0.68) if SLEEVE_END else (0.60,)) * (nr - 1)
        out.append(Piece("cuff_" + tag, "shirt", Q, m, use, lines(up, [nr - 1.5, nr + 1, nr + 3, nr + 4]), np.linspace(0, nw - 1, 19), side=s, K=2, flip=flip, dense=0.8, wrap=True,
                         within=up + 1 if SLEEVE_END else (0, 0)))      # above these rows the sleeve hides it (gamemesh.py)
    P = refine(parts["tie_blade"], 2)
    flip = sign_out(P, spine(P))
    Q, m, use, r0, c0 = extended(P, flip, ("c0", "c1"), 0.12, 0.75)
    nr, nw = P.shape[:2]
    out.append(Piece("tie_blade", "tie", Q, m, use, lines(np.r_[0, 0.025, 0.065, 0.12, 0.20, 0.32, 0.45, 0.58, 0.70, 0.81, 0.90, 1] * (nr - 1)),
                     lines([0], c0 - 1, c0 + np.array([0, 0.18, 0.36, 0.5, 0.64, 0.82, 1]) * (nw - 1), c0 + nw, c0 + nw + 4), side=0, r0=0, c0=c0, K=2, flip=flip, dense=1.25, core=(nr, nw)))
    P = refine(parts["tie_knot"], 2)
    c = spine(P)
    c[..., 2] = -10.6
    flip = sign_out(P, c)
    n = grid_normals(P, flip)
    nr, nw = P.shape[:2]
    out.append(Piece("tie_knot", "tie", P, n, None, np.r_[0, 4, 8, 8 + np.array([0.08, 0.22, 0.40, 0.58, 0.75, 0.90, 1]) * 80, 92, 96], np.array([0, 0.1, 0.2, 0.32, 0.44, 0.5, 0.56, 0.68, 0.8, 0.9, 1]) * (nw - 1), side=0, K=2, flip=flip, dense=1.6))
    out.append(lining(out, d))
    cover(out)
    sunken(out)
    if FACING:                                                       # only now: the right front has just been pushed back under the left one
        out += [facing(p) for p in out if p.name.startswith("front")]
    return out


def lining(pieces, d, high=90.0, low=81.0, deep=0.42, under=1.7):
    """The inside of the skirt from side to side, up to where the legs hide it: seen between them, the back would else be only the
    thin line of its hem, because the game draws no cloth from behind. It runs from the facing of one front to that of the other: with
    crossed arms one looks in between the left front and the leg. Over `under` grid lines it lies below the facing's edge, and there nearer
    to the cloth. Over the back it ends at `low`: nobody looks in higher up there, and where the legs part its few large triangles
    came out through the back."""
    by, grid, cols, n0 = {p.name: p for p in pieces}, [], [], 0
    for name in ("front_l", "back", "front_r"):
        p = by[name]
        (Q, n), c, start, off = p.mesh, p.c, 0, np.full(p.P.shape[1], deep)
        if name != "back":
            start = p.c0 + int((FACING[-1] - under if FACING else d["jacket"].h.nf - 6) * p.K)
            c = np.r_[start, c[c > start + 6]]
            off -= LAP * np.clip(1 - (np.arange(len(off)) - start) / 17, 0, 1)
        rows = np.arange(p.r0, p.r0 + int(np.argmax(np.nanmean(Q[p.r0:p.up, start:, 1], 1) > high)) + 1)
        a, c = (Q[rows] - n[rows] * off[:, None])[:, start:], c - start
        a[0] = Q[0, start:]                                          # the turned hem ends here
        if name == "front_r":
            a, c = a[:, ::-1], (a.shape[1] - 1 - c)[::-1]
        grid.append(a[:, 1:] if grid else a)
        cols.append(c + n0)
        n0 += a.shape[1] - 1
    least = min(len(a) for a in grid)
    P, j = np.concatenate([a[:least] for a in grid], 1), np.arange(n0 + 1)
    hem, k = np.nanmean(P[0, :, 1]), step((np.minimum(j, n0 - j) - grid[0].shape[1] + 1) / 45)      # 0 on the fronts, 1 over the middle of the back
    i = np.arange(least)[:, None] * (1 - k * (high - low) / (high - hem))
    m = np.minimum(i.astype(int), least - 2)
    P = P[m, j] + (P[m + 1, j] - P[m, j]) * (i - m)[..., None]
    flip = -sign_out(P, spine(P))
    return Piece("lining", "lining", P, grid_normals(P, flip), None, np.array([0, 0.30, 0.62, 1]) * (least - 1), lines(*cols), side=0,
                 K=by["back"].K, flip=flip, dense=0.28)


def facing(p, deep=0.42):
    """The inner side of a front. Up to where the lapel starts it has all of the front's own grid lines: whatever body or pose bends
    the two, they stay side by side. Coarser ones cut through the front on a round belly."""
    (Q, n), wide = p.mesh, FACING[-1] * p.K + 1
    a = (Q - n * deep)[p.r0:, p.c0:p.c0 + wide]
    a[0], turned = Q[0, p.c0:p.c0 + wide], p.use[p.r0:, 0]           # here the turned hem ends, and there the turned edge
    a[turned, 0] = Q[p.r0:, 0][turned]
    r = p.r[p.r >= p.r0] - p.r0
    low = r <= np.where(turned)[0][-1] + 4
    return Piece("facing" + p.name[-2:], "wool", a, grid_normals(a, -p.flip), None, np.r_[0, r[low][1:], r[~low][1::2]], np.array(FACING) * p.K,
                 side=p.side, K=p.K, flip=-p.flip, dense=0.30, turned=turned)


def rolled(facing, lapel, past=0.25):
    """Along the lapel the facing's edge goes out to the end of what the lapel has rolled in, and `past` of the way on below it. It lay
    up to 1.7 cm further in: from the side one looked in between the two and saw the background behind the far lapel."""
    a, c = facing.P, int(facing.c[1])
    inner = lapel.P[:, 0] + past * (lapel.P[:, lapel.c0] - lapel.P[:, 0])
    inner = inner[np.isfinite(inner).all(1)]
    inner = inner[np.argsort(inner[:, 1])]
    i = np.where(~facing.turned & (a[:, 0, 1] > inner[0, 1]) & (a[:, 0, 1] < inner[-1, 1]))[0]
    edge = np.stack([np.interp(a[i, 0, 1], inner[:, 1], inner[:, k]) for k in range(3)], 1)[:, None]
    k = (np.arange(c + 1) / c)[None, :, None]
    a[i, :c + 1] = edge * (1 - k) + a[i, c][:, None] * k
    facing.n = grid_normals(a, facing.flip)
    facing.on_lapel = i[[0, -1]]


def sleeve_end(sleeve, cuff):
    """The last ring of the sleeve's hem goes in to the cuff, that of the cuff into the wrist. From the front one looks into the sleeve
    of a raised or bent arm, and saw the background past the ends of both. The sleeve's goes in SLEEVE_END further up the arm."""
    from body import ROOT
    from gamefiles import read_mesh
    from stand import BODY, BODY_W, matrices, posed
    from suit_drape import FLEX
    arm = posed(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_shrink_arms.mesh")[0].p, BODY_W, matrices(**FLEX)), BODY.tri
    end = cuff.P[:-len(STEPS) - 2].mean(1)
    ax = unit(end[-1] - end[0])
    for p, to, deep, up in ((sleeve, triangles_of(cuff), 0.2, SLEEVE_END), (cuff, arm, 0.3, 0)):
        q = p.P[-3] - up * ax if up else p.P[-1]
        e = q - end[-1] - ((q - end[-1]) @ ax)[:, None] * ax
        e /= np.linalg.norm(e, axis=1, keepdims=True)
        far = cast(q, -e, *to, 3.0)
        move = -e * np.where(far < 2.9, far + deep, 0)[:, None]
        if up:
            p.inner = len(p.P) - 3                                   # from this row on one sees its inside (bake.py)
        for P, n in ((p.P, p.n), p.mesh) if hasattr(p, "mesh") else ((p.P, p.n),):
            if up:
                P[-1] = q + move
                P[-2] = (P[-3] + P[-1]) / 2
            else:
                P[-1] += move
            m = unit(np.cross(P[-1] - P[-2], np.gradient(P[-1], axis=0)) * p.flip)
            n[-1] = np.where(np.isfinite(m), m, n[-1])
            if up:
                n[-2] = n[-1]


def foot(p, jacket, deep=0.30):
    """The turned edge of a flap runs on down into the jacket, as far as `deep` under it. It ended up to 0.4 cm above it, and at the
    outline of the hips one saw the background between the two."""
    V, T, n = [], [], 0
    for q in jacket:
        v, t = triangles_of(q)
        V, T, n = V + [v], T + [t + n], n + len(v)
    (nr, nc), i, j = p.core, *(np.arange(k) for k in p.P.shape[:2])
    past = lambda k, a, b: np.clip(np.maximum(a - 1 - k, k - b), 0, 4) / 4      # 0 at the edge itself, 1 at the end of what is turned in
    f = np.maximum(past(i, p.r0, p.r0 + nr)[:, None], past(j, p.c0, p.c0 + nc)[None])
    e = p.use & (f > 0)
    m = p.n[np.clip(i, p.r0, p.r0 + nr - 1)[:, None], np.clip(j, p.c0, p.c0 + nc - 1)[None]][e]      # downwards as the cloth inside the edge has it
    high = cast(p.P[e] + m, -m, np.concatenate(V), np.concatenate(T), 4.0) - 1
    p.P[e] -= m * np.where(high < 2.9, np.maximum(high + deep, 0) * f[e], 0)[:, None]


def closed(pieces):
    """Closes what one could look into, now that every piece has its form: the edges of flaps and breast pocket, the facing along the
    lapel, the ends of the sleeves."""
    by = {p.name: p for p in pieces}
    for p in pieces:
        if p.name.startswith(("flap", "welt")):
            foot(p, [by["front_l" if p.side > 0 else "front_r"], by["back"]])
    for s in "lr":
        if "facing_" + s in by:
            rolled(by["facing_" + s], by["lapel_" + s])
        if "cuff_" + s in by:
            sleeve_end(by["sleeve_" + s], by["cuff_" + s])
    if "stand" in by:                                                # on a thin neck one sees its inner side: turned upwards it is grey, as white cloth in shade is, not black
        by["stand"].n = unit(by["stand"].n + [0, 3, 0])
    return pieces


def line_up(left, right, collar, parts, deep=0.95, reach=26):
    """The inside of the roll: round the neck it goes down into the shirt collar, so that no gap shows between the
    two, and lapel and collar share it where they meet at the gorge."""
    from surface import Skin
    p, n = [], []
    for t in "lr":
        g = refine(parts["shirt_collar_" + t], 3)
        p.append(g.reshape(-1, 3))
        n.append(grid_normals(g, sign_out(g, spine(g))).reshape(-1, 3))
    shirt = Skin(np.concatenate(p), np.concatenate(n))
    c0, r0, (nr, _) = collar.c0, collar.r0, collar.core
    rows = slice(r0, r0 + nr)
    crest, ring = collar.P[rows, c0], collar.P[rows, 2]
    foot = shirt.press(crest - [0, deep, 0], -0.14)
    away = shirt.height(crest)[0]                                    # at the gorge the roll still stands off the shirt
    old = collar.P[rows, 0]
    t = np.clip((1.6 - away) / 0.6, 0, 1)[:, None]
    foot = old + (foot - old) * t * t * (3 - 2 * t)
    for i, f in ((1, 0.5), (0, 1.0)):
        collar.P[rows, i] = ring + (foot - ring) * f
    k = np.arange(reach) / reach
    k = (1 - k * k * (3 - 2 * k))[:, None, None]
    for lap, at, step in ((left, r0, 1), (right, r0 + nr - 1, -1)):
        end = lap.r0 + lap.core[0] - 1
        mean = (lap.P[end, :c0 + 1] + collar.P[at, :c0 + 1]) / 2
        a, b = end - np.arange(reach), at + step * np.arange(reach)
        lap.P[a, :c0 + 1] += k * (mean - lap.P[end, :c0 + 1])
        collar.P[b, :c0 + 1] += k * (mean - collar.P[at, :c0 + 1])
    for q in (left, right, collar):                                  # the wall looks at the neck
        m = grid_normals(np.where(q.use[:, :c0 + 2, None], q.P[:, :c0 + 2], np.nan), q.flip)[:, :3]
        good = np.isfinite(m).all(-1) & q.use[:, :3]
        q.n[:, :3][good] = m[good]


def triangles_of(p, step=1):
    """A piece's fine surface as triangles."""
    P, u = p.P[::step, ::step], p.use[::step, ::step]
    g = np.arange(u.size).reshape(u.shape)
    ok = u[:-1, :-1] & u[1:, :-1] & u[1:, 1:] & u[:-1, 1:]
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1)[ok]
    return np.where(u[..., None], P, 0).reshape(-1, 3), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]


def under(p, above, margin, reach=2.6):
    """Which points of piece p lie under other pieces, more than `margin` cm from where one could look in."""
    V, T, n = [], [], 0
    for q in above:
        v, t = triangles_of(q)
        V.append(v)
        T.append(t + n)
        n += len(v)
    ok = p.use & np.isfinite(p.P).all(-1) & np.isfinite(p.n).all(-1)
    hit = np.zeros(p.use.shape, bool)
    hit[ok] = cast(p.P[ok], p.n[ok], np.concatenate(V), np.concatenate(T), reach) < reach
    edge = np.pad(hit, 1, constant_values=False)                     # the piece's own border counts as open
    size = np.nanmedian(np.linalg.norm(np.diff(p.P, axis=0), axis=-1)), np.nanmedian(np.linalg.norm(np.diff(p.P, axis=1), axis=-1))
    return distance_transform_edt(edge, sampling=size)[1:-1, 1:-1] > margin


def cover(pieces):
    """Marks cloth that nobody can see, so that the game mesh can leave it out."""
    from form import edge_x, roll_x
    by = {p.name: p for p in pieces}
    left_edge = lambda y: np.where(y > BREAK_Y, roll_x(y), edge_x(y))
    # the right side goes down under the left one, so that the coarse game mesh does not show through
    y1 = BREAK_Y + 9.5
    for n in ("front_r", "lapel_r"):
        p = by[n]
        x, y = p.P[..., 0], p.P[..., 1]
        with np.errstate(invalid="ignore"):
            on = (y < y1) & (y > 82) & (p.P[..., 2] < -10)
            t = np.where(on, np.clip((x - left_edge(y) - 0.25) / 2.2, 0, 1), 0) * np.clip((y1 - y) / 3, 0, 1) * np.clip((y - 82) / 8, 0, 1)
            t = np.nan_to_num(t)
            for q in (p.P, *getattr(p, "mesh", ())[:1]):
                q[..., 2] += 1.0 * t * t * (3 - 2 * t)
    left = [by[k] for k in ("front_l", "lapel_l")]
    y = by["front_r"].P[..., 1]                                       # below 88 the skirts part when he walks; beside the break one saw the tie
    by["front_r"].hide |= under(by["front_r"], left, np.where(y < BREAK_Y - 4, 0.9, 1.6)) & (y > 88)
    by["lapel_r"].hide |= under(by["lapel_r"], left, 1.5)
    for s in "lr":
        by["front_" + s].hide |= under(by["front_" + s], [by["lapel_" + s], by["collar"]], 1.7)
    by["back"].hide |= under(by["back"], [by["collar"]], 1.7)
    by["welt"].hide |= under(by["welt"], [by["lapel_l"]], 0.6)
    if "square" in by:
        by["square"].hide |= under(by["square"], [by["welt"]], 0.5)
    for p in (by[k] for k in ("front_l", "front_r", "back")):       # nobody looks in between the two collars: on a thick neck this edge stood out there
        k = under(p, [by["collar"]], 0)
        cm = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
        p.hide |= k & (distance_transform_edt(k | ~p.use, sampling=cm) > 1.7) & (p.P[..., 1] > 139)


def sunken(pieces):
    """Where a lapel, the collar or a flap lies on it, the jacket sinks by SINK. What lies there has few large triangles under it: on a
    round chest, with the arms on the back or under a flap with a raised leg, those came through."""
    from scipy.spatial import cKDTree

    from stand import matrices
    from suit_drape import FLEX, body_under
    (deep, start, full), by, body = SINK, {p.name: p for p in pieces}, body_under(matrices(**FLEX))[:2]
    shell, on_top = [by[k] for k in ("front_l", "front_r", "back")], [p for p in pieces if p.name.startswith(("lapel", "collar", "flap", "welt"))]
    hidden, narrow = [under(p, on_top, 0) for p in shell], [p for p in on_top if p.name == "welt"]
    seen = cKDTree(np.concatenate([p.P[p.use & ~h] for p, h in zip(shell, hidden)]))      # one for all: they must not part at a seam
    for p, h in zip(shell, hidden):
        q = p.P[h]
        chest = np.maximum(step((-q[:, 2] - 6) / 4), q[:, 1] < 100)  # not on the shoulders: there one looks in under the collar
        welt = under(p, narrow, 0)[h] if narrow else np.zeros(len(q), bool)      # so narrow that it needs a rule of its own
        near, far = (np.where(welt, a, b) for a, b in ((0.1, start), (1.2, full)))
        k = deep * (chest * step((seen.query(q)[0] - near) / (far - near)))[:, None]
        if OVER_SKIN:
            k = np.where(q[:, 1:2] > 130, np.minimum(k, np.maximum(cast(q, -p.n[h], *body, 9.0)[:, None] - OVER_SKIN, 0)), k)
        p.P[h] -= p.n[h] * k
        p.mesh[0][h] -= p.mesh[1][h] * k
    if "tie_blade" in by:                                            # the sunken fronts must not come down on it
        behind(by["tie_blade"], [by[k] for k in ("front_l", "front_r", "lapel_l", "lapel_r") if k in by])


def behind(tie, fronts, room=TIE_ROOM, deep=3.0):
    """Where the fronts are closed over it, the tie goes back until it lies `room` behind their innermost cloth, whole rows alike."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    V, T, n = [], [], 0
    for p in fronts:
        v, t = triangles_of(p)
        if p.name.startswith("lapel"):                               # its lower end dives behind the other front, where nobody looks
            t = t[v[t][..., 1].min(1) > BREAK_Y + 4]
        V.append(v)
        T.append(t + n)
        n += len(v)
    P, ok = tie.P, tie.use
    far = np.full(ok.shape, 9.0)
    far[ok] = cast(P[ok] + [0, 0, deep], np.tile([0, 0, -1.0], (ok.sum(), 1)), np.concatenate(V), np.concatenate(T), 2 * deep) - deep
    low = np.nanmean(np.where(ok, P[..., 1], np.nan), 1) < BREAK_Y + 7.5
    back = np.where(low, np.where(far < 2.9, np.clip(room - far, 0, 2), 0).max(1), 0)
    back = gaussian_filter1d(maximum_filter1d(back, 13, mode="nearest"), 6, mode="nearest")
    P[..., 2] += back[:, None]
    print("the tie goes back by up to %.2f cm behind the fronts" % back.max())


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    parts = pickle.load(open(WORK + "/parts.pkl", "rb"))
    out = closed(build(d, parts))
    pickle.dump(out, open(WORK + "/pieces.pkl", "wb"))
    print("%d pieces" % len(out))
    for p in out:
        print("  %-15s %-7s fine %4d x %-4d game %2d x %-2d" % (p.name, p.kind, *p.P.shape[:2], len(p.r), len(p.c)))


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
