"""The woman's suit as fine surfaces, one for each piece, and the grid lines of the game mesh. Step 3: writes pieces.pkl.
The helpers are the common ones; the list of pieces is hers: four buttons, a blouse that shows its front, a skirt. There are two
blouses, one with a collar and one with a bow. What only one of them has carries its name in `only`; export.py makes two meshes.
"""
import pickle

import numpy as np
from scipy.ndimage import gaussian_filter1d

from hers import hers

hers(globals(), main=False,
     SLEEVE_TRIANGLES=1500)
from form import BUTTONS, LINE_Y                                     # noqa: E402

# Heights of the rows below the armhole line, close together where the front edge turns at the hem and over the bust.
HEMS = np.array([79.4, 79.8, 80.5, 81.5, 82.9, 84.7, 86.9, 89.4, 91.8, 94.0, 96.0, 97.9, 99.8, 101.8, 103.7, 105.6, 107.6, 109.6, 111.7, 113.7, 115.6])
FACING = (0, 9, 17)                                                  # the fronts' inner side, from the hem up to the collar
SKIRT_ROWS = np.array([0, 5, 10, 15, 20, 25, 31, 38, 47, 58, 72, 90, 108, 120])
SKIRT_COLUMNS = 36                                                   # game columns round the skirt

_plain_normals = grid_normals


def grid_normals(P, flip=1):
    """Normals of a grid. At a rounded corner (of the fronts, of a pocket flap) two edges run into each other in one straight line,
    so a cell there has no width to take a direction from: such cells take that of the nearest sound one."""
    from scipy.ndimage import distance_transform_edt
    n, a, b = _plain_normals(P, flip), np.gradient(P, axis=0), np.gradient(P, axis=1)
    long = np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1)
    flat = np.linalg.norm(np.cross(a, b), axis=-1) < 0.25 * long
    far = [np.minimum(np.arange(n_), np.arange(n_)[::-1]) for n_ in flat.shape]
    flat &= (far[0][:, None] < 9) & (far[1] < 9)                     # only there: elsewhere a sharp angle is meant
    if flat.any() and not flat.all():
        n = n[tuple(distance_transform_edt(flat, return_distances=False, return_indices=True))]
    return n


def doubled(P, half=0.065, tip=False):
    """A strip of doubled cloth as a flat tube, its columns running round it: over one side, round the folded edge, back over the
    other side, round the other edge. tip: its last row is an end, sewn shut."""
    n = grid_normals(P)
    (o1, m1), (o0, m0) = (edge_out(P, n, s) for s in ("c1", "c0"))
    a = np.radians([45, 90, 135])[None, :, None]
    turn = lambda q, o, m: q[:, None] + half * (np.cos(a) * m[:, None] + np.sin(a) * o[:, None])
    Q = np.concatenate([P + half * n, turn(P[:, -1], o1, m1), (P - half * n)[:, ::-1], turn(P[:, 0], o0, -m0), (P + half * n)[:, :1]], 1)
    if tip:
        c = P.shape[1]
        mid = P[:, np.r_[np.arange(c), [c - 1] * 3, np.arange(c)[::-1], [0] * 3, 0]]
        down = unit(mid[-1] - mid[-3])
        Q = np.concatenate([Q[:-1], [mid[-1] + np.cos(b) * (Q[-1] - mid[-1]) + np.sin(b) * half * down for b in np.radians([0, 40, 70, 90])]])
    return Q


NET = thin.net


def edged(edges):
    """thin.net for a tube with folded edges: a point on one of these columns goes only along it."""
    def net(V, rc, period, tri, mask, *more, **how):
        for k, c in enumerate(edges, 3):
            mask = mask | (rc[:, 1] == c) << k
        return NET(V, rc, period, tri, mask, *more, **how)
    return net


def parted(rc, tri, edges):
    """The net of a strip in two halves, one for each side, with the points of the folded edges in both: each side can face its own way."""
    side = np.searchsorted(edges, rc[tri][..., 1].mean(1)) % 2           # the first side goes on past the second edge
    keep, new = np.unique(tri + side[:, None] * len(rc), return_inverse=True)
    return rc[keep % len(rc)], new.reshape(-1, 3)


