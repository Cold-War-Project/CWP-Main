"""The cut of the jacket: a smooth design surface round the standing figure (arms down), left half.

All numbers are the tailor's: centimetres, x to the wearer's left, y up, z to the back. The figure is the
game's body in stand.py's pose. Grids are (row, column); rows run upwards.
"""
import threads  # before numpy
import numpy as np
from scipy.interpolate import CubicSpline
import scipy.sparse as sp
from scipy.sparse.linalg import factorized

# ---------------------------------------------------------------- lower body: level sections
#        y     a     zs     f      b    nf   nb        half width, depth where it is widest, front, back, roundness
SECTION = np.array([
    (69.0, 20.1, -0.6, -15.2, 12.6, 2.25, 2.35),
    (80.0, 19.6, -0.6, -15.7, 12.7, 2.25, 2.35),
    (88.0, 18.6, -0.8, -16.2, 12.0, 2.20, 2.35),
    (94.0, 17.5, -1.6, -16.6, 10.5, 2.15, 2.30),
    (100.0, 16.4, -2.6, -17.0, 8.6, 2.10, 2.25),
    (106.0, 15.8, -3.2, -17.3, 7.3, 2.08, 2.25),
    (112.0, 16.0, -3.2, -17.5, 7.3, 2.12, 2.35),
    (118.0, 16.7, -2.6, -17.4, 7.9, 2.20, 2.55),
    (125.0, 17.2, -1.6, -16.8, 8.2, 2.35, 2.75),
    (130.0, 17.6, -0.8, -15.9, 8.3, 2.50, 2.90),
])
_sec = CubicSpline(SECTION[:, 0], SECTION[:, 1:], bc_type="natural")


def section(y, q):
    """Point of the level section at height y; q: 0 = centre front, 1 = side, 2 = centre back (arrays)."""
    y, q = np.broadcast_arrays(np.asarray(y, float), np.asarray(q, float))
    a, zs, f, b, nf, nb = np.moveaxis(_sec(y), -1, 0)
    n = np.where(q <= 1, nf, nb)
    ang = np.pi / 2 * np.abs(q)
    sn, cs = np.abs(np.sin(ang)), np.cos(ang)
    x = a * sn ** (2 / n) * np.sign(q)
    d = np.abs(cs) ** (2 / n)
    z = np.where(cs >= 0, zs + (f - zs) * d, zs + (b - zs) * d)
    return np.stack([x, y, z], -1)


_q = np.linspace(-0.45, 2.0, 2451)


def at_x(y, x, back=False):
    """Section parameter q whose point has this x (front or back half)."""
    y, x = np.broadcast_arrays(np.asarray(y, float), np.asarray(x, float))
    out = np.empty(y.shape)
    for i in np.ndindex(y.shape):
        s = section(y[i], _q)[:, 0]
        m = _q >= 1 if back else _q <= 1
        k = np.argsort(s[m])
        out[i] = np.interp(x[i], s[m][k], _q[m][k])
    return out


# ---------------------------------------------------------------- the lines a tailor draws
NECK = np.array([8.0, 147.2, -0.6])          # neck point: shoulder seam meets collar seam
TIP = np.array([21.4, 143.1, -1.7])          # shoulder point: the sleeve drops from it, so it makes the corner of the outline
EDGE_X = -1.9                                # front edge, past the centre line
BREAK_Y = 109.5                              # where the lapel starts to roll
BUTTON_Y = 107.4
HEM_Y = 70.8
SWING = 0.155, 0.0042                        # how fast the fronts part below the closed button, and how much faster from 10 cm on
CORNER = 7.5                                 # radius of the rounded corner at the hem

