"""Attention is light: glows, selections and the moving layers.

    lamp white   chosen, yours, look here        amber   answer me, under way
    red          danger                          green   done, allowed

Most of these are one plain colour that the game cuts out with two masks turning against each other.
Signs are ivory, so every glow is weak in its middle and strongest round the edge of what stands on it.
"""
import numpy as np

from base import AMBER, CORE, GREEN, LAMP, RED_LAMP, cov, facing_up, line, ring
from build import tex
from paint import Tex, clip, circle, cut_box, grey, polygon, rgb, round_box, smooth, strip

ANIM, MARK = "animation/", "map_markers/"


def polar(t, w, h):
    """Distance from the middle, 1 at the edge of the picture, and the angle."""
    u, v = t.x / w * 2 - 1, t.y / h * 2 - 1
    return np.hypot(u, v), np.arctan2(v, u)


# --- colours behind the turning masks ---------------------------------------------------------------
@tex(ANIM + "rotate_glow.dds", ANIM + "rotate_glow2.dds", ANIM + "rotate_glow_blue.dds",
     ANIM + "color_good.dds", ANIM + "color_bad.dds", "tutorial/tutorial_highlight_start.dds")
def plain(w, h, name):
    return Tex(w, h, GREEN if "good" in name else RED_LAMP if "bad" in name else CORE if "tutorial" in name else LAMP)


@tex(ANIM + "rotate_glow_mask.dds", ANIM + "rotate_glow_mask2.dds", ANIM + "rotate_glow_mask3.dds")
def rotate_glow_mask(w, h, name):
    """Multiplied with itself while both turn: a tight halo with broad beams that swell and fade. The rim
    lies where the things end that the game puts on top, 0.65 for keys. Mask 3 lies behind flags, icons and rows of
    many sizes, so it has no rim (behind a flag that was a tilted ring): it fades from the middle to the edge."""
    t = Tex(w, h, ss=2)
    r, a = polar(t, w, h)
    if "mask3" in name:
        light = 0.40 * np.exp(-np.power(r / 0.5, 3)) * (1 - 0.4 * smooth(0.3, 0.05, r))
        return t.over("#FFFFFF", np.sqrt(light * smooth(1.0, 0.8, r)) * (0.92 + 0.08 * np.cos(2 * a) * smooth(0, 0.45, r)))
    rim, soft, beams = 0.65, 0.09, 2
    far = np.maximum(r - rim, 0)
    light = 0.42 * np.exp(-np.square(far / soft)) + 0.08 * np.exp(-np.square(far / 0.26))
    light *= 1 - 0.78 * smooth(rim, rim - 0.22, r)
    turn = 0.80 + 0.20 * np.cos(beams * a) * smooth(0, 0.45, r)
    return t.over("#FFFFFF", np.sqrt(light * smooth(1.0, 0.8, r)) * turn)


@tex(ANIM + "rotate_glow_overlay.dds", ANIM + "rotate_glow_overlay_blue.dds")
def rotate_glow_overlay(w, h, name):
    """Colour dodge over a whole picture: the beam of a lamp that turns behind it."""
    t = Tex(w, h, ss=2)
    r, a = polar(t, w, h)
    beam = np.exp(-np.square(np.sin(a * 1.5 + 0.6) / 0.42)) * smooth(0.0, 0.5, r)
    k = beam * (0.24 if "blue" in name else 0.55) * smooth(1.42, 0.7, r)
    return np.concatenate([k[..., None] * rgb(LAMP), np.ones(k.shape + (1,), np.float32)], -1).astype(np.float32)[::2, ::2]


@tex(ANIM + "shimmer.dds")
def shimmer(w, h, name):
    """Colour dodge, slides from the upper left to the lower right: light glints on glass."""
    t = Tex(w, h)
    d = (t.x / w + t.y / h - 1) / np.sqrt(2)
    k = 0.52 * np.exp(-np.square(d / 0.085)) + 0.20 * np.exp(-np.square((d - 0.17) / 0.035))
    return np.concatenate([k[..., None] * rgb(CORE), np.ones((h, w, 1), np.float32)], -1).astype(np.float32)


