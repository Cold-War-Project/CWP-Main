"""The edge of the screen: leaning walls, the clock, and at the bottom the near edge of the table."""
import numpy as np

from base import (AMBER, CONCRETE, CORE, HUD, LAMP, PITCH, RED_LAMP, SIGN, STEEL, bulb, cov, disc, dither, facing_up,
                  felt, glyph, halo, key, lamps, line, nothing, ring, seat, table, well)
from build import tex
from paint import Tex, box, circle, cut_box, polygon, rgb, round_box, segment, smooth, strip
from signs import Pen, rifles


# --- walls ----------------------------------------------------------------------------------------
def leaning(t, w):
    """Top bar: its free end leans like the walls of the room."""
    return polygon(t.x, t.y, [(-9, -9), (w - 8, -9), (w - 68, 148), (-9, 148)])


@tex(HUD + "topbar_bg.dds")
def topbar_bg(w, h, name):
    t = Tex(w, h, ss=2)
    d = leaning(t, w)
    t.over("#000000", 0.60 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    return t.over(CONCRETE, cov(t, d))


@tex(HUD + "topbar_side_dec.dds", HUD + "topbar_side_dec_simple.dds")
def topbar_side_dec(w, h, name):
    t = Tex(w, h, ss=2)
    d = leaning(t, w)
    t.over(PITCH, line(t, d + 3, 6) * 0.85)
    return t.over(STEEL, line(t, d + 1, 2) * 0.62)


def wall_piece(w, h, seats, top=False, bottom=False):
    """Part of the side bar: a slab of wall with round seats. Nothing is laid over it, so the light is
    painted here."""
    t = Tex(w, h, ss=2)
    d = polygon(t.x, t.y, [(-9, 6 if top else -9), (w - 3, 46 if top else -9),
                           (w - 3, h - 52 if bottom else h + 9), (-9, h - 12 if bottom else h + 9)])
    if top or bottom:
        t.over("#000000", 0.5 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over("#1B1C1B", cov(t, d))
    t.shade(0.72 + 0.42 * smooth(0, w, t.x))
    t.over(STEEL, line(t, d + 1, 2) * (0.30 + 0.40 * smooth(0.55, 1.0, facing_up(d))))
    for x, y, r in seats:
        seat(t, x, y, r, 0.42)
    return dither(t)


@tex(*(HUD + f"sidebar_skin_bg_{i}.dds" for i in range(1, 6)))
def sidebar(w, h, name):
    big, small = 47, 38
    seats = {1: [(50, y, big) for y in (92, 192, 292)], 2: [(50, 50, big)],
             3: [(50, 50, big)] + [(46, y, small) for y in (180, 260, 340, 420)],
             4: [(46, 40, small)], 5: [(46, 40, small), (46, 160, small)]}[int(name[-5])]
    return wall_piece(w, h, seats, "bg_1" in name, "bg_5" in name)


# --- the table ------------------------------------------------------------------------------------
@tex(HUD + "lens_toolbar_bg.dds")
def lens_toolbar_bg(w, h, name):
    """Always in front of the player: padded rim, green cloth, and on it the keys of the map modes,
    like the telephones. The game draws the keys and the two small seats, here they only cast shadows."""
    t = Tex(w, h, ss=2)
    d = table(t.x, t.y, 460, 172, 453, 169, 3.6)
    side = np.exp(-np.square((t.x - 460) / 300))
    t.over("#000000", 0.60 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over("#0C0C0C", cov(t, d))
    t.over(LAMP, cov(t, d) * np.exp(-np.square((d + 9) / 4.5)) * (0.03 + 0.13 * side))
    t.over(LAMP, line(t, d + 1, 2) * (0.20 + 0.48 * side))
    cloth = d + 21
    pool = np.exp(-np.square((t.x - 460) / 330)) * (0.45 + 0.55 * np.exp(-np.square((t.y - 24) / 70)))
    nap = 1 + (np.kron(felt(w, h, 91), np.ones((2, 2), np.float32)) - 0.5) * 0.45
    t.over(rgb("#17402C") * ((0.42 + 0.88 * pool) * nap)[..., None], cov(t, cloth))
    t.over("#000000", cov(t, cloth) * np.exp(np.minimum(cloth, 0) / 7) * 0.65)
    t.over(LAMP, line(t, cloth - 1, 1.6) * 0.20 * side)
    for x, y, r in [(228 + 154 * i, 92, 70) for i in range(4)] + [(106, 118, 45), (814, 118, 45)]:
        t.over("#000000", cov(t, cloth) * 0.62 * np.exp(-np.square(np.maximum(circle(t.x, t.y, x, y, r), 0) / 9)))
    return dither(t)


# --- the clock: five groups of four lamps, as many lit as the speed; no numerals --------------------
DIAL = (204, 118)


def dial_angle(i, j=0.0):
    """Group i of five on an arc from 188 to -8 degrees, j from -0.5 to 0.5 inside the group."""
    return np.radians(188 - 196 / 5 * (i + 0.5 + j))


def dial_lamps(t, i, x, y):
    """Distances to the four lamps of group i; x, y: middle of the dial."""
    for j in (-0.33, -0.11, 0.11, 0.33):
        a = dial_angle(i, j)
        yield circle(t.x, t.y, x + 91 * np.cos(a), y - 91 * np.sin(a), 5.2)


@tex(HUD + "speedometer_bg.dds")
def speedometer_bg(w, h, name):
    t = Tex(w, h, ss=2)
    cx, cy = DIAL
    d = np.maximum(circle(t.x, t.y, cx, cy, 114), t.y - 139)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over("#0C0D0C", cov(t, d))
    t.over(LAMP, cov(t, d) * 0.06 * np.exp(-np.square(circle(t.x, t.y, cx, cy, 60) / 30)))
    ring(t, d + 1.2, 2.4, 0.70, 0.16)
    hub = circle(t.x, t.y, cx, cy, 20)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(hub, 0) / 5)))
    t.over("#1D1E1D", cov(t, hub))
    ring(t, hub + 1.2, 2.4, 0.60, 0.14)
    for y0, y1 in ((28, 80), (84, 136)):
        well(t, round_box(t.x, t.y, 20, y0, 86, y1, 5), 0.85, 0.35, 8)
    return t


