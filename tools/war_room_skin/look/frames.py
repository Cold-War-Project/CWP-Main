"""Frames: window titles, window bodies, headings, wells, paper, tooltips, dividers, selections.

Every window title is the set in one picture: the ring of lamps, the light that falls from it, and
the far edge of the green table below. Section headings are neutral: only their light slot is lit.
"""
import numpy as np

from base import (BG, CORE, HEADER, LACQUER, LAMP, PITCH, SIGN, STEEL, WELL, cones, cov, dither, evenly, facing_up,
                  fall, felt, halo, lamps, line, nothing, ring, seat, table, well)
from build import tex
from paint import (Tex, box, circle, clip, cut_box, ellipse, fbm, grey, noise, polygon, rgb, round_box, segment,
                   smooth, strip)

LAMPS = 30          # in the ring, seen whole over a side panel


# --- the ring of lamps over a title ----------------------------------------------------------------
class Title:
    """ring, rim: distance to the two curves, negative below them. out: distance from the middle.
    bulbs: list of (x, y, half width). Between ring and rim the frame is black, below the rim it is
    clear: there the cloth of the header plate shows. ends: from where to where the lamps get weaker,
    so that a row that stops at a seam gets lost in the dark."""

    def __init__(self, t, ring_, rim, out, bulbs, pad=9.0, tube=10.0, ends=None):
        self.t, self.ring, self.rim, self.out, self.bulbs, self.pad, self.tube = t, ring_, rim, out, bulbs, pad, tube
        self.power = 1 - 0.70 * smooth(*ends, out) if ends else 1.0

    def side(self, spread):
        """1 in the middle, falling off to the ends."""
        return np.exp(-np.square(self.out / spread))

    def cloth(self, grow=0.0):
        """Shape of the header plate. It ends below the padded rim."""
        return cov(self.t, self.rim + self.pad * 0.6 - grow)

    def paint(self, body, wall, spread, reach=16.0, width=5.0, slope=0.35, ry=3.2, shadow=0.55, tube=(0.14, 0.34)):
        """body: mask of the whole title. wall: height at which the ring ends. shadow: of the rim on
        the cloth; 0 where the frame lies over the text. tube: light on the ring, everywhere and in the
        middle."""
        t, d, r = self.t, self.ring, self.rim
        side, arc = self.side(spread), cov(t, t.y - wall)
        dark = body * cov(t, -(r + self.pad))
        t.over(PITCH, dark)
        t.over(LAMP, dark * clip(cones(t, self.bulbs, reach, width, slope)) * 0.30 * self.power)
        # the steel tube that carries the lamps, seen against the map
        steel = body * arc * clip((d - 1) * t.ss + 0.5)
        t.over("#141413", steel)
        t.over(STEEL, steel * line(t, d - self.tube + 1, 2) * (tube[0] + tube[1] * side))
        # padded rim of the table: one lit line, then a soft sheen
        t.over("#0B0B0B", body * line(t, r + self.pad / 2, self.pad))
        t.over(LAMP, body * np.exp(-np.square((r + self.pad * 0.55) / (self.pad * 0.28))) * 0.10 * side)
        t.over(LAMP, body * line(t, r + 1, 2) * 0.64 * (0.12 + 0.88 * side))
        if shadow:
            t.over("#000000", body * cov(t, r + self.pad) * np.exp(np.minimum(r + self.pad, 0) / 7) * shadow)
        halo(t, self.bulbs, ry, 0.25 * self.power)
        lamps(t, self.bulbs, ry, self.power)


# side panel: 570 x 106 on screen, always at true size: from one round button to the other
SIDE = 570          # middle of the texture


def side_title(t):
    out = np.abs(t.x - SIDE)
    ring_ = table(t.x, t.y, SIDE, 120, 500, 100, 2.6)
    rim = table(t.x, t.y, SIDE, 202, 524, 158, 4.0)
    x = np.linspace(-452, 452, 2000)
    y = 120 - 100 * (1 - np.abs(x / 500) ** 2.6) ** (1 / 2.6)
    return Title(t, ring_, rim, out, [(SIDE + a, b, 4.6) for a, b in evenly(x, y, LAMPS)])


@tex(BG + "top_header_frame.dds")
def top_header_frame(w, h, name):
    t = Tex(w, h, ss=2)
    title = side_title(t)
    # below the round buttons: the plate, cut like the walls of the room
    wing = polygon(t.x, t.y, [(10, 230), (10, 150), (62, 98), (w - 62, 98), (w - 10, 150), (w - 10, 230)])
    body = np.maximum(cov(t, title.ring - title.tube) * cov(t, t.y - 120), cov(t, wing))
    title.paint(body, 118, 330)
    beside = cov(t, 480 - title.out)
    t.over(STEEL, line(t, wing + 1, 2) * beside * 0.24)
    for x in (66, w - 66):
        seat(t, x, 108, 48)
    # lower edge: a lacquer strip with one line of light on it
    foot = cov(t, 202 - t.y) * cov(t, np.abs(t.x - SIDE) - 560)
    t.over(PITCH, foot)
    t.over(LAMP, foot * line(t, t.y - 204, 2) * 0.52 * (0.10 + 0.90 * title.side(330)))
    return t


@tex(BG + "top_header_frame_mask.dds")
def top_header_frame_mask(w, h, name):
    t = Tex(w, h, ss=2)
    return t.over("#FFFFFF", side_title(t).cloth() * cov(t, t.y - 204))


@tex(BG + "top_header_dec.dds")
def top_header_dec(w, h, name):
    """The light of the single lamps on the cloth of a side panel, at true size."""
    t = Tex(w, h)
    title = side_title(t)
    deep = np.maximum(-(title.rim + title.pad), 0)
    beam = clip(cones(t, title.bulbs, 60, 6, 0.17)) * np.exp(-deep / 24)
    pool = np.exp(-np.square(title.out / 340)) * np.exp(-np.square((t.y - 78) / 90))
    return grey((0.29 + 0.14 * pool + 0.44 * beam) * (1 + (felt(w, h, 87) - 0.5) * 0.14))


