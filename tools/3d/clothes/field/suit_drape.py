"""Lays the field jacket on the standing figure. Writes jacket.pkl. Step 1.

First a net of 0.6 cm hangs from the collar while the elbow bends and the drawcord gathers the waist: that gives the outline
and the big folds. Then a net of 0.3 cm lies on it and gets more length than it has room, a little everywhere, because the
cotton has been washed, and much more where a worn jacket is pushed together (CREASED): there it folds."""
import pickle
import sys
import time

import numpy as np
import scipy.sparse as sp

import cloth
from body import WORK
from clay import normals
from common import common
from form import BAND, CORD_Y, Half, Jacket, triangles
from stand import BODY_W, BONES, NB, arm_share, arm_weights, arms, blend, matrices, posed, step, torso_weights, unposed
from surface import refine, unit

suit = common("suit_drape")
FLEX, KEYS, body_under, cones = suit.FLEX, suit.KEYS, suit.body_under, suit.cones
ELBOW = 4.3                                                     # the arm's radius there
CUFF = 3.4, 28.0                                                # the sleeve's hem, held by its tab: how wide, how long round the wrist
REACH = 2.0                                                     # how much further down the arm it is worn than it was cut (cm)
TURNED = 10.0                                                   # the cuff sits turned on the arm by so many degrees: the folds above it slant
# cm of cloth that fall over the cord; the sleeve's length to the cut's; a jacket is cut for arms held out: by how many
# degrees, and how much of that length is in it
FIT = dict(blouse=0.0, sleeve=1.0, spread=32.0, share=0.6)
# The drawcord's loop: half its width, its depth in front and behind, how far below its place on the cut it is worn, and the
# chance by which it bunches the cloth; hold: how firmly it keeps the cloth where it is
CORD = dict(half=17.2, front=-17.2, back=8.6, low=1.2, seed=7, hold=1.5e3)
RINGS = dict(share=0.80, turn=30.0, elbow=0.55, size=5.0)         # how much of the level folds goes, up to how many degrees; how much of the overhang in the elbow, over how many cm
WASHED = dict(slack=0.003, uneven=0.006, size=7.0)              # how much longer the cloth is, how unevenly, how far apart that changes (cm)
# Where the cloth is pushed together: place (cm; z only tells front from back), the way the folds run there (degrees from the
# level, rising outwards), how far that reaches along the folds and across them (cm), and how much of its length is too much.
CREASED = [((13.0, 124.0, -12), 48, 9.0, 5.0, 0.07), ((8.5, 136.5, -12), 24, 6.0, 4.0, 0.03), ((16.5, 111.5, -6), 8, 8.0, 5.0, 0.07),
           ((7.5, 108.5, -17), 12, 7.0, 3.5, 0.03), ((13.5, 121.5, 6), 58, 10.0, 5.5, 0.07), ((10.5, 111.5, 7), 30, 9.0, 4.5, 0.025),
           ((15.5, 112.5, 4), 6, 7.0, 5.0, 0.06), ((8.0, 133.0, 8), 40, 8.0, 5.0, 0.03),
           # the skirt falls in a few soft flutes
           ((16.5, 83.0, -5), 86, 10.0, 5.0, 0.030), ((12.5, 84.0, 8), 93, 11.0, 5.0, 0.035), ((4.5, 82.0, 10), 88, 10.0, 5.0, 0.025)]


def cut(cell=0.6):
    h = Half(cell)
    k = 0.6 / cell
    w = np.full(h.count, 0.012 / k)
    w[h.hole] = 1.0
    w[h.front[-1]] = 0.3
    w[h.sleeve[1:]] = 0.01 / k
    w[h.sleeve[int(-3 * k):]] = 0.2
    w[h.low[:, 0]] = w[h.front[:, 0]] = 0.3
    return Jacket(h, h.fair(h.X, w))


