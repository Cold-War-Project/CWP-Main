"""Turns the draped field jacket and its parts into finished pieces, as the common pieces.py does for a suit. Step 3, writes
pieces.pkl.

What is different: fronts and back get their triangles from one net that is thinned out along the folds, because soft cotton
folds everywhere and a regular grid would miss them; and a sleeve ends open, so one sees into it."""
import pickle

import numpy as np
from scipy.ndimage import binary_erosion, distance_transform_edt, label
from scipy.spatial import cKDTree

import thin
import trousers
from body import WORK
from common import common
from surface import grid_normals, refine, unit

suit = common("pieces")
extended, fine, lines, sign_out, spine, under = suit.extended, suit.fine, suit.lines, suit.sign_out, suit.spine, suit.under

K = 2                                        # fine rows a step of the simulated net (0.3 cm)
CALM, RELIEF = 60.0, 0.6                     # the game mesh follows calmer cloth: folds narrower than some 5 cm at this share of their height
TRUNK_TRIANGLES, SLEEVE_TRIANGLES, TROUSER_TRIANGLES = 2700, 1850, 1800
RIM_STEP = 2.6                               # cm between points along the rim of cloth left under a pocket
SHOULDER = np.array([0, 13, 26, 39, 52])     # points of the shoulder seam, from the neck; both sides of it have them
DENSE = dict(front=1.0, back=0.62, sleeve=0.86, collar=1.1, band=1.05, bag=0.95, flap=1.05, strap=1.05, tab=1.0, stand=0.5, shirt=0.8, rib=0.9)      # room on the texture
TROUSER_DENSITY = dict(front=0.62, back=0.42, top=0.12, low=0.20)


class Piece(suit.Piece):
    pass


def loop_columns(h):
    """Points of the armhole that trunk and sleeve share, in the order of the loop (0 = shoulder point)."""
    k = h.nf // 26
    return np.unique(np.r_[h.nu - k * suit.UP_FRONT, h.nu + k * suit.SIDE - h.nf, h.nu + h.ns + k * suit.UP_BACK]) % len(h.hole)


# ---------------------------------------------------------------- fronts and back
def sheet(J, X, N, low, up, cols):
    """The fine grid of a part of the trunk: `low` below the armhole line, `up` above it on its first `cols` columns."""
    nl = len(low) - 1
    wide = low.shape[1] - up.shape[1]
    P, n = fine(J, X, N, np.r_[low, np.c_[up[1:], np.repeat(up[1:, -1:], wide, 1)]] if wide else np.r_[low, up[1:]], K)
    use = np.ones(P.shape[:2], bool)
    if wide:                                                         # the armhole line under the arm is a corner: the grid must not bend round it
        use[nl * K + 1:, cols * K + 1:] = False
        P[:nl * K + 1], n[:nl * K + 1] = fine(J, X, N, low, K)
        a, m = fine(J, X, N, np.r_[low[-4:-1, :cols + 1], up], K)
        P[nl * K:, :cols * K + 1], n[nl * K:, :cols * K + 1] = a[3 * K:], m[3 * K:]
    return P, n, use


def trunk(J, X, M):
    """Fronts and back without a mesh yet. X: the cloth, M: the calmer cloth the mesh follows."""
    h, out = J.h, []
    nf, ns, nl = h.nf, h.ns, h.nl
    a, b, j0, open_ = J.g[1], J.g[-1], nf + ns, nl + h.split          # open_: the row where the fronts part
    Ns = [suit.cloth_normals(J, Y, ("low", "front", "back")) for Y in (X, M)]
    for s, tag in ((1, "l"), (-1, "r")):
        both = []
        for Y, N in zip((X, M), Ns):
            P, n, use = sheet(J, Y, N, J.g[s]["low"][:, :j0 + 1], J.g[s]["front"], nf)
            flip = sign_out(P[:nl * K], spine(P[:nl * K]))
            Q, m, on, r0, c0 = extended(np.where(use[..., None], P, np.nan), flip, ("r0", "c0"), 0.14, dict(r0=0.45, c0=0.9), n=n)
            m[r0:r0 + open_ * K, c0] = n[:open_ * K, 0]
            both.append((Q, m, on))
        on = both[0][2]
        on[:r0 + open_ * K, :c0] = False                           # below the opening the fronts are one cloth
        out.append(Piece("front_" + tag, "cotton", *both[0], side=s, r0=r0, c0=c0, K=K, up=r0 + nl * K, flip=flip, dense=DENSE["front"], mesh=both[1][:2]))
    both = []
    for Y, N in zip((X, M), Ns):
        P, n, _ = sheet(J, Y, N, np.c_[a["low"][:, j0:], b["low"][:, j0:-1][:, ::-1]], np.c_[a["back"], b["back"][:, :-1][:, ::-1]], 2 * h.nb)
        flip = sign_out(P, spine(P))
        both.append(extended(P, flip, ("r0",), 0.14, 0.45, n=n))
    r0 = both[0][3]
    out.append(Piece("back", "cotton", *both[0][:3], side=0, r0=r0, c0=0, K=K, up=r0 + nl * K, flip=flip, dense=DENSE["back"], mesh=both[1][:2]))
    return out


