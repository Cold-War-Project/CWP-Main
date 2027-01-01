"""The safari jacket laid on the standing figure: it hangs loose, closed by four buttons, and is held along the neck line, where the collar will be
sewn on. Then its wearer moves (bend.py), and cotton keeps what creased. Step 1."""
import pickle
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import LinearNDInterpolator, RectBivariateSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

from form import BUTTONS, covered
from garment import common

PULL = 0.020, 0.026, 0.032, 0.022                                    # by how much each button shortens the cloth round it, from the top
OVER, UNDER = 0.16, 0.40                                             # where they overlap the left front lies so far above their common surface, the right one so far below
FADE = 5.0                                                           # so many cm past the other one's border that has died away

common(globals(), PAD=0.05, SAG=(0.50, 3.0), lines=[
    ("    but = np.sqrt(x ** 2 + ((y - BUTTON_Y) / 1.0) ** 2)\n", ""),
    ("    sc -= ~es * rnd * 0.13 * np.exp(-((but / 7.0) ** 2)) * fore       # the closed button pulls\n",
     "    for at, much in zip(BUTTONS, PULL):\n        sc -= ~es * rnd * much * np.exp(-(x ** 2 + (y - at) ** 2) / 25.0) * fore\n"),
    ("0.050 * bump(y, 106, 8) * rear + 0.045 * bump(y, 108, 9) * bump(x, 16, 5) + 0.022 * bump(y, 112, 10) * fore",
     "0.030 * bump(y, 106, 8) * rear + 0.032 * bump(y, 107, 9) * bump(x, 16, 5) + 0.010 * bump(y, 110, 10) * fore"),
    ("q = bump(X0[e][..., 1], BUTTON_Y, 1.2)", "q = sum(bump(X0[e][..., 1], at, 1.2) for at in BUTTONS)")])


def cut():
    """The design surface, smoothed; both halves. The cloth between chest and neck line is left to find its form. (From the Zhongshan suit.)"""
    h = Half()                                                       # noqa: F821
    y = h.X[:, 1]
    w = np.full(h.count, 0.012)
    top = np.unique(h.front[:, :-1])
    w[top] *= 10 ** (-3 * step((y[top] - 131) / 7))                  # noqa: F821
    w[h.hole] = 1.0
    w[h.front[-1]] = 3.0
    w[h.sleeve[1:]] = 0.01
    w[h.sleeve[-3:]] = 0.2
    w[h.low[:, 0]] = 0.3
    w[h.front[:, 0]] = 1000.0
    w[h.back[-1, h.nf + 1:]] = 10.0
    return Jacket(h, h.fair(h.X, w))                                 # noqa: F821


def one_front(J, X, cell=0.3, chest=0.5):
    """X with both fronts on one surface where they overlap, the mean of the two, and parted there: the left one over the right one. Each folded for
    itself, they came through each other. On the chest that surface is partly the cut itself: two layers do not sink in at the breast
    bone. (From the double-breasted suit.)"""
    X = X.copy()
    x, y = np.arange(-16, 16 + cell / 2, cell), np.arange(68, 142, cell)
    U, V = np.meshgrid(x, y)
    own, sure, at = {}, {}, {}
    for s in (1, -1):
        g = np.r_[J.g[s]["low"][:, :J.h.nf], J.g[s]["front"][1:, :J.h.nf]]
        at[s] = np.unique(g)
        P, D = X[at[s]], J.X[at[s]]
        k = chest * step((P[:, 1] - 110) / 8) * step((138 - P[:, 1]) / 8) * step((12 - P[:, 0] * s) / 7)      # noqa: F821
        P = P + (D - P) * k[:, None]
        X[at[s]] = P
        own[s] = LinearNDInterpolator(P[:, :2], P[:, 2])(np.stack([U, V], -1))
        hem = X[g[0]][np.argsort(X[g[0], 0])]                        # below the hem that spans hollows of the outline with long triangles: the hem curled in there
        own[s][V < np.interp(U, hem[:, 0], hem[:, 1]) + 0.3] = np.nan
        ok = np.isfinite(own[s])
        sure[s] = np.where(ok, step((distance_transform_edt(ok) * cell + 0.01) / 6.0) + 1e-3, 0)      # noqa: F821  (less near its own border)
    w = sure[1] + sure[-1]
    Z = np.where(w > 0, (np.nan_to_num(own[1]) * sure[1] + np.nan_to_num(own[-1]) * sure[-1]) / np.maximum(w, 1e-9), np.nan)
    _, near = distance_transform_edt(~np.isfinite(Z), return_indices=True)
    Z = gaussian_filter(Z[tuple(near)], 0.6 / cell, mode="nearest")
    both = RectBivariateSpline(y, x, Z)
    for s, high in ((1, OVER), (-1, -UNDER)):
        P = X[at[s]]
        k = step((covered(P[:, 0] * s, P[:, 1]) + FADE) / FADE) * (P[:, 2] < 0) * step((141 - P[:, 1]) / 4)      # noqa: F821
        P[:, 2] += (both.ev(P[:, 1], P[:, 0]) - P[:, 2]) * k
        n = np.stack([both.ev(P[:, 1], P[:, 0], dy=1), both.ev(P[:, 1], P[:, 0], dx=1), -np.ones(len(P))], 1)
        X[at[s]] = P + n / np.linalg.norm(n, axis=1, keepdims=True) * (high * k)[:, None]
    return X


