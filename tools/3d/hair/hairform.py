"""The form of a haircut: edge, parting, height above the skull and combing direction, all from a file of numbers in cuts/.

    f = Form("side_part_ivy")
    f.high(d)    height of the hair's outside above the skull in the directions d
    f.flow(d)    combing direction there (tangent to the skull)
    f.walk(d, n) path of a hair combed from d, n steps of 0.25 cm
"""
import importlib

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

from skull import C, angles, direction, normal, radius, surface, unit

SOFT = 17.0          # degrees over which neighbouring numbers blend
PACE = 0.25          # cm of a step along a hair


def blend(points, d, soft=SOFT):
    """Weights of the drawn points at the directions d."""
    q = direction(np.array([p[0] for p in points], float), np.array([p[1] for p in points], float))
    a = np.degrees(np.arccos(np.clip(d @ q.T, -1, 1)))
    w = np.exp(-(a / soft) ** 2) + 1e-3 / (1 + (a / soft) ** 4)
    return w / w.sum(-1, keepdims=True)


def dense(line, n=600):
    """A drawn line, smooth, as directions at even distances on the skull."""
    q = direction(np.array([p[0] for p in line], float), np.array([p[1] for p in line], float))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    return unit(PchipInterpolator(s, q)(np.linspace(0, s[-1], n)))


