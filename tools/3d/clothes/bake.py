"""Paints the textures from the fine surface: seams, stitches and folds in the normal map, shading and colour in the
diffuse, properties, and the mask that says where the game lays its cloth pattern.
Step 6:  python3 bake.py OUT_DIR [size]
"""
import threads  # before numpy
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

import gamemesh
import trousers
from body import WORK
from dyes import LINEN, SILK, WOOL
from export import NAME
from occlusion import capsule, light
from surface import unit
from texels import Sheet, Texels
import dds

K = 3                                                                # fine rows a step of the simulated cloth
# what lies where on the front, as (x, y) on the wearer's left side
DART = (8.6, 123.5), (9.0, 108.5), (9.4, 93.5)                       # waist dart: from under the breast pocket, over the waist, into the flap
LAPEL_HOLE = (11.0, 133.2), (9.05, 133.9)                            # the buttonhole in the lapel
CUFF_BUTTONS = 4
# The folds of the sleeves in the paint. fine: the light line on a ridge and the crease beside it; relief: light and shade of its slopes; close: only what
# bends more sharply than the cloth within so many cm; held: so much less in the crook of a hanging arm; deepest: about what a hollow takes away at most.
# None: painted in full, as the trousers' folds are.
DRAWN = dict(fine=2.2, relief=1.6, close=0.8, held=0.65, deepest=0.24)
# The shade of the sky on the sleeves. kept: this share of it is left, below: from so many to so many cm down the arm on; least: the light left in the
# armpit, from afar and close by.
ARMPIT = dict(kept=0.25, below=(11.5, 15.0), least=(0.60, 0.66))
INSIDE = 0.45, 0.60                                                  # and on the facing, from afar and close by
# What a hollow or a slope without a crease may take away at most of the paint on fronts and back. The light shades such a fold by itself: painted
# in full as well, the one above a pocket flap was a dark patch, like a stain. None: no limit.
SOFT = 0.06
# A plain body for the shading: thighs, hips, trunk, neck, head, each from one ball to another (centres, radii). It has to
# stay inside the clothes: rays that start where it cuts through the cloth hit it at once and leave a dotted dark line.
PLAIN = [((9, 79, -0.5), (10.6, 46, 1.2), 6.0, 5.0), ((-9, 79, -0.5), (-10.6, 46, 1.2), 6.0, 5.0), ((-4.5, 91, -1), (4.5, 91, -1), 7.5, 7.5),
         ((0, 96, -4), (0, 122, -4.2), 10, 10.2), ((0, 134, -1.5), (0, 156, -4.6), 5.6, 5.6), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)]


def bump(d, w):
    return np.exp(-(d / w) ** 2)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Paint:
    """What the seamstress adds: h = height in cm, dark/lit = painted shade, wool = share of the cloth pattern."""

    def __init__(self, tx):
        n = len(tx.t)
        self.tx, self.h, self.dark, self.lit = tx, np.zeros(n), np.zeros(n), np.zeros(n)
        self.wool = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.kind == "wool"]).astype(float)
        self.colour = {}
        self.button = np.zeros(n)
        self.thread = np.zeros(n)
        self.sheet = {p.name: Sheet(tx, i) for i, p in enumerate(tx.pieces)}

    # ---- strokes; s = sheet, every size in cm
    def groove(self, s, line, width=0.10, depth=0.05, dark=0.35, flat=False, part=None):
        """A seam: a narrow valley with soft shoulders."""
        d, a, _ = s.line(line, flat)
        k = 1 if part is None else smooth(part[0], part[0] + part[2], a) * smooth(part[1], part[1] - part[2], a)
        self.h[s.m] += k * (-depth * bump(d, width) + depth * 0.55 * bump(d - width * 3.2, width * 2.4))
        self.dark[s.m] += k * dark * bump(d, width * 1.25)
        return d, a

    def stitches(self, s, line, gap=0.55, spacing=0.42, depth=0.018, flat=False):
        """A row of stitches beside an edge or seam: a faint channel, pulled in at every stitch."""
        d, a, _ = s.line(line, flat)
        e = np.abs(d - gap)
        self.h[s.m] -= depth * bump(e, 0.09) * (0.65 + 0.35 * np.cos(a * 2 * np.pi / spacing))
        self.dark[s.m] += 0.10 * bump(e, 0.07)
        return d, a


def button(P, s, at, r=0.72, high=0.16):
    """A small sewn-on button: a rounded rim round a dish, four holes, the thread between them."""
    q = s.q - s.place(at)[0]
    d = np.hypot(*q.T)
    m = s.m
    on = smooth(r + 0.02, r - 0.05, d)
    P.h[m] += high * smooth(r + 0.03, r - 0.13, d) - 0.055 * smooth(0.62 * r, 0.50 * r, d) + 0.02 * bump(d - 0.80 * r, 0.08 * r)
    holes = sum(bump(np.hypot(q[:, 0] - x, q[:, 1] - y), 0.075 * r / 0.72) for x in (-0.15, 0.15) for y in (-0.15, 0.15))
    P.h[m] -= 0.05 * holes
    P.dark[m] += 0.75 * bump(np.clip(d - r, 0, None), 0.13) * (d > r - 0.03) + 0.6 * holes * on
    P.button[m] = np.maximum(P.button[m], on)


