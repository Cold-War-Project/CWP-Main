"""War and the ways around it: the popup that says it has begun, the alarm beacons at the edge of the
table, the pictures of a crisis, and the paper on which states come to terms.

The popup moves (popups.gui, war_started): the plate behind the title grows, then one after the other
two guns, two flags and a helmet fall into place from far away, and smoke drifts over the window. Here
the plate carries red lamps, the guns are the beams of a beacon, the flags two missiles that take off,
the helmet the beacon itself, and the smoke is its light. Left and right are one texture, mirrored.

Coordinates are texture pixels, two per pixel of a 1080p screen.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from base import (BAIZE, CORE, EAST, LAMP, PITCH, SIGN, STEEL, bulb, cov, facing_up, felt, line,
                  nothing, ring, seat)
from build import tex
from paint import Tex, box, circle, clip, ellipse, fbm, polygon, polyline, rgb, round_box, segment, smooth
from signs import SIGNS, Pen, join, less

WAR, PLAYS = "war/", "diplomatic_plays/"
FIRE, BLOOD = "#FF7A5C", "#7E120B"  # red light where it is strong, and where it fades


# --- the beacon -------------------------------------------------------------------------------------
def beacon(t, x, foot, r, post, power=1.0):
    """Alarm beacon: black foot and post, a collar of steel, and a bell of red glass with its lamp lit.
    r: half the width of the glass, post: how high it stands. Returns where the lamp is."""
    top = foot - post - 2.25 * r
    lamp = foot - post - 1.0 * r
    metal = lambda d, light: (t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 4))), t.over(light, cov(t, d)))
    side = clip(1 - np.abs(t.x - x + r * 0.10) / (r * 0.55))[..., None]
    metal(box(t.x, t.y, x - r * 0.42, foot - post, x + r * 0.42, foot + 9), rgb("#0E0F0E") * (1 - side) + rgb("#55544F") * side)
    plate = box(t.x, t.y, x - r * 1.25, foot - r * 0.42, x + r * 1.25, foot + 9)
    metal(plate, "#191A19")
    t.over(STEEL, line(t, plate + 1.2, 2.4) * smooth(0.6, 1.0, facing_up(plate)) * 0.7)
    glass = join(circle(t.x, t.y, x, top + r, r), box(t.x, t.y, x - r, top + r, x + r, foot - post))
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(glass, 0) / 3)))
    far = np.hypot((t.x - x) / 0.95, (t.y - lamp) / 1.35) / r
    k = smooth(0.0, 1.05, far)[..., None]
    red = rgb("#FF4A32") * (1 - k) + rgb("#A1170E") * k
    red = red * (1 - 0.55 * smooth(0.62, 1.0, np.abs(t.x - x) / r))[..., None]  # the glass bends away
    rib = 0.5 + 0.5 * np.cos((t.y - top) * 2 * np.pi / (r * 0.30))
    t.over(red * (0.80 + 0.20 * rib * (t.y > top + r * 0.7) + 0.20 * (t.y <= top + r * 0.7))[..., None], cov(t, glass))
    t.over(FIRE, cov(t, glass) * np.exp(-np.square(far / 0.62)) * 0.9 * power)
    t.over(CORE, cov(t, glass) * np.exp(-np.square(np.hypot((t.x - x) / 0.8, (t.y - lamp) / 1.5) / (r * 0.36))) * power)
    t.over(LAMP, line(t, circle(t.x, t.y, x, top + r, r * 0.76), r * 0.10) * smooth(0.55, 0.95, (top + r - t.y) / r) * 0.75)
    collar = round_box(t.x, t.y, x - r * 1.16, foot - post - r * 0.16, x + r * 1.16, foot - post + r * 0.22, 2)
    metal(collar, "#22231F")
    t.over(STEEL, line(t, collar + 1.1, 2.2) * (0.15 + 0.65 * smooth(0.5, 1.0, facing_up(collar))))
    return x, lamp


def shine(t, x, y, reach, power, color=EAST):
    """Red light in the air round a lamp."""
    d = np.hypot(t.x - x, t.y - y) / reach
    return t.over(color, power * (0.62 * np.exp(-np.square(d * 1.9)) + 0.38 * np.exp(-d * 3.2)) * smooth(1.0, 0.72, d))


# --- the popup ----------------------------------------------------------------------------------------
@tex(WAR + "war_popup_header_bg.dds")
def alarm_plate(w, h, name):
    """Black steel that rises behind the title, with a row of red lamps under its edge."""
    t = Tex(w, h, ss=2)
    r = 1946.0
    d = np.hypot(t.x - w / 2, t.y - 10 - r) - r
    t.over("#000000", 0.65 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over("#111211", cov(t, d))
    near = np.abs(t.x - w / 2) / 620
    t.over(BLOOD, cov(t, d) * 0.85 * np.exp(-np.square(near / 0.42)))
    for depth, wide, bright in ((1.4, 2.8, 0.75), (34, 2.0, 0.26)):
        t.over(STEEL, line(t, d + depth, wide) * bright * (1 - 0.6 * near ** 2))
    a = np.arange(-13, 14) * 44.0
    bulbs = [(w / 2 + v, 10 + 18 + r - np.sqrt(r * r - v * v), abs(v)) for v in a]
    soft, core = np.zeros(t.a.shape, np.float32), np.zeros(t.a.shape, np.float32)
    for x, y, far in bulbs:
        q = ellipse(t.x, t.y, x, y, 7.0, 4.4)
        on = 1 - 0.75 * smooth(380, 600, far)
        core = np.maximum(core, cov(t, q) * on)
        soft = np.maximum(soft, np.exp(-np.square(np.maximum(q, 0) / 9)) * on)
    t.over(EAST, soft * cov(t, d) * 0.75)
    return t.over("#FFB7A2", core)


# The parts of the crest, in screen pixels from the middle of the plate's foot: the lamp of the beacon stands
# 52 above it. The window hides what lies less than 8 above the foot.
LAMP_UP = 52


@tex(WAR + "war_popup_header_animation_helmet.dds")
def alarm_beacon(w, h, name):
    """The crest: the beacon. Shown at 0.45 of its size."""
    t = Tex(w, h, ss=2)
    y = h - (LAMP_UP - 10.7) / 0.45
    shine(t, w / 2, y, 75, 1.0)
    beacon(t, w / 2, y + 58 + 50, 58, 50)
    return t


@tex(WAR + "war_popup_header_animation_gun.dds")
def beam(w, h, name):
    """The beam of the beacon, seen from the side: it leaves the lamp narrow and widens in the haze."""
    t = Tex(w, h)
    x, y = 385, 2 * (58 - LAMP_UP) + 6
    dx, dy = x - t.x, t.y - y
    far = np.hypot(dx, dy)
    turn = np.degrees(np.arctan2(dy, np.maximum(dx, 1e-3)))
    haze = 0.9 + 0.5 * (fbm(w, h, 70, 8, 3, (3.0, 0.8)) - 0.5)
    v = np.exp(-np.square((turn - 5.0) / 5.6)) + 0.45 * np.exp(-np.square((turn - 21) / 5))
    v = v * (dx > 0) * np.exp(-far / 330) * smooth(384, 230, far) * smooth(0, 14, t.y) * haze
    t.over(EAST, clip(v * 1.0))
    core = np.exp(-np.square((turn - 4.5) / 2.2)) * (dx > 0) * np.exp(-far / 120)
    return t.over("#FFC4B2", clip(core * 0.85))


@tex(WAR + "war_popup_header_animation_flag.dds")
def missile(w, h, name):
    """A missile that has just left: its track starts steep, bends over and glows where the engine burns."""
    t = Tex(w, h, ss=2)
    shine(t, 2 * 117, 2 * (96 - LAMP_UP), 86, 0.75)  # more light round the beacon, which has no room for it
    u = np.linspace(0, 1, 70)
    px, py = 186 + (66 - 186) * u ** 1.55, 190 + (52 - 190) * u
    trail, best = np.full(t.a.shape, 1e9, np.float32), np.zeros(t.a.shape, np.float32)
    for a in range(len(u) - 1):
        d = segment(t.x, t.y, px[a], py[a], px[a + 1], py[a + 1])
        best = np.where(d < trail, u[a], best)
        trail = np.minimum(trail, d)
    width = 3.5 + 12 * (1 - best) ** 0.9
    puff = 0.85 + 0.9 * (fbm(t.x.shape[1], t.x.shape[0], 34, 5, 4) - 0.5)
    t.over("#120C0B", np.exp(-np.square(trail / (width * 1.5))) * 0.55)
    t.over("#D9CFC4", np.exp(-np.square(trail / width)) * (0.42 + 0.50 * best ** 2) * puff)
    t.over(EAST, np.exp(-np.square(trail / (width * 1.1))) * 0.50 * best ** 2)
    t.over(FIRE, np.exp(-np.square(trail / 3.6)) * best ** 5)
    x, y = px[-1], py[-1]
    a = np.arctan2(py[-1] - py[-4], px[-1] - px[-4])
    t.over(EAST, 0.85 * np.exp(-np.square(np.hypot(t.x - x, t.y - y) / 19)))
    t.over(CORE, np.exp(-np.square(np.hypot(t.x - x, t.y - y) / 7.5)))
    f = ((t.x - x) * np.cos(a) + (t.y - y) * np.sin(a), -(t.x - x) * np.sin(a) + (t.y - y) * np.cos(a))
    body = polygon(f[0], f[1], [(4, -6.5), (36, -6.5), (47, -4), (57, 0), (47, 4), (36, 6.5), (4, 6.5)])
    fins = polygon(f[0], f[1], [(1, -14), (15, -6), (15, 6), (1, 14), (5, 0)])
    d = join(body, fins)
    t.over("#000000", 0.65 * np.exp(-np.square(np.maximum(d, 0) / 3.5)))
    t.over(rgb(SIGN) * (0.58 + 0.42 * smooth(-5, 6, f[1]))[..., None], cov(t, d))  # lit from above
    return t.over("#1A1A19", cov(t, np.maximum(d, np.abs(f[0] - 31) - 1.6)) * 0.8)


@tex(WAR + "war_popup_smoke_mask_01.dds")
def light_wave(w, h, name):
    """Two of these pass over each other across the red light, so it wells up and runs out to the sides."""
    d = np.hypot(*(np.mgrid[:h, :w] - 349.5)) / 349
    a = smooth(1.0, 0.30, d + 0.22 * (fbm(w, h, 240, 24, 3) - 0.5))
    return np.dstack([np.ones((h, w, 3), np.float32), a * smooth(1.0, 0.93, d)])


@tex(WAR + "war_popup_smoke.dds")
def red_light(w, h, name):
    """The haze of the room in the light of the beacon. It passes over the text, so it stays thin."""
    d = np.hypot(*(np.mgrid[:h, :w] - 349.5)) / 349
    a = smooth(1.0, 0.15, d) * (0.85 + 0.5 * (fbm(w, h, 260, 14, 3) - 0.5))
    return np.dstack([np.ones((h, w, 3), np.float32) * rgb("#B51E12"), clip(a) * 0.55]).astype(np.float32)


@tex(WAR + "war_popup_smoke_black.dds")
def red_light_on_the_map(w, h, name):
    """The same round the edge of the table, in the two seconds in which its beacons go on."""
    p = red_light(w, h, name)
    p[..., :3] = rgb("#9A160D")
    return p


# --- the edge of the table ------------------------------------------------------------------------------
# The game shows these behind the table edge (main_hud/lens_toolbar_bg), one after the other. Two beacons
# stand in the places of the soldiers; behind them, half a second later, their light in place of the flags.
# x of the middle of each picture on the screen, seen from the middle of the table:
PLACE = {"soldier_left": -220, "soldier_right": 225, "flag": -265, "flag_right": 265}
AT, RISE = 251, 45  # the beacons stand here; height of their lamps over the edge of the screen


@tex(WAR + "lens_war_indicator_soldier_left.dds", WAR + "lens_war_indicator_soldier_right.dds")
def table_beacon(w, h, name):
    key = name[len(WAR + "lens_war_indicator_"):-4]
    t = Tex(w, h, ss=2)
    x = w / 2 + 2 * (np.sign(PLACE[key]) * AT - PLACE[key])
    beacon(t, x, h - 2, 25, 2 * RISE - 2 - 25)
    return t


@tex(WAR + "lens_war_indicator_flag.dds", WAR + "lens_war_indicator_flag_right.dds")
def table_light(w, h, name):
    """Red light round the beacon and along the rim of the table, brightest next to the lamp."""
    side = -1 if name.endswith("flag.dds") else 1
    t = Tex(w, h)
    x = w / 2 + 2 * side * (AT - 265)
    y = h - 2 * RISE
    shine(t, x, y, 108, 1.0)
    # outline of the table edge as its texture has it, from the end to the middle
    rim = [(8, 109), (16, 85), (24, 72), (32, 63), (40, 55), (48, 49), (56, 44), (64, 40), (72, 36), (88, 30), (104, 24), (124, 19)]
    rim = [(w / 2 + 2 * side * (230 - bx / 2 - 265), h - 160 + by) for bx, by in rim]
    d = polyline(t.x, t.y, rim)
    near = np.exp(-np.hypot(t.x - x, t.y - y) / 70)
    t.over(EAST, np.exp(-np.square(d / 7)) * clip(near * 2.2) * 0.8)
    return t.over(FIRE, np.exp(-np.square(d / 2.6)) * clip(near * 2.4))


tex(*(WAR + f"lens_war_indicator_{k}.dds" for k in ("horse", "drums", "cannon", "cannon_balls")))(nothing)


# --- the three phases of a crisis -------------------------------------------------------------------------
# Round pictures of 200 pixels, mostly shown at 40 to 56: one thing in the light of one lamp.
def porthole(t, w, h):
    """Round, darker towards the edge."""
    d = circle(t.x, t.y, w / 2, h / 2, 197)
    t.shade(1 - 0.75 * smooth(-60, 0, d))
    return t.cut(cov(t, d))


def lamplight(t, x, y, half, spread, reach, power):
    """A lamp under the ceiling and the cone in which its light falls."""
    dy = t.y - y
    wide = half + spread * np.maximum(dy, 0)
    v = smooth(wide * 1.06, wide * 0.72, np.abs(t.x - x)) * np.exp(-np.maximum(dy, 0) / reach) * smooth(-2, 6, dy)
    t.over(LAMP, v * power)
    t.over(LAMP, 0.35 * np.exp(-np.square(np.maximum(ellipse(t.x, t.y, x, y, half, half * 0.24), 0) / 14)))
    return t.over(CORE, cov(t, ellipse(t.x, t.y, x, y, half, half * 0.24)))


def solid(t, d, y0, y1, bright=0.95, dark=0.42, color=SIGN, shadow=9.0):
    """An ivory thing in light from above: bright on top, darker further down, its upper edges lit."""
    t.over("#000000", 0.8 * np.exp(-np.square(np.maximum(d, 0) / shadow)))
    k = bright + (dark - bright) * smooth(y0, y1, t.y)
    t.over(rgb(color) * k[..., None], cov(t, d))
    f = facing_up(d)
    t.over(CORE, line(t, d + 2.2, 4.4) * smooth(0.6, 1.0, f) * 0.8)
    return t.over("#000000", line(t, d + 2.5, 5) * smooth(0.45, 0.0, f) * 0.35)


def cloth(t, x, y, rx, ry, power=1.0):
    """A round table with green baize, seen at a low angle."""
    d = ellipse(t.x, t.y, x, y, rx, ry)
    t.over("#000000", cov(t, ellipse(t.x, t.y, x, y + 9, rx + 5, ry + 5)))
    t.over(STEEL, line(t, ellipse(t.x, t.y, x, y + 4, rx + 4, ry + 4), 3) * 0.35)
    near = np.exp(-np.square(np.hypot((t.x - x) / rx, (t.y - y) / ry) / 0.85))
    nap = 1 + 0.6 * (np.kron(felt(t.w, t.h), np.ones((t.ss, t.ss), np.float32)) - 0.5)
    return t.over(rgb("#2E6A4A") * (power * (0.25 + 0.75 * near) * nap)[..., None], cov(t, d))


@tex(PLAYS + "phase_opening_moves_small.dds")
def telephone(w, h, name):
    """Somebody has picked up a telephone."""
    t = Tex(w, h, PITCH, ss=2)
    lamplight(t, 200, 40, 34, 0.50, 210, 0.36)
    cloth(t, 200, 312, 168, 50)
    s = 2.35
    p = Pen((t.x - 200) / s + 50, (t.y - 318) / s + 92)
    t.over("#000000", 0.75 * np.exp(-np.square(np.maximum(ellipse(t.x, t.y, 200, 318, 100, 12), 0) / 9)))
    body = p.poly((37, 44), (63, 44), (88, 74), (90, 92), (10, 92), (12, 74), r=2) * s
    solid(t, join(body, p.rect(30, 34, 38, 50, 2) * s, p.rect(62, 34, 70, 50, 2) * s), 200, 318, 0.86, 0.36)
    dial = p.disc(50, 71, 16.5) * s
    t.over("#0C0D0C", cov(t, dial))
    a = np.radians(np.arange(10) * 30 + 35)
    holes = join(*[p.disc(50 + 11.6 * np.sin(k), 71 - 11.6 * np.cos(k), 2.3) for k in a]) * s
    t.over(SIGN, cov(t, holes) * 0.85)
    t.over(SIGN, cov(t, p.disc(50, 71, 6.2) * s) * 0.80)
    solid(t, join(p.bow(50, 82, 62, 15, -41, 41), p.rect(2, 30, 27, 48, 6), p.rect(73, 30, 98, 48, 6)) * s, 118, 215, 1.0, 0.60)
    return porthole(t, w, h)


@tex(PLAYS + "phase_diplomatic_maneuvers_small.dds")
def two_chairs(w, h, name):
    """Two chairs face each other across a table, and the paper between them is still blank."""
    t = Tex(w, h, PITCH, ss=2)
    lamplight(t, 200, 40, 34, 0.62, 230, 0.38)
    floor = np.hypot((t.x - 200) / 185, (t.y - 330) / 40)
    t.over(LAMP, 0.26 * smooth(1.0, 0.2, floor))
    t.over("#000000", 0.6 * smooth(1.0, 0.4, np.hypot((t.x - 200) / 150, (t.y - 334) / 12)))
    solid(t, join(box(t.x, t.y, 192, 236, 208, 326), polygon(t.x, t.y, [(192, 318), (208, 318), (236, 334), (164, 334)])), 230, 334, 0.55, 0.30)
    for side in (-1, 1):
        x = 200 + side * (t.x - 200)
        back = polygon(x, t.y, [(48, 122), (66, 118), (84, 240), (66, 244)]) - 3
        seat = round_box(x, t.y, 66, 232, 142, 254, 7)
        legs = join(polyline(x, t.y, [(76, 250), (62, 334)]), polyline(x, t.y, [(132, 250), (138, 334)])) - 6
        arm = join(polyline(x, t.y, [(74, 186), (126, 186)]), polyline(x, t.y, [(126, 186), (126, 236)])) - 5
        solid(t, legs, 240, 334, 0.55, 0.32)
        solid(t, join(back, seat, arm), 118, 262, 1.0, 0.62)
    cloth(t, 200, 208, 62, 13, 1.25)
    t.over(CORE, cov(t, polygon(t.x, t.y, [(186, 202), (218, 202), (222, 212), (182, 212)])))
    return porthole(t, w, h)


@tex(PLAYS + "phase_countdown_to_war_small.dds")
def launch_key(w, h, name):
    """The key is in the lock and turned: the red lamp is on."""
    t = Tex(w, h, "#1B1C1B", ss=2)
    t.shade(0.75 + 0.6 * smooth(330, 40, t.y))
    x, y = 158, 230
    shine(t, 254, 78, 250, 0.80)
    plate = circle(t.x, t.y, x, y, 112)
    t.over("#000000", 0.8 * np.exp(-np.square(np.maximum(circle(t.x, t.y, x, y + 6, 112), 0) / 10)))
    t.over(rgb("#4A4A46") * (1.15 - 0.7 * smooth(y - 112, y + 112, t.y))[..., None], cov(t, plate))
    ring(t, plate + 3, 6, 0.9, 0.1)
    inner = circle(t.x, t.y, x, y, 70)
    t.over("#0B0C0B", cov(t, inner))
    ring(t, inner - 1.5, 5, 0.25, 0.6)
    t.over("#2A2B29", cov(t, circle(t.x, t.y, x, y, 60)))
    ring(t, circle(t.x, t.y, x, y, 58), 4, 0.7, 0.1)
    turn = np.radians(62)  # from upright, where the lamp was off
    u, v = (t.x - x) * np.sin(turn) - (t.y - y) * np.cos(turn), (t.x - x) * np.cos(turn) + (t.y - y) * np.sin(turn)
    t.over(PITCH, cov(t, box(u, v, -44, -8, 44, 8)))
    grip = lambda q, e: less(join(box(q, e, -30, -11, 40, 11), round_box(q, e, 26, -26, 50, 26, 5), circle(q, e, 92, 0, 54)), round_box(q, e, 88, -20, 122, 20, 14))
    low = grip((t.x - x) * np.sin(turn) - (t.y - 20 - y) * np.cos(turn), (t.x - x) * np.cos(turn) + (t.y - 20 - y) * np.sin(turn))
    t.over("#000000", 0.75 * np.exp(-np.square(np.maximum(low, 0) / 8)))
    solid(t, grip(u, v), y - 130, y + 30, 1.0, 0.72, shadow=6.0)
    bulb(t, 254, 78, 27, 1.0, EAST, "#FFD9CC", 0.6, 0.6)
    return porthole(t, w, h)


# --- treaties -----------------------------------------------------------------------------------------------
TREATY, SEALS = "diplomatic_treaties/", "diplomatic_treaties/seal_and_signature_cultures/diplomatic_treaties_seal_and_signature_"
BLACK, BLUE_INK, VIOLET, RED_INK = "#191816", "#1D2A4A", "#4B3A78", "#9C2419"


def drape(t, x, y, side, k):
    """A flag on a leaning pole: the cloth hangs in folds, and the light falls on it from above."""
    pole = segment(t.x, t.y, x, y, x + side * 74 * k, y - 170 * k) - 3.2
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(pole, 0) / 4)))
    t.over(STEEL, cov(t, pole) * 0.8)
    top = np.array([x + side * 70 * k, y - 160 * k])
    foot = np.array([x + side * 34 * k, y - 78 * k])
    u = clip((t.x * side - top[0] * side) / (-104 * k), 0, 1.6)  # 0 at the pole, 1 at the free end
    low = top[1] + 104 * k + 24 * k * np.sin(u * 5.2 + 0.4) * u
    high = top[1] + 8 * k + 34 * k * u ** 1.4 + 6 * k * np.sin(u * 7)
    rod = x * side + (y - t.y) * 74 / 170 - t.x * side  # past the pole
    d = np.maximum(np.maximum(t.y - low, high - t.y), np.maximum(-rod, (top[0] - 104 * k * side) * side - t.x * side - 7 * k * np.sin(t.y / (13 * k))))
    d = np.maximum(d, (t.y - foot[1] - 40 * k) - 90 * u * k)
    fold = 0.5 + 0.5 * np.sin(u * 15 + (t.y - top[1]) / (46 * k) + 0.6)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over(rgb(SIGN) * ((0.26 + 0.62 * fold) * (1.06 - 0.45 * clip((t.y - top[1]) / (130 * k))))[..., None], cov(t, d))
    t.over(LAMP, cov(t, circle(t.x, t.y, x + side * 75 * k, y - 173 * k, 5.5)))


def microphone(t, x, foot, height):
    """Table microphone on a stand."""
    y = foot - height
    solid(t, join(box(t.x, t.y, x - 2.6, y + 20, x + 2.6, foot), round_box(t.x, t.y, x - 22, foot - 7, x + 22, foot + 6, 5)), y, foot, 0.7, 0.4, shadow=5)
    head = round_box(t.x, t.y, x - 13, y - 22, x + 13, y + 24, 12)
    solid(t, head, y - 22, y + 24, 1.0, 0.55, shadow=5)
    t.over("#0D0D0C", cov(t, head + 4) * (np.abs((t.y - y) % 7.5 - 3.7) < 1.5) * 0.9)


@tex(TREATY + "diplomatic_treaties_header_bg.dds")
def conference(w, h, name):
    """Over the draft of a treaty: the conference table with flags and microphones. The round sign of the
    window covers the middle and its arch what lies below."""
    t = Tex(w, h, ss=2)
    r = 1600.0
    d = np.hypot(t.x - w / 2, t.y - 78 - r) - r
    t.over("#000000", 0.65 * np.exp(-np.square(np.maximum(d, 0) / 6)))
    t.over("#111211", cov(t, d))
    near = np.abs(t.x - w / 2) / 560
    t.over(BAIZE, cov(t, d + 13) * (1 - 0.6 * near))
    t.over("#2E6A4A", cov(t, d + 13) * 0.55 * np.exp(-np.square(near / 0.5)))
    for depth, wide, bright in ((1.5, 3.0, 0.75), (13, 2.0, 0.25)):
        t.over(STEEL, line(t, d + depth, wide) * bright * (1 - 0.6 * near ** 2))
    for side in (-1, 1):
        drape(t, w / 2 + side * 330, 172, side, 0.95)
        for far, tall in ((120, 66), (215, 58)):
            microphone(t, w / 2 + side * far, 112 + far * far / 3200, tall)
    return t.cut(smooth(0, 60, t.x) * smooth(w, w - 60, t.x))


@tex(TREATY + "diplomatic_treaties_flagpole.dds")
def rail(w, h, name):
    """The steel rail from which the lists of articles hang. The tip is on the left, the right one is mirrored."""
    t = Tex(w, h, ss=2)
    y = h / 2
    d = join(box(t.x, t.y, 24, y - 3.6, w - 2, y + 3.6), circle(t.x, t.y, 17, y, 8.4), box(t.x, t.y, 27, y - 6.4, 35, y + 6.4))
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    v = np.exp(-np.square((t.y - y + 1.6) / 2.4))
    return t.over(rgb("#2B2C2A") * (1 - v[..., None]) + rgb("#C9C6BC") * v[..., None], cov(t, d))


@tex(TREATY + "diplomatic_treaties_decorative_frame.dds")
def ruled_frame(w, h, name):
    """Printed frame of a form: one heavy and one fine line."""
    t = Tex(w, h, ss=2)
    d = box(t.x, t.y, 3, 3, w - 3, h - 3)
    t.over(BLACK, line(t, d + 1.5, 3.0) * 0.60)
    return t.over(BLACK, line(t, d + 8, 1.6) * 0.42)


def guilloche(w, h, ink, power):
    """The fine waves printed under state papers against forgery. Black print and ink lie on it."""
    t = Tex(w, h)
    m = np.zeros((h, w), np.float32)
    for k in range(26):
        f = (k - 12.5) / 12.5
        wave = h * 0.56 + f * (46 + 40 * np.cos(t.x / w * 4 * np.pi)) + 16 * np.sin(t.x / 54 + f * 2.2)
        slope = np.gradient(wave, axis=1)
        m = np.maximum(m, clip(1.35 - np.abs(t.y - wave) / np.sqrt(1 + slope * slope)))
    t.over(ink, m * power * smooth(0, 90, t.y) * smooth(0, 120, t.x) * smooth(w, w - 120, t.x))
    return t


@tex(TREATY + "diplomatic_treaties_bg.dds")
def treaty_ground(w, h, name):
    return guilloche(w, h, "#2F6A58", 0.40)


@tex(TREATY + "diplomatic_treaties_war_rep_bg.dds")
def dictated_ground(w, h, name):
    """Terms that were forced on the loser: printed in red, with the barred edge of an urgent paper."""
    t = guilloche(w, h, RED_INK, 0.40)
    bars = clip(((t.x + t.y) % 44 - 22) / 1.2 + 0.5) * clip((44 - (t.x + t.y) % 44) / 1.2)
    return t.over(RED_INK, bars * clip(t.y - (h - 15)) * 0.62)


def pen(t, strokes, ink, power=0.9):
    """Strokes of a pen: lists of points x, y, width."""
    s = 4
    im = Image.new("L", (t.w * s, t.h * s))
    draw = ImageDraw.Draw(im)
    for p in strokes:
        for (x0, y0, a), (x1, y1, b) in zip(p[:-1], p[1:]):
            r = (a + b) / 4 * s
            draw.line([x0 * s, y0 * s, x1 * s, y1 * s], 255, max(1, round(2 * r)))
            draw.ellipse([x1 * s - r, y1 * s - r, x1 * s + r, y1 * s + r], 255)
    m = np.asarray(im.resize((t.w * t.ss, t.h * t.ss), Image.BOX), np.float32) / 255
    return t.over(ink, m * power)


def signature(seed, hand="round", x0=122, x1=300, base=88):
    """An unreadable hand: loops of changing height on a slant, thick when the pen goes down."""
    r = np.random.default_rng(seed)
    n = {"round": 9, "tall": 7, "flat": 6, "angular": 8, "hung": 9}[hand]
    tall = r.choice({"round": [11, 13, 15, 34, -20], "tall": [15, 22, 46, 52, -26], "flat": [6, 8, 10, 40], "angular": [14, 20, 32, -16],
                     "hung": [16, 20, 24]}[hand], n).astype(float)
    tall[0] = {"flat": 14}.get(hand, 54)
    u = np.linspace(0, n, 60 * n)
    k = np.minimum(u.astype(int), n - 1)
    turn = 2 * np.pi * (u - k)
    lift = tall[k] * (0.5 - 0.5 * np.cos(turn))
    if hand == "angular":
        lift = tall[k] * np.abs(((u - k) * 2 + 1) % 2 - 1)
        lift = ndimage.gaussian_filter1d(lift, 2.5)
    loop = {"round": 8.0, "tall": 9.5, "flat": 13.0, "angular": 1.5, "hung": 9.0}[hand] * np.where(k == 0, 1.7, 1.0)
    gap = (x1 - x0 - 34) / n
    x = x0 + 10 + u * gap - loop * np.sin(turn)
    y = base - lift + 2.5 * np.sin(u * 1.3)
    if hand == "hung":
        y = base - 34 + lift
    x = x + (base - y) * (0.42 if hand != "hung" else 0.05)
    if hand == "flat":
        x = x0 + x1 - x
    down = np.gradient(y)
    wide = 2.5 + 2.0 * clip(down / 2.2)
    out = [np.stack([x, y, wide], 1)]
    v = np.linspace(0, 1, 40)
    if hand == "hung":
        out.append(np.stack([x0 + 4 + (x1 - x0 - 12) * v, base - 36 + 0 * v, 4.0 + 0 * v], 1))
    else:  # a line back under the name
        s = -1 if hand != "flat" else 1
        a, b = x[-1], (x0 + 26 if s < 0 else x1 - 20)
        out.append(np.stack([a + (b - a) * v, y[-1] + 13 * np.sin(v * np.pi * 0.62) - 4 * v, 2.2 + 1.8 * np.sin(v * np.pi)], 1))
    if hand == "flat":
        for i in range(3):
            q = r.uniform(x0 + 20, x1 - 24)
            out.append(np.array([[q, base + 9 - 38 * (i % 2), 5.0], [q + 1.5, base + 9.5 - 38 * (i % 2), 5.0]]))
    return out


def printed(t, d, ink, seed):
    """A stamp in ink: thinner where the rubber didn't touch the paper."""
    worn = np.kron(fbm(t.w, t.h, 26, seed, 4), np.ones((t.ss, t.ss), np.float32))
    side = 0.5 + 0.5 * np.sin((t.x + t.y * 0.6) / 46 + seed)
    return t.over(ink, cov(t, d) * (0.50 + 0.36 * side) * smooth(0.12, 0.36, worn))


