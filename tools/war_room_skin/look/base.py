"""The war room: shared colours, light and materials of the skin.

The room is black, colourless and lit only from the ring of lamps above. Green cloth marks where you
decide, maps hang on the wall, and every other colour is a lamp that reports something.

    ceiling   the ring of lamps         over every window title; light from above = active, chosen
    table     green baize, black rim    title plates, action buttons, the map mode bar
    floor     black lacquer             window bodies, tooltips, plain keys, wells for lists
    walls     sloped dark concrete      everything fixed to the edge of the screen
    board     white lines on black      picture strips, the map itself
    signs     ivory line drawings       icons on keys

One light, hard and from straight above: a raised part (key, rail) has a lit top edge and a black
bottom edge, a sunk part (well, slot) has a shadow under its top edge and a lit bottom lip.

How bright things may be (stored values, 0 to 1): lamps above .85, with a halo of at most 6 screen
pixels at a quarter of the lamp; lit upper edges up to .70; other lines up to .45; grounds that
carry text at most .20.

Coordinates are texture pixels, two per pixel of a 1080p screen.
"""
import numpy as np

from paint import Tex, circle, clip, ellipse, noise, normal, rgb, smooth

# --- palette -------------------------------------------------------------------------------------
LAMP, CORE = "#E9DFCB", "#FFF8EC"         # light that falls on things, and the lamp itself
STEEL = "#A6A5A0"                         # an edge that catches the light
SIGN, SIGN_OFF = "#DAD6C8", "#85827A"     # signs on keys, lit and unlit
PITCH, LACQUER = "#060606", "#1A1C1B"     # the void, the polished floor
HEADER, WELL = "#252625", "#191A1A"       # ground of all headings (before shading), sunk lists
CONCRETE = "#212120"                      # walls
BAIZE = "#132C20"                         # the table
KEYS = {                                  # faces of the keys: up, chosen. The tint says the kind of key
    "": ("#272928", "#3D3C35"),
    "_action": ("#17382A", "#23533B"),    # baize: decides
    "_map_interaction": ("#172932", "#284A5B"),   # glass of the Big Board: goes to the map
    "red": ("#371412", "#672019"),        # guarded switch: destroys
}
OFF = "#121312"                           # face of a key that can't be pressed
BARS = {"default": "#45707F", "white": "#3E3E3A", "gold": "#A8742A", "green": "#2F7A48", "bad": "#8E2F27"}
GLOWS = {"default": "#9FE0F2", "white": "#FFFDF2", "gold": "#FFD48A", "green": "#8FE6A6", "bad": "#FF9A86"}
WEST, EAST = "#4FA3D9", "#E6382E"         # signal lamps, the same as in the style sheet for new screens
AMBER, GREEN, RED_LAMP = "#FFB02E", "#4FD17D", "#FF5A44"

BG, BT, HUD, BAR = "backgrounds/", "buttons/", "main_hud/", "progressbar/"


# --- light ---------------------------------------------------------------------------------------
def cov(t, d):
    """Coverage of a shape at the resolution the picture is painted in."""
    return clip(0.5 - d * t.ss)


def line(t, d, width):
    return clip((width / 2 - np.abs(d)) * t.ss + 0.5)


def facing_up(d):
    """1 where the edge of a shape looks at the ceiling, 0 where it looks at the floor."""
    return clip(0.5 - 0.5 * normal(d)[1])


def fall(t, w, h, b, top, side, bottom, ends=1.0):
    """Light along the frame of a nine-slice with borders of b pixels: constant in the parts that
    stretch, all change in the corners. ends: the top line at the outer corners against its middle."""
    v = np.where(t.y < b, top + (side - top) * smooth(0, b, t.y),
                 np.where(t.y > h - b, side + (bottom - side) * smooth(h - b, h, t.y), side))
    if ends != 1.0:
        m = ends + (1 - ends) * smooth(0, b, np.minimum(t.x, w - t.x))
        v = v * (1 + (m - 1) * (1 - smooth(0, b * 0.6, t.y)))
    return v