def holes(P, s, r=1.0):
    """Four holes with crossed thread in the middle of a big button."""
    q = s.q - s.place([[0, 0]])[0]
    near = np.min([np.hypot(q[:, 0] - x * r, q[:, 1] - y * r) for x in (-0.19, 0.19) for y in (-0.19, 0.19)], 0)
    P.h[s.m] -= 0.05 * bump(near, 0.10 * r)
    P.dark[s.m] += 0.75 * bump(near, 0.11 * r)
    d = np.minimum(np.abs(q[:, 0] - q[:, 1]), np.abs(q[:, 0] + q[:, 1])) / np.sqrt(2)
    on = bump(d, 0.055 * r) * smooth(0.30 * r, 0.24 * r, np.hypot(*q.T))
    P.h[s.m] += 0.03 * on
    P.thread[s.m] = on


def buttonhole(P, s, a, b, wide=0.13):
    """A worked buttonhole from a to b (row, column): a slit between two ridges of thread, a round eye at a."""
    q = s.place([a, b])
    d, along, _ = s.line(q, flat=True)
    e = np.hypot(*(s.q - q[0]).T)
    f = np.minimum(d, np.maximum(e - 0.10, 0))
    P.h[s.m] += 0.028 * bump(f - wide, 0.07) - 0.045 * bump(f, 0.05)
    P.dark[s.m] += 0.55 * bump(f, 0.05) + 0.10 * bump(f - wide - 0.10, 0.08) + 0.08 * bump(f - wide, 0.07) * np.cos(along * 2 * np.pi / 0.11)


def edges(s):
    """The outline of a piece's plain cloth as lines in (row, column): top, bottom, first and last column."""
    p = s.p
    nr, nw = p.core
    r0, r1, c0, c1 = p.r0, p.r0 + nr - 1, p.c0, p.c0 + nw - 1
    R, C = np.linspace(r0, r1, 80), np.linspace(c0, c1, 40)
    f = lambda r, c: np.stack(np.broadcast_arrays(np.asarray(r, float), np.asarray(c, float)), 1)
    return dict(top=f(r0, C), bottom=f(r1, C), first=f(R, c0), last=f(R, c1))