def wheel(p):
    a = np.radians(np.arange(12) * 30)
    return join(p.ring(50, 50, 42, 9), p.disc(50, 50, 12), *[p.line((50, 50), (50 + 40 * np.sin(k), 50 - 40 * np.cos(k)), w=5) for k in a])


def crescent(p):
    return less(p.disc(48, 50, 42), p.disc(62, 50, 34))


def crescent_star(p):
    return join(less(p.disc(42, 50, 40), p.disc(55, 50, 32)), SIGNS["star"](p.at(72, 50, 0.44)) * 0.44)


def meander(p, seed):
    """A square seal as they are cut in East Asia. The bars are only bars."""
    r = np.random.default_rng(seed)
    d = np.abs(p.rect(4, 4, 96, 96, 3)) - 4.5
    for x, y in ((14, 14), (54, 14), (14, 54), (54, 54)):
        a = r.integers(0, 3)
        d = join(d, *[p.rect(x, y + k * 13.5, x + 32, y + k * 13.5 + 5.5) for k in range(3)])
        d = join(d, p.rect(x + (0, 13, 26)[a], y, x + (0, 13, 26)[a] + 6, y + 32), p.rect(x + (26, 0, 13)[a], y + 13, x + (26, 0, 13)[a] + 6, y + 32))
    return d