def mannequin():
    """The body with its upper arms as a distance field: as it is, because it is what fills the jacket."""
    V, T, _ = body_under(matrices(**FLEX), ())
    fore = np.r_[BODY_W[:, [i for i, b in enumerate(BONES) if any(k in b for k in ("elbow", "forearm", "wrist", "fi_", "prop"))]].sum(1), np.zeros(len(V) - len(BODY_W))]
    T = T[(fore[T] < 0.5).all(1)]
    T = T[(V[T][:, :, 1] > 55).all(1) & (V[T][:, :, 1] < 162).all(1)]
    P, N = cloth.sampled(V, T)
    # the arms end at the elbow in a ball, or the field has no inside there
    _, (S, E, H) = arms(**FLEX)
    k = np.arange(4000) + 0.5
    z, a = 1 - k / 2000, k * 2.399963229728653
    ball = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    ball = ball[(ball @ (E - S)) / np.linalg.norm(E - S) > 0.1]
    for s in (1, -1):
        P, N = np.r_[P, (E + ELBOW * ball) * [s, 1, 1]], np.r_[N, ball * [s, 1, 1]]
    return cloth.body_field(P, N, (-32, 60, -22), (32, 160, 20))


def mottled(p, size, seed, waves=80):
    """A smooth random field in space, spread one; size: about how far apart its hills are (cm)."""
    rng = np.random.default_rng(seed)
    k = rng.normal(size=(waves, 3))
    k *= 2 * np.pi / (size * rng.uniform(0.75, 1.5, (waves, 1))) / np.linalg.norm(k, axis=1, keepdims=True)
    return np.sqrt(2 / waves) * np.cos(p @ k.T + rng.uniform(0, 2 * np.pi, waves)).sum(1)


# ---------------------------------------------------------------- what is shorter or longer than the cut
def ring(J, y=CORD_Y, n=2.3):
    """Where the cord holds the cloth: for each point near it its place on a shorter loop, and the way out from there. The
    cord is drawn by hand: the cloth sits bunched in some places, hardly at all in others, and the line is not quite level."""
    a, front, back, seed = CORD["half"], CORD["front"], CORD["back"], CORD["seed"]
    t = np.linspace(0, np.pi, 2001)
    d = np.stack([a * np.sin(t) ** (2 / n), np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / n)], 1)
    z0 = -4.0
    d[:, 1] = np.where(d[:, 1] > 0, z0 + (front - z0) * d[:, 1], z0 - (back - z0) * d[:, 1])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    out = np.gradient(d, axis=0) @ np.array([[0, 1.0], [-1, 0]])
    out *= np.sign((out * (d - [0, z0])).sum(1, keepdims=True))
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    at, goal, way = [], [], []
    rng = np.random.default_rng(seed)
    for s in (1, -1):
        g = J.g[s]["low"]
        k, f = rng.uniform(0, 2 * np.pi, 6), np.array([0.085, 0.12, 0.165, 0.055, 0.08, 0.05])
        bunched = lambda w: np.clip(0.55 + np.sin(2 * np.pi * f[:3] * w[:, None] + k[:3]).sum(1) * 0.75, 0.06, None)
        drop = lambda w: 0.40 * np.cos(np.pi * w / 50) * -1 + 0.22 * np.sin(2 * np.pi * f[3:] * w[:, None] + k[3:]).sum(1)
        for r in np.where(np.abs(J.X[g[:, 0], 1] - y) < 0.95)[0]:
            p = J.X[g[r]]
            w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            t = np.linspace(BAND, w[-1], 400)                       # the band over the fastening is not gathered
            c = np.r_[0, np.cumsum((bunched(t[1:]) + bunched(t[:-1])) / 2)]
            e = w - np.interp(w, t, c / c[-1]) * (w[-1] - L[-1])
            q = [np.interp(e, L, c) for c in (*d.T, *out.T)]
            at.append(g[r])
            goal.append(np.stack([q[0] * s, p[:, 1] - CORD["low"] + drop(w), q[1]], 1))
            way.append(np.stack([q[2] * s, 0 * q[2], q[3]], 1))
    print("  the cord gathers %.1f cm of cloth into %.1f" % (2 * w[-1], 2 * L[-1]))
    return np.concatenate(at), np.concatenate(goal), np.concatenate(way)