tex(HUD + "speedometer_bg_behind.dds")(nothing)


@tex(HUD + "speedometer_current_speed.dds")
def speedometer_current_speed(w, h, name):
    """Upper row: running. Lower row: red, the clock stands still."""
    rows = []
    for on, core in ((LAMP, CORE), (RED_LAMP, "#FFD9CC")):
        row = []
        for speed in range(5):
            t = Tex(220, 128, ss=2)
            for i in range(5):
                for d in dial_lamps(t, i, 110, 110):
                    if i <= speed:
                        t.over(on, 0.22 * np.exp(-np.square(np.maximum(d, 0) / 5)))
                        t.over("#1B1C1B", cov(t, d))
                        t.over(on, cov(t, d) * 0.72)
                        t.over(core, cov(t, d + 1.8) * 0.62)
                    else:
                        t.over("#4C4D4B", cov(t, d) * 0.8)
                        t.over("#111211", cov(t, d + 1.6))
            row.append(t)
        rows.append(strip(row))
    return np.concatenate(rows, 0)


# upper left corners of the five invisible speed buttons, seen from the middle of the dial
SPEED_KEYS = [(-106, -48), (-92, -100), (-37, -108), (28, -100), (58, -48)]


@tex(*(HUD + f"speedometer_set_speed_{i}.dds" for i in range(1, 6)))
def speed_key(w, h, name):
    """Mouse over a speed: its four lamps glow."""
    i = int(name[-5]) - 1
    out = [Tex(w // 3, h)]
    for power in (0.80, 0.50):
        t = Tex(w // 3, h, ss=2)
        for d in dial_lamps(t, i, -SPEED_KEYS[i][0], -SPEED_KEYS[i][1]):
            t.over(LAMP, 0.25 * power * np.exp(-np.square(np.maximum(d, 0) / 5)))
            t.over(CORE, cov(t, d) * power)
        out.append(t)
    return strip(out)


@tex(HUD + "speedometer_pointer.dds")
def speedometer_pointer(w, h, name):
    row = []
    for i in range(5):
        t = Tex(160, 100, ss=3)
        dx, dy = np.cos(dial_angle(i)), -np.sin(dial_angle(i))
        d = segment(t.x, t.y, 80 + dx * 14, 82 + dy * 14, 80 + dx * 66, 82 + dy * 66) - 2.0
        t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 3)))
        t.over("#C9C2B2", cov(t, d))
        hub = circle(t.x, t.y, 80, 82, 9)
        t.over("#0C0D0C", cov(t, hub))
        ring(t, hub + 1, 2, 0.70, 0.30)
        row.append(t)
    return np.concatenate([strip(row)] * 2, 0)


