"""The closed tunic's textures: the western tunic's step with a stand collar, shoulder boards, piping and stars. Step 6.

The masks' red is the tunic's cloth, blue the liner; green and alpha hold everything with a colour of its own, each stripe of their
patterns another one (dyes.py). A board is cloth of the branch's colour with gold lace over it, which leaves its edge and two stripes free.
"""
import sys

import numpy as np

from base import common
from boards import plate
from form import BREAK_Y, BUTTONS
from suit_parts import ORDER, R_FRONT, R_SMALL

common(globals(), of="officer_west", lines=[
    ("from suit_parts import POCKET, R_FRONT, R_SMALL, TAB\n", ""),
    ("common(globals(), DART=DART, lines=[\n", "common(globals(), lines=[\n    (\"legwork(P)\\n    rng\", \"legwork(P)\\n    sidepiping(P)\\n    rng\"),\n"),
    ('"    mask = np.c_[P.wool * (1 - P.cord), tie, shirt, trim]  ', '"    mask = np.c_[P.wool, P.second, shirt, trim]  '),
    ('np.where(button | tab, 1.0, np.where(wool, P.trim, 0.0))', 'np.where(button, 1.0, np.where(wool, P.trim, 0.0))'),
    ("self.wide, self.cord = np.zeros(len(tx.t)), np.zeros((len(tx.t), 3)), np.zeros(len(tx.t)), np.zeros(len(tx.t))\n",
     "self.wide, self.cord = np.zeros(len(tx.t)), np.zeros((len(tx.t), 3)), np.zeros(len(tx.t)), np.zeros(len(tx.t))\n"
     "        self.second = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith((\"strap\", \"trousers\"))]).astype(float)      # the green slot\n")])
from soviet_paint import MEDALS, cord, redstar, sidepiping, starred, turned_cuff      # noqa: E402,F401  (after it: the western file has medals of its own)


lighted = shading                                                    # noqa: F821


def shading(tx, pieces):
    """The collar goes on under the fronts, and where their edges meet in front a few millimetres of that come to light. They get a soft shadow,
    three quarters of the light just above them, or a black notch shows there."""
    out = lighted(tx, pieces)
    i = [p.name for p in pieces].index("collar")
    p, m = pieces[i], np.nonzero(tx.piece == i)[0]
    r, c = tx.rc[m].T
    cm = 0.2 * (r - p.r0 - (p.core[0] - 1) / 1.174)                  # below the lowest line that is meant to be seen, cm
    seen = np.abs(cm + 0.95) < 0.12
    like = m[seen][cKDTree(c[seen][:, None]).query(c[:, None])[1]]   # noqa: F821
    k = smooth(-0.90, -0.50, cm) * smooth(5.0, 3.5, np.abs(tx.P[m, 0])) * (tx.P[m, 2] < 0)      # noqa: F821
    out[:, m] += k * np.maximum(0.75 * out[:, like] - out[:, m], 0)
    return out


