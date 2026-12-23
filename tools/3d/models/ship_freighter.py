"""The model ship_freighter, built by tools/3d/ships.py, which also paints its texture."""
import math

import numpy as np

from cargo_fittings import *


def build(sheet, level):
    p = docks.Part(sheet)
    lines = LINES if level == 0 else [LINES[k] for k in ((0, 1, 2, 3, 4), (0, 1, 3, 4))[level - 1]]
    hull = Shell(p, STATIONS[level], 0.49, 0.385, "side_grey", "deck", islands=((-3.82, -2.72, 0.16), (2.72, 3.6, 0.16)), rail=0.055 if level < 2 else 0.02, lines=lines, inside=level < 2)
    z = hull.deck
    if level < 2:
        p.box(-0.016, 3.20, 0.016, 3.40, KEEL, 0.13, "boot")  # rudder
    smoke = island(p, level, z(0))
    forecastle(p, level, hull)
    poop(p, level, hull)
    for k, (y0, y1, half) in enumerate(HATCHES):
        hatch(p, y0, y1, half, z((y0 + y1) / 2), fine=level == 0, load=k == OPEN and level == 0)
    cargo_mast(p, level, hull, MASTS[0], (0.62, 0.72), 1)
    cargo_mast(p, level, hull, MASTS[1], (0.76, 0.70))
    kingposts(p, level, hull, POSTS[0], ((1, 0.42),))
    kingposts(p, level, hull, POSTS[1], ((-1, 0.37), (1, 0.66)))
    if level < 2:
        for y, turn in zip(MASTS, (0, 180)):
            for side in (-1, 1):
                cowl(p, side * 0.36, y, z(y), 0.022, 0.15, turn, 6 - level)
                if level:
                    p.box(side * 0.22 - 0.05, y - 0.09, side * 0.22 + 0.05, y + 0.09, z(y) + 0.12, z(y) + 0.180, "rusty", "rope")
    if level == 0:
        tube(p, (0, MASTS[0], TOP - 0.02), (0, -3.60, z(-3.60) + 0.01), 0.0065, "dark")  # stays and aerials
        tube(p, (0, MASTS[1], TOP - 0.02), (0, 3.215, z(3.22) + 0.13), 0.0065, "dark")
        for y in MASTS:
            tube(p, (0, y, TOP - 0.01), (0, -0.31, z(0) + 0.945), 0.0062, "dark")
        for k in range(3):  # hatch boards and drums on deck
            p.box(-0.415, -1.76 + k * 0.10, -0.335, -1.675 + k * 0.10, z(-1.6) - 0.01, z(-1.6) + 0.022 + 0.012 * (k % 2), "crates")
        for x, y in ((0.375, 1.22), (0.375, 1.265), (0.420, 1.24)):
            p.cylinder(x, y, z(y) - 0.005, z(y) + 0.048, 0.020, 0.020, 7, "drums", 1 / 64, cap="box_blue")
    return p, {"funnel": smoke}
