"""Paints the hair: strands drawn one by one at four times the size, then reduced. Diffuse (light, nearly without colour; the
game multiplies it with the hair colour), strand mask in its alpha, normal map and properties."""
import math

import numba as nb
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, uniform_filter1d

from hairform import PACE, blend

BIG = 4
SIZE = 512


@nb.njit(cache=True)
def _draw(x, y, start, wide, lum, deep, L, H, A, box):
    """Strands as polylines; the higher one covers. wide per point (pixels), lum per point, deep per strand."""
    for s in range(len(start) - 1):
        x0, y0, x1, y1 = box[s]
        for i in range(start[s], start[s + 1] - 1):
            ax, ay, bx, by = x[i], y[i], x[i + 1], y[i + 1]
            dx, dy = bx - ax, by - ay
            ll = dx * dx + dy * dy + 1e-9
            r = max(wide[i], wide[i + 1]) / 2 + 1
            for py in range(max(y0, int(min(ay, by) - r)), min(y1 - 1, int(max(ay, by) + r) + 1) + 1):
                for px in range(max(x0, int(min(ax, bx) - r)), min(x1 - 1, int(max(ax, bx) + r) + 1) + 1):
                    t = min(1.0, max(0.0, ((px + .5 - ax) * dx + (py + .5 - ay) * dy) / ll))
                    ex, ey = px + .5 - ax - t * dx, py + .5 - ay - t * dy
                    w = (wide[i] * (1 - t) + wide[i + 1] * t) / 2
                    q = (ex * ex + ey * ey) / (w * w + 1e-9)
                    if q >= 1:
                        continue
                    h = deep[s] + math.sqrt(1 - q) * w * 0.5
                    if h > H[py, px]:
                        H[py, px] = h
                        L[py, px] = (lum[i] * (1 - t) + lum[i + 1] * t) * (1 - 0.30 * q)
                        A[py, px] = 1.0