class Form:
    def __init__(self, cut):
        self.cut = k = importlib.import_module("cuts." + cut)
        self.name = k.NAME
        left = dense(k.LINE)
        right = dense([(-a, e) for a, e in (k.RIGHT or k.LINE)])
        self.line = np.concatenate([left, right[-2:0:-1]])
        rough = getattr(k, "UNEVEN", 0)
        if rough:
            rng, t = np.random.default_rng(11), np.linspace(0, 2 * np.pi, len(self.line), endpoint=False)
            a = sum(rng.normal() * np.sin(m * t + rng.uniform(0, 6)) for m in range(18, 60)) / 21 ** 0.5
            n = unit(np.cross(np.roll(self.line, -2, 0) - np.roll(self.line, 2, 0), self.line))
            self.line = unit(self.line + n * (a * rough / 9)[:, None])
        # map plane: angle from the middle of the cap, so that front edge and nape are equally far
        front, nape = k.LINE[0][1], k.LINE[-1][1]
        if k.LINE[0][0] == 180:                              # bald over the crown: the edge begins behind it
            front = 180 - front
        self.pole = direction(180.0, 180 - front - (180 - front - nape) / 2)
        self.side = np.array([1.0, 0, 0])
        self.ahead = np.cross(self.side, self.pole)
        self.ahead *= np.sign(-self.ahead[2])
        self._line = cKDTree(surface(self.line))
        self.edge = self.flat(self.line)
        self.part = dense(k.PART, 200) if k.PART else None
        if self.part is not None:
            self._part = cKDTree(surface(self.part))
            self.part_flat = self.flat(self.part)
        self._tables()

    # ------------------------------------------------ tables, so that long walks are quick
    def _tables(self):
        far = np.linalg.norm(self.edge, axis=1).max() + 0.2         # a fringe that comes forward to the temples lies far out
        n, reach = (281, 2.2) if far < 2.2 else (341, far)
        g = np.linspace(-reach, reach, n)
        q = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
        d = self.round(q)
        self._grid = (n, reach)
        self._t = {"inside": self._inside(d), "high": self._high(d)}
        for i, a in enumerate(self._flow(d).T):
            self._t["flow%d" % i] = a
        self._t = {k: a.reshape(n, n) for k, a in self._t.items()}

    def _look(self, d, *names):
        n, reach = self._grid
        q = (self.flat(d) + reach) / (2 * reach) * (n - 1)
        at = [np.ravel(q[..., 1]), np.ravel(q[..., 0])]
        return np.stack([map_coordinates(self._t[k], at, order=1, mode="nearest").reshape(q.shape[:-1]) for k in names], -1)

    def inside(self, d):
        """Distance from the hair's edge, cm, positive inside."""
        return self._look(d, "inside")[..., 0]

    def high(self, d):
        """Height of the hair's outside above the skull, cm."""
        return self._look(d, "high")[..., 0]

    def flow(self, d):
        """Combing direction, tangent to the skull."""
        d = unit(d)
        v, n = self._look(d, "flow0", "flow1", "flow2"), normal(d)
        return unit(v - n * (v * n).sum(-1, keepdims=True))

    # ------------------------------------------------ plane
    def flat(self, d):
        """Directions to the plane: distance = angle from the middle in radians; x his left, y ahead."""
        d = unit(d)
        a = np.arccos(np.clip(d @ self.pole, -1, 1))
        x, y = d @ self.side, d @ self.ahead
        r = np.maximum(np.hypot(x, y), 1e-9)
        return np.stack([x / r * a, y / r * a], -1)

    def round(self, q):
        a = np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
        return np.cos(a) * self.pole + np.sin(a) * (q[..., :1] / a * self.side + q[..., 1:] / a * self.ahead)

    # ------------------------------------------------ plane of the texture: distances as on the cap itself
    def _unroll(self, share, n=240, m=180):
        reach = max(2.15, self._grid[1])
        t, r = np.linspace(-np.pi, np.pi, n + 1), np.linspace(0, reach, m)
        q = np.stack([np.cos(t)[:, None] * r, np.sin(t)[:, None] * r], -1)
        d = self.round(q)
        p = self.shell(d, self.high(d) * share)
        S = np.c_[np.zeros(n + 1), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=-1), 1)] / 10
        S = gaussian_filter1d(S[:-1], 3, axis=0, mode="wrap")
        self._roll = r, np.r_[S, S[:1]], n

    def unroll(self, q, back=False):
        """Plane of angles to plane of the texture (radians to tens of cm), or back."""
        r, S, n = self._roll
        a, l = (np.arctan2(q[..., 1], q[..., 0]) + np.pi) / (2 * np.pi) * n, np.linalg.norm(q, axis=-1)
        if not back:
            new = map_coordinates(S, [a.ravel(), l.ravel() / r[1]], order=1, mode="nearest").reshape(l.shape)
        else:
            if not hasattr(self, "_inv"):
                g = np.linspace(0, S.max(), 260)
                self._inv = g[1], np.array([np.interp(g, s, r) for s in S])
            new = map_coordinates(self._inv[1], [a.ravel(), l.ravel() / self._inv[0]], order=1, mode="nearest").reshape(l.shape)
        return q * (new / np.maximum(l, 1e-9))[..., None]

    # ------------------------------------------------ edge and parting
    def _inside(self, d):
        d = unit(d)
        r = self._line.query(surface(d))[0]
        q, e = self.flat(d), self.edge[::3]
        f = np.roll(e, -1, 0)
        hit = np.zeros(q.shape[:-1], int)
        for a, b in zip(e, f):
            k = (a[1] > q[..., 1]) != (b[1] > q[..., 1])
            if k.any():
                hit[k] += q[k][:, 0] < (b[0] - a[0]) * (q[k][:, 1] - a[1]) / (b[1] - a[1]) + a[0]
        return np.where(hit % 2 == 1, r, -r)

    def parting(self, d):
        """(distance from the parting, cm; share of his left side 0..1; how far past its end, cm)."""
        d = unit(d)
        if self.part is None:
            return np.full(d.shape[:-1], 99.0), np.zeros(d.shape[:-1]), np.zeros(d.shape[:-1])
        r, i = self._part.query(surface(d))
        q, p = self.flat(d), self.part_flat
        i2 = np.clip(i, 1, len(p) - 2)
        t = p[i2 + 1] - p[i2 - 1]
        t /= np.linalg.norm(t, axis=-1, keepdims=True)
        v = q - p[i2]
        s = (v[..., 0] * -t[..., 1] + v[..., 1] * t[..., 0]) * -10.0            # + on his left, about cm
        s = s * np.sign(self._left_sign)
        past = np.where(i >= len(p) - 2, np.maximum((v * t).sum(-1) * 10.0, 0), 0)
        w = 0.02 + 0.9 * past
        return r, 1 / (1 + np.exp(np.clip(-s / w * 2.5, -50, 50))), past

    @property
    def _left_sign(self):
        if not hasattr(self, "_ls"):
            p = self.part_flat
            m = len(p) // 2
            t = p[m + 1] - p[m - 1]
            self._ls = -1.0 if (1.0 * -t[1]) * -1 < 0 else 1.0
        return self._ls

    # ------------------------------------------------ height, combing, length
    def _high(self, d):
        d = unit(d)
        k = self.cut
        h = blend(k.HIGH, d) @ np.array([p[2] for p in k.HIGH])
        rise = blend(k.RISE, d) @ np.array([p[2] for p in k.RISE])
        x = np.clip(self._inside(d) / rise, 0, 1)
        h = h * (1 - (1 - x) ** 2) ** 0.62
        q = self.flat(d) * 10
        thick = np.clip((h - getattr(k, "WAVES_FROM", 1.3)) / 1.2, 0, 1)
        for turn, far, much, phase in getattr(k, "WAVES", ()):
            a = np.radians(turn)
            h = h * (1 + much * thick * np.sin((q[..., 0] * np.sin(a) + q[..., 1] * np.cos(a)) * 2 * np.pi / far + phase))
        if self.part is not None:
            r, left, past = self.parting(d)
            low, over, down = k.PART_DEEP
            x = np.clip(r / (over + (down - over) * left), 0, 1)
            g = np.maximum(1 - (1 - x) ** 2, 0) ** 0.8
            g = g + (1 - g) * np.clip(past / 2.5, 0, 1)
            h = np.minimum(h, low) + np.maximum(h - low, 0) * g
        flat = getattr(k, "PLANE", None)                     # cut level: (y at the crown, rise per cm forwards, cm of soft edge, fall per cm behind the crown)
        if flat:
            y, slope, soft = flat[:3]
            s, v = surface(d), self.lean(d)
            if len(flat) > 3:
                slope = np.where(s[..., 2] > C[2], flat[3], slope)
            most = (y - slope * (s[..., 2] - C[2]) - s[..., 1]) / np.maximum(v[..., 1] + slope * v[..., 2], 0.05)
            most = np.where(v[..., 1] > 0.1, np.maximum(most, 0.2), 99)
            x = np.clip(0.5 + (h - most) / (2 * soft), 0, 1)
            h = h * (1 - x) + most * x - soft * x * (1 - x)
        return np.maximum(h, 0.03)

    def _flow(self, d):
        d = unit(d)
        k = self.cut
        side = [unit(blend(v, d) @ np.array([p[2:] for p in v], float)) for v in (k.OVER, k.DOWN)] if self.part is not None else [unit(blend(k.OVER, d) @ np.array([p[2:] for p in k.OVER], float))] * 2
        w = self.parting(d)[1][..., None]
        v = side[0] * (1 - w) + side[1] * w
        n = normal(d)
        q = self.flat(d) * 10
        for turn, far, much, phase in getattr(k, "CURL", ()):    # waves to and fro: as WAVES, but degrees sideways
            a = np.radians(turn)
            a = np.radians(much) * np.sin((q[..., 0] * np.sin(a) + q[..., 1] * np.cos(a)) * 2 * np.pi / far + phase)
            v = unit(v - n * (v * n).sum(-1, keepdims=True))
            v = v * np.cos(a)[..., None] + np.cross(n, v) * np.sin(a)[..., None]
        return unit(v - n * (v * n).sum(-1, keepdims=True))

    def long(self, d):
        return blend(self.cut.LONG, unit(d)) @ np.array([p[2] for p in self.cut.LONG], float)

    def walk(self, d, n):
        """Directions along n + 1 points of hairs combed from d (m x 3): m x (n + 1) x 3."""
        d = unit(np.atleast_2d(d))
        out = [d]
        for _ in range(n):
            a = self.flow(d)
            r = radius(d)[:, None]
            b = self.flow(unit(d + a * PACE / 2 / r))
            d = unit(d + b * PACE / r)
            out.append(d)
        return np.stack(out, 1)

    def shell(self, d, high=None):
        """Points at the height `high` (cm, or the hair's outside) above the skull. Hair of the front stands up
        more than it stands out: LEAN of the cut says where and how much."""
        d = unit(d)
        h = self.high(d) if high is None else np.asarray(high)
        return surface(d) + self.lean(d) * h[..., None]

    def lean(self, d):
        """The way the hair stands off the skull."""
        v = d
        for az, el, soft, up in getattr(self.cut, "LEAN", ()):
            a = np.degrees(np.arccos(np.clip(d @ direction(az, el), -1, 1)))
            v = v + (np.exp(-(a / soft) ** 2) * up)[..., None] * [0, 1.0, 0]
        return unit(v)

    def fringe(self, d):
        """cm over which the hair thins out towards its edge: a number of the cut, or (az, el, cm) for each place."""
        k = getattr(self.cut, "FRINGE", 0)
        if isinstance(k, (int, float)):
            return np.full(np.shape(d)[:-1], float(k))
        return blend(k, unit(d)) @ np.array([p[2] for p in k], float)

    def shell_normal(self, d, share=1.0, e=0.03):
        d = unit(d)
        a = unit(np.cross(d, np.where(np.abs(d[..., 1:2]) < 0.9, [0, 1.0, 0], [1.0, 0, 0])))
        b = np.cross(d, a)
        q = lambda v: self.shell(v, self.high(v) * share)
        n = unit(np.cross(q(unit(d + e * a)) - q(unit(d - e * a)), q(unit(d + e * b)) - q(unit(d - e * b))))
        return n * np.sign((n * d).sum(-1, keepdims=True))
