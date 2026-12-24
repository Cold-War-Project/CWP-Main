"""Pictures of the mod's own windows (gfx/interface/cwp_*) whose first version has brass, leather or colours:
the signs in the sidebar, the frame, the chair and the shadow of a portrait, the socket of a signal lamp.
Everything else in those folders is black, white and lamps already and is used as it is."""
import numpy as np

from base import CORE, LAMP, SIGN, STEEL, bulb, cov, facing_up, line, ring
from build import tex
from paint import Tex, box, clip, cut_box, ellipse, polygon, round_box, smooth
from signs import Pen, glyph, join, less, meet, over, padlock, register, sign, star

UI = "cwp_ui/"


# --- signs of the sidebar ----------------------------------------------------------------------------------
@sign
def assembly(p):
    """The world between two branches: the organizations of nations."""
    q = p.at(50, 45, 0.56)
    ball = less(q.disc(50, 50, 46), np.abs(q.disc(50, 50, 25)) - 3.6, *[q.line((50, 50), (50 + 60 * np.sin(a), 50 - 60 * np.cos(a)), w=7)
                                                                        for a in np.radians((0, 60, 120, 180, 240, 300))])
    leaves = [p.egg(50 + s * 41 * np.sin(a), 48 - 41 * np.cos(a), 5.6, 12, s * (np.degrees(a) - 26)) for s in (-1, 1)
              for a in np.radians((52, 80, 108, 136))]
    stalk = [p.bow(50, 48, 41, 5, a, b) for a, b in ((140, 172), (188, 220))]
    return join(ball * 0.56, *leaves, *stalk)


@sign
def sputnik(p):
    """The first satellite: a ball with four rods."""
    ball = less(p.disc(64, 38, 25), p.bow(64, 38, 15, 5, 280, 350))
    return over(ball, join(*[p.line((64, 38), end, w=6.5) for end in ((4, 40), (8, 66), (34, 94), (62, 97))]))


@sign
def spy(p):
    """A hat, dark glasses and a turned up collar."""
    hat = join(p.poly((30, 30), (34, 6), (44, 2), (50, 6), (56, 2), (66, 6), (70, 30), r=2), p.egg(50, 34, 45, 7.5))
    glasses = join(p.rect(22, 47, 46, 62, 7), p.rect(54, 47, 78, 62, 7), p.rect(40, 48, 60, 53))
    collar = join(p.poly((20, 72), (44, 98), (6, 98), (8, 84), r=1), p.poly((80, 72), (56, 98), (94, 98), (92, 84), r=1))
    return join(hat, glasses, collar)


@sign
def trefoil(p):
    a = np.degrees(np.arctan2(p.x - 50, 50 - p.y)) % 120
    wing = np.maximum(np.abs(a - 60) - 30, 0) * np.pi / 180 * np.hypot(p.x - 50, p.y - 50)
    inside = np.minimum(30 - np.abs(a - 60), 60) * np.pi / 180 * np.hypot(p.x - 50, p.y - 50)
    d = np.where(wing > 0, wing, -inside)
    return join(p.disc(50, 50, 8.5), meet(d, p.disc(50, 50, 47), -p.disc(50, 50, 15)))


@sign
def two_worlds(p):
    """The globe torn in two halves, one of them dark."""
    crack = ((56, -4), (40, 34), (58, 44), (38, 104))
    west = p.poly((-20, -20), *crack, (-20, 120))
    east = p.poly((120, -20), *crack, (120, 120))
    lines = [np.abs(p.y - 50) - 2.6, np.abs(p.disc(50, -14, 46)) - 2.6, np.abs(p.disc(50, 114, 46)) - 2.6, np.abs(p.egg(50, 50, 24, 46)) - 2.6]
    light = less(meet(p.disc(46, 47, 44), west + 4), *lines)
    dark = meet(p.disc(54, 53, 44), east + 4)
    dark = join(less(dark, dark + 6), meet(dark, join(*lines) + 0.6))
    return join(light, dark)


@sign
def file_lock(p):
    folder = p.poly((6, 12), (40, 12), (48, 24), (94, 24), (94, 90), (6, 90), r=1)
    return less(folder, padlock(p.at(50, 57, 0.52)) * 0.52)


@sign
def armoury(p):
    """An aircraft over the crate it comes in."""
    crate = less(p.rect(14, 60, 86, 96, 1), p.rect(20, 75, 80, 80), p.rect(30, 60, 35, 96), p.rect(65, 60, 70, 96))
    return over(glyph("jet-fighter", p.at(52, 33, 0.70)) * 0.70, crate)


register("windows.tsv")


# --- portraits ---------------------------------------------------------------------------------------------
def opening(t, grow=0.0):
    """The window of the frame: a square with cut corners."""
    return cut_box(t.x, t.y, 10 - grow, 10 - grow, 134 + grow, 134 + grow, 14 + grow * 0.6)


def light_from_above(t, x=72.0, power=1.0):
    """The cone of the lamps in a dark room, and its pool on the floor."""
    half = 20 + (t.y - 10) * 0.30
    cone = np.exp(-np.square(np.maximum(np.abs(t.x - x) - half * 0.55, 0) / (half * 0.45))) * clip(1.1 - t.y / 190)
    t.light(LAMP, 0.115 * power * cone)
    return t


