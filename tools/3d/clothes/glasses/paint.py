"""Textures of the glasses: where each part lies on them, and what its surface is made of.

Every part brings a flat chart in millimetres. Both sides of a pair share one chart, and a woman's pair shares the man's texture.
All is painted at twice the size and brought down. Channels as the game's shader reads them: normal map x in red and green, y negated
in alpha; properties green specular (0.16 is ordinary plastic), blue metalness, alpha roughness. The alpha of the colour texture is
what one sees of a lens: the game shows it in four or eight steps, so it must not run smoothly from one value to another.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

import headview                                                      # noqa: F401  it makes the common tools importable
import dds
import occlusion
from solid import unit

SIZE, FINE, GUTTER = 512, 2, 7
DENSE = {"front": (3.0, 4.6), "brow": (4.0, 4.6), "lens": (3.6, 3.6), "temple": (3.0, 3.6), "wire": (3.0, 5.0), "pad": (4.0, 4.0), "hinge": (6.0, 6.0), "sleeve": (6.0, 6.0)}


# ---------------------------------------------------------------- where the parts lie
class Atlas:
    """Places for all charts of a pair: {chart: (left, top, width, height) in pixels}, by rows, tallest first."""

    def __init__(self, parts, size=SIZE):
        self.size, self.box, self.at = size, {}, {}
        for q in parts:
            lo, hi = q.uv.min(0), q.uv.max(0)
            if q.chart in self.box:
                lo, hi = np.minimum(lo, self.box[q.chart][0]), np.maximum(hi, self.box[q.chart][1])
            self.box[q.chart] = lo, hi
        want = {}
        for k, (lo, hi) in self.box.items():
            d = DENSE.get(k.split("_")[0], (4.0, 4.6))
            w, h = (hi - lo) * d
            want[k] = min(w, size - 2 * GUTTER), h
        x, y, row = GUTTER, GUTTER, 0
        for k in sorted(want, key=lambda k: (-want[k][1], k)):
            w, h = want[k]
            if x + w > size - GUTTER + 0.01:
                x, y, row = GUTTER, y + row + GUTTER, 0
            self.at[k] = (x, y, w, h)
            x, row = x + w + GUTTER, max(row, h)
        self.full = (y + row + GUTTER) / size
        if self.full > 1:
            raise SystemExit("the charts need %.0f%% of the texture" % (100 * self.full))

    def uv(self, q):
        """Texture coordinates of a part. Its own size counts, so that a smaller pair fits the same places."""
        lo, hi = q.uv.min(0), q.uv.max(0)
        if q.chart in ("hinge", "sleeve"):
            lo, hi = self.box[q.chart]
        x, y, w, h = self.at[q.chart]
        return (np.array([x, y]) + (q.uv - lo) / np.maximum(hi - lo, 1e-9) * [w, h]) / self.size


class Texels:
    """What lies under every texel of the painted sheet."""

    def __init__(self, parts, atlas, fine=FINE):
        S = self.S = atlas.size * fine
        self.part = np.full((S, S), -1)
        self.p, self.n, self.draw = (np.zeros((S, S, 3)) for _ in range(3))
        self.uv = np.zeros((S, S, 2))
        self.parts = parts
        self.dense = np.ones((S, S, 2))                               # texels for a millimetre, along both axes of the sheet
        for i, q in enumerate(parts):
            t = atlas.uv(q) * S
            lo, hi = atlas.box[q.chart]
            d = np.array(atlas.at[q.chart][2:]) * fine / np.maximum(hi - lo, 1e-9)
            for tri in q.tri:
                a, b, c = t[tri]
                x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c) - 1).astype(int), 0)
                x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c) + 1).astype(int), S)
                if x1 <= x0 or y1 <= y0:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
                if abs(det) < 1e-9:
                    continue
                v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
                w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
                m = (v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6)
                if not m.any():
                    continue
                k = np.stack([1 - v - w, v, w], -1)[m]
                at = Y[m].astype(int), X[m].astype(int)
                self.part[at] = i
                self.p[at], self.n[at], self.draw[at], self.uv[at], self.dense[at] = k @ q.p[tri], unit(k @ q.n[tri]), k @ q.draw[tri], k @ q.uv[tri], d
        self.on = self.part >= 0
        self.near = distance_transform_edt(~self.on, return_distances=False, return_indices=True)

    def of(self, test):
        """Mask of the texels whose part passes the test."""
        ok = np.array([bool(test(q)) for q in self.parts] + [False])
        return ok[self.part]

    def spread(self, a):
        """Fills the space between the charts with the nearest texel, so that nothing bleeds in where the game shrinks the texture."""
        return a[self.near[0], self.near[1]]

    def slope(self, h):
        """Tilt of the surface that a relief h (mm) makes: x and y of its normal."""
        h = self.spread(h)
        gy, gx = np.gradient(h)
        g = np.stack([gx, gy], -1) * self.dense
        return np.where(self.on[..., None], -g / np.sqrt(1 + (g ** 2).sum(-1, keepdims=True)), 0)

    def light(self, solids, lift=0.012):
        """Share of the light that reaches each texel past other parts: solids are (points, triangles, share it takes)."""
        k = self.on.copy()
        k[1::2], k[:, 1::2] = False, False                           # every other texel will do, it is soft
        out, P, N = np.ones(self.on.shape), self.p[k], self.n[k]
        dim = np.ones(len(P))
        for V, T, much in solids:
            dim *= 1 - much * (1 - occlusion.light(P, N, V, T, rays=96, near=0.15, far=4.0, lift=lift))
        seen = np.zeros(self.on.shape)
        out[k], seen[k] = dim, 1
        i = distance_transform_edt(seen == 0, return_distances=False, return_indices=True)
        out = out[i[0], i[1]]
        w = gaussian_filter(self.on.astype(float), 1.2)
        return np.where(self.on, gaussian_filter(out * self.on, 1.2) / np.maximum(w, 1e-6), 1)


# ---------------------------------------------------------------- noise in space
def noise(p, size, seed):
    """Smooth random numbers, -1 to 1, for points (..., 3); lumps of about `size`."""
    cube = np.random.default_rng(seed).uniform(-1, 1, (64, 64, 64))
    q = (np.asarray(p) / size) % 64
    return map_coordinates(cube, np.moveaxis(q, -1, 0).reshape(3, -1), order=3, mode="grid-wrap", prefilter=False).reshape(q.shape[:-1]) * 1.6


def soft(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


# ---------------------------------------------------------------- materials (colours are light, not screen values)
GOLD, SILVER, STEEL = np.array([0.76, 0.56, 0.27]), np.array([0.66, 0.65, 0.62]), np.array([0.55, 0.55, 0.55])
BLACK = np.full(3, 0.00518)                                          # 16 of 255 on the screen: a value the compressed texture can hold, so no blocks show


class Sheet:
    """Colour, alpha, specular, metalness, roughness and relief (mm) of every texel."""

    def __init__(self, tx):
        s = tx.on.shape
        self.tx, self.col, self.alpha = tx, np.zeros((*s, 3)), np.ones(s)
        self.spec, self.metal, self.rough, self.h = np.full(s, 0.2), np.zeros(s), np.full(s, 0.5), np.zeros(s)

    def put(self, m, col=None, spec=None, metal=None, rough=None, alpha=None):
        for name, v in (("col", col), ("spec", spec), ("metal", metal), ("rough", rough), ("alpha", alpha)):
            if v is not None:
                a = getattr(self, name)
                a[m] = np.broadcast_to(v, a.shape)[m]

    def save(self, stem, shade=None, colour_only=False):
        tx, f = self.tx, FINE
        down = lambda a: tx.spread(a).reshape(tx.S // f, f, tx.S // f, f, -1).mean((1, 3))
        col = self.col if shade is None else self.col * shade[..., None]
        srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.maximum(col, 1e-9) ** (1 / 2.4) - 0.055)
        a = self.alpha[..., None]
        dds.save(str(stem) + "_diffuse.dds", np.clip(down(np.concatenate([srgb, a], -1)), 0, 1) * 255, "DXT5")
        if colour_only:
            return
        xy = np.clip(tx.slope(self.h), -0.95, 0.95)
        n = np.stack([xy[..., 0], xy[..., 0], np.full(tx.on.shape, -1.0), -xy[..., 1]], -1) * 0.5 + 0.5
        dds.save(str(stem) + "_normal.dds", np.clip(down(n), 0, 1) * 255, "DXT5")
        p = np.stack([np.zeros(tx.on.shape), self.spec, self.metal, self.rough], -1)
        dds.save(str(stem) + "_properties.dds", np.clip(down(p), 0, 1) * 255, "DXT5")


def acetate(s, m, seed, colour="black"):
    """Polished plastic: deep black, or tortoiseshell with amber clouds in brown."""
    p = s.tx.p
    dull = 0.008 * noise(p, 1.6, seed) + 0.004 * noise(p, 0.35, seed + 1)
    if colour == "black":
        col = np.broadcast_to(BLACK, p.shape)
    else:
        q = p + 0.35 * np.stack([noise(p, 0.7, seed + k) for k in (2, 3, 4)], -1)
        a = noise(q, 0.62, seed + 5) + 0.35 * noise(q, 0.26, seed + 6)
        spots = soft(0.10, 0.62, a)
        deep = soft(-0.2, 0.7, noise(q, 0.9, seed + 7))
        col = mix(np.array([0.0110, 0.0048, 0.0030]), np.array([0.165, 0.052, 0.0095]), spots * (0.55 + 0.45 * deep))
        col = mix(col, np.array([0.30, 0.125, 0.026]), 0.55 * soft(0.55, 1.0, a) * deep)
    s.put(m, col, 0.22, 0, 0.135 + dull)


def metal(s, m, colour, seed, rough=0.21):
    p = s.tx.p
    n = noise(p, 0.8, seed)
    s.put(m, colour * (1 + 0.05 * n[..., None]), 1.0, 1.0, rough + 0.035 * noise(p, 0.3, seed + 1) + 0.03 * n)


def dot(s, x, y, at, r, high=0.12, edge=0.16):
    """A flush rivet head: a shallow dome in a fine groove. Returns its mask."""
    d = np.hypot(x - at[0], y - at[1])
    s.h += np.where(d < r + 0.4, high * np.sqrt(np.clip(1 - (d / (r * 1.25)) ** 2, 0, 1)) * (d < r) - 0.10 * np.exp(-((d - r) / edge) ** 2), 0)
    return d < r


# ---------------------------------------------------------------- lenses
def lens_place(s, f):
    """A viewer's x and y on the lenses, -1 to 1 from their middles, and the distance from their edges in mm."""
    tx = s.tx
    side = np.array([q.side for q in tx.parts] + [1])[tx.part]
    m = tx.of(lambda q: q.kind == "lens")
    rim = distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] / tx.dense[..., 0]
    return m, side * (tx.draw[..., 0] - f.xc) / (f.A / 2), tx.draw[..., 1] / (f.B / 2), rim