def thinned(J, V, worth, triangles, stay):
    """The game mesh of fronts and back, thinned out in one piece so that nothing gapes at the seams.
    worth: {piece: how much detail matters at each of its points}, on the simulated net; stay: points of the cloth that must
    not go. Returns {piece: (row, column) of its
    points on that net, triangles}."""
    h = J.h
    nf, ns, nl, nu, nb = h.nf, h.ns, h.nl, h.nu, h.nb
    j0, nj, n = nf + ns, nf + ns + nb, J.count
    size = n + 2 * (nf + 1)                                          # the shoulder seam is there twice: once for the front, once for the back
    V = np.r_[V, np.zeros((size - n, 3))]
    rc, w = np.zeros((size, 2)), np.zeros(size)
    mask, fixed = np.zeros(size, np.int64), np.zeros(size, bool)
    tri, part = [], []
    for i, s in enumerate((1, -1)):
        low, front, back = J.g[s]["low"], J.g[s]["front"], J.g[s]["back"].copy()
        own = n + i * (nf + 1) + np.arange(nf + 1)
        V[own], back[-1, :nf + 1] = V[back[-1, :nf + 1]], own
        name = "front_l" if s > 0 else "front_r"
        for g, r, c in ((low, 0, 0), (front, nl, 0), (back, nl, j0)):
            y, x = np.mgrid[:g.shape[0], :g.shape[1]]
            y, x = y + r, x + c
            rc[g] = np.stack([y, s * x], -1)
            q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
            behind = np.tile((x[:-1, :-1] >= j0).ravel(), 2)
            tri.append(np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
            part.append(np.where(behind, 1, 0 if s > 0 else 2))
            for at, k, col in ((x <= j0, name, x), (x >= j0, "back", x - j0 if s > 0 else 2 * nj - x - j0)):
                w[g[at]] = np.maximum(w[g[at]], worth[k][y[at], col[at]])
        # lines that points may only move along: hem, side seam, centre front, opening, neckline; and seams where given points stay and all others go
        for ids, bit in ((J.hole[s], 2), (front[-1], 2), (own, 2), (low[0], 8), (low[:, j0], 16), (low[:, 0], 32), (front[:h.split + 1, 0], 32),
                         (front[h.split:h.corner + 1, 0], 64), (front[h.corner:, 0], 128), (back[-1, nf:], 128)):
            mask[ids] |= bit
        fixed[J.hole[s][loop_columns(h)]] = fixed[front[-1, SHOULDER]] = fixed[back[-1, nf - SHOULDER]] = True
        fixed[front[[h.split, h.corner], 0]] = True
    fixed[stay[mask[stay] & 2 == 0]] = True                          # at a seam both sides need the same points, or it opens on other bodies
    tri, part = np.concatenate(tri), np.concatenate(part)
    T, left = thin.net(V, rc, 2 * nj, tri, mask, fixed, w, triangles, 1.5e-3)
    T, part = T[left], part[left]
    for v in np.unique(T[(mask[T] & 2 > 0) & ~fixed[T]]):            # one that could not go would leave a slit: it joins a neighbour on its seam
        at = T[(T == v).any(1)]
        way = [b for b in np.unique(at) if b != v and mask[b] & 2]
        b = min(way, key=lambda b: np.linalg.norm(V[b] - V[v]))
        T = np.where(T == v, b, T)
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
        T, part = T[ok], part[ok]
    out = {}
    for i, name in enumerate(("front_l", "back", "front_r")):
        q = rc[T[part == i]]
        c = q[..., 1]
        q[..., 1] = np.where(c < 0, c + 2 * nj, c) - j0 if name == "back" else np.abs(c)
        d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
        turn = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0] < 0
        q[turn] = q[turn][:, ::-1]
        at, inv = np.unique(q.reshape(-1, 2), axis=0, return_inverse=True)
        out[name] = at, inv.reshape(-1, 3)
    return out


