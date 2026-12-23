"""The model factory_vehicle, built by tools/3d/factories.py, which also paints its texture."""
from factories import *


def build(sheet, level):
    p = Part(sheet, level)
    x0, wide, y0, y1, eave, rise = -0.90, 0.525, -0.46, 0.74, 0.205, 0.20
    for k in range(3):
        a, b = x0 + k * (wide + 0.02), x0 + k * (wide + 0.02) + wide
        p.box(a, y0, b, y1, DEEP, 0.0, "concrete")
        p.side((a, y0), (b, y0), 0.0, eave, "brick")
        p.side((b, y1), (a, y1), 0.0, eave, "brickwin")
        if k == 2:
            p.side((b, y0), (b, y1), 0.0, eave, "brickwin")
        if k == 0:
            p.side((a, y1), (a, y0), 0.0, eave, "brickwin")
        p.vault(a, y0, b, y1, eave, rise, "sheet", "north", "north", "brick")
        # Sliding doors on a rail, a leaf thicker than the wall.
        p.box(a + 0.045, y0 - 0.016, b - 0.045, y0, DEEP, 0.0, "concrete")
        p.box(a + 0.045, y0 - 0.016, b - 0.045, y0, 0.0, 0.185, "hangar", ends="concrete", top="concrete")
        if level < 2:
            p.portal(a - 0.002, b + 0.002, y0 - 0.026, y0 + 0.03, eave, rise, 0.012, "concrete")
            p.box(a, y0 - 0.026, b, y0, 0.186, eave + 0.008, "accent", top="concrete", below=True)
            for c in (a, b - 0.034):
                p.box(c, y0 - 0.026, c + 0.034, y0, DEEP, 0.186, "concrete")
        if level == 0:
            for y in (-0.20, 0.14, 0.48):  # ventilators on the crown
                m = (a + b) / 2
                p.drum(m, y, eave + rise - 0.01, eave + rise + 0.035, 0.020, "concrete", sides=8)
                p.drum(m, y, eave + rise + 0.035, eave + rise + 0.055, 0.032, "roof", 0.012, cap="roof", sides=8)
            for y in (-0.05, 0.32):  # stiffening ribs over the sheets
                p.portal(a - 0.001, b + 0.001, y, y + 0.02, eave, rise, 0.006, "concrete")
    for k in (1, 2):  # valley gutters close the slit between the halls
        x = x0 + k * (wide + 0.02) - 0.02
        p.box(x - 0.005, y0 - 0.005, x + 0.025, y1 + 0.005, DEEP, eave + 0.02, "concrete", top="roof")
    # Workshops and offices along the right side, with a look-out room.
    ax, bx, top = x0 + 3 * wide + 0.04 + 0.006, 0.92, 0.03 + 2 * 0.115
    p.box(ax, -0.60, bx, 0.50, DEEP, 0.03, "concrete")
    p.box(ax, -0.60, bx, 0.50, 0.03, top, "office", storeys=2)
    p.flat(ax, -0.60, bx, 0.50, top, "concrete", 0.010)
    p.box(ax + 0.02, -0.56, bx - 0.02, -0.36, top + 0.03, top + 0.16, "brick")
    p.box(ax + 0.01, -0.57, bx - 0.01, -0.35, top + 0.16, top + 0.24, "north", below=True)
    p.flat(ax + 0.01, -0.57, bx - 0.01, -0.35, top + 0.24, "accent", 0.012, 0.022)
    if level == 0:
        p.tube((ax + 0.08, -0.42, top + 0.26), (ax + 0.08, -0.42, top + 0.42), 0.005, "concrete")
        for y in (-0.15, 0.12, 0.38):
            p.box(ax + 0.05, y - 0.04, bx - 0.05, y + 0.04, top + 0.03, top + 0.075, "accent", top="roof")
    # Apron in front of the doors.
    if level < 2:
        p.box(x0, -0.88, x0 + 3 * wide + 0.04, y0 - 0.026, DEEP, 0.012, "concrete", top="roof")
    return p.done(), None