def transport(w, h, x0, y0, pause, face, ink, lit=0.0, up=0.5):
    """Play and pause keys, 62 x 48 pixels."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, x0, y0, x0 + 62, y0 + 48, 4)
    if lit:
        t.over(RED_LAMP if pause else LAMP, lit * 0.25 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    key(t, d, face, up, 0.0)
    cx, cy = x0 + 31, y0 + 24
    if pause:
        g = np.minimum(box(t.x, t.y, cx - 13, cy - 13, cx - 4, cy + 13), box(t.x, t.y, cx + 4, cy - 13, cx + 13, cy + 13))
    else:
        g = polygon(t.x, t.y, [(cx - 9, cy - 14), (cx + 14, cy), (cx - 9, cy + 14)])
    if lit:
        t.over(CORE, 0.25 * np.exp(-np.square(np.maximum(g, 0) / 6)))
    return t.over(ink, cov(t, g))


@tex(HUD + "play_icon.dds")
def play_icon(w, h, name):
    return transport(w, h, 6, 6, False, "#5B5950", CORE, 0.8)


@tex(HUD + "pause_icon.dds")
def pause_icon(w, h, name):
    return transport(w, h, 2, 2, True, "#A8301F", "#FFF1EA", 0.9)


@tex(HUD + "play_button.dds", HUD + "pause_button.dds")
def play_button(w, h, name):
    pause = "pause" in name
    x = 2 if pause else 6
    return strip([transport(w // 3, h, x, x, pause, f, i, 0, u) for f, i, u in
                  (("#272827", "#B4AFA2", 0.5), ("#3D3C38", CORE, 0.8), ("#151615", "#8B887E", 0.1))])


# --- pause ----------------------------------------------------------------------------------------
@tex(HUD + "paused_symbol.dds")
def paused_symbol(w, h, name):
    """The red lamp over the door."""
    t = Tex(w, h, ss=2)
    c = w / 2
    d = circle(t.x, t.y, c, c, 56)
    t.over(RED_LAMP, 0.25 * np.exp(-np.square(np.maximum(d, 0) / 9)))
    t.over("#0C0D0C", cov(t, d))
    ring(t, d + 2, 4, 0.70, 0.2)
    b = circle(t.x, t.y, c, c, 44)
    t.over("#A8301F", cov(t, b))
    t.over(RED_LAMP, cov(t, b) * np.exp(-np.square(np.hypot(t.x - c, t.y - c + 14) / 30)) * 0.8)
    for s in (-1, 1):
        t.over("#FFF1EA", cov(t, box(t.x, t.y, c + s * 11 - 6, c - 19, c + s * 11 + 6, c + 19)))
    return t


@tex(HUD + "paused_bg_text.dds")
def paused_bg_text(w, h, name):
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 24, 14, w - 24, h - 14, 5)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    t.over("#111211", cov(t, d) * 0.94)
    return t.over(STEEL, line(t, d + 1, 2) * (0.14 + 0.6 * smooth(0.4, 1, facing_up(d))))


@tex(HUD + "ui_paus_frame.dds")
def ui_paus_frame(w, h, name):
    """While the clock stands still: light creeps up from the two lower corners, the only ones where no
    bar stands. It fades out along both edges and never closes to a frame."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    x, y = np.minimum(x, w - x), h - y
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = rgb(LAMP)
    foot = line(Tex(1, 1), y - 5, 3) * (x > 3.5) * np.exp(-np.square(x / 330))
    wall = line(Tex(1, 1), x - 5, 3) * (y > 3.5) * np.exp(-np.square(y / 200))
    out[..., 3] = np.maximum(np.maximum(foot, wall) * 0.70, 0.10 * np.exp(-np.hypot(x / 190, y / 130)))
    return out