ARMHOLE_FRONT = np.array([(16.95, 126.1, -7.0), (17.35, 129.6, -9.7), (18.45, 133.9, -10.4), (19.8, 138.2, -8.8), (20.95, 141.5, -5.2), TIP])
ARMHOLE_BACK = np.array([(17.65, 126.1, 4.0), (18.2, 129.9, 7.0), (19.2, 134.5, 7.8), (20.3, 138.8, 6.5), (21.1, 141.8, 3.0), TIP])
ARMHOLE_LOW = np.array([ARMHOLE_FRONT[0], (17.1, 124.9, -4.1), (17.3, 124.7, -1.3), (17.5, 125.0, 1.6), ARMHOLE_BACK[0]])


def curve(points, n=None, t=None, tangents="not-a-knot"):
    """Spline through points; n samples at equal arc length, or at arc fractions t."""
    p = np.asarray(points, float)
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** 0.75)]
    s = CubicSpline(k, p, bc_type=tangents if len(p) > 3 else "natural")
    d = s(np.linspace(0, k[-1], 2001))
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    t = np.linspace(0, 1, n) if t is None else np.asarray(t)
    return np.stack([np.interp(t * a[-1], a, d[:, i]) for i in range(3)], -1)


def roll_x(y):
    """x of the lapel's roll line at height y (front view)."""
    return np.interp(y, [BREAK_Y, NECK[1]], [EDGE_X, 7.3])


def swing(y):
    """How far the fronts part below the one button that is closed (the lower button of two stays open)."""
    d = np.clip(BUTTON_Y - 0.6 - np.asarray(y, float), 0, None)
    return SWING[0] * d * d / (d + 1.2) + SWING[1] * np.clip(d - 10, 0, None) ** 2


def edge_x(y):
    """x of the front edge below the break: the fronts part slowly, then the rounded quarter."""
    y, r = np.asarray(y, float), CORNER
    k = np.clip(y - HEM_Y, 0, r)
    return EDGE_X + swing(y) + 0.92 * (r - np.sqrt(r * r - (r - k) ** 2))


# front of the chest above the armhole line: depth z at (x, y)
CHEST_X = np.array([1.5, 4.0, 8.0, 12.0, 15.0, 17.5, 20.5])
CHEST_Y = np.array([125.0, 130.0, 135.0, 139.0, 142.0])
CHEST_Z = np.array([
    (-16.8, -16.8, -16.2, -14.6, -12.3, -8.6, -3.0),
    (-16.2, -16.2, -15.6, -14.0, -12.0, -9.7, -5.0),
    (-14.9, -14.8, -14.0, -12.5, -11.4, -10.4, -8.4),
    (-13.2, -13.0, -11.9, -10.6, -10.0, -9.4, -8.0),
    (-11.0, -10.6, -9.1, -8.2, -7.7, -7.1, -5.0)])
BACK_X = np.array([0.0, 4.0, 8.0, 12.0, 15.0, 18.0, 20.5])
BACK_Y = np.array([125.0, 130.0, 135.0, 139.0, 142.0])
BACK_Z = np.array([
    (8.1, 8.3, 8.4, 7.7, 5.9, 1.2, -4.0),
    (7.7, 8.2, 8.9, 8.8, 8.2, 7.1, 4.6),
    (7.0, 7.6, 8.6, 8.8, 8.6, 8.0, 7.0),
    (6.4, 7.1, 8.0, 8.1, 7.8, 7.1, 5.8),
    (5.9, 6.5, 7.1, 7.0, 6.4, 5.4, 3.0)])
from scipy.interpolate import RectBivariateSpline
chest_z = RectBivariateSpline(CHEST_Y, CHEST_X, CHEST_Z, kx=3, ky=3)
back_z = RectBivariateSpline(BACK_Y, BACK_X, BACK_Z, kx=3, ky=3)


def net(control, s_at, t_at, s, t):
    """Tensor spline through a control net control[row t][column s]."""
    c = np.asarray(control, float)
    a = CubicSpline(t_at, c, axis=0)(t)
    return CubicSpline(s_at, a, axis=1)(s)


