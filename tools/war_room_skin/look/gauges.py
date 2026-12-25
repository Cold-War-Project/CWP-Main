"""Instruments: dials, levels, lines of light, rank badges, chart faces, menus and grounds.

An instrument of the room is a black face with thin steel lines; what it reports is a lamp. White is a
state that has been reached, amber one that is under way, red one that ends in war. Levels are steps
that rise, lit from below. Rank is a black plate with one to five stars, great powers have a lamp along
its edge, and superpowers a second one inside.
"""
import numpy as np
from scipy import ndimage

import signs
from base import (AMBER, BAIZE, CONCRETE, CORE, GREEN, LAMP, PITCH, RED_LAMP, SIGN, STEEL, WEST, cones, cov, dither,
                  evenly, facing_up, felt, halo, lamps, line, nothing, ring, seat, table)
from build import tex
from frames import Title, fastener
from paint import (Tex, box, circle, clip, cut_box, ellipse, fbm, glow, grey, polygon, polyline, round_box, segment, smooth, strip)

PLAY = "diplomatic_plays/escalation_"
FLAG = "flag/"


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
                t.over(color, 0.30 * glow(b, 7) * cov(t, d))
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
    t.over("#000000", 0.6 * glow(r - outer, 5 * k + 1))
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
EDGES = (0.30, 0.46, 0.68, 0.98, 0.98)    # how bright the edge of a plate is, by rank


def stars(t, n, cx, y, r, gap):
    """n stars in a row."""
    d = np.full(t.x.shape, 1e9, np.float32)
    for i in range(n):
        d = np.minimum(d, star(t, cx + (i - (n - 1) / 2) * gap, y, r))
    return d


def rank_plate(t, d, n, mark):
    """Black plate, its edge lit by rank, its stars at the foot."""
    t.over("#000000", 0.7 * glow(d, 8))
    if n > 3:
        t.over(LAMP, (0.28 if n == 4 else 0.50) * glow(d, 11))
    t.over("#131413", cov(t, d))
    t.over(LAMP, cov(t, d) * 0.06 * smooth(150, 30, t.y))
    up = smooth(0.4, 1.0, facing_up(d))
    t.over(CORE if n > 3 else STEEL, line(t, d + 3.4, 6.8) * EDGES[n - 1] * (1 if n > 3 else 0.62 + 0.38 * up))
    if n == 5:
        t.over(CORE, line(t, d + 12.5, 3.2) * 0.9)
    return t.over(CORE if n > 3 else SIGN, cov(t, mark))


@tex(*(FLAG + f"power_rank_0{n}.dds" for n in range(1, 6)), size=(240, 240))
def power_rank(w, h, name):
    """Beside the flag. The place in the world stands in the middle, on major_progress. The fifth is ours: superpowers."""
    n = int(name[-5])
    t = Tex(w, h, ss=2)
    r, gap = (15, 31) if n < 5 else (11.5, 22.5)
    return rank_plate(t, cut_box(t.x, t.y, 44, 32, 196, 214, 18, "br bl"), n, stars(t, n, 120, 189 - (n == 5) * 4, r, gap))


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