def rim(rc, tri, line, to):
    """Strips along a border: `line`: its points in order; to: for each further line the place of a border point on it."""
    above = np.asarray(line)
    base = rc[above]
    for f in to:
        below = np.arange(len(above)) + len(rc)
        rc = np.r_[rc, f(base)]
        q = np.stack([above[:-1], below[:-1], below[1:], above[1:]], -1)
        t = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        d1, d2 = rc[t[:, 1]] - rc[t[:, 0]], rc[t[:, 2]] - rc[t[:, 0]]
        turn = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0] < 0
        t[turn] = t[turn][:, ::-1]
        tri = np.r_[tri, t]
        above = below
    return rc, tri


def outlines(J, M, on):
    """Points of fronts and back right under the edges of what is sewn on them. Where both meshes have their points on the same
    spots they bend alike in every pose, and neither comes through the other."""
    own = np.unique(np.concatenate([J.g[s][k].ravel() for s in (1, -1) for k in ("low", "front", "back")]))
    tree, out = cKDTree(M[own]), []
    for p in on:
        if p.kind != "cotton" or p.name.startswith("cuff"):
            continue
        R, C, _ = p.game()
        r0, c0, (nr, nw) = p.r0, p.c0, p.core
        inside = (R >= r0) & (R <= r0 + nr - 1) & (C >= c0) & (C <= c0 + nw - 1)
        border = inside & ((R == r0) | (R == r0 + nr - 1) | (C == c0) | (C == c0 + nw - 1))
        if p.name == "collar":                                       # its fold stands free of the jacket
            border &= C == c0 + nw - 1
        d, i = tree.query(p.at(p.P, R[border], C[border]))
        out.append(own[i[d < 1.4]])
    return np.unique(np.concatenate(out))


def shores(J, M, by):
    """Points of the fronts just inside the edges of the pockets and the collar: within them the cloth is cut away, what is left
    there is a narrow rim that can be let down."""
    out = []
    for s, name in ((1, "front_l"), (-1, "front_r")):
        p, low, front = by[name], J.g[s]["low"], J.g[s]["front"]
        k = p.pocket[p.r0::K, p.c0::K]
        r, c = np.where(k & ~binary_erosion(k))
        up = r > J.h.nl
        ids = np.where(up, front[np.where(up, r - J.h.nl, 0), np.where(up, c, 0)], low[np.minimum(r, J.h.nl), c])
        q = M[ids]
        for m in label(k, np.ones((3, 3)))[0][r, c][None] == np.arange(1, label(k, np.ones((3, 3)))[1] + 1)[:, None]:
            at = np.where(m)[0]
            new = [at[f(r[at] * a + c[at] * b)] for f in (np.argmin, np.argmax) for a, b in ((1, 1), (1, -1))]      # its corners first
            while True:                                              # then always the one that is farthest from the others
                d = np.linalg.norm(q[at][:, None] - q[new][None], axis=2).min(1)
                if d.max() < RIM_STEP:
                    break
                new.append(at[d.argmax()])
            out.append(ids[new])
    return np.unique(np.concatenate(out))