def cut_length(J, E, L0):
    """The springs' lengths on a jacket that is cut for arms held a little out from the body: with the arms down there is
    cloth to spare in front of the armpit and behind it, and none over the shoulder."""
    X = J.X
    W = torso_weights(X)
    for s in (1, -1):
        on = np.zeros(J.count, bool)
        on[J.g[s]["sleeve"][1:]] = True
        near = X[:, 0] * s > 4
        a = np.zeros(J.count)
        a[near] = arm_share(X[near], X[J.hole[s]], on[near])
        W = W * (1 - a[:, None]) + arm_weights(X, s) * a[:, None]
    P = posed(unposed(X, W, matrices()), W, matrices(out=FIT["spread"]))
    more = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) / L0
    return 1 + FIT["share"] * (np.clip(more, 0.94, 1.5) - 1)


def creased(p, d, n, seed, along_arm=0.05, much=1.0):
    """How much longer springs at p (directions d, cloth normals n) are than their room: the washed cloth's unevenness and the
    places of CREASED; on the sleeves (along_arm: share, and where it applies) the cloth is pushed together along the arm."""
    rng = np.random.default_rng(seed)
    out = WASHED["slack"] + 0 * p[:, 0]
    u = unit(np.cross([0, 1.0, 0], n))                               # level, round the body
    u *= np.where((u * p).sum(1, keepdims=True) * [1] < 0, -1, 1)
    v = np.cross(n, u)
    v *= np.sign(v[:, 1:2])
    cu, cv = (d * u).sum(1), (d * v).sum(1)
    a, b, c = (WASHED["uneven"] * mottled(p, WASHED["size"], seed + k) for k in range(3))
    out = out + a * cu ** 2 + b * cv ** 2 + 2 * c * cu * cv
    for s in (1, -1):
        for at, angle, long, wide, size in CREASED:
            at = np.array(at, float) + rng.normal(0, 0.8, 3)
            t = np.radians(angle + rng.normal(0, 7))
            x = np.where(at[2] < -4, 1.0, 1.0)
            q = p - at * [s, 1, 1]
            side = np.sign(p[:, 0] * s)
            e = (q * u).sum(1), (q * v).sum(1)
            e = e[0] * side, e[1]
            f, g = e[0] * np.cos(t) + e[1] * np.sin(t), -e[0] * np.sin(t) + e[1] * np.cos(t)
            deep = (q * n).sum(1)
            w = np.exp(-(f / long) ** 2 - (g / wide) ** 2 - (deep / 6) ** 4) * (side > 0)
            across = -cu * side * np.sin(t) + cv * np.cos(t)
            out = out + much * size * rng.uniform(0.8, 1.2) * w * across ** 2
    return out


# ---------------------------------------------------------------- the simulation
def blocks(J):
    return [(s, k, J.g[s][k]) for s in (1, -1) for k in ("low", "front", "back", "sleeve")]


def finer(J, x, F):
    """The same cloth on a net twice as fine."""
    out, m = np.zeros((F.count, 3)), np.zeros(F.count)
    for (s, k, a), (_, _, b) in zip(blocks(J), blocks(F)):
        p = refine(x[a], 2, k == "sleeve")
        p = p[:, :-1] if k == "sleeve" else p
        np.add.at(out, b.ravel(), p.reshape(-1, 3))
        np.add.at(m, b.ravel(), 1)
    return out / m[:, None]