def tailor(P, J):
    """Seams, stitching, darts, pockets, buttonholes of the whole suit."""
    h = J.h
    nf, ns, nl, nu, na = h.nf * K, h.ns * K, h.nl * K, h.nu * K, h.na * K
    line = lambda r, c, n=80: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.size(r) > 1 else np.full(n, float(np.ravel(r)[0])),
                                        np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(c))), np.atleast_1d(c)) if np.size(c) > 1 else np.full(n, float(np.ravel(c)[0]))], 1)
    for tag, s in (("l", 1), ("r", -1)):
        f = P.sheet["front_" + tag]
        r0, c0, up = f.p.r0, f.p.c0, f.p.up
        # borders of the piece: back seam, armhole, shoulder
        P.groove(f, line([r0, up], c0 + nf + ns))
        P.groove(f, np.r_[line(up, [c0 + nf + ns, c0 + nf], 40), line([up, up + nu], c0 + nf, 60)], 0.11, 0.07, 0.5)
        P.groove(f, line(up + nu, [c0, c0 + nf]), 0.10, 0.05, 0.3)
        # seam between front and side body, from the armhole to the hem
        P.groove(f, line([up, up - 0.35 * nl, r0], [c0 + nf + 0.42 * ns, c0 + nf + 0.30 * ns, c0 + nf + 0.22 * ns]), 0.09, 0.045, 0.30)
        # waist dart, from under the breast pocket to the flap
        a, b, e = (f.at_xyz(x * s, y) for x, y in DART)
        dart = np.array([a, (a + b) / 2, b, (b + e) / 2, e])
        d, u, _ = f.line(dart)
        L = u.max()
        P.groove(f, dart, 0.08, 0.04, 0.28, part=(0.0, L, 3.0))
        # front edge: stitching just inside, from the lapel round the quarter to the hem
        P.stitches(f, line([r0 + 0.52 * nl, r0], c0, 120), 0.5)
        # hem: the turned-up cloth inside shows as a faint ridge
        d, u, _ = f.line(line(r0, [c0, c0 + nf + ns], 120))
        P.h[f.m] += 0.018 * smooth(4.6, 3.6, d)
    b = P.sheet["back"]
    r0, up = b.p.r0, b.p.up
    wide = b.p.P.shape[1] - 1
    mid = wide / 2
    for side in (0, wide):
        P.groove(b, line([r0, up], side))
    P.groove(b, line([r0 + 0.30 * nl, up + nu], mid), 0.09, 0.05, 0.32)
    # vent: the left half laps over the right
    d, u, sd = b.line(line([r0, r0 + 0.30 * nl], mid - 1.2 * K))
    P.h[b.m] += 0.10 * smooth(-0.10, 0.10, np.where(sd > 0, d, -d)) * smooth(9.0, 0.0, np.where(sd > 0, d, 0)) * (u > 0) * (b.r < r0 + 0.30 * nl)
    P.dark[b.m] += 0.55 * bump(d, 0.14) * (b.r < r0 + 0.30 * nl)
    d, u, _ = b.line(line(r0, [0, wide], 120))
    P.h[b.m] += 0.018 * smooth(4.6, 3.6, d)
    for tag, s in (("l", 1), ("r", -1)):
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        # armhole: the sleeve's head swells over the seam
        d, u, _ = v.line(line(0, [0, W], 160))
        P.h[v.m] += -0.07 * bump(d, 0.13) + 0.05 * bump(d - 0.9, 0.7)
        P.dark[v.m] += 0.5 * bump(d, 0.14)
        # the seam along the elbow (the piece's border) and the inner one
        P.groove(v, line([0, na], 0), 0.09, 0.045, 0.28)
        P.groove(v, line([0, na], W), 0.09, 0.045, 0.28)
        d, u, _ = v.line(line(na, [0, W], 100))
        P.h[v.m] += 0.018 * smooth(3.6, 2.8, d)
    for tag in "lr":
        s = P.sheet["lapel_" + tag]
        e = edges(s)
        P.stitches(s, e["last"], 0.5)
        P.stitches(s, e["bottom"][int(s.p.kw / (s.p.core[1] - 1) * 40):], 0.5)
        P.groove(s, e["bottom"][:int(s.p.kw / (s.p.core[1] - 1) * 40) + 1], 0.10, 0.07, 0.55)
    s = P.sheet["collar"]
    e = edges(s)
    P.stitches(s, e["last"], 0.5)
    k = int(s.p.kw / (s.p.core[1] - 1) * 40)
    for side in ("top", "bottom"):
        P.stitches(s, e[side][k:], 0.5)
        P.groove(s, e[side][:k + 1], 0.10, 0.07, 0.55)
    for name in ("flap_l", "flap_r"):
        s = P.sheet[name]
        e = edges(s)
        P.stitches(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.5)
        # the narrow jet of the pocket mouth above the flap
        f = P.sheet["front_" + name[-1]]
        top = [s.p.P[int(r), int(c)] for r, c in e["top"][::3]]
        mouth = np.array([f.at_xyz(*q) for q in top])
        d, u, side = f.line(mouth)
        up_ = f.P[:, 1] > np.interp(np.abs(f.P[:, 0]), *np.sort(np.abs(np.array(top)[:, :2]), 0).T) - 0.4
        L = u.max()
        k = smooth(0, 0.2, u) * smooth(L, L - 0.2, u) * up_
        P.h[f.m] += k * (0.05 * smooth(0.62, 0.50, d) - 0.05 * bump(d - 0.62, 0.07))
        P.dark[f.m] += k * (0.40 * bump(d - 0.62, 0.09)) + 0.35 * up_ * bump(d, 0.12)
    s = P.sheet["welt"]
    e = edges(s)
    P.stitches(s, e["first"], 0.22, 0.3)
    P.stitches(s, e["last"], 0.22, 0.3)
    if "square" in P.sheet:                                          # the handkerchief: its folds lie one behind the other
        s = P.sheet["square"]
        cm = np.linalg.norm(np.diff(s.p.P[s.p.r0:s.p.r0 + 5, s.p.c0 + 50], axis=0), axis=1).mean()      # from row to row
        for d, much in ((0.34, 1.0), (0.62, 0.6)):
            P.groove(s, edges(s)["top"] + [d / cm, 0], 0.05, 0.03 * much, 0.16 * much)
    # buttonholes: the closed button sits at the front end of its hole, the lower hole is empty; one in the lapel
    from form import BUTTON_Y, swing
    from suit_parts import LOW_BUTTON_Y
    f = P.sheet["front_l"]
    buttonhole(P, f, f.at_xyz(-0.2, BUTTON_Y), f.at_xyz(2.15, BUTTON_Y - 0.05))
    x = float(swing(LOW_BUTTON_Y))
    buttonhole(P, f, f.at_xyz(x - 0.15, LOW_BUTTON_Y + 0.1), f.at_xyz(x + 2.05, LOW_BUTTON_Y + 0.05))
    f = P.sheet["lapel_l"]
    buttonhole(P, f, *(f.at_xyz(*q) for q in LAPEL_HOLE))
    for name in ("button_0", "button_1"):
        holes(P, P.sheet[name])
    # the buttons at each cuff, along the seam at the back of the arm, and the slit beside them
    for tag, s in (("l", 1), ("r", -1)):
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        row = na - 9
        ring = v.p.P[row, :W]
        step = np.linalg.norm(np.diff(ring[:3], axis=0), axis=1).mean()
        outer = 1 if (ring[int(1.5 / step), 0] - ring[-int(1.5 / step), 0]) * s > 0 else -1
        col = lambda cm: cm / step if outer > 0 else W - cm / step
        down = np.linalg.norm(np.diff(v.p.P[na - 60:na + 1, int(col(1.4)) % W], axis=0), axis=1).mean()
        for i in range(CUFF_BUTTONS):
            button(P, v, (na - (3.0 + 1.62 * i) / down, col(1.45)))
        d, u, _ = v.line(line([na - 10.5 / down, na], col(0.12)))
        P.dark[v.m] += 0.45 * bump(d, 0.10)
        P.h[v.m] += 0.05 * smooth(0.0, 0.12, d) * smooth(3.0, 0.4, d) * smooth(0, 0.6, u)
    # shirt front: the band with the buttons, behind the tie
    s = P.sheet["shirt_front"]
    band = np.abs(s.q[:, 0] - (s.q[:, 0].min() + s.q[:, 0].max()) / 2)
    P.h[s.m] += 0.06 * smooth(1.78, 1.70, band)
    P.h[s.m] -= 0.012 * bump(band - 1.25, 0.08) * (0.6 + 0.4 * np.cos(s.q[:, 1] * 2 * np.pi / 0.25))
    P.dark[s.m] += 0.25 * bump(np.clip(band - 1.74, 0, None), 0.10) * (band > 1.7)
    for tag in "lr":
        s = P.sheet["shirt_collar_" + tag]
        e = edges(s)
        P.stitches(s, np.r_[e["top"], e["last"]], 0.55, 0.22, 0.012)
        c = P.sheet["cuff_" + tag]
        nr, nw = c.p.P.shape[0] - 5, c.p.P.shape[1] - 1
        P.stitches(c, line(nr - 1, [0, nw]), 0.5, 0.22, 0.012)


