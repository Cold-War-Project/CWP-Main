"""Paints the field jacket's textures: as the common bake.py, with a field jacket's seams and washed cotton instead of worsted.
Step 6:  python3 run.py field bake OUT_DIR [size]

The mask: red = jacket, green = trousers, blue = undershirt, alpha = the cloth's inner side, where nothing is printed."""
import pickle
import sys
from pathlib import Path

import numpy as np

import dds
import gamemesh
import trousers
from body import WORK
from common import common
from dyes import COTTON, TEE
from export import NAME
from form import CORD_Y, HEM_Y
from stand import step
from suit_drape import CORD, sleeve_axis
from surface import unit
from texels import Texels

suit = common("bake")
bump, smooth, edges, noise, curvature = suit.bump, suit.smooth, suit.edges, suit.noise, suit.curvature
STITCH = 0.34                                # cm from stitch to stitch


class Paint(suit.Paint):
    """The common brush, and what washed cotton needs besides."""

    def __init__(self, tx):
        super().__init__(tx)
        self.wool = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.kind == "cotton"]).astype(float)
        self.calm = np.zeros(len(tx.t))                              # where the wide soft shading gives way to single folds

    def pucker(self, s, line, seed, wide=0.75, much=0.030):
        """Beside a stitched seam the cloth has shrunk less than the thread: it lies in small ripples across the seam."""
        d, a, _ = s.line(line)
        rng = np.random.default_rng(seed)
        w = sum(np.sin(2 * np.pi * a / L + f) * k for L, f, k in zip(rng.uniform(0.75, 2.3, 6), rng.uniform(0, 2 * np.pi, 6), rng.uniform(0.6, 1.0, 6))) / 2.2
        k = bump(np.clip(d - 0.10, 0, None), wide)
        self.h[s.m] += much * k * w
        self.dark[s.m] += 0.12 * k * np.clip(-w, 0, 1)

    def felled(self, s, line, seed, dark=0.34, gaps=(0.16, 0.78), much=0.030):
        """A seam sewn down flat: a groove, two rows of stitches, ripples."""
        self.groove(s, line, 0.085, 0.055, dark)
        for g in gaps:
            self.stitches(s, line, g, STITCH, 0.022)
        self.pucker(s, line, seed, 0.85, much)

    def edged(self, s, line, seed, gaps=(0.22, 0.82), worn=0.09, much=0.022):
        """A finished edge: two rows of stitches along it, thick between them, and worn a little lighter on the very edge."""
        d, a, _ = s.line(line)
        for g in gaps:
            self.stitches(s, line, g, STITCH, 0.024)
        if len(gaps) > 1:
            self.h[s.m] += 0.018 * smooth(gaps[1] + 0.05, gaps[1] - 0.12, d)
        self.lit[s.m] += worn * bump(d, 0.13)
        self.pucker(s, line, seed, 0.8, much)

    def pressed(self, s, at, r=0.62):
        """A press stud under the cloth: a shallow round bump."""
        q = s.q - s.place([at])[0]
        d = np.hypot(*q.T)
        self.h[s.m] += 0.034 * smooth(r + 0.22, r - 0.20, d)
        self.dark[s.m] += 0.07 * bump(d - r - 0.10, 0.16)
        self.lit[s.m] += 0.03 * smooth(r, 0.2 * r, d)


def straight(r, c, n=100):
    """A line in (row, column): each a number, or some along the way."""
    t = np.linspace(0, 1, n)
    f = lambda a: np.interp(t, np.linspace(0, 1, np.size(a)), np.ravel(a)) if np.size(a) > 1 else np.full(n, float(np.ravel(a)[0]))
    return np.stack([f(r), f(c)], 1)


