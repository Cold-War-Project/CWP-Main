"""Instruments: dials, levels, lines of light, rank badges, chart faces, menus and grounds.

An instrument of the room is a black face with thin steel lines; what it reports is a lamp. White is a
state that has been reached, amber one that is under way, red one that ends in war. Levels are steps
that rise, lit from below. Rank is a black plate with one to four stars, and the top rank has a lamp
along its edge.
"""
import numpy as np
from scipy import ndimage

import dds
import signs
from base import (AMBER, BAIZE, CONCRETE, CORE, GREEN, LAMP, PITCH, RED_LAMP, SIGN, STEEL, WEST, cones, cov, dither,
                  evenly, facing_up, halo, lamps, line, nothing, ring, seat, table)
from build import tex
from frames import Title, fastener
from paint import (Tex, box, circle, clip, cut_box, ellipse, fbm, grey, noise, polygon, polyline, rgb, round_box, segment,
                   smooth, strip)

PLAY = "diplomatic_plays/escalation_"
FLAG = "flag/"


def soft(d, radius):
    """Shadow or halo outside a shape."""
    return np.exp(-np.square(np.maximum(d, 0) / radius))


def star(t, x, y, r):
    a = np.pi * np.arange(10) / 5
    far = np.where(np.arange(10) % 2 == 0, r, r * 0.42)
    return polygon(t.x, t.y, list(zip(x + far * np.sin(a), y - far * np.cos(a))))


# --- the dial of a diplomatic play ------------------------------------------------------------------------------------
# Clockwise from the top: the opening moves, the manoeuvres, the countdown to war.
PHASES = ((0, 72, LAMP), (72, 288, AMBER), (288, 360, RED_LAMP))
STEP, ORBIT, INNER, OUTER = 9, 223, 200, 246          # degrees from lamp to lamp; radii at a width of 492


def angle(t, cx, cy):
    """Degrees, clockwise from the top."""
    return np.degrees(np.arctan2(t.x - cx, cy - t.y)) % 360


@tex(PLAY + "progress.dds")
def escalation_progress(w, h, name):
    """Lamps off and on. The game shows the second frame as far as the play has gone."""
    out = []
    for on in (False, True):
        t = Tex(h, h, ss=2)
        c = h / 2
        d = circle(t.x, t.y, c, c, OUTER)
        t.over("#0B0C0B", cov(t, d))
        for a in np.arange(STEP / 2, 360, STEP):
            color = next(col for lo, hi, col in PHASES if lo <= a < hi)
            x, y = c + ORBIT * np.sin(np.radians(a)), c - ORBIT * np.cos(np.radians(a))
            b = circle(t.x, t.y, x, y, 13)
            if on:
                t.over(color, 0.30 * soft(b, 7) * cov(t, d))
                t.over(color, cov(t, b))
                t.over(CORE, cov(t, b) * 0.75 * np.exp(-np.square(np.hypot(t.x - x, t.y - y) / 7)))
            else:
                t.over(color, cov(t, b) * 0.13)
                t.over("#33332F", line(t, b + 1.2, 2.4))
        out.append(t)
    return strip(out)


tex(PLAY + "progress_paused.dds")(lambda w, h, name: Tex(w, h).over("#000000", smooth(1, -1, np.hypot(
    np.arange(w) + 0.5 - w / 2, np.arange(h)[:, None] + 0.5 - h / 2) - OUTER)))


@tex(PLAY + "progress_frame.dds", PLAY + "progress_frame_small.dds")
def escalation_progress_frame(w, h, name):
    """Steel lines on both sides of the lamps, and a bar where one phase ends."""
    small = "small" in name
    t = Tex(w, h, ss=3 if small else 2)
    c, k = w / 2, 1 / 3.55 if small else 1.0
    inner, outer, thick = INNER * k, (OUTER + 2) * k, 2.6 if small else 5.0
    r = np.hypot(t.x - c, t.y - c)
    t.over("#000000", 0.6 * soft(r - outer, 5 * k + 1))
    t.cut(cov(t, inner - r))
    up = 0.32 + 0.50 * smooth(0.2, 1, (c - t.y) / outer)
    t.over(STEEL, line(t, r - outer, thick) * up)
    t.over(STEEL, line(t, r - inner, thick) * up * 0.85)
    for lo, _, _ in PHASES:
        s, u = np.sin(np.radians(lo)), -np.cos(np.radians(lo))
        d = segment(t.x, t.y, c + s * inner, c + u * inner, c + s * outer, c + u * outer)
        t.over("#000000", cov(t, d - thick * 1.1))
        t.over(SIGN, cov(t, d - thick * 0.5))
    return t


@tex(*(PLAY + f"glow_{k}.dds" for k in ("opening_moves", "countdown_to_war", "diplomatic_maneuvers")))
def escalation_glow(w, h, name):
    """Outline of the phase that is running."""
    i = 0 if "opening" in name else 2 if "countdown" in name else 1
    cx, cy = ((39, 281), (300, 102), (281, 281))[i]
    lo, hi, color = PHASES[i]
    t = Tex(w, h, ss=2)
    r, a = np.hypot(t.x - cx, t.y - cy), angle(t, cx, cy)
    middle = (lo + hi) / 2
    off = np.abs((a - middle + 180) % 360 - 180) - (hi - lo) / 2
    sides = np.where(np.abs(off) < 90, np.sin(np.radians(np.clip(off, -90, 90))) * r, np.sign(off) * r)
    d = np.maximum(np.maximum(r - 248, INNER - r), sides)
    t.over(color, 0.30 * np.exp(-np.square(d / 12)))
    return t.over(CORE, line(t, d, 4.5) * 0.92)


@tex(PLAY + "phase_shift_1.dds", PLAY + "phase_shift_2.dds")
def escalation_phase_shift(w, h, name):
    """Flash on the bar between two phases."""
    cx, cy = (69, 88) if "1" in name else (71, 41)
    t = Tex(w, h, ss=2)
    r = np.hypot(t.x - cx, t.y - cy)
    edge = smooth(0, 14, np.minimum(np.minimum(t.x, w - t.x), np.minimum(t.y, h - t.y)))
    t.over(LAMP, 0.55 * np.exp(-np.square(r / 34)) * edge)
    return t.over(CORE, np.exp(-np.square(r / 13)))


# --- rank -------------------------------------------------------------------------------------------------------------
EDGES = (0.30, 0.46, 0.68, 0.98)          # how bright the edge of a plate is, by rank


def stars(t, n, cx, y, r, gap):
    """n stars in a row."""
    d = np.full(t.x.shape, 1e9, np.float32)
    for i in range(n):
        d = np.minimum(d, star(t, cx + (i - (n - 1) / 2) * gap, y, r))
    return d


def rank_plate(t, d, n, mark):
    """Black plate, its edge lit by rank, its stars at the foot."""
    t.over("#000000", 0.7 * soft(d, 8))
    if n == 4:
        t.over(LAMP, 0.28 * soft(d, 11))
    t.over("#131413", cov(t, d))
    t.over(LAMP, cov(t, d) * 0.06 * smooth(150, 30, t.y))
    up = smooth(0.4, 1.0, facing_up(d))
    t.over(CORE if n == 4 else STEEL, line(t, d + 3.4, 6.8) * EDGES[n - 1] * (1 if n == 4 else 0.62 + 0.38 * up))
    return t.over(CORE if n == 4 else SIGN, cov(t, mark))


@tex(*(FLAG + f"power_rank_0{n}.dds" for n in range(1, 5)))
def power_rank(w, h, name):
    """Beside the flag. The place in the world stands in the middle, on major_progress."""
    n = int(name[-5])
    t = Tex(w, h, ss=2)
    return rank_plate(t, cut_box(t.x, t.y, 44, 32, 196, 214, 18, "br bl"), n, stars(t, n, 120, 189, 15, 31))


@tex(*(FLAG + f"powerbloc_rank_0{n}.dds" for n in range(1, 5)))
def powerbloc_rank(w, h, name):
    n = int(name[-5])
    t = Tex(w, h, ss=2)
    d = polygon(t.x, t.y, [(48, 44), (192, 44), (192, 168), (120, 216), (48, 168)])
    return rank_plate(t, d, n, stars(t, n, 120, 72, 15, 32))


@tex(FLAG + "major_progress.dds", FLAG + "minor_progress.dds")
def rank_progress(w, h, name):
    """Fills from below, behind the number: a level gauge at either side of it."""
    t = Tex(w, h, ss=2).over(LAMP, 0.10)
    x = np.minimum(t.x, w - t.x)
    return t.over(LAMP, cov(t, np.abs(x - 5) - 5) * 0.85)


# rank frames round the small flags: cell and free middle of every size
FRAMES = {"tiny": (66, 48, 6), "small": (124, 92, 14), "normal": (160, 116, 14), "large": (228, 164, 18)}


@tex(*(FLAG + f"flag_power_{k}.dds" for k in FRAMES))
def flag_power(w, h, name):
    cw, ch, m = FRAMES[name.split("_")[-1][:-4]]
    out = []
    for n in range(4):
        t = Tex(cw, ch, ss=4 if cw < 100 else 2)
        d = box(t.x, t.y, m, m, cw - m, ch - m)
        thick = 2.0 + (n == 3) + (cw > 100)
        t.over("#000000", 0.75 * soft(d - thick, m * 0.30))
        if n == 3:
            t.over(LAMP, 0.32 * soft(d - thick, m * 0.36))
        t.over("#000000", cov(t, d - thick - 1))
        t.over(CORE if n == 3 else STEEL, cov(t, d - thick) * EDGES[n])
        out.append(t.cut(1 - cov(t, d)))
    return strip(out)


