"""The tunic's textures: the suit's step with a tunic's seams, pockets, braid, collar tabs, ribbons and metal. Step 6.

The fourth channel of the masks holds everything with a colour of its own: tabs, cuff braid, all metal (dyes.py explains how they get
different ones). Only the medal ribbons and the gold cord on the tabs are painted in their final colours.
"""
import sys

import numpy as np

from base import common
from cloths import LACE
from form import BREAK_Y, BUTTONS, DART
from patches import RELIEF, Apart
from suit_parts import POCKET, R_FRONT, R_SMALL, TAB

common(globals(), DART=DART, lines=[
    RELIEF,
    ('    linen = shirt | square\n',
     '    linen = shirt | square\n    ribbon, tab, enamel = kind == "ribbon", kind == "tab", kind == "enamel"\n    trim = np.where(button | tab, 1.0, np.where(wool, P.trim, 0.0)) * (1 - P.cord)\n'),
    ("np.select([wool, linen, tie, button, lining], [0.80 - 0.25 * sewn, 0.84, 0.52, 0.52, 0.62])",
     "np.select([P.cord > 0.5, wool | tab, linen, tie, button, lining, ribbon, enamel], [0.45, 0.80, 0.84, 0.80, 0.40, 0.62, 0.66, 0.26])"),
    ("np.select([wool, linen, tie, button, lining], [0.04 * sewn, 0.0, 0.10, 0.04, 0.04])",
     "np.select([P.cord > 0.5, wool | tab, linen, tie, button, lining, ribbon, enamel], [0.5, 0.0, 0.0, 0.04, 0.5, 0.04, 0.06, 0.55])"),
    ("0.70 * tie, rough]))      # silk shines in its own colour, as the game's", "P.cord, rough]))"),
    ("    mask = np.c_[P.wool * (1 - P.button) * ~(shirt | tie | button), tie, shirt, square]      # the fourth slot is white in every variation\n",
     "    mask = np.c_[P.wool * (1 - P.cord), tie, shirt, trim]            # the game lays them over each other in this order: cloth goes on under the trimmings\n"),
    ("    white = LINEN * w[:, None]", "    w = w * (0.72 + 0.28 * far) * (0.80 + 0.20 * near)              # a little more shade under tie and collar\n    white = LINEN * w[:, None]"),
    ("    col = np.where(button[:, None], horn, col)\n",
     "    metal = np.clip(0.86 * (0.30 + 0.70 * near) * (0.60 + 0.40 * far) * (1 - 0.50 * valley) * dark + 0.16 * ridge, 0.02, 0.98)\n"
     "    col = np.where(button[:, None], metal[:, None], col)\n"
     "    w = np.clip((0.40 + 0.60 * far) * (0.50 + 0.50 * near) * (1 - 0.35 * valley) * (1 + 0.3 * lit) * dark, 0, 1.1)\n"
     "    col = np.where((ribbon | enamel)[:, None], P.paint * w[:, None] + 0.05 * ridge[:, None], col)\n"
     "    col = col + (P.gilt * np.clip(0.30 + 0.85 * metal, 0, 1.1)[:, None] - col) * P.cord[:, None]\n"),
    # deeper and warmer shade than on the suit, as on the game's own uniforms
    ("    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.10 * crown) * (1 + 0.42 * lit) * (1 - inner) * dark * hand\n",
     "    hand = hand + 0.022 * noise(tx, rng, 75 * px)\n"
     "    shade = (0.10 + 0.90 * far ** 1.45) * (0.32 + 0.68 * near ** 1.4) * (1 - 0.50 * np.clip(valley, 0, 1)) * (1 + 0.14 * crown) * (1 + 0.62 * lit) * (1 - inner) * (1 - np.clip(P.wide, 0, 0.5)) * dark * hand\n"),
    ("    k = np.where(legs, 0.48, 1.05) ", "    k = np.where(legs, 0.40, 0.80) "),      # with the deeper shade the folds need less
    # the bend of the elbow: no black there, it shows on light cloth even at portrait size
    ("    far = np.where(legs, 0.30 + 0.70 * far, far)\n",
     "    crook = (limb & ~legs) * smooth(124, 118, tx.P[:, 1]) * smooth(94, 100, tx.P[:, 1])\n"
     "    far, near = np.where(legs, 0.30 + 0.70 * far, far + 0.45 * crook * (1 - far)), near + 0.40 * crook * (1 - near)\n"),
    ("    col = v[:, None] * (1 + dusk * np.array([0.05, -0.05, 0.08]))\n", "    col = v[:, None] * (1 + dusk * np.array([0.08, -0.06, 0.15]))\n"),
    # what the left front covers of the right one comes out from under it on a heavy man: no black there
    ("    # the trousers: a hard black edge under the jacket would stay where it is while both move, so its shadow is only faint\n",
     "    out = laps(tx, names, kind, V, T, coarse, out)\n    out = laps(tx, names, kind, V, T, coarse, out, (\"collar\",), (\"tab_\", \"button_tab_\"), much=1)      # most cloths have no tabs\n"),
    # calmer grain, and pockets and flaps that are not quite flat
    ("(0.010 * noise(tx, rng, 9 * px) + 0.012 * noise(tx, rng, 22 * px)) * (1 - P.button), 0)\n",
     "0.004 * noise(tx, rng, 9 * px) + 0.007 * noise(tx, rng, 22 * px) + 0.014 * noise(tx, rng, 60 * px), 0)\n"
     "    P.h += np.isin(tx.piece, [i for i, p in enumerate(pieces) if p.name.startswith((\"flap\", \"pflap\", \"pocket\", \"strap\"))]) * 0.020 * noise(tx, rng, 26 * px)\n")])