def clear(s, f, edge=0.0):
    """Glass one looks through: nothing at all over most of it, so that the eyes stay as they are. Where the sky is mirrored, above
    the eye, a quarter of the light comes from the glass. The patch ends sharply, for the game cannot fade it. edge: width of the
    ground edge that shows inside a wire rim."""
    m, x, y, rim = lens_place(s, f)
    s.put(m, (0.020, 0.024, 0.026), 0.30, 0, 0.07, 0.0)
    s.put(m & (y > 0.60 + 0.20 * x + 0.10 * x ** 2) & (rim > 0.5), (0.085, 0.095, 0.105), 1.0, 0, 0.10, 0.25)
    if edge:
        s.put(m & (rim < edge), (0.040, 0.056, 0.050), 0.5, 0, 0.14, 0.5)


def tinted(s, f):
    """Grey-green glass, dark above and lighter below. Three quarters of what one sees is the glass."""
    m, x, y, rim = lens_place(s, f)
    t = soft(0.55, -0.95, y) ** 1.3 + np.random.default_rng(4).uniform(-0.05, 0.05, y.shape)   # the grain hides the steps of the compressed colours
    s.put(m, mix(np.array([0.0060, 0.0085, 0.0066]), np.array([0.050, 0.053, 0.023]), np.clip(t, 0, 1)), 0.30, 0, 0.055, 0.75)
    s.put(m & (y > 0.62 + 0.20 * x + 0.10 * x ** 2) & (rim > 0.5), spec=0.9)               # the sky in it


