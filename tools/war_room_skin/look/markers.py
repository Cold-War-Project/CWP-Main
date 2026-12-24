"""Plots and pins: everything that stands on the map.

The map is a black board with countries of coloured glass. A marker on it is a black plate with one lit
edge and an ivory sign; staff map symbols say what happens (arrows that meet: a front). A nib below
points at the place. Colour is a lamp: who is winning, who raids, which way is open.
"""
import numpy as np

import signs
from base import (AMBER, CORE, GREEN, LAMP, PITCH, RED_LAMP, SIGN, STEEL, WEST, cov, facing_up, halo, lamps, line,
                  nothing, ring)
from build import tex
from paint import Tex, box, circle, polygon, round_box, segment, smooth, strip

MARK = "map_markers/"


def soft(d, radius):
    """Shadow or halo outside a shape."""
    return np.exp(-np.square(np.maximum(d, 0) / radius))


# --- plates -------------------------------------------------------------------------------------------
@tex(MARK + "colored_panel.dds", MARK + "colored_panel_bright.dds")
def colored_panel(w, h, name):
    """Nine-slice, tinted by the game with the colour of a country or of a side: dark glass with a bright
    edge, so that the colour shows at the edge and ivory text stands on the rest."""
    t = Tex(w, h, PITCH, ss=2)
    lit = "bright" in name
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 2)
    t.over("#FFFFFF", cov(t, d) * ((0.34 if lit else 0.22) + 0.26 * np.exp(d / 5)))
    return t.over("#FFFFFF", line(t, d + 1, 2) * np.where(facing_up(d) > 0.4, 1.0, 0.72))


@tex(MARK + "colored_panel_dark.dds")
def colored_panel_dark(w, h, name):
    t = Tex(w, h, PITCH, ss=2)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 2)
    t.over("#161716", cov(t, d))
    return t.over(STEEL, line(t, d + 1, 2) * (0.30 + 0.35 * smooth(0.5, 1, facing_up(d))))


tex(MARK + "colored_panel_texture.dds")(nothing)        # scratches behind the text


INFRA = {"infra": RED_LAMP, "linked": STEEL, "water": WEST}


