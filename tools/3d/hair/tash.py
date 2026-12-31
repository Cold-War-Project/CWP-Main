"""Builds the moustaches: a painted card on the upper lip and tufts over it.   python tash.py NAME|all [MOD_ROOT]

A moustache is numbers in cuts/moustaches.py: upper and lower outline of his left half (x, y in cm on the face, seen from
the front; the lip's red begins at y 40.7, the nose at 41.6, the mouth's corner is at 3.1, 39.5), thickness, combing."""
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from skull import HEAD, unit
from build import ASSET, FOLDER, MOD, write_mesh
from gameview import ROOT, read_mesh
from paint import BIG, Sheet
import dds as ddsfile

SIZE = 256
CARD = (1, 1, 255, 121)                                       # final pixels
CELLS = [(2 + 32 * i, 126, 32 + 32 * i, 254) for i in range(8)]


def face():
    """Depth z of the skin over x, y; the nose taken away, so that hair can start under it. Smooth."""
    xs, ys = np.arange(-6.5, 6.51, 0.1), np.arange(35.0, 43.01, 0.1)
    p, t = HEAD.p, HEAD.tri
    t = t[(p[t][:, :, 2].max(1) < -3) & (p[t][:, :, 1].max(1) > 34) & (p[t][:, :, 1].min(1) < 44) & (HEAD.n[t].mean(1)[:, 2] < 0.1)]
    Z = np.full((len(ys), len(xs)), 9.0)
    for a, b, c in p[t]:
        i = np.nonzero((xs >= min(a[0], b[0], c[0])) & (xs <= max(a[0], b[0], c[0])))[0]
        j = np.nonzero((ys >= min(a[1], b[1], c[1])) & (ys <= max(a[1], b[1], c[1])))[0]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if not len(i) or not len(j) or abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(xs[i], ys[j])
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d
        v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        z = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6), a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]), 9)
        Z[np.ix_(j, i)] = np.minimum(Z[np.ix_(j, i)], z)
    top = np.interp(np.abs(xs), [0, .3, 1.0, 1.9, 2.0], [41.2, 41.2, 41.5, 41.5, 60])
    for i in range(len(xs)):                                  # under the nose: go on from the lip
        k = ys > top[i]
        if k.any():
            Z[k, i] = Z[~k, i][-1]
    Z = np.where(Z > 5, -4.0, Z)
    return RegularGridInterpolator((ys, xs), gaussian_filter(Z, 1.6), bounds_error=False, fill_value=None)


def skin_points(p, n, step=0.06):
    """The skin round the mouth as close points with normals, to measure how far something stands off it."""
    t = HEAD.tri[(HEAD.p[HEAD.tri][:, :, 2].max(1) < -3) & (np.abs(HEAD.p[HEAD.tri][:, :, 1].mean(1) - 40) < 5)]
    P, N = [], []
    for m in (2, 5, 10, 20):
        e = np.linalg.norm(p[t] - np.roll(p[t], 1, 1), axis=-1).max(1) / step
        k = t[(e <= m) & (e > {2: 0, 5: 2, 10: 5, 20: 10}[m])] if m < 20 else t[e > 10]
        for i in range(m + 1):
            for j in range(m + 1 - i):
                b = np.array([i, j, m - i - j]) / m
                P.append((p[k] * b[None, :, None]).sum(1))
                N.append((n[k] * b[None, :, None]).sum(1))
    return np.concatenate(P), unit(np.concatenate(N))


def standing(x, p, n):
    """Distance of the points x from the skin p, n (negative: inside it) and the skin's normal there."""
    P, N = skin_points(p, n)
    i = cKDTree(P).query(x)[1]
    return ((x - P[i]) * N[i]).sum(1), N[i]