class Lay:
    """Everything the solver has to know about one net of the jacket."""

    def __init__(self, J):
        self.J, X0, n = J, J.X, J.count
        h = J.h
        self.tri = triangles(J.quads())
        self.slv, self.row, self.arm = np.zeros(n, bool), np.zeros(n), np.zeros((n, NB))
        for s in (1, -1):
            g = J.g[s]["sleeve"]
            k = g[1:].ravel()
            self.slv[k], self.arm[k] = True, arm_weights(X0[k], s)
            self.row[g] = np.arange(len(g))[:, None] / h.na
        self.E, self.kind = J.springs()
        self.L0 = np.linalg.norm(X0[self.E[:, 0]] - X0[self.E[:, 1]], axis=1)
        self.B = J.lines()
        f = X0[self.tri]
        ar = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) / 2
        self.mass = np.bincount(self.tri.ravel(), np.repeat(ar / 3 * 0.031, 1).repeat(3).reshape(-1, 3).ravel(), n)
        self.at, self.to, self.way = ring(J)
        # what holds the jacket: the collar's seam, the open edges, the cuffs round the wrists
        self.kt, self.held = np.zeros(n), np.zeros(n, bool)
        for s in (1, -1):
            edge = J.g[s]["front"][:, 0]
            self.held[edge[h.corner:]] = True
            self.held[J.g[s]["back"][-1, h.nf:]] = True
            self.kt[edge[h.split:h.corner]] = 3e3
        self.kn = self.kt.copy()
        self.gn = np.zeros((n, 3))
        self.gap = np.where(X0[:, 1] > 100, 0.75, 1.0)
        self.capv = np.zeros((n, 2), int)
        for s, a in ((1, 0), (-1, 3)):
            self.capv[J.g[s]["sleeve"][3:]] = (a, a + 3)
        self.part = np.where(self.slv, J.side, 0)
        for s in (1, -1):                                            # sleeve and trunk do not push each other where they are sewn together
            d = np.linalg.norm(X0[:, None] - X0[J.hole[s]][None, ::4], axis=2).min(1)
            self.part[d < 3.5] = 2
        self.poses()
        self.sleeve_ends()
        self.gn[self.at], self.kt[self.at], self.kn[self.at] = self.way, CORD["hold"], 300.0
        self.band = self.row >= 1 - CUFF[0] / 0.6 / 92
        self.sewn = np.maximum(J.sewn(), self.band)                  # double cloth: stiffer, and it creases less

    def poses(self):
        """The cut with its elbow bent more and more, and the arms in it."""
        X0, slv = self.J.X, self.slv
        self.goal, self.caps = [], []
        back = np.linalg.inv(blend(self.arm[slv], matrices()))
        e0 = np.linalg.inv(arms()[0]["elbow"])
        for k in np.linspace(0, 1, KEYS):
            f = {a: b * k for a, b in FLEX.items()}
            p = X0.copy()
            B = blend(self.arm[slv], matrices(**f)) @ back
            p[slv] = np.einsum("vij,vj->vi", B[:, :3, :3], X0[slv]) + B[:, :3, 3]
            p[self.at] += (self.to - p[self.at]) * k
            self.goal.append(p)
            self.caps.append(cones(arms(**f)[0]["elbow"] @ e0))
        self.goal, self.caps = np.array(self.goal), np.array(self.caps)

    def sleeve_ends(self):
        """The cuffs' places: rings round the wrists, narrower than the sleeve above them."""
        J, na = self.J, self.J.h.na
        rows = int(round(CUFF[0] / 0.6 * na / 92))
        for s in (1, -1):
            g = J.g[s]["sleeve"][-rows - 1:]
            for p in self.goal:
                q = p[g]
                c = q.mean(1, keepdims=True)
                long = np.linalg.norm(np.roll(q, -1, 1) - q, axis=2).sum(1)
                k = unit(c[-1, 0] - c[0, 0])
                q, t = q - c, np.radians(TURNED) * s
                q = q * np.cos(t) + np.cross(k, q) * np.sin(t) + k * (q @ k)[..., None] * (1 - np.cos(t))
                p[g] = c + k * REACH + q * (CUFF[1] / long)[:, None, None]
            self.kt[g] = self.kn[g] = 1.5e3

    def lengths(self):
        """The springs' lengths as the jacket is cut: longer sleeves, cloth over the cord, a narrow band round each wrist."""
        X0, E, kind = self.J.X, self.E, self.kind
        mid = (X0[E[:, 0]] + X0[E[:, 1]]) / 2
        y, r, es = mid[:, 1], self.row[E].mean(1), self.slv[E].any(1)
        sc = cut_length(self.J, E, self.L0)
        sc += es * (kind == 1) * (FIT["sleeve"] - 1) * step((r - 0.05) / 0.15) * step((0.95 - r) / 0.22) * 1.2
        sc += ~es * (kind == 1) * FIT["blouse"] / 14.0 * step((y - CORD_Y) / 1.5) * step((CORD_Y + 15.5 - y) / 3)
        band = self.band[E].all(1)
        cuff = np.ones(len(E))
        for s in (1, -1):
            g = self.J.g[s]["sleeve"]
            long = np.linalg.norm(np.roll(X0[g], -1, 1) - X0[g], axis=2).sum(1)
            of = np.zeros(self.J.count)
            of[g] = (CUFF[1] / long)[:, None]
            m = band & (self.J.side[E[:, 0]] == s) & (kind == 0)
            cuff[m] = of[E[m, 0]]
        return self.L0 * np.where(band, cuff, sc)

    def run(self, x, body, first, rest, start=None, bend=220.0, pull=4e5, stiff=6.0, goal=None, kt=None, kn=None, gn=None, **how):
        ke = np.where(self.kind == 2, 0.06, 1.0) * pull * np.median(self.L0) / self.L0
        kb = bend * (1 + stiff * self.sewn[self.B].min(1))
        k = slice(None) if first else slice(-1, None)
        return cloth.run(x, self.mass, self.tri, self.E, rest, ke, self.B, kb, self.goal[k] if goal is None else goal, body, self.gap, self.caps[k], self.capv, held=self.held,
                         start=start, kt=self.kt if kt is None else kt, kn=self.kn if kn is None else kn, gn=self.gn if gn is None else gn, part=self.part, home=self.J.X, capgap=0.55, **how)


