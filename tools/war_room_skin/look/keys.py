"""Keys: buttons of every kind, round keys, boxes to tick, tabs, folding headings.

The kind of a key shows in its build and its tint, its state in the light. Both can be told apart
without seeing red and green:

    plain     raised slab of lacquer                  up       light on the upper edge
    action    piece of the table: rim, band, cloth    chosen   a lamp along the upper edge
    map       blue glass, corners of a target         off      black, sunk, faint hatching
    red       dark red, striped ends
"""
import numpy as np

from base import (BT, CORE, KEYS, LACQUER, LAMP, OFF, PITCH, SIGN, STEEL, bulb, cov, disc, facing_up, felt, glyph,
                  line, ring, well)
from build import tex
from paint import Tex, box, circle, clip, grey, polyline, rgb, round_box, smooth, strip

GLASS = "#CFE6F0"           # light on the blue glass


def kind(name):
    return "red" if "red" in name else "_map_interaction" if "map" in name else "_action" if "_action" in name else ""


# --- square keys ----------------------------------------------------------------------------------
def face(what, state):
    """One frame of a key. The middle is tiled, so everything that changes stays in the 14 pixels of
    the border. Edges and light are painted here because no other layer knows the state."""
    t = Tex(38, 38, ss=4)
    d = round_box(t.x, t.y, 2, 2, 36, 35, 4)
    f = facing_up(d)
    t.over("#000000", 0.65 * np.exp(-np.square(np.maximum(d + 1.5 * (t.y < 8), 0) / 2.2)))
    if state == "off":
        t.over(OFF, cov(t, d))
        return well(t, d, 0.0, 0.16, 8)
    on = state == "chosen"
    edge = line(t, d + 1, 2)
    if what == "_action":
        t.over(PITCH, cov(t, d))
        t.over(LAMP, edge * np.where(f > 0.5, 0.42 + 0.30 * smooth(0.5, 1, f), 0.22 + 0.20 * smooth(0, 0.5, f)))
        t.over(KEYS[what][on], cov(t, d + 7))
    else:
        t.over(KEYS[what][on], cov(t, d))
        if what == "red":           # ground of the stripes, see button_bevel
            t.over("#6E261C", cov(t, d) * cov(t, np.minimum(t.x, 38 - t.x) - 13))
        side, up = (0.14, 0.40) if "map" in what else (0.22, 0.62)
        t.over(STEEL, edge * (side + (up - side) * smooth(0.5, 1, f)) * smooth(0.2, 0.5, f))
        t.over("#000000", edge * 0.8 * smooth(0.45, 0, f))
    if "map" in what:
        near = np.maximum(np.minimum(t.x, 38 - t.x), np.minimum(t.y, 37 - t.y))
        t.over(GLASS, line(t, d + 1.5, 3) * cov(t, near - 13) * 0.92)
    if on:
        t.over(LAMP, cov(t, d + 1) * 0.42 * np.exp(-np.maximum(t.y - 6, 0) / 2.6) * smooth(14, 11, t.y))
        t.over(CORE, cov(t, np.maximum(d, t.y - 6)))
    return t


@tex(BT + "default_button_bg.dds", BT + "default_button_bg_action.dds",
     BT + "default_button_bg_map_interaction.dds", BT + "red_button_bg.dds")
def button_bg(w, h, name):
    return strip([face(kind(name), s) for s in ("up", "chosen", "off")])


@tex(BT + "default_button_bevel.dds", BT + "default_button_bevel_action.dds",
     BT + "default_button_bevel_map_interaction.dds", BT + "red_button_bevel.dds")
def button_bevel(w, h, name):
    """Light on the face, the same in every state: a slab darkens towards its foot, cloth lies in the
    shadow of its rim."""
    t = Tex(w, h, ss=2)
    if kind(name) == "_action":
        return t.over("#000000", clip(1 - t.y / 10) ** 1.5 * 0.55)
    t.over("#000000", clip(1 - (h - t.y) / 14) ** 1.6 * 0.45)
    t.over("#FFFFFF", clip(1 - t.y / 24) ** 2 * 0.05)
    if kind(name) == "red":
        # Black only, so that the stripes go out with the key. Counted from the nearer edge: on a low
        # key the middle is left out, and upper and lower half must still meet.
        x, y = np.minimum(t.x, w - t.x), np.minimum(t.y, h - t.y)
        t.over("#000000", cov(t, x - 10) * clip((3 - np.abs((x + y) % 12 - 6)) * 0.7 * t.ss + 0.5) * 0.95)
        t.over("#000000", line(t, x - 11, 2) * 0.7)
    return t


