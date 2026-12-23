"""The model ship_freighter, built by tools/3d/ships.py, which also paints its texture."""
from ships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 7.2, 0.98, 0.42, "side_grey", "deck", (FINE, MIDDLE, FAR)[level], 0.24)
    smoke = deckhouse(p, level, -0.62, 0.42, 0.80, d, 2, (0.10, 0.13, 0.42))
    p.box(-0.26, 2.85, 0.26, 3.28, d, d + 0.20, "house", "white")
    for y in (-2.30, -1.72, -1.02, 0.82, 1.62, 2.42)[:: 1 if level < 2 else 2]:
        w = 0.20 if y < -2 else 0.27
        p.box(-w, y - 0.24, w, y + 0.24, d, d + 0.075, "pipe", "tarpaulin")
    for y in (-2.02, -1.38, 1.22, 2.05):
        if level < 2 or y in (-1.38, 1.22):
            mast(p, level, y, d, d + 1.15, 0.46)
    if level == 0:
        for y in (-2.02, -1.38, 1.22, 2.05):  # winch houses
            p.box(-0.16, y - 0.05, 0.16, y + 0.05, d, d + 0.11, "white", "pipe")
        p.box(-0.10, -2.92, 0.10, -2.78, d + 0.03, d + 0.16, "dark", "pipe")
    return p, {"funnel": smoke}