class Texels(Apart, Texels):                                         # noqa: F821
    pass


def laps(tx, names, kind, V, T, coarse, out, below=("front_r", "lapel_r"), above=("front_l", "lapel_l", "button_"), reach=5.0, much=0.85, aside=()):
    """The shade on what lies close under another piece's edge: most of it calculated without that piece, and without those that begin with `aside`."""
    over = np.array([n.startswith(above) and not n.startswith(("button_flap", "button_strap")) for n in names])
    pts = np.isin(names, below)[tx.piece]
    use = (kind < 0) | ~over[np.maximum(kind, 0)]
    corner = V[T[~use]].reshape(-1, 3)
    pts[pts] = cKDTree(corner).query(tx.P[pts])[0] < reach           # noqa: F821
    use &= ~np.array([n.startswith(tuple(aside)) for n in names])[np.maximum(kind, 0)] | (kind < 0)
    few = pts & coarse
    out[0, few] = (1 - much) * out[0, few] + much * light(tx.P[few], tx.N[few], V, T[use], at=(tx.x[few] // 2, tx.y[few] // 2))      # noqa: F821
    out[1, pts] = (1 - much) * out[1, pts] + much * light(tx.P[pts], tx.N[pts], V, T[use], 40, 0.25, 2.6, 0.04, (tx.x[pts], tx.y[pts]))      # noqa: F821
    return out


class Paint(Paint):                                                  # noqa: F821
    """The suit's, with a share of the fourth slot, with final colours, painted metal, and with a wide soft shade along seams."""

    def __init__(self, tx):
        super().__init__(tx)
        self.trim, self.paint, self.wide, self.cord = np.zeros(len(tx.t)), np.zeros((len(tx.t), 3)), np.zeros(len(tx.t)), np.zeros(len(tx.t))
        self.gilt = np.tile(np.array(LACE), (len(tx.t), 1))              # colour of painted metal, where `cord` is
        self.wool = np.maximum(self.wool, np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.kind == "tab"]))

    def groove(self, s, line, width=0.10, depth=0.05, dark=0.35, flat=False, part=None):
        d, a = super().groove(s, line, width, depth, dark, flat, part)
        k = 1 if part is None else smooth(part[0], part[0] + part[2], a) * smooth(part[1], part[1] - part[2], a)      # noqa: F821
        self.wide[s.m] += k * 0.42 * dark * bump(d, 0.85)            # noqa: F821
        self.lit[s.m] += k * 0.12 * dark * bump(d - width * 3.4, width * 1.6)      # noqa: F821
        return d, a

    def rim(self, s, line, gap=0.6, much=1.0):
        """A turned edge: thicker and worn lighter up to its row of stitches, which draws a dark channel."""
        d, a = self.stitches(s, line, gap, 0.42, 0.024)
        self.h[s.m] += 0.030 * smooth(gap + 0.05, gap - 0.15, d)     # noqa: F821
        self.lit[s.m] += 0.085 * much * smooth(gap * 0.95, gap * 0.30, d)      # noqa: F821
        self.dark[s.m] += 0.15 * much * bump(d - gap, 0.10)          # noqa: F821
        self.wide[s.m] += 0.13 * much * bump(np.maximum(d - gap, 0), 0.75) * smooth(gap - 0.12, gap + 0.02, d)      # noqa: F821
        return d, a


