"""Everything that happens to a raw render in two dimensions: tone curve, dark contour, soft halo,
scaling to the texture size, contact sheets. Needs numpy and Pillow (no Blender).

Raw renders are .npz files written by bl.render(): `rgba` is linear and premultiplied, `aux` holds
the view-space normal (red, green) and an object number (blue), used to draw thin dark lines
between the parts of an object, the way small painted icons have them.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'gfx', 'interface', 'cwp_ui')


# ---------------------------------------------------------------- small image tools

def blur(a, sigma):
    """Gaussian blur of an HxW or HxWxC array, dark outside the picture."""
    if sigma <= 0:
        return a
    r = int(np.ceil(sigma * 3))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    a = np.asarray(a, np.float32)
    for axis in (0, 1):
        pad = [(0, 0)] * a.ndim
        pad[axis] = (r, r)
        p = np.pad(a, pad)
        out = np.zeros_like(a)
        n = a.shape[axis]
        for i, w in enumerate(k):
            out += w * (p[i:i + n] if axis == 0 else p[:, i:i + n])
        a = out
    return a


def shift(a, dx=0, dy=0):
    """Move a picture by whole pixels, transparent where nothing comes in."""
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    ys, yd = (0, dy) if dy >= 0 else (-dy, 0)
    xs, xd = (0, dx) if dx >= 0 else (-dx, 0)
    hh, ww = h - abs(dy), w - abs(dx)
    if hh > 0 and ww > 0:
        out[yd:yd + hh, xd:xd + ww] = a[ys:ys + hh, xs:xs + ww]
    return out


def resize(a, size, box=None, how=Image.LANCZOS):
    """Resize a float array (HxW or HxWxC) to (width, height)."""
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize(size, how, box))
    return np.stack([resize(a[..., i], size, box, how) for i in range(a.shape[-1])], -1)


def srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - 0.055)


def linear(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.04045, x / 12.92, np.power((x + 0.055) / 1.055, 2.4))


def tone(rgb, exposure=1.0, white=2.2, heat=1.0):
    """Soft shoulder that keeps the hue: highlights roll off instead of clipping. `heat` says how
    much very bright colours turn white."""
    rgb = np.clip(rgb * exposure, 0, None)
    peak = rgb.max(-1, keepdims=True)
    new = peak * (1 + peak / (white * white)) / (1 + peak * 0.72)
    out = rgb * (new / np.maximum(peak, 1e-6))
    # very bright colours drift towards white, as on film
    heat = heat * np.clip((peak - 1.4) / 5.0, 0, 1) ** 1.2
    return np.clip(out * (1 - heat) + new * heat, 0, 1)


def saturate(rgb, amount):
    grey = (rgb * [0.30, 0.59, 0.11]).sum(-1, keepdims=True)
    return np.clip(grey + (rgb - grey) * amount, 0, 1)


def curve(rgb, contrast=0.0, gamma=1.0):
    """S-curve around the middle grey of the display."""
    rgb = np.clip(rgb, 0, 1) ** gamma
    s = rgb * rgb * (3 - 2 * rgb)
    return rgb * (1 - contrast) + s * contrast


def over(top, bottom):
    """Straight-alpha pictures, one over the other."""
    ta, ba = top[..., 3:4], bottom[..., 3:4]
    a = ta + ba * (1 - ta)
    rgb = top[..., :3] * ta + bottom[..., :3] * ba * (1 - ta)
    return np.concatenate([np.where(a > 1e-5, rgb / np.maximum(a, 1e-5), 0), a], -1)


def lines(aux, alpha, width):
    """0..1 mask of the borders between parts, from the normal and object picture."""
    a = blur(aux, width * 0.35)
    gx = np.abs(shift(a, dx=1) - shift(a, dx=-1))
    gy = np.abs(shift(a, dy=1) - shift(a, dy=-1))
    g = np.sqrt((gx ** 2 + gy ** 2).sum(-1))
    inside = blur((alpha > 0.95).astype(np.float32), width * 0.6) > 0.93
    g = np.where(inside, g, 0)
    return np.clip(blur(np.clip((g - 0.22) / 0.55, 0, 1), width * 0.35) * 1.5, 0, 1)


# ---------------------------------------------------------------- raw render to texture

def load(path):
    data = np.load(path)
    rgba = data['rgba'].astype(np.float32)
    aux = data['aux'].astype(np.float32) if 'aux' in data.files else None
    return rgba, aux


def dabs(rgb, alpha, radius):
    """Flat brush dabs with crisp borders (Kuwahara filter): every pixel takes the colour of the
    calmest of the four squares it is a corner of."""
    r = max(1, int(round(radius)))
    w = np.concatenate([rgb * alpha[..., None], alpha[..., None],
                        ((rgb ** 2).sum(-1) * alpha)[..., None]], -1)
    p = np.pad(w, ((r + 1, r), (r + 1, r), (0, 0)), mode='edge').cumsum(0).cumsum(1)
    n = r + 1

    def square(y0, x0):
        """Sum over the (r+1)x(r+1) square whose upper left corner lies y0, x0 pixels away."""
        a, b = y0 + r, x0 + r
        h, wd = alpha.shape
        return (p[a + n:a + n + h, b + n:b + n + wd] - p[a:a + h, b + n:b + n + wd]
                - p[a + n:a + n + h, b:b + wd] + p[a:a + h, b:b + wd])

    best, out = None, None
    for y0 in (-r, 0):
        for x0 in (-r, 0):
            s = square(y0, x0)
            m = np.maximum(s[..., 3:4], 1e-3)
            mean = s[..., :3] / m
            var = s[..., 4] / m[..., 0] - (mean ** 2).sum(-1)
            if best is None:
                best, out = var, mean
            else:
                pick = var < best
                best = np.where(pick, var, best)
                out = np.where(pick[..., None], mean, out)
    return np.where(alpha[..., None] > 0.01, out, rgb)


def grade(rgba, aux=None, exposure=1.0, white=2.2, saturation=1.15, contrast=0.25, gamma=1.0,
          ink=0.5, unit=4.0, brush=0.0, bloom=0.0, fall=0.0, heat=1.0):
    """Linear premultiplied render to a straight-alpha display picture of the same size.
    `unit` is the number of raw pixels in one pixel of the finished texture. `brush` is the size of
    the brush dabs in texture pixels, `bloom` the light that very bright parts throw on their
    surroundings, `fall` how much darker the lower end of the object is than the upper end."""
    alpha = np.clip(rgba[..., 3], 0, 1)
    if bloom:
        hot = np.clip(rgba[..., :3] - 1.2, 0, 6)
        rgba = rgba.copy()
        rgba[..., :3] += bloom * (blur(hot, 1.2 * unit) + 0.8 * blur(hot, 3.2 * unit)) * alpha[..., None]
    rgb = rgba[..., :3] / np.maximum(alpha, 1e-4)[..., None]
    rgb = srgb(tone(rgb, exposure, white, heat))
    rgb = curve(saturate(rgb, saturation), contrast, gamma)
    if brush:
        rgb = 0.35 * rgb + 0.65 * dabs(rgb, alpha, brush * unit)
    if fall:
        y0, y1 = solid_box(alpha)[1::2]
        t = np.clip((np.arange(alpha.shape[0]) - y0) / max(1, y1 - y0), 0, 1)
        rgb = rgb * (1 + fall * (0.45 - t))[:, None, None]
    if aux is not None and ink > 0:
        rgb = rgb * (1 - ink * lines(aux, alpha, unit)[..., None])
    return np.concatenate([np.clip(rgb, 0, 1), alpha[..., None]], -1)


def solid_box(alpha, level=0.6):
    ys, xs = np.where(alpha > level)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def place(img, size, fit=None, centre=None, scale=None):
    """Scale a straight-alpha picture into a size x size texture (or (w, h)). With `fit`, the
    larger side of the visible object gets that many pixels and its middle goes to the middle."""
    w, h = (size, size) if np.isscalar(size) else size
    pre = np.concatenate([img[..., :3] * img[..., 3:4], img[..., 3:4]], -1)
    ih, iw = img.shape[:2]
    if fit:
        x0, y0, x1, y1 = solid_box(img[..., 3])
        s = max(x1 - x0, y1 - y0) / fit
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    else:
        s = scale or iw / w
        cx, cy = iw / 2, ih / 2
    if centre:
        cx, cy = cx - centre[0] * s, cy - centre[1] * s
    # pad so that the box always lies inside the picture
    pad = int(max(w, h) * s) + 4
    pre = np.pad(pre, ((pad, pad), (pad, pad), (0, 0)))
    cx, cy = cx + pad, cy + pad
    box = (cx - w * s / 2, cy - h * s / 2, cx + w * s / 2, cy + h * s / 2)
    out = resize(pre, (w, h), box)
    a = np.clip(out[..., 3:4], 0, 1)
    rgb = np.where(a > 1e-4, out[..., :3] / np.maximum(a, 1e-4), 0)
    return np.concatenate([np.clip(rgb, 0, 1), a], -1)


def sharpen(img, amount=0.5, sigma=0.8):
    a = img[..., 3:4]
    pre = img[..., :3] * a
    low, la = blur(pre, sigma), blur(a, sigma)
    rgb = img[..., :3] + amount * (img[..., :3] - low / np.maximum(la, 1e-3)) * (a > 0.02)
    return np.concatenate([np.clip(rgb, 0, 1), a], -1)


def contour(img, dark=0.45, light=0.25, width=1.0):
    """Thin line inside the silhouette: light on top edges, dark below and at the sides."""
    a = img[..., 3]
    soft = blur(a, width * 0.8)
    rim = np.clip((1 - soft) * 2, 0, 1) * a
    up = np.clip((shift(blur(a, width * 0.6), dy=-1) - shift(blur(a, width * 0.6), dy=1)) * 1.4, -1, 1)
    below = rim * np.clip(0.65 + up, 0, 1.4)
    above = rim * np.clip(-up, 0, 1)
    rgb = img[..., :3] * (1 - np.clip(dark * below, 0, 0.9))[..., None]
    rgb = rgb + (1 - rgb) * (light * above)[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def halo(img, sigma=2.4, strength=0.72, dy=1, tight=0.35):
    """Soft dark light under the object, as the game's own icons have."""
    a = img[..., 3]
    wide = np.clip(blur(shift(a, dy=dy), sigma) * strength * 1.25, 0, strength)
    near = blur(shift(a, dy=max(0, dy)), sigma * 0.4) * tight
    dark = np.clip(1 - (1 - wide) * (1 - near), 0, 0.92)
    # fade out towards the border of the texture, so that nothing is cut off
    h, w = a.shape
    y, x = np.mgrid[0:h, 0:w] + 0.5
    border = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 3.0, 0, 1)
    under = np.zeros_like(img)
    under[..., 3] = dark * border
    return over(img, under)


# ---------------------------------------------------------------- looking at results

SLATE = (0.17, 0.19, 0.20)
BLACK = (0.0, 0.0, 0.0)


def flatten(img, back):
    a = img[..., 3:4]
    return img[..., :3] * a + np.asarray(back, np.float32) * (1 - a)


def read(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(np.float32) / 255.0


def shrink(img, factor=0.5):
    h, w = img.shape[:2]
    return place(img, (max(1, round(w * factor)), max(1, round(h * factor))), scale=1 / factor)


def save_png(path, rgb):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)
