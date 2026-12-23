"""The model houses_close, built by tools/3d/houses.py, which also paints its texture."""
from houses import *


def build(sheet, level):
    """Four detached houses on a small suburban road."""
    p = kit.Part(sheet)
    kinds = [("render_low", "tile_red"), ("wood_low", "tile_grey"), ("brick_low", "tile_grey"), ("wood_low", "tile_red")]
    for i, (wall, roof) in enumerate(kinds):
        side = -1 if i % 2 else 1
        cx = -0.235 if i < 2 else 0.235
        cy = 0.265 * side
        garden(p, cx - 0.21, cy - 0.20, cx + 0.21, cy + 0.20, level)
        walls = [wall] if i != 0 else [wall, "render_up"]
        eaves = 0.10 * len(walls)
        gabled(p, cx - 0.04, cy, 0.22, 0.16, eaves, eaves + 0.075, walls, roof, level)
        if level < 2:
            gx = cx + 0.125
            p.block(gx - 0.04, cy - 0.05, gx + 0.04, cy + 0.06, -0.12, 0.07, "garage", "trim", "trim", top="path", front_repeat=0.2, side_repeat=0.2)
            p.block(gx - 0.03, 0 if side > 0 else cy + 0.06, gx + 0.03, cy - 0.05 if side > 0 else 0, 0.0, 0.010, "path", top="path")
        shrub(p, cx - 0.17, cy + 0.13, 0.055, level)
        shrub(p, cx + 0.05, cy - 0.15, 0.045, level)
    return [p.finish("close%d" % level)]
