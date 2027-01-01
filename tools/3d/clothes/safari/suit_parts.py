"""What is sewn on the safari jacket: the broad open collar in one piece with the small lapels that the opened fronts make, and the strip of cloth inside
it; four patch pockets with their flaps; eight plain buttons. Step 2; with `again` the trousers of the last run are kept.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure, as in the common file.
"""
import pickle
import sys

import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d

from form import BUTTONS, EDGE_X, TURN, covered
from garment import common

common(globals())

# The collar on one side. Its fold: from the break up along the V close to the seam, then (these points) beside the neck and round behind it.
FOLD = [(6.3, 145.9, -7.7), (7.05, 148.1, -3.7), (6.7, 149.6, -0.1), (4.9, 150.45, 2.25), (2.55, 150.8, 3.25), (0, 150.9, 3.55)]
# What is turned over ends in the lapel's tip, the notch and the collar's point (front view), and from there runs over the shoulder to the middle
# behind. The lapel's lower edge goes from the break to its tip.
LAPEL, NOTCH, POINT = (8.3, 138.5), (6.6, 140.8), (11.4, 137.7)
OUTER = [(12.9, 141.8, -8.6), (13.2, 145.0, -3.8), (12.0, 146.6, 0.9), (9.0, 146.7, 4.6), (4.8, 146.1, 6.9), (0, 145.8, 7.6)]
AT = 10.8, 14.4                                                       # cm up the fold from which the notch and the point are cut
ROWS = 15, 21, 66                                                    # fine rows: lapel, collar's front edge, from its point to the middle behind
ROUND = 0.16                                                         # how much the corners are rounded

# Pockets. The bag: its inner upper corner (cm round from the centre front, height), width, height, radius of the lower corners, how much
# it widens downwards on each side, how far it stands off at its edges and how much more in its middle. The flap: how far it begins above
# the bag's mouth, stands over at each side, how high it is at the sides, and the radius of its corners.
BREAST = dict(at=(5.3, 127.7), wide=11.4, high=14.3, round=1.7, spread=0.0, off=(0.30, 0.34), flap=(0.9, 0.20, 4.0, 0.7))
SIDE = dict(at=(6.5, 95.0), wide=16.2, high=18.9, round=2.0, spread=0.5, off=(0.75, 1.0), flap=(1.0, 0.25, 5.9, 1.3))
TILT = 0.018                                                         # the side pockets hang a little lower towards the back
PEAK = 1.45, 0.42                                                    # the breast flap's edge comes to a blunt point in the middle: how far down, and how much the corners hang
R_FRONT, R_SMALL = 1.05, 0.82                                        # radius of the front buttons, of those on the flaps
AT_FLAP = dict(breast=0.65, side=0.70)                               # where on the flap's middle line its button sits: cloth all round it


# ---------------------------------------------------------------- places on the cloth
class Front:
    """Places on one front by cm round from the centre front, and height."""

    def __init__(self, d, s):
        self.s, self.skin = s, jacket_skin(d, s)                     # noqa: F821
        self.low = self.table(d, np.arange(72.0, 124.6, 0.5), 27.5)
        x, y = np.linspace(-1.5, 18.5, 201), np.arange(108, 136.1, 0.5)      # the chest: as one sees it from the front
        X, Y = np.meshgrid(x, y)
        Z = self.skin.drop(X.ravel() * s, Y.ravel())[:, 2].reshape(X.shape)
        a = np.c_[np.zeros(len(y)), np.cumsum(np.hypot(np.diff(X, axis=1), np.diff(Z, axis=1)), 1)]
        a -= np.array([np.interp(0, x, r) for r in a])[:, None]
        self.high = self.even(y, a, X, Z, 19.0)

    @staticmethod
    def even(y, a, X, Z, far):
        t = np.linspace(-1.2, far, 203)
        return [RectBivariateSpline(y, t, np.array([np.interp(t, r, q) for r, q in zip(a, Q)]), kx=3, ky=3, s=0.02) for Q in (X, Z)]

    def table(self, d, y, far):
        g = refine(d["laid"][d["jacket"].g[self.s]["low"]], 2)       # noqa: F821
        X, Z = (np.stack([np.interp(y, g[:, j, 1], g[:, j, k]) for j in range(g.shape[1])], 1) for k in (0, 2))
        X = X * self.s
        a = np.c_[np.zeros(len(y)), np.cumsum(np.hypot(np.diff(X, axis=1), np.diff(Z, axis=1)), 1)]
        a -= np.array([np.interp(0, x[:40], r[:40]) for x, r in zip(X, a)])[:, None]
        return self.even(y, a, X, Z, far)

    def place(self, a, y):
        """Points of the cloth and the way out of it."""
        a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float))
        x, z = self.low if y.mean() < 108 else self.high
        P = np.stack([x(y, a, grid=False) * self.s, y, z(y, a, grid=False)], -1)
        return P, self.skin.height(P.reshape(-1, 3))[1].reshape(P.shape)