def mesh_trunk(J, M, pieces, on):
    by = {p.name: p for p in pieces}
    grid = lambda p, a: a[p.r0::K, p.c0::K]
    worth = {}
    for name in ("front_l", "front_r", "back"):
        p = by[name]
        y = grid(p, np.nan_to_num(p.P[..., 1]))
        w = np.full(y.shape, 0.55 if name == "back" else 1.0) * (1 + 0.8 * np.exp(-((y - 104) / 7) ** 2))      # the waist has the finest folds
        worth[name] = np.where(grid(p, p.hide), 0.01, w)
    net = thinned(J, M, worth, TRUNK_TRIANGLES, np.r_[outlines(J, M, on), shores(J, M, by)])
    h = J.h
    for name, (rc, tri) in net.items():
        p = by[name]
        hem = np.where(rc[:, 0] == 0)[0]
        hem = hem[np.argsort(rc[hem, 1])]
        rc = rc * K + [p.r0, p.c0]
        rows = [lambda q, r=r: np.c_[np.full(len(q), r), q[:, 1]] for r in (p.r0 - 1.5, 0.0)]
        first = len(tri)
        if name != "back":
            edge = np.where((rc[:, 1] == p.c0) & (rc[:, 0] >= p.r0 + (h.nl + h.split) * K) & (rc[:, 0] <= p.r0 + (h.nl + h.corner) * K))[0]
            edge = edge[np.argsort(rc[edge, 0])]
            cols = [lambda q, c=c: np.c_[q[:, 0], np.full(len(q), c)] for c in (p.c0 - 1.5, 0.0)]
            rc, tri = rim(rc, tri, edge, cols)
        rc, tri = rim(rc, tri, hem, rows)
        p.free = rc, tri
        a = rc[tri]                                                  # what lies wholly under other cloth is left out in the end
        see = np.stack([a[:, 0], a[:, 1], a[:, 2], *((a[:, i] + a[:, j]) / 2 for i, j in ((0, 1), (1, 2), (2, 0))), a.mean(1)], 1)
        p.show = ~(p.at(p.hide[..., None].astype(float), see[..., 0], see[..., 1])[..., 0] > 0.5).all(1)
        p.show[first:] = True


# ---------------------------------------------------------------- sleeves
def sleeve(J, X, M, s, tag):
    h = J.h
    g, cut = J.g[s]["sleeve"], (h.nu + h.ns) * K                     # the seam at the back of the arm is the piece's border
    turn = lambda a: np.concatenate([a[:, cut:-1], a[:, :cut + 1]], 1)
    N = J.normals_whole
    P, low = (turn(refine(Y[g], K, True)) for Y in (X, M))
    flip = sign_out(P, np.broadcast_to(P[:, :-1].mean(1, keepdims=True), P.shape))
    both = []
    for a, whole in ((P, N[0]), (low, N[1])):
        m = grid_normals(np.concatenate([a[:, -4:-1], a, a[:, 1:4]], 1), flip)[:, 3:-3]
        m[0] = turn(unit(refine(whole[g], K, True)))[0]              # along the armhole the same as the trunk's
        both.append(extended(a, flip, ("r1",), 0.15, 1.0, n=m))
    nr = len(P)
    for (Q, m, *_), a in zip(both, (P, low)):                        # its inside runs back up to the wrist: nothing else closes the gap round the hand
        for b in (Q, m):
            b[:, 0] = b[:, -1] = (b[:, 0] + b[:, -1]) / 2
        ax = unit(a[-1, :-1].mean(0) - a[-9, :-1].mean(0))
        e = a[-1] - a[-1, :-1].mean(0)
        e = unit(e - (e @ ax)[:, None] * ax)
        Q[nr + 3] = Q[nr + 2] - e * 0.28 - ax * 0.12
        Q[nr + 4] = a[-1] - e * 1.75 - ax * 3.2
        m[nr + 3:nr + 5] = unit(-e + 0.35 * ax)
    Q, m, use, r0, c0 = both[0]
    run = P.shape[1] - 1
    head = (loop_columns(h) * K - cut) % run
    wrist = np.round(np.linspace(0, run, 20)[:-1]).astype(int)
    n = both[0][1][:nr]
    seen = 0.45 + 0.55 * np.clip(0.5 + 1.2 * n[..., 0] * s - 0.9 * n[..., 2], 0, 1)      # fewer triangles between arm and body
    rc, tri = thin.tube(low, SLEEVE_TRIANGLES, head, wrist, weight=seen, slim=1e-2)      # short ones: a long edge cuts through the bent arm
    return Piece("sleeve_" + tag, "cotton", Q, m, use, side=s, r0=0, c0=0, K=K, flip=flip, cut=cut, wrap=True, dense=DENSE["sleeve"], mesh=both[1][:2],
                 free=suit.hemmed(rc, tri, nr - 1, np.r_[wrist, run], (1.5, 3, 5)))