@tex(BG + "header_color.dds")
def header_color(w, h, name):
    """Ground of every header. Neutral: window titles get their cloth from the layer above it."""
    return Tex(w, h, HEADER)


@tex(BG + "top_header_bg_shading.dds")
def top_header_bg_shading(w, h, name):
    """Overlay on window titles only: green cloth in the pool of light."""
    t = Tex(w, h)
    u, v = t.x / w - 0.5, t.y / h
    pool = np.exp(-np.square(u / 0.36)) * np.exp(-np.square((v - 0.42) / 0.72))
    nap = 1 + (felt(w, h, 83) - 0.5) * 0.08         # little: wide windows stretch this three times
    light = (0.26 + 0.72 * pool) * nap
    out = np.ones((h, w, 4), np.float32)
    for i, c in enumerate((0.42, 1.02, 0.74)):
        out[..., i] = clip(c * light)
    return out


# popup: left and right 240 pixels fixed, the middle is stretched: 0.3 times in a small message, 1.7
# times in the event window. So the lamps stand in the middle part only: their distance grows with the
# window (15 to 17 screen pixels in most, 40 in the event window, as over a fullscreen window), but it
# is the same between any two, and the ends of the ring lie in the dark.
WALL = 134          # here the ring over a popup turns into its walls


def popup_title(t):
    x, mid = np.minimum(t.x, 1600 - t.x), np.square((t.x - 800) / 560)
    u, y = 240 - x, t.y - 0.035 * (240 - x)         # the slope of the middle goes on in the corners
    ring_ = np.where(x < 240, table(u, y, 0, 128, 208, 107, 2.6), 13 + 8 * mid - t.y)
    rim = np.where(x < 240, table(u, y, 0, 166, 202, 127, 3.4), 31 + 8 * mid - t.y)
    n = LAMPS - 6
    at = 240 + 1120 * (np.arange(n) + 0.5) / n
    bulbs = [(a, 13 + 8 * ((a - 800) / 560) ** 2, 5.4) for a in at]
    return Title(t, ring_.astype(np.float32), rim.astype(np.float32), np.abs(t.x - 800), bulbs, 7.0, 9.0, (430, 570))


def popup_outline(t, h, grow=0.0):
    """The tube of the ring above, straight walls below, 45 degree cuts at the foot."""
    walls = cut_box(t.x, t.y, 23, -200, 1577, h - 14, 38, "br bl")
    return np.where(t.y < WALL, popup_title(t).ring - 9.0, walls) - grow


def fastener(t, x, y, r, turn):
    """Quarter-turn fastener: a dished washer and a slotted head."""
    d = circle(t.x, t.y, x, y, r)
    up = clip((y - t.y) / r, -1, 1)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    t.over("#151515", cov(t, d))
    t.over(STEEL, cov(t, d + r * 0.32) * (0.20 + 0.10 * up))
    t.over(STEEL, line(t, d + 1, 2) * clip(-up) * 0.40)
    dx, dy = np.cos(turn) * r * 0.42, np.sin(turn) * r * 0.42
    return t.over("#000000", cov(t, segment(t.x, t.y, x - dx, y - dy, x + dx, y + dy) - 1.5) * 0.9)


@tex(BG + "popup_bg_frame.dds")
def popup_bg_frame(w, h, name):
    """Lies over the title text: nothing but light may stand where the letters are."""
    t = Tex(w, h, ss=2)
    title, outline = popup_title(t), popup_outline(t, h)
    title.paint(cov(t, outline) * cov(t, t.y - 164), WALL, 470, 12, 7, 0.6, shadow=0, tube=(0.50, 0.06))
    rail = cov(t, WALL - t.y)
    t.over("#0B0B0B", line(t, outline + 5, 10) * rail)
    t.over(STEEL, line(t, outline + 1, 2) * rail * (0.56 - 0.30 * smooth(WALL, 560, t.y)))
    t.over("#000000", rail * clip(1 + (outline + 10) / 7) * (outline < -10) * 0.35 * smooth(164, 176, t.y))
    for x, turn in ((58, 0.75), (w - 58, 2.2)):
        fastener(t, x, h - 50, 9, turn)
    return t


@tex(BG + "popup_bg_frame_mask.dds")
def popup_bg_frame_mask(w, h, name):
    """Shape of the cloth. The plate lies on black, so its cover is also the light on it: the frame
    can't carry the light of the single lamps, because it lies over the letters."""
    t = Tex(w, h, ss=2)
    title = popup_title(t)
    deep = np.maximum(-(title.rim + title.pad), 0)
    beam = clip(cones(t, title.bulbs, 60, 8, 0.24)) * np.exp(-deep / 26) * title.power
    light = clip(0.68 + 0.72 * beam) * (1 - 0.40 * np.exp(-deep / 5))
    return t.over("#FFFFFF", title.cloth() * cov(t, t.y - 163) * light)


@tex(BG + "popup_bg.dds")
def popup_bg(w, h, name):
    """Lacquer. Black behind the title, and far down on the polished floor the mirror image of the ring."""
    t = Tex(w, h)
    d = popup_outline(t, h, -2)
    t.over("#000000", 0.62 * np.exp(-np.square(np.maximum(d, 0) / 13)))
    t.over(LACQUER, cov(t, d))
    t.over(PITCH, cov(t, d) * cov(t, t.y - 163))
    r = np.hypot((t.x - 800) / 640, (t.y - (h - 74)) / 32) - 1
    t.over(LAMP, cov(t, d) * np.exp(-np.square(r / 0.20)) * smooth(-1.5, 1.0, (t.y - (h - 74)) / 32) * 0.05)
    return dither(t)