def strip_piece(P, name, triangles, side, tip=False):
    """A loop or an end of the bow, thinned out along its folds: most triangles where one sees it from the front. A loop is folded too
    tightly for that alone: triangles reached round its edges, and one saw a piece of the strip's far side on the near one, black and
    jagged like a tear. So the middle of each edge keeps a line of points of its own there, and each side has its own points on it."""
    Q = doubled(P, tip=tip)
    n = grid_normals(np.concatenate([Q[:, -4:-1], Q, Q[:, 1:4]], 1))[:, 3:-3]
    if tip:
        n[-1] = n[-2]
    c = P.shape[1]
    seen = 0.30 + 0.70 * np.clip(0.6 - 1.4 * n[..., 2], 0, 1)
    seen[:, c + 3:2 * c + 3] *= 0.6                                  # the side that lies inwards
    few = np.round(np.linspace(0, c - 1, 5)).astype(int)
    ring = np.r_[few, 2 * c + 2 - few[::-1]]                         # both sides have their points at the same places, so that an end closes
    loop = {} if tip else dict(edges=(c + 1, 2 * c + 4))
    if loop:
        thin.net = edged(**loop)
    rc, tri = thin.tube(Q, triangles, ring, ring, weight=seen, slim=2e-3)
    if loop:
        thin.net = NET
        rc, tri = parted(rc, tri, **loop)
    return Piece(name, "shirt", Q, n, None, side=side, r0=0, c0=0, K=1, flip=1, wrap=True, free=(rc, tri), only="bow", dense=1.0, across=c, **loop)