along = lambda r, c, n=80: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(a)), np.ravel(a).astype(float)) if np.size(a) > 1 else np.full(n, float(np.ravel(a)[0]))
                                     for a in (r, c)], 1)


def polar(P, s):
    """Every texel of a disc from its middle: x to the side, y up."""
    q = s.q - s.place([[0, 0]])[0]
    return q[:, 0], q[:, 1], np.hypot(*q.T)


def bird(P, s, r):
    """A pressed button: inside its rim a bird with spread wings, as armies all over the world have it."""
    x, y, d = polar(P, s)
    x, y, d = x / r, y / r, d / r
    ball = lambda cx, cy, rx, ry: smooth(1.15, 0.55, np.hypot((x - cx) / rx, (y - cy) / ry))      # noqa: F821
    body = np.maximum(ball(0, -0.04, 0.15, 0.32), ball(0.02, 0.34, 0.10, 0.11))
    u, v = np.abs(x) - 0.08, y - 0.02
    a, b = np.degrees(np.arctan2(v, u)), np.hypot(u, v)
    wing = smooth(-24, -12, a) * smooth(72, 58, a) * smooth(0.60, 0.50, b - 0.06 * np.cos(np.radians(a * 9))) * smooth(-0.02, 0.04, u)      # noqa: F821
    wing *= 0.75 + 0.25 * np.cos(np.radians(a * 22))
    a, b = np.degrees(np.arctan2(x, -(y + 0.22))), np.hypot(x, y + 0.22)
    tail = smooth(40, 28, np.abs(a)) * smooth(0.36, 0.28, b) * (0.75 + 0.25 * np.cos(np.radians(a * 20)))      # noqa: F821
    P.h[s.m] += 0.055 * r / 1.18 * np.maximum(body, 0.8 * np.maximum(wing, tail)) + 0.015 * bump(d - 0.80, 0.03)      # noqa: F821
    P.dark[s.m] += 0.30 * bump(d - 0.87, 0.045)                      # noqa: F821


def crest(P, s, r):
    """The badge on the lapel: crossed swords in a wreath."""
    x, y, d = polar(P, s)
    a, x, y, d = np.degrees(np.arctan2(x, y)), x / r, y / r, d / r
    leaf = np.abs(np.cos(np.radians(a * 7) - 5.0 * np.sign(x) * (d - 0.74)))
    h = 0.05 * bump(d - 0.76, 0.17) * (0.35 + 0.65 * leaf)           # noqa: F821
    for k in (1, -1):
        u, v = (x * k + y) / np.sqrt(2), (y - x * k) / np.sqrt(2)
        h = np.maximum(h, 0.06 * bump(v, 0.075) * smooth(0.70, 0.62, np.abs(u)))      # noqa: F821
        h = np.maximum(h, 0.06 * bump(u + 0.38, 0.05) * smooth(0.22, 0.17, np.abs(v)))      # noqa: F821
    P.h[s.m] += h - 0.03
    P.dark[s.m] += 0.45 * (1 - np.clip(h / 0.03, 0, 1)) * (d < 0.95)


