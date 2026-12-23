"""The model houses_garden, built by tools/3d/houses.py, which also paints its texture."""
from houses import *


def build(sheet, level):
    """Garden-city flats: a three-storey rendered block with a hipped look and a green court."""
    p = kit.Part(sheet)
    garden(p, -0.46, -0.44, 0.46, 0.44, level)
    walls = ["render_low", "render_up", "render_up"]
    gabled(p, 0, 0.24, 0.84, 0.20, 0.32, 0.42, walls, "tile_red", level, repeat=2.0)
    gabled(p, -0.02, -0.24, 0.60, 0.19, 0.22, 0.31, walls[:2], "tile_red", level, repeat=1.5)
    for x, y, size in ((0.36, -0.30, 0.07), (0.38, -0.12, 0.055), (-0.39, -0.10, 0.065), (0.02, 0.0, 0.05)):
        shrub(p, x, y, size, level)
    return [p.finish("cottage%d" % level)]
