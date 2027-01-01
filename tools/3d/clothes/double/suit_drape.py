"""The double-breasted jacket laid on the standing figure. Two rows of buttons hold it, so the pull runs level from button to button and
out to the sides. Afterwards both fronts are made one surface where they lie one over the other, and only then parted by the cloth's
thickness: each folded for itself, they came through each other. Step 1."""
import pickle
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import LinearNDInterpolator, RectBivariateSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

from form import BUTTONS, covered
from garment import common

PULL = 0.045                                                         # by how much the closed rows shorten the cloth round them
OVER, UNDER = 0.16, 0.42                                             # where they overlap the left front lies so far above their common surface, the right one so far below
CHEST = 0.75                                                         # the share of the cut in it
FADE = 5.0                                                           # and so many cm past the other one's border that has died away

common(globals(), PAD=0.95, SAG=(0.30, 5.0), lines=[
    ("    but = np.sqrt(x ** 2 + ((y - BUTTON_Y) / 1.0) ** 2)\n",
     "    but = np.hypot(np.maximum(x - BUTTONS['fast'][0], 0), np.minimum(abs(y - BUTTONS['fast'][1]), abs(y - BUTTONS['low'][1])))\n"),
    ("    sc -= ~es * rnd * 0.13 * np.exp(-((but / 7.0) ** 2)) * fore       # the closed button pulls\n",
     "    sc -= ~es * rnd * PULL * np.exp(-((but / 6.0) ** 2)) * fore\n"),
    # held at the four buttons of the two rows, not along a whole edge
    ('        e = J.g[s]["low"][:, :4]\n        q = bump(X0[e][..., 1], BUTTON_Y, 1.2)\n',
     '        e = J.g[s]["low"][:, :26]\n'
     '        q = sum(bump(X0[e][..., 1], at, 1.5) * bump(np.abs(X0[e][..., 0]), out, 1.8) for out, at in (BUTTONS["fast"], BUTTONS["low"]))\n'),
    ("    near = np.exp(-(np.minimum(way, way[-1] - way) / 6.0) ** 2)\n", "    near = 0 * way\n")])


def one_front(J, X, cell=0.3, chest=CHEST):
    """X with both fronts on one surface where they overlap, the mean of the two, and parted there: the left one over the right one. On the
    chest that surface is mostly the cut itself: two layers of canvas do not sink in at the breast bone."""
    X = X.copy()
    x, y = np.arange(-16, 16 + cell / 2, cell), np.arange(67, 140, cell)
    U, V = np.meshgrid(x, y)
    own, sure, at = {}, {}, {}
    for s in (1, -1):
        g = np.r_[J.g[s]["low"][:, :J.h.nf + 6], np.c_[J.g[s]["front"][1:], np.repeat(J.g[s]["front"][1:, -1:], 5, 1)]]
        at[s] = np.unique(g)
        P, D = X[at[s]], J.X[at[s]]
        k = chest * step((P[:, 1] - 110) / 8) * step((138 - P[:, 1]) / 8) * step((14 - P[:, 0] * s) / 6)      # noqa: F821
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
    Z = gaussian_filter(Z[tuple(near)], 0.9 / cell, mode="nearest")
    both = RectBivariateSpline(y, x, Z)
    for s, high in ((1, OVER), (-1, -UNDER)):
        P = X[at[s]]
        k = step((covered(P[:, 0] * s, P[:, 1]) + FADE) / FADE) * (P[:, 2] < 0)      # noqa: F821
        P[:, 2] += (both.ev(P[:, 1], P[:, 0]) - P[:, 2]) * k
        n = np.stack([both.ev(P[:, 1], P[:, 0], dy=1), both.ev(P[:, 1], P[:, 0], dx=1), -np.ones(len(P))], 1)
        X[at[s]] = P + n / np.linalg.norm(n, axis=1, keepdims=True) * (high * k)[:, None]
    return X


def squared(X, s, at=(21.7, 141.8, -1.0), out=(0.75, 0.30), over=3.6):
    """The end of the shoulder built out to a corner, the same on trunk and sleeves: with crossed arms it is else as round as a ball.
    at: where; out: cm outwards and up; over: how far it reaches."""
    k = np.exp(-(np.linalg.norm((X - np.multiply(at, [s, 1, 1])) * [1, 1, 0.7], axis=-1, keepdims=True) / over) ** 2)
    return X + k * np.array([out[0] * s, out[1], 0])