# ---------------------------------------------------------------- what is sewn on
def sewn(name, L, sides, drop, rows, cols, dense, side=0, k=2, r=0.12, flip=None):
    """A part with thick edges on the given sides. rows, cols: grid lines at shares of its height and width."""
    L = refine(L, k)
    flip = sign_out(L, spine(L)) if flip is None else flip
    Q, m, use, r0, c0 = extended(L, flip, sides, r, drop)
    nr, nw = L.shape[:2]

    def at(share, first, start, n, last):
        a = [start + np.asarray(share, float) * (n - 1)]
        return lines(*a, *([0.0, start - 1.5] if first in sides else []), *([start + n + 0.5, start + n + 4] if last in sides else []))
    return Piece(name, "cotton", Q, m, use, at(rows, "r0", r0, nr, "r1"), at(cols, "c0", c0, nw, "c1"), side=side, r0=r0, c0=c0, K=k, flip=flip, core=(nr, nw), dense=dense)


def small(parts):
    out = []
    y = parts["band"][:, 8, 1]
    v = np.linspace(0, 1, len(y))
    rows = np.interp([75, 78.5, 83, 88, 93, 97, 99.6, 101.4, 102.6, 103.8, 105, 106.4, 108, 111, 115, 120, 125, 129, 131.5, 134, 137], y, v)
    out.append(sewn("band", parts["band"], ("c0", "c1", "r0", "r1"), 0.42, np.r_[0, rows[1:], 1], [0, 0.35, 0.7, 1], DENSE["band"]))
    half = np.array([0, 0.03, 0.075, 0.12, 0.165, 0.205, 0.24, 0.275, 0.31, 0.35, 0.40, 0.45, 0.5])
    out.append(sewn("collar", parts["collar"], ("c0", "c1", "r0", "r1"), dict(c0=0.55, c1=0.48, r0=0.48, r1=0.48), np.r_[half, 1 - half], [0, 0.14, 0.42, 0.80, 1], DENSE["collar"], r=0.14))
    for t, s in (("l", 1), ("r", -1)):
        for w in ("chest", "skirt"):
            out.append(sewn("%s_bag_%s" % (w, t), parts["%s_bag_%s" % (w, t)], ("c0", "c1", "r1"), 0.44, [0.12, 0.40, 0.66, 0.88, 1], [0, 0.12, 0.38, 0.64, 0.88, 1], DENSE["bag"], s))
            out.append(sewn("%s_flap_%s" % (w, t), parts["%s_flap_%s" % (w, t)], ("c0", "c1", "r0", "r1"), dict(c0=0.42, c1=0.42, r0=0.40, r1=0.42), [0, 0.35, 0.75, 1],
                            [0, 0.10, 0.30, 0.5, 0.70, 0.90, 1], DENSE["flap"], s))
        out.append(sewn("strap_" + t, parts["strap_" + t], ("c0", "c1", "r1"), 0.36, [0, 0.025, 0.07, 0.15, 0.26, 0.42, 0.59, 0.76, 0.90, 1], [0, 0.25, 0.5, 1], DENSE["strap"], s))
        axis = parts["cuff_axis_" + t]
        L = parts["tab_" + t]
        c = axis[0] + ((L - axis[0]) @ axis[1])[..., None] * axis[1]
        out.append(sewn("cuff_tab_" + t, L, ("c0", "c1", "r1"), 0.40, [0, 0.22, 0.44, 0.66, 0.86, 1], [0, 0.5, 1], DENSE["tab"], s, flip=sign_out(refine(L, 2), refine(c, 2))))
        for w in ("strap", "tab"):
            P = parts["button_%s_%s" % (w, t)]
            n0 = unit(P[0, 0] - P[-1].mean(0))
            flip = 1 if np.nanmean((grid_normals(P)[1:4] * n0).sum(-1)) > 0 else -1
            n = grid_normals(np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1), flip)[:, 3:-3]      # its columns run round
            n[0] = n0
            out.append(Piece({"strap": "button_strap_", "tab": "cuff_button_"}[w] + t, "button", P, n, None, [0, 5, 8], np.linspace(0, 32, 13), side=s, disc=n0, K=1, flip=flip, dense=1.5))
    return out