# ---------------------------------------------------------------- the pairs
COLOURS = {"horn_rimmed": ("", "tortoise"), "browline": ("",), "aviator_tinted": ("",), "aviator_clear": ("",), "large_square": ("",)}
METAL = {"horn_rimmed": STEEL, "browline": SILVER, "aviator_tinted": SILVER, "aviator_clear": GOLD, "large_square": GOLD}


def rivets(s, on, places, r=0.75):
    """Rivet heads in the outer face of a temple: places as mm behind the hinge and above the middle."""
    u, v = s.tx.draw[..., 0], s.tx.draw[..., 1]
    for at in places:
        d = np.where(on, np.hypot(u - at[0], v - at[1]), 99)
        s.h += 0.05 * soft(r + 0.05, r - 0.25, d) - 0.07 * np.exp(-(((d - r - 0.08) / 0.13) ** 2))
        s.put(d < r, STEEL * 0.45, 1.0, 1.0, 0.30)


def dart(s, on, x, y, at, long=7.6):
    """The small metal plaque of the fifties: a bar with a pointed head, let into the plastic. at: its head; it runs to larger x."""
    a, b = x - at[0], np.abs(y - at[1])
    inside = np.maximum(np.minimum(np.minimum(a - 0.6, long - a), 0.85 - b), 1.45 - np.abs(a - 1.45) * 0.95 - b * 0.90)
    d = np.where(on, inside, -9)
    s.h += 0.14 * soft(-0.10, 0.45, d) - 0.05 * np.exp(-(((d + 0.18) / 0.18) ** 2))
    s.put(d > 0, SILVER, 1.0, 1.0, 0.22)