@tex(BT + "button_disabled_stripes.dds")
def button_disabled_stripes(w, h, name):
    """Hatching of a key that is off: 26 stripes across and 7 down, so that it tiles."""
    t = Tex(w // 2, h, ss=2)
    phase = (t.x / (w / 2 - 4) * 26 + t.y / (h - 4) * 7) % 1
    return strip([Tex(w // 2, h), t.over("#C8C8C4", clip((0.16 - np.abs(phase - 0.5)) * 9 * t.ss + 0.5) * 0.42)])


@tex(BT + "default_button_frame.dds")
def default_button_frame(w, h, name):
    """Round action keys, whatever their state: only the slot in which the key sits."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 3, 4)
    t.over("#000000", 0.5 * np.exp(-np.square(np.maximum(d, 0) / 3)) * (d > 0))
    return t.over(STEEL, line(t, d + 1, 2) * 0.13)


@tex(BT + "default_button_frame_map_interaction.dds")
def default_button_frame_map(w, h, name):
    """Long arms of the target corners. They stay when the key is off, the bright corners go out."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 3, 3)
    near = np.maximum(np.minimum(t.x, w - t.x), np.minimum(t.y, h - 1 - t.y))
    return t.over(GLASS, line(t, d + 1.5, 3) * cov(t, near - 23) * 0.34)


@tex(BT + "default_button_frame_fancy_small.dds", BT + "default_button_frame_fancy_big.dds")
def default_button_frame_fancy(w, h, name):
    """Primary: a guard on either side of the key. It leaves the lamp line at the top free."""
    t = Tex(w, h, ss=2)
    big = "big" in name
    x = np.minimum(t.x, w - t.x)
    d = np.minimum(box(x, t.y, 2, 8, 8, h - 4), box(x, t.y, 2, h - 8, 36 if big else 14, h - 4))
    return t.over(STEEL, cov(t, d) * (0.66 - 0.30 * smooth(8, 40, t.y)))


@tex(BT + "default_button_texture.dds")
def default_button_texture(w, h, name):
    return grey(0.5 + (felt(w, h, 71) - 0.5) * 0.08)


@tex(BT + "default_button_wood_border.dds")
def default_button_ends(w, h, name):
    """Keys get darker towards their ends."""
    t = Tex(w, h)
    return grey(0.5 - 0.14 * smooth(120, 0, np.minimum(t.x, w - t.x)))


@tex(BT + "default_button_bg_gradient.dds")
def default_button_bg_gradient(w, h, name):
    """The lamps in the polish: light on the upper half."""
    t = Tex(w, h)
    pool = np.exp(-np.square((t.x / w - 0.5) / 0.46)) * np.exp(-np.square(t.y / h / 0.58))
    return grey(0.24 + 0.66 * pool)


@tex(BT + "default_button_mouseover.dds", BT + "expand_button_bg_mouse_enter.dds")
def mouseover(w, h, name):
    """Colour dodge: somebody turns the light up."""
    t = Tex(w, h)
    pool = np.exp(-np.square((t.x / w - 0.5) / 0.35)) * np.exp(-np.square(t.y / h / 0.8))
    k = (0.20 + 0.40 * pool) * (1 if "default" in name else 0.8)
    return np.concatenate([k[..., None] * rgb(LAMP), np.ones((h, w, 1), np.float32)], -1).astype(np.float32)


@tex(BT + "default_button_mousepress.dds")
def mousepress(w, h, name):
    return grey(np.full((h, w), 0.30))


@tex(BT + "default_button_frame_mouse_enter.dds")
def frame_mouse_enter(w, h, name):
    return grey(0.95 - 0.25 * Tex(w, h).y / h)


# --- round keys -----------------------------------------------------------------------------------
@tex(BT + "round_button_small_bg.dds", BT + "round_button_big_bg.dds")
def round_bg(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, w * 0.455)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / (w * 0.022))))
    return t.over(PITCH, cov(t, d))


@tex(*(BT + f"round_button_{s}_wood{k}.dds" for s in ("small", "big") for k in ("", "_action", "_map_interaction")))
def round_face(w, h, name):
    """Only action and map keys get round_frame on top, so the lit collar belongs here."""
    t = Tex(w, h, ss=3)
    c, what = w / 2, kind(name)
    d = circle(t.x, t.y, c, c, w * 0.45)
    t.over(PITCH, cov(t, d))
    ring(t, d + w * 0.011, w * 0.022, 0.64, 0.20)
    top, bottom = {"": ("#343635", "#101110"), "_action": ("#2A5F44", "#102A1E"),
                   "_map_interaction": ("#33545F", "#111F27")}[what]
    disc(t, c, c, w * 0.40, top, bottom)
    if "map" in what:               # cross hairs
        near = np.minimum(np.abs(t.x - c), np.abs(t.y - c))
        t.over(GLASS, cov(t, near - w * 0.011) * line(t, d + w * 0.075, w * 0.09) * 0.85)
    return t


@tex(BT + "round_button_small_frame.dds", BT + "round_button_big_frame.dds")
def round_frame(w, h, name):
    t = Tex(w, h, ss=3)
    return ring(t, circle(t.x, t.y, w / 2, h / 2, w * 0.439), w * 0.024, 0.85, 0.30, LAMP)


@tex(BT + "round_button_selected.dds", BT + "round_button_selected_icon.dds")
def round_selected(w, h, name):
    """Overlay on a chosen key: at most twice as bright, so the collar becomes a lamp."""
    t = Tex(w, h)
    r = np.hypot(t.x / w - 0.5, t.y / h - 0.5) * 2
    if "icon" in name:
        return grey(0.5 + 0.30 * np.exp(-np.square(r / 0.55)))
    return grey(0.62 + 0.38 * smooth(0.55, 0.86, r))


@tex(BT + "round_button_wood_mouse_enter.dds", BT + "round_button_frame_mouse_enter.dds")
def round_mouseover(w, h, name):
    """Overlay that turns once under the mouse: the lamps pass over the key."""
    t = Tex(w, h)
    around = (t.y / h - 0.5) / np.maximum(np.hypot(t.x / w - 0.5, t.y / h - 0.5), 0.05)
    return grey(0.72 - 0.18 * around)


# --- folding headings, column heads ---------------------------------------------------------------
@tex(BT + "expand_button_bg.dds", BT + "expand_button_bg_dropdown.dds", BT + "sort_button.dds")
def expand_button_bg(w, h, name):
    """A flat slat with a lit upper edge."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 2, 3, w - 2, h - 3, 2)
    t.over("#000000", 0.5 * np.exp(-np.square(np.maximum(d, 0) / 2)))
    t.over("#212221", cov(t, d))
    t.over("#000000", cov(t, d) * clip(1 - (h - 3 - t.y) / 20) * 0.30)
    e, f = line(t, d + 1, 2), facing_up(d)
    t.over(STEEL, e * (0.10 + 0.40 * smooth(0.5, 1, f)))
    return t.over("#000000", e * 0.7 * smooth(0.45, 0, f))


@tex(BT + "expand_arrow.dds", BT + "expand_arrow_expanded.dds")
def expand_arrow(w, h, name):
    t = Tex(w, h, ss=2)
    pts = [(38, 22), (66, 50), (38, 78)] if "expanded" not in name else [(22, 38), (50, 66), (78, 38)]
    return glyph(t, polyline(t.x, t.y, pts) - 5.5, SIGN)


@tex(BT + "expand_arrow_frontend.dds")
def expand_arrow_frontend(w, h, name):
    return strip([expand_arrow(w // 2, h, "expand_arrow"), expand_arrow(w // 2, h, "expanded")])


# --- boxes to tick --------------------------------------------------------------------------------
@tex(BT + "check_button.dds")
def check_button(w, h, name):
    """Empty: a sunk box. Ticked: a lit panel with a black tick."""
    out = []
    for on in (False, True):
        t = Tex(80, 80, ss=2)
        d = round_box(t.x, t.y, 12, 12, 68, 68, 5)
        if on:
            t.over(LAMP, 0.28 * np.exp(-np.square(np.maximum(d, 0) / 6)))
            t.over(LAMP, cov(t, d))
            t.over(CORE, cov(t, d + 5))
            t.over("#0C0C0C", cov(t, polyline(t.x, t.y, [(25, 41), (36, 53), (56, 27)]) - 5.2))
        else:
            t.over("#0B0C0B", cov(t, d))
            well(t, d, 0.3, 0.0, 14)
            t.over(STEEL, line(t, d + 1.8, 3.6) * (0.50 + 0.30 * (1 - facing_up(d))))
        out.append(t)
    return strip(out)


@tex(BT + "radio_button.dds")
def radio_button(w, h, name):
    return strip([bulb(Tex(80, 80, ss=2), 40, 40, 20, on) for on in (0, 1)])


# --- glow under the mouse -------------------------------------------------------------------------
@tex(BT + "glow_button_border.dds")
def glow_button_border(w, h, name):
    out = [Tex(150, 150)]
    for k in (1.0, 0.6):
        t = Tex(150, 150)
        d = round_box(t.x, t.y, 13, 13, 137, 137, 5)
        t.over(LAMP, k * 0.28 * np.exp(-np.square(d / 6)))
        out.append(t.over(CORE, k * line(t, d, 3) * 0.9))
    return strip(out)


@tex(BT + "glow_button.dds")
def glow_button(w, h, name):
    """Behind a line of text: light on the wall."""
    t = Tex(180, h)
    pool = np.exp(-np.square((t.x - 90) / 48) - np.square((t.y - 50) / 24)) * smooth(0, 30, np.minimum(t.x, 180 - t.x))
    return strip([Tex(180, h)] + [Tex(180, h).over(LAMP, pool * k) for k in (0.34, 0.20)])


# --- tabs -----------------------------------------------------------------------------------------
def tab(w, h, state, px=1.0, solid=0.0):
    """state: up, over, down, selected. The selected tab has its lamp on, and no floor line.
    solid: how much of the background the tab hides (tabs that stand over the open map)."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 1.5 * px, 4 * px, w - 1.5 * px, h + 20, 3 * px)
    sel = state == "selected"
    if solid:
        t.over(LACQUER, cov(t, d) * solid)
    t.over("#000000", cov(t, d) * {"up": 0.42, "over": 0.10, "down": 0.60, "selected": 0.0}[state])
    if sel or state == "over":
        t.over(LAMP, cov(t, d) * (0.24 if sel else 0.10) * np.exp(-np.maximum(t.y - 5 * px, 0) / (9 * px)))
    t.over(STEEL, line(t, d + 0.5 * px, px) * (0.24 if sel else 0.16))
    if sel:
        t.over(LAMP, cov(t, box(t.x, t.y, 6 * px, 1.0 * px, w - 6 * px, 7.5 * px)) * 0.25)
        return t.over(CORE, cov(t, round_box(t.x, t.y, 5 * px, 2.6 * px, w - 5 * px, 5.4 * px, 1.2 * px)))
    t.over(STEEL, line(t, d + 0.5 * px, px) * 0.42 * smooth(0.5, 1, facing_up(d)))
    t.over(PITCH, cov(t, h - 2 * px - t.y) * 0.9)
    return t.over(STEEL, line(t, t.y - (h - 2.5 * px), px) * 0.40)


@tex("tabs/tab_button_1.dds")
def tab_button_1(w, h, name):
    return strip([tab(80, h, s) for s in ("up", "over", "down")])


@tex("tabs/tab_button_1_selected.dds")
def tab_button_1_selected(w, h, name):
    return tab(w, h, "selected")


@tex("tabs/tab_button_outliner_selected.dds", "tabs/tab_button_outliner_not_selected.dds")
def tab_button_outliner(w, h, name):
    return tab(w, h, "up" if "not" in name else "selected", 2.4, 0.95)


@tex("tabs/tab_button_frontend.dds")
def tab_button_frontend(w, h, name):
    return strip([tab(80, h, s, 1.0, 0.8) for s in ("selected", "up", "over", "down")])


@tex("tabs/tab_divider.dds")
def tab_divider(w, h, name):
    t = Tex(w, h)
    t.over(PITCH, cov(t, h - 2 - t.y) * 0.9)
    return t.over(STEEL, line(t, t.y - (h - 2.5), 1) * 0.40)


@tex("tabs/tab_button_vertical.dds")
def tab_button_vertical(w, h, name):
    """Tabs below each other: the lamp of the open one stands at its left end."""
    out = []
    for shade, up, on in ((0.45, 0.3, 0), (0.15, 0.6, 0), (0.60, 0.2, 0), (0.0, 0.4, 1)):
        t = Tex(202, h, ss=2)
        d = round_box(t.x, t.y, 2, 2, 200, h - 2, 3)
        t.over(LACQUER, cov(t, d) * 0.9)
        t.over("#000000", cov(t, d) * shade)
        ring(t, d + 1, 2, up, 0.12)
        if on:
            t.over(LAMP, cov(t, d) * 0.24 * np.exp(-np.maximum(t.x - 8, 0) / 26))
            t.over(CORE, cov(t, round_box(t.x, t.y, 5, 6, 9, h - 6, 2)))
        out.append(t)
    return strip(out)