@tex(FLAG + "flag_overlay.dds")
def flag_overlay(w, h, name):
    """Multiplied over every flag: it hangs flat, lit from above."""
    y = (np.arange(h)[:, None] + 0.5) / h * np.ones((1, w))
    x = np.abs((np.arange(w) + 0.5) / w * 2 - 1)
    return grey(0.99 - 0.17 * y ** 1.3 - 0.05 * x ** 4)


@tex(FLAG + "flag_overlay_text.dds")
def flag_overlay_text(w, h, name):
    y = (np.arange(h)[:, None] + 0.5) / h * np.ones((1, w))
    return grey(np.zeros((h, w)), 0.02 + 0.16 * y ** 1.3)


# --- levels -----------------------------------------------------------------------------------------------------------
LEVELS = {"very_low": 1, "low": 2, "medium": 3, "high": 4, "very_high": 5}


@tex(*(f"budget/budget_set_{k}.dds" for k in LEVELS))
def budget_set(w, h, name):
    """Five steps that rise; as many are lit as the level is high."""
    n = LEVELS[name.split("budget_set_")[1][:-4]]
    t = Tex(w, h, ss=4)
    for i in range(5):
        x = 4.5 + i * 12.6
        d = box(t.x, t.y, x, 50 - i * 10.2, x + 10.2, 63)
        t.over("#000000", 0.55 * soft(d, 2.5))
        if i < n:
            t.over(LAMP, cov(t, d))
            t.over(CORE, cov(t, d) * smooth(14, 0, t.y - (50 - i * 10.2)))
        else:
            t.over("#3C3C38", cov(t, d))
    return t


@tex("budget/set_level_bar_arrow.dds")
def set_level_bar_arrow(w, h, name):
    """Hangs over the level that is set."""
    t = Tex(w, h, ss=4)
    d = polygon(t.x, t.y, [(5, 4), (w - 5, 4), (w / 2, h - 4)])
    t.over("#000000", 0.6 * soft(d, 3))
    return t.over(CORE, cov(t, d))


# --- lines between technologies ---------------------------------------------------------------------------------------
def conduit(w, h, color, core, width, glow):
    """Runs along x. The game lays the border, 8 pixels wide on the screen, below the line, 4 pixels wide."""
    y = np.abs(np.arange(h * 4) / 4 + 0.125 - h / 2)
    t = Tex(w, h)
    y = y.reshape(h, 4)
    if glow:
        return t.over(color, (0.60 * np.exp(-np.square(np.maximum(y - 6, 0) / 4.6))).mean(1)[:, None])
    lit = clip((width / 2 - y) * 4 + 0.5).mean(1)[:, None]
    t.over(color, lit)
    return t.over(core, clip((width / 4 - y) * 2 + 0.5).mean(1)[:, None] * 0.9)


LINES = {"research_locked": ("#605F58", "#605F58"), "researching": (AMBER, CORE), "research_done": (LAMP, CORE)}


@tex(*(f"tech_tree/tech_line_{b}{k}.dds" for b in ("", "border_") for k in LINES))
def tech_line(w, h, name):
    border = "border" in name
    color, core = LINES[name.split("border_" if border else "tech_line_")[1][:-4]]
    if border and "locked" in name:
        y = np.abs(np.arange(h) + 0.5 - h / 2)
        return Tex(w, h).over("#000000", (0.9 * np.exp(-np.square(np.maximum(y - 7, 0) / 4.5)))[:, None])
    return conduit(w, h, color, core, 25, border)


@tex("tech_tree/unlock_group_icon.dds")
def unlock_group_icon(w, h, name):
    """This technology opens something."""
    return signs.picture(w, h, 84, "seat: plus!green*62")


# --- the best of its kind ---------------------------------------------------------------------------------------------
PRIZE = "icons/goods_icons/prestige_goods/trade_good_icon_prestige_"


@tex(PRIZE + "frame.dds", size=(256, 256))
def prestige_frame(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 113)
    t.over("#000000", 0.6 * soft(np.abs(d + 5) - 5, 5))
    t.over(LAMP, 0.25 * np.exp(-np.square((d + 5) / 11)))
    t.over("#0A0B0A", cov(t, np.abs(d + 5) - 7))
    return ring(t, d + 5, 8, 1.0, 0.72, CORE)


@tex(PRIZE + "ribbon.dds", size=(256, 256))
def prestige_ribbon(w, h, name):
    """One star on the ring, at its foot."""
    t = Tex(w, h, ss=2)
    d = star(t, 128, 222, 33)
    t.over("#0A0B0A", cov(t, d - 7))
    t.over(LAMP, 0.25 * soft(d - 7, 5))
    t.over("#0A0B0A", cov(t, d - 6))
    return t.over(CORE, cov(t, d))


# --- the flag pole of the country panel -------------------------------------------------------------------------------
@tex(FLAG + "fancy_flag_country_view.dds")
def flag_pole(w, h, name):
    """A steel pole, and the shadow of the flag on the wall behind it."""
    t = Tex(w, h, ss=2)
    x, y = t.x, t.y
    shadow = smooth(20, 190, x) * smooth(w - 20, 330, x) * smooth(40, 190, y) * smooth(1000, 560, y)
    t.over("#000000", 0.42 * shadow)
    away = smooth(1060, 640, y)
    pole = box(x, y, 14, 40, 27, h + 20)
    ball = circle(x, y, 20.5, 26, 10.5)
    collar = round_box(x, y, 10, 36, 31, 43, 2)
    t.over("#000000", 0.55 * soft(np.minimum(np.minimum(pole, ball), collar), 6) * away)
    t.over("#2A2B2A", cov(t, pole) * away)
    t.over("#D2D0C8", cov(t, pole) * away * np.exp(-np.square((x - 18) / 2.3)) * 0.80)
    t.over("#000000", cov(t, pole) * away * smooth(22, 27, x) * 0.6)
    for d in (ball, collar):
        t.over("#3A3B39", cov(t, d))
        t.over("#000000", cov(t, d) * smooth(-0.2, 1, (y - 30) / 10) * 0.55)
    t.over(CORE, np.exp(-np.square(np.hypot(x - 17.5, y - 21) / 3.6)) * cov(t, ball) * 0.9)
    return t.over(STEEL, line(t, collar + 1, 2) * facing_up(collar) * 0.75)


# --- powerful groups --------------------------------------------------------------------------------------------------
@tex("icons/ig_icons/influential_ig_frame.dds", "icons/ig_icons/influential_ig_frame_80.dds")
def influential(w, h, name):
    """A powerful group stands under a lamp: a bar of light over its sign, with short ends."""
    k = 1.0 if w > 100 else 0.30
    t = Tex(w, h, ss=2)
    x = np.minimum(t.x, w - t.x)
    d = np.minimum(box(x, t.y, 9 * k, 6 * k, w, 17 * k), box(x, t.y, 9 * k, 6 * k, 19 * k, 46 * k))
    t.over("#000000", 0.75 * soft(d, 6 * k))
    t.over(LAMP, 0.25 * soft(d, 11 * k))
    t.over("#000000", cov(t, d - 3 * k))
    return t.over(CORE, cov(t, d))


# --- grounds behind round signs ---------------------------------------------------------------------------------------
def pool(t, d, x, y, r, light=0.16):
    """Black disc with a pool of lamp light in it."""
    t.over("#101110", cov(t, d))
    return t.over(LAMP, cov(t, d) * light * np.exp(-np.square(np.hypot(t.x - x, t.y - y) / r)))


@tex("market_view/trade_good_icon_bg.dds")
def trade_good_icon_bg(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 76)
    t.over("#000000", 0.6 * soft(d, 6))
    pool(t, d, w / 2, h * 0.40, 60, 0.20)
    return ring(t, d + 2.5, 5, 0.70, 0.28)


@tex("icons/institution_icons/institution_icon_bg.dds")
def institution_icon_bg(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 103)
    t.over("#000000", 0.6 * soft(d, 7))
    pool(t, d, w / 2, h * 0.36, 80, 0.14)
    return ring(t, d + 3.5, 7, 0.72, 0.26)


@tex("market_view/trade_good_list_bg.dds")
def trade_good_list_bg(w, h, name):
    """The game tints it with the colour of the kind of goods: light that falls in from the left."""
    t = Tex(w, h)
    x = t.x / w
    t.over("#FFFFFF", 0.34 * (1 - x) ** 1.8 * (0.8 + 0.4 * (1 - t.y / h)))
    return t.over("#FFFFFF", cov(t, t.x - 6) * 0.9)


# --- institutions -----------------------------------------------------------------------------------------------------
VIEW = "politics_view/"
tex(VIEW + "institution_level_icon.dds")(lambda w, h, name: signs.picture(w, h, 92, "capitol"))
tex(VIEW + "institution_max_cap.dds")(lambda w, h, name: signs.picture(w, h, 90, "padlock"))


@tex(VIEW + "institution_current_level.dds")
def institution_current_level(w, h, name):
    """Behind the number of the level that is reached."""
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 64)
    t.over("#000000", 0.6 * soft(d, 6))
    t.over(LAMP, 0.28 * soft(d, 11))
    pool(t, d, w / 2, h * 0.40, 46, 0.18)
    return t.over(CORE, line(t, d + 3, 6) * 0.95)


