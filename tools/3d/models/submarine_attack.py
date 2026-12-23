"""The model submarine_attack, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    body(p, level, 6.1, 0.35, -0.10, TEAR if level < 2 else TEAR[::2] + TEAR[-1:])
    sail(p, level, -1.35, -0.35, 0.20, 0.16, 0.74, 0.08, 0.10)
    tail(p, 2.95, 0.30, -0.10)
    return p, {}