# ---------------------------------------------------------------- the grid
class Half:
    """Left half of the jacket body and the left sleeve, as one connected quad mesh."""

    def __init__(self, cell=0.6):
        k = 0.6 / cell
        self.nf, self.ns, self.nn = int(26 * k), int(20 * k), int(14 * k)      # columns: front, side, neck part of the back
        self.nl, self.nu, self.na = int(88 * k), int(36 * k), int(92 * k)      # rows: hem to armhole, armhole to shoulder, sleeve
        nf, ns, nn, nl, nu, na = self.nf, self.ns, self.nn, self.nl, self.nu, self.na
        self.nb = nb = nf + nn
        nj = nf + ns + nb
        n = 0
        self.low = np.arange((nl + 1) * (nj + 1)).reshape(nl + 1, nj + 1)
        n = self.low.size
        self.front = np.empty((nu + 1, nf + 1), int)
        self.front[0] = self.low[-1, :nf + 1]
        self.front[1:] = np.arange(nu * (nf + 1)).reshape(nu, -1) + n
        n += nu * (nf + 1)
        self.back = np.empty((nu + 1, nb + 1), int)
        self.back[0] = self.low[-1, nf + ns:]
        self.back[1:-1] = np.arange((nu - 1) * (nb + 1)).reshape(nu - 1, -1) + n
        n += (nu - 1) * (nb + 1)
        self.back[-1, :nf + 1] = self.front[-1, ::-1]          # shoulder seam; column 0 = tip
        self.back[-1, nf + 1:] = np.arange(nn) + n
        n += nn
        self.body_count = n
        # armhole loop from the shoulder tip down the front, under the arm, up the back
        self.hole = np.r_[self.front[::-1, -1], self.low[-1, nf + 1:nf + ns], self.back[:-1, 0]]
        m = len(self.hole)
        self.sleeve = np.empty((na + 1, m), int)
        self.sleeve[0] = self.hole
        self.sleeve[1:] = np.arange(na * m).reshape(na, m) + n
        n += na * m
        self.count = n
        self.quads = dict(low=quads(self.low), front=quads(self.front), back=quads(self.back), sleeve=quads(self.sleeve, True))
        self.design()

    def design(self):
        nf, ns, nn, nl, nu, na, nb = self.nf, self.ns, self.nn, self.nl, self.nu, self.na, self.nb
        X = np.zeros((self.count, 3))
        # armhole line and hem, column by column
        low_hole = curve(ARMHOLE_LOW, ns + 1)
        top_y = np.r_[np.linspace(125.0, low_hole[0, 1], nf + 1)[:-1], low_hole[:, 1], np.linspace(low_hole[-1, 1], 125.0, nb + 1)[1:]]
        # q at the armhole line
        xf = np.linspace(float(roll_x(125.0)), low_hole[0, 0], nf + 1)
        q_top = np.r_[at_x(np.linspace(125.0, low_hole[0, 1], nf + 1), xf)[:-1], np.linspace(0, 1, ns + 1) * 0, np.zeros(nb)]
        qa = at_x(low_hole[0, 1], low_hole[0, 0])
        qf = np.linspace(0, 1, nf + 1)
        # columns keep the same share of the girth from top to hem
        q_side0, q_side1 = 0.78, 1.33
        rows = np.linspace(0, 1, nl + 1)
        hem = HEM_Y + 0.0 * top_y
        for i, t in enumerate(rows):
            y = hem + (top_y - hem) * t
            yf = y[0]
            x0 = float(roll_x(yf)) if yf > BREAK_Y else float(edge_x(yf))
            q0 = float(at_x(yf, x0))
            q = np.r_[np.linspace(q0, q_side0, nf + 1), np.linspace(q_side0, q_side1, ns + 1)[1:], np.linspace(q_side1, 2.0, nb + 1)[1:]]
            fine = np.linspace(q0, 2.0, 1200)
            d = section(np.interp(fine, q, y), fine)
            a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            # even spacing inside each part
            k0, k1 = np.interp([q_side0, q_side1], fine, a)
            s = np.r_[np.linspace(0, k0, nf + 1), np.linspace(k0, k1, ns + 1)[1:], np.linspace(k1, a[-1], nb + 1)[1:]]
            X[self.low[i]] = np.stack([np.interp(s, a, d[:, c]) for c in range(3)], -1)
        # chest and back above the armhole line
        hf, hb = curve(ARMHOLE_FRONT, nu + 1), curve(ARMHOLE_BACK, nu + 1)
        R = 6
        t_at = np.linspace(0, 1, R)
        a_f, a_b = curve(ARMHOLE_FRONT, t=t_at), curve(ARMHOLE_BACK, t=t_at)
        s_at = np.linspace(0, 1, 5)
        ctl = np.zeros((R, 5, 3))
        yl = np.linspace(125.0, NECK[1], R)
        for r in range(R):
            for c in range(5):
                u = s_at[c]
                x = (1 - u) * roll_x(yl[r]) + u * a_f[r, 0]
                y = (1 - u) * yl[r] + u * a_f[r, 1]
                ctl[r, c] = x, y, chest_z(y, x)[0, 0]
            ctl[r, 4] = a_f[r]
        ctl[0] = X[self.low[-1, np.round(s_at * nf).astype(int)]]
        ctl[0, 4] = a_f[0]
        seam = np.linspace(0, 1, 5)[:, None] * (TIP - NECK) + NECK
        seam[1:4, 1] -= np.array([0.25, 0.3, 0.15])                       # the line dips a little between neck and tip
        ctl[-1] = seam
        X[self.front] = net(ctl, s_at, t_at, np.linspace(0, 1, nf + 1), np.linspace(0, 1, nu + 1))
        c_at = np.r_[np.linspace(0, nf, 5), nf + nn / 2, nf + nn]
        ctl = np.zeros((R, 7, 3))
        bot = np.linspace(ARMHOLE_BACK[0, 0], 0, 0)
        share = np.r_[np.linspace(0, 1, 5) * 0.60, 0.80, 1.0]
        yr = np.linspace(125.0, 146.1, R)
        for r in range(R):
            for c in range(7):
                u = share[c]
                x = (1 - u) * a_b[r, 0]
                y = (1 - u) * a_b[r, 1] + u * yr[r]
                ctl[r, c] = x, y, back_z(y, x)[0, 0]
            ctl[r, 0] = a_b[r]
        ctl[-1, :5] = seam[::-1]
        ctl[-1, 5], ctl[-1, 6] = (5.2, 146.9, 3.7), (0, 146.1, 5.3)
        ctl[0, 1:] = X[self.low[-1, nf + ns + np.round(c_at[1:]).astype(int)]]
        X[self.back[:-1]] = net(ctl, c_at, t_at, np.arange(nb + 1), np.linspace(0, 1, nu + 1))[:-1]
        X[self.back[-1, nf + 1:]] = curve([NECK, (7.1, 147.25, 1.7), (5.2, 146.9, 3.7), (2.7, 146.35, 4.9), (0, 146.1, 5.3)], nn + 1)[1:]
        X[self.front[:, -1]], X[self.back[:, 0]] = hf, hb
        X[self.low[-1, nf:nf + ns + 1]] = low_hole
        self.X = X
        self.sleeve_design()

    def sleeve_design(self):
        X, na, m = self.X, self.na, len(self.hole)
        A = X[self.hole]
        a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[A, A[:1]], axis=0), axis=1))]
        th = a[:-1] / a[-1]                                     # 0 top, about .35 front corner, .5 under the arm
        cap = closed(CAP, th)
        rings = [A, cap] + [ring(*r, th) for r in SLEEVE]
        P = np.stack(rings, 1)                                  # column, ring, xyz
        elbow = 3
        ne = int(round(na * 0.57))
        for k in range(m):
            c = P[k]
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1) ** 0.7)]
            s_ = CubicSpline(d, c)
            f = np.linspace(0, d[-1], 1500)
            q = s_(f)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
            Le = np.interp(d[elbow], f, L)
            w = np.r_[np.linspace(0, Le, ne + 1), np.linspace(Le, L[-1], na - ne + 1)[1:]]
            X[self.sleeve[1:, k]] = np.stack([np.interp(w, L, q[:, j]) for j in range(3)], -1)[1:]

    # ------------------------------------------------------------ fairing
    def lines(self):
        """Every run of three neighbours along the grid, for bending: (before, middle, after)."""
        out = []

        def along(g):
            out.append(np.stack([g[:, :-2], g[:, 1:-1], g[:, 2:]], -1).reshape(-1, 3))
        along(self.low)
        along(self.low.T)
        along(self.front)
        along(self.back)
        along(np.r_[self.low[-3:-1, :self.nf + 1], self.front].T)                       # up the chest
        nb0 = self.nf + self.ns
        along(np.r_[self.low[-3:-1, nb0:], self.back].T)                  # up the back
        jf = self.nf
        along(np.r_[self.front[-3:-1, ::-1], self.back[-1:, :jf + 1], self.back[-2:-4:-1, :jf + 1]].T)   # over the shoulder
        along(self.sleeve.T)
        c = self.sleeve
        along(np.c_[c, c[:, :2]][1:])
        return np.concatenate(out)

    def fair(self, X, weight, target=None):
        """Smoothest surface near the target: thin-plate energy + weight * distance^2 (weights per vertex)."""
        T = self.lines()
        h1, h2 = np.linalg.norm(X[T[:, 0]] - X[T[:, 1]], axis=1) + 1e-3, np.linalg.norm(X[T[:, 2]] - X[T[:, 1]], axis=1) + 1e-3
        k = np.sqrt((h1 + h2) / 2) * 2 / (h1 + h2)
        n, r = self.count, np.arange(len(T))
        D = sp.csr_matrix((np.r_[k / h1, -k / h1 - k / h2, k / h2], (np.r_[r, r, r], np.r_[T[:, 0], T[:, 1], T[:, 2]])), (len(T), n))
        cb = np.unique(np.r_[self.low[:, -1], self.back[:, -1]])
        nx = np.r_[self.low[:, -2], self.back[1:, -2]]
        cbv = np.r_[self.low[:, -1], self.back[1:, -1]]
        h = np.linalg.norm(X[nx] - X[cbv], axis=1) + 1e-3
        r = np.arange(len(cbv))
        M = sp.csr_matrix((np.r_[2 / h ** 1.5, -2 / h ** 1.5], (np.r_[r, r], np.r_[nx, cbv])), (len(cbv), n))
        t = self.X if target is None else target
        out = np.empty_like(X)
        W = sp.diags(weight)
        A = D.T @ D + W
        solve = factorized((A + M.T @ M).tocsc())
        out[:, 1:] = np.stack([solve(weight * t[:, c]) for c in (1, 2)], -1)
        wx = weight.copy()
        wx[cb] = 1e4
        tx = t[:, 0].copy()
        tx[cb] = 0
        out[:, 0] = factorized((D.T @ D + sp.diags(wx)).tocsc())(wx * tx)
        return out