def pair(kind, f, parts, own, atlas, head, stem):
    """Paints a pair and writes its textures. parts: both sides, which take each other's light; own: what is painted."""
    tx = Texels(own, atlas)
    s = Sheet(tx)
    is_ = lambda *names: tx.of(lambda q: q.kind in names)
    face, flank = tx.n[..., 2] < -0.6, tx.n[..., 0] > 0.8            # what looks forwards, and the outer side of a temple
    along, up, across = (tx.draw[..., i] for i in range(3))
    metal(s, is_("metal"), METAL[kind], 31)
    s.put(is_("tip"), mix(np.array([0.026, 0.0100, 0.0050]), np.array([0.070, 0.027, 0.011]), soft(-0.5, 0.6, noise(tx.p, 0.6, 5))), 0.2, 0, 0.17)
    s.put(is_("bar"), np.array([0.34, 0.25, 0.155]) * (1 + 0.10 * noise(tx.p, 0.4, 6)[..., None]), 0.12, 0, 0.40)
    s.put(is_("pad"), (0.33, 0.20, 0.125), 0.16, 0, 0.22, 0.5)
    s.h -= np.where(tx.of(lambda q: q.chart == "sleeve"), 0.08 * np.exp(-(((np.abs(tx.uv[..., 1] - 2.7) - 1.1) / 0.18) ** 2)), 0)
    hinge = tx.of(lambda q: q.chart == "hinge")
    s.h -= np.where(hinge, 0.10 * (np.abs((tx.uv[..., 1] % 1.2) - 0.6) > 0.45), 0)                 # its knuckles
    (tinted if kind == "aviator_tinted" else clear)(s, f, **({"edge": 0.8} if kind == "aviator_clear" else {}))
    temple = tx.of(lambda q: q.chart == "temple") & flank

    def fittings():
        if kind == "horn_rimmed":
            rivets(s, temple, ((5.2, 2.6), (9.2, 1.7)))
        if kind == "browline":
            dart(s, tx.of(lambda q: q.chart == "brow") & face, along, up, (61.8, 17.5))
            dart(s, temple, along, up, (3.0, 0.0), 9.0)
            engraved = tx.of(lambda q: q.chart == "bridge")
            s.h -= np.where(engraved, 0.09 * np.exp(-(((np.abs(across) - 0.62) / 0.16) ** 2)) * soft(8.6, 7.4, np.abs(along - along[engraved].max() / 2)), 0)

    solids = [q for q in parts if q.kind != "lens"]
    first = np.r_[0, np.cumsum([len(q.p) for q in solids])]
    glasses = np.concatenate([q.p for q in solids]), np.concatenate([q.tri + o for q, o in zip(solids, first)]), 0.85
    skin = head.head_mesh()[0], head.head_mesh()[2].tri, 0.35                              # the face darkens the inner side a little
    shade = np.where(is_("lens"), 1, tx.light([glasses, skin]))
    plain = is_("plastic")
    relief = s.h.copy()
    for colour in COLOURS[kind]:
        s.h = relief.copy()
        acetate(s, is_("plastic"), 11, colour or "black")
        fittings()
        # no light can be taken from black without the same blocks; a flat surface has no relief at all for a like reason
        s.save(str(stem) + ("_" + colour if colour else ""), np.where(plain & (s.metal == 0), 1, shade) if not colour else shade, colour_only=bool(colour))