def key(t, d, face, up=0.55, shadow=0.5, w=2.0):
    """A raised part: soft shadow below, lit top edge, black bottom edge."""
    t.over("#000000", shadow * np.exp(-np.square(np.maximum(d, 0) / 3.0)) * (d > -1))
    t.over(face, cov(t, d))
    e = line(t, d + w / 2, w)
    f = facing_up(d)
    t.over(STEEL, e * up * smooth(0.45, 1.0, f))
    t.over("#000000", e * 0.75 * smooth(0.55, 0.0, f))
    return t


def well(t, d, depth=0.35, lip=0.30, soft=9.0, w=2.0, face="#000000"):
    """A sunk part: shadow under the top edge, light on the bottom lip."""
    f = facing_up(d)
    t.over(face, cov(t, d) * depth)
    t.over("#000000", cov(t, d) * clip(1 + d / soft) ** 1.6 * 0.55 * smooth(0.4, 1.0, f))
    e = line(t, d + w / 2, w)
    t.over("#000000", e * 0.7 * smooth(0.3, 0.9, f))
    t.over(STEEL, e * lip * smooth(0.75, 0.0, f))
    return t


def ring(t, d, width, up=0.85, down=0.12, color=STEEL):
    """Metal ring, lit from above."""
    f = facing_up(d)
    return t.over(color, line(t, d, width) * (down + (up - down) * smooth(0.25, 1.0, f)))


def lamps(t, bulbs, ry, power=1.0, color=CORE):
    """Bulbs: a ring of round lamps seen from the table is a ring of equal flat ellipses."""
    m = np.zeros(t.a.shape, np.float32)
    col, row = t.x[0], t.y[:, 0]
    for px, py, rx in bulbs:
        i = (slice(*np.searchsorted(row, (py - ry - 2, py + ry + 2))),
             slice(*np.searchsorted(col, (px - rx - 2, px + rx + 2))))
        if t.x[i].size:
            m[i] = np.maximum(m[i], cov(t, ellipse(t.x[i], t.y[i], px, py, rx, ry)))
    return t.over(color, m * power)


def table(x, y, cx, cy, rx, ry, n=4.0):
    """Distance to the edge of a table or to the ring of lamps over it: flat in the middle, round at
    the ends (a superellipse; n = 2 is an ellipse). Good near the edge, which is where it matters."""
    px, py = np.abs(x - cx) / rx, np.abs(y - cy) / ry
    f = np.maximum((px ** n + py ** n) ** (1 / n), 1e-4)
    slope = f ** (1 - n) * np.hypot(px ** (n - 1) / rx, py ** (n - 1) / ry)
    return np.where(f > 0.02, (f - 1) / np.maximum(slope, 1e-6), -min(rx, ry)).astype(np.float32)


def evenly(xs, ys, n):
    """n points at equal distances along a curve, both ends included."""
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
    at = np.linspace(0, s[-1], n)
    return list(zip(np.interp(at, s, xs), np.interp(at, s, ys)))


def cones(t, bulbs, reach, width=5.0, slope=0.35):
    """Light that falls from every lamp: a cone that widens and fades on its way down. 0 to 1.
    Neighbouring cones melt into one light where they are wider than the distance of the lamps."""
    m = np.zeros(t.a.shape, np.float32)
    col, row = t.x[0], t.y[:, 0]
    for px, py, _ in bulbs:
        far = 2.6 * (width + slope * reach * 2.4)
        i = (slice(*np.searchsorted(row, (py, py + reach * 2.4))), slice(*np.searchsorted(col, (px - far, px + far))))
        if t.x[i].size:
            dy = t.y[i] - py
            wide = width + slope * dy
            m[i] += np.exp(-np.square((t.x[i] - px) / wide)) * np.exp(-np.square(dy / reach)) * width / wide
    return m