def legwork(P):
    """Seams, pressed creases, fly, waistband and pockets of the trousers. The parts of a leg share its grid, so every line is
    given on that and drawn on each part it runs over."""
    m, end = trousers.PANEL * trousers.FINE, 4 * trousers.PANEL * trousers.FINE
    for tag in "lr":
        sheets = [P.sheet["trousers_%s_%s" % (n, tag)] for n in ("front", "back", "top", "low")]
        L = sheets[0].p.P
        y, cm = L[..., 1], trousers.along(L)
        at = lambda h, c: float(np.interp(-h, -y[:, int(round(c))], np.arange(len(y))))      # row at height h
        beside = lambda h, c, d: (at(h, c), float(np.interp(np.interp(c, np.arange(end + 1), cm[int(at(h, c))]) + d, cm[int(at(h, c))], np.arange(end + 1))))

        def draw(what, pts, *a, **k):
            pts = np.asarray(pts, float)
            for s in sheets:
                r, c = np.round(pts).astype(int).T
                on = np.nonzero(s.p.use[r, c])[0]
                if len(on) > 1:
                    what(s, pts[on[0]:on[-1] + 1], *a, **k)
        down = lambda c, a, b, n=200: np.c_[np.linspace(a, b, n), np.full(n, float(c))]
        last = len(y) - 1
        for c in (0, end):                                           # crotch seam and inside seam
            draw(P.groove, down(c, 0, last), 0.10, 0.06, 0.34)
        draw(P.groove, down(2 * m, 0, last), 0.10, 0.06, 0.32)
        # waistband, a pleat that runs out into the crease, side pockets, jetted pockets behind
        band = np.array([(at(93.6, c), c) for c in np.linspace(0, end, 113)])
        draw(P.groove, band, 0.10, 0.07, 0.26)
        draw(P.groove, down(m, at(93.4, m), at(87.5, m), 40), 0.12, 0.08, 0.28)
        mouth = np.array([beside(h, 2 * m, -d) for h, d in zip(np.linspace(93.2, 77.5, 40), np.linspace(3.4, 0.1, 40))])
        draw(P.groove, mouth, 0.10, 0.08, 0.36)
        draw(P.stitches, mouth, 0.55)
        back = [beside(h, 2 * m, d) for h, d in zip(np.linspace(87.0, 86.4, 30), np.linspace(5.0, 18.0, 30))]
        draw(P.groove, back, 0.09, 0.07, 0.55)
        draw(P.stitches, back, 0.50, 0.42, 0.03)

        def edge(s, pts, much):
            """The pressed edge: a fine ridge, worn a little lighter, more in some places than in others."""
            d, u, _ = s.line(pts)
            k = much * smooth(0, 7, u) * (0.75 + 0.35 * np.sin(u / 3.1) * np.sin(u / 7.3 + 1))
            P.h[s.m] += 0.035 * k * bump(d, 0.17)
            P.lit[s.m] += 0.42 * k * bump(d, 0.16)
        draw(edge, down(m, at(88, m), last), 1.0)
        draw(edge, down(3 * m, at(86, 3 * m), last), 0.8)
    # the fly: a flap whose stitching runs down beside the seam and turns into it above the fork
    s = P.sheet["trousers_front_l"]
    L = s.p.P
    y, cm = L[..., 1], trousers.along(L)
    at = lambda h, a: (float(np.interp(-h, -y[:, 0], np.arange(len(y)))), float(np.interp(a, cm[np.abs(y[:, 0] - h).argmin()], np.arange(end + 1))))
    turn = [at(84.5 - 4.4 * np.sin(a), trousers.FLY * np.cos(a)) for a in np.radians(np.linspace(0, 90, 12))]
    flap = np.array([at(h, trousers.FLY) for h in np.linspace(93.4, 85, 14)] + turn)
    P.groove(s, flap, 0.09, 0.05, 0.22)
    P.stitches(s, flap, 0.28, 0.35, 0.02)
    front = np.c_[np.linspace(0, at(80.6, 0)[0], 60), np.zeros(60)]
    d, u, _ = s.line(front)
    P.h[s.m] += 0.07 * smooth(0.0, 0.08, d) * smooth(1.6, 0.3, d) * smooth(u.max(), u.max() - 1.5, u)      # its edge lies on the other leg
    r = P.sheet["trousers_front_r"]
    P.dark[r.m] += 0.30 * bump(r.line(front)[0], 0.30)


