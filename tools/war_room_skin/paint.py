"""Small painting kit for interface textures: distance fields, light, noise, layers.

All coordinates are texture pixels (twice the size on a 1080p screen for most interface
textures). A Tex holds colour and alpha; out() gives the finished picture with the colour of the
nearest painted pixels under the transparent ones, so that filtering makes no dark fringe.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

import dds


def rgb(c):
    """'#0E1112' or (r, g, b) in 0 to 1."""
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.array(c, np.float32)[:3]


def clip(a, lo=0.0, hi=1.0):
    return np.clip(a, lo, hi)


def smooth(a, b, x):
    t = clip((x - a) / (b - a))
    return t * t * (3 - 2 * t)


# --- distance fields: negative inside, in pixels -------------------------------------------------
def box(x, y, x0, y0, x1, y1):
    dx = np.maximum(x0 - x, x - x1)
    dy = np.maximum(y0 - y, y - y1)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)


def round_box(x, y, x0, y0, x1, y1, r):
    return box(x, y, x0 + r, y0 + r, x1 - r, y1 - r) - r


def cut_box(x, y, x0, y0, x1, y1, c, corners="tl tr br bl"):
    """Box with 45 degree cuts of c pixels at the named corners."""
    d = box(x, y, x0, y0, x1, y1)
    k = np.sqrt(0.5)
    for name, cx, cy, sx, sy in (("tl", x0, y0, -1, -1), ("tr", x1, y0, 1, -1), ("br", x1, y1, 1, 1), ("bl", x0, y1, -1, 1)):
        if name in corners:
            d = np.maximum(d, ((x - cx) * sx + (y - cy) * sy + c) * k)
    return d


def circle(x, y, cx, cy, r):
    return np.hypot(x - cx, y - cy) - r


def ellipse(x, y, cx, cy, rx, ry):
    """Good near the edge, which is where it matters."""
    px, py = (x - cx) / rx, (y - cy) / ry
    f = np.hypot(px, py)
    g = np.hypot(px / rx, py / ry)
    return np.where(f > 1e-6, f * (f - 1) / np.maximum(g, 1e-9), -min(rx, ry))


def segment(x, y, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    t = clip(((x - x0) * vx + (y - y0) * vy) / max(vx * vx + vy * vy, 1e-9))
    return np.hypot(x - x0 - t * vx, y - y0 - t * vy)


def polyline(x, y, pts):
    d = np.full(x.shape, 1e9, np.float32)
    for a, b in zip(pts[:-1], pts[1:]):
        d = np.minimum(d, segment(x, y, *a, *b))
    return d


def polygon(x, y, pts):
    """Any simple polygon."""
    d = polyline(x, y, list(pts) + [pts[0]])
    inside = np.zeros(x.shape, bool)
    n = len(pts)
    for i in range(n):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
        if ya == yb:
            continue
        cross = ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / (yb - ya) + xa)
        inside ^= cross
    return np.where(inside, -d, d)


# --- from distance to coverage and light ---------------------------------------------------------
def cover(d):
    """1 inside, 0 outside, one pixel soft edge."""
    return clip(0.5 - d)


def stroke(d, width):
    return clip(width / 2 + 0.5 - np.abs(d)) if width >= 1 else clip(1 - np.abs(d)) * width


def glow(d, radius):
    """1 at the shape and inside it, falling off outside."""
    return np.exp(-np.square(np.maximum(d, 0) / radius))


def normal(d):
    """Direction away from the shape."""
    gy, gx = np.gradient(d)
    n = np.maximum(np.hypot(gx, gy), 1e-6)
    return gx / n, gy / n


def bevel(d, width, light=(0.0, -1.0), profile=1.0):
    """-1 to 1: how much a slope of `width` pixels along the inside of the edge faces the light."""
    nx, ny = normal(d)
    slope = clip(1 + d / width) ** profile * (d < 0.5)
    return (nx * light[0] + ny * light[1]) * slope


# --- noise, always tileable ----------------------------------------------------------------------
def noise(w, h, size, seed=0, stretch=(1.0, 1.0)):
    """Soft noise, 0 to 1 with mean 0.5. size: grain in pixels, stretch: (across, down)."""
    r = np.random.default_rng(seed).random((h, w)).astype(np.float32)
    s = max(size / 2.2, 0.01)
    n = ndimage.gaussian_filter(r, (s * stretch[1], s * stretch[0]), mode="wrap")
    n -= n.mean()
    sd = n.std()
    return clip(0.5 + n / max(sd, 1e-9) * 0.18)


def fbm(w, h, size, seed=0, octaves=4, stretch=(1.0, 1.0), gain=0.55):
    out, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    for i in range(octaves):
        out += (noise(w, h, size / 2 ** i, seed + i * 17, stretch) - 0.5) * amp
        tot += amp
        amp *= gain
    return clip(0.5 + out / tot * 1.6)


def wrinkle(w, h, size, seed=0):
    """Wrinkle finish of military electronics: rounded worms with thin dark valleys."""
    a = noise(w, h, size, seed) - 0.5
    b = noise(w, h, size * 1.35, seed + 5) - 0.5
    v = np.abs(a) + 0.6 * np.abs(b)
    v = v / np.percentile(v, 98)
    return clip(v) ** 0.6


def emboss(height, strength=1.0, light=(0.0, -1.0)):
    """Light on a height field, 0.5 is flat. Wraps, so tileable input stays tileable."""
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.5
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.5
    return clip(0.5 - (gx * -light[0] + gy * light[1]) * -strength)


# --- a picture in the making ---------------------------------------------------------------------
class Tex:
    def __init__(self, w, h, color=None, ss=1):
        """ss: supersampling. Coordinates x, y stay in texture pixels."""
        self.w, self.h, self.ss = w, h, ss
        yy, xx = np.mgrid[0:h * ss, 0:w * ss].astype(np.float32)
        self.x, self.y = (xx + 0.5) / ss, (yy + 0.5) / ss
        self.c = np.zeros((h * ss, w * ss, 3), np.float32)  # premultiplied
        self.a = np.zeros((h * ss, w * ss), np.float32)
        if color is not None:
            self.over(color, 1.0)

    def over(self, color, mask=1.0):
        """Paints a colour (or a picture h, w, 3) through a mask, on top."""
        m = np.broadcast_to(np.asarray(mask, np.float32), self.a.shape)
        c = rgb(color) if isinstance(color, (str, tuple, list)) else np.asarray(color, np.float32)
        self.c = self.c * (1 - m[..., None]) + c * m[..., None]
        self.a = self.a * (1 - m) + m
        return self

    def light(self, color, amount):
        """Adds light where something is painted already."""
        c = rgb(color) if isinstance(color, (str, tuple, list)) else np.asarray(color, np.float32)
        am = np.broadcast_to(np.asarray(amount, np.float32), self.a.shape)
        self.c = np.minimum(self.c + c * (am * self.a)[..., None], self.a[..., None])
        return self

    def shade(self, factor):
        """Multiplies the colour (1 leaves it alone)."""
        self.c = np.minimum(self.c * np.broadcast_to(np.asarray(factor, np.float32), self.a.shape)[..., None],
                            self.a[..., None])
        return self

    def lit_edge(self, d, width, hi="#8E9A9E", lo="#000000", up=0.6, down=0.6, light=(0.0, -1.0)):
        """Slope along the edge of a shape: `hi` where it faces the light, `lo` where it doesn't."""
        b = bevel(d, width, light)
        self.over(hi, clip(b) * up * (self.a > 0))
        self.over(lo, clip(-b) * down * (self.a > 0))
        return self

    def cut(self, mask):
        """Keeps only what the mask covers."""
        m = np.asarray(mask, np.float32)
        self.c = self.c * m[..., None]
        self.a = self.a * m
        return self

    def under(self, color, mask):
        """Paints behind what is there (shadows, glows)."""
        m = np.broadcast_to(np.asarray(mask, np.float32), self.a.shape) * (1 - self.a)
        self.c = self.c + rgb(color) * m[..., None]
        self.a = self.a + m
        return self

    def out(self):
        c, a = self.c, self.a
        if self.ss > 1:
            s = self.ss
            c = c.reshape(self.h, s, self.w, s, 3).mean((1, 3))
            a = a.reshape(self.h, s, self.w, s).mean((1, 3))
        solid = a > 0.02
        col = np.where(a[..., None] > 1e-4, c / np.maximum(a[..., None], 1e-4), 0)
        if solid.any() and not solid.all():
            i = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
            col = np.where(solid[..., None], col, col[i[0], i[1]])
        return np.concatenate([clip(col), clip(a)[..., None]], -1).astype(np.float32)


def grey(value, alpha=1.0):
    """Greyscale picture for the overlay layers. 0.5 changes nothing."""
    v = clip(np.asarray(value, np.float32))
    a = np.broadcast_to(np.asarray(alpha, np.float32), v.shape)
    return np.stack([v, v, v, a], -1).astype(np.float32)


def strip(frames):
    """Frames side by side."""
    return np.concatenate([f.out() if isinstance(f, Tex) else f for f in frames], 1)


def save(path, picture):
    """DDS, or PNG for the few textures that the game asks for by that name."""
    p = picture.out() if isinstance(picture, Tex) else picture
    if path.endswith(".png"):
        Image.fromarray((clip(p) * 255 + 0.5).astype(np.uint8), "RGBA").save(path, optimize=True)
    else:
        dds.write(path, p)