def inner(parts):
    """Inside of the collar, undershirt."""
    out = []
    P = refine(parts["stand"], 2)
    flip = -sign_out(P, spine(P))                                    # its inside is what one sees
    nr, nw = P.shape[:2]
    out.append(Piece("stand", "cotton", P, grid_normals(P, flip), None, np.linspace(0, nr - 1, 19), [0, 0.5 * (nw - 1), nw - 1], side=0, K=2, flip=flip, dense=DENSE["stand"], inside=True))
    P = refine(parts["shirt_front"], 2)
    flip = sign_out(P, spine(P))
    nr, nw = P.shape[:2]
    out.append(Piece("shirt_front", "shirt", P, grid_normals(P, flip), None, np.linspace(0, nr - 1, 9), np.linspace(0, nw - 1, 9), side=0, K=2, flip=flip, dense=DENSE["shirt"]))
    P = refine(parts["rib"], 2)
    flip = sign_out(P, spine(P))
    nr, nw = P.shape[:2]
    out.append(Piece("shirt_rib", "shirt", P, grid_normals(P, flip), None, [0, 2, 6, 8], np.linspace(0, nw - 1, 21), side=0, K=2, flip=flip, dense=DENSE["rib"]))
    return out


def beneath(p, q, margin):
    """Like `under`, but cloth that ends below q is hidden right to its end: the two fronts meet under the strip."""
    v, t = suit.triangles_of(q)
    ok = p.use & np.isfinite(p.P).all(-1) & np.isfinite(p.n).all(-1)
    hit = np.zeros(p.use.shape, bool)
    hit[ok] = suit.cast(p.P[ok], p.n[ok], v, t, 2.6) < 2.6
    size = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=k), axis=-1)) for k in (0, 1)]
    return ok & (distance_transform_edt(hit | ~ok, sampling=size) > margin)


def build(d, parts):
    from suit_drape import smoothed
    J, X = d["jacket"], d["laid"]
    calm = smoothed(J, X, CALM)
    M = calm + RELIEF * (X - calm)
    J.normals_whole = [suit.cloth_normals(J, Y, ("low", "front", "back", "sleeve")) for Y in (X, M)]
    body, on = trunk(J, X, M), small(parts)
    top = [p for p in on if p.kind == "cotton" and not p.name.startswith("cuff")]
    for p in body:
        p.pocket = np.zeros_like(p.hide)
        p.deep = beneath(p, next(q for q in top if q.name == "band"), 1.0)
        p.lip = np.zeros_like(p.hide)                                # beside the seam of the sleeve the cloth rises, just where the strap goes down into it
        for q in top:
            if q.name.startswith("strap") and p.side in (0, q.side):
                p.lip |= beneath(p, q, 0.4)
        for q in top:                                                # each by itself: between two of them one can look in
            if p.side == 0 or q.side in (0, p.side):
                k = under(p, [q], 1.2 if q.name == "collar" else 0.7)
                p.hide |= k
                p.pocket |= k & q.name.startswith(("chest", "skirt", "collar"))
    by = {p.name: p for p in on}
    for t in "lr":
        for w in ("chest", "skirt"):
            p = by["%s_bag_%s" % (w, t)]
            p.hide |= under(p, [by["%s_flap_%s" % (w, t)]], 0.9)
    by["band"].hide |= under(by["band"], [by["collar"]], 0.9)
    for t in "lr":
        by["strap_" + t].hide |= under(by["strap_" + t], [by["collar"]], 1.0)
    mesh_trunk(J, M, body, on)
    arms = [sleeve(J, X, M, s, t) for s, t in ((1, "l"), (-1, "r"))]
    for p in arms:
        p.hide |= under(p, [by["cuff_tab_" + p.name[-1]]], 0.3)
    out = body + arms + on + inner(parts)
    game = trousers.thinned({s: parts["trousers_" + t] for s, t in ((1, "l"), (-1, "r"))}, TROUSER_TRIANGLES)
    for s, tag in ((1, "l"), (-1, "r")):
        P, n, *low = parts["trousers_" + tag]
        for name, use in trousers.parts(P.shape[:2]).items():
            out.append(Piece("trousers_%s_%s" % (name, tag), "cotton", P, n, use, side=s, K=1, flip=-s, dense=TROUSER_DENSITY[name], mesh=low, free=game[s, name]))
    return out


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    parts = pickle.load(open(WORK + "/parts.pkl", "rb"))
    out = build(d, parts)
    pickle.dump(out, open(WORK + "/pieces.pkl", "wb"))
    print("%d pieces" % len(out))
    for p in out:
        n = len(p.free[1]) if hasattr(p, "free") else len(p.game()[2]) * 2
        print("  %-16s %-7s fine %4d x %-4d %5d triangles%s" % (p.name, p.kind, *p.P.shape[:2], n, ", %d of them hidden" % (~p.show).sum() if hasattr(p, "show") else ""))


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
