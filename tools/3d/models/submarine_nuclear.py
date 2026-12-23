"""The model submarine_nuclear, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    body(p, level, 6.3, 0.37, -0.11, LONG if level < 2 else LONG[::2])
    sail(p, level, -1.55, -0.45, 0.21, 0.16, 0.72, 0.14, 0.06, False)
    tail(p, 3.05, 0.31, -0.11)
    if level == 0:
        cells(p, -0.10, -2.45, 0.10, -2.05, 0.245)
    return p, {}
