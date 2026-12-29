"""Paints the textures from the fine surface: seams, stitches and folds in the normal map, shading and colour in the
diffuse, properties, and the mask that says where the game lays its cloth pattern.
Step 6:  python3 bake.py OUT_DIR [size]
"""
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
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
        a, b, e = f.at_xyz(8.6 * s, 123.5), f.at_xyz(9.0 * s, 108.5), f.at_xyz(9.4 * s, 93.5)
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
    # buttonholes: the closed button sits at the front end of its hole, the lower hole is empty; one in the lapel
    from form import BUTTON_Y, swing
    from suit_parts import LOW_BUTTON_Y
    f = P.sheet["front_l"]
    buttonhole(P, f, f.at_xyz(-0.2, BUTTON_Y), f.at_xyz(2.15, BUTTON_Y - 0.05))
    x = float(swing(LOW_BUTTON_Y))
    buttonhole(P, f, f.at_xyz(x - 0.15, LOW_BUTTON_Y + 0.1), f.at_xyz(x + 2.05, LOW_BUTTON_Y + 0.05))
    f = P.sheet["lapel_l"]
    buttonhole(P, f, f.at_xyz(11.0, 133.2), f.at_xyz(9.05, 133.9))
    for name in ("button_0", "button_1"):
        holes(P, P.sheet[name])
    # four buttons at each cuff, along the seam at the back of the arm, and the slit beside them
    for tag, s in (("l", 1), ("r", -1)):
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        row = na - 9
        ring = v.p.P[row, :W]
        step = np.linalg.norm(np.diff(ring[:3], axis=0), axis=1).mean()
        outer = 1 if (ring[int(1.5 / step), 0] - ring[-int(1.5 / step), 0]) * s > 0 else -1
        col = lambda cm: cm / step if outer > 0 else W - cm / step
        down = np.linalg.norm(np.diff(v.p.P[na - 60:na + 1, int(col(1.4)) % W], axis=0), axis=1).mean()
        for i in range(4):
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
    # trousers: crotch and inside seam, outside seam, the edge of the pressed creases worn a little lighter
    for tag in "lr":
        s = P.sheet["trousers_" + tag]
        y, w = trousers.heights(len(s.p.P)), s.p.P.shape[1] - 1
        for side in (0, w):
            P.groove(s, line([0, len(y) - 1], side, 240), 0.10, 0.06, 0.50)
        k = smooth(trousers.CURVE + 2, trousers.FORK - 3, y)
        crease = np.stack([np.arange(len(y)), trousers.fore(k) * w], 1)[y < 86]
        d, u, _ = s.line(crease)
        P.h[s.m] += 0.03 * bump(d, 0.16) * smooth(0, 9, u)
        P.lit[s.m] += 0.26 * bump(d, 0.15) * smooth(0, 9, u)
    # the fly: a flap whose stitching runs down beside the seam and turns into it above the fork
    s = P.sheet["trousers_l"]
    cm = np.c_[np.zeros(len(y)), np.cumsum(np.linalg.norm(np.diff(s.p.P, axis=1), axis=2), 1)]
    at = lambda h, a: (float(np.interp(-h, -y, np.arange(len(y)))), float(np.interp(a, cm[np.abs(y - h).argmin()], np.arange(w + 1))))
    t = np.radians(np.linspace(0, 90, 12))
    turn = [at(85.5 - 4.2 * np.sin(a), trousers.FLY * np.cos(a)) for a in t]
    flap = np.array([at(h, trousers.FLY) for h in np.linspace(trousers.TOP, 86, 10)] + turn)
    P.groove(s, flap, 0.09, 0.05, 0.34)
    P.stitches(s, flap, 0.28, 0.35, 0.02)
    d, u, _ = s.line(line([0, at(82, 0)[0]], 0))
    P.h[s.m] += 0.07 * smooth(0.0, 0.08, d) * smooth(1.6, 0.3, d) * smooth(u.max(), u.max() - 1.5, u)      # its edge lies on the other leg
    P.dark[P.sheet["trousers_r"].m] += 0.30 * bump(P.sheet["trousers_r"].line(line([0, at(82, 0)[0]], 0))[0], 0.30)
    for tag in "lr":
        s = P.sheet["shirt_collar_" + tag]
        e = edges(s)
        P.stitches(s, np.r_[e["top"], e["last"]], 0.55, 0.22, 0.012)
        c = P.sheet["cuff_" + tag]
        nr, nw = c.p.P.shape[0] - 5, c.p.P.shape[1] - 1
        P.stitches(c, line(nr - 1, [0, nw]), 0.5, 0.22, 0.012)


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
        near |= cKDTree(gamemesh.LOOP[s][0]).query(mid)[0] < 4.0
    # a plain body, neck and head. Thighs and hips lie inside the trousers: where such a stand-in cuts through the cloth,
    # rays that start on the cut hit it at once and leave a dotted dark line
    thigh = [((9 * s, 79, -0.5), (10.6 * s, 46, 1.2), 6.0, 5.0) for s in (1, -1)]
    for a, b, ra, rb in (*thigh, ((-4.5, 91, -1), (4.5, 91, -1), 7.5, 7.5), ((0, 96, -4), (0, 122, -4.2), 10, 10.2), ((0, 134, -1.5), (0, 156, -4.6), 5.6, 5.6), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)):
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
        out[0, few] = light(tx.P[few], tx.N[few], V, T[use])
        out[1, pts] = light(tx.P[pts], tx.N[pts], V, T[use], 40, 0.25, 2.6, 0.04)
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


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def noise(tx, rng, sigma):
    """Soft random relief in texture space, scaled to one."""
    im = gaussian_filter(rng.standard_normal((tx.S, tx.S)).astype(np.float32), sigma, mode="wrap")
    return (im / im.std())[tx.y, tx.x]


