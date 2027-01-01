"""The three-piece suit's jacket laid on the standing figure, over the waistcoat (vest.py). Nothing holds its open fronts: they hang from the shoulders.
What folds it has come from its wearer, who crosses his arms, lifts one hand to his hat and lets both down again. Step 1."""
import pickle
from types import SimpleNamespace

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

import vest
from form import border
from garment import common

common(globals(), PAD=0.72, SAG=(0.30, 5.0), lines=[
    ("    sc -= ~es * rnd * 0.13 * np.exp(-((but / 7.0) ** 2)) * fore       # the closed button pulls\n", ""),
    ("        q = bump(X0[e][..., 1], BUTTON_Y, 1.2)\n", "        q = 0 * X0[e][..., 1]\n"),
    ("    near = np.exp(-(np.minimum(way, way[-1] - way) / 6.0) ** 2)\n", "    near = 0 * way\n")])
_body_under, VESTED = body_under, [False]                            # noqa: F821
OFF_VEST = 0.45                                                      # so far the jacket keeps off the waistcoat


def body_under(M, *shrunk):
    """The body, and what the jacket is worn over besides where that is asked for."""
    V, T, arm = _body_under(M, *shrunk)
    if VESTED[0]:
        v, t = vest.solid()
        V, T, arm = np.r_[V, v], np.r_[T, t + len(V)], np.r_[arm, np.zeros(len(t))]
    return V, T, arm


def over_vest(J, X, gap=OFF_VEST):
    """The jacket raised where the waistcoat comes closer than `gap`."""
    VESTED[0] = True
    X = lift(J, X, matrices(**FLEX), np.full(J.count, gap))          # noqa: F821
    VESTED[0] = False
    return X


def squared(X, s, at=(20.9, 141.3, -1.2), out=(0.45, 0.22), over=3.4):
    """The end of the shoulder built out to a soft corner, the same on trunk and sleeves: with crossed arms it is else as round as a ball.
    at: where; out: cm outwards and up; over: how far it reaches."""
    k = np.exp(-(np.linalg.norm((X - np.multiply(at, [s, 1, 1])) * [1, 1, 0.7], axis=-1, keepdims=True) / over) ** 2)
    return X + k * np.array([out[0] * s, out[1], 0])


def trunk_folds(J, X, ease=0.045, end=0.15, bend_=25.0, give=0.3, keep=0.5, pull=1.5, waist_=0.05, cross=0.3, hat_=1.0, canvas_=1.0, soft=0.55, rim=4.0):
    """The trunk after its wearer has crossed his arms half, lifted one hand to his hat and let both down again. Shares of the cloth: ease, more length
    all over; waist_, along at the waist. end: so much of the crossed arms is left at last; cross, hat_: how far he goes; canvas_: how much stiffer the
    chest is; rim: the fronts' edges, canvas and facing behind them, stay straight, and so many cm beside them the folds begin."""
    import bend
    import gamemesh
    gamemesh.armhole(J, X)
    x, y, z = X.T
    W = gamemesh.evened(gamemesh.weights(X, SimpleNamespace(name="front", side=0)), X)
    rest, crossed, hat = matrices(**FLEX), bend.in_game("idle8_1"), bend.in_game("hattop_idle")      # noqa: F821
    way = [(0, rest), (0.20, rest + cross * (crossed - rest)), (0.38, rest + cross * (crossed - rest)), (0.58, hat_ * hat + (1 - hat_) * rest), (0.70, hat_ * hat + (1 - hat_) * rest), (0.90, rest + end * (crossed - rest)), (1, rest + end * (crossed - rest))]
    # held: at the neck, along the shoulders and the armholes, and along the fronts' edges
    hole = np.concatenate([X[np.asarray(J.hole[s])] for s in (1, -1)])
    far = cKDTree(hole).query(X)[0]
    front = z < -3
    edge = step(1 - (np.abs(x) - border(y)) / rim) * front           # noqa: F821
    held = np.maximum.reduce([step((y - 136) / 5), step((1.6 - far) / 1.6), 0.35 * edge])      # noqa: F821
    free = gap_to_skin(J, X)
    lo, hi = -np.clip(free - 0.4, 0.05, 0.9), np.full(len(X), 1.3)
    waist = np.exp(-((y - 104) / 13) ** 2)
    long = (ease * (0.25 + waist) * step((136 - y) / 10) + waist_ * np.exp(-((y - 106) / 9) ** 2)) * (1 - 0.8 * edge)      # noqa: F821
    canvas = 1 + canvas_ * front * step((y - 98) / 10) * step((14 - np.abs(x)) / 5) + 2 * edge      # noqa: F821
    d = bend.worn_trunk(J, X, way, held, (lo, hi), W, (0.4 * ease * waist, long), FLEX, bend=bend_, stiff=canvas, give=give, keep=keep, pull=pull, soft=soft) - X      # noqa: F821
    # nothing holds an open front at the waist: what arms and hat left there were level waves, and stripes aslant down to the hem. Where they crossed the
    # drawn folds each crossing was a dark cloud. It fades in round the side: cut off there it tore the cloth down the whole side seam
    d = d * (1 - 0.8 * edge[:, None]) * (1 - step((-3 - z) / 6) * step((26 - np.abs(x)) / 7) * (0.85 * step((126 - y) / 9) + 0.10 * step((100 - y) / 12)))[:, None]      # noqa: F821
    return X + unbanded(J, X, d)