def laid(P, n, gap, skin, least=0.14, stiff=0.12, edge=4.0, rounds=3):
    """Cloth lying `gap` over the points P of the tunic, stiff enough to bridge its small folds, and never in it (as on the field jacket)."""
    w = np.array(np.broadcast_to(np.asarray(stiff, float), P.shape[:2]))
    w[0] = w[-1] = w[:, 0] = w[:, -1] = edge
    T = P + n * np.broadcast_to(gap, P.shape[:2])[..., None]
    f = Fair(P, w)                                                   # noqa: F821
    for _ in range(rounds):
        Q = f(T)
        h, m = skin.height(Q.reshape(-1, 3))
        T = T + m.reshape(P.shape) * gaussian_filter(np.maximum(least - h, 0).reshape(P.shape[:2]), 1.0)[..., None] * 1.5
    h, m = skin.height(Q.reshape(-1, 3))
    return Q + (m * np.maximum(least - h, 0)[:, None]).reshape(P.shape)


# ---------------------------------------------------------------- pockets
def rounded(low, high, r):
    """How far a side draws in towards a lower corner of radius r."""
    return np.where(low > high - r, r - np.sqrt(np.clip(r * r - (low - high + r) ** 2, 0, None)), 0)


def down(high, r, n):
    """Shares of a height at which the rows lie: even ones, and round a lower corner of radius r even steps along its arc."""
    return np.r_[np.linspace(0, 1 - r / high, n), 1 - r / high * (1 - np.sin(np.linspace(0, np.pi / 2, 9)[1:]))]


def full(k, U, V):
    """How far a bag stands off the tunic, at shares U, V of its width and height: at its edges by the thickness of its seams, less at its
    mouth, where the flap goes over it, most in the middle of its lower half."""
    rim, more = k["off"]
    U, V = np.clip(U, 0, 1), np.clip(V, 0, 1)
    drag = 1 + 0.24 * np.sin(2 * np.pi * (1.35 * U + 0.60 * V - 0.12))      # it never hangs quite flat
    return rim * (0.3 + 0.7 * step(V * k["high"] / 1.6)) + more * drag * (1 - np.abs(2 * U - 1) ** 2.6) * np.sin(np.pi * V ** 1.4) ** 0.8      # noqa: F821


def bag(front, k):
    """A patch pocket: rows down from its mouth, columns towards the arm."""
    (a0, y0), wide, high = k["at"], k["wide"], k["high"]
    V, U = np.meshgrid(down(high, k["round"], 40), np.linspace(0, 1, 61), indexing="ij")
    ins, more = rounded(V * high, high, k["round"]), k["spread"] * V
    A = a0 - more + ins + U * (wide + 2 * more - 2 * ins)
    P, n = front.place(A, y0 - V * high - TILT * (A - a0) * (k is SIDE))
    return laid(P, n, full(k, U, V), front.skin)