SATIN = np.array([0.245, 0.245, 0.255])                              # the jacket's lining, the same in every cloth
SOFT = dict(sleeve=0.80)                                             # the simulated creases of the sleeves are crisper than worsted wool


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
    rng = np.random.default_rng(7)
    px = size / 2048
    kind = np.array([p.kind for p in pieces])[tx.piece]
    # the cloth is never quite flat
    P.h += np.where(kind == "wool", (0.010 * noise(tx, rng, 9 * px) + 0.012 * noise(tx, rng, 22 * px)) * (1 - P.button), 0)
    P.h += np.where(kind == "shirt", 0.006 * noise(tx, rng, 12 * px), 0)
    calm = np.array([SOFT.get(p.name[:6], 1.0) for p in pieces])[tx.piece][:, None]
    N = tx.bend(unit(tx.basis[:, 2] * (1 - calm) + tx.N * calm), P.h)
    n = tx.tangent(N)
    store = WORK + "/light.npy"
    ao = np.load(store) if again else shading(tx, pieces)
    np.save(store, ao)
    ao = np.stack([tx.blur(ao[0], 2.0 * px), tx.blur(ao[1], 0.8 * px)])
    write(out, tx, P, N, n, ao, kind)


def write(out, tx, P, N, n, ao, kind):
    px = tx.S / 2048
    wool, shirt, tie, button, lining = (kind == k for k in ("wool", "shirt", "tie", "button", "lining"))
    sewn = np.where(wool, P.button, 0)                               # small buttons on the cloth
    # normal: x in red and green, y in alpha, as the game's own
    xy = np.clip(np.where(n[:, 2:] < 0.05, unit(np.c_[n[:, :2], np.zeros(len(n))])[:, :2], n[:, :2]), -0.97, 0.97)
    im = tx.spread(tx.image(np.c_[xy[:, 0], xy[:, 0], np.full(len(n), -1.0), -xy[:, 1]])) * 0.5 + 0.5
    dds.save(str(out / (NAME + "_normal.dds")), im * 255, "DXT5")
    # properties: specular, metalness, roughness (the cloth pattern brings its own)
    rough = np.select([wool, shirt, tie, button, lining], [0.80 - 0.25 * sewn, 0.84, 0.52, 0.52, 0.62])
    spec = np.select([wool, shirt, tie, button, lining], [0.04 * sewn, 0.0, 0.10, 0.04, 0.04])
    im = tx.spread(tx.image(np.c_[0 * rough, spec, 0.70 * tie, rough]))      # silk shines in its own colour, as the game's
    dds.save(str(out / (NAME + "_properties.dds")), im * 255, "DXT5")
    mask = np.c_[P.wool * (1 - P.button) * ~(shirt | tie | button), tie, shirt, np.zeros(len(n))]
    dds.save(str(out / (NAME + "_masks.dds")), tx.spread(tx.image(mask)) * 255, "DXT5")
    # painted shade: light from the sky, close shadows, folds lit from above, worn edges
    c1, c2, c3 = (curvature(tx, N, k * px) for k in (1.2, 6, 20))
    ridge = np.clip(c1 / 3.0, 0, 1) * 0.55 + np.clip(c2 / 0.7, 0, 1) * 0.45
    valley = np.clip(-c1 / 3.0, 0, 1) * 0.40 + np.clip(-c2 / 0.7, 0, 1) * 0.35 + np.clip(-c3 / 0.35, 0, 1) * 0.30
    crown = np.clip(c3 / 0.35, 0, 1)
    relief = tx.blur(N, 2.5 * px) - tx.blur(N, 55 * px)
    lit = np.clip(relief @ unit(np.array([0, 0.80, -0.60])), -0.6, 0.6)
    far, near = ao
    legs = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith("trousers")])
    far = np.where(legs, 0.30 + 0.70 * far, far)
    ridge, lit, valley = ridge * (1 + 1.2 * legs), lit * (1 + 0.8 * legs), valley * (1 + 0.4 * legs)      # they lie in the jacket's shadow: folds need paint to show
    np.savez(WORK + "/shade.npz", ridge=ridge.astype(np.float32), valley=valley.astype(np.float32), lit=lit.astype(np.float32), crown=crown.astype(np.float32), far=far, near=near)
    dark = 1 - np.clip(P.dark, 0, 0.85)
    rng = np.random.default_rng(3)
    hand = 1 + 0.012 * noise(tx, rng, 28 * px) + 0.014 * noise(tx, rng, 7 * px)
    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.10 * crown) * (1 + 0.42 * lit) * dark * hand
    # everything is painted undyed: colours come from the accessory variations (dyes.py)
    v = np.clip(WOOL * shade + (0.16 * ridge + P.lit) * (0.35 + 0.65 * near), 0.02, 0.98)
    dusk = (1 - np.clip(v / WOOL, 0, 1))[:, None]
    col = v[:, None] * (1 + dusk * np.array([0.05, -0.05, 0.08]))
    horn = (0.080 + 0.06 * ridge)[:, None] * np.array([1.06, 0.92, 0.82]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]
    horn = horn + (0.16 - horn) * 0.7 * P.thread[:, None]
    col = np.where((wool & (sewn > 0))[:, None], col * (1 - sewn[:, None]) + horn * sewn[:, None], col)
    w = np.clip((0.46 + 0.54 * far) * (0.55 + 0.45 * near) * (1 - 0.40 * valley) * (1 + 0.45 * lit) * dark, 0, 1.05)
    white = LINEN * w[:, None] * (np.array([1.0, 0.99, 0.965]) - (1 - np.clip(w, 0, 1))[:, None] * np.array([0.0, 0.05, 0.13]))
    col = np.where(shirt[:, None], white, col)
    t = np.clip((0.44 + 0.56 * far ** 0.9) * (0.58 + 0.42 * near) * (1 - 0.45 * valley) * (1 + 0.6 * lit) * dark, 0, 1.2) + 0.15 * ridge
    col = np.where(tie[:, None], SILK * t[:, None], col)
    col = np.where(button[:, None], horn, col)
    col = np.where(lining[:, None], SATIN * (0.35 + 0.65 * v / WOOL)[:, None], col)
    dds.save(str(out / (NAME + "_diffuse.dds")), tx.spread(tx.image(np.clip(col, 0, 1))) * 255, "DXT1")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