def flag_power(w, h, name):
    """One frame per rank. The strips of the old look end at the fourth, great powers, and the game shows that one
    again for a superpower (seen in the first launches). This one has a fifth: a second line round the first, and more
    light. Lines and gap are an even number of pixels, because windows show these pictures at half their size."""
    cw, ch, m = FRAMES[name.split("_")[-1][:-4]]
    out = []
    for n in range(w // cw):
        t = Tex(cw, ch, ss=4 if cw < 100 else 2)
        tiny, top = cw < 100, n == 4
        m2 = m + 2 * (tiny and top)  # no room for two lines round the tiniest flags: the inner one lies on the flag's edge
        d = box(t.x, t.y, m2, m2, cw - m2, ch - m2)
        thick = 4.0 - tiny - (n < 3 or tiny and top)
        rim = thick + 4 * top
        fade = np.clip(-box(t.x, t.y, 0, 0, cw, ch) / 4, 0, 1) if top else 1  # the light must not reach the next frame
        t.over("#000000", 0.75 * glow(d - rim, m * 0.30) * fade)
        if n > 2:
            t.over(LAMP, (0.62 if top else 0.32) * glow(d - rim, m * 0.36) * fade)
        t.over("#000000", cov(t, d - rim - 1))
        if top:
            t.over(CORE, cov(t, d - rim) * 0.95)
            t.over("#000000", cov(t, d - thick - 2))
        t.over(CORE if n > 2 else STEEL, cov(t, d - thick) * EDGES[n])
        out.append(t.cut(1 - cov(t, d)))
    return strip(out)


for _k, (_w, _h, _m) in FRAMES.items():
    tex(FLAG + f"flag_power_{_k}.dds", size=(5 * _w, _h))(flag_power)


@tex(FLAG + "flag_overlay.dds")
def flag_overlay(w, h, name):
    """Multiplied over every flag: it hangs flat, lit from above."""
    y = (np.arange(h)[:, None] + 0.5) / h * np.ones((1, w))
    x = np.abs((np.arange(w) + 0.5) / w * 2 - 1)
    return grey(0.99 - 0.17 * y ** 1.3 - 0.05 * x ** 4)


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
        t.over("#000000", 0.55 * glow(d, 2.5))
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
    t.over("#000000", 0.6 * glow(d, 3))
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
    t.over("#000000", 0.6 * glow(np.abs(d + 5) - 5, 5))
    t.over(LAMP, 0.25 * np.exp(-np.square((d + 5) / 11)))
    t.over("#0A0B0A", cov(t, np.abs(d + 5) - 7))
    return ring(t, d + 5, 8, 1.0, 0.72, CORE)


@tex(PRIZE + "ribbon.dds", size=(256, 256))
def prestige_ribbon(w, h, name):
    """One star on the ring, at its foot."""
    t = Tex(w, h, ss=2)
    d = star(t, 128, 222, 33)
    t.over("#0A0B0A", cov(t, d - 7))
    t.over(LAMP, 0.25 * glow(d - 7, 5))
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
    t.over("#000000", 0.55 * glow(np.minimum(np.minimum(pole, ball), collar), 6) * away)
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
    t.over("#000000", 0.75 * glow(d, 6 * k))
    t.over(LAMP, 0.25 * glow(d, 11 * k))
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
    t.over("#000000", 0.6 * glow(d, 6))
    pool(t, d, w / 2, h * 0.40, 60, 0.20)
    return ring(t, d + 2.5, 5, 0.70, 0.28)


@tex("icons/institution_icons/institution_icon_bg.dds")
def institution_icon_bg(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 103)
    t.over("#000000", 0.6 * glow(d, 7))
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
    t.over("#000000", 0.6 * glow(d, 6))
    t.over(LAMP, 0.28 * glow(d, 11))
    pool(t, d, w / 2, h * 0.40, 46, 0.18)
    return t.over(CORE, line(t, d + 3, 6) * 0.95)


@tex(VIEW + "investment_button_1.dds", VIEW + "investment_button_2.dds")
def investment_button(w, h, name):
    """Up, under the mouse, down. A small key of baize; the level that is set has a lit ring."""
    lit, out = "_2" in name, []
    for face in ("#17382A", "#2B6147", "#0F281D"):
        t = Tex(w // 3, h, ss=4)
        d = (np.hypot((t.x - 18.5) / 16.5, (t.y - 20.5) / 18.5) - 1) * 17
        t.over("#000000", 0.6 * glow(d, 2))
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
    t.over("#000000", 0.6 * glow(d, 4))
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
    t.over("#000000", 0.65 * glow(d, 20))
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
        t.over("#000000", 0.5 * glow(d, 9) * gone)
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
    t.over("#000000", 0.7 * glow(d - 5, 8))
    t.over(STEEL, cov(t, d - 5) * (0.34 + 0.40 * smooth(0.5, 1, facing_up(d))))
    t.over("#000000", cov(t, d - 1.5))
    return t.cut(cov(t, -d))


@tex("piechart/piechart_frame.dds")
def pie_frame(w, h, name):
    """Reaches over the chart by 15 % at the sides and 5 % at the top and the foot."""
    t = Tex(w, h, ss=2)
    r = np.hypot((t.x - w / 2) / (w / 1.30), (t.y - h / 2) / (h / 1.10)) * 400
    t.over("#000000", 0.7 * glow(r - 207, 9))
    t.cut(cov(t, 199 - r))
    ring(t, r - 204, 6, 0.78, 0.30)
    return t.over("#000000", line(t, r - 200, 2.5))


@tex("piechart/piechart.dds", "treemapchart/treemapchart.dds")
def chart_ground(w, h, name):
    """Tinted by the game: glass, a little lighter at the top."""
    y = (np.arange(h)[:, None] + 0.5) / h * np.ones((1, w))
    return grey(0.80 - 0.17 * y)


# --- a map on a wall, out of focus -----------------------------------------------------------------------------------
def blurred(t, radius):
    """The picture out of focus. Colour and alpha are premultiplied, so this is a plain blur."""
    t.c = ndimage.gaussian_filter(t.c, (radius, radius, 0), mode="nearest")
    t.a = ndimage.gaussian_filter(t.a, radius, mode="nearest")
    return t


def big_board(t, x0, y0, wide, tall, power=1.0, place=(14, 33, 268), towns=4e6):
    """A map on the wall with the lamps of the cities. place: longitude, latitude, degrees across."""
    import pictures                     # reads the provinces of the mod: only when a board is painted
    p = pictures.light_towns(pictures.Slice(wide, tall, *place, shore=0.62, land=0.17), towns, 0.8, (0.8, 2.4)).out()
    d = box(t.x, t.y, x0, y0, x0 + wide, y0 + tall)
    t.over("#000000", 0.7 * glow(d, 14))
    t.over("#050606", cov(t, d - 7))
    t.over(STEEL, line(t, d - 7, 2.4) * (0.22 + 0.40 * facing_up(d)))
    whole = np.zeros((t.h, t.w, 3), np.float32)
    whole[y0:y0 + tall, x0:x0 + wide] = p[..., :3] * power
    return t.over(whole, cov(t, d))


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
    t.over("#000000", 0.55 * glow(np.minimum(plate, title.ring - 10), 7) * cov(t, t.y - foot - 8))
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


@tex("menu/menu_header_dec.dds")
def menu_header_dec(w, h, name):
    """The light of the lamps on the cloth behind the name of the game. An overlay: the game does not look
    at its alpha, so "nothing" would be half grey, and a clear picture makes the cloth black."""
    t = Tex(w, h)
    title = menu_title(t)
    deep = np.maximum(-(title.rim + title.pad), 0)
    beam = clip(cones(t, title.bulbs, 60, 6, 0.17)) * np.exp(-deep / 24)
    pool = np.exp(-np.square(title.out / 300)) * np.exp(-np.square((t.y - 210) / 150))
    return grey((0.29 + 0.14 * pool + 0.44 * beam) * (1 + (felt(w, h, 87) - 0.5) * 0.14))


tex("menu/menu_top_corner.dds", "menu/menu_top_corner_overlay.dds")(nothing)


def menu_plate(t, h):
    """Begins where the title ends."""
    return cut_box(t.x, t.y, 34, 168, 866, h - 24, 38, "br bl")


@tex("menu/menu_frame_bottom.dds")
def menu_frame_bottom(w, h, name):
    t = Tex(w, h)
    d = menu_plate(t, h)
    t.over("#000000", 0.6 * glow(d, 8) * (d > -5))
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
        t.over("#000000", 0.6 * glow(d, 3))
        t.over("#0D0E0D", cov(t, d))
        ring(t, d + 2, 4, 1.0, 0.85, CORE)
        coin = signs.SIGNS["dollar"](signs.Pen(t.x * 100 / w, t.y * 100 / h).at(50, 50, 0.56)) * 0.56 * w / 100
        return t.over(CORE, cov(t, coin))
    if name.endswith("highlight.dds"):
        return t.over(LAMP, 0.75 * np.exp(-np.square(np.hypot(t.x - c, t.y - c) / (w * 0.27))))
    t.over("#000000", 0.8 * glow(d, 9))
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
    t.over("#000000", 0.6 * glow(d, 6))
    t.over(color, 0.24 * glow(d, 9))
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
            t.over(LAMP, 0.25 * power * glow(b, 5))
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


# --- inventions and blocs --------------------------------------------------------------------------------------------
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


@tex("power_blocs/placeholder_emblem.png", size=(491, 489))
def bloc_emblem(w, h, name):
    """Stands in for the emblem of a bloc that has none yet."""
    return signs.picture(w, h, 62, "seat: bloc")


# --- the room itself --------------------------------------------------------------------------------------------------
@tex("power_blocs/backgrounds/pb_background_generic.dds", size=(1020, 500), both=True)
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