def flap(front, k):
    """Its flap: rows down from its seam, columns towards the arm. On the breast the lower edge swings up from the corners and down to a
    point like a bracket, below it is straight."""
    (a0, y0), wide, (over, beside, side, r) = k["at"], k["wide"], k["flap"]
    V, U = np.meshgrid(down(side, r, 20), np.linspace(-1, 1, 65), indexing="ij")
    u = np.abs(U)
    long = side + (PEAK[0] * np.exp(-(u / 0.36) ** 1.6) + PEAK[1] * step((u - 0.45) / 0.45) if k is BREAST else 0.22 * (1 - u ** 2))      # noqa: F821
    low = V * long
    A = a0 + wide / 2 + U * (wide / 2 + beside - rounded(low, long, r))
    P, n = front.place(A, y0 + over - low - TILT * (A - a0) * (k is SIDE))
    v = low - over                                                   # cm below the bag's mouth
    under = gaussian_filter(np.where(v > 0, full(k, (A - a0) / wide, np.maximum(v, 0) / k["high"]), 0), (1.5, 1.0), mode="nearest")
    gap = 0.20 + 0.10 * step(low / 0.8) + under * step((v + 0.8) / 1.0) + 0.16 * V + 0.12 * V ** 3 * u ** 4      # noqa: F821
    return laid(P, n, gap, front.skin, least=0.18, stiff=0.5)


def sewn_on(c, n, r, thick, lift, into=0.20):
    """A button, its lower rim in the cloth: where that bends under it, one saw between the two and in at the button's back."""
    P = button(c + n * lift, n, r, thick)                            # noqa: F821
    P[-1] -= n * (lift + into)
    return P


def on_middle(P, share):
    """A point on a flap's middle line, and the way out of it there."""
    j = P.shape[1] // 2
    i = int(round(share * (len(P) - 1)))
    n = grid_normals(P)[i, j]                                        # noqa: F821
    return P[i, j], n * (-1 if n[2] > 0 else 1)


# ---------------------------------------------------------------- the collar
def neck_line(d, s, n=241):
    """Where the collar is sewn on, on one side: from the break up the V, round to the middle behind."""
    J, X = d["jacket"], d["laid"]
    return to_centre(np.r_[X[J.g[s]["front"][TURN:, 0]], X[J.g[s]["back"][-1, J.h.nf + 1:]]] * [s, 1, 1], n)      # noqa: F821


def far(a):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]


def at_arc(a, cm):
    L = far(a)
    return np.stack([np.interp(cm, L, a[:, i]) for i in range(3)], -1)


def crest_of(d, s, on, n=481):
    """The fold of one side, as on the wearer's left: it leaves the front's edge at the break and stands off the cloth by the thickness of a roll."""
    line = neck_line(d, s)
    cm = far(line)
    front = line[(line[:, 1] < 144.6) & (line[:, 2] < -7)][::6]
    _, m = on.height(front)
    rise = np.interp(np.arange(len(front)), [0, 0.25 * len(front), len(front)], [0.20, 0.45, 0.62])
    return to_centre(np.r_[front + m * rise[:, None], FOLD], n)      # noqa: F821