@tex(BG + "popup_header_divider.dds")
def popup_header_divider(w, h, name):
    """Near edge of the table. The middle is tiled, so the light changes in the ends only. As low as it
    can be: the second line of an event title ends just above it."""
    t = Tex(w, h)
    end = np.minimum(t.x, w - t.x)
    fade = smooth(24, 40, end)
    t.over(PITCH, fade * cov(t, 9 - t.y))
    return t.over(LAMP, fade * line(t, t.y - 12, 2) * (0.06 + 0.40 * smooth(30, 240, end)))


@tex(BG + "popup_bg_frame_frontend.dds")
def popup_bg_frame_frontend(w, h, name):
    t = Tex(w, h, ss=2)
    d = cut_box(t.x, t.y, 12, 12, w - 12, h - 12, 38, "br bl")
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 6)) * (d > -6))
    t.over("#0B0B0B", line(t, d + 5, 10))
    t.over(LAMP, line(t, d + 1, 2) * fall(t, w, h, 160, 0.70, 0.30, 0.22, 0.4))
    for x, turn in ((47, 0.75), (w - 47, 2.2)):
        fastener(t, x, h - 47, 9, turn)
    return t


# fullscreen: left and right 1200 pixels fixed. The middle is tiled, 156 pixels in the frame: two
# lamps. The last tile is cut off where the window ends it, so the right part begins with the lamp
# that comes next in a window 1920 pixels wide (the interface is that wide on every 16:9 screen).
PITCH_FULL, NEXT = 78, 33


def full_title(t, inset):
    """inset: how much further in than the frame this texture is drawn (30 pixels for the plate)."""
    cx, flat = t.w / 2 if t.w > 1248 else 1248, (t.w - 2400) / 2 if t.w > 1248 else 48
    out = np.maximum(np.abs(t.x - cx) - flat, 0)
    ring_ = table(out, t.y, 0, 150, 600 + inset, 124, 2.8)
    rim = table(out, t.y, 0, 182, 596 + inset, 128, 4.0)
    return Title(t, ring_, rim, out, [], 9.0, 10.0)


def full_bulbs(w):
    """Lamps of the frame: one period in the middle, then along the curve to either end."""
    u = np.linspace(0, 0.97 * 600, 4000)
    y = 150 - 124 * (1 - (u / 600) ** 2.8) ** (1 / 2.8)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(u), np.diff(y)))])
    curve = lambda k: (float(np.interp(k, s, u)), float(np.interp(k, s, y)))
    left, right = 1200, w - 1200
    far = s[-1] - 30
    ends = [(left - a, b) for a, b in map(curve, np.arange(0, far, PITCH_FULL))]
    rest = [(right + a, b) for a, b in map(curve, np.arange(NEXT, far, PITCH_FULL))]
    first = ends + [(left + PITCH_FULL * k, 26.0) for k in range(1, 4)]
    second = [(right + NEXT - PITCH_FULL * k, 26.0) for k in range(1, 4)] + rest
    return [(x, y, 7.0) for x, y in first], [(x, y, 7.0) for x, y in second], right


@tex(BG + "fullscreen_header_frame.dds")
def fullscreen_header_frame(w, h, name):
    t = Tex(w, h, ss=2)
    title = full_title(t, 0)
    first, second, seam = full_bulbs(w)
    body = np.maximum(cov(t, title.ring - title.tube) * cov(t, t.y - 150), cov(t, title.out - 610) * cov(t, 150 - t.y))
    body = body * cov(t, t.y - 178)
    # the text lies over this frame, so the light on the cloth can be painted here
    parts = []
    for bulbs in (first, second):
        p = Tex(w, h, ss=2)
        title.t, title.bulbs = p, bulbs
        deep = np.maximum(-(title.rim + title.pad), 0)
        beam = clip(cones(p, bulbs, 62, 15, 0.42)) * np.exp(-deep / 26)
        p.over("#3E7A5E", title.cloth() * cov(p, p.y - 172) * beam * 0.42)
        title.paint(body, 148, 760, reach=17, width=11, slope=0.6)
        parts.append(p)
    pick = (t.x >= seam)[..., None]
    t.c, t.a = np.where(pick, parts[1].c, parts[0].c), np.where(pick[..., 0], parts[1].a, parts[0].a)
    for x in (169, w - 169):
        seat(t, x, 125, 47)
    # near edge of the table and of the whole header
    t.over(PITCH, cov(t, np.abs(t.y - 178) - 5))
    return t.over(LAMP, line(t, t.y - 176, 2) * 0.50 * (0.12 + 0.88 * np.exp(-np.square(title.out / 700))))


@tex(BG + "fullscreen_header_title_mask.dds", BG + "fullscreen_header_title_mask_half.dds")
def fullscreen_header_title_mask(w, h, name):
    t = Tex(w, h, ss=2)
    return t.over("#FFFFFF", full_title(t, 30).cloth() * cov(t, t.y - 176))


@tex(BG + "fullscreen_header_dec.dds")
def fullscreen_header_dec(w, h, name):
    return grey(np.full((h, w), 0.42), 1.0)


@tex(BG + "fullscreen_header_behind.dds")
def fullscreen_header_behind(w, h, name):
    """The dark wall behind the table."""
    t = Tex(w, h)
    end = np.minimum(t.x, w - t.x)
    t.over("#141515", smooth(0, 60, end))
    t.shade(0.50 + 0.50 * smooth(0, 700, end) * smooth(0, 150, t.y))
    return dither(t)


# --- floor: window bodies -------------------------------------------------------------------------
@tex(BG + "default_bg.dds", BG + "illu_color.dds")
def default_bg(w, h, name):
    return Tex(w, h, LACQUER)


@tex(BG + "default_bg_shading.dds")
def default_bg_shading(w, h, name):
    """The cone under the lamps: bright below the title, dark beside it and on the floor."""
    t = Tex(w, h)
    u, v = np.abs(t.x / w - 0.5) * 2, t.y / h
    edge = 0.72 + 0.50 * v
    cone = 1 - smooth(edge - 0.40, edge + 0.46, u)
    down = np.exp(-np.square(v / 0.66))
    return dither(grey(0.15 + (0.24 + 0.50 * cone) * down))


