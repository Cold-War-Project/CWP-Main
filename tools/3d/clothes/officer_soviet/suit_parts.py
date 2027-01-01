"""What is sewn on the closed tunic: the stand collar with its white liner, stiff shoulder boards with stripes and stars, the flaps of the
two inset breast pockets, ribbon bars, buttons. Step 2; with `again` the trousers of the last run are kept.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure, as in the common file.
"""
import pickle
import sys

import numpy as np

from base import common
from form import BUTTONS, TURN
from officer_parts import dome, star

common(globals(), of="officer_west", POCKET=(4.7, 127.2, 11.4, 14.6, 3.5), PFLAP=(4.9, 1.2, 0.0))
from boards import BUTTON, STAR, STARS, board, on_board              # noqa: E402  (after it: the western straps have stars too)
RIBBONS, RIBBON_END, RIBBON_FOOT = (4, 4, 4), 16.0, 128.5            # bars of 2.4 x 0.9 cm
R_FRONT, R_SMALL = 1.12, 0.74                                        # radius of the front buttons, of those on flaps and boards
# The collar's upper edge, from the middle in front to the middle behind; its foot is the neck line of the cloth as it lies.
CREST = [(0.0, 147.0, -11.55), (3.1, 147.6, -10.7), (5.75, 149.3, -7.3), (6.95, 150.8, -2.9), (6.3, 151.3, 0.6), (3.7, 151.2, 2.8), (0, 151.1, 3.5)]
DEEP, ROUND = 0.75, 0.55                                             # how far it goes on below its foot, inside the coat; radius of its front corners
LINER = 0.24                                                         # how far the white liner looks out above it
ORDER = 9.6, 131.6, 1.6                                              # a red star with a silver middle over the right pocket: place, radius


def neck_line(d, s, n=241):
    """Where the collar is sewn on, on one side: from the middle in front round to the middle behind."""
    J, X = d["jacket"], d["laid"]
    p = np.r_[X[J.g[s]["front"][TURN:, 0]], X[J.g[s]["back"][-1, J.h.nf + 1:]]] * [s, 1, 1]
    k = np.argmax(p[:, 0] > 0)
    a = p[k - 1] + (p[k] - p[k - 1]) * (0 - p[k - 1, 0]) / (p[k, 0] - p[k - 1, 0])
    return to_centre(np.r_[a[None], p[k:]], n)                       # noqa: F821


def collar(d, rows=13, half=97):
    """The stand collar in one piece: rows from its upper edge down to its foot and a little further, inside the coat; columns from
    the end at the wearer's left round the back to the other end."""
    left, right = neck_line(d, 1, half), neck_line(d, -1, half)
    both = (left + right) / 2                                        # in the middle one front lies on the other, the collar between them
    k = step((1.7 - both[:, :1]) / 1.3) * (both[:, 2:] < 0)          # noqa: F821
    top = to_centre(CREST, half)                                     # noqa: F821
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=1))]
    top[:, 1] -= ROUND - np.sqrt(np.clip(ROUND ** 2 - np.clip(ROUND - run, 0, None) ** 2, 0, None))
    out = []
    for foot, s in ((left, 1), (right, -1)):
        foot = foot + (both - foot) * k
        away = unit((foot - [0, 0, -3.5]) * [1, 0, 1])               # noqa: F821
        foot = foot - away * 0.26
        w = np.r_[np.linspace(0, 1, rows - 3), 1 + np.linspace(0, DEEP, 4)[1:] / 4.3][:, None, None]
        P = top * (1 - w) + foot * w + away * 0.10 * np.sin(np.pi * np.clip(w, 0, 1)) - away * 0.5 * np.clip(w - 1, 0, None)
        ends = np.interp(run, [0, 1.5], [0.13, 0])[None, :]          # the ends meet with their turned edges
        P[..., 0] += ends
        out.append(P * [s, 1, 1])
    return np.concatenate([out[0], out[1][:, -2::-1]], 1)


def liner(d, half=97):
    """The strip of white linen inside the collar: rows from behind the collar's upper edge over it and down inside, then on to the
    neck, so that one does not look down into the coat. A closed ring, its seam in front."""
    top = to_centre(CREST, half)                                     # noqa: F821
    foot = (neck_line(d, 1, half) + neck_line(d, -1, half)) / 2
    up = unit(top - foot)                                            # noqa: F821
    into = -unit((top - [0, 0, -3.5]) * [1, 0, 1])                   # noqa: F821
    line = [(0.47, -0.9), (0.44, -0.3), (0.38, LINER - 0.10), (0.42, LINER), (0.50, LINER), (0.56, LINER - 0.12), (0.62, -0.6), (0.66, -1.4), (0.70, -2.2), (1.5, -2.75), (3.4, -3.0)]
    P = np.stack([top + into * a + up * b for a, b in line])
    P[-1] = P[-2] + (P[-1] - P[-2]) * np.clip(np.linalg.norm((P[-2] - [0, 0, -3.5]) * [1, 0, 1], axis=1) / 5.4, 0.6, 1)[:, None]
    ring = np.concatenate([P, P[:, -2::-1] * [-1, 1, 1]], 1)
    return ring


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    parts = dict(collar=collar(d), liner=liner(d))
    for s, t in ((1, "l"), (-1, "r")):
        sk, chest = jacket_skin(d, s), Chest(d, s)                   # noqa: F821
        parts["pflap_" + t] = flap = pocket_flap(chest)              # noqa: F821
        parts["strap_" + t] = plate = board(sk, s)
        c, n, _ = middle_of(flap, 0.80, 0.5)                         # noqa: F821
        parts["button_flap_" + t] = dome(c, n * (-1 if n[2] > 0 else 1), R_SMALL, 0.32)
        c, n, way = on_board(plate, BUTTON, 0.0, s)
        parts["button_strap_" + t] = dome(c, n, R_SMALL, 0.32)
        for i, (u, across) in enumerate(STARS):
            c, n, way = on_board(plate, u, across, s)
            parts["star_%d_%s" % (i, t)] = star(c + 0.02 * n, n, way, STAR, 0.30)
        if s > 0:
            parts.update(ribbons(chest, wide=2.4, high=0.9))         # noqa: F821
            for i, y in enumerate(BUTTONS):
                c = sk.drop(np.array([0.0]), np.array([y]))
                m = sk.height(c)[1]
                parts["button_%d" % i] = dome(c[0] + m[0] * 0.06, m[0], R_FRONT, 0.44)
        else:
            P, m = chest.place(np.array([ORDER[0]]), np.array([ORDER[1]]))
            parts["order_r"] = star(P[0] + m[0] * 0.05, m[0], (0, 1.0, 0), ORDER[2], 0.34)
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