def half_collar(d, s, across):
    """One half of what is turned over: rows from the lapel's lower edge up and round to the middle behind, columns from the fold to the edge.
    On the right side the lapel's beginning lies flatter, because the left front goes over it."""
    a = jacket_skin(d, s)                                            # noqa: F821
    b = jacket_skin(d, -s)                                           # noqa: F821
    far_side = (b.p[:, 2] > 0) & (b.p[:, 0] * s < 0)                 # behind, past the middle
    m = np.array([s, 1.0, 1.0])
    on = Skin(np.r_[a.p, b.p[far_side]] * m, np.r_[a.n, b.n[far_side]] * m)      # noqa: F821
    crest = crest_of(d, s, on)
    r0, r1, r2 = ROWS
    total = far(crest)[-1]
    fold = at_arc(crest, np.r_[np.linspace(0, AT[0], r0 + 1), np.linspace(AT[0], AT[1], r1 + 1)[1:], AT[1] + (total - AT[1]) * np.linspace(0, 1, r2 + 1)[1:]])
    flat = on.press(on.drop(*np.array([LAPEL, NOTCH, POINT]).T), 0.34)
    back = to_centre(np.r_[flat[2:], on.press(np.array(OUTER), 0.36)], 400)      # noqa: F821
    edge = np.r_[flat[0] + (flat[1] - flat[0]) * np.linspace(0, 1, r0 + 1)[:, None], flat[1] + (flat[2] - flat[1]) * np.linspace(0, 1, r1 + 1)[1:, None],
                 at_arc(back, far(back)[-1] * np.linspace(0, 1, r2 + 1)[1:])]
    cm = far(edge)                                                   # the corners a little round
    k = np.exp(-0.5 * ((cm[:, None] - cm[None]) / ROUND) ** 2) * np.gradient(cm)
    edge[1:-1] = (k @ edge / k.sum(1, keepdims=True))[1:-1]
    edge = on.press(edge, 0.32, lift_only=True)
    edge[-1, 0] = fold[-1, 0] = 0
    P = lay_leaf(on, fold, edge, across, 0.34, 0.30, reach=1.3, rounds=8)      # noqa: F821
    w = np.linspace(0, 1, across)
    P += (edge - P[:, -1])[:, None] * step((w - 0.45) / 0.55)[None, :, None]      # fairing had drawn the notch together
    n = grid_normals(P)                                              # noqa: F821
    n = n * np.sign((n * (P - [0, 146, -4])).sum())
    up = np.r_[np.linspace(0.3, 1, r0 + r1 + 1), np.ones(r2)]
    P = P + n * (0.15 * np.sin(np.pi * w ** 0.8) * up[:, None])[..., None]      # pressed cloth over a light canvas, but not ironed flat
    if s < 0:
        h, m_ = on.height(P.reshape(-1, 3))
        k = step((covered(P[..., 0], P[..., 1]) + 1.0) / 1.2)        # noqa: F821
        P -= m_.reshape(P.shape) * (k * np.maximum(h.reshape(k.shape) - 0.13, 0))[..., None]
    return P * m


def collar(d, across=25):
    """The whole collar: rows from the end at the wearer's left round the back to the other end, columns from the fold to the edge."""
    a, b = half_collar(d, 1, across), half_collar(d, -1, across)
    k = np.arange(len(a))                                            # behind, both halves are one piece and alike
    f = step((k - (len(a) - 30)) / 26)[:, None, None]                # noqa: F821
    mean = (a + b * [-1, 1, 1]) / 2
    a, b = a + (mean - a) * f, b + (mean * [-1, 1, 1] - b) * f
    return np.r_[a, b[-2::-1]]


def inner(d, half=121, below=3.2):
    """The strip inside the collar: from behind the fold down and in to the skin, or one would look down between jacket and chest. It begins and ends a
    little below the break, behind the closed front. Its last line lies under the skin and goes with that (gamemesh.py)."""
    from gameview import HEAD
    from occlusion import cast
    from stand import HEAD_AT
    from suit_drape import FLEX, body_under, matrices
    V, T, _ = body_under(matrices(**FLEX))
    V, T = np.r_[V, HEAD.p + HEAD_AT], np.r_[T, HEAD.tri + len(V)]
    J, X, out = d["jacket"], d["laid"], []
    for s in (1, -1):
        m = np.array([s, 1.0, 1.0])
        a = jacket_skin(d, s)                                        # noqa: F821
        on = Skin(a.p * m, a.n * m)                                  # noqa: F821
        edge = X[np.r_[J.g[s]["low"][-8:-1, 0], J.g[s]["front"][:TURN, 0]]] * m
        top = crest_of(d, s, on)
        low = edge[edge[:, 1] > top[0, 1] - below]
        line = np.r_[low + on.height(low)[1] * 0.1, top[4:]]
        L = far(line)
        line = at_arc(line, np.linspace(0, L[-1], half))
        line[-1, 0] = 0
        k = np.arange(half)
        _, n = on.height(line)
        round_ = unit((line - [0, 0, -3.5]) * [1, 0, 1])             # noqa: F821
        f = step((line[:, 1] - 142.5) / 4)[:, None]                  # noqa: F821  off the chest like the cloth, beside the neck level
        into = -unit(n * (1 - f) + round_ * f)                       # noqa: F821
        into = unit(np.stack([gaussian_filter1d(into[:, i], 4, mode="nearest") for i in range(3)], 1))      # noqa: F821
        up = step((line[:, 1] - 144) / 4)[:, None]                     # noqa: F821  behind the neck close under the fold: one sees in there when he bends
        start = line + into * (0.22 - 0.09 * up) - [0, 1, 0] * (0.24 - 0.19 * up)
        way = unit(into - np.array([0, 1.0, 0]) * np.interp(line[:, 1], [136, 142, 147, 150], [0.55, 0.75, 1.3, 1.9])[:, None])      # noqa: F821
        g = cast(start, way, V, T, 9.0)
        ok = g < 8.9
        g = np.minimum(g, np.interp(line[:, 1], [135, 138], [1.6, 9]))      # below the break nobody sees it
        g = gaussian_filter1d(np.interp(k, k[ok], g[ok]), 3, mode="nearest")
        print("  the strip inside the collar, %s: %.1f to %.1f cm to the skin" % ("left" if s > 0 else "right", g.min(), g.max()))
        rows = [start + way * (g * t + deep)[:, None] for t, deep in ((0, 0), (0.25, 0), (0.5, 0), (0.75, 0), (1, 0), (1, 0.45), (1, 0.9))]
        out.append(np.stack(rows) * m)
    a, b = out
    a[:, -1] = b[:, -1] = (a[:, -1] + b[:, -1]) / 2
    return np.concatenate([a, b[:, -2::-1]], 1)