def build(d, parts):
    J, X = d["jacket"], d["laid"]
    h = J.h
    out = []
    Nb = cloth_normals(J, X, ("low", "front", "back"))
    K = 3
    S = folds.round_the_body(J, X, 90.0)
    on_top = [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r", "flap_l", "flap_r", *("button_%d" % i for i in range(len(BUTTONS))))]
    nf, ns, nl, nu, nn, na = h.nf, h.ns, h.nl, h.nu, h.nn, h.na
    # ------------------------------------------------ jacket fronts
    for s, tag in ((1, "l"), (-1, "r")):
        low, fr = J.g[s]["low"], J.g[s]["front"]
        g = np.r_[low[:, :nf + ns + 1], np.c_[fr[1:], np.repeat(fr[1:, -1:], ns, 1)]]
        P, n = fine(J, X, Nb, g, K)
        use = np.ones(P.shape[:2], bool)
        use[nl * K + 1:, nf * K + 1:] = False
        a, m = fine(J, X, Nb, low[:, :nf + ns + 1], K)               # the armhole line below the arm is a corner of the piece
        P[:nl * K + 1], n[:nl * K + 1] = a, m
        a, m = fine(J, X, Nb, np.r_[low[-4:-1, :nf + 1], fr], K)
        P[nl * K:, :nf * K + 1], n[nl * K:, :nf * K + 1] = a[9:], m[9:]
        flip = sign_out(P[:nl * K, :], spine(P[:nl * K, :]))
        at = refine(S[g][..., None], K)[..., 0]
        at, quiet = np.stack([at, P[..., 1]], -1), folds.calm(P, on_top)
        big, small = folds.trunk(at, s, waist=0.7) * quiet, folds.creases(at, use, quiet, s)
        Q, m, use2, r0, c0, mesh = folded(P, n, big, small, flip, ("r0", "c0"), 0.42 if s > 0 else 0.36, use)
        y = X[J.g[1]["low"][:, 0], 1]
        rb = int(np.abs(P[:, 0, 1] - (BREAK_Y - 0.5)).argmin())      # above the break the edge is the lapel's fold
        use2[r0 + rb + 1:, :c0] = False
        up = r0 + nl * K
        hems = np.round(np.interp(HEMS, y, np.arange(nl + 1)) * K) / K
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
    big = np.c_[folds.trunk(q[:, :half + 1], 1, waist=0.75), folds.trunk(q[:, half + 1:], -1, waist=0.75)]
    q[:, half + 1:, 0] = 2 * q[:, half, :1] - q[:, half + 1:, 0]        # from side seam to side seam
    q[..., 0] += folds.MIDDLE - q[:, half, :1]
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
        wrist = np.round(np.linspace(0, run, 18)[:-1]).astype(int)
        seen = 0.45 + 0.55 * np.clip(0.5 + 1.2 * n[..., 0] * s - 0.9 * n[..., 2], 0, 1)      # fewer triangles between arm and body
        rc, tri = thin.tube(low, SLEEVE_TRIANGLES, head, wrist, weight=seen, slim=1e-2)
        out.append(Piece("sleeve_" + tag, "wool", Q, m, use, side=s, r0=0, c0=0, K=K, flip=flip, cut=cut, wrap=True, dense=0.86, mesh=mesh,
                         free=hemmed(rc, tri, na * K, np.r_[wrist, run], (2, 5))))
    # ------------------------------------------------ lapels and collar
    for s, tag in ((1, "l"), (-1, "r")):
        L = refine(parts["lapel_" + tag], 3)
        flip = sign_out(L, spine(L))
        t = np.clip(np.arange(len(L)) / 34.0, 0, 1)[:, None, None]   # its lower end sinks into the front edge
        L = L + np.array([0, 0, 1.2]) * (1 - t) ** 2
        Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r1"), 0.17, dict(c0=0.42 + 0.75 * np.clip(np.arange(len(L)) / (0.16 * len(L)), 0, 1), c1=0.42, r1=0.42))
        nr, nw = L.shape[:2]
        kw = int(round(parts["marks"][1] * (nw - 1)))
        deep = 0.42 + 0.95 * np.clip(np.arange(nr) / (0.16 * nr), 0, 1)[:, None]
        for col_, share in ((1, 0.5), (0, 1.0)):                     # behind its fold it runs straight back to the blouse: along the cloth's normal it would show in front
            Q[r0:r0 + nr, col_] = Q[r0:r0 + nr, 2] + unit([0.12 * s, 0.05, 1.0]) * deep * share
        wall = grid_normals(Q[r0:r0 + nr, :3], flip)
        m[r0:r0 + nr, :2] = wall[:, :2]
        use[r0 + nr:, :c0 + kw] = False                              # gorge seam: collar joins here
        row, col = placed(r0, nr), placed(c0, nw)
        R = lines(row([0, 0.045, 0.10, 0.17, 0.25, 0.34, 0.43, 0.52, 0.61, 0.70, 0.79, 0.88, 0.95, 1]), row(1) + 1.0, row(1) + 5)
        C = lines([0], c0 - 1.0, c0 + kw, col([0, 0.15, 0.35, 0.91, 1]), col(1) + 1.0, col(1) + 5)
        out.append(Piece("lapel_" + tag, "wool", Q, m, use, R, C, side=s, r0=r0, c0=c0, K=3, flip=flip, kw=kw, dense=1.15, core=(nr, nw)))
    L = refine(np.concatenate([parts["collar_l"], parts["collar_r"][-2::-1]]), 3)
    flip = sign_out(L, spine(L))
    Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r0", "r1"), 0.17, dict(c0=1.3, c1=0.42, r0=0.42, r1=0.42))
    nr, nw = L.shape[:2]
    kw = int(round(parts["marks"][1] * (nw - 1)))
    use[:r0, :c0 + kw] = False
    use[r0 + nr:, :c0 + kw] = False
    row, col = placed(r0, nr), placed(c0, nw)
    half = np.array([0, 0.03, 0.075, 0.12, 0.165, 0.205, 0.24, 0.275, 0.31, 0.35, 0.40, 0.45, 0.5])
    R = lines([0], r0 - 1.0, row(half), row(1 - half), row(1) + 1.0, row(1) + 5)
    C = lines([0], c0 - 1.0, c0 + kw, col([0, 0.15, 0.35, 0.88, 1]), col(1) + 1.0, col(1) + 5)
    out.append(Piece("collar", "wool", Q, m, use, R, C, side=0, r0=r0, c0=c0, K=3, flip=flip, kw=kw, dense=1.1, core=(nr, nw)))
    line_up(*out[-3:], parts)
    # ------------------------------------------------ pockets, buttons
    for name in ("flap_l", "flap_r"):
        L = refine(parts[name], 3)
        flip = sign_out(L, spine(L))
        Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r0", "r1"), 0.12, dict.fromkeys(("c0", "c1", "r0", "r1"), 0.36))
        nr, nw = L.shape[:2]
        row, col = placed(r0, nr), placed(c0, nw)
        R, C = lines([0], r0 - 1, row([0.0, 0.55, 0.72, 0.93]), row(1) + 1, row(1) + 5), lines([0], c0 - 1, col([0.0, 0.10, 0.30, 0.5, 0.7, 0.90, 1.0]), col(1) + 1, col(1) + 5)
        out.append(Piece(name, "wool", Q, m, use, R, C, side=-1 if name[-1] == "r" else 1, r0=r0, c0=c0, K=3, flip=flip, core=(nr, nw)))
    for i in range(len(BUTTONS)):
        P = parts["button_%d" % i].copy()
        n0 = unit(P[0, 0] - P[-1].mean(0))
        P[-1] -= 0.3 * n0                                            # down into the cloth, or from the side one sees through under it
        flip = 1 if np.nanmean((grid_normals(P)[1:4] * n0).sum(-1)) > 0 else -1
        n = grid_normals(np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1), flip)[:, 3:-3]      # its columns run round
        n[0] = n0
        out.append(Piece("button_%d" % i, "button", P, n, None, [0, 5, 8], np.linspace(0, 32, 15), side=1, disc=n0, K=1, flip=flip, dense=1.6))
    # ------------------------------------------------ blouse
    for s, tag in ((1, "l"), (-1, "r")):
        L = refine(parts["shirt_collar_" + tag], 3)
        flip = sign_out(L, spine(L))
        Q, m, use, r0, c0 = extended(L, flip, ("c1",), 0.09, dict(c1=0.24))
        nr, nw = L.shape[:2]
        row, col = placed(r0, nr), placed(c0, nw)
        R = lines(row([0.0, 0.035, 0.07, 0.095, 0.115, 0.13, 0.145, 0.16, 0.175, 0.19, 0.205, 0.225, 0.25, 0.29, 0.36, 0.46, 0.57, 0.70, 0.85, 1]))      # close together round the point
        C = lines(col([0, 0.12, 0.35, 0.65, 0.92, 1]), col(1) + 1, col(1) + 5)
        out.append(Piece("shirt_collar_" + tag, "shirt", Q, m, use, R, C, side=s, r0=r0, c0=c0, K=3, flip=flip, dense=1.1, core=(nr, nw), only="collar"))
    a, b = out[-2:]                                                      # both halves of the collar, from the throat to the centre back
    P = closed(refine(parts["stand"], 2), np.concatenate([a.P[:, 0], b.P[-2::-1, 0]]))
    nr, nw = P.shape[:2]
    flip = -sign_out(P, spine(P))                                        # its inside is what one sees
    n = grid_normals(P, flip)
    deep = np.linalg.norm(P - P[-1], axis=-1, keepdims=True)             # below the fold: there the cloth rolls over, so it faces up as the collar does
    roll = 0.15 + 0.85 * np.exp(-(deep / 0.55) ** 1.3)
    n = unit((1 - roll) * n + roll * np.concatenate([a.n[:, 0], b.n[-2::-1, 0]]))
    out.append(Piece("stand", "shirt", P, n, None, lines([0, 4, 11, 17, nr - 1]), np.union1d(a.r, nw - 1 - b.r), side=0, K=2, flip=flip, dense=0.7, inside=True, only="collar"))
    P = refine(parts["shirt_front"], 2)
    flip = sign_out(P, spine(P))
    nr, nw = P.shape[:2]
    Q, m = folds.press(P, grid_normals(P, flip), folds.blouse_folds(P), flip)
    for name, only in (("shirt_front", "collar"), ("shirt_front_bow", "bow")):      # the same cloth twice: on one lies the shadow of the bow
        out.append(Piece(name, "shirt", Q, m, None, np.linspace(0, nr - 1, 12), np.array([0, 0.07, 0.15, 0.24, 0.33, 0.42, 0.5, 0.58, 0.67, 0.76, 0.85, 0.93, 1]) * (nw - 1), side=0, K=2, flip=flip, dense=1.0, mesh=(P, grid_normals(P, flip)), only=only))
    for s, tag in ((1, "l"), (-1, "r")):
        P = parts["shirt_yoke_" + tag]
        flip = sign_out(P, P - [0, 1.0, 0])
        nr, nw = P.shape[:2]
        out.append(Piece("shirt_yoke_" + tag, "shirt", P, grid_normals(P, flip), None, np.linspace(0, nr - 1, 9), np.array([0, 0.25, 0.5, 1]) * (nw - 1), side=s, K=1, flip=flip, dense=0.6))
    out += tied(parts)
    for s, tag in ((1, "l"), (-1, "r")):
        out.append(cuff_piece(parts["cuff_" + tag], tag, s))
    # ------------------------------------------------ skirt
    P = parts["skirt"]
    flip = sign_out(P, spine(P))
    round_ = lambda a: np.concatenate([a[:, -4:-1], a, a[:, 1:4]], 1)
    n = grid_normals(round_(P), flip)[:, 3:-3]
    Q, m = (a[:, 3:-3] for a in folds.press(round_(P), round_(n), round_(folds.skirt_folds(P)[..., None])[..., 0], flip))
    out.append(Piece("skirt", "wool", Q, m, None, SKIRT_ROWS * (len(P) - 1) / 120, np.linspace(0, P.shape[1] - 1, SKIRT_COLUMNS + 1), side=0, K=1, flip=flip, dense=0.52, wrap=True, mesh=(P, n)))
    out.append(lining(out, d, high=86.0))
    cover(out)
    out += [facing(p) for p in out if p.name.startswith("front")]
    out.append(collar_stand(out))
    for p in out:
        if p.name.startswith("flap"):
            foot(p, out)
    return out