STAMPS = {  # ink of the stamp, what is on it, how far it is turned, hand of the signature, seed
    "default": (VIOLET, "globe", -9, "round", 3), "african": (BLACK, "shield", 7, "round", 21), "austrian": (BLUE_INK, "eagle", -6, "tall", 5),
    "french": (BLUE_INK, "laurels", 10, "round", 8), "iberia": (RED_INK, "capitol", -7, "tall", 13), "indian": (VIOLET, wheel, 5, "hung", 2),
    "middle_east": ("#1F4A38", crescent, -8, "flat", 4), "ottoman": (RED_INK, crescent_star, 6, "flat", 9), "russian": (VIOLET, "star", -11, "angular", 6),
    "southeast_asian": (RED_INK, "sun", 8, "round", 17), "chinese": (RED_INK, 1, 0, "angular", 31), "japanese": (RED_INK, 2, 0, "tall", 32),
    "korean": ("#A8361C", 3, 0, "angular", 33)}


def signing_line(t):
    return t.over(BLACK, clip(1.6 - np.abs(t.y - 100)) * smooth(6, 16, t.x) * smooth(t.w - 6, t.w - 16, t.x) * 0.65)


@tex(*(SEALS + k + ".dds" for k in STAMPS), *(TREATY + f"diplomatic_treaties_seal_and_signature_{k}.dds" for k in (1, 2)))
def signed(w, h, name):
    """An inked stamp and a signature on a line. Shown at two fifths of its size."""
    key = name[len(SEALS):-4] if name.startswith(SEALS) else {"1": "default", "2": "french"}[name[-5]]
    ink, what, turn, hand, seed = STAMPS[key]
    t = signing_line(Tex(w, h, ss=2))
    field = Pen(t.x, t.y)
    if isinstance(what, int):
        printed(t, meander(field.at(62, 60, 0.96, 0), seed) * 0.96, ink, seed)
    else:
        p = field.at(62, 60, 1.0, turn)
        mark = (SIGNS[what] if isinstance(what, str) else what)(field.at(62, 60, 0.56, turn))
        mark = join(*[d for _, d in mark]) if isinstance(mark, list) else mark
        ticks = np.maximum(p.ring(50, 50, 45, 5), np.abs(np.degrees(np.arctan2(p.x - 50, 50 - p.y)) % 15 - 7.5) - 4.2)
        printed(t, join(p.ring(50, 50, 53, 5.5), p.ring(50, 50, 36.5, 3), ticks, mark * 0.56), ink, seed)
    return pen(t, signature(seed, hand), BLUE_INK if key not in ("african", "chinese", "japanese", "korean") else BLACK)