def hang(J, body, seed=5, **how):
    """First pass: the whole jacket hangs, the elbow bends, the cord is pulled."""
    a = Lay(J)
    n = J.count
    rng = np.random.default_rng(seed)
    nz = rng.normal(size=n)
    A = sp.csr_matrix((np.ones(len(a.E) * 2), (np.r_[a.E[:, 0], a.E[:, 1]], np.r_[a.E[:, 1], a.E[:, 0]])), (n, n))
    A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(40):
        nz = A @ nz
    x = a.goal[0] + normals(a.goal[0], a.tri) * (nz / nz.std() * 0.10 * ~a.held)[:, None]
    how = dict(dict(steps=3000, bend=260.0, soft=0.5, give=0.6, thick=0.55, apart=1.7), **how)
    return a.run(x, body, True, a.lengths(), a.L0, **how)


def smoothed(J, x, mu=0.25):
    """The cloth without what is narrower than about 1.2 cm: the net is too coarse to say anything true there."""
    from scipy.sparse.linalg import cg
    b, n, m = J.lines(), J.count, None
    m = np.arange(len(b))
    D = sp.csr_matrix((np.r_[np.ones(len(b)), np.full(len(b), -2.0), np.ones(len(b))], (np.r_[m, m, m], b.T.ravel())), (len(b), n))
    A = sp.identity(n) + mu * (D.T @ D)
    return np.stack([cg(A, x[:, i], x0=x[:, i], rtol=1e-6, maxiter=200)[0] for i in range(3)], 1)


