#!/usr/bin/env python3
"""The journal icons of the strategic forces, the nuclear balance, the atomic monopoly and the nuclear programme,
and of the space program and the highway program, in the flat style of event_military and event_scales.

    python3 -B tools/icon_art/nuclear_icons.py [output folder, default gfx/interface/icons/event_icons]

Drawn with Pillow. Coordinates are texture pixels (152 x 152)."""
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import to_dds

SIZE, SS = 152, 8
LIGHT, DARK = (219, 215, 201), (142, 142, 127)


class Icon:
    def __init__(self):
        self.parts = {LIGHT: self._mask(), DARK: self._mask()}

    @staticmethod
    def _mask():
        return Image.new('L', (SIZE * SS, SIZE * SS), 0)

    def poly(self, pts, colour=LIGHT):
        """Fill in one colour and take the other away; None cuts a gap."""
        for key, mask in self.parts.items():
            ImageDraw.Draw(mask).polygon([(x * SS, y * SS) for x, y in pts], fill=255 if key == colour else 0)

    def box(self, x0, y0, x1, y1, colour=LIGHT):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], colour)

    def missile(self, x, y, long, wide, turn=0.0):
        """Nose at the top, the middle at x, y; `turn` in degrees, clockwise."""
        a = math.radians(turn)

        def put(pts, colour):
            self.poly([(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
                       for px, py in pts], colour)

        r, top, low = wide / 2, -long / 2, long / 2
        nose = 1.75 * wide
        gap = max(2.6, wide * 0.09)
        side = [(r * math.sin(t * math.pi / 40), top + nose * (1 - math.cos(t * math.pi / 40))) for t in range(21)]
        tail = low - 0.42 * wide
        for s in (-1, 1):
            put([(s * r * 0.9, tail - 1.55 * wide), (s * r * 2.15, tail - 0.25 * wide), (s * r * 2.15, low), (s * r * 0.9, tail)], DARK)
        put([(-r - gap, top + nose), (r + gap, top + nose), (r + gap, tail + gap), (-r - gap, tail + gap)], None)
        put(side + [(r, tail)] + [(-r, tail)] + [(-px, py) for px, py in reversed(side)], LIGHT)
        put([(-r * 0.62, tail + gap), (r * 0.62, tail + gap), (r * 0.86, low), (-r * 0.86, low)], DARK)
        for at in (top + nose, top + nose + 1.9 * wide):
            if at < tail - wide * 0.5:
                put([(-r - 1, at), (r + 1, at), (r + 1, at + gap), (-r - 1, at + gap)], None)

    def save(self, path):
        full = ImageChops.lighter(self.parts[LIGHT], self.parts[DARK])
        small = full.resize((SIZE, SIZE), Image.BOX)
        shade = small.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * 0.75))
        out = Image.merge('RGBA', [Image.new('L', (SIZE, SIZE), 0)] * 3 + [shade])
        rgb = Image.composite(Image.new('RGB', full.size, LIGHT), Image.new('RGB', full.size, DARK), self.parts[LIGHT])
        rgb = rgb.resize((SIZE, SIZE), Image.BOX).convert('RGBA')
        rgb.putalpha(small)
        out = Image.alpha_composite(out, rgb)
        to_dds.save(out, path)


def forces():
    icon = Icon()
    icon.missile(86, 66, 148, 32, 45)
    return icon


def balance():
    """A pair of scales with a missile on either pan."""
    icon = Icon()
    icon.box(71, 26, 81, 128, DARK)
    icon.box(46, 128, 106, 138, DARK)
    icon.box(12, 20, 140, 30)
    icon.poly([(76 + 9 * math.cos(i * math.pi / 16), 18 + 9 * math.sin(i * math.pi / 16)) for i in range(32)])
    for x in (36, 116):
        for s in (-1, 1):
            icon.poly([(x + s * 1, 30), (x + s * 4, 30), (x + s * 29, 104), (x + s * 25, 104)], DARK)
        icon.missile(x, 74, 62, 14)
        icon.poly([(x + 32 * math.cos(i * math.pi / 24), 106 + 17 * math.sin(i * math.pi / 24)) for i in range(25)])
    return icon