def gathers(P, s, line, seed, every=1.5, much=0.080):
    """The casing of the drawcord: two rows of stitches, and the folds the cord draws up, each for itself: narrow and sharp at the
    stitches, wider the further it runs, some short and some a hand long. They stand in bunches, because the cord is drawn by hand."""
    d, a, side = s.line(line, big=14.0)
    d = np.where(side > 0, d, -d)
    rng = np.random.default_rng(seed)
    L, f = rng.uniform(9, 26, 3), rng.uniform(0, 2 * np.pi, 3)
    tight = lambda x: np.clip(0.60 + 0.45 * sum(np.sin(2 * np.pi * x / l + g) for l, g in zip(L, f)) / 1.2, 0.12, 1.2)
    h, dark, lit = (np.zeros(len(d)) for _ in range(3))
    x0 = rng.uniform(0.2, 0.9)
    while x0 < a.max():
        for way, lo, hi in ((1, 2.4, 8.5), (-1, 1.8, 6.0)):
            long, lean, bow, w = rng.uniform(lo, hi), rng.normal(0, 0.13), rng.normal(0, 0.010), rng.uniform(0.20, 0.32)
            k = np.nonzero((d * way > -0.2) & (d * way < long) & (np.abs(a - x0) < 3.5))[0]
            up = np.clip(d[k] * way, 0, None)
            wide = w * (1 + 0.17 * up)
            x = np.abs(a[k] - x0 - lean * up - bow * up ** 2) / wide
            deep = tight(x0) * rng.uniform(0.55, 1.2) * smooth(0.0, 0.9, up) * smooth(long, 0.2 * long, up)
            crest, groove = np.exp(-x ** 2), np.exp(-((x - 1.8) / 0.75) ** 2)
            h[k] += much * deep * (crest - 0.55 * groove)
            dark[k] += 0.15 * deep * groove
            lit[k] += 0.035 * deep * crest
        x0 += every * rng.uniform(0.6, 1.5) * (1.55 - 0.75 * tight(x0))
    wave = sum(np.sin(2 * np.pi * a / l + g) for l, g in zip(rng.uniform(0.9, 1.9, 4), rng.uniform(0, 2 * np.pi, 4))) / 1.4
    P.h[s.m] += h + 0.022 * tight(a) * wave * bump(d, 1.0) + 0.05 * bump(d, 1.1)
    P.dark[s.m] += np.clip(dark, 0, 0.30) + 0.04 * bump(np.abs(d) - 1.75, 0.4)
    P.lit[s.m] += np.clip(lit, 0, 0.06)
    P.calm[s.m] = np.maximum(P.calm[s.m], np.where(d > 0, bump(np.clip(d - 3, 0, None), 5.0), bump(d, 4.5)))
    for g in (1.45, 1.65):
        e = np.abs(np.abs(d) - g)
        P.h[s.m] -= 0.026 * bump(e, 0.10) * (0.65 + 0.35 * np.cos(a * 2 * np.pi / STITCH))
        P.dark[s.m] += 0.14 * bump(e, 0.09)


# Creases across the band where the cord draws it in: cm above the cord, from its free edge (0) to its seam (1) or the other way,
# how far they reach, how much they climb (cm), depth
BENT = [(0.1, 0, 1.0, 0.5, 1.0), (1.9, 1, 0.75, 0.7, 0.8), (-1.7, 1, 0.8, -0.6, 0.85), (-3.3, 0, 0.55, -0.5, 0.5), (3.5, 0, 0.6, 0.6, 0.55)]