@tex(TREATY + "diplomatic_treaties_seal_and_signature_unsigned.dds")
def unsigned(w, h, name):
    return signing_line(Tex(w, h, ss=2))


# --- a dispatch comes in --------------------------------------------------------------------------------------
# topfrontend.gui: a closed envelope drops in at the top of the screen, its flap opens in six frames
# (envelope_anim), stands up behind it in six more (envelope_anim2), and the letter with the sign of the
# offer slides out. A small flag covers the lower left corner, the time that is left the lower right one.
DISPATCH = "icons/proposal_icons/"
IVORY = "#D8D0BC"


def envelope_ground(t, d, light, dark, y0, y1):
    k = light + (dark - light) * smooth(y0, y1, t.y)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 2.2)))
    return t.over(rgb(IVORY) * k[..., None], cov(t, d))


@tex(DISPATCH + "envelope_bg.dds")
def envelope_back(w, h, name):
    """Inside of the envelope, in shadow."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 5, 3, 166, 88, 2)
    return envelope_ground(t, d, 0.24, 0.40, 3, 88)


@tex(DISPATCH + "envelope_fg.dds")
def envelope_front(w, h, name):
    """Its front: two sides and the bottom fold, with the red bars of an urgent message along the foot."""
    t = Tex(w, h, ss=2)
    body = np.maximum(round_box(t.x, t.y, 5, 3, 166, 111, 2), -polygon(t.x, t.y, [(4, -10), (167, -10), (167, 4), (86, 68), (4, 4)]))
    envelope_ground(t, body, 0.86, 0.66, 5, 111)
    low = np.maximum(polygon(t.x, t.y, [(5, 111), (85.5, 50), (166, 111)]) - 1, body)
    t.over("#000000", 0.35 * np.exp(-np.square(np.maximum(low, 0) / 3)) * cov(t, body))
    t.over(rgb(IVORY) * (0.96 - 0.22 * smooth(50, 111, t.y))[..., None], cov(t, low))
    t.over(CORE, line(t, low + 1, 1.6) * smooth(0.55, 0.9, facing_up(low)) * 0.8)
    t.over(CORE, line(t, body + 1, 1.6) * smooth(0.55, 0.9, facing_up(body)) * 0.6)
    bars = (t.x + t.y) % 22
    return t.over("#B3281C", cov(t, body + 2) * clip(t.y - 99) * clip((bars - 1) * 2) * clip((12 - bars) * 2))


def flap(t, x, tip, y, bright):
    """The flap: hinge at height y, its tip at height tip."""
    d = polygon(t.x, t.y, [(x + 6, y), (x + 164, y), (x + 91, tip), (x + 79, tip)]) - 1
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 2.4)) * (np.abs(t.x - x - 85) < 84))
    t.over(rgb(IVORY) * bright, cov(t, d))
    edge = np.maximum(line(t, d + 6, 4.0) * (np.abs(t.y - y) > 7), 0)
    t.over("#B3281C", edge * 0.9 * clip(bright * 1.2))
    return t.over(CORE, line(t, d + 1, 1.4) * 0.35 * bright)


@tex(DISPATCH + "envelope_anim.dds", DISPATCH + "envelope_anim2.dds")
def envelope_opens(w, h, name):
    t = Tex(w, h, ss=2)
    second = name.endswith("2.dds")
    for i in range(6):
        if second:  # its inside, behind the envelope: it stands up
            flap(t, 170 * i, (72, 56, 37, 21, 12, 7)[i], 84, (0.34, 0.40, 0.46, 0.50, 0.53, 0.55)[i])
        else:
            flap(t, 170 * i, (83, 78, 71, 58, 40, 18)[i], 7, (1.0, 0.96, 0.90, 0.80, 0.66, 0.48)[i])
    return t


@tex(DISPATCH + "letter.dds")
def teleprint(w, h, name):
    """A message torn off the teleprinter: ragged edges at head and foot, a red corner because it is urgent."""
    t = Tex(w, h, ss=2)
    tear = lambda s: 2.2 * np.abs((t.x / 4.4 + s) % 2 - 1) + 1.5 * np.sin(t.x / 17 + s * 3)
    d = np.maximum(box(t.x, t.y, 7, 0, 153, h), np.maximum(6 + tear(0) - t.y, t.y - (h - 7) - tear(0.7)))
    envelope_ground(t, d, 1.0, 0.86, 4, h)
    t.over("#B3281C", cov(t, np.maximum(d, (t.y - 6) - (t.x - 128))) * 0.95)
    rows = clip(1.5 - np.abs((t.y - 14) % 9 - 4.5)) * (np.abs(t.y - h / 2) < 42)
    words = np.random.default_rng(4).random((14, 40)) > 0.22
    typed = words[clip(t.y / 9, 0, 13).astype(int), clip(t.x / 4.6, 0, 39).astype(int)]
    side = np.abs(t.x - 80)
    return t.over(BLACK, rows * typed * cov(t, d + 9) * smooth(44, 50, side) * (t.x + 10 < 124 + t.y) * 0.45)


@tex(DISPATCH + "timer_bg.dds")
def time_left_ground(w, h, name):
    """Twelve sockets in a ring."""
    t = Tex(w, h, ss=2)
    seat(t, 26, 26, 21.5, 0.7, "#0B0C0B")
    t.over("#3A3A37", cov(t, sockets(t, 26)))
    return t


def sockets(t, c):
    a = np.radians(np.arange(12) * 30 + 15)
    return join(*[circle(t.x, t.y, c + 14.6 * np.sin(k), c - 14.6 * np.cos(k), 2.7) for k in a])


@tex(DISPATCH + "timer.dds")
def time_left(w, h, name):
    """The lamps in them: the game cuts away the part of the ring whose time is over."""
    t = Tex(w, h, ss=2)
    d = sockets(t, 20)
    t.over(LAMP, 0.35 * np.exp(-np.square(np.maximum(d, 0) / 2.6)))
    return t.over(CORE, cov(t, d))


def stencil(t, d, ink=BLACK):
    """Black print that can also be read on a dark ground, because it has an ivory rim."""
    t.over(IVORY, cov(t, d - 3.0) * 0.95)
    return t.over(ink, cov(t, d))


@tex(*(DISPATCH + f"proposal_{k}.dds" for k in ("default", "diplomatic_demand", "sway", "sway_reverse")))
def proposal(w, h, name):
    """What the letter is about, printed on it."""
    t = Tex(w, h, ss=2)
    p = Pen(t.x, t.y)
    flat = lambda n, q: join(*[d for _, d in v]) if isinstance(v := SIGNS[n](q), list) else v
    if name.endswith("default.dds"):
        return stencil(t, flat("paper", p.at(50, 50, 0.86)) * 0.86)
    if name.endswith("demand.dds"):
        return stencil(t, flat("fist", p.at(50, 50, 0.84)) * 0.84, RED_INK)
    stencil(t, flat("rifles", p.at(50, 31, 0.60)) * 0.60)
    if "reverse" in name:
        stencil(t, flat("plus", p.at(30, 74, 0.26)) * 0.26, "#1F6A41")
    return stencil(t, flat("arrow", p.at(66 if "reverse" in name else 50, 74, 0.36)) * 0.36, "#1F4F73")


@tex(DISPATCH + "owe_obligation.dds")
def obligation(w, h, name):
    t = Tex(w, h, ss=2)
    d = SIGNS["plus"](Pen(t.x, t.y).at(22, 22, 0.32)) * 0.32
    t.over("#000000", 0.8 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    return t.over(SIGN, cov(t, d))
