"""The model factory_light, built by tools/3d/factories.py, which also paints its texture."""
from factories import *


def build(sheet, level):
    p = Part(sheet, level)
    # Production block.
    x0, x1, y0, y1, floor = -0.90, 0.90, -0.10, 0.70, 0.13
    top = 0.03 + 2 * floor
    p.box(x0, y0, x1, y1, DEEP, 0.03, "concrete")
    p.box(x0, y0, x1, y1, 0.03, top, "white", storeys=2)
    p.flat(x0, y0, x1, y1, top, "accent", 0.012, 0.035, "concrete")
    roof = top + 0.035
    for k in range(5):  # skylight ridges across the roof
        x = -0.72 + k * 0.30
        a, b, h = x - 0.05, x + 0.05, roof + 0.045
        if level < 2:
            p.quad([(a, 0.62, roof), (a, 0.02, roof), (x, 0.02, h), (x, 0.62, h)], "north", 1)
            p.quad([(b, 0.02, roof), (b, 0.62, roof), (x, 0.62, h), (x, 0.02, h)], "north", 1)
            p.poly([(a, 0.02, roof), (b, 0.02, roof), (x, 0.02, h)], "accent", 0, (a, b), roof, h, 0.1)
            p.poly([(b, 0.62, roof), (a, 0.62, roof), (x, 0.62, h)], "accent", 0, (a, b), roof, h, 0.1)
        else:
            p.quad([(a, 0.02, roof + 0.01), (b, 0.02, roof + 0.01), (b, 0.62, roof + 0.01), (a, 0.62, roof + 0.01)], "north", 0.2)
    # Rooftop plant.
    p.box(0.60, 0.22, 0.84, 0.58, roof, roof + 0.10, "concrete", top="roof")
    if level < 2:
        for y in (0.31, 0.49):
            p.drum(0.72, y, roof + 0.10, roof + 0.135, 0.065, "accent", cap="roof")
    if level == 0:
        for k in range(4):
            p.box(-0.60 + k * 0.30, 0.10, -0.54 + k * 0.30, 0.18, roof, roof + 0.05, "concrete", top="roof")
            p.tube((-0.57 + k * 0.30, 0.17, roof + 0.03), (-0.57 + k * 0.30, 0.52, roof + 0.03), 0.013, "concrete", caps="concrete")
    # Office front, a storey taller, with a stair tower and a canopy.
    ox0, ox1, oy0, oy1 = -0.72, 0.12, -0.44, -0.10
    otop = 0.03 + 3 * floor
    p.box(ox0, oy0, ox1, oy1 + 0.12, DEEP, 0.03, "concrete")
    p.box(ox0, oy0, ox1, oy1 + 0.12, 0.03, otop, "white", storeys=3)
    p.flat(ox0, oy0, ox1, oy1 + 0.12, otop, "accent", 0.012, 0.03, "concrete")
    p.box(ox1 - 0.14, oy0 - 0.05, ox1 + 0.03, oy0 + 0.16, DEEP, otop + 0.10, "brick", storeys=3)
    p.flat(ox1 - 0.14, oy0 - 0.05, ox1 + 0.03, oy0 + 0.16, otop + 0.10, "concrete", 0.008, 0.025)
    if level < 2:
        p.box(-0.46, oy0 - 0.014, -0.16, oy0, 0.0, 0.085, "entrance", ends="concrete")
    p.box(-0.52, oy0 - 0.17, -0.10, oy0, 0.092, 0.112, "accent", top="roof", below=True)
    if level < 2:
        for x in (-0.50, -0.31, -0.12):
            p.tube((x, oy0 - 0.155, DEEP), (x, oy0 - 0.155, 0.093), 0.007, "concrete")
    # Loading side.
    if level < 2:
        p.box(0.26, y0 - 0.014, 0.86, y0, 0.0, 0.125, "dock", ends="concrete")
    p.box(0.24, y0 - 0.12, 0.88, y0, 0.130, 0.150, "accent", top="roof", below=True)
    if level == 0:
        for x, strip in ((0.36, "accent"), (0.61, "concrete")):
            p.box(x - 0.035, y0 - 0.32, x + 0.035, y0 - 0.13, 0.012, 0.105, strip, top="roof", below=True)
            p.box(x - 0.030, y0 - 0.38, x + 0.030, y0 - 0.33, 0.012, 0.080, "brick", top="roof", below=True)
        for k in range(12):  # staff cars in two rows
            x, y = -0.74 + k % 6 * 0.095, -0.91 + k // 6 * 0.16
            strip = ("brick", "accent", "concrete", "roof", "concrete", "accent", "concrete", "brick", "concrete")[k % 9]
            if k in (4, 7):
                continue
            p.box(x - 0.018, y, x + 0.018, y + 0.09, 0.008, 0.028, strip, top=strip)
            p.box(x - 0.015, y + 0.025, x + 0.015, y + 0.07, 0.028, 0.042, "roof", top=strip)
    # Water tower.
    wx, wy = 0.74, -0.66
    if level < 2:
        for a in range(4):
            c, s = math.cos(math.pi / 4 + a * math.pi / 2), math.sin(math.pi / 4 + a * math.pi / 2)
            p.tube((wx + 0.12 * c, wy + 0.12 * s, DEEP), (wx + 0.08 * c, wy + 0.08 * s, 0.52), 0.010, "accent")
            if level == 0:
                d, e = math.cos(3 * math.pi / 4 + a * math.pi / 2), math.sin(3 * math.pi / 4 + a * math.pi / 2)
                p.tube((wx + 0.112 * c, wy + 0.112 * s, 0.02), (wx + 0.095 * d, wy + 0.095 * e, 0.28), 0.005, "accent")
                p.tube((wx + 0.095 * c, wy + 0.095 * s, 0.28), (wx + 0.081 * d, wy + 0.081 * e, 0.50), 0.005, "accent")
    p.tube((wx, wy, DEEP), (wx, wy, 0.50), 0.020 if level < 2 else 0.045, "concrete")
    p.drum(wx, wy, 0.47, 0.53, 0.035, "concrete", 0.125)
    p.drum(wx, wy, 0.53, 0.68, 0.125, "accent")
    p.drum(wx, wy, 0.68, 0.76, 0.125, "concrete", 0.015, cap="concrete")
    return p.done(), None