def across(P, s):
    """The band is stiff, but the cord draws it in as well: it creases there from its edges inwards."""
    p = s.p
    nr, nw = p.core
    Y = p.P[p.r0:p.r0 + nr, p.c0 + nw // 2, 1]
    for up, side, reach, climb, deep in BENT:
        r = p.r0 + float(np.interp(CORD_Y - CORD["low"] + up, Y, np.arange(nr)))
        t = np.linspace(0, reach, 60)
        rise = climb * (t / reach) ** 1.4 / np.linalg.norm(np.diff(p.P[p.r0 + nr // 3:p.r0 + nr // 3 + 9, p.c0 + nw // 2], axis=0), axis=1).mean()
        c = p.c0 + (t if side == 0 else 1 - t) * (nw - 1)
        d, a, way = s.line(np.c_[r + rise, c])
        k = deep * smooth(1.0, 0.35, a / max(a.max(), 1e-6)) if reach < 1 else deep * (0.55 + 0.45 * np.cos(np.pi * a / max(a.max(), 1e-6)) ** 2)
        P.h[s.m] += k * (0.050 * bump(d * np.where(way > 0, 1.0, 0.7) - 0.42, 0.34) - 0.085 * bump(d, 0.22))
        P.dark[s.m] += 0.34 * k * bump(d, 0.20)
        P.lit[s.m] += 0.05 * k * bump(d - 0.42, 0.26) * (way > 0)


def tailor(P, J):
    h, K = J.h, P.sheet["back"].p.K
    nf, ns, nl, nu, nb, na = (k * K for k in (h.nf, h.ns, h.nl, h.nu, h.nb, h.na))
    height = J.X[J.g[1]["low"][:, 0], 1]
    row = lambda y: float(np.interp(y, height, np.arange(len(height)))) * K      # of a height on the cut
    for i, (tag, s) in enumerate((("l", 1), ("r", -1))):
        f = P.sheet["front_" + tag]
        r0, c0, up = f.p.r0, f.p.c0, f.p.up
        side = c0 + nf + ns
        P.felled(f, straight([r0, up], side), 10 + i)
        P.felled(f, np.r_[straight(up, [side, c0 + nf], 40), straight([up, up + nu], c0 + nf, 80)], 12 + i, 0.45, much=0.024)      # armhole
        P.felled(f, straight(up + nu, [c0, c0 + nf]), 14 + i, 0.30, (0.16,))
        P.edged(f, straight([up + h.split * K, up + h.corner * K], c0, 60), 16 + i, (0.55,))
        P.stitches(f, straight(r0 + row(HEM_Y + 2.4), [c0, side], 140), 0.0, STITCH, 0.030)
        P.pucker(f, straight(r0 + row(HEM_Y + 1.2), [c0, side], 140), 18 + i, 1.3, 0.030)
        gathers(P, f, straight(r0 + row(CORD_Y), [c0, side], 160), 20 + i)
    b = P.sheet["back"]
    r0, up = b.p.r0, b.p.up
    for i, c in enumerate((0, 2 * nb)):
        P.felled(b, straight([r0, up], c), 30 + i)
        P.felled(b, straight([up, up + nu], c), 32 + i, 0.45, much=0.024)
        P.felled(b, straight(up + nu, [c, abs(c - nf)]), 34 + i, 0.30, (0.16,))
        # the pleat that gives the arms room: from the shoulder down behind the armhole, its edge lies outwards
        x = abs(c - np.array([nf * 0.22, nf * 0.24, nf * 0.27, nf * 0.31, nf * 0.36]))
        line = straight([up + nu, up + 0.55 * nu, up, up - 0.10 * nl, up - 0.20 * nl], x, 120)
        d, a, sd = b.line(line)
        L = a.max()
        out = np.where((sd > 0) == (i == 0), d, -d)
        k = smooth(L, L - 9.0, a) * smooth(0, 0.5, a)
        P.h[b.m] += k * 0.055 * smooth(-0.07, 0.07, out) * smooth(3.4, 0.2, np.clip(out, 0, None))
        P.dark[b.m] += k * 0.42 * bump(np.where(out < 0, d * 0.7, d * 1.6), 0.13)
        P.lit[b.m] += k * 0.07 * bump(out - 0.18, 0.14)
    P.stitches(b, straight(r0 + row(HEM_Y + 2.4), [0, 2 * nb], 200), 0.0, STITCH, 0.030)
    P.pucker(b, straight(r0 + row(HEM_Y + 1.2), [0, 2 * nb], 200), 36, 1.3, 0.030)
    gathers(P, b, straight(r0 + row(CORD_Y), [0, 2 * nb], 240), 22)
    for i, tag in enumerate("lr"):
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        d, a, _ = v.line(straight(0, [0, W], 200))                   # the sleeve's head swells over the armhole
        P.h[v.m] += -0.06 * bump(d, 0.13) + 0.04 * bump(d - 0.8, 0.6)
        P.dark[v.m] += 0.45 * bump(d, 0.13)
        P.pucker(v, straight(0, [0, W], 200), 40 + i, 0.9, 0.022)
        for c in (0, W):
            P.felled(v, straight([0, na], c), 42 + i, 0.30)
        down = np.linalg.norm(np.diff(v.p.P[na - 20:na + 1, W // 3], axis=0), axis=1).mean()
        P.stitches(v, straight(na - 2.4 / down, [0, W], 140), 0.0, STITCH, 0.030)
        P.pucker(v, straight(na - 1.2 / down, [0, W], 140), 44 + i, 1.3, 0.030)
    # ---- what is sewn on: every edge with its two rows of stitches
    s = P.sheet["band"]
    e = edges(s)
    P.edged(s, e["first"], 50)
    P.edged(s, e["last"], 51, (0.22,))
    P.edged(s, e["top"], 52, (0.4,))
    across(P, s)
    s = P.sheet["collar"]
    e = edges(s)
    P.edged(s, np.r_[e["top"], e["last"], e["bottom"][::-1]], 53)
    for i, tag in enumerate("lr"):
        for j, w in enumerate(("chest", "skirt")):
            s = P.sheet["%s_bag_%s" % (w, tag)]
            e = edges(s)
            P.edged(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 60 + 10 * i + j)
            s = P.sheet["%s_flap_%s" % (w, tag)]
            e = edges(s)
            P.edged(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 64 + 10 * i + j)
            P.edged(s, e["top"], 66 + 10 * i + j, worn=0.04)
            nr, nw = s.p.core
            P.pressed(s, (s.p.r0 + 0.80 * (nr - 1), s.p.c0 + 0.5 * (nw - 1)))
        s = P.sheet["strap_" + tag]
        e = edges(s)
        P.edged(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 80 + i, (0.22, 0.72))
        s = P.sheet["cuff_tab_" + tag]
        e = edges(s)
        P.edged(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 82 + i, (0.24,))
        for n in ("button_strap_", "cuff_button_"):
            suit.holes(P, P.sheet[n + tag], 0.85)
    legwork(P)


def legwork(P):
    """The trousers' seams. The parts of a leg share its grid: a line is given on that and drawn on each part it runs over."""
    end = 4 * trousers.PANEL * trousers.FINE
    for i, tag in enumerate("lr"):
        sheets = [P.sheet["trousers_%s_%s" % (n, tag)] for n in ("front", "back", "top", "low")]
        last = len(sheets[0].p.P) - 1
        for c, dark in ((0, 0.34), (end, 0.34), (end // 2, 0.32)):
            line = np.c_[np.linspace(0, last, 260), np.full(260, float(c))]
            r, q = np.round(line).astype(int).T
            for j, s in enumerate(sheets):
                on = np.nonzero(s.p.use[r, q])[0]
                if len(on) > 1:
                    P.felled(s, line[on[0]:on[-1] + 1], 90 + i + 2 * j, dark)


def crumple(tx, rng, px):
    """Washed cotton is never smooth: a net of faint creases with soft cloth between them, and an uneven surface. The creases have
    round backs: with sharp ones the light draws bright scratches on the cloth."""
    f = lambda s: noise(tx, rng, s * px)
    net = sum(k * (1 - np.clip(f(s) / 0.42, -1, 1) ** 2) ** 2 for s, k in ((17, 0.7), (26, 1.0), (44, 0.9)))
    where = np.clip(0.55 + 0.45 * f(110), 0.1, 1.5)                  # more in one place than in another
    return 0.017 * net * where + 0.009 * f(5) + 0.011 * f(14) + 0.006 * f(34)


def main(out, size, again=False):
    out = Path(out)
    G = pickle.load(open(WORK + "/game.pkl", "rb"))
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    J, X = d["jacket"], d["laid"]
    gamemesh.armhole(J, X)
    tx = Texels(G, pieces, size)
    print("texels %d, skinning off by %.3f cm, %.2f degrees" % (len(tx.t), *tx.off))
    P = Paint(tx)
    tailor(P, J)
    px = size / 2048
    kind = np.array([p.kind for p in pieces])[tx.piece]
    rng = np.random.default_rng(11)
    P.h += np.where(kind == "cotton", crumple(tx, rng, px), np.where(kind == "shirt", 0.008 * noise(tx, rng, 12 * px), 0))
    tx.N = unit(tx.N + 0.55 * P.calm[:, None] * (unit(tx.blur(tx.N, 22 * px)) - tx.N))        # the cloth that hangs over the cord: rounder,
    tx.N = unit(tx.N + np.c_[0 * P.calm, 0.85 * P.calm * np.clip(-tx.N[:, 1], 0, None), 0 * P.calm])      # and its lower side less turned down: it would look like dirt
    N = tx.bend(tx.N, P.h)
    store = WORK + "/light_%d.npy" % size
    ao = np.load(store) if again else suit.shading(tx, pieces)
    np.save(store, ao)
    ao = np.stack([tx.blur(ao[0], 2.0 * px), tx.blur(ao[1], 0.8 * px)])
    # deep in the crook of the arm the folds stand so steep on the mesh that single points of them flash: there it stays as it is
    arm = np.isin(tx.piece, [i for i, p in enumerate(pieces) if p.name.startswith("sleeve")])
    N = unit(N + (arm * step((0.40 - ao[0] * ao[1]) / 0.25))[:, None] * (tx.basis[:, 2] - N))
    n = tx.tangent(N)
    P.still = hanging(tx, J, X)
    write(out, tx, P, N, n, ao, kind)


def hanging(tx, J, X):
    """1 where a hanging arm shows the front of its upper sleeve, a little below 0 on the side that crossed arms show, 0 elsewhere.
    The folds from armpit and crook are painted more quietly on the one, where they would read as rungs, and firmly on the other."""
    out = np.zeros(len(tx.t))
    for i, p in enumerate(tx.pieces):
        if p.name.startswith("sleeve"):
            m = tx.piece == i
            a, c, side, front = (gamemesh.at_row(k, tx.rc[m, 0] / p.K) for k in sleeve_axis(X[J.g[p.side]["sleeve"]], p.side))
            q = tx.P[m] - c
            turn = np.degrees(np.arctan2((q * front).sum(1), (q * side).sum(1)))
            w = np.maximum(step((turn - 28) / 42), step((-140 - turn) / 25))
            w = w * (1 - 0.55 * step((a + 4) / 6)) - 0.25 * step((turn + 50) / 30) * (1 - w)
            out[m] = w * step((a + 27) / 6) * step((13 - a) / 6)
    return out


def inside(tx):
    """The cloth's inner side: of the collar, of the sleeves' ends, of the opening's edges."""
    names = np.array([p.name for p in tx.pieces])[tx.piece]
    r, c = tx.rc.T
    out = names == "stand"
    for p in tx.pieces:
        if p.name.startswith("sleeve"):                              # its last row runs back up inside, the one before is the turned edge
            out |= (names == p.name) & (r > len(p.P) - 1.6)
        if p.name.startswith("front"):
            out |= (names == p.name) & (c < 0.6)
    return out


def write(out, tx, P, N, n, ao, kind):
    px = tx.S / 2048
    cotton, shirt, button = (kind == k for k in ("cotton", "shirt", "button"))
    names = np.array([p.name for p in tx.pieces])[tx.piece]
    legs, within = np.char.startswith(names.astype(str), "trousers"), inside(tx)
    # normal: x in red and green, y in alpha, as the game's own
    xy = np.clip(np.where(n[:, 2:] < 0.05, unit(np.c_[n[:, :2], np.zeros(len(n))])[:, :2], n[:, :2]), -0.97, 0.97)
    im = tx.spread(tx.image(np.c_[xy[:, 0], xy[:, 0], np.full(len(n), -1.0), -xy[:, 1]])) * 0.5 + 0.5
    dds.save(str(out / (NAME + "_normal.dds")), im * 255, "DXT5")
    # properties: specular, metalness, roughness (the cloth pattern brings its own)
    rough = np.select([cotton, shirt, button], [0.88, 0.90, 0.55])
    im = tx.spread(tx.image(np.c_[0 * rough, 0.05 * button, 0 * rough, rough]))
    dds.save(str(out / (NAME + "_properties.dds")), im * 255, "DXT5")
    # the game lays the four cloths over one another in this order: one that ends inside a piece needs the other full below it, or
    # the bare paint shows as a white line where they meet
    mask = np.c_[cotton & ~legs, legs, shirt, cotton & within].astype(float)
    dds.save(str(out / (NAME + "_masks.dds")), tx.spread(tx.image(mask)) * 255, "DXT5")
    # painted shade: light from the sky, close shadows, hollows, folds lit from above, worn edges
    c1, c2, c3 = (curvature(tx, N, k * px) for k in (1.2, 6, 20))
    relief = tx.blur(N, 2.5 * px) - tx.blur(N, 60 * px)
    lit = np.clip(relief @ unit(np.array([0, 0.80, -0.60])), -0.6, 0.6)
    ridge = np.clip(c1 / 3.0, 0, 1) * 0.40 + np.clip(c2 / 0.8, 0, 1) * 0.50
    valley = np.clip(-c1 / 3.0, 0, 1) * 0.35 + np.clip(-c2 / 0.7, 0, 1) * 0.42 * (1 - 0.75 * P.calm) + np.clip(-c3 / 0.32, 0, 1) * 0.20 * (1 - 0.8 * P.calm)
    crown = np.clip(c3 / 0.35, 0, 1)
    far, near = ao
    near = near + P.calm * (tx.blur(near, 14 * px) - near)            # the hollow over the cord: spread, or it looks like dirt
    near = 1 - (1 - near) * (1 - 0.50 * P.calm)
    far = far + 0.6 * P.calm * (tx.blur(far, 26 * px) - far)
    lit = lit * (1 - 0.35 * P.calm)
    still = np.clip(P.still, 0, 1)
    near = near + 0.7 * still * (tx.blur(near, 12 * px) - near)
    near = 1 - (1 - near) * (1 - 0.40 * still)
    f, limb = suit.limbs(tx)
    far = np.where(legs, 0.30 + 0.70 * far, far)
    up = lambda k: np.clip(f[:, 0] / k, 0, 1)
    k = np.where(legs, 0.60, 0.85 * (1 - 0.55 * P.still))            # arms quieter than they look right here: the game's light falls harder
    fine = np.clip(c1 / 3.0, -1, 1) * (1 - 0.4 * P.still)
    ridge = np.where(limb, 0.30 * np.clip(fine, 0, 1) + 1.2 * k * up(1.0) ** 1.3, ridge)
    valley = np.where(limb, 0.35 * np.clip(-fine, 0, 1) + 0.50 * k * up(-0.8) + 0.50 * k * np.clip(-f[:, 1] / 0.30, 0, 1), valley)
    crown = np.where(limb, np.clip(f[:, 1] / 0.35, 0, 1), crown)
    lit = np.where(limb, np.clip(1.15 * k * (f[:, 2:] @ unit(np.array([0, 0.80, -0.60]))), -0.8, 0.8), lit)
    v = tx.rc[:, 1] / (trousers.PANEL * trousers.FINE)               # the inside of the legs lies in shadow
    v = np.minimum(v, 4 - v)
    inner = legs * (0.06 * (v < 1) + 0.36 * smooth(1.0, 0.15, v)) * smooth(80, 70, tx.P[:, 1]) * (0.55 + 0.45 * smooth(25, 60, tx.P[:, 1]))
    dark = 1 - np.clip(P.dark, 0, 0.85)
    # under a pocket or the band no light comes in, but the cloth there may show by a hair's breadth in some pose: no black
    trunk = np.isin(names, gamemesh.TRUNK)
    far, near = np.where(trunk, np.maximum(far, 0.34), far), np.where(trunk, np.maximum(near, 0.30), near)
    # nor in the slots beside the cuff's tab and under the end of the shoulder strap: some poses open them to the light
    slot = np.char.startswith(names.astype(str), "sleeve") * smooth(102, 98, tx.P[:, 1])
    slot = np.maximum(slot, 1.1 * smooth(20, 21.5, np.abs(tx.P[:, 0])) * smooth(136.5, 138.5, tx.P[:, 1]))
    far, near = np.maximum(far, 0.55 * slot), np.maximum(near, 0.60 * slot)
    far = np.where(within, 0.75 * far, far)
    rng = np.random.default_rng(3)
    hand = 1 + 0.005 * noise(tx, rng, 70 * px) + 0.008 * noise(tx, rng, 22 * px) + 0.013 * noise(tx, rng, 5 * px)      # washed, but not blotchy
    shade = (0.15 + 0.85 * far ** 1.25) * (0.40 + 0.60 * near ** 1.1) * (1 - 0.46 * np.clip(valley, 0, 1)) * (1 + 0.06 * crown) * (1 + 0.46 * lit) * (1 - inner) * dark * hand
    v = np.clip(COTTON * shade + (0.17 * ridge + P.lit) * (0.35 + 0.65 * near), 0.02, 0.98)
    dusk = (1 - np.clip(v / COTTON, 0, 1))[:, None]
    col = v[:, None] * (1 + dusk * np.array([0.05, -0.04, 0.06]))
    horn = (0.105 + 0.06 * ridge)[:, None] * np.array([0.98, 1.0, 0.86]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]
    horn = horn + (0.17 - horn) * 0.6 * P.thread[:, None]
    w = np.clip((0.44 + 0.56 * far) * (0.52 + 0.48 * near) * (1 - 0.42 * valley) * (1 + 0.45 * lit) * dark, 0, 1.1)
    col = np.where(shirt[:, None], TEE * w[:, None], col)
    col = np.where(button[:, None], horn, col)
    dds.save(str(out / (NAME + "_diffuse.dds")), tx.spread(tx.image(np.clip(col, 0, 1))) * 255, "DXT1")
    np.savez(WORK + "/shade.npz", far=far, near=near, lit=lit.astype(np.float32), valley=valley.astype(np.float32), ridge=ridge.astype(np.float32))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
