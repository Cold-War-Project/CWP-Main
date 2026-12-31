"""What is sewn on the open tunic of 1969 and worn under it: the western tunic's lapels, collar, lower pockets, shirt and tie; the closed
tunic's stiff shoulder boards; slanting collar tabs, ribbon bars, one order on the right breast, buttons. No breast pockets. Step 2.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure, as in the common file.
"""
import pickle
import sys

import numpy as np

from base import common
from form import BUTTONS
from officer_parts import dome, star

common(globals(), of="officer_west")
from boards import SHORTER, STAR, board, on_board                    # noqa: E402
BUTTON, STARS = 0.865, ((0.255, 1.05), (0.255, -1.05), (0.56, 0.0))  # on the board, share of its length (after it: the western straps have stars too)
RIBBONS, RIBBON_END, RIBBON_FOOT = (4, 4, 3, 3), 16.3, 124.6         # bars of 2.4 x 0.9 cm
R_FRONT, R_SMALL = 1.12, 0.74                                        # radius of the front buttons, of those on the boards
# Collar tab: width; its outer side from the collar's outer edge; where its middle line begins and ends, from the collar's corner up along
# that edge; how much further down it reaches for each cm away from the edge
TAB = 2.60, 0.48, 0.0, 6.2, 0.70
EMBLEM = 4.75, 0.66                                                  # on it: how far along, radius
HIGH = 0.20                                                          # over the cloth: at half of that the collar came through it on lean and heavy men
ORDER = 10.4, 126.6, 1.75                                            # a red star with a silver middle, on the right: place, radius


def tab(C, rows=33, across=17):
    """The tab on one end of the collar, a parallelogram whose long sides follow the collar's outer edge; the place of its emblem and the
    way out of the cloth there. The collar's own rows are no guide for its ends: in front they follow the collar's front edge, which goes on
    from the outer one with hardly a turn, and the tab looked like a dagger."""
    from scipy.interpolate import LinearNDInterpolator
    wide, gap, first, last, slant = TAB
    S, N = patch(C, 1.8, 5.8)                                        # noqa: F821
    t, w = np.meshgrid(np.linspace(0, 9.5, 77), np.linspace(0, 5.8, 59), indexing="ij")
    P, M = S(t, w), unit(N(t, w))
    c = P[24, 20]                                                    # the collar's end laid flat round here
    up = unit(M[np.linalg.norm(P - c, axis=-1) < 2.5].mean(0))
    along = P[40, 0] - P[8, 0]
    along = unit(along - (along @ up) * up)
    flat = lambda q: np.stack([(q - c) @ along, (q - c) @ np.cross(up, along)], -1)      # noqa: E731
    F, edge = flat(P), flat(P[:, 0])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]
    edge = np.stack([np.polyval(np.polyfit(s, edge[:, i], 3), s) for i in (0, 1)], 1)
    way = unit(np.gradient(edge, s, axis=0))
    into = np.stack([-way[:, 1], way[:, 0]], -1)
    into *= np.sign(into[20] @ (F[20, 30] - edge[20]))
    lift = LinearNDInterpolator(F.reshape(-1, 2), np.c_[P.reshape(-1, 3), M.reshape(-1, 3)])

    def on(T, W):
        k = T - slant * (W - gap - wide / 2)
        foot, on_, aside = (np.stack([np.interp(k, s, a[:, i]) for i in (0, 1)], -1) for a in (edge, way, into))
        q = lift(foot + np.minimum(k, 0)[..., None] * on_ + W[..., None] * aside)      # below the corner the edge goes on straight
        if not np.isfinite(q).all():
            raise SystemExit("the tab reaches over the collar's edge")
        return q[..., :3], unit(q[..., 3:])

    Q, n = on(*np.meshgrid(np.linspace(first, last, rows), gap + wide * np.linspace(0, 1, across), indexing="ij"))
    b, up = (a[0] for a in on(np.array([EMBLEM[0]]), np.array([gap + wide / 2])))
    print("tab: %.2f cm long" % np.linalg.norm(np.diff(Q[:, across // 2], axis=0), axis=1).sum())
    return Q + n * HIGH, b + up * (HIGH - 0.02), up


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    parts = {}
    for s, t in ((1, "l"), (-1, "r")):
        sk, chest = jacket_skin(d, s), Chest(d, s)                   # noqa: F821
        parts["lapel_" + t], parts["collar_" + t] = lapel_and_collar(d, s)      # noqa: F821
        parts["flap_" + t] = flap(d, s, sk)                          # noqa: F821
        parts["shirt_collar_" + t], parts["cuff_" + t] = shirt_collar(s), cuff(d, s)      # noqa: F821
        parts["strap_" + t] = plate = board(sk, s, SHORTER)
        c, n, way = on_board(plate, BUTTON, 0.0, s, SHORTER)
        parts["button_strap_" + t] = dome(c, n, R_SMALL, 0.32)
        for i, (u, across) in enumerate(STARS):
            c, n, way = on_board(plate, u, across, s, SHORTER)
            parts["star_%d_%s" % (i, t)] = star(c + 0.02 * n, n, way, STAR, 0.30)
        parts["tab_" + t], c, n = tab(parts["collar_" + t])
        parts["button_tab_" + t] = dome(c, n, EMBLEM[1], 0.20)
        if s > 0:
            parts.update(ribbons(chest, wide=2.4, high=0.9))         # noqa: F821
            for i, y in enumerate(BUTTONS):
                c = sk.drop(np.array([0.0]), np.array([y]))
                m = sk.height(c)[1]
                parts["button_%d" % i] = dome(c[0] + m[0] * 0.06, m[0], R_FRONT, 0.44)
        else:
            P, m = chest.place(np.array([ORDER[0]]), np.array([ORDER[1]]))
            parts["order_r"] = star(P[0] + m[0] * 0.05, m[0], (0, 1.0, 0), ORDER[2], 0.34)
    middle = (parts["collar_l"][-1] + parts["collar_r"][-1]) / 2     # the two halves of the collar are one piece of cloth
    parts["collar_l"], parts["collar_r"] = (blend_row(parts["collar_" + t], -1, middle, 14) for t in "lr")      # noqa: F821
    a, b = np.linalg.norm(NOTCH - GORGE), np.linalg.norm(POINT - NOTCH)      # noqa: F821
    parts["marks"] = (tuple(GORGE), float(a / (a + b)), tuple(POINT))      # noqa: F821
    parts["shirt_front"], parts["stand"] = shirt_front(d), stand_band()      # noqa: F821
    parts["tie_blade"], parts["tie_knot"] = tie_blade(), tie_knot()  # noqa: F821
    store = WORK + "/parts.pkl"                                      # noqa: F821
    if "again" in sys.argv:                                          # same jacket: the trousers of the last run still fit under it
        last = pickle.load(open(store, "rb"))
        legs = {t: last["trousers_" + t] for t in "lr"}
    else:
        legs = trouser_legs(d)                                       # noqa: F821
    parts.update({"trousers_" + t: leg for t, leg in legs.items()})
    pickle.dump(parts, open(store, "wb"))


if __name__ == "__main__":
    main()
