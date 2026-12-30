#!/usr/bin/env python3
"""Draw the emblems and vote marks of the organizations tab (gfx/interface/cwp_orgs/*.dds), and the UN, NATO, IMF, Warsaw
Pact and central bank emblems in gfx/interface/icons/cwp_icons.

Own drawings: symbols of each organization's subject, not copies of its registered emblem. The emblems in cwp_icons are the
mod's older pictures (tools/intl_orgs/art), with thicker lines, because journal entries and the tabs show them at 24 to
50 pixels; the Warsaw Pact's is a drawing of its star and handshake. All have the flat bone color of the signs in the
sidebar. Run from the mod root; needs
Pillow.
"""
import math
import os
import struct
from PIL import Image, ImageDraw, ImageFilter

N = 1024            # drawing size; saved at 128
OUT = "gfx/interface/cwp_orgs"
ICONS = "gfx/interface/icons/cwp_icons"
ART = "tools/intl_orgs/art"
BONE = (218, 214, 200)
# Pixels (of 1024) that the older emblems grow on every side
GROW = {"united_nations": 4, "nato": 5, "imf": 0, "imf_seal": 4, "central_bank": 0}
C = N / 2


def pol(r, deg, cx=C, cy=C):
    a = math.radians(deg - 90)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


class Pen:
    def __init__(self):
        self.im = Image.new("L", (N, N), 0)
        self.d = ImageDraw.Draw(self.im)

    def ring(self, r, w, cx=C, cy=C):
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=w)

    def disc(self, r, cx=C, cy=C, f=255):
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f)

    def star(self, r, cx, cy, turn=0, inner=0.382, f=255):
        self.d.polygon([pol(r if i % 2 == 0 else r * inner, turn + i * 36, cx, cy) for i in range(10)], fill=f)

    def poly(self, pts, f=255):
        self.d.polygon(pts, fill=f)

    def line(self, pts, w, f=255):
        self.d.line(pts, fill=f, width=w, joint="curve")

    def laurel(self, r, start, end, n):
        for side in (1, -1):
            self.d.arc([C - r, C - r, C + r, C + r], *((90 - side * 0 + 6, 90 + 130) if side == 1 else (90 - 130, 84)),
                       fill=255, width=10)
            for i in range(n):
                t = 180 + side * (start + (end - start) * i / (n - 1))
                for off, lean in ((26, 34), (-26, -34)):
                    x, y = pol(r + off, t)
                    leaf = Image.new("L", (N, N), 0)
                    ld = ImageDraw.Draw(leaf)
                    ld.ellipse([x - 14, y - 40, x + 14, y + 40], fill=255)
                    leaf = leaf.rotate(-(t + side * lean + (0 if off > 0 else side * 10)), center=(x, y))
                    self.im.paste(255, mask=leaf)
            self.d = ImageDraw.Draw(self.im)


def scale(pts, x0, y0, s):
    return [(x0 + x * s, y0 + y * s) for x, y in pts]


AFRICA = [(30, 5), (45, 3), (52, 8), (62, 11), (72, 10), (77, 12), (82, 24), (90, 38), (103, 37), (99, 47), (87, 61),
          (84, 70), (87, 82), (78, 90), (78, 97), (72, 106), (63, 117), (54, 119), (50, 108), (46, 95), (48, 84),
          (43, 72), (43, 63), (37, 57), (27, 59), (15, 58), (5, 46), (4, 36), (11, 23), (20, 11)]
MADAGASCAR = [(103, 82), (106, 88), (100, 105), (95, 104), (96, 92)]
N_AMERICA = [(2, 14), (14, 8), (34, 10), (48, 6), (56, 14), (50, 22), (62, 18), (72, 28), (62, 36), (56, 44), (52, 54),
             (44, 54), (40, 60), (46, 66), (52, 70), (58, 78), (50, 74), (38, 68), (30, 58), (22, 46), (18, 32), (8, 24)]
S_AMERICA = [(58, 78), (70, 78), (82, 88), (96, 96), (92, 110), (84, 122), (76, 134), (70, 146), (70, 158), (64, 152),
             (62, 134), (60, 118), (52, 104), (52, 90)]


def world_bank(p):
    p.ring(400, 26)
    for r in (140, 285):
        p.d.ellipse([C - r, C - 400, C + r, C + 400], outline=255, width=20)
    p.line([(C, C - 400), (C, C + 400)], 20)
    for y, h in ((-210, 340), (0, 400), (210, 340)):
        p.line([(C - h, C + y), (C + h, C + y)], 20)


def trade(p):
    p.ring(420, 22)
    for s in (1, -1):       # two opposed arrows
        y = C - s * 120
        a = [(-260, -45), (90, -45), (90, -120), (280, 0), (90, 120), (90, 45), (-260, 45)]
        p.poly([(C + s * x, y + yy) for x, yy in a])


def europe(p):
    for i in range(12):
        x, y = pol(340, i * 30)
        p.star(82, x, y)


def comecon(p):
    for i in range(12):
        a = i * 30
        p.poly([pol(330, a - 9), pol(430, a - 6), pol(430, a + 6), pol(330, a + 9)])
    p.ring(350, 70)
    p.star(235, C, C)