def crease(F, p, body, seed=5, hold=40.0, along=0.06, much=1.45, **how):
    """Second pass: the finer cloth lies where the first left it, and folds where it has too much length."""
    a = Lay(F)
    n = normals(p, a.tri)
    d = p[a.E[:, 1]] - p[a.E[:, 0]]
    L = np.linalg.norm(d, axis=1)
    mid, d = (p[a.E[:, 0]] + p[a.E[:, 1]]) / 2, d / L[:, None]
    on = ~a.slv[a.E].any(1)
    more = np.zeros(len(L))
    more[on] = creased(mid[on], d[on], unit(n[a.E[on, 0]] + n[a.E[on, 1]]), seed, much=much)
    r = a.row[a.E].mean(1)
    m = ~on
    more[m] = WASHED["slack"] + WASHED["uneven"] * np.where(a.kind[m] == 1, mottled(mid[m], WASHED["size"], seed + 7), mottled(mid[m], WASHED["size"], seed + 8))
    lots = 1 + 0.35 * np.clip(mottled(mid, 9.0, seed + 9), -1.4, 1.4)      # the folds of the sleeve do not run round it as rings
    more += ~on * (a.kind == 1) * along * lots * step((r - 0.05) / 0.15) * step((0.95 - r) / 0.22)
    more *= ~a.band[a.E].all(1) * (1 - 0.75 * a.sewn[a.E].min(1))
    rest = np.maximum(a.lengths(), L) * (1 + more)
    kt, kn, gn = a.kt.copy(), a.kn.copy(), a.gn.copy()
    free = kt == 0
    kt[free], kn[free], gn[free] = hold, 0.5, n[free]
    goal = p.copy()
    goal[a.at] = a.goal[-1][a.at]
    goal[a.band] = a.goal[-1][a.band]
    how = dict(dict(steps=1500, bend=75.0, soft=0.7, give=0.12, thick=0.36, apart=1.1, dt=1 / 1600, g=300.0), **how)
    return smoothed(F, a.run(p, body, False, rest, L, goal=goal, kt=kt, kn=kn, gn=gn, **how))


def quieter(J, x):
    """Folds that run level round an arm look like hoops, and the game's light falls harder than ours: of the relief of the
    sleeves the part that runs level is taken down by RINGS["share"], what slants stays. In the elbow the upper arm's cloth
    hangs over the forearm's as if it were a second sleeve; there it is opened into a softer crease."""
    x, wide = x.copy(), smoothed(J, x, 4000.0)
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        past = np.linalg.norm(x[g].mean(1) - arms(**FLEX)[1][1] * [s, 1, 1], axis=1)      # of each row's middle from the elbow
        k = RINGS["elbow"] * np.exp(-(past / RINGS["size"]) ** 2)[:, None, None]
        x[g] += (wide[g] - x[g]) * k
    calm, out = smoothed(J, x, 60.0), x.copy()
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        P, D = calm[g], x[g] - calm[g]
        down = unit(np.gradient(P, axis=0))
        n = unit(np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), down))
        axes = np.stack([n, down, np.cross(down, n)])
        part = (D * axes).sum(-1)                                     # (3, rows, columns)
        R, C = g.shape
        f = np.fft.fft2(np.concatenate([part, part[:, ::-1]], 1), axes=(1, 2))      # mirrored: its two ends do not touch
        way = [np.linalg.norm(np.diff(P, axis=a), axis=-1).mean() for a in (0, 1)]
        kr, kc = np.abs(np.fft.fftfreq(2 * R, way[0]))[:, None], np.abs(np.fft.fftfreq(C, way[1]))[None]
        lean = np.degrees(np.arctan2(kc, kr))                          # 0: a hoop, 90: a fold along the arm
        f *= 1 - RINGS["share"] * np.exp(-(lean / RINGS["turn"]) ** 2)
        less = np.fft.ifft2(f, axes=(1, 2)).real[:, :R] - part
        out[g] += (less[..., None] * axes).sum(0) * step((np.arange(R) - 8) / 22.0)[:, None, None]      # the armhole stays as it is
    return out