class Tash:
    def __init__(self, name, k):
        self.name, self.k, self.z = "cwp_male_mustache_" + name, k, face()
        f = lambda q: PchipInterpolator(*np.array(q, float).T)
        self.top, self.low = f(k["top"]), f(k["low"])
        self.end = min(k["top"][-1][0], k["low"][-1][0])
        self.deep, self.turn = f(k["deep"]), f(k["turn"])

    def share(self, q):
        """0 at the upper outline, 1 at the lower."""
        x = np.minimum(np.abs(q[..., 0]), self.end)
        a, b = self.top(x), self.low(x)
        return (a - q[..., 1]) / np.maximum(a - b, 0.05)

    def inside(self, q):
        """About the distance from the outline, cm, + inside."""
        x = np.abs(q[..., 0])
        s = np.minimum(x, self.end)
        d = np.minimum(np.minimum(self.top(s) - q[..., 1], q[..., 1] - self.low(s)), self.end - x)
        part = self.k.get("part", 0)
        return np.minimum(d, x - part * np.clip(self.share(q), 0, 1)) if part else d

    def way(self, q):
        """Combing direction in x, y."""
        x = q[..., 0]
        a = np.radians(self.turn(np.minimum(np.abs(x), self.end))) * np.tanh(x / 0.25)
        return np.stack([np.sin(a), -np.cos(a)], -1)

    def skin(self, q):
        return np.stack([q[..., 0], q[..., 1], self.z(q[..., ::-1])], -1)

    def normal(self, q, e=0.25):
        a = self.skin(q + [e, 0]) - self.skin(q - [e, 0])
        b = self.skin(q + [0, e]) - self.skin(q - [0, e])
        n = unit(np.cross(a, b))
        return n * -np.sign(n[..., 2:])

    def high(self, q):
        """Height of the hair over the skin."""
        s = np.clip(self.share(q), 0, 1.2)
        return self.deep(np.minimum(np.abs(q[..., 0]), self.end)) * (0.30 + 0.70 * np.sin(np.clip(s, 0, 1) * np.pi * 0.62) ** 0.8)

    # ------------------------------------------------ geometry
    def card(self):
        n, m, k0 = 22, 4, self.k.get("clear", 0)
        out = 0.22
        X = np.linspace(-self.end - out, self.end + out, n + 1)
        x = np.minimum(np.abs(X), self.end)
        a, b = self.top(x) + out * 0.6, self.low(x) - out
        t = np.linspace(0, 1, m + 1)
        q = np.stack([np.repeat(X[:, None], m + 1, 1), a[:, None] + (b - a)[:, None] * t], -1)
        edge = np.minimum(np.minimum(t * 3, (1 - t) * 3.5 + 0.35)[None], 1) * np.minimum((self.end + out - np.abs(X)) / 0.7, 1)[:, None]
        N = self.normal(q)
        P = self.skin(q) + N * (0.035 + k0 + self.high(q) * 0.55 * np.clip(edge, 0, 1))[..., None]
        i = (np.arange(n)[:, None] * (m + 1) + np.arange(m)).ravel()
        T = np.concatenate([np.stack([i, i + 1, i + m + 1], 1), np.stack([i + 1, i + m + 2, i + m + 1], 1)])
        q = q.reshape(-1, 2)
        return dict(p=P.reshape(-1, 3), n=N.reshape(-1, 3), tri=T, uv=self.place(q) / SIZE, q=q)

    def tufts(self, rng):
        k = self.k
        wide, long, gap = k["tuft"]
        roots = []
        for row, s0 in enumerate(k.get("rows", (0.62, 0.32, 0.05))):   # lowest first, the upper ones lie over them
            x = np.arange(-self.end + gap / 2 + (row % 2) * gap / 2, self.end - 0.05, gap)
            x = x + rng.uniform(-.3, .3, len(x)) * gap
            ax = np.minimum(np.abs(x), self.end)
            s = s0 + rng.uniform(-.12, .12, len(x))
            y = self.top(ax) + (self.low(ax) - self.top(ax)) * np.clip(s, 0.02, 1)
            keep = (np.abs(x) > k.get("part", 0) * 0.6) & (self.end - np.abs(x) > 0.12)
            roots.append(np.stack([x, y, np.full(len(x), row)], 1)[keep])
        r = np.concatenate(roots)
        n, seg = len(r), k.get("seg", 4)
        q = r[:, :2]
        L = long * rng.uniform(.8, 1.2, n)
        room = np.maximum(self.top(np.minimum(np.abs(q[:, 0]), self.end)) - self.low(np.minimum(np.abs(q[:, 0]), self.end)), 0.25)
        L = L * np.interp(np.abs(q[:, 0]), [0, 0.9], [k.get("middle", 1.0), 1])
        cosine = np.cos(np.radians(self.turn(np.minimum(np.abs(q[:, 0]), self.end))))
        L = np.minimum(L, room * 1.15 / np.maximum(cosine, 0.35))
        path = [q]
        stray = np.radians(rng.normal(0, k.get("stray", 9), n))
        for _ in range(seg):
            w = self.way(path[-1])
            w = np.stack([w[:, 0] * np.cos(stray) - w[:, 1] * np.sin(stray), w[:, 0] * np.sin(stray) + w[:, 1] * np.cos(stray)], 1)
            path.append(path[-1] + w * (L / seg)[:, None])
        Q = np.stack(path, 1)
        u = np.linspace(0, 1, seg + 1)
        level = rng.uniform(.85, 1.12, n)[:, None]
        lift = np.interp(u, [0, .3, .75, 1], [0.15, 0.95, 1.0, 0.80])
        # past the lower outline the hair falls, it does not follow the lip into the mouth
        base = Q.copy()
        N = self.normal(Q)
        M = self.skin(base) + N * (0.04 + k.get("clear", 0) + self.high(Q) * lift * level)[..., None]
        for _ in range(2):
            M[:, 1:-1] = M[:, 1:-1] * .5 + (M[:, :-2] + M[:, 2:]) * .25
        run = unit(np.gradient(M, axis=1))
        side = unit(np.cross(N, run))
        W = wide * rng.uniform(.8, 1.2, n)[:, None] * np.interp(u, [0, .2, .6, 1], [.75, 1, .95, k.get("blunt", .55)])
        P = np.stack([M - side * W[..., None] / 2, M + side * W[..., None] / 2], 2)
        NN = np.stack([unit(N - side * .4), unit(N + side * .4)], 2)
        a = np.arange(seg) * 2
        one = np.concatenate([np.stack([a, a + 1, a + 2], 1), np.stack([a + 1, a + 3, a + 2], 1)])
        T = (one[None] + np.arange(n)[:, None, None] * (seg + 1) * 2).reshape(-1, 3)
        P, NN = P.reshape(-1, 3), NN.reshape(-1, 3)
        c = np.array(CELLS, float)[rng.integers(len(CELLS), size=n)]
        flip = rng.random(n) < .5
        s = np.where(flip[:, None], [[1.0, 0.0]], [[0.0, 1.0]])
        U = np.broadcast_to((c[:, 0, None] + s * (c[:, 2] - c[:, 0])[:, None])[:, None], (n, seg + 1, 2))
        V = np.broadcast_to((c[:, 1, None] + u * (c[:, 3] - c[:, 1])[:, None])[..., None], (n, seg + 1, 2))
        return dict(p=P, n=NN, tri=T, uv=np.stack([U, V], -1).reshape(-1, 2) / SIZE, q=np.repeat(Q, 2, 1).reshape(-1, 2), count=n)

    # ------------------------------------------------ texture
    def _place(self):
        lo = np.array([-self.end - 0.3, min(self.k["low"], key=lambda a: a[1])[1] - 0.3])
        hi = np.array([self.end + 0.3, max(self.k["top"], key=lambda a: a[1])[1] + 0.2])
        x0, y0, x1, y1 = CARD
        return lo, hi, np.array([(x1 - x0) / (hi[0] - lo[0]), (y1 - y0) / (hi[1] - lo[1])])

    def place(self, q):
        lo, hi, s = self._place()
        return np.stack([CARD[0] + (q[..., 0] - lo[0]) * s[0], CARD[1] + (hi[1] - q[..., 1]) * s[1]], -1)

    def paint(self, rng):
        s, k = Sheet(SIZE), self.k
        style = dict(count=46, bend=0.06, root=0.25, point=0.55, ends=0.6, clump=0.5, shine=0.12, tufts=3, thick=0.85, gap=0.35)
        for i, c in enumerate(CELLS):
            s.lock(c, {**style, **k.get("strands", {})}, rng, (1.10, 0.86, 1.0)[i % 3])
        n = k.get("hairs", 2600)
        lo, hi, _ = self._place()
        q = rng.uniform(lo, hi, (n * 6, 2))
        ins = self.inside(q)
        soft = k.get("soft", 0.18)
        q = q[rng.random(len(q)) < np.clip(ins / soft, 0, 1) * 0.95 + (ins > 0) * 0.05][:n]
        steps = 10
        L = k["tuft"][1] * rng.uniform(.5, .95, len(q))
        path, a = [q], np.radians(rng.normal(0, 9, len(q)))
        for _ in range(steps):
            w = self.way(path[-1])
            w = np.stack([w[:, 0] * np.cos(a) - w[:, 1] * np.sin(a), w[:, 0] * np.sin(a) + w[:, 1] * np.cos(a)], 1)
            path.append(path[-1] + w * (L / steps)[:, None])
        Q = np.stack(path, 1)
        far = self.inside(Q)
        pts, wide, lum, deep = [], [], [], []
        for i in range(len(Q)):
            out = np.nonzero(far[i] < -rng.uniform(0, k.get("ragged", 0.14)))[0]
            m = max(2, out[0] + 1) if len(out) else steps + 1
            z, v = rng.random(), np.linspace(0, 1, m)
            pts.append(self.place(Q[i, :m]))
            wide.append((1.5 - 0.6 * z) * k.get("thick", 1.0) * np.clip((1.05 - v) / .4, .3, 1) ** .6)
            lum.append((0.46 + 0.26 * z) * rng.normal(1, .09) * (0.82 + 0.18 * np.clip(v / .3, 0, 1)))
            deep.append(z * 9)
        s.strands(pts, wide, lum, deep, CARD)
        return s.finish(spec=0.16, rough=0.54, **k.get("gloss", {}))

    # ------------------------------------------------
    def build(self, mod=MOD):
        rng = np.random.default_rng(self.k.get("seed", 1))
        parts = [self.card(), self.tufts(rng)]
        o, T = 0, []
        for a in parts:
            t = a["tri"]
            face = np.cross(a["p"][t[:, 1]] - a["p"][t[:, 0]], a["p"][t[:, 2]] - a["p"][t[:, 0]])
            back = (face * a["n"][t].mean(1)).sum(1) < 0
            t[back] = t[back][:, ::-1]
            T.append(t + o)
            o += len(a["p"])
        G = {n: np.concatenate([a[n] for a in parts]) for n in ("p", "n", "uv", "q")}
        G["tri"] = np.concatenate(T)
        # skin that carries it: the upper lip, never the lower, also where the hair hangs over the mouth
        q = G["q"].copy()
        q[:, 1] = np.maximum(q[:, 1], np.interp(np.abs(q[:, 0]), [0, 2.4, 3.3, 4.2], [40.1, 40.0, 39.4, 38.6]))
        q[:, 1] = np.minimum(q[:, 1], np.where(np.abs(q[:, 0]) < 2, 41.5, 60))
        wide = q.copy()
        q[:, 0] = np.clip(q[:, 0], -3.5, 3.5)                    # long tips go with the corner of the mouth, not with the cheek
        ok = (HEAD.p[:, 2] < -5) & (HEAD.n[:, 2] < 0.2) & (HEAD.p[:, 1] > 33) & (HEAD.p[:, 1] < 43)
        ok &= ~((np.abs(HEAD.p[:, 0]) < 3.0) & (HEAD.p[:, 1] < 39.55))
        at = np.nonzero(ok)[0]
        dist, near = cKDTree(HEAD.p[at]).query(self.skin(q), 6)
        w = 1 / (dist + 0.12) ** 2
        w /= w.sum(1, keepdims=True)
        full = np.zeros((len(HEAD.p), len(HEAD.bones)))
        np.add.at(full, (np.arange(len(HEAD.p))[:, None], np.clip(HEAD.ix, 0, None)), np.where(HEAD.ix < 0, 0, HEAD.w))
        W = (full[at[near]] * w[..., None]).sum(1)
        top = np.argsort(-W, 1)[:, :4]
        v = np.take_along_axis(W, top, 1)
        v = np.where(v > 1e-3, v, 0)
        G["ix"], G["w"] = np.where(v > 0, top, -1), v / v.sum(1, keepdims=True)
        out = Path(mod) / FOLDER / self.name.removeprefix("cwp_")
        out.mkdir(parents=True, exist_ok=True)
        write_mesh(out / (self.name + ".mesh"), self.name + "Shape", G)
        fat = read_mesh(ROOT + "male_head/blendshapes/male_head_bs_fat_head.mesh")[0]
        # here every point goes with the skin right under it, and none ends up deeper in the skin than it was
        dist, near = cKDTree(HEAD.p[at]).query(self.skin(wide), 6)
        w = 1 / (dist + 0.12) ** 2
        w /= w.sum(1, keepdims=True)
        F = {**G, "p": G["p"] + ((fat.p - HEAD.p)[at[near]] * w[..., None]).sum(1)}
        F["n"] = unit(G["n"] + ((fat.n - HEAD.n)[at[near]] * w[..., None]).sum(1))
        want = np.clip(standing(G["p"], HEAD.p, HEAD.n)[0], 0.02, 0.35)
        for _ in range(3):
            now, up = standing(F["p"], fat.p, unit(fat.n))
            F["p"] = F["p"] + up * np.clip(want - now, 0, None)[:, None]
        write_mesh(out / (self.name + "_bs_fat.mesh"), self.name + "_bs_fatShape", F, base=self.name)
        for key, im in zip(("diffuse", "normal", "properties"), self.paint(rng)):
            ddsfile.save(out / ("%s_%s.dds" % (self.name, key)), im, "DXT5")
        a = ASSET % dict(n=self.name)
        a = a.replace('.mesh"\n\n\tmesh', '.mesh"\n\n\tblend_shape = { id = "%s_bs_fat" type = "%s_bs_fat.mesh" }\n\n\tmesh' % (self.name, self.name), 1)
        a = a.replace('_mesh"\n\n\tgame', '_mesh"\n\n\tattribute = { name = "head_bs_fat_head" blend_shape = "%s_bs_fat" }\n\n\tgame' % self.name, 1)
        (out / (self.name + ".asset")).write_text(a, encoding="utf-8-sig", newline="\n")
        print("%s: %d points, %d triangles (%d tufts)" % (self.name, len(G["p"]), len(G["tri"]), parts[1]["count"]))


if __name__ == "__main__":
    from cuts.moustaches import MOUSTACHES
    for n in (MOUSTACHES if sys.argv[1] == "all" else sys.argv[1].split(",")):
        Tash(n, MOUSTACHES[n]).build(*sys.argv[2:3])