@tex("textures/velvet_texture.dds")
def velvet(w, h, name):
    """Polish: grain too fine to see (it also keeps the dark gradients free of steps) and a slow
    unevenness, the way a black floor holds light."""
    streaks = noise(w, h, 70, 21, (1.0, 5.0)) - 0.5
    broad = noise(w, h, 150, 22, (1.4, 1.0)) - 0.5
    grain = noise(w, h, 1.6, 23) - 0.5
    return grey(0.5 + streaks * 0.04 + broad * 0.05 + grain * 0.06)


@tex("textures/cloth_texture.dds")
def cloth(w, h, name):
    """Under every header, also the neutral ones: hardly there. The nap of the green cloth is in the
    layers that only window titles have."""
    return grey(0.5 + (felt(w, h) - 0.5) * 0.22)


@tex("textures/default_noise_texture.dds")
def default_noise(w, h, name):
    return grey(0.5 + (noise(w, h, 1.6, 31) - 0.5) * 0.03)


@tex(BG + "bg_tiling_pattern.dds")
def bg_tiling_pattern(w, h, name):
    return Tex(w, h, "#FFFFFF")


@tex(BG + "fancy_pattern.dds")
def concrete(w, h, name):
    """Walls. Cast slabs, 180 by 90 pixels on screen: thin joints, clouds, pores."""
    t = Tex(w, h)
    sw, sh = w // 2, h // 2
    tone = np.random.default_rng(5).uniform(-1, 1, (2, 2))[(t.y // sh).astype(int) % 2, (t.x // sw).astype(int) % 2]
    v = 0.5 + tone * 0.025 + (fbm(w, h, 70, 43, 5, gain=0.7) - 0.5) * 0.26 + (noise(w, h, 2.0, 41) - 0.5) * 0.08
    v = v - 0.18 * smooth(0.88, 0.97, noise(w, h, 3.2, 44))
    for q, size in ((t.x, sw), (t.y, sh)):
        q = (q + size / 2) % size - size / 2           # joint in the middle of the wrap
        v = v - 0.22 * np.exp(-np.square(q / 1.5)) + 0.08 * np.exp(-np.square((q - 4) / 1.5))
    return grey(v)


@tex(BG + "fancy_pattern_2.dds", BG + "big_header_pattern.dds")
def fancy_pattern_2(w, h, name):
    """Under headings: slow clouds in the lacquer, no pattern."""
    return grey(0.5 + (fbm(w, h, 60, 51, 3) - 0.5) * 0.05)


@tex(BG + "default_bg_sidebar.dds")
def default_bg_sidebar(w, h, name):
    t = Tex(w, h)
    x = t.x - (w - 40)
    t.over("#000000", clip(1 - (x - 26) / 13) ** 2 * 0.6 * (x > 0))
    t.over(LACQUER, clip(26 - x))
    t.over(PITCH, line(t, x - 23, 7))
    return t.over(STEEL, line(t, x - 25, 2) * 0.50)


@tex(BG + "sidepanel_filler.dds")
def sidepanel_filler(w, h, name):
    """Behind the side bar and the ring of a side panel: nearly nothing."""
    t = Tex(w, h)
    return t.over("#0E0F0E", clip((w - 5 - t.x) / 4))


@tex(BG + "sidepanel_shadow.dds")
def sidepanel_shadow(w, h, name):
    """Falls to the right of an open panel (its edge is at 60). The map shows above the round shoulder
    of the title too, so the shadow has no hard edge on the left either."""
    t = Tex(w, h)
    return t.over("#000000", 0.55 * smooth(0, 60, t.x) * smooth(w, 56, t.x))


@tex(BG + "side_frame.dds")
def side_frame(w, h, name):
    """Rails beside a side panel. The shading on top lights them near the title only."""
    t = Tex(w, h)
    for x in (t.x - 6, w - 6 - t.x):
        t.over("#000000", clip(1 + x / 6) ** 1.5 * 0.55 * (x < 0))
        t.over(PITCH, line(t, x - 4, 8) * 0.9)
        t.over("#000000", clip(1 - (x - 8) / 8) ** 2 * 0.45 * (x >= 8))
        t.over("#4A4A47", line(t, x - 1, 2))
    return t


# --- section headings -----------------------------------------------------------------------------
@tex(BG + "header_bg_shading.dds")
def header_bg_shading(w, h, name):
    t = Tex(w, h)
    pool = np.exp(-np.square((t.x / w - 0.5) / 0.32) - np.square((t.y / h - 0.05) / 0.80))
    return grey(0.18 + 0.38 * pool)


@tex(BG + "header_borders.dds")
def header_borders(w, h, name):
    """Section heading: a slot in its upper edge from which light falls on the strip."""
    t = Tex(w, h)
    side = np.exp(-np.square((t.x / w - 0.5) / 0.25))
    t.over(PITCH, clip(4 - t.y) * 0.9)
    t.over(LAMP, (t.y > 6) * np.exp(-np.maximum(t.y - 6, 0) / 7) * 0.13 * side)
    t.over(LAMP, line(t, t.y - 5, 2) * (0.10 + 0.54 * side))
    t.over(PITCH, clip(t.y - (h - 6)) * 0.9)
    return t.over(STEEL, line(t, t.y - (h - 1.5), 2) * 0.24)


tex(BG + "header_bg_dec.dds")(nothing)


# --- wells, plates and cards ----------------------------------------------------------------------
def frame_line(t, d, w, h, b, top, side, bottom, ends=0.6, width=2.0, color=STEEL):
    """Thin line round a plate: the upper edge takes the light. b: border of the nine-slice."""
    t.over(color, line(t, d + width / 2, width) * fall(t, w, h, b, top, side, bottom, ends))


@tex(BG + "entry_bg_simple.dds")
def entry_bg_simple(w, h, name):
    t = Tex(w, h)
    return well(t, round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4), 0.28, 0.26)


@tex("population/pop_icon_bg.dds")
def pop_icon_bg(w, h, name):
    """Behind the portrait of a profession."""
    t = Tex(w, h, ss=2)
    return well(t, round_box(t.x, t.y, 4, 4, w - 4, h - 4, 2), 0.45, 0.45)


@tex(BG + "entry_bg_simple_solid.dds")
def entry_bg_simple_solid(w, h, name):
    """Lies on pictures: dark enough for text on anything."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4)
    t.over("#101111", cov(t, d) * 0.88)
    return well(t, d, 0.0, 0.32)


@tex(BG + "entry_bg_simple_with_header.dds")
def entry_bg_simple_with_header(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4)
    well(t, d, 0.20, 0.26)
    t.over("#000000", cov(t, d) * cov(t, t.y - 60) * 0.30)
    return t.over(STEEL, cov(t, d + 2) * line(t, t.y - 61, 2) * 0.22)


@tex(BG + "entry_bg_simple_colored.dds")
def entry_bg_simple_colored(w, h, name):
    """Tinted by the game, so grey."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4)
    t.over("#F4F4F0", cov(t, d) * 0.10)
    t.over("#101010", line(t, d + 1, 2) * 0.55)
    return t.over("#F4F4F0", line(t, d + 1, 2) * 0.45 * smooth(0.7, 0.0, facing_up(d)))


@tex(BG + "entry_bg.dds")
def entry_bg(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4)
    well(t, d, 0.34, 0.0, 16)
    frame_line(t, d, w, h, 90, 0.10, 0.16, 0.34, 1.0)
    return t


@tex(BG + "entry_bg_fancy_dark.dds")
def entry_bg_fancy_dark(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 8, 8, w - 8, h - 8, 4)
    t.over("#000000", 0.5 * np.exp(-np.square(np.maximum(d, 0) / 4)))
    t.over("#060606", cov(t, d) * 0.86)
    frame_line(t, d, w, h, 90, 0.62, 0.26, 0.22)
    return t


@tex(BG + "entry_bg_unit.dds", BG + "entry_bg_unit_dark.dds")
def entry_bg_unit(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 4)
    if "dark" in name:
        return t.over(STEEL, line(t, d + 1, 2) * 0.34)
    return t.over("#F4F1E6", line(t, d + 1.5, 3) * (0.52 + 0.20 * facing_up(d)))


@tex(BG + "bg_frame_small.dds")
def bg_frame_small(w, h, name):
    """Raised plate: the top edge takes the light."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 8, 8, w - 8, h - 8, 4)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 4)) * (d > -1))
    t.over("#0B0B0B", line(t, d + 3, 6) * 0.70)
    frame_line(t, d, w, h, 60, 0.70, 0.30, 0.20, 0.5, color=LAMP)
    return t


@tex(BG + "bg_frame_small_mask.dds", BG + "bg_frame_small_mask_top.dds", BG + "entry_bg_mask.dds",
     BG + "entry_bg_top_mask.dds")
def frame_mask(w, h, name):
    t = Tex(w, h)
    m = 8 if "small" in name else 2
    return t.over("#FFFFFF", cov(t, round_box(t.x, t.y, m, m, w - m, h - m if "top" not in name else h + 40, 4)))


@tex(BG + "simple_frame.dds")
def simple_frame(w, h, name):
    """Around flags and portraits."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 3, 3, w - 3, h - 3, 4)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 2.5)) * (d > -1))
    t.over("#0B0B0B", line(t, d + 3.5, 7))
    frame_line(t, d, w, h, 40, 0.70, 0.38, 0.24, 0.8)
    t.over("#000000", clip(1 + (d + 7) / 6) * (d < -7) * 0.35)
    return t


@tex(BG + "simple_frame_mask.dds")
def simple_frame_mask(w, h, name):
    t = Tex(w, h)
    return t.over("#FFFFFF", cov(t, round_box(t.x, t.y, 5, 5, w - 5, h - 5, 3)))


@tex(BG + "light_bg.dds")
def light_bg(w, h, name):
    return Tex(w, h).over("#CCCCC8", 0.10)


@tex(BG + "dark_area_rounded.dds")
def dark_area_rounded(w, h, name):
    """Shade behind numbers, its strength comes from the game."""
    t = Tex(w, h, ss=2)
    return t.over("#000000", cov(t, round_box(t.x, t.y, 0, 0, w, h, 6)))


@tex(BG + "colored_header.dds")
def colored_header(w, h, name):
    """Tinted by the game, so grey; lit upper edge, dark lower edge."""
    t = Tex(w, h, ss=2)
    t.over("#ADADAA", cov(t, round_box(t.x, t.y, 0, 2, w, h - 2, 2)))
    t.over("#FFFFFF", (t.a > 0) * smooth(10, 2, t.y) * 0.70)
    return t.over("#000000", (t.a > 0) * smooth(h - 10, h - 2, t.y) * 0.45)


@tex(BG + "rounded_bg_blue.dds")
def rounded_bg_blue(w, h, name):
    """Something that waits for the player: blue light from the rim."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 4)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    t.over("#1B3A47", cov(t, d))
    t.over("#5F9FB4", cov(t, d) * np.exp(d / 6) * 0.60)
    return t.over("#BFE6F2", line(t, d + 1, 2) * 0.70)


@tex(BG + "rounded_bg.dds")
def rounded_bg(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 5, 5, w - 5, h - 5, 5)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    t.over(LACQUER, cov(t, d))
    frame_line(t, d, w, h, 28, 0.55, 0.26, 0.20, 0.8)
    return t


@tex(BG + "bg_bronze_with_frame.dds", BG + "tutorial_bg.dds", "diplomatic_treaties/diplomatic_treaties_flag_bg.dds")
def framed_plate(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 5)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    t.over(LACQUER, cov(t, d))
    frame_line(t, d, w, h, 90, 0.66, 0.30, 0.22)
    return t


@tex(BG + "dropdown_bg.dds")
def dropdown_bg(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 6, -20, w - 6, h - 6, 4)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 3.5)))
    t.over("#101111", cov(t, d))
    return t.over(STEEL, line(t, d + 1, 2) * 0.34)


@tex(BG + "text_edit_bg.dds")
def text_edit_bg(w, h, name):
    t = Tex(w, h)
    return well(t, round_box(t.x, t.y, 1, 1, w - 1, h - 1, 3), 0.62, 0.42, 5)


@tex(BG + "round_button_bg.dds")
def round_button_bg(w, h, name):
    t = Tex(w, h, ss=2)
    seat(t, w / 2, h / 2, 47)
    return t


@tex(BG + "paper_bg.dds", BG + "paper_bg_dark.dds")
def list_glass(w, h, name):
    """Vanilla's paper: here lists stand on dark glass, set into the panel."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 5, 5, w - 5, h - 5, 4)
    t.over(WELL if "dark" not in name else "#121313", cov(t, d))
    well(t, d, 0.0, 0.34, 12)
    return t


@tex(BG + "paper_bg_light.dds")
def paper(w, h, name):
    """A sheet on the table, card stock with a cut edge: the game prints black on it."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 3)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    t.over("#8B877D", cov(t, d))
    f = facing_up(d)
    t.over("#FFFBEA", line(t, d + 1, 2) * (0.10 + 0.50 * smooth(0.5, 1, f)))
    return t.over("#000000", line(t, d + 1, 2) * 0.5 * smooth(0.5, 0, f))


@tex(BG + "paper_texture.dds")
def paper_texture(w, h, name):
    """Lies on glass and paper alike: even, without fibres."""
    return grey(0.5 + (fbm(w, h, 160, 61, 3) - 0.5) * 0.05 + (noise(w, h, 1.8, 63) - 0.5) * 0.06)


@tex(BG + "round_frame_dec.dds")
def round_frame_dec(w, h, name):
    """The ring from straight below: thirty lamps round a black hole in which the subject sits."""
    t = Tex(w, h, ss=2)
    c = w / 2
    d = circle(t.x, t.y, c, c, 116)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d - 14, 0) / 7)))
    t.over("#0C0C0C", cov(t, d - 14))
    t.over("#080808", cov(t, d + 14))
    t.over(LAMP, clip(-d - 10) * 0.13 * np.exp((d + 10) / 24))
    ring(t, d - 12.8, 2.4, 0.66, 0.16)
    a = 2 * np.pi * (np.arange(LAMPS) + 0.5) / LAMPS
    m, glow = np.full(t.a.shape, 99, np.float32), np.zeros(t.a.shape, np.float32)
    for x, y in zip(c + 116 * np.cos(a), c + 116 * np.sin(a)):
        i = (slice(*np.searchsorted(t.y[:, 0], (y - 26, y + 26))), slice(*np.searchsorted(t.x[0], (x - 26, x + 26))))
        b = circle(t.x[i], t.y[i], x, y, 5.0)
        m[i], glow[i] = np.minimum(m[i], b), np.maximum(glow[i], np.exp(-np.square(np.maximum(b, 0) / 7)))
    t.over(LAMP, 0.30 * glow)
    return t.over(CORE, cov(t, m))


@tex(BG + "revolution_clock_frame.dds")
def revolution_clock_frame(w, h, name):
    """Hub and rim. Between them the game draws its progress ring: that gap stays clear."""
    t = Tex(w, h, ss=2)
    c = w / 2
    d = circle(t.x, t.y, c, c, 124)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 6)) * (d > -1))
    t.over("#0C0C0C", line(t, d + 4, 8))
    ring(t, d + 1.2, 2.4, 0.66, 0.18)
    ang = np.degrees(np.arctan2(t.x - c, c - t.y)) % 360
    tick = np.abs((ang + 15) % 30 - 15) * np.pi / 180 * 120 - 1.5
    t.over(LAMP, cov(t, tick) * line(t, d + 4, 7) * 0.70)
    t.over("#0A0A0A", cov(t, circle(t.x, t.y, c, c, 82)))
    return ring(t, circle(t.x, t.y, c, c, 82), 2.4, 0.5, 0.14)


# --- frames for one subject -------------------------------------------------------------------------
def line_frame(t, w, h, x0, y0, x1, y1, b):
    """A thin line round a whole field."""
    d = round_box(t.x, t.y, x0, y0, x1, y1, 3)
    t.over("#000000", 0.5 * np.exp(-np.square(np.maximum(d, 0) / 3)) * (d > -1))
    t.over("#0B0B0B", line(t, d + 3, 6) * 0.80)
    frame_line(t, d, w, h, b, 0.62, 0.32, 0.22, 0.6)
    return t


@tex(BG + "player_liberty_desire_frame.dds")
def player_liberty_desire_frame(w, h, name):
    return line_frame(Tex(w, h), w, h, 4, 14, w - 4, h - 4, 60)


@tex(BG + "fancy_frame_mask.dds")
def fancy_frame_mask(w, h, name):
    """Fits into the frame above, 446 by 91 pixels on screen."""
    t = Tex(w, h)
    return t.over("#FFFFFF", cov(t, round_box(t.x, t.y, 4, 14, w - 4, h - 4, 3)))


@tex(BG + "subject_liberty_desire_frame.dds")
def subject_liberty_desire_frame(w, h, name):
    return line_frame(Tex(w, h), w, h, 3, 5, w - 3, h - 3, 60)


@tex("character_panel/char_bg_frame.dds")
def char_bg_frame(w, h, name):
    return line_frame(Tex(w, h), w, h, 37, 2, 1146, 967, 160)


def portrait(t, cx, cy, rx, ry, band, wire, n=0, lamp=5.0, power=0.7):
    """The ring from below, round a face. The game lays the portrait on it, cut to the same ellipse.
    n: so many lamps burn for somebody who is in the history books. Not at full power: there may be
    twenty faces in a list."""
    d = ellipse(t.x, t.y, cx, cy, rx, ry)
    v = clip((t.y - cy + ry) / (2 * ry))
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d - band, 0) / (band * 0.45))))
    t.over("#0C0C0C", cov(t, d - band))
    t.over(rgb("#343534") * ((1 - v) ** 1.5)[..., None] + rgb("#0E0F0E") * (1 - (1 - v) ** 1.5)[..., None], cov(t, d))
    t.over(LAMP, cov(t, d) * 0.12 * np.exp(-np.square((t.x - cx) / (rx * (0.35 + 0.55 * v)))) * np.exp(-np.square(v / 0.6)))
    t.over("#000000", cov(t, d) * clip(1 + d / (band * 1.4)) ** 2 * 0.55)
    ring(t, d - band + wire / 2, wire, 0.66, 0.22)
    if n:
        a = np.linspace(0, 2 * np.pi, 2000)
        r = band * 0.46
        bulbs = [(x, y, lamp) for x, y in evenly(cx + (rx + r) * np.sin(a), cy - (ry + r) * np.cos(a), n + 1)[1:]]
        halo(t, bulbs, lamp, 0.25 * power, lamp * 1.4)
        lamps(t, bulbs, lamp, power)
    else:
        ring(t, d - wire / 2, wire * 0.8, 0.30, 0.10)
    return dither(t)


@tex(*(f"portraits/portrait_frame_head{k}.dds" for k in
       ("", "_small", "_historical_info_link", "_historical_no_info_link")))
def portrait_frame_head(w, h, name):
    return portrait(Tex(w, h, ss=3), 80, 80, 63, 69, 9, 2.6, 20 if "historical" in name else 0, 3.0, 0.55)


@tex("portraits/portrait_frame_torso.dds", "portraits/portrait_frame_torso_historical_info_link.dds",
     "portraits/portrait_frame_torso_historical_no_info_link.dds", "portraits/portrait_frame_torso_tsarpoint.dds",
     "portraits/portrait_frame_torso_historical_info_link_tsarpoint.dds",
     "portraits/portrait_frame_torso_historical_no_info_link_tsarpoint.dds")
def portrait_frame_torso(w, h, name):
    t = Tex(w, h, ss=2)
    size = (289, 378, 212, 272) if "tsarpoint" in name else (290, 316, 243, 270)
    out = portrait(t, *size, 20, 4.0, LAMPS if "historical" in name else 0, 6.0)
    if "no_info" in name or "info" not in name:
        return out
    y = size[1] + size[3] + 8           # there is more to read about this one
    seat(t, 290, y, 31, 0.66)
    i = np.minimum(circle(t.x, t.y, 290, y - 13, 4.5), round_box(t.x, t.y, 286, y - 5, 294, y + 17, 1))
    return dither(t.over(SIGN, cov(t, i)))


@tex("character_panel/ceo_character_frame.dds")
def ceo_character_frame(w, h, name):
    return portrait(Tex(w, h), 408, 602, 384, 528, 22, 5.0)


@tex("character_panel/ceo_portrait_mask.dds", *(f"portraits/portrait_frame_torso_mask{k}.dds" for k in
     ("", "_historical", "_historical_no_info_link", "_tsarpoint")))
def portrait_mask(w, h, name):
    """Cuts a portrait to the ellipse of its frame; open above it, for hats. Vanilla's masks leave
    gaps for laurels and curtains."""
    t = Tex(w, h, ss=2)
    cx, cy, rx, ry, top = {
        "ceo_portrait_mask": (377, 546, 354, 479, 0), "portrait_frame_torso_mask": (240, 420, 238, 276, 10),
        "portrait_frame_torso_mask_tsarpoint": (239, 440, 206, 262, 115),
    }.get(name.split("/")[1][:-4], (240, 465, 238, 300, 20))
    d = np.where(t.y > cy, ellipse(t.x, t.y, cx, cy, rx, ry),
                 ellipse(t.x, t.y, cx, cy, rx, ry) if "ceo" in name else np.abs(t.x - cx) - rx)
    return t.over("#FFFFFF", smooth(1, -7, d) * smooth(top, top + 6, t.y))


# --- dividers -------------------------------------------------------------------------------------
@tex("dividers/divider_clean.dds", "dividers/divider_dark.dds")
def divider_clean(w, h, name):
    t = Tex(w, h)
    t.over("#000000", (t.y < 2) * 0.5)
    return t.over(STEEL, (t.y > 2) * (0.40 if "clean" in name else 0.18))


@tex("dividers/divider_clean_vertical.dds", "dividers/divider_dark_vertical.dds")
def divider_clean_vertical(w, h, name):
    t = Tex(w, h)
    t.over("#000000", (t.x < 2) * 0.5)
    return t.over(STEEL, (t.x > 2) * (0.36 if "clean" in name else 0.16))


@tex("dividers/divider_decoration.dds", "dividers/divider_dark_decoration.dds")
def divider_decoration(w, h, name):
    """A line of Morse: O P E, the recall group."""
    t = Tex(w, h, ss=2)
    at = 1
    for letter in ("---", ".--.", "."):
        for sign in letter:
            n = 6 if sign == "-" else 2
            t.over(LAMP, cov(t, round_box(t.x, t.y, at, 4.5, at + n, 7.5, 0.6)) * (0.40 if "dark" in name else 0.80))
            at += n + 2
        at += 4
    return t


@tex(BG + "divider_gold.dds")
def divider_gold(w, h, name):
    t = Tex(w, h)
    side = np.exp(-np.square((t.x / w - 0.5) / 0.26))
    t.over("#000000", (t.y > 4) * 0.5 * side)
    return t.over(LAMP, line(t, t.y - 3, 2) * 0.60 * side)


@tex(BG + "divider_gold_center.dds")
def divider_gold_center(w, h, name):
    t = Tex(w, h, ss=2)
    for i in range(-3, 4):
        d = ellipse(t.x, t.y, w / 2 + i * 15, h / 2, 5.0, 3.0)
        k = 1 - abs(i) * 0.22
        t.over(LAMP, 0.25 * k * np.exp(-np.square(np.maximum(d, 0) / 4)))
        t.over(CORE, cov(t, d) * k)
    return t


# --- scroll bars, selections -----------------------------------------------------------------------
@tex("scrollbars/scrollbar_slider.dds", "scrollbars/scrollbar_slider_horizontal.dds")
def scrollbar_slider(w, h, name):
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 2, 2, w - 2, h - 2, 3)
    t.over("#3C3C3A", cov(t, d))
    return ring(t, d + 1, 2, 0.66, 0.35)


@tex("scrollbars/scrollbar_track.dds", "scrollbars/scrollbar_track_horizontal.dds")
def scrollbar_track(w, h, name):
    return Tex(w, h).over("#000000", 0.45)


@tex("selections/highlighted_square_selection.dds", "selections/selected_square_selection.dds",
     "selections/active_square_selection.dds")
def square_selection(w, h, name):
    t = Tex(w, h)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 5)
    t.over(LAMP, 0.28 * np.exp(-np.square(d / 4)))
    return t.over(CORE, line(t, d, 3) * 0.92)


@tex("selections/highlighted_circle_selection_big.dds", "selections/highlighted_circle_selection_small.dds")
def circle_selection(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, w / 2 - 7)
    t.over(LAMP, 0.28 * np.exp(-np.square(d / 4)))
    return t.over(CORE, line(t, d, 3.4) * 0.92)


@tex("selections/highlighted_square_selection_anim.dds")
def selection_anim(w, h, name):
    """Turns slowly over the frames above (overlay): the light of the lamps wanders along them."""
    t = Tex(w, h)
    a = np.arctan2(t.y - h / 2, t.x - w / 2)
    v = 0.60 + 0.16 * np.cos(2 * a) + 0.08 * np.cos(5 * a + 1)
    return np.concatenate([v[..., None] * rgb(CORE), np.ones((h, w, 1), np.float32)], -1).astype(np.float32)


# --- tooltips -------------------------------------------------------------------------------------
@tex("tooltip/tooltip_bg.dds", BG + "paper_card_bg.dds")
def tooltip_bg(w, h, name):
    """The card belongs to the glossary, a tooltip that stays open and always has the lit frame."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 4)
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)))
    return t.over("#151616", cov(t, d) * 0.985)