def trunk_folds(J, X, ease=0.045, end=0.15, bend_=14.0, give=0.28, keep=0.55, pull=1.5, tight=0.02, waist_=0.05, cross=0.3, soft=0.45, dents=0.45):
    """The trunk after its wearer has crossed his arms half, lifted one hand to his hat and let both down again. Shares of the cloth: ease, more length
    all over; waist_, along at the waist; tight, less round it. end: so much of the crossed arms is left at last; cross: how far he goes.
    (From the double-breasted suit, for cloth half as stiff.)"""
    import bend
    import gamemesh
    gamemesh.armhole(J, X)
    x, y, z = X.T
    W = gamemesh.evened(gamemesh.skirt(gamemesh.weights(X, SimpleNamespace(name="front", side=0)), X), X)
    rest, crossed, hat = matrices(**FLEX), bend.in_game("idle8_1"), bend.in_game("hattop_idle")      # noqa: F821
    half, last = rest + cross * (crossed - rest), rest + end * (crossed - rest)
    way = [(0, rest), (0.20, half), (0.38, half), (0.58, hat), (0.70, hat), (0.90, last), (1, last)]
    hole = np.concatenate([X[np.asarray(J.hole[s])] for s in (1, -1)])
    far = cKDTree(hole).query(X)[0]
    but = np.min([np.hypot(x, y - b) for b in BUTTONS], 0)
    front = z < -5
    flat = step((4.6 - np.abs(x)) / 3) * step((y - 80) / 12) * step((136 - y) / 5) * front      # noqa: F821  two layers, buttoned on each other, fold less
    held = np.maximum.reduce([step((y - 135) / 5), step((1.6 - far) / 1.6), 0.5 * step((3.0 - but) / 2.5) * front, 0.05 * flat])      # noqa: F821
    free = gap_to_skin(J, X)
    lo, hi = -np.clip(free - 0.4, 0.05, 0.9), np.full(len(X), 1.3)
    waist = np.exp(-((y - 105) / 13) ** 2)
    long = ease * (0.25 + waist) * step((136 - y) / 10) + waist_ * np.exp(-((y - 107) / 9) ** 2)      # noqa: F821
    long *= 1 - 0.8 * flat
    d = bend.worn_trunk(J, X, way, held, (lo, hi), W, (0.4 * ease * waist - tight * np.exp(-((y - 103) / 9) ** 2) * (1 - flat), long), FLEX,      # noqa: F821
                        bend=bend_, stiff=1 + 0.8 * flat, give=give, keep=keep, pull=pull, soft=soft) - X
    d *= (1 - (1 - dents) * front * step((11 - np.abs(x)) / 4) * step((y - 92) / 8) * step((128 - y) / 7))[:, None]      # noqa: F821
    return X + unbanded(J, X, d)


def unbanded(J, X, d, at=(112, 134), wide=3.2):
    """The worn trunk's offsets d without the creases that run level from armhole to armhole: crossed arms pull the back taut there like a band, and
    what was left of it was one straight line. at: between these heights the back is evened out up and down; wide: over so many cm.
    (From the double-breasted suit.)"""
    d, k = d.copy(), J.h.nf + J.h.ns
    a, b = (np.r_[J.g[s]["low"][:, k:], J.g[s]["back"][1:]] for s in (1, -1))
    g = np.c_[a, b[:, -2::-1]]                                       # the whole back, from side seam or armhole to the other one
    y = X[g][..., 1]
    cell = np.linalg.norm(np.diff(X[g], axis=0), axis=2).mean()
    soft = gaussian_filter(d[g], (wide / cell, 0.8 / cell, 0), mode="nearest")
    across = 1 - np.abs(np.linspace(-1, 1, g.shape[1]))
    m = step((y - at[0]) / 7) * step((at[1] - y) / 6) * step((across - 0.06) / 0.25)      # noqa: F821
    d[g] += (soft - d[g]) * m[..., None]
    return d


def gap_to_skin(J, X):
    """How far the skin lies under every point of the trunk."""
    from clay import normals
    from form import quads, triangles
    from occlusion import cast
    V, T, _ = body_under(matrices(**FLEX))                           # noqa: F821
    n = np.zeros_like(X)
    for s in (1, -1):
        t = triangles(np.concatenate([quads(J.g[s][k]) for k in ("low", "front", "back")]))
        n += normals(X, t if s > 0 else t[:, ::-1])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return cast(X + 0.02 * n, -n, V, T, 6.0)


def main():
    import sleeves
    J = clear(cut())                                                 # noqa: F821
    p, g = lay(J)                                                    # noqa: F821
    p = open_folds(J, p)                                             # noqa: F821
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    ball = np.exp(-(((x - 18) / 4) ** 2 + ((y - 139.8) / 4) ** 2 + ((z + 7) / 4) ** 2))      # the shoulder comes forward here when the arms do
    gap = 0.45 + 0.40 * step((y - 128) / 8) + 0.95 * ball + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (x > 19)      # noqa: F821
    p = padded(lift(J, p, matrices(**FLEX), gap))                    # noqa: F821
    unworn = one_front(J, tailored(J, p, *SAG))                      # noqa: F821
    laid = one_front(J, trunk_folds(J, unworn), chest=0)
    for s in (1, -1):
        low = np.asarray(J.g[s]["low"])                              # a pressed hem falls straight
        laid[low[:3]] = J.X[low[:3]] + laid[low[3]] - J.X[low[3]]
    low = np.unique(J.g[-1]["low"])                                  # the right front is cut a little shorter where the left one covers it, or its hem looked out below
    x, y, z = laid[low].T
    laid[low, 1] += 1.3 * step((covered(-x, y) + 1.4) / 2.0) * step((80 - y) / 8) * (z < 0)      # noqa: F821
    folded, plain = sleeves.both(J, p)
    pickle.dump(dict(jacket=J, laid=laid, unworn=unworn, design=g, first=p, sleeves=folded, plain=plain), open(WORK + "/jacket.pkl", "wb"))      # noqa: F821


if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