def unbanded(J, X, d, at=(112, 140), wide=3.2):
    """The worn trunk's offsets d without the creases that run level from armhole to armhole: crossed arms pull the back taut there like a band, and
    what was left of it was one straight line. at: between these heights the back is evened out up and down, and
    past the blades too: half of the crease that the raised right arm leaves at 130 cm on the left stood there as a line; wide: over so many cm."""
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
    """How far skin or waistcoat lie under every point of the trunk."""
    from clay import normals
    from form import quads, triangles
    from occlusion import cast
    VESTED[0] = True
    V, T, _ = body_under(matrices(**FLEX))                           # noqa: F821
    VESTED[0] = False
    n = np.zeros_like(X)
    for s in (1, -1):
        t = triangles(np.concatenate([quads(J.g[s][k]) for k in ("low", "front", "back")]))
        n += normals(X, t if s > 0 else t[:, ::-1])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return cast(X + 0.02 * n, -n, V, T, 6.0)


def main():
    import sleeves
    J = clear(cut())                                                 # noqa: F821
    J.X = over_vest(J, J.X, OFF_VEST + 0.15)
    p, g = lay(J)                                                    # noqa: F821
    p = open_folds(J, p)                                             # noqa: F821
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    ball = np.exp(-(((x - 18) / 4) ** 2 + ((y - 139.8) / 4) ** 2 + ((z + 7) / 4) ** 2))      # the shoulder comes forward here when the arms do
    gap = 0.45 + 0.40 * step((y - 128) / 8) + 1.35 * ball + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (x > 19)      # noqa: F821
    p = padded(lift(J, p, matrices(**FLEX), gap))                    # noqa: F821
    unworn = over_vest(J, tailored(J, p, *SAG))                      # noqa: F821
    laid = over_vest(J, trunk_folds(J, unworn), OFF_VEST - 0.1)
    for s in (1, -1):
        laid = squared(laid, s)
        low = np.asarray(J.g[s]["low"])                              # a pressed hem falls straight
        laid[low[:3]] = J.X[low[:3]] + laid[low[3]] - J.X[low[3]]
    folded, plain = sleeves.squared_off(J, p)
    pickle.dump(dict(jacket=J, laid=laid, unworn=unworn, design=g, first=p, sleeves=folded, plain=plain), open(WORK + "/jacket.pkl", "wb"))      # noqa: F821


if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