class Jacket:
    """Both halves in one mesh, sharing the centre back. g[side][block]: grids of point numbers."""

    def __init__(self, half, X):
        h, n = half, half.count
        self.h = h
        cb = np.unique(np.r_[h.low[:, -1], h.back[:, -1]])
        X = X.copy()
        X[cb, 0] = 0
        other = np.setdiff1d(np.arange(n), cb)
        to = np.empty(n, int)
        to[cb], to[other] = cb, n + np.arange(len(other))
        self.to = {1: np.arange(n), -1: to}
        self.X = np.r_[X, X[other] * [-1, 1, 1]]
        self.count = len(self.X)
        self.g = {s: {k: self.to[s][getattr(h, k)] for k in ("low", "front", "back", "sleeve")} for s in (1, -1)}
        self.hole = {s: self.to[s][h.hole] for s in (1, -1)}
        self.side = np.r_[np.ones(n), -np.ones(len(other))].astype(int)
        self.home = np.r_[np.arange(n), other]                       # point number in the half

    def quads(self, blocks=("low", "front", "back", "sleeve"), sides=(1, -1)):
        q = []
        for s in sides:
            for k in blocks:
                a = quads(self.g[s][k], k == "sleeve")
                q.append(a if s > 0 else a[:, ::-1])
        return np.concatenate(q)

    def lines(self):
        t = self.h.lines()
        out = [t, self.to[-1][t]]
        for k in ("low", "back"):
            a, b = self.g[1][k], self.g[-1][k]
            out.append(np.stack([a[:, -2], a[:, -1], b[:, -2]], 1))
        return np.unique(np.concatenate(out), axis=0)

    def springs(self):
        """(edges, their kind): 0 along the rows, 1 up the columns, 2 diagonal."""
        E, K = [], []
        for s in (1, -1):
            for k in ("low", "front", "back", "sleeve"):
                a = self.g[s][k]
                if k == "sleeve":
                    a = np.c_[a, a[:, :1]]
                for e, kind in ((np.stack([a[:, :-1], a[:, 1:]], -1), 0), (np.stack([a[:-1], a[1:]], -1), 1),
                                (np.stack([a[:-1, :-1], a[1:, 1:]], -1), 2), (np.stack([a[:-1, 1:], a[1:, :-1]], -1), 2)):
                    e = np.sort(e.reshape(-1, 2), 1)
                    E.append(e)
                    K.append(np.full(len(e), kind))
        E, K = np.concatenate(E), np.concatenate(K)
        _, i = np.unique(E, axis=0, return_index=True)
        i.sort()
        return E[i], K[i]


