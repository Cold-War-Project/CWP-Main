"""Bezels of round instruments: a chart, a sign or a face sits in a ring of machined steel.

One profile for all of them, drawn in the size that is needed. Its outer slope is cut at the angle at which it mirrors
the lamps above, the inner one drops into a black groove. In the ring lies a shallow dish or nothing at all.
"""
import functools

import numpy as np

import parts as P
from base import BG, LAMP, SIGN, cov, seat
from build import tex
from paint import Tex, circle, clip, rgb, round_box
from stage import Stage, metal, paint

STEEL, BRIGHT = metal("#A3A19B", 0.22), metal("#D6D4CC", 0.18)
DISH = paint("#0E0F0E", 0.5)
WIDE = 7.0              # of the ring, times size
RING = [(0, -4), (0, 0.9), (0.4, 1.7), (3.5, 3.6), (4.1, 3.7), (4.6, 3.5), (6.4, 2.2), (6.8, 1.0), (7.0, -4)]


def oval(cx, cy, rx, ry, k=256):
    t = np.linspace(0, 2 * np.pi, k, endpoint=False)
    p = np.stack([cx + rx * np.cos(t), cy - ry * np.sin(t)], 1)
    n = np.stack([np.cos(t) / rx, -np.sin(t) / ry], 1)
    n /= np.hypot(*n.T)[:, None]
    return lambda o=0.0: p - n * o


def bezel(*a, **k):
    """A lit edge stays darker than any lamp, also where it mirrors one."""
    p = photo(*a, **k).copy()
    c = p[..., :3]
    p[..., :3] = np.where(c > 0.6, 0.6 + 0.16 * (1 - np.exp(-(c - 0.6) / 0.16)), c)
    return p


@functools.lru_cache(None)
def photo(w, h, cx, cy, rx, ry, size=1.0, dish=0.0, second=0.0, m="dark", zoom=2, samples=48):
    """rx, ry: outer edge. dish: how far its slope reaches in. second: a thin ring this far inside the first."""
    m = {"dark": STEEL, "bright": BRIGHT}[m]
    s, shape = Stage(w, h, zoom), oval(cx, cy, rx, ry)
    s.ground(z=-3.5 * size)
    P.ring(s, shape, [(o * size, z * size) for o, z in RING], m)
    if second:
        a = WIDE * size + second
        s.loft(shape, [(WIDE * size - 1, -3.3 * size), (a + 2 * size, -3.3 * size)], P.HOLE, cap=False)
        P.ring(s, shape, [(a + o * size * 0.42, z * size * 0.42 - 0.6) for o, z in RING], m)
    if dish:
        a, k = WIDE * size - 0.5, np.linspace(0, 1, 5)
        s.loft(shape, [*zip(a + dish * k, size * (1.9 * (1 - k) ** 2 - 3.3))], DISH, smooth=60)
    return s.shoot(samples)


def framed(p, cx, cy, rx, ry):
    """Outside the ring its shadow fades before the picture ends."""
    h, w = p.shape[:2]
    x, y = np.arange(w) + 0.5 - cx, np.arange(h)[:, None] + 0.5 - cy
    gap = min(cx - rx, w - cx - rx, cy - ry, h - cy - ry)
    p[..., 3] *= clip((gap - (np.hypot(x / rx, y / ry) - 1) * min(rx, ry)) / (0.9 * gap))
    return p


def pool(p, r, light, up=0.12):
    """Lamp light on the ground inside the radius r."""
    h, w = p.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    x, y = x - w / 2, y - h / 2
    v = light * np.exp(-np.square(np.hypot(x, y + up * h) / (0.62 * r))) * clip(r - np.hypot(x, y) + 0.5)
    p[..., :3] += (rgb(LAMP) - p[..., :3]) * v[..., None]
    return p


def instrument(w, h, r, *a, **k):
    return framed(bezel(w, h, w / 2, h / 2, r, r, *a, **k), w / 2, h / 2, r, r)