class Sheet:
    def __init__(self, size=SIZE):
        n = size * BIG
        self.size, self.n = size, n
        self.L, self.H, self.A = np.full((n, n), 0.30), np.full((n, n), -40.0), np.zeros((n, n))
        self.todo = []

    def strands(self, pts, wide, lum, deep, box):
        """pts: list of (k, 2) in final pixels; wide, lum: per point arrays or numbers"""
        x = np.concatenate([p[:, 0] for p in pts]) * BIG
        y = np.concatenate([p[:, 1] for p in pts]) * BIG
        start = np.r_[0, np.cumsum([len(p) for p in pts])]
        W = np.concatenate([np.broadcast_to(w, len(p)) for w, p in zip(wide, pts)]) * BIG
        U = np.concatenate([np.broadcast_to(w, len(p)) for w, p in zip(lum, pts)])
        b = np.tile((np.array(box) * BIG).astype(np.int64), (len(pts), 1))
        _draw(x, y, start, W.astype(float), U.astype(float), np.asarray(deep, float), self.L, self.H, self.A, b)

    # ------------------------------------------------
    def lock(self, box, style, rng, tone=1.0):
        """One lock, root above, tip below. box in final pixels."""
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        k = 26
        v = np.linspace(0, 1, k)
        clump = style.get("clump", 0.45)
        bend = style.get("bend", 0.05)
        sway = bend * np.sin(v * rng.uniform(2.2, 4.2) + rng.uniform(0, 6))
        pts, wide, lum, deep = [], [], [], []
        n = int(style.get("count", 90) * 1.5)
        tone = tone * rng.normal(1, 0.03)
        tufts = rng.uniform(-0.75, 0.75, style.get("tufts", 4))
        for layer, (share, thick, base, z) in enumerate(((0.36, 2.0, 0.55, 0), (0.38, 1.05, 0.65, 5), (0.26, 0.75, 0.76, 9))):
            for _ in range(int(n * share)):
                a = rng.uniform(-1, 1) * (0.86 if layer else 0.80)
                goal = tufts[np.abs(tufts - a).argmin()]
                gap = 1 - style.get("gap", 0.20) * min(1.0, abs(goal - a) * len(tufts) * 0.8) ** 2     # dark between the tufts
                pull = clump * v ** 1.7
                x = a * (1 - pull) + goal * pull + sway * 2 + rng.normal(0, 0.05) * np.sin(v * rng.uniform(3, 8) + rng.uniform(0, 6))
                narrow = 1 - 0.10 * np.exp(-v / 0.06) - style.get("point", 0.25) * v ** 3
                x = x * narrow
                end = 0.985 - style.get("ends", 0.3) * rng.random() ** 1.6 - style.get("ends", 0.3) * 0.5 * abs(a) ** 2
                end = max(end, 0.4)
                top = rng.uniform(0.0, style.get("open", 0.05))
                t = top + (end - top) * v
                px = x0 + w * (0.5 + 0.47 * np.clip(np.interp(t, v, x), -1, 1))
                py = y0 + h * t
                pts.append(np.stack([px, py], 1))
                th = thick * rng.uniform(.75, 1.25) * style.get("thick", 1.0)
                wide.append(th * np.clip((1 - v) / 0.35, 0.25, 1) ** 0.6)
                shine = 1 + style.get("shine", 0.16) * np.exp(-((t - style.get("at", 0.36)) / 0.17) ** 2)
                root = 1 - style.get("root", 0.42) * np.exp(-t / 0.13)
                side = 1 - 0.12 * a * a
                lum.append(base * tone * gap * rng.normal(1, 0.085) * shine * root * side * (1 - style.get("tail", 0.36) * v ** 2.5))
                deep.append(z + rng.uniform(0, 5))
        self.strands(pts, wide, lum, deep, box)

    def comb(self, f, place, scale, box, shade, rng, count=12000):
        """The cap: strands along the combing direction. place: plane to final pixels. shade: function of directions."""
        q = rng.uniform(f.edge.min(0), f.edge.max(0), (count * 3, 2))
        d = f.round(q)
        ins = f.inside(d)
        ok = ins > 0.02
        if f.part is not None:                      # the bare line
            r, _, past = f.parting(d)
            ok &= (r > f.cut.PART_WIDE * rng.uniform(.6, 1.5, len(r))) | (past > 0)
        thin = f.fringe(d)                          # fewer and fewer hairs towards the edge
        if (thin > 0.5).any():
            ok &= (thin <= 0.5) | (rng.random(len(d)) < 0.05 + np.clip(ins / np.maximum(thin, 0.5), 0, 1) ** getattr(f.cut, "FADE", 2.2))
        d = d[ok][:count]
        n = len(d)
        steps = 16
        way = f.walk(d, steps)
        fine = getattr(f.cut, "FINE", 1.0)            # width of the cap's hairs
        L = np.clip(f.long(d) * 0.62, 1.5 * fine, 4.0) * rng.uniform(.7, 1.2, n)
        xy = place(f.flat(way))
        layer = rng.random(n)
        pts, wide, lum, deep = [], [], [], []
        s = shade(d)
        far = f.inside(way)
        stub = getattr(f.cut, "STUB", None)         # standing hair seen from outside: (az, el, cm) of what shows of each
        if stub:
            show = blend(stub, d) @ np.array([a[2] for a in stub], float) * rng.uniform(.6, 1.3, n)
            turn = np.radians(rng.normal(0, getattr(f.cut, "STRAY", 14), n))
        for i in range(n):
            m = int(np.clip(round(L[i] / PACE), 3, steps))
            out = np.nonzero(far[i, :m + 1] < -rng.uniform(0.0, 0.28))[0]        # no hair beyond the sheet
            if len(out):
                m = max(1, out[0])
            p = xy[i, :m + 1]
            if stub:
                a = np.linspace(0, min(show[i] / PACE, m), 4)
                p = np.stack([np.interp(a, np.arange(m + 1), p[:, c]) for c in (0, 1)], 1)
                c, t = np.cos(turn[i]), np.sin(turn[i])
                p = p[0] + (p - p[0]) @ np.array([[c, t], [-t, c]])
            v = np.linspace(0, 1, len(p))
            pts.append(p)
            wide.append((1.55 - 0.70 * layer[i]) * fine * rng.uniform(.8, 1.2) * np.clip((1.02 - v) / 0.4, 0.2, 1) ** 0.6)
            lum.append((0.50 + 0.26 * layer[i] ** 1.5) * rng.normal(1, .09) * s[i] * (0.82 + 0.18 * np.clip(v / .3, 0, 1)))
            deep.append(layer[i] * 9 + rng.uniform(0, 2))
        self.strands(pts, wide, lum, deep, box)

    def fill(self, mask, lum):
        """Closed ground under the strands of the cap (both at the big size)."""
        k = mask & (self.A < 0.5)
        self.L[k], self.A[k], self.H[k] = lum[k], 1.0, -1.0

    # ------------------------------------------------
    def finish(self, tint=(1.0, 0.905, 0.825), bump=0.62, light=1.38, spec=0.22, rough=0.50):
        """(diffuse with mask, normal, properties), 0..255, final size"""
        n = self.size
        down = lambda a: a.reshape(n, BIG, n, BIG, *a.shape[2:]).mean((1, 3))
        A = self.A
        H = np.where(A > 0, self.H, 0.0)
        ga = gaussian_filter(A, 1.0)
        soft = gaussian_filter(H * A, 1.0) / np.maximum(ga, 1e-3)
        gx = np.gradient(soft, axis=1) * A * bump
        gy = np.gradient(soft, axis=0) * A * bump
        nx, ny = -gx, -gy
        s = 1 / np.sqrt(nx * nx + ny * ny + 1)
        nx, ny = down(nx * s), down(ny * s)
        a = down(A)
        lum = down(self.L * A) / np.maximum(a, 1e-3)
        # colour runs on under the mask, so that small sizes do not get dark rims
        L, w = lum * (a > 0.02), (a > 0.02) * np.maximum(a, 0.02)
        far, fw = L * w, w
        out = np.where(a > 0.02, lum, 0)
        for r in (1, 2, 4, 8, 16):
            b, bw = gaussian_filter(far, r), gaussian_filter(fw, r)
            out = np.where((out == 0) & (bw > 1e-4), b / np.maximum(bw, 1e-9), out)
        out = np.where(out == 0, 0.5, out)
        out = np.clip(out * light, 0, 0.97)
        rgb = np.clip(out[..., None] * np.array(tint), 0, 1)
        dif = np.concatenate([rgb, a[..., None]], -1) * 255
        nor = np.stack([np.zeros_like(a), 0.5 + 0.5 * nx, np.clip(0.985 - 0.09 * np.clip(out - 0.62, 0, 1) / 0.35, 0.89, 1), 0.5 - 0.5 * ny], -1) * 255
        rough = np.clip(rough - 0.25 * (out - 0.65), 0.35, 0.8)
        pro = np.stack([np.zeros_like(a), np.full_like(a, spec), np.zeros_like(a), rough], -1) * 255
        return dif, nor, pro

