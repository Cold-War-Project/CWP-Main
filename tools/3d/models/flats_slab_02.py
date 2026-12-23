"""The model flats_slab_02, built by tools/3d/flats.py, which also paints its texture."""
from flats import *


def slab(sheet, level, long, deep, storeys, front, back, bays, height=0.125):
    p = kit.Part(sheet)
    x, y = long / 2, deep / 2
    plinth = 0.05
    top = plinth + storeys * height
    # The walls run below the ground, so a slope never shows a gap.
    p.block(-x, -y, x, y, -0.12, 0, "edge")
    p.block(-x, -y, x, y, 0, plinth, "base", "edge", front_repeat=bays / 4)
    p.block(-x, -y, x, y, plinth, top, front, "gable", back, front_repeat=bays / 4, side_repeat=0.5, storeys=storeys,
            shift=0.25 if front == "render" else 0.5)
    lip = 0.012
    p.block(-x - lip, -y - lip, x + lip, y + lip, top, top + 0.025, "edge", top="roof", front_repeat=2)
    p.quad([(-x - lip, y + lip, top), (x + lip, y + lip, top), (x + lip, -y - lip, top), (-x - lip, -y - lip, top)], "edge")
    if level < 2:
        for k in range(max(bays // 4, 1)):
            cx = -x + long * (k + 0.5) / max(bays // 4, 1)
            p.block(cx - 0.05, -0.04, cx + 0.05, 0.05, top + 0.025, top + 0.085, "edge", top="roof")
    if level == 0:
        for k in range(bays // 2):  # balconies stand out from the wall
            if front != "panel":
                break
            cx = -x + long * (2 * k + 1.51) / bays
            w = long / bays * 0.39
            for i in range(storeys):
                z = plinth + i * height
                p.block(cx - w, -y - 0.035, cx + w, -y, z + 0.005, z + 0.05, "rail", top="edge", front_repeat=0.3, side_repeat=0.1)
        p.beam((x * 0.6, 0.02, top), (x * 0.6, 0.02, top + 0.16), 0.006, "metal")
        for h in (0.11, 0.14):
            p.beam((x * 0.6 - 0.035, 0.02, top + h), (x * 0.6 + 0.035, 0.02, top + h), 0.005, "metal")
    return [p.finish("slab%d" % level)]


def build(sheet, level):
    return slab(sheet, level, 0.80, 0.27, 4, "render", "render", 8, 0.135)