def ellipse(x, y, rx, ry, start=0, end=360):
    return [(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in range(start, end + 1, 3)]


def cloud():
    """The mushroom cloud of a test."""
    icon = Icon()
    stem = [(62, 66), (65, 92), (60, 114), (46, 130), (106, 130), (92, 114), (87, 92), (90, 66)]
    icon.poly(stem, DARK)
    for x, y, rx, ry in ((34, 132, 20, 9), (118, 132, 20, 9), (76, 134, 34, 11)):
        icon.poly(ellipse(x, y, rx, ry))
    icon.poly(ellipse(76, 97, 34, 9), None)
    icon.poly(ellipse(76, 95, 31, 7))
    icon.poly(stem[:2] + [(65, 100), (87, 100)] + stem[-2:], DARK)
    icon.poly(ellipse(76, 70, 42, 10), DARK)
    for x, y, r in ((36, 50, 21), (116, 50, 21), (54, 32, 21), (98, 32, 21), (76, 25, 20), (76, 48, 26)):
        icon.poly(ellipse(x, y, r, r * 0.92))
    for x, y, r in ((52, 47, 17), (103, 43, 14)):
        for d in range(3):
            icon.poly(ellipse(x, y, r, r * 0.9, 20, 160) + list(reversed(ellipse(x, y - 3.2, r, r * 0.9, 20, 160))), DARK)
    return icon


def trefoil():
    """The sign for radiation, in a ring."""
    icon = Icon()
    icon.poly(ellipse(76, 76, 68, 68), DARK)
    icon.poly(ellipse(76, 76, 60, 60), None)
    for a in (30, 150, 270):
        icon.poly(ellipse(76, 76, 53, 53, a + 30, a + 90) + list(reversed(ellipse(76, 76, 18, 18, a + 30, a + 90))))
    icon.poly(ellipse(76, 76, 11, 11))
    return icon


def band(x0, y0, x1, y1, wide):
    """A straight bar of one width."""
    a = math.atan2(y1 - y0, x1 - x0)
    dx, dy = -math.sin(a) * wide / 2, math.cos(a) * wide / 2
    return [(x0 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1 - dx, y1 - dy), (x0 - dx, y0 - dy)]


def satellite():
    """The first satellite: a ball with four long aerials swept back."""
    icon = Icon()
    for x, y in ((142, 76), (134, 112), (76, 142), (110, 136)):
        icon.poly(band(50, 50, x, y, 8), DARK)
        icon.poly(ellipse(x, y, 5, 5), DARK)
    icon.poly(ellipse(50, 50, 45, 45), None)
    icon.poly(ellipse(50, 50, 40, 40))
    icon.poly(band(20, 80, 80, 20, 5), None)
    icon.poly(ellipse(38, 34, 9, 9), DARK)
    return icon


def highway():
    """A highway that runs to the horizon under a bridge."""
    icon = Icon()
    icon.poly([(60, 46), (92, 46), (144, 142), (8, 142)])
    for t0, t1 in ((0.10, 0.24), (0.38, 0.58), (0.74, 1.0)):
        at = [(76 + s * (2.5 + 4.5 * t), 46 + 96 * t) for t, s in ((t0, -1), (t0, 1), (t1, 1), (t1, -1))]
        icon.poly(at, None)
    icon.box(6, 24, 146, 40, DARK)
    for x in (20, 122):
        icon.box(x, 40, x + 10, 74, DARK)
    return icon


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'gfx/interface/icons/event_icons')
    forces().save(os.path.join(folder, 'cwp_nw_forces.dds'))
    balance().save(os.path.join(folder, 'cwp_nw_balance.dds'))
    cloud().save(os.path.join(folder, 'cwp_atomic_monopoly.dds'))
    trefoil().save(os.path.join(folder, 'cwp_nuclear_programme.dds'))
    satellite().save(os.path.join(folder, 'cwp_space_program.dds'))
    highway().save(os.path.join(folder, 'cwp_interstate_highway.dds'))