@tex("tooltip/tooltip_frame.dds")
def tooltip_frame(w, h, name):
    """A thin line on all four sides, so that it stands clear of any window behind it."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 4)
    frame_line(t, d, w, h, 96, 0.70, 0.42, 0.36, 0.7, color=LAMP)
    return t


@tex("tooltip/tooltip_title_bg.dds")
def tooltip_title_bg(w, h, name):
    """The game multiplies this by violet in tooltips and by the colour of a party or interest group
    elsewhere. A trace of green takes back most of the violet and leaves the others alone."""
    t = Tex(w, h)
    a = (1 - smooth(0, w, t.x)) * 0.50 * smooth(0, 14, t.y) * smooth(h, h - 14, t.y)
    return t.over("#B8E0B6", a)


@tex("tooltip/tooltip_icon_bg.dds")
def tooltip_icon_bg(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 49)
    v = clip((t.y - 8) / 98)[..., None]
    return t.over(rgb("#6A6A68") * (1 - v) ** 1.4 + rgb("#1C1D1C") * (1 - (1 - v) ** 1.4), cov(t, d))


@tex("tooltip/tooltip_icon_frame.dds")
def tooltip_icon_frame(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, w / 2, h / 2, 51)
    t.over("#0B0B0B", line(t, d, 6))
    return ring(t, d - 1.6, 2.6, 0.70, 0.36)


@tex("tooltip/tooltip_locked.dds")
def tooltip_locked(w, h, name):
    """Tooltip that stays open: light all around it."""
    t = Tex(w, h)
    d = box(t.x, t.y, 3, 3, w - 3, h - 3)
    t.over(LAMP, 0.28 * np.exp(-np.square(d / 4)))
    return t.over(LAMP, line(t, d, 3) * 0.92)


@tex("tooltip/tooltip_lock_timer.dds")
def tooltip_lock_timer(w, h, name):
    out = []
    for on in (False, True):
        t = Tex(48, 48, ss=2)
        t.over("#0B0B0B", cov(t, circle(t.x, t.y, 24, 24, 19)))
        ring(t, circle(t.x, t.y, 24, 24, 13), 6, *((0.95, 0.95, LAMP) if on else (0.20, 0.14)))
        out.append(t)
    return strip(out)


@tex("tooltip/tooltip_divider_start.dds", "tooltip/tooltip_divider_mid.dds", "tooltip/tooltip_divider_end.dds")
def tooltip_divider(w, h, name):
    """Three pieces that stand in a line of text."""
    t = Tex(w, h)
    fade = smooth(0, w, t.x) if "start" in name else smooth(w, 0, t.x) if "end" in name else 1.0
    return t.over(STEEL, line(t, t.y - 9, 2) * 0.62 * fade)


@tex("tooltip/tooltip_bg_texture.dds")
def tooltip_bg_texture(w, h, name):
    """Laid over coloured fields: only grain."""
    return grey(0.5 + (noise(w, h, 1.8, 65) - 0.5) * 0.06)


# --- event window ---------------------------------------------------------------------------------
@tex("event_window/event_inner_frame.dds")
def event_inner_frame(w, h, name):
    """Under the picture, which fades out to the right: there it is black glass for the text."""
    t = Tex(w, h)
    d = round_box(t.x, t.y, 3, 3, w - 3, h - 3, 3)
    t.over("#0D0E0E", cov(t, d) * 0.96 * smooth(60, 640, t.x))
    t.over("#000000", cov(t, d) * clip(1 + d / 26) ** 2 * 0.6)
    t.over("#000000", line(t, d + 1, 2) * 0.8)
    return t.over(STEEL, line(t, d + 1, 2) * 0.32 * smooth(0.8, 0, facing_up(d)))
