"""Bars: tubes of glass in a slim steel socket. Empty they are dark and calm, full there is light behind the
glass, and the tip is the brightest part. The body stays dark enough for the numbers that lie on it.

The game crops the fill, it doesn't squeeze it. Fill and empty tube are nine-slices with a tiled middle, so what
changes from top to bottom lies in the outer eight pixels, in the gradient or in the frame, which are stretched.
"""
import functools

import numpy as np

import parts as P
from base import BAR, BG, CORE, HUD, LAMP, STEEL, cov, facing_up, line
from build import tex
from paint import Tex, circle, grey, rgb, round_box, smooth, strip
from parts import over
from stage import Stage, disc, outline, rect
from stage import paint as material

SAMPLES = 96
BODY = {"default": "#285A71", "white": "#4B4942", "gold": "#805219", "green": "#246A3E", "bad": "#8C2B24"}
LIGHT = {"default": "#9FE0F2", "white": "#FFFDF2", "gold": "#FFD48A", "green": "#8FE6A6", "bad": "#FF9A86"}
DARK = "#0A0C0C"                            # glass with no light behind it


def color(name, of):
    return rgb(of[name.split("_")[1].split(".")[0]])


# --- straight bars --------------------------------------------------------------------------------
@tex(*(BAR + f"progressbar_{k}.dds" for k in BODY))
def progressbar_fill(w, h, name):
    t, c = Tex(w, h), color(name, BODY)
    v = 1 + 0.30 * smooth(6, 4, t.y) - 0.55 * smooth(3, 0, t.y) - 0.30 * smooth(26, 32, t.y)
    t.over(np.minimum(c * v[..., None], 1), 1.0)
    return t.over(color(name, LIGHT), 0.55 * np.exp(-np.square((t.y - 3.5) / 1.0)))     # upper wall of the tube


@tex(BAR + "progressbar_empty.dds")
def progressbar_empty(w, h, name):
    t = Tex(w, h)
    t.over(DARK, 0.94)
    t.over("#000000", 0.75 * smooth(6, 0, t.y))
    return t.over(LAMP, 0.10 * np.exp(-np.square((h - 2.2 - t.y) / 1.1)))