def tied(parts):
    """Band and bow of the other blouse."""
    out = []
    P = parts["bow_band"]
    flip = sign_out(P[:15], spine(P[:15]))
    Q, m, use, r0, c0 = extended(P, flip, ("r0",), 0.09, 0.30)
    half = np.array([0, 4, 9, 15, 21, 27, 33, 39, 45, 51, 56])
    out.append(Piece("bow_band", "shirt", Q, m, use, lines([0], r0 - 1, r0 + np.array([0, 3, 5.5, 8, 10.5, 14, 16, 18, 21, 23])), lines(half, 112 - half), side=0, r0=r0, c0=c0, K=1, flip=flip, dense=1.0, only="bow"))
    P = parts["bow_knot"]
    flip = sign_out(P, np.broadcast_to(P.mean((0, 1)), P.shape))
    out.append(Piece("bow_knot", "shirt", P, grid_normals(P, flip), None, np.linspace(0, len(P) - 1, 13), np.linspace(0, P.shape[1] - 1, 12), side=0, K=1, flip=flip, dense=1.15, only="bow"))
    for s, tag in ((1, "l"), (-1, "r")):
        out.append(strip_piece(parts["bow_loop_" + tag], "bow_loop_" + tag, 700, s))
        out.append(strip_piece(parts["bow_end_" + tag], "bow_end_" + tag, 230, s, tip=True))
    return out