def throat(deep=2.0):
    """A patch 2 cm under the skin of the throat, where the meshes of body and head meet. The game lets the body age twice as much as the head, and
    so on old men a slit opens there, a hair wide; with something of the colour of shaded skin behind it nobody sees it, without it the background showed."""
    from gameview import HEAD
    from occlusion import cast
    from stand import HEAD_AT
    from suit_drape import FLEX, body_under, matrices
    V, T, _ = body_under(matrices(**FLEX))
    V, T = np.r_[V, HEAD.p + HEAD_AT], np.r_[T, HEAD.tri + len(V)]
    x, y = np.meshgrid(np.linspace(-5.4, 5.4, 9), [138.6, 139.7, 140.8, 141.9])
    P, way = np.stack([x, y, np.full(x.shape, -25.0)], -1), np.array([0.0, 0.0, 1.0])
    far_ = cast(P.reshape(-1, 3), np.broadcast_to(way, (x.size, 3)), V, T, 40.0).reshape(x.shape)
    return P + way * (gaussian_filter1d(far_, 0.7, axis=0, mode="nearest") + deep)[..., None]


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    parts = dict(collar=collar(d), inner=inner(d), throat=throat())
    for s, t in ((1, "l"), (-1, "r")):
        front = Front(d, s)
        for kind, name in ((BREAST, "breast"), (SIDE, "side")):
            parts["bag_%s_%s" % (name, t)] = bag(front, kind)
            parts["flap_%s_%s" % (name, t)] = P = flap(front, kind)
            c, n = on_middle(P, AT_FLAP[name])
            parts["button_%s_%s" % (name, t)] = sewn_on(c, n, R_SMALL, 0.30, 0.05)
        if s > 0:
            for i, y in enumerate(BUTTONS):
                c = front.skin.drop(np.array([0.0]), np.array([y]))
                n = front.skin.height(c)[1]
                parts["button_%d" % i] = sewn_on(c[0], n[0], R_FRONT, 0.36, 0.08)
    store = WORK + "/parts.pkl"                                      # noqa: F821
    if "again" in sys.argv:                                          # same tunic: the trousers of the last run still fit under it
        last = pickle.load(open(store, "rb"))
        legs = {t: last["trousers_" + t] for t in "lr"}
    else:
        legs = trouser_legs(d)                                       # noqa: F821
    parts.update({"trousers_" + t: leg for t, leg in legs.items()})
    pickle.dump(parts, open(store, "wb"))


if __name__ == "__main__":
    main()