def trunk_folds(J, X, ease=0.04, end=0.15, bend_=25.0, give=0.3, keep=0.5, pull=1.5, amp=1.0, tight=0.06, waist_=0.05, cross=0.3, hat_=1.0, canvas_=1.0, panel=0.05, soft=0.55, dents=0.3):
    """The trunk after its wearer has crossed his arms half, lifted one hand to his hat and let both down again. Shares of the cloth: ease, more length all
    over; waist_, along at the waist; tight, less round it, which makes the buttons pull. end: so much of the crossed arms is left at last;
    cross, hat_: how far he goes; canvas_: how much stiffer the chest is; panel: how firmly the buttoned panel stays flat."""
    import bend
    import gamemesh
    gamemesh.armhole(J, X)
    x, y, z = X.T
    W = gamemesh.evened(gamemesh.skirt(gamemesh.weights(X, SimpleNamespace(name="front", side=0)), X), X)
    rest, crossed, hat = matrices(**FLEX), bend.in_game("idle8_1"), bend.in_game("hattop_idle")      # noqa: F821
    way = [(0, rest), (0.20, rest + cross * (crossed - rest)), (0.38, rest + cross * (crossed - rest)), (0.58, hat_ * hat + (1 - hat_) * rest), (0.70, hat_ * hat + (1 - hat_) * rest), (0.90, rest + end * (crossed - rest)), (1, rest + end * (crossed - rest))]
    # held: at the neck, along the shoulders and the armholes, at the buttons, along the front's roll
    hole = np.concatenate([X[np.asarray(J.hole[s])] for s in (1, -1)])
    far = cKDTree(hole).query(X)[0]
    but = np.min([np.hypot(np.abs(x) - a, y - b) for a, b in (BUTTONS["fast"], BUTTONS["low"])], 0)
    front = z < -5
    inner = covered(np.where(front, np.abs(x), 99), y)               # past the other front's border
    flat = step((11.5 - np.abs(x)) / 5) * step((y - 78) / 14) * step((124 - y) / 12) * front      # noqa: F821  two layers, buttoned on each other, do not fold
    held = np.maximum.reduce([step((y - 136) / 5), step((1.6 - far) / 1.6), 0.5 * step((3.5 - but) / 3.0) * front, panel * flat])      # noqa: F821
    free = gap_to_skin(J, X)
    lo, hi = -np.clip(free - 0.4, 0.05, 0.9), np.full(len(X), 1.3)
    waist = np.exp(-((y - 104) / 13) ** 2)
    long = ease * (0.25 + waist) * step((136 - y) / 10) + waist_ * np.exp(-((y - 106) / 9) ** 2)      # noqa: F821
    long *= 1 - flat
    canvas = 1 + canvas_ * front * step((y - 98) / 10) * step((14 - np.abs(x)) / 5)      # noqa: F821
    d = bend.worn_trunk(J, X, way, held, (lo, hi), W, (0.4 * ease * waist - tight * np.exp(-((y - 102) / 9) ** 2) * (1 - flat), long), FLEX, bend=bend_, stiff=canvas, give=give, keep=keep, pull=pull, soft=soft) - X      # noqa: F821
    # round the buttons the crossed arms leave short level dents in the front: most of them goes, and folds.py draws the pull there
    d *= (1 - (1 - dents) * front * step((np.abs(x) - 7) / 3) * step((y - 94) / 8) * step((122 - y) / 7))[:, None]      # noqa: F821
    return X + amp * unbanded(J, X, d)


def unbanded(J, X, d, at=(112, 134), wide=3.2):
    """The worn trunk's offsets d without the creases that run level from armhole to armhole: crossed arms pull the back taut there like a band, and
    what was left of it was one straight line. at: between these heights the back is evened out up and down; wide: over so many cm."""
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
        laid = squared(laid, s)
        low = np.asarray(J.g[s]["low"])                              # a pressed hem falls straight
        laid[low[:3]] = J.X[low[:3]] + laid[low[3]] - J.X[low[3]]
    low = np.unique(J.g[-1]["low"])                                  # the right front is cut a little shorter where the left one covers it, or its hem looked out below
    x, y, z = laid[low].T
    laid[low, 1] += 1.3 * step((covered(-x, y) + 0.2) / 2.2) * step((79 - y) / 10) * (z < 0)      # noqa: F821
    folded, plain = sleeves.squared_off(J, p)
    pickle.dump(dict(jacket=J, laid=laid, unworn=unworn, design=g, first=p, sleeves=folded, plain=plain), open(WORK + "/jacket.pkl", "wb"))      # noqa: F821


if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