# --- situations: lamps that hang from the top of the screen -----------------------------------------
@tex("current_situations/current_situation_button.dds", "current_situations/current_situation_button_unread.dds")
def current_situation_button(w, h, name):
    """Unread: the ring of small lamps round the sign is lit. The middle stays dark for the number."""
    t = Tex(w, h, ss=2)
    c, on = w / 2, "unread" in name
    t.over(PITCH, line(t, t.x - c, 5) * cov(t, t.y - 20))
    d = circle(t.x, t.y, c, c, 55)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    if on:
        t.over(LAMP, 0.25 * np.exp(-np.square(np.maximum(d - 5, 0) / 8)))
    disc(t, c, c, 55, "#2C2D2C", "#0D0E0D", 0.0)
    a = 2 * np.pi * (np.arange(18) + 0.5) / 18
    bulbs = [(x, y, 3.4) for x, y in zip(c + 47 * np.cos(a), c + 47 * np.sin(a))]
    if on:
        t.over(LAMP, cov(t, d) * 0.30 * np.exp(-np.square((d + 8) / 7)))
        halo(t, bulbs, 3.4, 0.30)
        return lamps(t, bulbs, 3.4)
    return lamps(t, bulbs, 3.0, 1.0, "#080908")


@tex("current_situations/current_situation_button_frame.dds")
def current_situation_button_frame(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 57)
    t.over("#0C0D0C", line(t, d, 8))
    return ring(t, d - 2.6, 2.8, 0.80, 0.22)


@tex("current_situations/icon_situation_unread.dds")
def icon_situation_unread(w, h, name):
    """Something new: an amber lamp. Black print, readable at 20 pixels."""
    t = Tex(w, h, ss=4)
    d = circle(t.x, t.y, 25, 25, 21)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 2)))
    t.over("#0C0D0C", cov(t, d))
    ring(t, d + 1, 2, 0.60, 0.25)
    b = d + 4
    t.over(AMBER, cov(t, b) * 0.88)
    t.over("#FFE2A6", cov(t, b) * np.exp(-np.square(np.hypot(t.x - 25, t.y - 17) / 11)) * 0.8)
    sign = np.minimum(round_box(t.x, t.y, 22, 13, 28, 28, 1.5), round_box(t.x, t.y, 22, 31, 28, 37, 1.5))
    return t.over("#120C04", cov(t, sign))


# --- outliner -------------------------------------------------------------------------------------
@tex("outliner/pinned_icon.dds", "outliner/unpinned_icon.dds")
def pinned_icon(w, h, name):
    """Pinned is the normal state of whatever stands in the list: a lamp that only just glows.
    Unpinned: an empty socket."""
    t = Tex(w, h, ss=4)
    if "unpinned" in name:
        ring(t, circle(t.x, t.y, 23, 23, 10), 2.4, 0.80, 0.55)
        return t.under("#0A0B0A", 0.55 * cov(t, circle(t.x, t.y, 23, 23, 12)))
    return bulb(t, 23, 23, 8.5, 0.46, shine=0.0)


