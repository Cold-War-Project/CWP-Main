"""The model flats_tower, built by tools/3d/flats.py, which also paints its texture."""
from flats import *


def build(sheet, level):
    p = kit.Part(sheet)
    r, storeys, height, plinth = 0.24, 9, 0.12, 0.06
    top = plinth + storeys * height
    p.block(-r, -r, r, r, -0.12, 0, "edge")
    p.block(-r, -r, r, r, 0, plinth, "base", front_repeat=0.5, side_repeat=0.5)
    p.block(-r, -r, r, r, plinth, top, "panel", "stairs", front_repeat=1, side_repeat=1, storeys=storeys, shift=0.5)
    p.block(-r - 0.012, -r - 0.012, r + 0.012, r + 0.012, top, top + 0.03, "edge", top="roof")
    if level < 2:
        p.block(-0.10, -0.08, 0.10, 0.10, top + 0.03, top + 0.12, "edge", top="roof")
    if level == 0:
        p.beam((0.06, 0.05, top + 0.1), (0.06, 0.05, top + 0.30), 0.007, "metal")
        for side in (-1, 1):
            for i in range(storeys):
                z = plinth + i * height
                p.block(side * 0.12 - 0.05, -r - 0.035, side * 0.12 + 0.05, -r, z + 0.005, z + 0.05, "rail", top="edge", front_repeat=0.3, side_repeat=0.1)
    return [p.finish("tower%d" % level)]