# --- things that stand still ------------------------------------------------------------------------
@tex(ANIM + "ui_event_glow.dds")
def ui_event_glow(w, h, name):
    """Laid over a whole line of a list, swells and fades. Weak in the middle: there the text stands."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 18, 18, w - 18, h - 18, 6)
    return t.over(LAMP, np.where(d > 0, np.exp(-np.square(d / 8)), 0.34 + 0.66 * np.exp(d / 2.0)))


@tex(ANIM + "selected_sidepanel_arrow.dds")
def selected_sidepanel_arrow(w, h, name):
    """Beside the key of the open panel: its lamp, pointing at the window."""
    t = Tex(w, h, ss=4)
    d = polygon(t.x, t.y, [(4, 10), (17, 26), (4, 42)]) - 1.5
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 4)))
    t.over(LAMP, 0.25 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    return t.over(CORE, cov(t, d))


@tex("flag/flag_button_glow.dds")
def flag_button_glow(w, h, name):
    """Over the flag under the mouse, at half strength: the lamp behind it goes on. Little light on the
    flag itself, which must keep its colours."""
    out = [Tex(250, h)]
    for k in (1.0, 0.65):
        t = Tex(250, h)
        d = round_box(t.x, t.y, 26, 26, 224, 224, 8)
        t.over(LAMP, k * np.where(d > 0, 0.75 * np.exp(-np.square(d / 11)), 0.22 + 0.53 * np.exp(d / 9)))
        out.append(t)
    return strip(out)


@tex("selections/generic_highlight_X.dds")
def generic_highlight(w, h, name):
    """Overlay on a portrait: somebody turns the light up."""
    t = Tex(w, h)
    r, _ = polar(t, w, h)
    return grey(0.5 + 0.22 * smooth(1.0, 0.2, r))


# --- lamps under the markers of the map ---------------------------------------------------------------
HIGHLIGHTS = {"": (CORE, 1.0), "_blue": ("#A9D8EC", 0.85), "_green": (GREEN, 1.0), "_orange": (AMBER, 1.0)}


@tex(*(MARK + f"round_highlight{k}.dds" for k in HIGHLIGHTS))
def round_highlight(w, h, name):
    """A ring of light. Only its outer edge looks out under a marker; round a sea node, where it is drawn
    two and a half times as large, the map must stay visible in the middle."""
    color, power = HIGHLIGHTS[name[len(MARK + "round_highlight"):-4]]
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 70)
    fill = 0.16 + 0.50 * np.exp(np.minimum(d, 0) / 9)
    t.over(color, np.where(d < 0, fill, 0.60 * np.exp(-np.square(d / 6.5))) * power)
    return t.over(rgb(color) * 0.4 + rgb(CORE) * 0.6, line(t, d + 1.5, 5) * 0.95 * power)


# --- "look here" of the tutorial and of new things in a list --------------------------------------------
@tex("tutorial/tutorial_highlight.dds")
def tutorial_highlight(w, h, name):
    """Nine-slice with borders of 70, 50 of them outside the thing. The game lets it pulse."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 47, 47, w - 47, h - 47, 5)
    t.over("#000000", 0.55 * np.exp(-np.square(d / 9)) * (d < 0))
    t.over(LAMP, 0.34 * np.exp(-np.square(d / 13)))
    return t.over(CORE, line(t, d, 4) * 0.96)


@tex("tutorial/tutorial_highlight_start_glow.dds")
def tutorial_highlight_start_glow(w, h, name):
    t = Tex(w, h)
    r, _ = polar(t, w, h)
    return t.over(CORE, 0.8 * np.exp(-np.square(r / 0.42)) * smooth(1.0, 0.75, r))


# --- alerts in the top row -------------------------------------------------------------------------------
ALERT = "icons/alert_icons/"


@tex(ALERT + "alert_animation.dds")
def alert_animation(w, h, name):
    """Overlay on the lamp of an alert, turns by a sixteenth of a circle and jumps back: so sixteen equal
    beams, soft enough that they read as light in ribbed glass."""
    t = Tex(w, h, ss=2)
    r, a = polar(t, w, h)
    beams = 0.5 + 0.5 * np.cos(16 * a)
    return grey(0.5 + 0.30 * beams * smooth(0.25, 0.72, r))[::2, ::2]


@tex(ALERT + "alert_button_background_brighter.png", size=(150, 150))
def alert_button_background(w, h, name):
    """The game tints it red, amber or green: a signal lamp behind ribbed glass, dark in the middle where
    the sign stands. Neutral, or the tint would be wrong."""
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, 75, 75, 55)
    t.over("#FFFFFF", 0.25 * np.exp(-np.square(np.maximum(d, 0) / 9)))
    t.over("#0C0C0C", cov(t, d))
    glass = cov(t, d + 3)
    t.over("#FFFFFF", glass * (0.13 + 0.52 * smooth(-26, -4, d)))
    up = clip((75 - t.y) / 55)
    return t.over("#FFFFFF", glass * 0.30 * smooth(-22, -6, d) * smooth(0.2, 1.0, up))


@tex(ALERT + "alert_button_rim.png", size=(150, 150))
def alert_button_rim(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, 75, 75, 60)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 5)) * (d > 0))
    t.over("#0D0E0D", line(t, d + 3, 6))
    return ring(t, d + 1.2, 2.4, 0.80, 0.22)


# --- moments ----------------------------------------------------------------------------------------------
@tex(ANIM + "mobilize_effect.dds", ANIM + "mobilize_effect2.dds")
def mobilize_effect(w, h, name):
    """The order goes out: red light runs along the line of the army, half a second."""
    t = Tex(w, h)
    tall = np.exp(-np.square((t.y / h - 0.5) / 0.36)) * smooth(0, 0.16, np.minimum(t.y, h - t.y) / h)
    along = smooth(0, 0.35, np.minimum(t.x, w - t.x) / w) if "2" in name else (1 - t.x / w) ** 1.6
    return t.over(RED_LAMP, along * tall * 0.75)


def start_outline(t, w, h):
    return cut_box(t.x, t.y, 16, 16, w - 16, h - 16, 44, "br bl")


@tex(ANIM + "start_game_effect_frame.dds")
def start_game_effect_frame(w, h, name):
    """Round the name of the country when a game begins."""
    t = Tex(w, h, ss=2)
    d = start_outline(t, w, h)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 7)) * (d > -8))
    t.over("#0B0B0B", line(t, d + 6, 12))
    side = np.exp(-np.square((t.x - w / 2) / 420))
    t.over(LAMP, line(t, d + 1, 2) * (0.24 + (0.12 + 0.50 * side) * smooth(0.6, 1, facing_up(d))))
    return t.over(LAMP, line(t, d + 12.5, 2) * 0.14)


@tex(ANIM + "start_game_effect_frame_mask.dds")
def start_game_effect_frame_mask(w, h, name):
    t = Tex(w, h, ss=2)
    return t.over("#FFFFFF", cov(t, start_outline(t, w, h) + 8))