def halo(t, bulbs, ry, power=0.25, reach=5.0):
    """Glow round the lamps: a quarter of their light, gone after six screen pixels."""
    m = np.zeros(t.a.shape, np.float32)
    col, row = t.x[0], t.y[:, 0]
    for px, py, rx in bulbs:
        i = (slice(*np.searchsorted(row, (py - ry - 12, py + ry + 12))),
             slice(*np.searchsorted(col, (px - rx - 12, px + rx + 12))))
        if t.x[i].size:
            d = np.maximum(ellipse(t.x[i], t.y[i], px, py, rx, ry), 0)
            m[i] = np.maximum(m[i], np.exp(-np.square(d / reach)))
    return t.over(LAMP, m * power)


def dither(t, seed=1):
    """The finished picture with half a level of noise: long dark gradients show no steps."""
    p = t.out() if isinstance(t, Tex) else t
    n = np.random.default_rng(seed).random(p.shape[:2] + (1,), dtype=np.float32) - 0.5
    p[..., :3] = clip(p[..., :3] + n / 255)
    return p


def felt(w, h, seed=3):
    """Nap of the baize, 0.5 is flat. Tiles."""
    a = noise(w, h, 2.2, seed) - 0.5
    b = noise(w, h, 5.0, seed + 1, (2.6, 0.7)) - 0.5
    c = noise(w, h, 5.0, seed + 2, (0.7, 2.6)) - 0.5
    return 0.5 + a * 0.6 + (b + c) * 0.45


def seat(t, x, y, r, up=0.6, face="#090B0B"):
    """Collar in which a round button sits."""
    d = circle(t.x, t.y, x, y, r)
    t.over("#000000", 0.75 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over(face, cov(t, d))
    ring(t, d + 1.2, 2.4, up, 0.10)


def disc(t, x, y, r, top, bottom, gloss=0.22):
    """Face of a round key: polished, so that the ring of lamps shows as an arc in its upper half."""
    d = circle(t.x, t.y, x, y, r)
    v = clip((t.y - y + r) / (2 * r))[..., None]
    t.over(rgb(top) * (1 - v) ** 1.4 + rgb(bottom) * (1 - (1 - v) ** 1.4), cov(t, d))
    up = clip((y - t.y) / np.maximum(np.hypot(t.x - x, t.y - y), 1e-3))
    t.over(LAMP, line(t, d + r * 0.14, r * 0.055) * smooth(0.35, 1.0, up) * gloss)
    return t.over("#000000", cov(t, d) * clip(1 + d / (r * 0.16)) ** 2 * 0.45 * smooth(0.2, 1.0, (t.y - y) / r))


def bulb(t, x, y, r, on=1.0, color=LAMP, core=CORE, shine=0.40, reach=0.42):
    """Jewel lamp in a socket. on: how bright. shine, reach: strength and width of its halo."""
    d = circle(t.x, t.y, x, y, r * 1.45)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / (r * 0.35))))
    t.over("#0A0B0A", cov(t, d))
    ring(t, d + r * 0.10, r * 0.2, 0.70, 0.30)
    b = circle(t.x, t.y, x, y, r)
    t.over("#1B1D1C", cov(t, b))
    if on < 1:
        t.over(STEEL, cov(t, circle(t.x, t.y, x, y - r * 0.45, r * 0.28)) * 0.35)
    t.over(color, on * shine * np.exp(-np.square(np.maximum(b, 0) / (r * reach))))
    t.over(color, cov(t, b) * on)
    return t.over(core, on * cov(t, b) * np.exp(-np.square(np.hypot(t.x - x, t.y - y + r * 0.15) / (r * 0.75))))


def glyph(t, d, color=LAMP, light=0.0, radius=8.0):
    """A sign cut out of light: dark round it, so that it stands on any ground."""
    t.over("#000000", 0.75 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    if light:
        t.over(LAMP, light * np.exp(-np.square(np.maximum(d, 0) / radius)))
    return t.over(color, cov(t, d))


def nothing(w, h, name):
    """Painter for ornaments that don't have to exist."""
    return np.zeros((h, w, 4), np.float32)
