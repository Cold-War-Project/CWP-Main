"""The model submarine_missile, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Longer and fatter, with a raised casing over the missile hatches."""
    p = docks.Part(sheet)
    body(p, level, 6.6, 0.42, -0.13, LONG if level < 2 else LONG[::2])
    sail(p, level, -1.95, -1.05, 0.22, 0.20, 0.76, 0.06, 0.08)
    block(p, -0.98, 1.55, 0.44, 0.12, 0.345, 0.36, 0.0, 0.35, "sub", "dark")
    if level < 2:
        for k in range(8 if level == 0 else 4):
            y = -0.86 + (0.255 if level == 0 else 0.51) * k
            for s in (-1, 1):
                p.box(s * 0.085 - 0.065, y, s * 0.085 + 0.065, y + (0.19 if level == 0 else 0.44), 0.345, 0.358, "sub")
    tail(p, 3.20, 0.35, -0.13)
    return p, {}