def tailor(P, J):
    """Seams, stitching, piping, boards and metal of the tunic."""
    h = J.h
    nf, ns, nl, nu, na = h.nf * K, h.ns * K, h.nl * K, h.nu * K, h.na * K      # noqa: F821
    for tag, s in (("l", 1), ("r", -1)):
        f = P.sheet["front_" + tag]
        r0, c0, up = f.p.r0, f.p.c0, f.p.up
        P.groove(f, along([r0, up], c0 + nf + ns))                   # noqa: F821
        P.groove(f, np.r_[along(up, [c0 + nf + ns, c0 + nf], 40), along([up, up + nu], c0 + nf, 60)], 0.11, 0.07, 0.5)      # noqa: F821
        P.groove(f, along(up + nu, [c0, c0 + nf]), 0.10, 0.05, 0.3)      # noqa: F821
        P.groove(f, along([up, up - 0.35 * nl, r0], [c0 + nf + 0.42 * ns, c0 + nf + 0.30 * ns, c0 + nf + 0.22 * ns]), 0.09, 0.045, 0.30)      # noqa: F821
        edge = f.p.P[:, c0, 1]
        P.rim(f, along([float(np.interp(BREAK_Y, edge[r0:up + 3 * 20], np.arange(r0, up + 3 * 20))), r0], c0, 120), 0.6, 0.6)      # noqa: F821
        P.groove(f, np.array([f.at_xyz(x * s, y) for x, y in DART]), 0.08, 0.045, 0.30)      # noqa: F821  (the suit's: within half a cm of form.DART)
        d, u, _ = f.line(along(r0, [c0, c0 + nf + ns], 120))         # noqa: F821
        P.h[f.m] += 0.018 * smooth(4.6, 3.6, d)                      # noqa: F821
    f = P.sheet["front_l"]
    for y in BUTTONS:
        buttonhole(P, f, f.at_xyz(-0.3, y), f.at_xyz(1.90, y - 0.04))      # noqa: F821
    b = P.sheet["back"]
    r0, up, wide = b.p.r0, b.p.up, b.p.P.shape[1] - 1
    mid = wide / 2
    for side in (0, wide):
        P.groove(b, along([r0, up], side))                           # noqa: F821
    P.groove(b, along([r0 + 0.30 * nl, up + nu], mid), 0.09, 0.05, 0.32)      # noqa: F821
    d, u, sd = b.line(along([r0, r0 + 0.30 * nl], mid - 1.2 * K))    # noqa: F821
    low = b.r < r0 + 0.30 * nl                                       # vent: the left half laps over the right
    P.h[b.m] += 0.10 * smooth(-0.10, 0.10, np.where(sd > 0, d, -d)) * smooth(9.0, 0.0, np.where(sd > 0, d, 0)) * (u > 0) * low      # noqa: F821
    P.dark[b.m] += 0.55 * bump(d, 0.14) * low                        # noqa: F821
    d, u, _ = b.line(along(r0, [0, wide], 120))                      # noqa: F821
    P.h[b.m] += 0.018 * smooth(4.6, 3.6, d)                          # noqa: F821
    for tag in "lr":
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        d, u, _ = v.line(along(0, [0, W], 160))                      # noqa: F821  (armhole: the sleeve's head swells over the seam)
        P.h[v.m] += -0.07 * bump(d, 0.13) + 0.05 * bump(d - 0.9, 0.7)      # noqa: F821
        P.dark[v.m] += 0.5 * bump(d, 0.14)                           # noqa: F821
        P.groove(v, along([0, na], 0), 0.09, 0.045, 0.28)            # noqa: F821
        P.groove(v, along([0, na], W), 0.09, 0.045, 0.28)            # noqa: F821
        turned_cuff(P, v)
    # collar: piped along its upper edge and both ends, sewn to the coat below
    s = P.sheet["collar"]
    e, p = edges(s), s.p                                             # noqa: F821
    line = np.r_[e["first"][::-1], e["top"], e["last"]]
    d, on = cord(P, s, line, 0.14, 0.09, 0.32)
    beyond = (s.r < p.r0) | (s.c < p.c0) | (s.c > p.c0 + p.core[1] - 1)
    P.second[s.m] = np.maximum(on, beyond & (d < 0.20))
    P.stitches(s, line, 0.55)
    foot = p.r0 + (p.core[0] - 1) / 1.174                            # what lies below is inside the coat
    P.groove(s, along(foot, [p.c0, p.c0 + p.core[1] - 1], 160), 0.10, 0.05, 0.45)      # noqa: F821
    for tag in "lr":
        s = P.sheet["pflap_" + tag]
        e = edges(s)                                                 # noqa: F821
        P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.6)
        P.groove(s, e["top"], 0.10, 0.05, 0.42)
        c, r = s.p.c0 + (s.p.core[1] - 1) / 2, lambda q: s.p.r0 + q * (s.p.core[0] - 1)
        buttonhole(P, s, (r(0.55), c), (r(0.93), c), 0.10)           # noqa: F821
        plate(P, P.sheet["strap_" + tag])
        for name in ("button_flap_", "button_strap_"):
            starred(P, P.sheet[name + tag], R_SMALL)
    for i in range(len(BUTTONS)):
        starred(P, P.sheet["button_%d" % i], R_FRONT)
    medals(P, P.sheet["ribbons_0"], ("LBBS", "WKKG", "OTMV"))        # noqa: F821
    redstar(P, P.sheet["order_r"], ORDER[2])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)      # noqa: F821