def on(top, below):
    a, b = top[..., 3:], below[..., 3:] * (1 - top[..., 3:])
    return np.concatenate([(top[..., :3] * a + below[..., :3] * b) / np.maximum(a + b, 1e-4), a + b], -1).astype(np.float32)


@tex(BG + "round_frame_dec.dds")
def round_frame_dec(w, h, name):
    """What it frames covers up to four fifths of the picture."""
    return pool(instrument(w, h, 133, 2.1, 22), 118, 0.12)


@tex("piechart/piechart_frame.dds")
def pie_frame(w, h, name):
    """Reaches over the chart by 15 % at the sides and 5 % at the top and the foot. The ring lies on the edge of the
    chart; its shadow stays thin enough to see the colours."""
    p, r = instrument(w, h, h / 2.2 + 10, 1.8, zoom=1, samples=64), h / 2.2 - 3
    y, x = np.mgrid[0:h, 0:w] + 0.5
    p[..., 3] *= 1 - 0.45 * clip(r - np.hypot(x - w / 2, y - h / 2))
    return p


@tex("market_view/trade_good_icon_bg.dds")
def trade_good_icon_bg(w, h, name):
    """The game tints it with the colour of the kind of goods."""
    return pool(instrument(w, h, 79, 1.7, 14, m="bright"), 67, 0.20)


@tex("icons/institution_icons/institution_icon_bg.dds")
def institution_icon_bg(w, h, name):
    return pool(instrument(w, h, 107, 1.9, 20), 93, 0.12)


# --- faces ------------------------------------------------------------------------------------------
def portrait(w, h, cx, cy, rx, ry, band, known, zoom):
    """The game lays the face on it, cut to the ellipse rx, ry; the ring lies outside. Somebody who is in the history
    books has bright steel and a second ring."""
    size = band / WIDE * (0.72 if known else 0.86)
    p = bezel(w, h, cx, cy, rx + band, ry + band, size, 0, *((band * 0.10, "bright") if known else (0, "dark")), zoom)
    t = Tex(w, h, ss=2)
    x, y = (t.x - cx) / rx, (t.y - cy) / ry
    d = (np.hypot(x, y) - 1) * min(rx, ry)
    v, face = clip((y + 1) / 2), cov(t, d - band * 0.4)
    far = ((1 - v) ** 1.5)[..., None]
    t.over(rgb("#343534") * far + rgb("#0E0F0E") * (1 - far), face)
    t.over(LAMP, face * 0.12 * np.exp(-np.square(x / (0.35 + 0.55 * v)) - np.square(v / 0.6)))
    t.over("#000000", face * clip(1 + d / (band * 1.4)) ** 2 * 0.6)
    return on(framed(p, cx, cy, rx + band, ry + band), t.out())


@tex(*(f"portraits/portrait_frame_head{k}.dds" for k in
       ("", "_small", "_historical_info_link", "_historical_no_info_link")))
def portrait_frame_head(w, h, name):
    return portrait(w, h, 80, 80, 63, 69, 9, "historical" in name, 2)


@tex(*(f"portraits/portrait_frame_torso{k}{p}.dds" for k in ("", "_historical_info_link", "_historical_no_info_link")
       for p in ("", "_tsarpoint")))
def portrait_frame_torso(w, h, name):
    size = (289, 378, 212, 272) if "tsarpoint" in name else (290, 316, 243, 270)
    out = portrait(w, h, *size, 20, "historical" in name, 1)
    if "no_info" in name or "info" not in name:
        return out
    t, y = Tex(w, h, ss=2), size[1] + size[3] + 8           # there is more to read about this one
    seat(t, 290, y, 31, 0.66)
    t.over(SIGN, cov(t, np.minimum(circle(t.x, t.y, 290, y - 13, 4.5), round_box(t.x, t.y, 286, y - 5, 294, y + 17, 1))))
    return on(t.out(), out)
