"""Low-rise housing for city hubs: a suburban close, terraced houses and garden-city flats.

    blender --background --factory-startup --python tools/3d/houses.py -- [OUT_DIR]

Original models and textures. Each model fills one 1 x 1 cell of the city grid with several
houses, their gardens and hedges.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import kit

TEXTURE = "cwp_houses_01"


def paint():
    sheet = kit.Sheet(512, seed=5)
    brick, render, wood = (122, 78, 62), (158, 146, 122), (134, 142, 138)

    def courses(s, rows):
        for i in range(rows):
            s.shade(0, i / rows, 1, i / rows + 0.02, 0.86)

    def storey(name, colour, frame, upper, lit):
        s = sheet.strip(name, 56, colour)
        if name.startswith("brick"):
            courses(s, 9)
        if name.startswith("wood"):
            courses(s, 8)
        for k in range(4):
            x = k / 4
            if not upper and k % 2:
                s.rect(x + 0.09, 0.20, x + 0.16, 1, (66, 54, 44) if k == 1 else (52, 74, 66), 140, height=-2)
                s.rect(x + 0.07, 0.10, x + 0.18, 0.18, frame, height=2)
            else:
                s.window(x + 0.055, 0.24, x + 0.195, 0.72, frame=frame, panes=2, lit=1.0 if k in lit else 0.0)
        return s

    storey("brick_low", brick, (176, 172, 160), False, (2,))
    storey("brick_up", brick, (176, 172, 160), True, (0, 3))
    storey("render_low", render, (120, 92, 66), False, (0,))
    storey("render_up", render, (120, 92, 66), True, (1,))
    storey("wood_low", wood, (182, 180, 172), False, (0, 2))
    for name, colour in (("tile_red", (124, 66, 48)), ("tile_grey", (82, 82, 86))):
        s = sheet.strip(name, 48, colour, rough=190, grain=0.07)
        for i in range(8):
            s.shade(0, i / 8, 1, i / 8 + 0.03, 0.78)
    s = sheet.strip("hedge", 28, (58, 74, 38), rough=230, grain=0.16)
    s = sheet.strip("lawn", 48, (78, 90, 48), rough=235, grain=0.08)
    s = sheet.strip("path", 20, (118, 112, 102), rough=215, grain=0.05)
    s = sheet.strip("trim", 20, (170, 166, 154))
    s = sheet.strip("garage", 20, (104, 116, 118), rough=150)
    for i in range(5):
        s.shade(0, i / 5, 1, i / 5 + 0.04, 0.8)
    return sheet


def gabled(p, x, y, long, deep, eaves, ridge, walls, roof, level, repeat=0.5, chimney=True, overhang=0.02):
    """House with its ridge along x. walls lists the strips from the ground up."""
    x0, x1, y0, y1 = x - long / 2, x + long / 2, y - deep / 2, y + deep / 2
    p.block(x0, y0, x1, y1, -0.12, 0, "path")
    step = eaves / len(walls)
    for i, strip in enumerate(walls):
        p.block(x0, y0, x1, y1, i * step, (i + 1) * step, strip, front_repeat=repeat, side_repeat=0.25)
    for gx, order in ((x0, (y1, y0)), (x1, (y0, y1))):
        p.face([(gx, order[0], eaves), (gx, order[1], eaves), (gx, y, ridge)],
               [p.sheet.uv(walls[-1], 0.0, 0.18), p.sheet.uv(walls[-1], 0.05, 0.18), p.sheet.uv(walls[-1], 0.025, 0.02)])
    o = overhang
    drop = o * (ridge - eaves) / (deep / 2)
    a, b, z = x0 - o, x1 + o, eaves - drop
    repeat_roof = long * 2
    p.quad([(a, y0 - o, z), (b, y0 - o, z), (b, y, ridge), (a, y, ridge)], roof, repeat_roof)
    p.quad([(b, y1 + o, z), (a, y1 + o, z), (a, y, ridge), (b, y, ridge)], roof, repeat_roof)
    p.quad([(b, y0 - o, z), (a, y0 - o, z), (a, y, ridge), (b, y, ridge)], "trim")  # undersides
    p.quad([(a, y1 + o, z), (b, y1 + o, z), (b, y, ridge), (a, y, ridge)], "trim")
    if chimney and level < 2:
        cx = x0 + long * 0.2
        p.block(cx - 0.014, y - 0.012, cx + 0.014, y + 0.02, eaves, ridge + 0.045, "path", top="path", front_repeat=0.05, side_repeat=0.05)


def garden(p, x0, y0, x1, y1, level, hedge=True):
    p.block(x0, y0, x1, y1, -0.12, 0.006, "lawn", top="lawn", top_repeat=2)
    if hedge and level < 2:
        w, h = 0.018, 0.032
        x0, y0, x1, y1 = x0 + 0.004, y0 + 0.004, x1 - 0.004, y1 - 0.004
        for box in ((x0, y0, x0 + w, y1), (x1 - w, y0, x1, y1), (x0 + w, y1 - w, x1 - w, y1)):
            p.block(*box, 0.004, h, "hedge", top="hedge")


def shrub(p, x, y, size, level):
    if level == 0:
        p.cylinder(x, y, 0.004, size, size * 0.42, size * 0.55, 5, "hedge", 0.3)
        p.cylinder(x, y, size, size * 1.5, size * 0.55, size * 0.12, 5, "hedge", 0.3, cap="hedge")
    elif level == 1:
        p.cylinder(x, y, 0.004, size * 1.5, size * 0.6, size * 0.12, 4, "hedge", 0.3)


def close(sheet, level):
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
            p.block(gx - 0.03, min(cy, 0) - 0.02 if side > 0 else cy + 0.06, gx + 0.03, cy - 0.05 if side > 0 else max(cy, 0) + 0.02, 0.0, 0.010, "path", top="path")
        shrub(p, cx - 0.17, cy + 0.13, 0.055, level)
        shrub(p, cx + 0.05, cy - 0.15, 0.045, level)
    return [p.finish("close%d" % level)]


def terrace(sheet, level):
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


def cottage_flats(sheet, level):
    """Garden-city flats: a three-storey rendered block with a hipped look and a green court."""
    p = kit.Part(sheet)
    garden(p, -0.46, -0.44, 0.46, 0.44, level)
    walls = ["render_low", "render_up", "render_up"]
    gabled(p, 0, 0.24, 0.84, 0.20, 0.32, 0.42, walls, "tile_red", level, repeat=2.0)
    gabled(p, -0.02, -0.24, 0.60, 0.19, 0.22, 0.31, walls[:2], "tile_red", level, repeat=1.5)
    for x, y, size in ((0.36, -0.30, 0.07), (0.38, -0.12, 0.055), (-0.39, -0.10, 0.065), (0.02, 0.0, 0.05)):
        shrub(p, x, y, size, level)
    return [p.finish("cottage%d" % level)]


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_housing"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name, build in (("cwp_houses_close_01", close), ("cwp_houses_terrace_01", terrace), ("cwp_houses_garden_01", cottage_flats)):
        kit.publish(out, name, TEXTURE, [build(sheet, i) for i in range(3)], yard=None, world_half=0.8, source="houses.py")


if __name__ == "__main__":
    main()