def war_sign(t, x, y, size, ink=SIGN):
    """The crossed rifles that mean war on every other sign too."""
    d = rifles(Pen((t.x - x) * 100 / size + 50, (t.y - y) * 100 / size + 50)) * size / 100
    return glyph(t, d, ink)


@tex("outliner/war_button_icon.dds")
def war_button_icon(w, h, name):
    """A war, or a treaty that was forced on somebody: a red lamp burns."""
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, 70, 60, 50)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    t.over("#0C0D0C", cov(t, d))
    ring(t, d + 1.5, 3, 0.65, 0.20)
    t.over(RED_LAMP, 0.25 * np.exp(-np.square((d + 9) / 6)) * cov(t, d + 3))
    t.over(RED_LAMP, line(t, d + 9, 5) * 0.92)
    return war_sign(t, 70, 60, 74)


@tex("outliner/war_button_icon_outliner.dds")
def war_button_icon_outliner(w, h, name):
    """The same lamp over a plate on which the game lays both flags and the two war scores."""
    t = Tex(w, h, ss=2)
    d = np.minimum(circle(t.x, t.y, 116, 52, 46), cut_box(t.x, t.y, 14, 62, 218, 160, 14, "br bl"))
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    t.over("#121312", cov(t, d))
    t.over(STEEL, line(t, d + 1, 2) * (0.22 + 0.40 * smooth(0.5, 1, facing_up(d))))
    up = smooth(66, 54, t.y)
    b = circle(t.x, t.y, 116, 52, 46)
    t.over(RED_LAMP, 0.25 * np.exp(-np.square((b + 9) / 6)) * cov(t, b + 3) * up)
    t.over(RED_LAMP, line(t, b + 9, 5) * 0.92 * up)
    war_sign(t, 116, 42, 50)
    return t.over(STEEL, line(t, t.x - 116, 2) * cov(t, np.abs(t.y - 111) - 36) * 0.24)


@tex("outliner/diplo_play_dec_outliner.dds")
def diplo_play_dec_outliner(w, h, name):
    """Behind the picture of a crisis in which the player has taken sides: the ring of lamps burns."""
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, 121, 70, 68)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over("#0C0D0C", cov(t, d))
    a = np.radians(np.linspace(196, 344, 13))
    bulbs = [(x, y, 3.2) for x, y in zip(121 + 62 * np.cos(a), 70 + 62 * np.sin(a))]
    halo(t, bulbs, 3.2)
    return ring(lamps(t, bulbs, 3.2), d + 1, 2, 0.55, 0.12)


# --- steam engine of the old clock ------------------------------------------------------------------
tex(HUD + "play_pause_lever_mask.dds", HUD + "play_pause_lever_mask_shadow.dds", HUD + "speedometer_steam.dds",
    HUD + "speedometer_cogwheel_mask.dds")(nothing)


@tex(HUD + "speedometer_cog_01.dds", HUD + "speedometer_cog_02.dds", HUD + "speedometer_cogwheel_texture.dds")
def cog_color(w, h, name):
    return Tex(w, h, LAMP)


@tex(HUD + "speedometer_cog_alpha.dds", HUD + "speedometer_cog_alpha_small.dds")
def cog_mask(w, h, name):
    """The turning cogwheels of the loading screen become a turning ring of lamps."""
    t = Tex(w, h, ss=2)
    if "small" in name:
        return t
    for i in range(12):
        a = 2 * np.pi * i / 12
        t.over("#FFFFFF", cov(t, circle(t.x, t.y, w / 2 + 29 * np.cos(a), h / 2 + 29 * np.sin(a), 4)) * (0.15 + 0.85 * i / 11))
    return t
