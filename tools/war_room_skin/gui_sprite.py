"""Draws interface sprites the way the game's own shader does (clausewitz/gfx/FX/cw/
pdxgui_sprite_base.fxh and cw/utility.fxh, 1.15.3): sprite types, borders, texture density,
frames, modify_texture layers and blend modes. Colours are blended as stored, not in linear light.

Canvas works in screen pixels of a 1080p game; `scale` 2 draws the same scene for a 4K screen.
"""
import functools
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dds
from pdx_gui import Node, props

STRETCH, TILED, CORNERSTRETCH = 0, 1, 2
SPRITE_TYPES = {"stretched": 0, "simple": 0, "corneredtiled": 1, "corneredstretched": 2}


class Textures:
    """Looks a texture up in several roots: the first root that has the file wins (skin, mod, vanilla)."""

    def __init__(self, roots):
        self.roots = list(roots)
        self.missing = set()

    def path(self, name):
        name = name.replace("\\", "/")
        rel = name[len("gfx/interface/"):] if name.startswith("gfx/interface/") else None
        for kind, root in self.roots:
            p = None
            if kind == "skin" and rel is not None:
                p = os.path.join(root, rel)
            elif kind == "game":
                p = os.path.join(root, name)
            if p and os.path.isfile(p):
                return p
        self.missing.add(name)
        return None

    @functools.lru_cache(maxsize=None)
    def mips(self, name):
        p = self.path(name)
        if p is None:
            return None
        return [dds.read(p)]

    def level(self, name, want):
        """Texture at 1/2**want size (box filter, as in the mip chain)."""
        chain = self.mips(name)
        if chain is None:
            return None, 0
        while len(chain) <= want:
            t = chain[-1]
            h, w = t.shape[:2]
            if h < 2 and w < 2:
                break
            t = np.pad(t, ((0, h & 1 if h > 1 else 0), (0, w & 1 if w > 1 else 0), (0, 0)), mode="edge")
            h, w = t.shape[:2]
            if h > 1:
                t = (t[0::2] + t[1::2]) * 0.5
            if w > 1:
                t = (t[:, 0::2] + t[:, 1::2]) * 0.5
            chain.append(t)
        lv = min(want, len(chain) - 1)
        return chain[lv], lv


def axis(n, size, image, b0, b1, kind, u0, us):
    """Texture coordinate for each of n output pixels along one axis (SampleSpriteTexture)."""
    u1 = u0 + us
    uv = u0 + us * (np.arange(n, dtype=np.float32) + 0.5) / n
    scale, tile_n = 1.0, 1.0
    if kind != STRETCH:
        scale = size / image
        if b0 + b1 > size:
            f = size / (b0 + b1)
            b0 = b0 * f
            b1 = size - b0
        middle = image - b0 - b1
        if kind == TILED and middle > 0:
            tile_n = (size - b0 - b1) / middle
    else:
        b0 = b1 = 0.0
    e0, e1 = b0 / image * us, b1 / image * us
    c0, c1 = u0 + e0 / scale, u1 - e1 / scale
    lo, hi = uv <= c0, uv >= c1
    mid = np.mod((uv - c0) * (tile_n / max(c1 - c0, 1e-9)), 1.0) * (us - e0 - e1) + u0 + e0
    return np.where(lo, (uv - u0) * scale + u0, np.where(hi, (uv - u1) * scale + u1, mid))


def bilinear(tex, u, v):
    h, w = tex.shape[:2]
    x = np.clip(u * w - 0.5, 0, w - 1)
    y = np.clip(v * h - 0.5, 0, h - 1)
    x0, y0 = x.astype(int), y.astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (x - x0)[None, :, None], (y - y0)[:, None, None]
    rows = tex[y0] * (1 - fy) + tex[y1] * fy
    return rows[:, x0] * (1 - fx) + rows[:, x1] * fx


def border_of(p):
    b = p.get("spriteborder", [0, 0])
    bx, by = (b + [0, 0])[:2] if isinstance(b, list) else (0, 0)
    f = lambda k, d: float(p.get(k, d))
    return (f("spriteborder_left", bx), f("spriteborder_right", bx),
            f("spriteborder_top", by), f("spriteborder_bottom", by))


