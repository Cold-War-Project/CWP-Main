"""Bars: rows of small lamps, as on the Big Board. The tip is the brightest lamp of the row."""
import numpy as np

from base import BAR, BARS, BG, CORE, GLOWS, HUD, LAMP, PITCH, STEEL, bulb, cov, facing_up, line, ring, seat
from build import tex
from paint import Tex, circle, clip, grey, polygon, rgb, round_box, smooth, strip

EMPTY, UNLIT = "#070808", "#1B1C1B"         # the glass of a bar, a lamp that is out


def cells(t, period=16.0, gap=3.0):
    """1 on a lamp, 0 in the gap between two."""
    return clip((period - gap) / 2 + 0.5 - np.abs(t.x % period - period / 2))


# --- straight bars --------------------------------------------------------------------------------
@tex(*(BAR + f"progressbar_{k}.dds" for k in BARS))
def progressbar_fill(w, h, name):
    """Every lamp is lit from above; the middle stays calm for the number that lies on it."""
    c = rgb(BARS[name.split("_")[1][:-4]])
    t = Tex(w, h)
    v = 0.92 + 0.60 * (1 - smooth(1, 9, t.y)) - 0.22 * smooth(22, 31, t.y)
    t.over(c * 0.50, 1.0)
    return t.over(np.minimum(c * v[..., None], 1), cells(t))


@tex(BAR + "progressbar_empty.dds")
def progressbar_empty(w, h, name):
    t = Tex(w, h)
    t.over(EMPTY, 0.90)
    return t.over(UNLIT, cells(t) * 0.75)


@tex(BAR + "progressbar_frame.dds")
def progressbar_frame(w, h, name):
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 3)
    t.over(PITCH, line(t, d + 2.5, 5))
    t.over(STEEL, line(t, d + 1, 2) * (0.22 + 0.22 * smooth(0.5, 0.0, facing_up(d))))
    return t.over("#000000", (d < -5) * clip(1 + (d + 5) / 4) * 0.45)


@tex(BAR + "progressbar_gradient.dds", BAR + "progressbar_gradient_vertical.dds")
def progressbar_gradient(w, h, name):
    """Multiplied at 0.35: a tube of light, not a wedge."""
    t = Tex(w, h)
    return grey(np.exp(-np.square(((t.x / w if "vertical" in name else t.y / h) - 0.42) / 0.42)))


@tex(*(BAR + f"progressbar_{k}_glow.dds" for k in GLOWS), BAR + "progressbar_white_glow_vertical.dds")
def progressbar_glow(w, h, name):
    """Runs towards the tip: to the right, in the upright bar to the top."""
    t = Tex(w, h)
    return t.over(GLOWS[name.split("_")[1]], (1 - t.y / h if "vertical" in name else t.x / w) ** 2.6 * 0.85)


@tex(*(BAR + f"progressbar_{k}_glow_line.dds" for k in GLOWS), BAR + "progressbar_white_glow_line_vertical.dds")
def progressbar_glow_line(w, h, name):
    """The tip itself is a lamp: nearly white, with a rest of the colour of its bar."""
    return Tex(w, h, 0.45 * rgb(GLOWS[name.split("_")[1]]) + 0.55 * rgb(CORE))


@tex(BAR + "progressbar_center_divider.dds")
def progressbar_center_divider(w, h, name):
    t = Tex(w, h)
    return t.over(PITCH, 0.95).over(LAMP, line(t, t.x - 3, 2) * 0.70)


@tex(BAR + "progressbar_active_level.dds")
def progressbar_active_level(w, h, name):
    """Round the part of a bar that counts now. The game lets it shimmer."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 0, 0, w, h, 1)
    t.over(LAMP, 0.26 * np.exp(d / 5))
    return t.over(CORE, cov(t, d) * cov(t, -3 - d) * 0.92)


@tex(BAR + "progressbar_highlight.dds")
def progressbar_highlight(w, h, name):
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 13, 13, w - 13, h - 13, 4)
    t.over(LAMP, 0.26 * np.exp(-np.square(d / 6)))
    return t.over(CORE, line(t, d, 3) * 0.92)


@tex(BAR + "progressbar_marker.dds")
def progressbar_marker(w, h, name):
    """Where a bar that runs both ways stands: a lamp that slides on it."""
    t = Tex(w, h, ss=2)
    for s in (-1, 1):
        d = polygon(t.x, t.y, [(60 + s * 32, 19), (60 + s * 48, 30), (60 + s * 32, 41)])
        t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 4)))
        t.over(STEEL, cov(t, d) * 0.95)
    return bulb(t, 60, 30, 14)


# --- bars with a housing --------------------------------------------------------------------------
def housing(t, x0, y0, x1, y1):
    """Steel channel round a bar that the game draws itself. The four numbers are its clear inside."""
    d = round_box(t.x, t.y, x0, y0, x1, y1, 2)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d - 7, 0) / 4)) * (d > 0))
    t.over("#101110", cov(t, d - 7) * cov(t, -d))
    ring(t, d - 6, 2, 0.60, 0.16)
    return ring(t, d - 0.5, 1.6, 0.10, 0.40)


@tex(BG + "player_liberty_desire_bar.dds")
def player_liberty_desire_bar(w, h, name):
    t = housing(Tex(w, h, ss=2), 90, 47, w - 90, 91)
    for x in (59, w - 60):
        seat(t, x, 52, 47)
    return t


@tex(BG + "subject_liberty_desire_bar.dds")
def subject_liberty_desire_bar(w, h, name):
    t = housing(Tex(w, h, ss=2), 86, 49, w - 86, 79)
    for x in (54, 563):
        seat(t, x, 55, 40)
    return t


@tex(BAR + "cohesion_bar.dds")
def cohesion_bar(w, h, name):
    return housing(Tex(w, h, ss=2), 12, 27, w - 12, 58)


# --- round bars -----------------------------------------------------------------------------------
def round_track(size, r, width, color=None, n=30):
    """Bar bent to a ring: n lamps, all lit or all dark."""
    t = Tex(size, size, ss=2)
    c = size / 2
    d = np.abs(circle(t.x, t.y, c, c, r)) - width / 2
    a = np.arctan2(t.y - c, t.x - c) / (2 * np.pi) * n % 1
    lamp = cov(t, d + 2) * clip((0.5 - np.abs(a - 0.5)) * 2 * np.pi * r / n * t.ss - 0.8)
    if color is None:
        t.over(EMPTY, cov(t, d) * 0.92)
        ring(t, d + 1, 2, 0.45, 0.25)
        return t.over(UNLIT, lamp * 0.75)
    t.over(rgb(color) * 0.5, cov(t, d + 2))
    return t.over(np.minimum(rgb(color) * 1.35, 1), lamp)


@tex(BAR + "progress_round_default.dds", BAR + "progress_round_bad.dds")
def progress_round(w, h, name):
    return strip([round_track(h, 62, 26), round_track(h, 62, 26, BARS["bad" if "bad" in name else "default"])])


@tex(HUD + "sidebar_progress.dds", HUD + "sidebar_progress_red.dds")
def sidebar_progress(w, h, name):
    return strip([Tex(h, h), round_track(h, 34, 9, "#C2493C" if "red" in name else "#5E93A8", 24)])