@tex(VIEW + "investment_button_1.dds", VIEW + "investment_button_2.dds")
def investment_button(w, h, name):
    """Up, under the mouse, down. A small key of baize; the level that is set has a lit ring."""
    lit, out = "_2" in name, []
    for face in ("#17382A", "#2B6147", "#0F281D"):
        t = Tex(w // 3, h, ss=4)
        d = (np.hypot((t.x - 18.5) / 16.5, (t.y - 20.5) / 18.5) - 1) * 17
        t.over("#000000", 0.6 * soft(d, 2))
        t.over(face, cov(t, d))
        if lit:
            t.over(CORE, line(t, d + 1.6, 3.2))
        else:
            ring(t, d + 1, 2, 0.62, 0.12)
        out.append(t)
    return strip(out)


@tex(VIEW + "summary_arrow_right.dds", VIEW + "summary_arrow_down.dds")
def summary_arrow(w, h, name):
    down = "down" in name
    t = Tex(w, h, ss=3)
    x, y, n, m = (t.y, t.x, h, w) if down else (t.x, t.y, w, h)
    d = np.minimum(segment(x, y, 6, 8, n - 8, m / 2), segment(x, y, n - 8, m / 2, 6, m - 8)) - 2.2
    t.over("#000000", 0.6 * soft(d, 4))
    return t.over(STEEL, cov(t, d) * 0.62)


# --- people and goods -------------------------------------------------------------------------------------------------
def barrel(p):
    body = p.poly((26, 10), (74, 10), (80, 30), (82, 50), (80, 70), (74, 90), (26, 90), (20, 70), (18, 50), (20, 30),
                  r=2)
    return signs.less(body, p.rect(0, 24, 100, 28), p.rect(0, 47.5, 100, 51.5), p.rect(0, 71, 100, 75))


def gem(p):
    d = p.poly((26, 18), (74, 18), (94, 42), (50, 90), (6, 42), r=1)
    cuts = [p.line((8, 42), (92, 42), w=4), p.line((50, 88), (32, 42), w=3.6), p.line((50, 88), (68, 42), w=3.6),
            p.line((32, 42), (42, 18), w=3.6), p.line((68, 42), (58, 18), w=3.6)]
    return signs.less(d, *cuts)


GOODS = {"staple": barrel, "luxury": gem, "industrial": "gear", "military": "rifles"}


@tex(*(f"market_view/filter_{k}_goods{s}.dds" for k in GOODS for s in ("", "_selected")))
def goods_filter(w, h, name):
    """Kinds of goods; the kinds that are shown are lit."""
    kind, on = GOODS[name.split("_")[2]], "selected" in name
    if isinstance(kind, str):
        t = signs.picture(w, h, 80, kind)
    else:
        t = Tex(w, h, ss=3)
        signs.carve(t, [(SIGN, kind(signs.Pen(t.x * 100 / w, t.y * 100 / h).at(50, 50, 0.84)) * 0.84 * w / 100)])
    if on:
        t.light(CORE, 0.12)
        return t.under(LAMP, 0.30 * np.exp(-np.square(np.hypot(t.x - w / 2, t.y - h / 2) / (w * 0.36))))
    return t.shade(0.58)


# --- the bloc ---------------------------------------------------------------------------------------------------------
@tex("power_blocs/powerbloc_progressbar_frame.dds")
def powerbloc_gauge(w, h, name):
    """Face of the gauge for the next mandate. The game draws the lit part between the two rings."""
    t = Tex(w, h, ss=1)
    c = w / 2
    r, d = np.hypot(t.x - c, t.y - c), circle(t.x, t.y, c, c, 408)
    t.over("#000000", 0.65 * soft(d, 20))
    t.over("#0D0E0D", cov(t, d))
    t.over("#1F201F", cov(t, np.abs(r - 274) - 62))
    for a in np.radians(np.arange(0, 360, 15)):
        s, u = np.sin(a), -np.cos(a)
        t.over(SIGN, line(t, segment(t.x, t.y, c + s * 356, c + u * 356, c + s * 382, c + u * 382), 9) * 0.55)
    ring(t, d + 6, 12, 0.80, 0.30)
    t.over(LAMP, cov(t, r - 205) * 0.08 * np.exp(-np.square(np.hypot(t.x - c, t.y - c + 60) / 170)))
    return ring(t, r - 208, 10, 0.62, 0.26)


@tex("power_blocs/bloc_no_member.dds")
def empty_chair(w, h, name):
    """Nobody has taken this seat: an empty chair at the table, hardly lit."""
    t = Tex(w, h, ss=2)
    x, y, c = np.abs(t.x - 412) + 412, t.y, 412
    back = polygon(x, y, [(c - 1, 318), (c + 96, 326), (c + 112, 346), (c + 100, 566), (c - 1, 574)]) - 6
    seat_ = round_box(x, y, c - 1, 588, c + 126, 636, 16)
    arm = np.minimum(round_box(x, y, c + 112, 470, c + 160, 490, 8), box(x, y, c + 140, 486, c + 153, 612))
    foot = box(x, y, c - 1, 630, c + 17, 760)
    gone = smooth(752, 690, y)
    for d, edge in ((foot, 0.2), (arm, 0.75), (back, 0.60), (seat_, 0.42)):
        t.over("#000000", 0.5 * soft(d, 9) * gone)
        t.over("#151615", cov(t, d) * gone)
        t.over(LAMP, cov(t, d) * 0.10 * smooth(-90, 0, d) * smooth(560, 330, y) * gone)
        t.over(STEEL, line(t, d + 2, 4) * edge * smooth(0.5, 1.0, facing_up(d)) * gone)
    seam = np.minimum(np.abs(y - 446), 1e3)
    return t.over("#000000", cov(t, np.maximum(seam - 1.5, back + 16)) * 0.6)


# --- faces of charts --------------------------------------------------------------------------------------------------
@tex("graph/graph_frame.dds")
def graph_frame(w, h, name):
    """Black instrument face with a fine grid that tiles; 2 pixels of edge."""
    t = Tex(w, h)
    x, y = (t.x - 2) % 32, (t.y - 2) % 32
    t.over("#0A0B0A", 0.80)
    grid = np.maximum(np.minimum(x, 32 - x) < 1.1, np.minimum(y, 32 - y) < 1.1)
    t.over(STEEL, grid * 0.15)
    d = box(t.x, t.y, 0, 0, w, h)
    return t.over(STEEL, (d > -2) * np.where(t.y > h - 2, 0.42, 0.22))


@tex("treemapchart/treemapchart_frame.dds")
def treemap_frame(w, h, name):
    """Reaches over the chart by 12 % at the sides and 5 % at the top and the foot."""
    t = Tex(w, h, ss=2)
    d = box(t.x, t.y, w * 0.12 / 1.24, h * 0.05 / 1.10, w - w * 0.12 / 1.24, h - h * 0.05 / 1.10)
    t.over("#000000", 0.7 * soft(d - 5, 8))
    t.over(STEEL, cov(t, d - 5) * (0.34 + 0.40 * smooth(0.5, 1, facing_up(d))))
    t.over("#000000", cov(t, d - 1.5))
    return t.cut(cov(t, -d))


@tex("piechart/piechart_frame.dds")
def pie_frame(w, h, name):
    """Reaches over the chart by 15 % at the sides and 5 % at the top and the foot."""
    t = Tex(w, h, ss=2)
    r = np.hypot((t.x - w / 2) / (w / 1.30), (t.y - h / 2) / (h / 1.10)) * 400
    t.over("#000000", 0.7 * soft(r - 207, 9))
    t.cut(cov(t, 199 - r))
    ring(t, r - 204, 6, 0.78, 0.30)
    return t.over("#000000", line(t, r - 200, 2.5))


@tex("piechart/piechart.dds", "treemapchart/treemapchart.dds")
def chart_ground(w, h, name):
    """Tinted by the game: glass, a little lighter at the top."""
    y = (np.arange(h)[:, None] + 0.5) / h * np.ones((1, w))
    return grey(0.80 - 0.17 * y)


# --- walls behind characters ------------------------------------------------------------------------------------------
# A photograph with the lens open: the person is sharp, the room behind is not. The game crops the picture
# to its middle, so everything that matters lies between y = 260 and 950. 1080 x 1200.
ROLE = "character_panel/backgrounds/"


def blurred(t, radius):
    """The picture out of focus. Colour and alpha are premultiplied, so this is a plain blur."""
    t.c = ndimage.gaussian_filter(t.c, (radius, radius, 0), mode="nearest")
    t.a = ndimage.gaussian_filter(t.a, radius, mode="nearest")
    return t


def bokeh(t, x, y, r, color=CORE, power=0.8):
    """A lamp out of focus: an even disc with a thin bright rim."""
    d = circle(t.x, t.y, x, y, r)
    m = cov(t, d / 3)
    t.over(LAMP if color == CORE else color, 0.22 * power * soft(d, r * 1.3))
    return t.over(color, m * power * (0.72 + 0.28 * np.exp(-np.square((d + r * 0.14) / (r * 0.16)))))


def ring_above(t, cx, cy, rx, ry, n=30, r=13):
    """The ring of lamps under the ceiling, seen from the table: the far lamps small and high."""
    for a in np.arange(n) / n * 2 * np.pi + 0.08:
        near = (1 - np.cos(a)) / 2
        bokeh(t, cx + rx * np.sin(a) * (0.86 + 0.14 * near), cy - ry * np.cos(a), r * (0.62 + 0.62 * near), CORE,
              0.62 + 0.30 * near)


def room(w, h, x=540, y=600, light=0.20, lean=True):
    """Dark concrete, walls that lean in from both sides, a pool of light from above."""
    t = Tex(w, h, "#101111")
    grain = fbm(w, h, 260, 5) - 0.5
    t.over(CONCRETE, clip(smooth(0, 700, t.y) * 0.9 + grain * 0.5))
    t.over(LAMP, light * np.exp(-np.square((t.x - x) / 430) - np.square((t.y - y) / 400)))
    if lean:
        for s in (0, 1):
            u = w - t.x if s else t.x
            for foot, top, lit in ((70, 300, 0.18), (-60, 175, 0.13)):
                d = (u - (top + (foot - top) * t.y / h)) * 0.98
                t.over("#070808", 0.42 * cov(t, d / 6))
                t.over(STEEL, line(t, d, 5) * lit * smooth(h, 200, t.y))
    t.over("#000000", 0.55 * smooth(900, h, t.y))
    return t


def big_board(t, x0, y0, wide, tall, power=1.0, place=(14, 33, 268), towns=4e6):
    """A map on the wall with the lamps of the cities. place: longitude, latitude, degrees across."""
    import pictures                     # reads the provinces of the mod: only when a board is painted
    p = pictures.light_towns(pictures.Slice(wide, tall, *place, shore=0.62, land=0.17), towns, 0.8, (0.8, 2.4)).out()
    d = box(t.x, t.y, x0, y0, x0 + wide, y0 + tall)
    t.over("#000000", 0.7 * soft(d, 14))
    t.over("#050606", cov(t, d - 7))
    t.over(STEEL, line(t, d - 7, 2.4) * (0.22 + 0.40 * facing_up(d)))
    whole = np.zeros((t.h, t.w, 3), np.float32)
    whole[y0:y0 + tall, x0:x0 + wide] = p[..., :3] * power
    return t.over(whole, cov(t, d))


def board_behind(t, x0, y0, x1, y1, color=LAMP, power=0.34):
    """A lit screen on the wall with the lines of latitude and longitude of a world map."""
    d = box(t.x, t.y, x0, y0, x1, y1)
    t.over("#050606", cov(t, d - 6))
    t.over(color, cov(t, d) * 0.055)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 14, (y1 - y0) / 2 - 14
    e = np.hypot((t.x - cx) / rx, (t.y - cy) / ry)
    net = np.full(t.x.shape, 1e9, np.float32)
    for k in (0, 0.33, 0.66, 1.0):
        net = np.minimum(net, np.abs(np.hypot((t.x - cx) / max(k, 1e-3), (t.y - cy) * rx / ry) - rx) * max(k, 0.02))
    for k in (-0.66, -0.33, 0, 0.33, 0.66):
        net = np.minimum(net, np.abs(t.y - cy - k * ry))
    t.over(color, line(t, net, 4) * power * (e < 1.01) * cov(t, d))
    return t.over(STEEL, line(t, d, 5) * 0.34)


def table_edge(t, y=1010):
    """The near side of the green table."""
    d = (t.y - y - np.square((t.x - 540) / 540) * 46) * 0.96
    t.over("#050505", cov(t, -d - 6))
    t.over(BAIZE, cov(t, -d) * 0.95)
    t.over(LAMP, cov(t, -d) * 0.10 * np.exp(-np.square((t.x - 540) / 300) - np.square(d / 90)))
    return t.over(STEEL, line(t, d + 4, 7) * 0.45)


def wall_parliament(w, h):
    """The rows of an assembly, one small lamp to every seat."""
    t = room(w, h, y=520, lean=False)
    rows = [(430 + i * 62, 560 + i * 105, 5.5 + i * 1.7) for i in range(6)]
    for i, (y, reach, r) in enumerate(rows):
        d = np.abs(np.hypot((t.x - 540) / reach, (t.y - y + 190) / 190) - 1) * 190
        below = t.y > y - 190
        t.over("#060707", line(t, d - 10, 26) * 0.6 * below)
        t.over(STEEL, line(t, d, 4) * 0.20 * below)
        for a in np.radians(np.arange(-78, 79, 156 / (15 + i))):
            bokeh(t, 540 + reach * np.sin(a), y - 190 + 190 * np.cos(a), r, "#F3E2BE", 0.52)
    return blurred(t, 5)


def wall_sea(w, h):
    t = room(w, h, light=0.12)
    board_behind(t, 130, 330, 950, 830, GREEN)
    sonar(t)
    ring_above(t, 540, 245, 470, 58, 32, 13)
    return blurred(t, 6)


def wall_front(w, h):
    """A ruler who leads the army: the map of a campaign."""
    t = room(w, h, light=0.12)
    big_board(t, 130, 330, 820, 500, 1.0, (18, 50, 44), 1.5e6)
    fronts(t)
    ring_above(t, 540, 245, 470, 58, 32, 13)
    return blurred(t, 3.5)


def fronts(t):
    """Two armies face each other across the middle of Europe."""
    line_ = polyline(t.x, t.y, [(408, 470), (414, 520), (428, 572), (462, 616), (462, 706)])
    t.over(AMBER, line(t, line_, 9) * 0.60)
    for x, y, way, color in ((250, 520, 1, WEST), (262, 625, 1, WEST),
                             (640, 505, -1, RED_LAMP), (668, 610, -1, RED_LAMP)):
        u = (t.x - x) * way
        d = polygon(u, t.y, [(0, y - 11), (92, y - 15), (92, y - 32), (142, y), (92, y + 32), (92, y + 15),
                             (0, y + 11)])
        t.over(color, cov(t, d) * 0.46)


def sonar(t):
    """Range rings and the sweep of the beam."""
    x, y = 300, 590
    r = np.hypot(t.x - x, t.y - y)
    inside = cov(t, box(t.x, t.y, 130, 330, 950, 830))
    for k in (90, 180, 270, 360, 450, 540):
        t.over(GREEN, line(t, r - k, 4) * 0.34 * inside)
    a = (np.degrees(np.arctan2(t.x - x, y - t.y)) - 62) % 360
    t.over(GREEN, inside * 0.34 * np.exp(-(360 - a) / 26))
    for px, py in ((470, 470), (640, 520), (760, 690), (250, 440)):
        bokeh(t, px, py, 10, GREEN, 0.75)


def skyline(w, h):
    """The corner office at night: the lit windows of other towers."""
    t = room(w, h, light=0.10, lean=False)
    glass = box(t.x, t.y, 40, 250, 1040, 1010)
    t.over("#0B1014", cov(t, glass))
    lights = np.random.default_rng(7)
    for x0, top, wide, step in ((60, 480, 170, 34), (250, 330, 150, 30), (420, 560, 190, 38), (640, 380, 160, 32),
                                (820, 520, 200, 40)):
        t.over("#050708", cov(t, box(t.x, t.y, x0, top, x0 + wide, 1010)))
        for y in np.arange(top + 22, 1000, step * 1.15):
            for x in np.arange(x0 + step * 0.6, x0 + wide - 4, step):
                on = lights.random()
                if on > 0.42:
                    d = box(t.x, t.y, x - step * 0.26, y - step * 0.32, x + step * 0.26, y + step * 0.32)
                    t.over("#F2DCB0" if on > 0.6 else "#BFD0D8", cov(t, d / 2) * (0.25 + 0.5 * lights.random()))
    for x in (40, 373, 707, 1040):
        t.over("#060606", line(t, t.x - x, 26))
        t.over(STEEL, line(t, t.x - x - 13, 3) * 0.30)
    t.over("#060606", cov(t, -glass) * 0.75)
    t.over(LAMP, 0.10 * np.exp(-np.square((t.x - 540) / 360) - np.square((t.y - 420) / 300)))
    return blurred(t, 7)


def street(w, h):
    """A wall in a street at night: torn bills in the light of one lamp."""
    t = Tex(w, h, "#0C0D0D")
    bricks = np.minimum((t.y % 46), ((t.x + 45 * ((t.y // 46) % 2)) % 90))
    t.over("#26251F", 0.8 * smooth(1, 6, bricks) * (0.75 + 0.6 * (fbm(w, h, 120, 9) - 0.5)))
    tear = (noise(w, h, 24, 4) - 0.5) * 26
    for x, y, bw, bh, tone in ((120, 420, 190, 260, 0.44), (322, 446, 170, 240, 0.34), (770, 400, 200, 280, 0.42),
                               (690, 700, 180, 220, 0.30), (140, 700, 180, 230, 0.32)):
        d = box(t.x, t.y, x, y, x + bw, y + bh) + tear
        t.over("#000000", 0.4 * soft(d, 9))
        t.over("#CFC8B6", cov(t, d / 2) * tone)
        t.over("#0B0B0A", cov(t, np.maximum(d + 26, np.abs(t.y - y - bh * 0.34) - bh * 0.10) / 2) * 0.55)
        t.over("#7A1F18", cov(t, np.maximum(d + 26, np.abs(t.y - y - bh * 0.72) - bh * 0.13) / 2) * 0.55)
    fall_off = np.exp(-np.square((t.x - 370) / (210 + 0.45 * clip(t.y - 260, 0, 9999)))) * smooth(230, 420, t.y)
    t.shade(0.16 + 1.05 * fall_off * smooth(1200, 700, t.y))
    bokeh(t, 370, 292, 36, CORE, 0.9)
    return blurred(t, 6)


WALLS = {
    "politician": wall_parliament, "agitator": street, "executive": skyline, "magnate": skyline,
    "admiral": wall_sea, "rulergeneral": wall_front,
}


# What the board behind a head of state shows: longitude and latitude of its middle, degrees across.
BOARDS = {
    "ruler": (14, 33, 268), "ruler_russia": (74, 50, 170),
    "ruler_japan_post_meiji": (152, 26, 170), "ruler_japan_pre_meiji": (152, 26, 170),
}


def wall_ruler(w, h, place):
    """The head of the table, under the ring."""
    t = room(w, h, y=560, light=0.24)
    big_board(t, 180, 444, 720, 330, 1.05, place)
    ring_above(t, 540, 330, 480, 84, 34, 15)
    return table_edge(blurred(t, 3.5), 1000)


@tex(*(ROLE + f"char_role_{k}.dds" for k in (*WALLS, *BOARDS)))
def wall(w, h, name):
    k = name.split("char_role_")[1][:-4]
    return dither(wall_ruler(w, h, BOARDS[k]) if k in BOARDS else WALLS[k](w, h), 3)


# --- pages of the tutorial --------------------------------------------------------------------------------------------
INK = "#1B1B19"
# Signs (what, x, y, size), arrows (a list of points, the head at the last one) and plain lines (a tuple). The game
# prints black text and pictures of its own between them, so everything stands where vanilla has it.
def bow(x, wide, a, b):
    """Part of the circle between money and people, from sine a to sine b."""
    return [(x + wide * np.sqrt(1 - k * k), 300 - 100 * k) for k in np.linspace(a, b, 9)]


PAGES = {
    "core_gameplay": (
        [("person", 149, 292, 112), ("capitol", 467, 82, 104), ("coins", 467, 226, 88), ("dove", 467, 376, 104),
         ("rifles", 467, 492, 72), ("land", 776, 292, 100), ("people", 872, 296, 96)],
        [[(226, 305), (318, 305)], *([(318, 305), (318, y), (366, y)] for y in (98, 226, 383, 492)),
         *([(608, 305), (608, y), (562, y)] for y in (98, 226, 383, 492)), [(608, 305), (706, 305)]]),
    "treasury_p1": (
        [("factory + arrow@tr*50^-90", 160, 74, 128), ("dollar", 475, 84, 112), ("globe", 802, 82, 108),
         ("flag_on_land", 342, 264, 108), ("soldier", 618, 268, 112)],
        [[(412, 83), (262, 83)], [(540, 83), (692, 83)], [(438, 148), (384, 220)], [(512, 148), (570, 220)]]),
    "treasury_p2": (
        [("factory", 235, 128, 122), ("people", 466, 130, 112), ("dollar", 796, 128, 124)],
        [[(296 + 13 * i, 60 - 34 * np.sin(np.pi * (i + 1) / 12)) for i in range(11)],
         [(420 - 13 * i, 196 + 34 * np.sin(np.pi * (i + 1) / 12)) for i in range(11)]]),
    "pausing": ([], [[(491, 16), (491, 80)]]),
    "camera": ([("mouse", 160, 300, 128), ("folded_map", 160, 506, 136)],
               [[(238, 326), (238, 262)], [(238, 274), (238, 338)]]),
    "balance_budget_5": (
        [("factory + arrow@tr*50^-90", 279, 140, 160), ("dollar", 706, 146, 124), ("television", 188, 408, 116),
         ("basket", 304, 416, 88), ("people", 706, 416, 116), ("coins", 806, 426, 84)],
        [[(585, 166), (402, 166)], [(618, 422), (368, 422)], [(252, 340), (266, 262)],
         tuple(bow(706, -100, 0.68, 0.40)), bow(706, -100, -0.08, -0.78),
         tuple(bow(716, 118, -0.70, -0.08)), bow(716, 118, 0.40, 0.72)]),
    "expand_building_1": (
        [("moneybag", 262, 416, 122), ("capitol", 372, 424, 104), ("people", 616, 418, 114), ("coins", 714, 428, 82)],
        [[(562, 241), (636, 315)], [(540, 363), (437, 363)], [(350, 311), (424, 237)]]),
    "expand_building_6": ([], [[(339, 151), (475, 151)], *([(475, 151), (475, y), (545, y)] for y in (84, 221))]),
    "expand_building_9": (
        [("helmet", 322, 146, 84), ("people", 774, 136, 92), ("coins", 854, 144, 68)],
        [[(218, 140), (266, 140)], [(446, 140), (494, 140)], [(662, 140), (710, 140)]]),
}
PLATES = {"expand_building_1": (491, 136, 150), "expand_building_6": (235, 151, 152),
          "expand_building_9": (134, 139, 124)}
RISES = {"expand_building_9": ((388, 136), (597, 136))}


def ink(t, d, power=0.85):
    return t.over(INK, cov(t, d) * power)


def arrow(t, points, head=16, closed=True):
    (x0, y0), (x1, y1) = points[-2:]
    a = np.arctan2(y1 - y0, x1 - x0)
    at = lambda back, side: (x1 - back * np.cos(a) - side * np.sin(a), y1 - back * np.sin(a) + side * np.cos(a))
    tip = polygon(t.x, t.y, [(x1, y1), at(head * 1.3, head * 0.62), at(head * 1.3, -head * 0.62)])
    return np.minimum(polyline(t.x, t.y, [*points[:-1], at(head, 0)]) - 2, tip)


def cap(t, x, y, wide, *strokes):
    """The cap of a key with a letter made of strokes, 100 units high."""
    d = round_box(t.x, t.y, x - wide / 2, y - 26, x + wide / 2, y + 26, 7)
    mark = [polyline(t.x, t.y, [(x + u * 0.26, y + v * 0.26) for u, v in s]) - 2.4 for s in strokes]
    return np.minimum.reduce([np.abs(d + 1.5) - 1.5, *mark])


@tex(*(f"tutorial/{k}.dds" for k in PAGES))
def tutorial_page(w, h, name):
    """A chart of the time on a sheet of paper under the lamp: signs in black ink, joined by arrows."""
    k, t = name[9:-4], Tex(w, h, "#8F8B80")
    t.over("#C9C4B6", np.exp(-np.square((t.x - w / 2) / (0.66 * w)) - np.square((t.y - h * 0.42) / (0.80 * h))))
    drawn, arrows = PAGES[k]
    parts = [arrow(t, a) if isinstance(a, list) else polyline(t.x, t.y, a) - 2 for a in arrows]
    for spec, x, y, size in drawn:
        s = Tex(size, size, ss=2)
        d = np.minimum.reduce([d for _, d in signs.shapes(s, 96, spec)])
        whole = np.zeros((h, w), np.float32)
        part = np.s_[y - size // 2:y - size // 2 + size, x - size // 2:x - size // 2 + size]
        whole[part] = clip(0.5 - d * 2).reshape(size, 2, size, 2).mean((1, 3))
        t.over(INK, whole * 0.85)
    if k in PLATES:                     # the game puts a picture here
        x, y, size = PLATES[k]
        ink(t, box(t.x, t.y, x - size / 2, y - size / 2, x + size / 2, y + size / 2), 0.80)
    for x, y in RISES.get(k, ()):       # and a number or a picture in front of these
        ink(t, polygon(t.x, t.y, [(x, y - 76), (x + 50, y - 22), (x + 26, y - 22), (x + 26, y + 62), (x - 26, y + 62),
                                  (x - 26, y - 22), (x - 50, y - 22)]), 0.26)
    if k == "treasury_p2":              # the word "taxes" stands in this one
        parts.append(np.abs(polygon(t.x, t.y, [(536, 98), (660, 98), (660, 66), (722, 128), (660, 190), (660, 158),
                                               (536, 158)])) - 2)
    if k == "pausing":
        parts.append(np.abs(round_box(t.x, t.y, 146, 94, 836, 160, 12)) - 2.5)
        parts.append(np.abs(round_box(t.x, t.y, 160, 100, 822, 148, 9)) - 1.2)
    if k == "camera":
        parts += [cap(t, 134, 76, 56, [(-50, -50), (-26, 50), (0, -20), (26, 50), (50, -50)]),
                  cap(t, 98, 136, 56, [(-40, 50), (0, -50), (40, 50)], [(-24, 14), (24, 14)]),
                  cap(t, 160, 136, 56, [(34, -36), (12, -50), (-18, -48), (-34, -30), (-26, -8), (26, 10), (34, 32),
                                        (16, 50), (-14, 50), (-36, 36)]),
                  cap(t, 222, 136, 56, [(-34, -50), (-34, 50), (4, 50), (34, 22), (34, -22), (4, -50), (-34, -50)]),
                  cap(t, 160, 680, 116, [(-120, -30), (-120, -4)], [(120, 4), (120, 30)]),
                  arrow(t, [(186, 676), (132, 676)], 9), arrow(t, [(134, 690), (188, 690)], 9)]
    if parts:
        ink(t, np.minimum.reduce(parts))
    return dither(t, 5)


# --- titles of the tutorial and of the main menu ----------------------------------------------------------------------
def small_title(t, c, wide, high, deep, n):
    """The ring of lamps over a plate of cloth: middle, half width, highest point of the ring, depth of
    its curve, number of lamps."""
    ring_ = table(t.x, t.y, c, high + deep, wide - 40, deep, 2.6)
    low = high + 22 + deep * 1.5            # below this the cloth hangs straight down
    rim = table(t.x, np.minimum(t.y, low), c, low, wide - 14, deep * 1.5, 4.0)
    x = np.linspace(-(wide - 78), wide - 78, 1500)
    y = high + deep - deep * (1 - np.abs(x / (wide - 40)) ** 2.6) ** (1 / 2.6)
    return Title(t, ring_, rim, np.abs(t.x - c), [(c + a, b, 4.6) for a, b in evenly(x, y, n)])


def cloth_on(t, title, foot):
    """The table under the lamps."""
    on = title.cloth() * cov(t, t.y - foot)
    near = np.exp(-np.square(title.out / 330)) * np.exp(-np.maximum(-title.rim, 0) / 90)
    t.over(BAIZE, on)
    t.over("#2C6147", on * near * 0.62)
    return t.over("#000000", on * 0.30 * smooth(foot - 60, foot, t.y))


@tex("tutorial/tutorial_header_frame.dds")
def tutorial_header_frame(w, h, name):
    """Title of the lessons, with a socket for its sign. The window below begins at y = 232."""
    t = Tex(w, h, ss=2)
    c, foot = w / 2, 226
    title = small_title(t, c, 586, 16, 104, 28)
    plate = polygon(t.x, t.y, [(5, foot + 8), (5, 150), (52, 104), (w - 52, 104), (w - 5, 150), (w - 5, foot + 8)])
    t.over("#000000", 0.55 * soft(np.minimum(plate, title.ring - 10), 7) * cov(t, t.y - foot - 8))
    t.over("#101110", cov(t, plate))
    t.over(STEEL, line(t, plate + 1, 2) * 0.30 * cov(t, t.y - foot + 4))
    cloth_on(t, title, foot)
    body = np.maximum(cov(t, title.ring - title.tube) * cov(t, t.y - 118), cov(t, plate)) * cov(t, t.y - foot)
    title.paint(body, 118, 330)
    t.over(PITCH, cov(t, box(t.x, t.y, 5, foot, w - 5, foot + 8)))
    t.over(LAMP, line(t, t.y - foot - 3, 2) * cov(t, title.out - c + 8) * 0.50 * (0.12 + 0.88 * title.side(330)))
    seat(t, c - 2, 230, 55, 0.7)
    return t


TOP = 800, 400          # shown at half its size: nothing is stretched


def menu_title(t):
    return small_title(t, TOP[0] / 2, 396, 18, 96, 20)


@tex("menu/menu_frame_top.dds")
def menu_frame_top(w, h, name):
    t = Tex(w, h, ss=2)
    title = menu_title(t)
    plate = polygon(t.x, t.y, [(5, h + 9), (5, 160), (52, 112), (w - 52, 112), (w - 5, 160), (w - 5, h + 9)])
    body = np.maximum(cov(t, title.ring - title.tube) * cov(t, t.y - 118), cov(t, plate))
    title.paint(body, 118, 260)
    return t.over(STEEL, line(t, plate + 1, 2) * 0.30 * cov(t, 330 - title.out))


@tex("menu/menu_frame_top_mask.dds")
def menu_frame_top_mask(w, h, name):
    t = Tex(w, h, ss=2)
    return t.over("#FFFFFF", menu_title(t).cloth())


tex("menu/menu_header_dec.dds", "menu/menu_top_corner.dds", "menu/menu_top_corner_overlay.dds")(nothing)


def menu_plate(t, h):
    """Begins where the title ends."""
    return cut_box(t.x, t.y, 34, 168, 866, h - 24, 38, "br bl")


@tex("menu/menu_frame_bottom.dds")
def menu_frame_bottom(w, h, name):
    t = Tex(w, h)
    d = menu_plate(t, h)
    t.over("#000000", 0.6 * soft(d, 8) * (d > -5))
    t.over("#0B0B0B", line(t, d + 5, 10))
    middle = np.exp(-np.square((t.x - w / 2) / 300))
    t.over(LAMP, line(t, d + 1, 2) * (0.24 + 0.40 * smooth(0.5, 1, facing_up(d)) * middle))
    for x, turn in ((74, 0.75), (w - 74, 2.2)):
        fastener(t, x, h - 64, 9, turn)
    return t


@tex("menu/menu_frame_bottom_mask.dds")
def menu_frame_bottom_mask(w, h, name):
    t = Tex(w, h)
    return t.over("#FFFFFF", cov(t, menu_plate(t, h)))


# --- the navy ---------------------------------------------------------------------------------------------------------
@tex("navy/navy_bg_frame.dds")
def navy_bg_frame(w, h, name):
    """Plain steel frame. The game tiles its sides, so nothing changes along them."""
    t = Tex(w, h)
    d = box(t.x, t.y, 0, 0, w, h)
    t.over("#000000", 0.40 * np.exp((d + 12) / 9) * (d < -12))
    t.over("#101110", (d > -12) * 1.0)
    up = np.where(t.y < 60, 1.0, np.where(t.y > h - 60, 0.45, 0.60)) * (d > -14)
    t.over(STEEL, line(t, d + 12, 2) * 0.62 * up)
    return t.over(STEEL, line(t, d + 1, 2) * 0.34 * up)


@tex("navy/navy_frame_divider.dds")
def navy_frame_divider(w, h, name):
    t = Tex(w, h)
    t.over("#0B0C0B", cov(t, np.abs(t.x - w / 2) - 5))
    return t.over(STEEL, line(t, np.abs(t.x - w / 2) - 5, 2) * 0.55)


@tex("ship_designer/graph_background.dds")
def cost_graph_background(w, h, name):
    """Black instrument face, eight fields across, five down."""
    t = Tex(w, h, "#0A0B0A")
    t.over(LAMP, 0.05 * smooth(h * 0.9, 0, t.y))
    for n, k in ((40, 0.07), (8, 0.18)):
        for v, size, m in ((t.x, w, n), (t.y, h, n * 5 // 8)):
            step = size / m
            t.over(STEEL, line(t, (v + step / 2) % step - step / 2, 1.5) * k)
    d = box(t.x, t.y, 0, 0, w, h)
    return t.over(STEEL, (d > -2) * np.where(t.y < h / 2, 0.48, 0.30))


# nothing stands on the ring of lamps over a window
tex("ship_designer/ship_designer_popup_frame_decoration.dds")(nothing)


@tex(*(f"navy/graph_{k}.dds" for k in ("dot", "dot_dark", "dot_highlighted", "highlight")))
def graph_dot(w, h, name):
    """Points on the cost curve: a lamp for every module that is built in, a dark one for the others; the
    ship as it is now has a lit ring with a coin."""
    t = Tex(w, h, ss=2)
    c = w / 2
    d = circle(t.x, t.y, c, c, w * 0.30)
    if "highlighted" in name:
        d = circle(t.x, t.y, c, c, w * 0.44)
        t.over("#000000", 0.6 * soft(d, 3))
        t.over("#0D0E0D", cov(t, d))
        ring(t, d + 2, 4, 1.0, 0.85, CORE)
        coin = signs.SIGNS["dollar"](signs.Pen(t.x * 100 / w, t.y * 100 / h).at(50, 50, 0.56)) * 0.56 * w / 100
        return t.over(CORE, cov(t, coin))
    if name.endswith("highlight.dds"):
        return t.over(LAMP, 0.75 * np.exp(-np.square(np.hypot(t.x - c, t.y - c) / (w * 0.27))))
    t.over("#000000", 0.8 * soft(d, 9))
    if "dark" in name:
        t.over("#1C1D1C", cov(t, d))
        return ring(t, d + 4, 8, 0.50, 0.36)
    t.over(LAMP, cov(t, d))
    return t.over(CORE, cov(t, d) * np.exp(-np.square(np.hypot(t.x - c, t.y - c) / (w * 0.2))))


SHARES = {
    "military_2": "warship@50,68*88 + chevrons!amber@24,22*48^-90",
    "military_1": "warship@50,68*88 + chevron!amber@24,22*46^-90",
    "supply_1": "freighter@50,68*88 + chevron!amber@24,22*46^90",
    "supply_2": "freighter@50,68*88 + chevrons!amber@24,22*48^90",
    "military_supply": "warship@32,30*64 + freighter@66,76*64",
}


@tex(*(f"navy/points_to_{k}.dds" for k in SHARES))
def points_to(w, h, name):
    """Which way the shipyards lean: to warships or to freighters."""
    return signs.picture(w, h, 96, SHARES[name.split("points_to_")[1][:-4]])


@tex(*(f"navy/supply_line_filter_{k}.dds" for k in ("own", "allies", "enemy")))
def supply_line_filter(w, h, name):
    """Legend of the lines on the map: whole, broken, red."""
    t = Tex(w, h, ss=2)
    color = RED_LAMP if "enemy" in name else AMBER
    d = np.full(t.x.shape, 1e9, np.float32)
    for x0, x1 in (((8, 32), (41, 65), (74, 98)) if "allies" in name else ((8, 98),)):
        d = np.minimum(d, box(t.x, t.y, x0, 44, x1, 66))
    t.over("#000000", 0.6 * soft(d, 6))
    t.over(color, 0.24 * soft(d, 9))
    t.over("#000000", cov(t, d - 3))
    t.over(color, cov(t, d) * 0.90)
    return t.over(CORE, cov(t, d + 4) * 0.45 * np.exp(-np.square((t.y - 52) / 7)))


# --- lists over the map -----------------------------------------------------------------------------------------------
@tex("map_list/map_list_status_bg.dds")
def map_list_status_bg(w, h, name):
    """Light on a line of the list: can be chosen, locked, chosen, ours, neither."""
    out, fh = [], h // 5
    for color, striped in ((GREEN, 0), ("#D8481F", 0), (GREEN, 1), (WEST, 0), (STEEL, 0)):
        t = Tex(w, fh)
        fade = smooth(8, 70, t.x) * (1 - smooth(120, w - 20, t.x)) ** 1.2
        shape = 0.42 + 0.58 * smooth(26, 22, np.abs((t.x + t.y) % 62 - 31) * 1.6) if striped else 1.0
        out.append(t.over(color, 0.52 * fade * shape).out())
    return np.concatenate(out, 0)


@tex("map_list/map_list_status_icons.dds")
def map_list_status_icons(w, h, name):
    """Possible, locked, not possible; the same two for lines that are chosen already; chosen."""
    out = []
    for spec, small in (("plus!green", 0), ("padlock", 0), ("refused!red", 0), ("plus!green", 1), ("refused!red", 1),
                        ("tick", 0)):
        t = np.zeros((h // 6, w, 4), np.float32)
        t[2:70, 31:99] = signs.picture(68, 68, 80, spec).out()
        if small:
            t[6:42, 2:38] = signs.picture(36, 36, 90, "tick").out()
        out.append(t)
    return np.concatenate(out, 0)


# --- messages ---------------------------------------------------------------------------------------------------------
@tex("notifications/dec_frame.dds")
def dec_frame(w, h, name):
    """Opens over a message and, upside down, below it: the ring of lamps goes on from the middle.
    Thirteen frames, one below the other."""
    out, n, fh = [], 13, h // 13
    for k in range(n):
        t = Tex(w, fh, ss=2)
        x = np.abs(t.x - w / 2)
        reach = 14 + 15.5 * k
        y = 44 + 12 * np.square(x / 215)
        d = np.maximum(np.abs(t.y - y - 5) - 1, x - reach)
        t.over(STEEL, cov(t, d) * 0.50 * (1 - 0.7 * smooth(reach - 60, reach, x)))
        for i in range(-k, k + 1):
            px = i * 15.5
            last = 0.55 if abs(i) == k and k < n - 1 else 1.0
            b = circle(t.x, t.y, w / 2 + px, 42 + 12 * (px / 215) ** 2, 3.6)
            power = last * (1 - 0.65 * smooth(90, 200, abs(px)))
            t.over(LAMP, 0.25 * power * soft(b, 5))
            t.over(CORE, cov(t, b) * power)
        out.append(t.out())
    return np.concatenate(out, 0)


@tex("notifications/dec_pattern.dds")
def dec_pattern(w, h, name):
    """Overlay on the message: a little light from the middle of its top edge."""
    t = Tex(w, h)
    return grey(0.5 + 0.10 * np.exp(-np.square((t.x - w / 2) / 210) - np.square(t.y / 100)))


@tex("tooltip/stacked_barchart_small_item.dds")
def stacked_barchart_small_item(w, h, name):
    """Tinted by the game: one part of a bar, lit along its top."""
    y = np.arange(h)[:, None] * np.ones((1, w))
    x = np.arange(w)[None] * np.ones((h, 1))
    v = np.where(y < 1, 0.96, np.where(y > h - 2, 0.48, 0.76))
    return grey(np.where((x < 1) | (x > w - 2), v * 0.62, v))


# --- places at night --------------------------------------------------------------------------------------------------
# Grounds of building and company windows, under text at the left: black, with one lit place at the right.
WIDE, TALL, GROUND, AT = 1028, 496, 424, 735


def shape_of(t, name, x, y, size):
    """Silhouette of a sign, size in pixels, standing with its foot on y."""
    k = size / 100
    return signs.SIGNS[name](signs.Pen((t.x - x) / k + 50, (t.y - y) / k + 92)) * k


def dark(t, d, edge=0.42):
    """Something black in front of the light, with a thin lit upper edge."""
    t.over("#070808", cov(t, d))
    return t.over(LAMP, line(t, d + 1.2, 2.4) * edge * smooth(0.45, 1, facing_up(d)))


def windows(t, x0, y0, x1, y1, nx, ny, seed=1, color="#F4DDB0", all_on=False):
    on = np.random.default_rng(seed).random((ny, nx))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(ny):
        for i in range(nx):
            power = 0.80 if all_on else max(on[j, i] - 0.35, 0) * 1.2
            x, y = x0 + i * dx, y0 + j * dy
            t.over(color, cov(t, box(t.x, t.y, x + dx * 0.18, y + dy * 0.2, x + dx * 0.82, y + dy * 0.8)) * power)


def boxes(t, *b):
    d = box(t.x, t.y, *b[0])
    for c in b[1:]:
        d = np.minimum(d, box(t.x, t.y, *c))
    return d


def lines_of(t, width, *pts):
    d = np.full(t.x.shape, 1e9, np.float32)
    for x0, y0, x1, y1 in pts:
        d = np.minimum(d, segment(t.x, t.y, x0, y0, x1, y1))
    return d - width / 2


def smelter(t):
    dark(t, boxes(t, (560, 130, 584, 430), (612, 170, 634, 430), (905, 110, 932, 430), (956, 160, 978, 430)))
    dark(t, polygon(t.x, t.y, [(690, 430), (704, 260), (722, 210), (722, 150), (776, 150), (776, 210), (796, 260),
                               (812, 430)]))
    dark(t, lines_of(t, 12, (722, 170, 640, 300), (640, 300, 640, 430), (776, 165, 880, 300), (880, 300, 880, 430)))
    dark(t, boxes(t, (500, 330, 700, 430), (806, 300, 1028, 430)))
    windows(t, 512, 350, 690, 380, 9, 1, all_on=True, color="#FFB866")
    bokeh(t, 750, 412, 16, "#FFC27A", 0.9)
    t.over("#FF9A3C", 0.55 * np.exp(-np.square((t.x - 750) / 60) - np.square((t.y - 420) / 22)))


def workshop(t):
    teeth = [(470, 430), (470, 300)]
    for i in range(6):
        teeth += [(470 + i * 88, 246), (558 + i * 88, 300)]
    dark(t, polygon(t.x, t.y, teeth + [(998, 430)]))
    windows(t, 484, 322, 988, 372, 14, 1, 3, all_on=True)
    dark(t, boxes(t, (905, 140, 928, 260)))


def pit(t):
    dark(t, lines_of(t, 9, (690, 430, 736, 170), (782, 430, 736, 170), (708, 330, 764, 330), (722, 250, 750, 250),
                     (736, 176, 900, 420), (700, 380, 774, 380)))
    dark(t, np.minimum(np.abs(circle(t.x, t.y, 722, 162, 26)) - 3, np.abs(circle(t.x, t.y, 756, 162, 26)) - 3))
    dark(t, np.minimum(boxes(t, (850, 350, 985, 430)), polygon(t.x, t.y, [(470, 430), (580, 300), (690, 430)])))
    windows(t, 862, 370, 976, 398, 5, 1, all_on=True)


def docks(t):
    hull = polygon(t.x, t.y, [(520, 300), (840, 318), (812, 430), (566, 430)])
    dark(t, np.minimum(hull, boxes(t, (690, 236, 806, 320), (716, 200, 780, 240), (742, 160, 760, 204))))
    windows(t, 700, 250, 796, 286, 7, 2, 4)
    dark(t, lines_of(t, 8, (884, 430, 884, 120), (964, 430, 964, 120), (560, 140, 1010, 140), (924, 60, 640, 138),
                     (924, 60, 1000, 138), (884, 140, 924, 60), (964, 140, 924, 60), (884, 300, 964, 300)))
    dark(t, lines_of(t, 2.4, (640, 140, 640, 250)))
    dark(t, boxes(t, (612, 250, 668, 276)))


def line_at_night(t):
    for x0, x1 in ((470, 716), (640, 730), (850, 752), (1040, 766)):
        t.over(STEEL, line(t, segment(t.x, t.y, x0, 496, x1, 300), 5) * 0.62)
    dark(t, lines_of(t, 7, (560, 430, 560, 120), (560, 130, 660, 130), (930, 430, 930, 120), (930, 130, 830, 130)))
    t.over(STEEL, line(t, segment(t.x, t.y, 440, 152, 1028, 152), 2) * 0.4)
    engine = round_box(t.x, t.y, 672, 196, 812, 398, 22)
    dark(t, engine, 0.7)
    t.over("#9FB4BC", cov(t, round_box(t.x, t.y, 690, 220, 794, 274, 8)) * 0.35)
    for x in (700, 784):
        bokeh(t, x, 340, 11, CORE, 1.0)
    for y, c in ((214, RED_LAMP), (244, GREEN)):
        bokeh(t, 936, y, 7, c, 0.8)


def palm(t, x, y, r):
    """Leaves that rise, bend and hang, with ragged lower edges. The crown is at x, y."""
    d = polyline(t.x, t.y, [(x, y), (x - 2, y + 90), (x - 10, 432)]) - 4
    part = np.s_[max(int(y - 1.3 * r), 0):int(y + 1.5 * r), int(x - 1.5 * r):int(x + 1.5 * r)]
    s = np.linspace(0, 1, 15)
    for i, a in enumerate(np.radians((-170, -146, -121, -99, -72, -46, -20, 6, 176))):
        long = r * (1.10 + 0.14 * np.sin(i * 2.4))
        u, v = x + long * s * np.cos(a), y + long * (s * np.sin(a) + 0.70 * s * s)
        hang = v + r * 0.30 * np.sin(np.pi * s) ** 0.8 * (0.5 + 0.5 * (np.arange(15) % 2))
        leaf = polygon(t.x[part], t.y[part], [*zip(u, v), *zip(u[::-1], hang[::-1])])
        d[part] = np.minimum(d[part], leaf)
    return dark(t, d, 0.3)


def estate(t):
    for x, y, r in ((560, 222, 74), (668, 176, 86), (930, 196, 82), (840, 262, 58)):
        palm(t, x, y, r)
    dark(t, polygon(t.x, t.y, [(700, 430), (700, 350), (770, 312), (840, 350), (840, 430)]))
    windows(t, 712, 362, 830, 392, 5, 1, all_on=True)


def farm(t):
    for i in range(-9, 10):
        t.over(STEEL, line(t, segment(t.x, t.y, 735 + i * 130, 496, 735 + i * 26, 424), 3) * 0.24)
    silo = np.minimum(boxes(t, (840, 210, 892, 430), (904, 180, 962, 430)),
                      np.minimum(circle(t.x, t.y, 866, 212, 26), circle(t.x, t.y, 933, 184, 29)))
    dark(t, silo)
    dark(t, polygon(t.x, t.y, [(560, 430), (560, 330), (592, 288), (672, 262), (752, 288), (784, 330), (784, 430)]))
    windows(t, 640, 330, 704, 366, 2, 1, all_on=True)
    bokeh(t, 812, 300, 9, CORE, 0.9)


def square(t):
    for x, lean in ((520, 0.42), (960, -0.44)):
        u = (t.x - x) - lean * (430 - t.y)
        t.over(LAMP, 0.20 * np.exp(-np.square(u / (8 + 0.10 * (430 - t.y)))) * cov(t, t.y - 430) * smooth(20, 200, t.y))
    dark(t, polygon(t.x, t.y, [(706, 430), (712, 330), (718, 96), (735, 60), (752, 96), (758, 330), (764, 430)]), 0.8)
    dark(t, boxes(t, (640, 396, 830, 430), (672, 366, 798, 400)))
    dark(t, np.minimum(*(shape_of(t, "people", x, 452, 120) for x in (560, 900))), 0.3)


def parade(t):
    for x in (470, 1000):
        dark(t, lines_of(t, 7, (x, 430, x, 110)))
        dark(t, boxes(t, (x - 30, 100, x + 30, 122)))
        for i in (-20, 0, 20):
            bokeh(t, x + i, 111, 8, CORE, 0.9)
    d = np.full(t.x.shape, 1e9, np.float32)
    for x in (560, 740, 920):
        d = np.minimum(d, shape_of(t, "tank", x, 436, 190))
    dark(t, d, 0.75)


PLACES = {
    "heavy": (smelter, "#E0651E"), "light": (workshop, LAMP), "mining": (pit, "#D9A25A"), "harbour": (docks, "#8FB6C8"),
    "railways": (line_at_night, LAMP), "plantation": (estate, "#C98F4A"), "farming": (farm, "#D8B27A"),
    "monuments": (square, LAMP), "military": (parade, LAMP),
}


def night(kind):
    """The place in front of the haze that its own lamps light."""
    fn, color = PLACES[kind]
    t = Tex(WIDE, TALL, "#0C0D0D")
    haze = 0.75 + 1.0 * (fbm(WIDE, TALL, 170, 11, stretch=(1.6, 0.8)) - 0.5)
    t.over(color, 0.46 * haze * np.exp(-np.square((t.x - AT) / 250) - np.square((t.y - 390) / 170)))
    t.over("#050606", cov(t, GROUND - t.y))
    t.over(color, 0.16 * np.exp(-np.square((t.x - AT) / 210) - np.square((t.y - GROUND) / 30)) * cov(t, GROUND - t.y))
    fn(t)
    return blurred(t, 0.8).out()[..., :3]


COMPANY = "icons/company_icons/company_backgrounds/comp_illu_"
FOR_COMPANY = {
    "manufacturing_heavy": "heavy", "manufacturing_light": "light", "mining": "mining", "harbor_shipbuilding": "harbour",
    "railways": "railways", "plantation": "plantation", "farm_corn": "farming", "farm_wheat": "farming",
}


@tex(*(COMPANY + f"{k}.dds" for k in FOR_COMPANY))
def company_ground(w, h, name):
    p = night(FOR_COMPANY[name.split("comp_illu_")[1][:-4]])[:h, :w]
    x = (np.arange(w) + 0.5) / w
    seen = smooth(0.25, 0.62, x)[None, :, None]
    p = p * (0.25 + 0.75 * seen) + rgb("#101110") * 0.75 * (1 - seen)
    return dither(np.concatenate([p, np.ones(p.shape[:2] + (1,))], -1).astype(np.float32), 5)


@tex(*(f"icons/building_icons/backgrounds/building_panel_bg_{k}.dds" for k in (
    "light_industry", "heavy_industry", "monuments", "farming", "military", "railways", "harbour")), size=(652, 256))
def building_ground(w, h, name):
    """The same places; the left side is clear."""
    kind = name.split("panel_bg_")[1][:-4].replace("_industry", "")
    p = night(kind)[48:48 + round(WIDE * h / w)]
    x = np.broadcast_to((np.arange(WIDE) + 0.5) / WIDE, p.shape[:2])
    p = np.concatenate([p, smooth(0.30, 0.62, x)[..., None] * 0.92], -1).astype(np.float32)
    return dds.resize(p, w, h)


LIBERTY = "icons/diplomatic_action_icons/diplomatic_action_backgrounds/subject_liberty_"


@tex(*(LIBERTY + f"{k}.dds" for k in ("low", "moderate", "high")))
def liberty_ground(w, h, name):
    """The capital of a subject: calm, restless, in flames."""
    level = ("low", "moderate", "high").index(name.split("liberty_")[1][:-4])
    color = (LAMP, AMBER, "#E8431F")[level]
    t = Tex(w, h, "#101211")
    haze = 0.8 + 1.4 * (fbm(w, h, 120, 21 + level, stretch=(1.8, 0.8)) - 0.5) * (0.4 + 0.6 * level)
    glow = np.exp(-np.square((t.x - 820) / 230) - np.square((t.y - 200) / 130))
    t.over(color, (0.20, 0.30, 0.46)[level] * haze * glow)
    towers = boxes(t, (480, 215, 550, h), (560, 190, 620, h), (630, 160, 680, h), (980, 170, 1040, h),
                   (1050, 200, 1100, h))
    dark(t, towers, 0.3)
    dark(t, shape_of(t, "capitol", 830, 262, 210), 0.6)
    if level:
        smoke = smooth(0.45, 0.8, fbm(w, h, 90, 33)) * smooth(420, 700, t.x) * smooth(260, 60, t.y)
        t.over("#050505", (0.10, 0.34)[level - 1] * smoke)
    if level == 2:
        for x, y in ((590, 186), (655, 156), (1010, 168), (760, 200)):
            bokeh(t, x, y, 9, "#FFB057", 0.8)
    else:
        for i, x in enumerate((575, 598, 645, 664, 998, 1020, 1070)):
            y = 226 + (i * 17) % 22
            t.over("#F4DDB0", cov(t, box(t.x, t.y, x, y, x + 8, y + 10)) * (0.6 - 0.2 * level))
    t.over("#050606", cov(t, 258 - t.y))
    t.shade(0.35 + 0.65 * smooth(300, 640, t.x))
    return dither(blurred(t, 0.8), 6)


@tex("icons/invention_icons/bg_tech_society.dds", size=(1000, 413))
def tech_ground(w, h, name):
    """Behind a new invention, under the beams that turn round it: orbits round its sign, out of focus.
    The right half stays empty for the text."""
    t = Tex(w, h, "#0E0F0F")
    x, y = 229, 206                 # where the sign stands
    t.over(LAMP, 0.17 * np.exp(-np.square((t.x - x) / 330) - np.square((t.y - y) / 220)))
    d = np.full(t.x.shape, 1e9, np.float32)
    for turn in np.radians((0, 60, 120)):
        u, v = (t.x - x) * np.cos(turn) + (t.y - y) * np.sin(turn), (t.y - y) * np.cos(turn) - (t.x - x) * np.sin(turn)
        d = np.minimum(d, np.abs(ellipse(u, v, 0, 0, 330, 120)))
    t.over(LAMP, line(t, d, 4) * 0.30)
    return dither(blurred(t, 4), 7)


@tex("power_blocs/placeholder_emblem.dds", size=(256, 256))
@tex("power_blocs/placeholder_emblem.png", size=(491, 489))
def bloc_emblem(w, h, name):
    """Stands in for the emblem of a bloc that has none yet."""
    return signs.picture(w, h, 62, "seat: bloc")


# --- the room itself --------------------------------------------------------------------------------------------------
@tex("power_blocs/backgrounds/pb_background_generic.dds", size=(1020, 500))
def council(w, h, name):
    """Behind the leaders of a bloc: the war room. The wall between the lamps and the map stays plain,
    there the texts stand."""
    t = Tex(w, h, "#0C0D0D")
    c = w / 2
    t.over(CONCRETE, clip(0.75 + 0.5 * (fbm(w, h, 200, 8) - 0.5)) * smooth(h, 60, t.y))
    for s in (0, 1):                                # walls that lean in
        u = w - t.x if s else t.x
        d = u - (150 - 190 * t.y / h)
        t.over("#070808", 0.62 * cov(t, d / 3))
        t.over(STEEL, line(t, d, 3) * 0.24)
    x = np.linspace(-466, 466, 1500)
    y = 78 - 69 * (1 - np.abs(x / 474) ** 3.5) ** (1 / 3.5)
    bulbs = [(c + a, b, 5.2) for a, b in evenly(x, y, 32)]
    t.over(LAMP, clip(cones(t, bulbs, 90, 10, 0.5)) * 0.20)
    t.over(LAMP, 0.12 * np.exp(-np.square((t.x - c) / 330) - np.square((t.y - 250) / 170)))
    big_board(t, 190, 112, 640, 236, 0.86)
    top = np.sqrt(np.square((t.x - c) / 520) + np.square((t.y - 520) / 104)) - 1       # the table
    d = top * 100
    t.over("#050505", smooth(6, 2, d))
    t.over(BAIZE, smooth(1, -1, d))
    t.over("#2F6B4F", smooth(1, -1, d) * 0.55 * np.exp(-np.square((t.x - c) / 300) - np.square((t.y - 440) / 60)))
    t.over(LAMP, line(t, d - 2, 2.4) * 0.62 * np.exp(-np.square((t.x - c) / 420)))
    halo(t, bulbs, 3.6, 0.25, 8)
    return dither(lamps(t, bulbs, 3.6), 9)
