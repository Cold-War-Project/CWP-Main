"""The model houses_terrace, built by tools/3d/houses.py, which also paints its texture."""
from houses import *


def build(sheet, level):
    """Two facing rows of brick terraced houses with back gardens."""
    p = kit.Part(sheet)
    for side in (-1, 1):
        cy = 0.24 * side
        garden(p, -0.46, cy - 0.22, 0.46, cy + 0.22, level)
        gabled(p, 0, cy, 0.88, 0.17, 0.20, 0.285, ["brick_low", "brick_up"], "tile_grey", level, repeat=2.0, chimney=False)
        if level < 2:
            for k in range(4 if level == 0 else 2):
                cx = -0.33 + k * (0.22 if level == 0 else 0.44)
                p.block(cx - 0.022, cy - 0.014, cx + 0.022, cy + 0.014, 0.24, 0.33, "brick_up", top="path", front_repeat=0.02, side_repeat=0.02)
        if level == 0:
            for k in range(1, 4):
                cx = -0.44 + k * 0.22
                p.block(cx - 0.004, cy + side * 0.15 - 0.065, cx + 0.004, cy + side * 0.15 + 0.065, 0.004, 0.03, "path", top="path")
            for k in range(4):
                shrub(p, -0.36 + k * 0.23, cy + side * 0.16, 0.04 + 0.01 * (k % 2), level)
    return [p.finish("terrace%d" % level)]