# ---------------------------------------------------------------- sleeve
# Its outline and widths are those of the game's own coats on the same figure: straight from the shoulder's corner to the hand,
# 42 cm round the upper arm, 37 at the elbow, 29 at the end. A sleeve that narrows sooner is a balloon over a pipe when the arm
# bends. Its inner side runs into the jacket's a little, as cloth that rests there does.
CAP = np.array([(23.35, 140.9, -1.6), (22.5, 139.0, -6.8), (20.8, 133.8, -9.9), (18.8, 127.6, -8.6), (17.0, 122.6, -1.2),
                (18.6, 127.4, 6.6), (20.8, 133.8, 8.4), (22.6, 139.0, 5.0)])
#          centre                 half width across, along, lean of the ring
SLEEVE = [((21.9, 122.0, 0.4), 6.05, 6.75, (-0.13, 1, 0.02)),
          ((23.6, 115.0, 1.3), 5.8, 6.25, (-0.17, 1, 0.0)),
          ((25.0, 107.5, 0.8), 5.3, 5.85, (-0.14, 1, 0.15)),
          ((26.1, 99.0, -2.2), 4.8, 5.4, (-0.09, 1, 0.33)),
          ((26.9, 90.4, -5.4), 4.3, 5.0, (-0.08, 1, 0.36))]


def closed(points, th):
    """Closed spline through points given at 0 .. 1 in the loop's own proportion."""
    p = np.asarray(points, float)
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]
    return CubicSpline(k / k[-1], np.r_[p, p[:1]], bc_type="periodic")(th)


def ring(centre, a, b, axis, th):
    """Ellipse round the arm: th 0 = outer side, .25 front, .5 inner side, .75 back."""
    ax = np.asarray(axis, float)
    ax /= np.linalg.norm(ax)
    e1 = np.array([1.0, 0, 0]) - ax[0] * ax
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    e2 *= -np.sign(e2[2])                                       # towards the front
    t = 2 * np.pi * np.asarray(th)
    fine = np.linspace(0, 2 * np.pi, 721)
    P = lambda u: a * np.cos(u)[:, None] * e1 + b * np.sin(u)[:, None] * e2
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P(fine), axis=0), axis=1))]
    return np.asarray(centre) + P(np.interp(t / (2 * np.pi) * L[-1], L, fine))


def quads(g, closed=False):
    if closed:
        g = np.c_[g, g[:, :1]]
    return np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)           # seen from outside as the game winds them


def triangles(q):
    return np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