def arab_league(p):
    p.laurel(395, 14, 128, 9)
    p.disc(235, C, C - 20)
    p.disc(200, C + 75, C - 55, 0)
    for i in range(3):
        p.star(38, C + 40 + i * 62, C - 20 + (i % 2) * 0, 0)


def oau(p):
    p.laurel(400, 14, 128, 9)
    p.poly(scale(AFRICA, C - 262, C - 330, 5.0))
    p.poly(scale(MADAGASCAR, C - 262, C - 330, 5.0))


def oas(p):
    p.ring(420, 22)
    p.poly(scale(N_AMERICA, C - 235, C - 385, 4.8))
    p.poly(scale(S_AMERICA, C - 235, C - 385, 4.8))


def asean(p):               # a bound sheaf of rice
    p.ring(420, 22)
    for i in range(-4, 5):
        top = C + i * 62
        bottom = C + i * 46
        waist = C + i * 13
        p.d.line([(top, C - 180), (waist + i * 4, C + 30), (waist, C + 80), (bottom, C + 260)], fill=255, width=18,
                 joint="curve")
        for k in range(3):
            y = C - 180 - k * 40 + abs(i) * 14
            x = top + i * k * 5
            p.d.ellipse([x - 17, y - 28, x + 17, y + 24], fill=255)
    p.d.rectangle([C - 95, C + 36, C + 95, C + 76], fill=255)


# Two hands and their cuffs, in a circle of radius 490 about (490, 490), and the lines between thumb and fingers
HANDS = [(0, 366), (220, 366), (290, 312), (400, 292), (490, 304), (570, 276), (670, 312), (785, 370), (980, 370),
         (980, 626), (785, 626), (735, 672), (690, 700), (620, 722), (560, 748), (510, 756), (450, 784), (400, 755),
         (345, 745), (300, 738), (250, 705), (196, 664), (190, 620), (0, 620)]
GRIP = [[(480, 312), (416, 348), (372, 462), (402, 492), (462, 470), (522, 378), (598, 392), (735, 520), (735, 660)],
        [(250, 700), (330, 620)], [(345, 745), (450, 620)], [(430, 762), (560, 640)]]


def warsaw_pact(p):         # the red star behind a clasp of hands
    p.star(530, C, C + 48)
    p.disc(330, C, C + 20)
    p.disc(282, C, C + 20, 0)
    k = 290 / 490
    at = lambda pts: scale(pts, C - 290, C + 20 - 510 * k, k)
    p.poly(at(HANDS))
    for line in GRIP:
        p.line(at(line), 24, 0)


def seat_permanent(p):
    p.star(500, C, C + 30)


def seat_elected(p):
    p.star(500, C, C + 30)
    p.star(300, C, C + 30, f=0)


def bone(mask):
    im = Image.new("RGB", (N, N), BONE)
    im.putalpha(mask)
    return im


def mark(color, sign):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = tuple(int(c * 0.35) for c in color)
    d.ellipse([60, 60, N - 60, N - 60], fill=dark + (255,))
    d.ellipse([120, 120, N - 120, N - 120], fill=color + (255,))
    w = (250, 250, 246, 255)
    if sign == "yes":
        d.line([(300, 530), (450, 680), (730, 350)], fill=w, width=110, joint="curve")
    elif sign == "no":
        d.line([(340, 340), (684, 684)], fill=w, width=110)
        d.line([(684, 340), (340, 684)], fill=w, width=110)
    elif sign == "abstain":
        d.line([(310, C), (714, C)], fill=w, width=110)
    elif sign == "wait":
        for x in (330, 512, 694):
            d.ellipse([x - 58, C - 58, x + 58, C + 58], fill=w)
    return im


def save(im, name, size, out=OUT):
    """Uncompressed 32-bit DDS with all mip levels (Pillow writes none), so small sizes stay smooth."""
    levels, n = [], size
    while n >= 1:
        r, g, b, a = im.resize((n, n), Image.LANCZOS).split()
        levels.append(Image.merge("RGBA", (b, g, r, a)).tobytes())
        n //= 2
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x2100F, size, size, size * 4, 0, len(levels))
    head += struct.pack("<2I4x5I", 32, 0x41, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    assert len(head) == 128
    with open(os.path.join(out, name + ".dds"), "wb") as f:
        f.write(head + b"".join(levels))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (world_bank, trade, europe, comecon, arab_league, oau, oas, asean):
        p = Pen()
        f(p)
        save(bone(p.im), f.__name__, 128)
    for f in (seat_permanent, seat_elected):
        p = Pen()
        f(p)
        save(bone(p.im), f.__name__, 64)
    # Vote marks: the shared signal colors (green ready, red against, gray off, amber under way).
    for n, c in (("yes", (79, 175, 105)), ("no", (205, 62, 50)), ("abstain", (118, 128, 132)), ("wait", (226, 156, 40))):
        save(mark(c, n), "vote_" + n, 64)
    for name, grow in GROW.items():
        mask = Image.open(os.path.join(ART, name + ".png")).convert("L").resize((N, N), Image.LANCZOS)
        if grow:
            mask = mask.filter(ImageFilter.MaxFilter(2 * grow + 1))
        save(bone(mask), name, 128, ICONS)
    p = Pen()
    warsaw_pact(p)
    save(bone(p.im), "warsaw_pact", 128, ICONS)
