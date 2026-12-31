"""The open tunic's textures: the western tunic's step without breast pockets and lapel badges, with the closed tunic's boards, piping and
stars, with collar tabs edged in gold, and with the parade's gold belt. Step 6. (The masks' slots: officer_soviet/dyes.py)
"""
import sys

import numpy as np

from base import common
from belt import BUCKLE
from boards import plate
from form import DART
from patches import RELIEF, Apart
from suit_parts import ORDER

common(globals(), of="officer_west", DARTS=DART, lines=[
    ("from suit_parts import POCKET, R_FRONT, R_SMALL, TAB\n", "from suit_parts import EMBLEM, R_FRONT, R_SMALL\n"),
    ("common(globals(), lines=[\n", "common(globals(), lines=[\n    (\"legwork(P)\\n    rng\", \"legwork(P)\\n    sidepiping(P)\\n    rng\"),\n    %r,\n" % (RELIEF,)),
    ('"    mask = np.c_[P.wool * (1 - P.cord), tie, shirt, trim]  ', '"    mask = np.c_[P.wool, np.maximum(tie, P.second), shirt, trim]  '),
    ('np.where(button | tab, 1.0, np.where(wool, P.trim, 0.0))', 'np.where(button, 1.0, np.where(wool | tab, P.trim, 0.0))'),
    ("self.wide, self.cord = np.zeros(len(tx.t)), np.zeros((len(tx.t), 3)), np.zeros(len(tx.t)), np.zeros(len(tx.t))\n",
     "self.wide, self.cord = np.zeros(len(tx.t)), np.zeros((len(tx.t), 3)), np.zeros(len(tx.t)), np.zeros(len(tx.t))\n"
     "        self.second = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith((\"strap\", \"tab\", \"trousers\"))]).astype(float)      # the green slot\n"),
    (("        # the braid round the cuff", "        d, u, _ = v.line(along(na, [0, W], 100))\n"), "        turned_cuff(P, v)\n"),
    ('        crest(P, P.sheet["badge_" + tag], 0.95)\n', ""),
    (("        # breast pocket: stitched down twice", "        # shoulder strap\n"), ""),
    (('        P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.45)\n', "    for i in range(len(BUTTONS)):\n"),
     '        plate(P, s)\n        starred(P, P.sheet["button_strap_" + tag], R_SMALL)\n        starred(P, P.sheet["button_tab_" + tag], EMBLEM[1])\n'),
    ('        bird(P, P.sheet["button_%d" % i], R_FRONT)\n', '        starred(P, P.sheet["button_%d" % i], R_FRONT)\n    redstar(P, P.sheet["order_r"], ORDER[2])\n'),
    ('("abc", "dhe"))', '("LBBS", "WKKG"))'), ('("fg", "ij"))', '("OTM", "VFP"))'),
    # every cloth has tabs, but only the parade cloths wear the belt: its shade must not stay on the coat
    (r'laps(tx, names, kind, V, T, coarse, out)\n    out = laps(tx, names, kind, V, T, coarse, out, (\"collar\",), (\"tab_\", \"button_tab_\"), much=1)      # most cloths have no tabs',
     r'laps(tx, names, kind, V, T, coarse, out, (\"front_l\", \"front_r\", \"back\", \"flap_l\", \"flap_r\", \"button_1\", \"button_2\", \"button_3\"), (\"belt\", \"buckle\"), much=1, aside=(\"sleeve\", \"cuff\"))\n'
     r'    out = laps(tx, names, kind, V, T, coarse, out, above=(\"front_l\", \"lapel_l\", \"button_\", \"belt\", \"buckle\"), aside=(\"sleeve\", \"cuff\"))')])
from soviet_paint import MEDALS, five, from_front, outline, redstar, sidepiping, starred, turned_cuff      # noqa: E402,F401  (after it: the western file has medals of its own)
western_tailor = tailor                                              # noqa: F821


class Texels(Apart, Texels):                                         # noqa: F821
    pass


def tab(P, s):
    """The slanting tab on the collar: cloth of the branch's colour inside an edge of gold cord."""
    e = edges(s)                                                     # noqa: F821
    d = np.minimum.reduce([s.line(e[k])[0] for k in ("first", "last", "top", "bottom")])
    p = s.p
    inside = (s.r > p.r0) & (s.r < p.r0 + p.core[0] - 1) & (s.c > p.c0) & (s.c < p.c0 + p.core[1] - 1)
    d = np.where(inside, d, 0.0)
    P.trim[s.m] = gold = smooth(0.24, 0.19, d)                       # noqa: F821
    P.h[s.m] += 0.05 * np.sqrt(np.clip(1 - ((d - 0.11) / 0.12) ** 2, 0, 1)) + 0.012 * gold * np.cos(2 * np.pi * (s.q @ [0.8, 0.6]) / 0.17)
    P.dark[s.m] += 0.40 * bump(d - 0.26, 0.05)                       # noqa: F821


def braid(P, s):
    """The belt: gold braid woven in zigzags between two plain borders."""
    e, p = edges(s), s.p                                             # noqa: F821
    d = np.minimum(s.line(e["top"])[0], s.line(e["bottom"])[0])
    d = np.where((s.r > p.r0) & (s.r < p.r0 + p.core[0] - 1), d, -d)
    middle = np.stack([np.full(300, p.r0 + (p.core[0] - 1) / 2), np.linspace(p.c0, p.c0 + p.core[1] - 1, 300)], 1)
    off, way, side = s.line(middle)
    inner = smooth(0.46, 0.52, d)                                    # noqa: F821
    zigzag = 0.5 + 0.5 * np.cos(2 * np.pi * (way / 0.40 + 0.9 * np.abs((off * side / 1.16) % 1 - 0.5) * 2))
    cords = 0.5 + 0.5 * np.cos(2 * np.pi * way / 0.26)
    P.trim[s.m] = 1.0
    P.h[s.m] += 0.05 * np.sqrt(np.clip(1 - ((d - 0.23) / 0.25) ** 2, 0, 1)) + 0.014 * (inner * zigzag + (1 - inner) * cords)
    P.dark[s.m] += 0.45 * bump(d - 0.49, 0.05) + 0.16 * inner * (1 - zigzag) + 0.55 * smooth(0.02, -0.10, d)      # noqa: F821  (its turned edges lie in their own shade)


def clasp(P, s):
    """The belt's buckle: a star in a wreath inside a rim."""
    x, y, _ = from_front(P, s)
    x, y = x / BUCKLE[0], y / BUCKLE[1]
    d, a = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    edge = outline(five(x, y), 0.50, 0.20)
    star = np.minimum(np.clip(1 - d / edge, 0, 1) * 2.4, 1) ** 0.8
    leaf = np.abs(np.cos(np.radians(a * 8) - 5.0 * np.sign(x) * (d - 0.70)))
    wreath = bump(d - 0.70, 0.12) * (0.35 + 0.65 * leaf) * smooth(172, 164, np.abs(a))      # noqa: F821
    P.h[s.m] += 0.10 * star + 0.06 * wreath + 0.03 * bump(d - 0.91, 0.035)      # noqa: F821
    P.dark[s.m] += 0.34 * smooth(0.0, 0.08, d - edge) * smooth(0.58, 0.50, d) + 0.42 * bump(d - 0.70, 0.17) * (1 - leaf) + 0.32 * bump(d - 0.855, 0.03)      # noqa: F821


def tailor(P, J):
    western_tailor(P, J)
    for t in "lr":
        braid(P, P.sheet["belt_" + t])
    clasp(P, P.sheet["buckle"])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)      # noqa: F821