WHITE, NAVY, RED, GOLD, GREEN, SKY, PURPLE, ORANGE, BLACK, SAND = ((0.80, 0.78, 0.71), (0.075, 0.105, 0.235), (0.47, 0.065, 0.075), (0.66, 0.47, 0.10), (0.085, 0.215, 0.115),
                                                                   (0.30, 0.46, 0.64), (0.29, 0.13, 0.31), (0.66, 0.30, 0.07), (0.055, 0.055, 0.06), (0.52, 0.42, 0.27))
# medal ribbons, invented: stripes from the middle outwards, each up to this share of the half width
MEDALS = dict(a=((0.14, WHITE), (0.60, RED), (0.78, WHITE), (1, NAVY)), b=((0.55, SKY), (0.72, WHITE), (1, SKY)), c=((0.30, GOLD), (0.40, BLACK), (1, GREEN)),
              d=((0.10, RED), (0.24, WHITE), (0.36, RED), (1, SAND)), e=((0.62, PURPLE), (0.80, WHITE), (1, PURPLE)), f=((0.45, NAVY), (0.62, GOLD), (1, RED)),
              g=((0.22, BLACK), (0.60, ORANGE), (1, BLACK)), h=((0.18, WHITE), (0.34, NAVY), (0.50, WHITE), (1, RED)), i=((0.70, GREEN), (0.84, RED), (1, WHITE)),
              j=((0.30, SKY), (0.55, GOLD), (1, NAVY)))


def medals(P, s, rows):
    """Ribbons on their bars: rows from the top down, each a string of letters of MEDALS from the wearer's right to the left."""
    p = s.p
    v = np.clip((s.r - p.r0) / (p.core[0] - 1), 0, 1 - 1e-6) * len(rows)
    u = np.clip((s.c - p.c0) / (p.core[1] - 1), 0, 1 - 1e-6) * len(rows[0])
    i, j = u.astype(int), v.astype(int)
    f, g = u - i, v - j
    c = np.zeros((len(u), 3))
    for a, row in enumerate(rows):
        for b, k in enumerate(row):
            m = (j == a) & (i == b)
            t = np.abs(f[m] - 0.5) * 2
            col = np.zeros((m.sum(), 3))
            for edge, dye in reversed(MEDALS[k]):
                col = np.where((t < edge)[:, None], dye, col)
            c[m] = col
    side, top = np.minimum(f, 1 - f) * 3.4, np.minimum(g, 1 - g) * 1.0      # cm to the ribbon's own edge
    near = np.minimum(side, top)
    P.paint[s.m] = c * (1 + 0.05 * np.cos(2 * np.pi * v * 9))[:, None]
    P.h[s.m] += 0.06 * smooth(0.0, 0.16, near)                       # noqa: F821
    P.dark[s.m] += 0.60 * bump(near, 0.035)                          # noqa: F821


def tab(P, s, wide=0.17):
    """The tab on the collar: its edge turned in and pressed flat, a gold cord from its front edge up to the button."""
    e = edges(s)                                                     # noqa: F821
    d = np.minimum.reduce([s.line(e[k])[0] for k in ("first", "last", "top")])
    P.h[s.m] += 0.018 * smooth(0.30, 0.18, d)                        # noqa: F821
    P.dark[s.m] += 0.10 * bump(d - 0.34, 0.08)                       # noqa: F821
    p = s.p
    mid = np.stack([np.linspace(p.r0, p.r0 + p.core[0] - 1, 80), np.full(80, p.c0 + (p.core[1] - 1) / 2)], 1)
    d, a, side = s.line(mid)
    on = smooth(wide + 0.02, wide - 0.03, d) * smooth(TAB[3], TAB[3] - 0.1, a)      # noqa: F821
    twist = 0.5 + 0.5 * np.cos(2 * np.pi * (a + 0.7 * d * side) / 0.34)
    P.h[s.m] += on * (0.09 * np.sqrt(np.clip(1 - (d / wide) ** 2, 0, 1)) + 0.022 * twist)
    P.dark[s.m] += 0.40 * bump(d - wide - 0.05, 0.05) * smooth(TAB[3], TAB[3] - 0.1, a) + 0.25 * on * (1 - twist) ** 2      # noqa: F821
    P.cord[s.m] = on