# The upper arm, as it has to look when the arms are crossed and it points at the onlooker. corner: how far the end of the
# shoulder is built out, over how many cm; flat: how much of what bulges past so much of the sleeve's half width goes.
# A sleeve that hangs is pressed flat, deep from front to back and thin; crossed arms turn that side to the front, and the
# upper arm becomes a balloon: it is made rounder. deep, thin: what these two measures become there.
ARM = dict(corner=1.45, over=3.9, flat=0.55, past=0.80, deep=0.86, thin=1.05)
HEAD = 0.44, 0.7, 5.5, 134.0                                         # the sleeve's head stands out: how far, full and gone at how many cm below the seam, above which height
# The folds from the armpit and the crook, each arm its own: where they begin and end (cm along the arm from the elbow, degrees
# round it: 0 the outer side, 90 the front, 180 the body, -90 the back), how far they sag on the way (cm), height, half width (cm).
# Few and long: crossed arms show the side from 0 to 90 degrees, hanging ones the front from 40 to 150. SIDE: from which angle on
# they fade, over how many degrees, and what is left of them there, on the upper arm and at the crook.
DRAGS = {1: [((-19.5, 74), (-5.5, -16), 0.6, 0.38, 0.92), ((-13.5, 86), (0.0, -12), 0.8, 0.50, 0.86), ((-4.0, 108), (1.6, -36), -1.0, 0.56, 0.70),
             ((1.6, 92), (7.8, -8), 0.3, 0.38, 0.70), ((-15.0, -122), (-4.0, -45), 0.5, 0.22, 0.95)],
         -1: [((-20.5, 72), (-7.5, -12), 0.6, 0.36, 0.92), ((-15.0, 86), (-1.5, -8), 0.8, 0.48, 0.84), ((-3.6, 110), (1.8, -34), -1.1, 0.58, 0.70),
              ((2.0, 94), (8.6, 0), 0.3, 0.38, 0.70), ((-16.0, -124), (-5.5, -46), 0.5, 0.22, 0.95)]}
SIDE, SOFT = (40, 38, 0.0, 0.30), 0.9


def sleeve_axis(P, s):
    """For every row of a sleeve (rows, columns, 3): cm along the arm from the elbow, its middle, the directions to its outer side
    and to the front."""
    c = P.mean(1)
    f = np.gradient(c, axis=0)
    down = unit(np.stack([np.convolve(np.pad(f[:, i], 12, mode="edge"), np.ones(25) / 25, "valid") for i in range(3)], 1))
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    a -= a[np.linalg.norm(c - arms(**FLEX)[1][1] * [s, 1, 1], axis=1).argmin()]
    square = lambda v, *to: unit(v - sum((v * k).sum(1, keepdims=True) * k for k in to))
    side = square(np.tile([s, 0.0, 0.0], (len(c), 1)), down)
    return a, c, side, square(np.tile([0.0, 0.0, -1.0], (len(c), 1)), down, side)


def sleeve_places(P, s):
    """For the points of a sleeve: cm along the arm from the elbow, degrees round it, its radius there, how far out and how far
    in front of its middle, and the directions of these two."""
    a, c, side, front = sleeve_axis(P, s)
    q = P - c[:, None]
    x, y = (q * side[:, None]).sum(-1), (q * front[:, None]).sum(-1)
    return a, np.degrees(np.arctan2(y, x)), np.hypot(x, y).mean(1), x, y, side, front


