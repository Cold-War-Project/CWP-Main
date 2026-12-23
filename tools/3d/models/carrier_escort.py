"""The model carrier_escort, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def fleet_carrier(sheet, level, long=16.0, k=1.0, name=""):
    p = docks.Part(sheet)
    z, h = 0.98 if k == 1.0 else 0.74, long / 2
    w = 0.98 * k
    outline = [(-w * 0.72, -h), (w * 0.72, -h), (w, -h * 0.80), (w * 1.12, -h * 0.30), (w * 1.12, h * 0.45), (w, h * 0.80), (w * 0.84, h), (-w * 0.84, h), (-w, h * 0.80), (-w * 1.08, h * 0.4), (-w * 1.08, -h * 0.4), (-w, -h * 0.80)]
    flat_top(p, level, long, outline, z, ((0, h * 0.97), (0, -h * 0.97), w * 0.70), ((-0.30, -h * 0.52, 0.30, -h * 0.52 + 0.7), (-0.30, h * 0.48, 0.30, h * 0.48 + 0.7)), 1.55 * k)
    x = -w * 0.92
    top = island(p, level, x, -0.95 * k, 0.75 * k, 0.32 * k + 0.04, z, 3 if k == 1.0 else 2, 0.19)
    funnel(p, level, 0.38 * k, 0.26 * k, 0.62 * k, top - 0.18, top + 0.24, 0.03, x)
    lattice(p, level, -0.30 * k, top, top + 0.70 * k, 0.20, 0.08, x)
    air_search(p, level, -0.30 * k, top + 0.68 * k, 0.40 * k, 0.16, x)
    count = 5 if k == 1.0 else 3
    for i in range(count):  # propeller aircraft ranged aft
        for side in (-1, 1):
            jet(p, level, side * 0.42 * k, h * (0.52 + 0.40 * i / count), z, side * 8, 0.62, "navy", False)
    if level == 0:
        for y in np.linspace(-h * 0.7, h * 0.7, 7):  # gun galleries along the deck edge
            for side in (-1, 1):
                if side > 0 or abs(y) > 1.4 * k:
                    p.box(side * w * 1.14 - 0.07, y - 0.24, side * w * 1.14 + 0.07, y + 0.24, z - 0.20, z - 0.10, "steel", "deck")
                    p.bar((side * w * 1.14, y, z - 0.08), (side * w * 1.30, y, z + 0.02), 0.022, "dark")
    return p, {"gun_fore": (x, -1.55 * k, z), "gun_aft": (x, 1.30 * k, z, 180)}


def build(sheet, level):
    return fleet_carrier(sheet, level, 11.0, 0.74)
