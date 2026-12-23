"""The model factory_sawtooth, built by tools/3d/factories.py, which also paints its texture."""
from factories import *


def build(sheet, level):
    p = Part(sheet, level)
    x0, x1, y0, y1, eave, rise, teeth = -0.92, 0.50, -0.50, 0.62, 0.25, 0.15, 6
    p.box(x0, y0, x1, y1, DEEP, 0.02, "concrete")
    p.box(x0, y0, x1, y1, 0.02, eave, "brickwin")
    w, lean = (x1 - x0) / teeth, 0.025
    for k in range(teeth):
        a = x0 + k * w
        b, top = a + w, eave + rise
        p.quad([(a, y1, eave), (a, y0, eave), (a + lean, y0, top), (a + lean, y1, top)], "north", p.fit("north", y1 - y0, rise))
        p.quad([(b, y0, eave), (b, y1, eave), (a + lean, y1, top), (a + lean, y0, top)], "roof", 1)
        p.poly([(a, y0, eave), (b, y0, eave), (a + lean, y0, top)], "brick", 0, (a, b), eave - 0.03, top + 0.06, 0.125)
        p.poly([(b, y1, eave), (a, y1, eave), (a + lean, y1, top)], "brick", 0, (b, a), eave - 0.03, top + 0.06, 0.125)
        if level < 2:  # pale coping on every ridge and gable: the zigzag must read from afar
            p.tube((a + lean, y0 - 0.012, top), (a + lean, y1 + 0.012, top), 0.012, "concrete", caps="concrete")
            for y in (y0, y1):
                p.tube((a + lean, y, top), (b - 0.004, y, eave + 0.004), 0.012, "concrete")
        if level == 0:
            for y in (-0.22, 0.10, 0.42):  # ridge ventilators
                m = a + 0.62 * w
                z = eave + rise * 0.38 / 0.89
                p.box(m - 0.022, y - 0.03, m + 0.022, y + 0.03, z - 0.03, z + 0.05, "accent", top="roof")
    # Loading bay: platform, shutters, canopy.
    a, b = -0.80, -0.02
    if level < 2:
        p.box(a, y0 - 0.11, b, y0, DEEP, 0.035, "concrete", top="concrete")
        p.box(a, y0 - 0.012, b, y0, 0.035, 0.150, "dock", ends="concrete")
    p.box(a - 0.02, y0 - 0.14, b + 0.02, y0, 0.150, 0.172, "accent", top="roof", below=True)
    if level == 0:
        for k in range(5):
            x = a + 0.01 + k * (b - a - 0.02) / 4
            p.tube((x, y0 - 0.125, 0.0), (x, y0 - 0.125, 0.152), 0.006, "accent")
        for x, strip in ((-0.70, "accent"), (-0.31, "white")):  # trailers backed up to the platform
            p.box(x - 0.035, y0 - 0.30, x + 0.035, y0 - 0.12, 0.012, 0.105, "concrete" if strip == "white" else strip, top="roof", below=True)
            p.box(x - 0.030, y0 - 0.36, x + 0.030, y0 - 0.31, 0.012, 0.080, "brick", top="roof", below=True)
    # Office block.
    ox0, ox1, oy0, oy1, floor = 0.53, 0.91, -0.62, 0.10, 0.115
    p.box(ox0, oy0, ox1, oy1, DEEP, 0.03, "concrete")
    p.box(ox0, oy0, ox1, oy1, 0.03, 0.03 + 3 * floor, "office", storeys=3)
    p.flat(ox0, oy0, ox1, oy1, 0.03 + 3 * floor, "concrete")
    if level < 2:
        p.box(x1 - 0.01, -0.34, ox0 + 0.01, -0.06, DEEP, 0.24, "brick", top="roof")
        p.box(0.62, oy0 - 0.012, 0.82, oy0, 0.0, 0.075, "entrance", ends="concrete")
        p.box(0.59, oy0 - 0.09, 0.85, oy0, 0.080, 0.095, "accent", top="roof", below=True)
        p.box(0.62, -0.20, 0.80, 0.02, 0.40, 0.475, "brick", top="roof")
    # Boiler house and stack.
    p.box(0.55, 0.20, 0.90, 0.62, DEEP, 0.30, "brickwin")
    p.flat(0.55, 0.20, 0.90, 0.62, 0.30, "concrete")
    cx, cy, top = 0.74, 0.44, 1.18
    if level < 2:
        p.box(cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08, 0.31, 0.40, "brick", top="concrete")
        p.drum(cx, cy, 0.40, top - 0.04, 0.062, "brick", 0.044)
        p.drum(cx, cy, top - 0.04, top, 0.046, "concrete", 0.054, cap="roof")
        for z in (0.98, 1.06):
            p.drum(cx, cy, z, z + 0.022, 0.054, "concrete")
    else:
        p.drum(cx, cy, 0.31, top, 0.066, "brick", 0.050, cap="roof")
    if level == 0:
        p.tube((0.60, 0.30, 0.31), (0.60, 0.30, 0.45), 0.022, "accent", 6, "roof")
        p.tube((0.60, 0.52, 0.31), (0.60, 0.52, 0.45), 0.022, "accent", 6, "roof")
        p.drum(0.71, -0.42, 0.40, 0.42, 0.055, "concrete")  # water tank on the office roof
        p.drum(0.71, -0.42, 0.42, 0.52, 0.065, "accent", cap="concrete")
        for x in (-0.86, -0.38, 0.10, 0.44):  # downpipes at the back
            p.tube((x, y1 + 0.008, 0.0), (x, y1 + 0.008, eave), 0.006, "accent")
    return p.done(), {"locator_chimney": (cx, cy, top)}