def shaped(J, x):
    """Squares the shoulder's end, takes the bulge off the outer side of the upper arm and lays in the drags from the armpit
    and the crook. The sleeves hang as quietly as before: the folds slant, and begin where the arm lies against the body."""
    x = x.copy()
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        a, _, _, wide, deep, side, front = sleeve_places(x[g], s)
        k = (step((a + 20) / 7) * step((5 - a) / 8))[:, None]
        x[g] += ((ARM["thin"] - 1) * k * wide)[..., None] * side[:, None] + ((ARM["deep"] - 1) * k * deep)[..., None] * front[:, None]
    n = normals(x, triangles(J.quads()))
    out, rng = np.zeros_like(x), np.random.default_rng(4)
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        P = x[g]
        # it takes the shoulder's corner over from the strap, whose end would hang over it like the edge of a roof
        below_seam = np.r_[np.zeros((1, g.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
        full = step(below_seam / HEAD[1]) * step((HEAD[2] - below_seam) / (HEAD[2] - HEAD[1])) * step((P[0, :, 1] - HEAD[3]) / 5)
        out[g] += n[g] * (HEAD[0] * full)[..., None]
        a, turn, r, wide, _, side, _ = sleeve_places(P, s)
        upper = step((a + 25) / 7) * step((3 - a) / 8)                # from under the shoulder to the elbow
        half = wide.max(1, keepdims=True)
        k = 0.12 * half
        over = k * np.log1p(np.exp(np.clip((wide - ARM["past"] * half) / k, -30, 30)))
        out[g] -= side[:, None] * (ARM["flat"] * over * upper[:, None])[..., None]
        h = np.zeros(g.shape)
        for (a0, t0), (a1, t1), sag, high, half_wide in DRAGS[s]:
            u = np.linspace(0, 1, 60)
            sway = 0.22 * np.sin(rng.uniform(5, 9) * u + rng.uniform(0, 6)) + 0.12 * np.sin(rng.uniform(12, 18) * u + rng.uniform(0, 6))
            along, round_ = a0 + (a1 - a0) * u + sag * np.sin(np.pi * u) + sway, np.radians(t0 + (t1 - t0) * u)
            across = np.angle(np.exp(1j * (np.radians(turn)[..., None] - round_))) * r[:, None, None]
            d = np.hypot(a[:, None, None] - along, across)           # of every point from every place of the fold
            j = d.argmin(-1)
            far, below = d.min(-1), a[:, None] > along[j]
            lies = np.sin(np.pi * u[j] ** SOFT)                      # it comes and goes softly, and is wider the further it goes
            wide_ = half_wide * (0.75 + 0.7 * u[j])
            ridge = np.exp(-(far / wide_) ** 2)
            # a soft back and a crisp crease under it
            hollow = np.where(below, 0.66 * np.exp(-((far - 1.25 * wide_) / (0.55 * wide_)) ** 2), 0.22 * np.exp(-((far - 1.6 * wide_) / (0.9 * wide_)) ** 2))
            h += high * lies * (ridge - hollow)
        left = SIDE[2] + (SIDE[3] - SIDE[2]) * step((a + 9) / 6)[:, None]
        h *= 1 - (1 - left) * step((turn - SIDE[0]) / SIDE[1])        # the side that shows only on hanging arms stays quiet
        out[g] += n[g] * h[..., None]
    corner = np.array([21.2, 141.6, -1.0])
    for s in (1, -1):
        k = np.exp(-(np.linalg.norm((x - corner * [s, 1, 1]) * [1, 1, 0.70], axis=1) / ARM["over"]) ** 2)
        out += ARM["corner"] * k[:, None] * np.array([0.94 * s, 0.34, 0])
    return x + out


if __name__ == "__main__":
    t, name = time.time(), WORK + "/jacket.pkl"
    if "shape" in sys.argv:                                          # only the last touches again, on the cloth as it was draped
        d = pickle.load(open(name, "rb"))
    else:
        body = mannequin()
        J, F = cut(), cut(0.3)
        x = hang(J, body)
        d = dict(jacket=F, hung=finer(J, x, F))
        d["draped"] = quieter(F, crease(F, d["hung"], body))
    d["laid"] = shaped(d["jacket"], d["draped"])
    print("draped in %.0f s" % (time.time() - t))
    pickle.dump(d, open(name, "wb"))