@tex(*(MARK + f"state_to_state_infra{k}.dds" for k in ("", "_linked", "_water")))
def infra(w, h, name):
    """Access to the market. A state that is cut off has a red edge, one at the sea a blue one."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 10, 10, w - 10, h - 10, 3)
    t.over("#000000", 0.6 * soft(d, 4))
    t.over("#1D1E1D", cov(t, d))
    color = INFRA[name[:-4].split("_")[-1]]
    if color != STEEL:
        t.over(color, cov(t, d) * 0.22 * np.exp(d / 4))
    return t.over(color, line(t, d + 1.2, 2.4) * (0.55 + 0.35 * smooth(0.5, 1, facing_up(d))))


@tex(MARK + "small_nib.dds")
def small_nib(w, h, name):
    """Hangs under a plate and points at the place on the map."""
    t = Tex(w, h, ss=4)
    d = polygon(t.x, t.y, [(1, -4), (23, -4), (12, 14)])
    t.over("#0C0D0C", cov(t, d))
    return t.over(STEEL, line(t, d + 1.2, 2.4) * 0.75)


# --- fronts and battles ----------------------------------------------------------------------------------
def meeting(t, x, y, k, inner, tail=28):
    """Two arrows of a staff map that run into each other. inner: where their heads end."""
    u, v = np.abs(t.x - x) / k - inner, np.abs(t.y - y) / k
    end = 22 + tail
    return polygon(u, v, [(0, -1), (0, 0), (22, 21), (22, 10), (end, 15), (end - 6, 0), (end - 6, -1)]) * k


def burst(t, x, y, r, points=8, deep=0.44):
    a = np.pi * np.arange(points * 2) / points
    far = np.where(np.arange(points * 2) % 2 == 0, r, r * deep)
    return polygon(t.x, t.y, list(zip(x + far * np.sin(a), y - far * np.cos(a))))


@tex(MARK + "front_indicator_behind.dds")
def front_indicator_behind(w, h, name):
    """The lamp in the middle covers a circle of 70 pixels."""
    t = Tex(w, h, ss=2)
    return signs.carve(t, [(SIGN, meeting(t, w / 2, h / 2 + 3, 1.36, 56))])


ADVANTAGE = (RED_LAMP, AMBER, "#C9D3D6", "#A6D9B4", GREEN)


@tex(MARK + "front_indicator.dds")
def front_indicator(w, h, name):
    """Five frames, from beaten to winning. The game puts a round bar and a number inside: the lamp is the
    ring round them. It hangs over the front like a pin."""
    out = []
    for color in ADVANTAGE:
        t = Tex(h, h, ss=2)
        c = h / 2
        d = circle(t.x, t.y, c, c, 71)
        pin = np.minimum(d, polygon(t.x, t.y, [(c - 17, c + 66), (c + 17, c + 66), (c, c + 88)]))
        t.over("#000000", 0.65 * soft(pin, 6))
        t.over(color, 0.25 * soft(pin, 11))
        t.over("#0B0C0B", cov(t, pin))
        t.over(color, cov(t, d) * 0.20 * np.exp(-np.square((d + 6) / 20)))
        t.over(color, line(t, pin + 4.5, 7) * 0.92)
        t.over(CORE, line(t, d + 4.5, 2.6) * 0.55 * smooth(0.3, 1, facing_up(d)))
        out.append(t)
    return strip(out)


def round_seat(t, r=61):
    """Black disc with a steel collar, the ground of every round marker."""
    x, y = t.w / 2, t.h / 2
    d = circle(t.x, t.y, x, y, r)
    t.over("#000000", 0.6 * soft(d, 5))
    t.over("#101110", cov(t, d))
    return ring(t, d + 2, 4, 0.80, 0.26)


@tex(MARK + "battle_icon.dds", MARK + "naval_battle_icon.dds", size=(140, 140))
def battle_icon(w, h, name):
    """Two attacks meet, on land; a ship under fire, at sea."""
    t = round_seat(Tex(w, h, ss=3))
    x, y, r = (92, 47, 22) if "naval" in name else (70, 70, 17)
    if "naval" in name:
        d = signs.warship(signs.Pen(t.x, t.y).at(70, 80, 0.90)) * 0.90
    else:
        d = meeting(t, 70, 70, 0.92, 22, 17)
    star = burst(t, x, y, r)
    signs.carve(t, [(SIGN, np.maximum(d, 5 - star))])
    t.over(RED_LAMP, 0.25 * soft(star, 7))
    t.over(RED_LAMP, cov(t, star))
    return t.over(CORE, cov(t, star) * np.exp(-np.square(np.hypot(t.x - x, t.y - y) / 9)))


# --- landings -------------------------------------------------------------------------------------------------
@tex(MARK + "land_invasion_marker.dds", MARK + "naval_invasion_marker.dds")
def invasion_marker(w, h, name):
    """Ring round the sign of a landing, inside free to a radius of 43. By sea: the marks of a compass.
    By land: four corners closing in."""
    t = Tex(w, h, ss=3)
    c, y = w / 2, h / 2 + 1
    d = circle(t.x, t.y, c, y, 49)
    nib = polygon(t.x, t.y, [(c - 11, y + 47), (c + 11, y + 47), (c, y + 62)])
    marks = np.full(t.x.shape, 1e9, np.float32)
    for a in np.radians(np.arange(8) * 45 if "naval" in name else (45, 135, 225, 315)):
        if "naval" in name and abs(a - np.pi) < 0.1:
            continue                        # there the nib hangs
        dx, dy = np.sin(a), -np.cos(a)
        if "naval" in name:
            marks = np.minimum(marks, segment(t.x, t.y, c + dx * 52, y + dy * 52, c + dx * 61, y + dy * 61) - 2.6)
        else:
            p, q = c + dx * 54, y + dy * 54
            side = np.array([-dy, dx]) * 10
            marks = np.minimum(marks, polygon(t.x, t.y, [(p, q), (p + dx * 13 + side[0], q + dy * 13 + side[1]),
                                                         (p + dx * 13 - side[0], q + dy * 13 - side[1])]))
    outside = np.minimum(np.minimum(np.abs(d + 3) - 3, nib), marks)
    t.over("#000000", 0.65 * soft(outside, 4))
    t.over("#0C0D0C", cov(t, np.minimum(np.abs(d + 3) - 3.6, nib)))
    t.over(SIGN, cov(t, marks))
    t.over(STEEL, cov(t, nib + 1.5) * 0.7)
    return ring(t, d + 2.6, 3.4, 0.92, 0.42)


@tex(MARK + "revolutionary_movement_frame.dds")
def revolutionary_movement_frame(w, h, name):
    """Lies over the red bar that shows how near the uprising is."""
    t = Tex(w, h, ss=3)
    cx, cy = 51, 51
    d = circle(t.x, t.y, cx, cy, 47)
    nib = polygon(t.x, t.y, [(cx - 13, cy + 44), (cx + 13, cy + 44), (cx, cy + 53)])
    t.over("#000000", 0.6 * soft(np.minimum(np.abs(d + 2) - 2, nib), 3))
    t.over("#0C0D0C", cov(t, np.minimum(np.abs(d + 2.5) - 3.5, nib)))
    t.over(STEEL, cov(t, nib + 1.2) * 0.75)
    return ring(t, d + 1.4, 2.8, 0.92, 0.42)


# --- places ----------------------------------------------------------------------------------------------------
@tex(MARK + "strategic_region_map_marker.dds")
def strategic_region_map_marker(w, h, name):
    """A sheet of the staff map, standing on its corner. The game puts the sign of our interest on it."""
    t = Tex(w, h, ss=3)
    cx, cy = 66, 63
    d = (np.abs(t.x - cx) + np.abs(t.y - cy) - 56) * np.sqrt(0.5)
    t.over("#000000", 0.6 * soft(d, 5))
    t.over("#121312", cov(t, d))
    t.over(LAMP, cov(t, d) * 0.07 * smooth(cy + 20, cy - 56, t.y))
    t.over(STEEL, line(t, d + 1.6, 3.2) * (0.34 + 0.46 * (t.y < cy)))
    near = np.minimum(np.abs(t.x - cx), np.abs(t.y - cy))
    t.over(CORE, line(t, d + 1.6, 3.2) * cov(t, near - 9) * 0.92)   # target corners: leads to the map
    return t


@tex(MARK + "powerbloc_small_marker.dds")
def powerbloc_small_marker(w, h, name):
    t = Tex(w, h, ss=3)
    d = polygon(t.x, t.y, [(36, 14), (104, 14), (114, 24), (114, 96), (70, 124), (26, 96), (26, 24)])
    t.over("#000000", 0.6 * soft(d, 5))
    t.over("#121312", cov(t, d))
    t.over(STEEL, line(t, d + 2, 4) * (0.34 + 0.44 * smooth(0.4, 1, facing_up(d))))
    return t.over(LAMP, cov(t, d + 4) * 0.08 * smooth(80, 14, t.y))


@tex(MARK + "market_frame_top.dds")
def market_frame_top(w, h, name):
    """Our own market: its flag stands on a black foot between two lamps."""
    t = Tex(w, h, ss=3)
    c = w / 2
    d = polygon(t.x, t.y, [(c - 66, 10), (c + 66, 10), (c + 101, 80), (c - 101, 80)])
    t.over("#000000", 0.6 * soft(d, 3))
    t.over("#141514", cov(t, d))
    t.over(STEEL, line(t, d + 1.5, 3) * (0.40 + 0.35 * smooth(0.5, 1, facing_up(d))))
    bulbs = [(c + s * 76, 47, 5.5) for s in (-1, 1)]
    halo(t, bulbs, 5.5)
    return lamps(t, bulbs, 5.5)


@tex(MARK + "market_frame_bottom.dds")
def market_frame_bottom(w, h, name):
    """The market under the mouse: light at both lower corners of its plate."""
    t = Tex(w, h, ss=2)
    x = np.minimum(t.x, w - t.x)
    d = np.minimum(box(x, t.y, 6, 58, 70, 61), box(x, t.y, 6, 26, 9, 61))
    t.over(LAMP, 0.25 * soft(d, 6))
    return t.over(CORE, cov(t, d) * 0.95 * smooth(74, 40, x) * smooth(20, 40, t.y))


# --- the sea ----------------------------------------------------------------------------------------------------
@tex(MARK + "sea_node.dds", MARK + "sea_node_have_supply.dds")
def sea_node(w, h, name):
    """Up, under the mouse, off. A buoy: its lamp burns where our supplies pass."""
    supply, out = "supply" in name, []
    for state in range(3):
        t = Tex(h, h, ss=4)
        d = circle(t.x, t.y, 30, 30, 21)
        over, off = state == 1, state == 2
        t.over("#000000", 0.6 * soft(d, 4))
        if over:
            t.over(LAMP, 0.25 * soft(d, 6))
        t.over("#0D0E0D", cov(t, d))
        t.over(CORE if over else SIGN, line(t, d + 2.4, 4.8) * (0.35 if off else 0.95 if over else 0.80))
        core = circle(t.x, t.y, 30, 30, 10 if supply else 5)
        if supply:
            t.over(CORE, 0.35 * soft(core, 4) * (0.3 if off else 1) * cov(t, d + 5))
        t.over(CORE if supply else SIGN, cov(t, core) * ((0.40 if off else 1.0) if supply else (0.30 if off else 0.80)))
        out.append(t)
    return strip(out)


@tex(MARK + "convoy_raiding_highlight.dds")
def convoy_raiding_highlight(w, h, name):
    """A shipping lane under attack: the red cross hairs of a periscope round the node."""
    t = Tex(w, h, ss=2)
    c = w / 2
    r, near = np.hypot(t.x - c, t.y - c), np.minimum(np.abs(t.x - c), np.abs(t.y - c))
    t.over(RED_LAMP, 0.26 * np.exp(-np.square((r - 42) / 11)))
    t.over(RED_LAMP, line(t, r - 42, 5) * cov(t, 7 - near) * 0.95)
    arms = np.maximum(near - 1.8, np.abs(r - 50) - 9)
    return t.over(RED_LAMP, cov(t, arms) * 0.95)


@tex("icons/coastal_building_icons/coastal_building_icon.dds")
def coastal_building_icon(w, h, name):
    """Port, crane and quay over the water."""
    t = Tex(w, h, ss=3)
    p = signs.Pen(t.x * 100 / w, t.y * 100 / h)
    hut = signs.less(p.poly((50, 8), (86, 28), (86, 54), (14, 54), (14, 28), r=1), p.rect(40, 34, 60, 48))
    quay = signs.join(p.rect(6, 58, 94, 66, 1), p.rect(18, 64, 26, 76), p.rect(46, 64, 54, 76), p.rect(74, 64, 82, 76))
    sea = p.line(*[(x, 87 - 4 * np.cos((x - 6) / 88 * 6 * np.pi)) for x in np.linspace(6, 94, 40)], w=7)
    return signs.carve(t, [(SIGN, signs.join(hut, quay, sea) * w / 100)])