def tailor(P, J):
    """Seams, stitching, pockets, braid, tabs and metal of the tunic."""
    h = J.h
    nf, ns, nl, nu, na = h.nf * K, h.ns * K, h.nl * K, h.nu * K, h.na * K      # noqa: F821
    for tag, s in (("l", 1), ("r", -1)):
        f = P.sheet["front_" + tag]
        r0, c0, up = f.p.r0, f.p.c0, f.p.up
        # borders of the piece: back seam, armhole, shoulder; the seam between front and side
        P.groove(f, along([r0, up], c0 + nf + ns))
        P.groove(f, np.r_[along(up, [c0 + nf + ns, c0 + nf], 40), along([up, up + nu], c0 + nf, 60)], 0.11, 0.07, 0.5)
        P.groove(f, along(up + nu, [c0, c0 + nf]), 0.10, 0.05, 0.3)
        P.groove(f, along([up, up - 0.35 * nl, r0], [c0 + nf + 0.42 * ns, c0 + nf + 0.30 * ns, c0 + nf + 0.22 * ns]), 0.09, 0.045, 0.30)
        edge = f.p.P[:, c0, 1]
        P.rim(f, along([float(np.interp(BREAK_Y - 0.5, edge[r0:up], np.arange(r0, up))), r0], c0, 120), 0.6)
        P.groove(f, np.array([f.at_xyz(x * s, y) for x, y in DART]), 0.08, 0.045, 0.30)
        d, u, _ = f.line(along(r0, [c0, c0 + nf + ns], 120))
        P.h[f.m] += 0.018 * smooth(4.6, 3.6, d)                      # noqa: F821
    f = P.sheet["front_l"]
    for y in BUTTONS:                                                # the buttonholes look out beside the buttons
        buttonhole(P, f, f.at_xyz(-0.3, y), f.at_xyz(1.95, y - 0.04))      # noqa: F821
    b = P.sheet["back"]
    r0, up, wide = b.p.r0, b.p.up, b.p.P.shape[1] - 1
    mid = wide / 2
    for side in (0, wide):
        P.groove(b, along([r0, up], side))
    P.groove(b, along([r0 + 0.30 * nl, up + nu], mid), 0.09, 0.05, 0.32)
    d, u, sd = b.line(along([r0, r0 + 0.30 * nl], mid - 1.2 * K))    # noqa: F821
    low = b.r < r0 + 0.30 * nl                                       # vent: the left half laps over the right
    P.h[b.m] += 0.10 * smooth(-0.10, 0.10, np.where(sd > 0, d, -d)) * smooth(9.0, 0.0, np.where(sd > 0, d, 0)) * (u > 0) * low      # noqa: F821
    P.dark[b.m] += 0.55 * bump(d, 0.14) * low                        # noqa: F821
    d, u, _ = b.line(along(r0, [0, wide], 120))
    P.h[b.m] += 0.018 * smooth(4.6, 3.6, d)                          # noqa: F821
    for tag, s in (("l", 1), ("r", -1)):
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        d, u, _ = v.line(along(0, [0, W], 160))                      # armhole: the sleeve's head swells over the seam
        P.h[v.m] += -0.07 * bump(d, 0.13) + 0.05 * bump(d - 0.9, 0.7)      # noqa: F821
        P.dark[v.m] += 0.5 * bump(d, 0.14)                           # noqa: F821
        P.groove(v, along([0, na], 0), 0.09, 0.045, 0.28)
        P.groove(v, along([0, na], W), 0.09, 0.045, 0.28)
        # the braid round the cuff: flat, for most cloths leave it out, and then nothing may be seen of it. Its weave comes with its colour
        a, z = (v.line(along(r, [0, W], 160), big=30.0)[0] for r in gamemesh.braid_rows(v.p))      # noqa: F821
        a_, z_ = gamemesh.braid_rows(v.p)                            # noqa: F821
        inside = np.where((v.r < a_) & (v.r > z_), np.minimum(a, z), -np.minimum(a, z))
        P.trim[v.m] = smooth(-0.03, 0.03, inside)                    # noqa: F821
        d, u, _ = v.line(along(na, [0, W], 100))
        P.h[v.m] += 0.018 * smooth(3.6, 2.8, d)                      # noqa: F821
    for tag in "lr":
        s = P.sheet["lapel_" + tag]
        e = edges(s)                                                 # noqa: F821
        k = int(s.p.kw / (s.p.core[1] - 1) * 40)
        P.rim(s, np.r_[e["last"], e["bottom"][k:][::-1]], 0.6)
        P.groove(s, e["bottom"][:k + 1], 0.10, 0.07, 0.55)
        crest(P, P.sheet["badge_" + tag], 0.95)
    s = P.sheet["collar"]
    e = edges(s)                                                     # noqa: F821
    k = int(s.p.kw / (s.p.core[1] - 1) * 40)
    P.rim(s, np.r_[e["top"][k:], e["last"], e["bottom"][k:][::-1]], 0.6)
    for side in ("top", "bottom"):
        P.groove(s, e[side][:k + 1], 0.10, 0.07, 0.55)
    for tag in "lr":
        tab(P, P.sheet["tab_" + tag])
        s = P.sheet["flap_" + tag]
        e = edges(s)                                                 # noqa: F821
        P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.6)
        P.groove(s, e["top"], 0.10, 0.05, 0.40)
        # breast pocket: stitched down twice, the box pleat's edges; its flap with the buttonhole
        s = P.sheet["pocket_" + tag]
        e = edges(s)                                                 # noqa: F821
        round_ = np.r_[e["first"], e["bottom"], e["last"][::-1]]
        P.stitches(s, round_, 0.22)
        P.rim(s, round_, 0.85, 0.7)
        for k in (-1, 1):
            c = s.p.c0 + (0.5 + k * (POCKET[4] / 2 + 0.10) / POCKET[2]) * (s.p.core[1] - 1)
            P.groove(s, along([s.p.r0, s.p.r0 + s.p.core[0] - 1], c), 0.07, 0.05, 0.42)
        s = P.sheet["pflap_" + tag]
        e = edges(s)                                                 # noqa: F821
        P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.6)
        P.groove(s, e["top"], 0.10, 0.05, 0.42)
        c = s.p.c0 + (s.p.core[1] - 1) / 2
        r = lambda q: s.p.r0 + q * (s.p.core[0] - 1)
        buttonhole(P, s, (r(0.55), c), (r(0.93), c), 0.10)           # noqa: F821
        # shoulder strap
        s = P.sheet["strap_" + tag]
        e = edges(s)                                                 # noqa: F821
        P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.45)
        P.groove(s, e["top"], 0.12, 0.08, 0.50)
        for name in ("button_flap_", "button_strap_"):
            bird(P, P.sheet[name + tag], R_SMALL)
        bird(P, P.sheet["button_tab_" + tag], 0.62)
    for i in range(len(BUTTONS)):
        bird(P, P.sheet["button_%d" % i], R_FRONT)
    medals(P, P.sheet["ribbons_0"], ("abc", "dhe"))
    medals(P, P.sheet["ribbons_1"], ("fg", "ij"))
    # shirt front: the band with the buttons, behind the tie
    s = P.sheet["shirt_front"]
    band = np.abs(s.q[:, 0] - (s.q[:, 0].min() + s.q[:, 0].max()) / 2)
    P.h[s.m] += 0.06 * smooth(1.78, 1.70, band)                      # noqa: F821
    P.dark[s.m] += 0.25 * bump(np.clip(band - 1.74, 0, None), 0.10) * (band > 1.7)      # noqa: F821
    for tag in "lr":
        s = P.sheet["shirt_collar_" + tag]
        e = edges(s)                                                 # noqa: F821
        P.stitches(s, np.r_[e["top"], e["last"]], 0.55, 0.22, 0.012)
        c = P.sheet["cuff_" + tag]
        nr, nw = c.p.P.shape[0] - 5, c.p.P.shape[1] - 1
        P.stitches(c, along(nr - 1, [0, nw]), 0.5, 0.22, 0.012)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)      # noqa: F821