def foot(p, pieces, deep=0.30):
    """Runs the turned edge of a pocket flap down into the jacket: else one sees the background under it at the outline of the hip."""
    V, T = zip(*[triangles_of(q) for q in pieces if q.name in ("front_l", "front_r", "back")])
    T = [t + k for t, k in zip(T, np.cumsum([0] + [len(v) for v in V]))]
    (nr, nc), edge = p.core, np.zeros(p.P.shape[:2], bool)
    edge[[0, -1]] = edge[:, [0, -1]] = True
    edge &= p.use
    m = p.n[np.clip(np.arange(len(p.P)), p.r0, p.r0 + nr - 1)[:, None], np.clip(np.arange(p.P.shape[1]), p.c0, p.c0 + nc - 1)][edge]      # down as the cloth inside the edge lies
    far = cast(p.P[edge] + m, -m, np.concatenate(V), np.concatenate(T), 4.0)
    p.P[edge] -= m * np.where(far < 4, np.maximum(far - 1 + deep, 0), 0)[:, None]


def collar_stand(pieces, part=(0.10, 0.90), columns=17):
    """The strip that joins the jacket's neck seam to the fold of its collar, as on a sewn one. The collar lies a little off the
    shoulder: from the side one looks in under its edge, and past the seam saw the blouse and the skin."""
    from scipy.spatial import cKDTree
    by = {p.name: p for p in pieces}
    c = by["collar"]
    nr, nw = c.core
    rows = slice(c.r0 + int(part[0] * nr), c.r0 + int(part[1] * nr) + 1)
    on = lambda a, share: a[rows, c.c0 + int(round(share * (nw - 1)))]
    ok = {k: by[k].use & np.isfinite(by[k].P).all(-1) & np.isfinite(by[k].n).all(-1) for k in ("front_l", "front_r", "back")}
    P, n = (np.concatenate([getattr(by[k], a)[m] for k, m in ok.items()]) for a in "Pn")
    at = cKDTree(P).query(on(c.P, 0.5))[1]
    foot, head = P[at] - 0.15 * n[at], on(c.P, 0.08) - 0.15 * on(c.n, 0.08)      # from under the jacket's cloth up between the collar's two layers
    foot = gaussian_filter1d(foot, 4, axis=0, mode="nearest")
    Q = foot[None] + np.linspace(0, 1, 9)[:, None, None] * (head - foot)[None]
    flip = sign_out(Q, spine(Q))
    return Piece("collar_stand", "wool", Q, grid_normals(Q, flip), None, [0, 8], np.linspace(0, Q.shape[1] - 1, columns), side=0, K=3, flip=flip, dense=0.30)