@tex(UI + "portrait/empty.dds", size=(144, 144))
def empty_chair(w, h, name):
    """Nobody has been chosen: a chair stands empty under the lamps."""
    t = Tex(w, h, "#0B0C0B", ss=2)
    light_from_above(t)
    pool = ellipse(t.x, t.y, 72, 126, 50, 11)
    t.light(LAMP, 0.16 * np.exp(-np.square(np.maximum(pool, 0) / 9)))
    t.over("#000000", 0.75 * np.exp(-np.square(np.maximum(ellipse(t.x, t.y, 72, 128, 26, 4), 0) / 5)))

    def part(d, face="#151615", rim=0.62, width=2.0):
        t.over("#000000", 0.70 * np.exp(-np.square(np.maximum(d, 0) / 3)))
        t.over(face, cov(t, d))
        t.light(LAMP, cov(t, d) * 0.10 * smooth(100, 30, t.y))
        t.over(LAMP, line(t, d + width * 0.6, width) * smooth(0.35, 1.0, facing_up(d)) * rim)
    for foot in (-27, -15, 0, 15, 27):                                      # five feet with castors
        y = 127 + (3 if foot == 0 else -1 if abs(foot) == 27 else 2)
        part(polygon(t.x, t.y, ((70, 113), (74, 113), (72 + foot + 2, y), (72 + foot - 2, y))) - 1.2, rim=0.35, width=1.4)
        part(ellipse(t.x, t.y, 72 + foot, y + 1.5, 3.6, 3), rim=0.45, width=1.2)
    part(box(t.x, t.y, 69, 96, 75, 116), rim=0.5)                            # post
    part(round_box(t.x, t.y, 45, 24, 99, 88, 11), "#191B1A", 0.90, 2.6)      # back
    back = round_box(t.x, t.y, 45, 24, 99, 88, 11)
    for x in (58.5, 72, 85.5):                                               # stitched panels
        t.over("#000000", cov(t, back + 5) * 0.55 * np.exp(-np.square((t.x - x) / 1.5)))
        t.over(LAMP, cov(t, back + 5) * 0.12 * np.exp(-np.square((t.x - x - 2.2) / 1.2)) * smooth(88, 30, t.y))
    t.over(CORE, cov(t, back + 3) * 0.20 * np.exp(-np.square((t.y - 32) / 5)) * np.exp(-np.square((t.x - 72) / 22)))
    part(round_box(t.x, t.y, 40, 82, 104, 98, 7), "#1B1D1C", 0.80, 2.4)      # seat
    for s in (-1, 1):                                                        # arms
        x = 72 + s * 35
        part(round_box(t.x, t.y, x - 2.6, 66, x + 2.6, 92, 2), rim=0.3)
        part(round_box(t.x, t.y, x - 5, 60, x + 5, 68, 4), "#1B1D1C", 0.95, 2.4)
    return t.cut(cov(t, opening(t, 1)))


@tex(UI + "portrait/silhouette.dds", size=(144, 144))
def shadow(w, h, name):
    """Somebody whose face is not known."""
    t = Tex(w, h, "#101211", ss=2)
    light_from_above(t, power=1.6)
    t.light(LAMP, 0.10 * np.exp(-np.square(np.hypot((t.x - 72) / 44, (t.y - 66) / 44))))
    head = join(ellipse(t.x, t.y, 72, 55, 18, 23), round_box(t.x, t.y, 63, 66, 81, 92, 4))
    body = join(round_box(t.x, t.y, 26, 92, 118, 170, 24), polygon(t.x, t.y, ((60, 84), (84, 84), (104, 96), (104, 130), (40, 130), (40, 96))))
    d = join(head, body)
    t.over("#000000", 0.5 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over("#050605", cov(t, d))
    t.over(LAMP, line(t, d + 1.2, 2.2) * smooth(0.30, 1.0, facing_up(d)) * 0.75)
    return t.cut(cov(t, opening(t, 1)))


@tex(UI + "portrait/frame.dds", size=(144, 144))
def portrait_frame(w, h, name):
    t = Tex(w, h, ss=2)
    d = opening(t, 4)
    band = np.abs(opening(t, 2)) - 3
    t.over("#000000", 0.55 * np.exp(-np.square(np.maximum(d, 0) / 3)) * cov(t, -opening(t)))
    t.over("#1D1F1E", cov(t, band))
    ring(t, d + 1, 2, 0.75, 0.18)
    ring(t, opening(t) - 1, 1.6, 0.10, 0.38)
    t.over("#000000", cov(t, opening(t)) * 0.55 * np.exp(-np.square(np.maximum(-opening(t), 0) / 4)) * smooth(60, 10, t.y))
    return t


@tex(UI + "lamps/socket.dds", size=(64, 64))
def socket(w, h, name):
    """The same socket as on the frames, 26 px wide, with the glass of a lamp that is off."""
    return bulb(Tex(w, h, ss=2), 32, 32, 18.5, on=0.0)