def shading(tx, pieces):
    """Light from the whole sky on the fine surface: (from afar, close by). Sleeves and trunk see each other only
    near the armhole, because the arms move."""
    V, T, kind = [], [], []
    n = 0
    for i, p in enumerate(pieces):
        P, u = p.P, p.use
        g = np.arange(u.size).reshape(u.shape) + n
        ok = u[:-1, :-1] & u[1:, :-1] & u[1:, 1:] & u[:-1, 1:]
        q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1)[ok]
        V.append(np.where(u[..., None], P, 0).reshape(-1, 3))
        T.append(np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        kind.append(np.full(len(T[-1]), i))
        n += u.size
    V, T, kind = np.concatenate(V), np.concatenate(T), np.concatenate(kind)
    names = np.array([p.name for p in pieces])
    limb = np.char.startswith(names, "sleeve") | np.char.startswith(names, "cuff")
    mid = V[T].mean(1)
    near = np.zeros(len(T), bool)
    for s in (1, -1):
        near |= cKDTree(gamemesh.LOOP[s]).query(mid)[0] < 4.0
    for a, b, ra, rb in PLAIN:
        v, t = capsule(a, b, ra, rb)
        k = np.clip((tx.P - a) @ np.subtract(b, a) / np.dot(np.subtract(b, a), np.subtract(b, a)), 0, 1)
        room = np.linalg.norm(tx.P - a - k[:, None] * np.subtract(b, a), axis=1) - ra - k * (rb - ra)
        for i in np.unique(tx.piece[room < 0.1]):                    # it has to stay inside the clothes, or it blackens them
            print("  warning: %s reaches %.2f cm into the plain body at %s" % (names[i], -room[tx.piece == i].min(), np.round(tx.P[tx.piece == i][room[tx.piece == i].argmin()], 1)))
        T = np.r_[T, t + len(V)]
        V = np.r_[V, v]
        kind, near = np.r_[kind, np.full(len(t), -1)], np.r_[near, np.zeros(len(t), bool)]
    out = np.ones((2, len(tx.t)))
    of_limb = np.where(kind >= 0, limb[np.maximum(kind, 0)], False)
    coarse = (tx.x % 2 == 0) & (tx.y % 2 == 0)                       # the wide shadows are soft: a quarter of the texels will do
    for arm in (False, True):
        pts = limb[tx.piece] == arm
        use = (of_limb == arm) | near
        if arm:
            use &= kind >= 0
        few = pts & coarse
        out[0, few] = light(tx.P[few], tx.N[few], V, T[use], at=(tx.x[few] // 2, tx.y[few] // 2))
        out[1, pts] = light(tx.P[pts], tx.N[pts], V, T[use], 40, 0.25, 2.6, 0.04, (tx.x[pts], tx.y[pts]))
        if not arm:                                                  # where the hanging sleeve touches the back it leaves a black spot, seen when the arm moves away
            touch = pts & (np.minimum(*(cKDTree(gamemesh.LOOP[s]).query(tx.P)[0] for s in (1, -1))) < 8)
            few, use = touch & coarse, use & ~of_limb
            out[0, few] = 0.3 * out[0, few] + 0.7 * light(tx.P[few], tx.N[few], V, T[use], at=(tx.x[few] // 2, tx.y[few] // 2))
            out[1, touch] = 0.3 * out[1, touch] + 0.7 * light(tx.P[touch], tx.N[touch], V, T[use], 40, 0.25, 2.6, 0.04, (tx.x[touch], tx.y[touch]))
    # the trousers: a hard black edge under the jacket would stay where it is while both move, so its shadow is only faint
    legs = np.char.startswith(names, "trousers")
    pts, use = legs[tx.piece], (kind < 0) | legs[np.maximum(kind, 0)]
    few = pts & coarse
    out[0, few] = 0.25 * out[0, few] + 0.75 * light(tx.P[few], tx.N[few], V, T[use], at=(tx.x[few] // 2, tx.y[few] // 2))
    out[1, pts] = light(tx.P[pts], tx.N[pts], V, T[use], 40, 0.25, 2.6, 0.04, (tx.x[pts], tx.y[pts]))
    im = tx.image(np.where(coarse, out[0], np.nan), np.nan)
    at = distance_transform_edt(np.isnan(im), return_indices=True)[1]
    out[0] = im[tuple(at)][tx.y, tx.x]
    return out


def curvature(tx, N, sigma):
    """How much the surface bends out (+) or in (-), per cm, seen at a scale of sigma texels."""
    im = tx.image(tx.blur(N, sigma) if sigma else N)
    gu = np.gradient(im, axis=1)[tx.y, tx.x]
    gv = np.gradient(im, axis=0)[tx.y, tx.x]
    return (gu * tx.Pu).sum(1) + (gv * tx.Pv).sum(1)


def bends(P, N, n=30):
    """How a grid of cloth folds, on the grid itself (its first and last n columns are only there for the smoothing): bend
    at 0.35 and at 1.3 cm (out +, in -, per cm), and the normal without the limb's own roundness."""
    P, N = (np.where(np.isfinite(a), a, 0) for a in (P, N))
    Pu, Pv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    u, v = (np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 0.02) for a in (Pu, Pv))
    blur = lambda cm: unit(gaussian_filter(N, (cm / np.median(v), cm / np.median(u), 0), mode="nearest"))
    out = []
    for cm in (0.35, 1.3):
        q = blur(cm)
        out.append((np.gradient(q, axis=1) * Pu / u ** 2 + np.gradient(q, axis=0) * Pv / v ** 2).sum(-1))
    return np.dstack([*out, blur(0.17) - blur(3.6)])[:, n:-n]


def limbs(tx):
    """The folds of sleeves and trousers for each of their texels, and which texels those are. Taken from the grids: there a
    leg is whole, while on the texture its parts have borders and scales of their own. The cuffs count as limbs without folds. They are
    rings: shaded by their place on the texture they were light on one side of the ring's seam and dark on the other, a hard edge that only
    a white shirt had hidden. They keep their creases and what the sky and the sleeve do to them."""
    out, on, n = np.zeros((len(tx.t), 5), np.float32), np.zeros(len(tx.t), bool), 30
    by, F = {p.name: p for p in tx.pieces}, {}
    for tag, o in ("lr", "rl"):
        a, b = by["trousers_front_" + tag], by["trousers_front_" + o]
        F[tag] = bends(*(trousers.around(x, trousers.FINE, y, n) for x, y in ((a.P, b.P), (a.n, b.n))))
    for i, p in enumerate(tx.pieces):
        m = tx.piece == i
        if p.name.startswith("trousers"):
            out[m] = on_grid(F[p.name[-1]], tx.rc[m])
        elif p.name.startswith("sleeve"):
            out[m] = drawn(p, tx.P[m], tx.rc[m], n)
        elif not p.name.startswith("cuff"):
            continue
        on |= m
    return out, on


def on_grid(F, rc):
    """What stands on a piece's fine grid, at the places (row, column) rc."""
    at = [np.clip(x, 0, k - 1) for x, k in zip(rc.T, F.shape)]
    return np.stack([map_coordinates(F[..., c], at, order=1) for c in range(F.shape[-1])], 1)


def drawn(p, P, rc, n):
    """The folds of a sleeve as they are painted, at its points P, places rc (DRAWN has the numbers). The light draws low folds well by
    itself. Painted as the trousers' are, every shallow hollow got dark, whether it had an edge or not, and the whole round of the arm light but
    for the crook and the armpit: soft dark patches, like stains. So the paint keeps to what bends more sharply than the cloth close by, the
    thin light line on a ridge and the crease beside it, and else only strengthens the light from above on the form. In the crook of a hanging
    arm every fold lies across the light, and painted in full it was a black bar. And no hollow takes away more than about a quarter: the few
    deepest stood out as dark spots."""
    F = bends(*(np.concatenate([a[:, -n - 1:-1], a, a[:, 1:n + 1]], 1) for a in (p.P, p.n)))
    if not DRAWN:
        return on_grid(F, rc)
    from sleeves import place                                        # here, because a garment may make its sleeves in another way
    fine, relief, close, held, deepest = (DRAWN[k] for k in ("fine", "relief", "close", "held", "deepest"))
    to_a_cm = [1 / np.median(np.linalg.norm(np.diff(p.P, axis=k), axis=-1)) for k in (0, 1)]      # rows and columns
    F[..., 1] = gaussian_filter(F[..., 0], [close * k for k in to_a_cm], mode=("nearest", "wrap"))
    f = on_grid(F, rc)
    cm, angle, _, _ = place(P, p.side)
    hem = smooth(42.5, 45.5, cm)                                     # the turned hem bends and leans more than any fold: it would get a dark band above it
    f[:, 0] -= f[:, 1] * (1 - hem)
    crook = smooth(14, 19, cm) * smooth(33, 27, cm) * smooth(5, 50, angle) * smooth(180, 150, angle)
    f = f * [fine, 0, relief, relief, relief] * (1 - held * crook)[:, None] * np.c_[np.ones((len(f), 2)), np.tile(1 - 0.75 * hem, (3, 1)).T]
    low = f[:, 2:] @ unit(np.array([0, 0.80, -0.60]))
    dark = 0.243 * np.clip(-f[:, 0] / 0.8, 0, 1) + 0.42 * np.clip(-1.26 * low, 0, 0.8)      # what write() will take away for bend and slope
    less = deepest * np.tanh(dark / deepest) / np.maximum(dark, 1e-6)
    f[:, 0] = np.where(f[:, 0] < 0, np.maximum(f[:, 0], -0.8) * less, f[:, 0])
    f[:, 2:] *= np.where(low < 0, less, 1)[:, None]
    return f


def sky(tx, ao):
    """Below the armpit the light that the sky cannot reach is painted by a share only (ARMPIT has the numbers): in the sleeves' own shallow
    hollows it made a soft dark patch each. And in the armpit itself never quite black: sleeve and trunk touch there on a hanging arm, whose own
    shadow is dark enough, and with a lifted hat the painted black was a hole. So was what one sees of the facing, past the far lapel."""
    from sleeves import place
    kept, armpit, least = (ARMPIT[k] for k in ("kept", "below", "least"))
    far, near = (a.copy() for a in ao)
    for i, p in enumerate(tx.pieces):
        m = tx.piece == i
        if p.name.startswith("sleeve"):
            much = 1 - (1 - kept) * smooth(*armpit, place(tx.P[m], p.side)[0])
            if hasattr(p, "inner"):                                  # from this row on it is the inside: all of its shade
                much = np.maximum(much, smooth(0, 0.3, tx.rc[m, 0] - p.inner))
            far[m], near[m] = 1 - (1 - far[m]) * much, 1 - (1 - near[m]) * much
        if p.name.startswith("facing"):
            far[m], near[m] = np.maximum(far[m], INSIDE[0]), np.maximum(near[m], INSIDE[1])
        if SOFT and p.name.startswith(("front", "back")):              # nor what little sky a shallow fold loses; the shadows under lapel and flap stay
            far[m] = 1 - (1 - far[m]) * (1 - 0.7 * smooth(0.55, 0.85, far[m]))
        if p.name.startswith(("sleeve", "front", "back")):
            x, y, _ = np.abs(tx.P[m]).T
            top = (150, 140) if p.name.startswith("sleeve") else (133, 128)      # on the trunk only beside the armpit: further up lies the lapel's point with its shadow
            under = smooth(12, 15, x) * smooth(112, 118, y) * smooth(*top, y)
            far[m], near[m] = np.maximum(far[m], least[0] * under), np.maximum(near[m], least[1] * under)
    return far, near


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def noise(tx, rng, sigma):
    """Soft random relief in texture space, scaled to one."""
    im = gaussian_filter(rng.standard_normal((tx.S, tx.S)).astype(np.float32), sigma, mode="wrap")
    return (im / im.std())[tx.y, tx.x]


SATIN = np.array([0.245, 0.245, 0.255])                              # the jacket's lining, the same in every cloth


def main(out, size, again=False):
    out = Path(out)
    G = pickle.load(open(WORK + "/game.pkl", "rb"))
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    J, X = d["jacket"], d["laid"]
    gamemesh.armhole(J, X)
    tx = Texels({**G, **G["made"]}, pieces, size)                    # the relief is measured on the sleeves as they were made
    print("texels %d, skinning off by %.3f cm, %.2f degrees" % (len(tx.t), *tx.off))
    P = Paint(tx)
    tailor(P, J)
    legwork(P)
    rng = np.random.default_rng(7)
    px = size / 2048
    kind = np.array([p.kind for p in pieces])[tx.piece]
    # the cloth is never quite flat
    P.h += np.where(kind == "wool", (0.010 * noise(tx, rng, 9 * px) + 0.012 * noise(tx, rng, 22 * px)) * (1 - P.button), 0)
    P.h += np.where((kind == "shirt") | (kind == "square"), 0.006 * noise(tx, rng, 12 * px), 0)
    N = tx.bend(tx.N, P.h)
    n = tx.tangent(N)
    store = WORK + "/light.npy"
    ao = np.load(store) if again else shading(tx, pieces)
    np.save(store, ao)
    ao = np.stack([tx.blur(ao[0], 2.0 * px), tx.blur(ao[1], 0.8 * px)])
    write(out, tx, P, N, n, sky(tx, ao), kind)


def write(out, tx, P, N, n, ao, kind):
    px = tx.S / 2048
    wool, shirt, tie, button, lining, square = (kind == k for k in ("wool", "shirt", "tie", "button", "lining", "square"))
    linen = shirt | square
    sewn = np.where(wool, P.button, 0)                               # small buttons on the cloth
    # normal: x in red and green, y in alpha, as the game's own
    xy = np.clip(np.where(n[:, 2:] < 0.05, unit(np.c_[n[:, :2], np.zeros(len(n))])[:, :2], n[:, :2]), -0.97, 0.97)
    im = tx.spread(tx.image(np.c_[xy[:, 0], xy[:, 0], np.full(len(n), -1.0), -xy[:, 1]])) * 0.5 + 0.5
    dds.save(str(out / (NAME + "_normal.dds")), im * 255, "DXT5")
    # properties: specular, metalness, roughness (the cloth pattern brings its own)
    rough = np.select([wool, linen, tie, button, lining], [0.80 - 0.25 * sewn, 0.84, 0.52, 0.52, 0.62])
    spec = np.select([wool, linen, tie, button, lining], [0.04 * sewn, 0.0, 0.10, 0.04, 0.04])
    im = tx.spread(tx.image(np.c_[0 * rough, spec, 0.70 * tie, rough]))      # silk shines in its own colour, as the game's
    dds.save(str(out / (NAME + "_properties.dds")), im * 255, "DXT5")
    mask = np.c_[P.wool * (1 - P.button) * ~(shirt | tie | button), tie, shirt, square]      # the fourth slot is white in every variation
    dds.save(str(out / (NAME + "_masks.dds")), tx.spread(tx.image(mask)) * 255, "DXT5")
    # painted shade: light from the sky, close shadows, folds lit from above, worn edges
    c1, c2, c3 = (curvature(tx, N, k * px) for k in (1.2, 6, 20))
    ridge = np.clip(c1 / 3.0, 0, 1) * 0.55 + np.clip(c2 / 0.7, 0, 1) * 0.45
    valley = np.clip(-c1 / 3.0, 0, 1) * 0.40 + np.clip(-c2 / 0.7, 0, 1) * 0.35 + np.clip(-c3 / 0.35, 0, 1) * 0.30
    crown = np.clip(c3 / 0.35, 0, 1)
    relief = tx.blur(N, 2.5 * px) - tx.level(N, 55 * px)
    lit = np.clip(relief @ unit(np.array([0, 0.80, -0.60])), -0.6, 0.6)
    far, near = ao
    # sleeves and trousers fold more and hang in the shade: their folds are painted as the game's are, a thin light line on
    # each ridge and a dark hollow beside it
    f, limb = limbs(tx)
    legs = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith("trousers")])
    far = np.where(legs, 0.30 + 0.70 * far, far)
    up = lambda k: np.clip(f[:, 0] / k, 0, 1)
    k = np.where(legs, 0.48, 1.05)                                   # the pressed legs quieter than the sleeves
    ridge = np.where(limb, 0.30 * np.clip(c1 / 3.0, 0, 1) + 1.5 * k * up(0.9) ** 1.3, ridge)
    valley = np.where(limb, 0.40 * np.clip(-c1 / 3.0, 0, 1) + 0.55 * k * up(-0.8) + 0.50 * k * np.clip(-f[:, 1] / 0.30, 0, 1), valley)
    crown = np.where(limb, np.clip(f[:, 1] / 0.35, 0, 1), crown)
    lit = np.where(limb, np.clip(1.2 * k * (f[:, 2:] @ unit(np.array([0, 0.80, -0.60]))), -0.8, 0.8), lit)
    if SOFT:
        trunk = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith(("front", "back"))])
        broad = 0.30 * np.clip(-c3 / 0.35, 0, 1)
        soft = 0.42 * (broad + np.clip(-lit, 0, 1))
        less = np.where(trunk, SOFT * np.tanh(soft / SOFT) / np.maximum(soft, 1e-6), 1)
        valley, lit = valley - np.where(trunk, broad * (1 - less), 0), np.where(lit < 0, lit * less, lit)
    # the inside of the legs: dark towards the seam, from the pressed crease on
    v = tx.rc[:, 1] / (trousers.PANEL * trousers.FINE)
    v = np.minimum(v, 4 - v)
    inner = legs * (0.08 * (v < 1) + 0.36 * smooth(1.0, 0.15, v)) * smooth(80, 70, tx.P[:, 1]) * (0.55 + 0.45 * smooth(25, 60, tx.P[:, 1]))
    np.savez(WORK + "/shade.npz", ridge=ridge.astype(np.float32), valley=valley.astype(np.float32), lit=lit.astype(np.float32), crown=crown.astype(np.float32), far=far, near=near)
    dark = 1 - np.clip(P.dark, 0, 0.85)
    rng = np.random.default_rng(3)
    hand = 1 + 0.012 * noise(tx, rng, 28 * px) + 0.014 * noise(tx, rng, 7 * px)
    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.10 * crown) * (1 + 0.42 * lit) * (1 - inner) * dark * hand
    # everything is painted undyed: colours come from the accessory variations (dyes.py)
    v = np.clip(WOOL * shade + (0.16 * ridge + P.lit) * (0.35 + 0.65 * near), 0.02, 0.98)
    dusk = (1 - np.clip(v / WOOL, 0, 1))[:, None]
    col = v[:, None] * (1 + dusk * np.array([0.05, -0.05, 0.08]))
    horn = (0.080 + 0.06 * ridge)[:, None] * np.array([1.06, 0.92, 0.82]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]
    horn = horn + (0.16 - horn) * 0.7 * P.thread[:, None]
    col = np.where((wool & (sewn > 0))[:, None], col * (1 - sewn[:, None]) + horn * sewn[:, None], col)
    w = np.clip((0.46 + 0.54 * far) * (0.55 + 0.45 * near) * (1 - 0.40 * valley) * (1 + 0.45 * lit) * dark, 0, 1.05)
    white = LINEN * w[:, None] * (np.array([1.0, 0.99, 0.965]) - (1 - np.clip(w, 0, 1))[:, None] * np.array([0.0, 0.05, 0.13]))
    col = np.where(linen[:, None], white, col)
    t = np.clip((0.44 + 0.56 * far ** 0.9) * (0.58 + 0.42 * near) * (1 - 0.45 * valley) * (1 + 0.6 * lit) * dark, 0, 1.2) + 0.15 * ridge
    col = np.where(tie[:, None], SILK * t[:, None], col)
    col = np.where(button[:, None], horn, col)
    col = np.where(lining[:, None], SATIN * (0.35 + 0.65 * v / WOOL)[:, None], col)
    dds.save(str(out / (NAME + "_diffuse.dds")), tx.spread(tx.image(np.clip(col, 0, 1))) * 255, "DXT1")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