def sample(textures, p, w, h, scale):
    """RGBA of one layer at w x h screen pixels."""
    name = p.get("texture")
    if not name:
        return None
    full, _ = textures.level(name, 0)
    if full is None:
        return None
    th, tw = full.shape[:2]
    kind = SPRITE_TYPES.get(str(p.get("spritetype", "stretched")).lower(), 0)
    density = float(p.get("texture_density", 1))
    fs = p.get("framesize")
    u0 = v0 = 0.0
    us = vs = 1.0
    fw, fh = tw, th
    if fs:
        fw, fh = fs[0] * density, fs[1] * density  # frame sizes are given in screen pixels
        cols = max(1, int(tw // fw))
        fr = max(0, int(float(p.get("frame", 1))) - 1)
        rowsn = max(1, int(th // fh))
        us, vs = fw / tw, fh / th
        u0, v0 = (fr % cols) * us, min(fr // cols, rowsn - 1) * vs
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    bl, br, bt, bb = border_of(p)
    u = axis(nw, w, fw / density, bl, br, kind, u0, us)
    v = axis(nh, h, fh / density, bt, bb, kind, v0, vs)
    if kind == STRETCH:
        ratio = max(fw / nw, fh / nh)
    else:
        ratio = density / scale
    want = 0 if ratio <= 1 else np.log2(ratio)
    lo = int(np.floor(want + 1e-6))
    tex, _ = textures.level(name, lo)
    out = bilinear(tex, u, v)
    frac = want - lo
    if frac > 0.02:
        tex2, _ = textures.level(name, lo + 1)
        out = out * (1 - frac) + bilinear(tex2, u, v) * frac
    m = str(p.get("mirror", "")).lower()
    if "horizontal" in m:
        out = out[:, ::-1]
    if "vertical" in m:
        out = out[::-1]
    return out


def overlay(a, b):
    return np.where(a < 0.5, 2 * a * b, 1 - 2 * (1 - a) * (1 - b))


def blend(base, top, op, mode, mask):
    rgb, t = base[..., :3], top[..., :3]
    o = op * mask
    if mode == "add":
        rgb = rgb + t * o
    elif mode == "overlay":
        rgb = overlay(rgb, t) * o + rgb * (1 - o)
    elif mode == "multiply":
        rgb = rgb * t * o + rgb * (1 - o)
    elif mode == "colordodge":
        d = np.where(t >= 1, t, np.minimum(rgb / np.maximum(1 - t, 1e-6), 1))
        rgb = d * o + rgb * (1 - o)
    elif mode == "lighten":
        rgb = np.maximum(rgb, t) * o + rgb * (1 - o)
    elif mode == "darken":
        rgb = np.minimum(rgb, t) * o + rgb * (1 - o)
    elif mode == "normal":
        k = o * top[..., 3:4]
        rgb = rgb * (1 - k) + t * k
    elif mode == "alphamultiply":
        a = base[..., 3:4] * (1 + (top[..., 3:4] - 1) * o)
        return np.concatenate([rgb, a], -1), mask
    elif mode == "mask":
        return base, top[..., 3:4] * op
    return np.concatenate([rgb, base[..., 3:4]], -1), mask


class Canvas:
    def __init__(self, w, h, scale=1, color=(0, 0, 0)):
        self.scale = scale
        self.rgb = np.zeros((round(h * scale), round(w * scale), 3), np.float32)
        self.rgb[:] = color
        self.size = (w, h)

    def put(self, layer, x, y, alpha=1.0):
        s = self.scale
        x0, y0 = round(x * s), round(y * s)
        h, w = layer.shape[:2]
        H, W = self.rgb.shape[:2]
        ax, ay = max(0, -x0), max(0, -y0)
        bx, by = min(w, W - x0), min(h, H - y0)
        if bx <= ax or by <= ay:
            return
        part = np.clip(layer[ay:by, ax:bx], 0, 1)
        a = part[..., 3:4] * alpha
        dst = self.rgb[y0 + ay:y0 + by, x0 + ax:x0 + bx]
        dst[:] = dst * (1 - a) + part[..., :3] * a

    def image(self):
        return Image.fromarray((np.clip(self.rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


class Painter:
    """Puts templates, icons and text on a canvas."""

    def __init__(self, canvas, lib, textures, fonts):
        self.c, self.lib, self.t, self.fonts = canvas, lib, textures, fonts

    def sprite(self, nodes, x, y, w, h, alpha=1.0, color=None, frame=None):
        p = props(nodes)
        if frame is not None:
            p["frame"] = frame
        mar = p.get("margin", [0, 0])
        mx, my = (mar + [0, 0])[:2] if isinstance(mar, list) else (0, 0)
        ml, mr = float(p.get("margin_left", mx)), float(p.get("margin_right", mx))
        mt, mb = float(p.get("margin_top", my)), float(p.get("margin_bottom", my))
        x, y, w, h = x - ml, y - mt, w + ml + mr, h + mt + mb
        base = sample(self.t, p, w, h, self.c.scale)
        if base is None:
            return
        mask = 1.0
        for n in nodes:
            if n.kind == "node" and n.key == "modify_texture":
                mn = self.lib.expand(n.value, n.scope)
                mp = props(mn)
                top = sample(self.t, mp, w, h, self.c.scale)
                if top is None:
                    continue
                if isinstance(mp.get("color"), list):
                    top = top * np.array((mp["color"] + [1, 1, 1, 1])[:4], np.float32)
                base, mask = blend(base, top, float(mp.get("alpha", 1)),
                                   str(mp.get("blend_mode", "normal")).lower(), mask)
        col = color if color is not None else (p["color"] if isinstance(p.get("color"), list) else None)
        if col is not None:
            base = base * np.array((list(col) + [1, 1, 1, 1])[:4], np.float32)
        try:
            pa = float(p.get("alpha", 1))
        except ValueError:
            pa = 1.0
        self.c.put(base, x, y, alpha * pa)

    def template(self, name, x, y, w, h, alpha=1.0, overrides=None, color=None, frame=None):
        """A template that is either one layer or a list of background = { } layers."""
        self.nodes(self.lib.expand(self.lib.templates[name], overrides), x, y, w, h, alpha, color, frame)

    def nodes(self, nodes, x, y, w, h, alpha=1.0, color=None, frame=None):
        if any(n.kind == "prop" and n.key == "texture" for n in nodes):
            self.sprite(nodes, x, y, w, h, alpha, color, frame)
        for n in nodes:
            if n.kind == "node" and n.key == "background":
                self.sprite(self.lib.expand(n.value, n.scope), x, y, w, h, alpha, color)

    def icon(self, texture, x, y, w, h, alpha=1.0, color=None, mirror=None, framesize=None, frame=None, **more):
        nodes = [Node("prop", "texture", texture if texture.startswith("gfx/") else "gfx/interface/" + texture)]
        if mirror:
            nodes.append(Node("prop", "mirror", mirror))
        for k, v in more.items():
            if isinstance(v, (list, tuple)):
                nodes.append(Node("node", k, [Node("item", None, str(i)) for i in v]))
            else:
                nodes.append(Node("prop", k, str(v)))
        if framesize:
            nodes.append(Node("node", "framesize", [Node("item", None, str(i)) for i in framesize]))
        self.sprite(nodes, x, y, w, h, alpha, color, frame)

    def picture(self, im, x, y, w, h, alpha=1.0):
        s = self.c.scale
        im = im.convert("RGBA").resize((round(w * s), round(h * s)), Image.LANCZOS)
        self.c.put(np.asarray(im, np.float32) / 255, x, y, alpha)

    @functools.lru_cache(maxsize=None)
    def _font(self, name, px):
        return ImageFont.truetype(self.fonts[name], px)

    def text(self, s, x, y, size=16, color=(0.76, 0.74, 0.72), font="body", align="left", shadow=True, width=None):
        """x, y: left (or centre / right) and vertical middle, in screen pixels."""
        k = self.c.scale
        f = self._font(font, max(6, round(size * k)))
        x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
        tw = f.getlength(s)
        if width and tw > width * k:
            while s and f.getlength(s + "...") > width * k:
                s = s[:-1]
            s += "..."
            tw = f.getlength(s)
        asc, desc = f.getmetrics()
        im = Image.new("L", (int(tw) + 8, asc + desc + 8), 0)
        ImageDraw.Draw(im).text((4, 4 + asc), s, font=f, fill=255, anchor="ls")
        a = np.asarray(im, np.float32) / 255
        ox = {"left": 0, "center": tw / 2, "right": tw}[align]
        px, py = x - (ox + 4) / k, y - (asc + desc) / 2 / k - 4 / k
        if shadow:
            sh = np.zeros(a.shape + (4,), np.float32)
            sh[..., 3] = a * 0.8
            self.c.put(sh, px + 1 / k, py + 1.2, 0.9)
        lay = np.zeros(a.shape + (4,), np.float32)
        lay[..., :3] = color
        lay[..., 3] = a
        self.c.put(lay, px, py)
        return tw / k
