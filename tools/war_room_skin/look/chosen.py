"""The sign of a chosen field, and the slider of a scrollbar.

A chosen field carries the same sign as a chosen key: a lamp strip on its top edge, at the same height.
"""
import numpy as np

from base import CORE, LAMP, cov, line
from build import tex
from paint import Tex, circle, clip, round_box, smooth, strip
from stage import Stage, rect
from stage import paint as material

SAMPLES = 64
EDGE = material("#56554F", 0.30)


@tex("scrollbars/scrollbar_slider.dds", "scrollbars/scrollbar_slider_horizontal.dds")
def scrollbar_slider(w, h, name):
    """A rod of satin steel in its groove. Two frames of 8 by 40 pixels, the second under the mouse. The game
    stretches the rod, so only its ends change."""
    s = Stage(8, 40, 8)
    a = np.radians(np.linspace(10, 90, 9))
    s.loft(rect(1, 1, 7, 39, 2.4), [(0, 0), *zip(2.6 * (1 - np.cos(a)), 2.4 * np.sin(a))], EDGE, smooth=70)
    p = s.shoot(SAMPLES)
    p[4:-4] = p[12:-12].mean(0, keepdims=True)
    out = []
    for light in (0.85, 1.35):
        t = Tex(8, 40)
        t.over("#000000", 0.55 * (np.abs(t.x - 4) < 4) * (np.abs(t.y - 20) < 20))
        out.append(t.over(clip(p[..., :3] * light, 0, 0.7), p[..., 3]).out())
    a = strip(out)
    return a if h > w else a.swapaxes(0, 1)


@tex("selections/highlighted_square_selection.dds", "selections/selected_square_selection.dds",
     "selections/active_square_selection.dds")
def square_selection(w, h, name):
    """The lamp strip of a chosen key, at the same place as on the key itself."""
    t = Tex(w, h, ss=4)
    d = round_box(t.x, t.y, 4, 4, w - 4, h - 4, 4)
    t.over(LAMP, line(t, d, 1.8) * (0.34 - 0.16 * smooth(0, 22, t.y) * smooth(h - 22, h, t.y)))
    ends = np.minimum(t.x, w - t.x)
    t.over(LAMP, 0.34 * np.exp(-np.maximum(t.y - 8, 0) / 5) * (t.y > 7) * smooth(21, 14, t.y) * smooth(5, 14, ends))
    strip = round_box(t.x, t.y, 7, 4.8, w - 7, 8, 1.4)
    t.over(LAMP, 0.32 * np.exp(-np.square(np.maximum(strip, 0) / 3)) * (t.y < 8))
    return t.over(CORE, cov(t, strip))


@tex("selections/highlighted_circle_selection_big.dds", "selections/highlighted_circle_selection_small.dds")
def circle_selection(w, h, name):
    """The same for round fields: the upper third of the collar burns."""
    t = Tex(w, h, ss=3)
    c, r = w / 2, w / 2 - 7
    d = circle(t.x, t.y, c, c, r)
    t.over(LAMP, line(t, d, 1.8) * 0.34)
    a = np.abs(np.arctan2(t.x - c, c - t.y))
    on = smooth(1.10, 0.85, a)
    t.over(LAMP, on * 0.32 * np.exp(-np.square(d / 5)))
    return t.over(CORE, on * line(t, d, 3.4))