@tex(BAR + "progressbar_frame.dds")
def progressbar_frame(w, h, name):
    """The socket, half of its border over the bar: its lower lip catches the light. The middle carries the
    shine on the glass: this is the only layer that is stretched over the whole bar and lies under the text."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4)
    t.over("#000000", cov(t, np.abs(d + 3) - 2.5) * 0.95)
    t.over(STEEL, line(t, d + 1, 2) * (0.13 + 0.30 * smooth(0.45, 0.0, facing_up(d))))
    t.over("#000000", 0.45 * smooth(10, 6, t.y) * cov(t, d + 4))
    side = smooth(6, 12, np.minimum(t.x, w - t.x))
    return t.over(LAMP, 0.11 * np.exp(-np.square((t.y - 27) / 9)) * side)


@tex(BAR + "progressbar_gradient.dds", BAR + "progressbar_gradient_vertical.dds")
def progressbar_gradient(w, h, name):
    """Multiplied at 0.35: round, brightest a little above the middle."""
    t = Tex(w, h)
    return grey(np.exp(-np.square(((t.x / w if "vertical" in name else t.y / h) - 0.40) / 0.40)))


@tex(*(BAR + f"progressbar_{k}_glow.dds" for k in LIGHT), BAR + "progressbar_white_glow_vertical.dds")
def progressbar_glow(w, h, name):
    """Runs towards the tip: to the right, in the upright bar to the top."""
    t = Tex(w, h)
    along, across = (1 - t.y / h, t.x / w) if "vertical" in name else (t.x / w, t.y / h)
    return t.over(color(name, LIGHT), 0.90 * along ** 3.4 * (1 - 0.55 * np.square(2 * across - 1)))


@tex(*(BAR + f"progressbar_{k}_glow_line.dds" for k in LIGHT), BAR + "progressbar_white_glow_line_vertical.dds")
def progressbar_glow_line(w, h, name):
    """The tip itself: nearly white, with a rest of the colour of its bar."""
    t = Tex(w, h)
    across = t.x / w if "vertical" in name else t.y / h
    along = 1 - t.y / h if "vertical" in name else t.x / w
    return t.over(0.35 * color(name, LIGHT) + 0.65 * rgb(CORE),
                  smooth(0.0, 0.16, np.minimum(across, 1 - across)) * (0.5 + 0.5 * smooth(0, 0.5, along)))


@tex(BAR + "progressbar_center_divider.dds")
def progressbar_center_divider(w, h, name):
    t = Tex(w, h)
    return t.over("#000000", 0.90).over(LAMP, line(t, t.x - 3, 2) * 0.70)


@tex(BAR + "progressbar_active_level.dds")
def progressbar_active_level(w, h, name):
    """Over the part of a bar that counts now, like the lamp of a chosen key. The game lets it shimmer."""
    t = Tex(w, h, ss=2)
    side = np.minimum(t.x, w - t.x)
    t.over(LAMP, 0.45 * smooth(12, 2, t.y))
    t.over(LAMP, 0.35 * smooth(2.5, 1.5, np.minimum(side, h - t.y)))
    return t.over(CORE, cov(t, round_box(t.x, t.y, 1, 0.5, w - 1, 4, 1.4)))


@tex(BAR + "progressbar_highlight.dds")
def progressbar_highlight(w, h, name):
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 13, 13, w - 13, h - 13, 4)
    t.over(LAMP, 0.26 * np.exp(-np.square(d / 6)))
    return t.over(CORE, line(t, d, 3) * 0.92)


@tex(BAR + "progressbar_marker.dds")
def progressbar_marker(w, h, name):
    """Where a bar that runs both ways stands: a lamp on a slide, with a pointer to either side."""
    s = Stage(w, h, 3)
    s.ground()
    for k in (-1, 1):
        pts = [(60 + k * 27, 18), (60 + k * 27, 42), (60 + k * 46, 30)]
        s.loft(outline(pts if k > 0 else pts[::-1]), [(0, 0), (0, 3), (1.6, 4.4)], material("#7C7A75", 0.3))
    s.loft(disc(60, 30, 23), [(0, 0), (0, 4), (1.4, 5.6), (3.4, 5.8), (5.4, 4.2), (6, 1)], P.DARK_STEEL, cap=False)
    P.floor(s, disc(60, 30, 23), 5, P.HOLE, 1)
    s.ball(60, 30, 1, 14, 14, 9, material(CORE, 0.2, glow=5))
    return s.shoot(SAMPLES)


# --- bars with a housing --------------------------------------------------------------------------
def housing(w, h, inside, seats=(), y=0, r=0):
    """Steel channel round a bar that the game draws itself, with round sockets at its ends. inside stays clear."""
    x0, y0, x1, y1 = inside
    n = 40
    s = Stage(n + 8, h, 3)
    s.ground()
    s.loft(rect(-60 if seats else x0 - 7, y0 - 7, n + 60, y1 + 7, 5),
           [(0, 0), (0, 2.4), (1.4, 4), (3, 4.2), (5, 3), (6.6, -1), (7, -3)], P.DARK_STEEL, cap=False)
    a = s.shoot(SAMPLES)
    a = np.concatenate([a[:, :n], np.repeat(a[:, n:].mean(1, keepdims=True), w - 2 * n, 1), a[:, n - 1::-1]], 1)
    t = Tex(w, h, ss=2)
    a[..., 3] *= 1 - Tex(w, h, ss=2).over("#FFFFFF", cov(t, round_box(t.x, t.y, x0, y0, x1, y1, 2))).out()[..., 3]
    if seats:
        a[:, :seats[0], 3] = a[:, seats[1]:, 3] = 0
        k = r + 10
        s = Stage(2 * k, 2 * k, 3)
        s.ground()
        s.loft(disc(k, k, r), [(0, 0), (0, 0.4), (2.4, 2.2), (3.6, 2.4), (5, 1.6), (5.4, 0)], P.STEEL, cap=False)
        P.floor(s, disc(k, k, r), 5, P.HOLE, 0.2)
        b, t = s.shoot(SAMPLES), Tex(2 * k, 2 * k, ss=2)
        over(b, t.over("#000000", cov(t, circle(t.x, t.y, k, k, r - 5.4)) * 0.65).out())
        for x in seats:
            over(a, b, x - k, y - k)
    return a


@tex(BG + "player_liberty_desire_bar.dds")
def player_liberty_desire_bar(w, h, name):
    return housing(w, h, (90, 47, w - 90, 91), (59, w - 60), 52, 47)


@tex(BG + "subject_liberty_desire_bar.dds")
def subject_liberty_desire_bar(w, h, name):
    return housing(w, h, (86, 49, w - 86, 79), (54, 563), 55, 40)


@tex(BAR + "cohesion_bar.dds")
def cohesion_bar(w, h, name):
    return housing(w, h, (12, 27, w - 12, 58))


# --- round bars -----------------------------------------------------------------------------------
@functools.lru_cache(None)
def bent_tube(size, r, width, lit=None):
    """The tube bent to a ring, dark in its socket or full of light."""
    s, c = Stage(size, size, 3), size / 2
    if lit is None:
        s.ground()
        for edge, lip in ((r + width / 2 + 2, [(0, 0), (0, 1.4), (1.2, 2.6), (2.4, 2.6), (3.6, 1), (4, -1)]),
                          (r - width / 2 + 2, [(0, -1), (0.4, 1), (1.6, 2.4), (2.8, 2.4), (4, 0)])):
            s.loft(disc(c, c, edge), lip, P.DARK_STEEL, cap=False)
        s.loft(disc(c, c, r + width / 2), [(1, -1), (width - 1, -1)], P.HOLE, cap=False)
    glass = material(DARK, 0.12, coat=1.0) if lit is None else material(lit, 0.12, coat=1.0, glow=0.6)
    turn = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    s.tube([(c + r * np.cos(a), c + r * np.sin(a), 0) for a in turn], width / 2 - 3, glass, closed=True)
    a, t = s.shoot(SAMPLES), Tex(size, size)
    a[..., 3] *= smooth(0, -5, circle(t.x, t.y, c, c, c))       # the shadow ends before the picture does
    return a


@tex(BAR + "progress_round_default.dds", BAR + "progress_round_bad.dds")
def progress_round(w, h, name):
    """The game shows a slice of the full ring and the rest of the empty one, so both lie in the socket."""
    empty = bent_tube(h, 62, 26)
    return strip([empty, over(empty.copy(), bent_tube(h, 62, 26, BODY["bad" if "bad" in name else "default"]))])


@tex(HUD + "sidebar_progress.dds", HUD + "sidebar_progress_red.dds")
def sidebar_progress(w, h, name):
    """Round the keys of the side bar."""
    t = Tex(h, h, ss=2)
    d = np.abs(circle(t.x, t.y, h / 2, h / 2, 34))
    c = "#E04B3A" if "red" in name else "#62AECB"
    t.over("#000000", cov(t, d - 4) * 0.8)
    t.over(c, 0.25 * np.exp(-np.square(np.maximum(d - 2.4, 0) / 2.5)))
    t.over(c, cov(t, d - 2.4))
    return strip([Tex(h, h), t.over(CORE, 0.25 * np.exp(-np.square(d)))])