def closed(P, fold):
    """The neck band with a column for each point of the fold of the blouse's collar and its upper edge exactly there: only the
    inside of the one and the outside of the other are drawn, so where they do not meet one looks through between them on the far
    side of the neck, and where they cross, specks of the white outside show in the shade."""
    top, half = P[-1], (P.shape[1] - 1) // 2
    way = np.linspace(0, half, 20 * half + 1)
    line = np.stack([np.interp(way, np.arange(half + 1), top[:half + 1, k]) for k in range(3)], 1)
    at = way[np.linalg.norm(fold[:len(fold) // 2 + 1, None] - line[None], axis=2).argmin(1)]
    at[[0, -1]] = 0, half
    at = gaussian_filter1d(np.maximum.accumulate(at), 3, mode="nearest")
    at[[0, -1]] = 0, half
    at = np.r_[at, 2 * half - at[-2::-1]]
    i = np.minimum(at.astype(int), 2 * half - 1)
    P = P[:, i] * (1 - at + i)[:, None] + P[:, i + 1] * (at - i)[:, None]
    return P + (fold - P[-1]) * (np.linspace(0, 1, len(P)) ** 2)[:, None, None]


def placed(first, n):
    """Lines of a piece's plain cloth, given as shares of its height or width."""
    return lambda v: first + np.asarray(v, float) * (n - 1)


def cuff_piece(P, tag, s):
    P = refine(P, 2)
    flip = sign_out(P, np.broadcast_to(P.mean(1, keepdims=True), P.shape))
    Q, m, use, r0, c0 = extended(P, flip, ("r1",), 0.10, 0.7)
    nr, nw = P.shape[:2]
    for a in (Q, m):                                                 # the edge closes round the wrist
        a[:, 0] = a[:, -1] = (a[:, 0] + a[:, -1]) / 2
    # behind the edge its inside runs back to the wrist: else one looks through between hand and cuff
    ax, e = unit(P[-1].mean(0) - P[0].mean(0)), unit(P[-1] - P[-1].mean(0))
    Q[nr + 3] = Q[nr + 2] - e * 0.12 - ax * 0.05
    Q[nr + 4] = P[-1] - e * 1.2 - ax * 2.4
    m[nr + 3:nr + 5] = unit(-e + 0.3 * ax)
    return Piece("cuff_" + tag, "shirt", Q, m, use, lines([0.60 * (nr - 1), nr - 1.5, nr + 1, nr + 3, nr + 4]), np.linspace(0, nw - 1, 17), side=s, K=2, flip=flip, dense=0.8, wrap=True)


def facing(p, deep=0.42):
    """The inner side of a front from the hem to the collar. Below the lowest button the fronts part and one looks past one at the
    other; further up, from the side, one looks in behind the edge and behind the lapel's fold."""
    (Q, n), wide = p.mesh, FACING[-1] * p.K + 1
    top = p.r0 + int(np.argmax(Q[p.r0:, p.c0, 1] > 129.0))
    a = (Q - n * deep)[p.r0:top + 1, p.c0:p.c0 + wide]
    turned = p.use[p.r0:top + 1, 0]
    a[0] = Q[0, p.c0:p.c0 + wide]                                    # here the turned hem ends, and there the turned edge
    a[turned, 0] = Q[p.r0:top + 1, 0][turned]
    r = p.r[(p.r >= p.r0) & (p.r <= top)] - p.r0
    return Piece("facing" + p.name[-2:], "wool", a, grid_normals(a, -p.flip), None, np.r_[0, r[1:]], np.array(FACING) * p.K, side=p.side, K=p.K, flip=-p.flip, dense=0.30)


def cover(pieces):
    """Marks cloth that nobody can see, so that the game mesh can leave it out."""
    from form import edge_x, roll_x
    by = {p.name: p for p in pieces}
    left_edge = lambda y: np.where(y > BREAK_Y, roll_x(y), edge_x(y))
    # the lower front goes down under the upper one, so that the coarse game mesh does not show through
    y1 = BREAK_Y + 6.5
    for n in ("front_r", "lapel_r"):
        p = by[n]
        x, y = p.P[..., 0], p.P[..., 1]
        with np.errstate(invalid="ignore"):
            on = (y < y1) & (y > 86) & (p.P[..., 2] < -8)
            t = np.where(on, np.clip((x - left_edge(y) - 0.25) / 2.2, 0, 1), 0) * np.clip((y1 - y) / 3, 0, 1) * np.clip((y - 86) / 8, 0, 1)
            t = np.nan_to_num(t)
            for q in (p.P, *getattr(p, "mesh", ())[:1]):
                q[..., 2] += 0.9 * t * t * (3 - 2 * t)
    left = [by[k] for k in ("front_l", "lapel_l")]
    by["front_r"].hide |= under(by["front_r"], left, 0.9) & (by["front_r"].P[..., 1] > 92)      # below, the fronts part when she walks
    by["lapel_r"].hide |= under(by["lapel_r"], left, 1.5)
    # the fronts' upper corners lie deeper under the collar: flush with it they show through on stout builds
    for n in ("front_l", "front_r"):
        p = by[n]
        t = np.clip((p.P[..., 1] - 129.5) / 3.0, 0, 1) * np.clip((9.0 - np.abs(p.P[..., 0])) / 2.0, 0, 1)
        sink = np.nan_to_num(0.40 * t * t * (3 - 2 * t))[..., None] * np.nan_to_num(p.n)
        for q in (p.P, p.mesh[0]):
            q -= sink
    # Under the collar the cloth stays: one looks in under its edge as far as the neck seam.
    for s in "lr":
        p = by["front_" + s]
        p.hide |= under(p, [by["lapel_" + s], by["collar"]], 1.7) & (p.P[..., 1] < 130.0)


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    parts = pickle.load(open(WORK + "/parts.pkl", "rb"))
    out = build(d, parts)
    pickle.dump(out, open(WORK + "/pieces.pkl", "wb"))
    print("%d pieces" % len(out))
    for p in out:
        print("  %-15s %-7s fine %4d x %-4d game %2d x %-2d" % (p.name, p.kind, *p.P.shape[:2], len(p.r), len(p.c)))


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
