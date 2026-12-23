"""Modernist flats for the housing of city hubs: two slabs and a tower block.

    blender --background --factory-startup --python tools/3d/flats.py -- [OUT_DIR]

Original models and textures. The slabs follow the plain concrete and render blocks built
from the late 1920s onwards (Zeilenbau, later the prefabricated panel block), so they fit 1946
as well as later decades.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import kit

TEXTURE = "cwp_flats_01"


def paint():
    sheet = kit.Sheet(512, seed=11)
    concrete, render, joint = (146, 142, 133), (156, 142, 114), (98, 96, 91)

    # One storey of a panel block: four bays, each a window; every other bay has a balcony.
    s = sheet.strip("panel", 88, concrete)
    for k in range(4):
        x = k / 4
        s.rect(x, 0, x + 0.004, 1, joint, height=-1)
        s.window(x + 0.05, 0.24, x + 0.20, 0.74, lit=1.0 if k in (0, 1) else 0.0)
        if k % 2:
            s.rect(x + 0.03, 0.62, x + 0.225, 0.97, (112, 109, 104))
    s.rect(0, 0, 1, 0.035, joint, height=-1)
    s.shade(0, 0.03, 1, 0.10, 0.9)

    # The entrance side: narrow stair windows between pairs of rooms.
    s = sheet.strip("stairs", 88, concrete)
    for k in range(4):
        x = k / 4
        s.rect(x, 0, x + 0.004, 1, joint, height=-1)
        if k == 1:
            s.window(x + 0.10, 0.05, x + 0.15, 0.95, panes=1, lit=1.0)
        else:
            s.window(x + 0.06, 0.26, x + 0.19, 0.74)
    s.rect(0, 0, 1, 0.035, joint, height=-1)

    s = sheet.strip("render", 88, render)
    for k in range(4):
        x = k / 4
        s.window(x + 0.045, 0.22, x + 0.205, 0.72, frame=(168, 164, 152), panes=3, lit=1.0 if k in (0, 3) else 0.0)
    s.rect(0, 0.94, 1, 1, (126, 118, 102), height=1)

    s = sheet.strip("gable", 56, concrete)
    for k in range(3):
        s.rect(k / 3, 0, k / 3 + 0.004, 1, joint, height=-1)
    s.rect(0, 0, 1, 0.05, joint, height=-1)
    s.shade(0.2, 0, 0.26, 1, 0.93)

    s = sheet.strip("base", 48, (104, 101, 96))
    for k in range(4):
        x = k / 4
        s.rect(x + 0.10, 0.08, x + 0.16, 1, (58, 46, 38), 140, height=-2)
        s.rect(x + 0.085, 0.0, x + 0.175, 0.08, (126, 123, 116), height=2)

    s = sheet.strip("roof", 64, (84, 82, 80), rough=215, grain=0.06)
    for k in range(8):
        s.shade(k / 8, 0, k / 8 + 0.006, 1, 0.82)

    sheet.strip("edge", 24, (112, 109, 104))
    s = sheet.strip("rail", 32, (96, 116, 122), rough=150)  # corrugated balcony front
    for k in range(48):
        s.shade(k / 48, 0, k / 48 + 0.006, 1, 0.78)
    s.rect(0, 0, 1, 0.14, (150, 150, 146), height=1)
    s = sheet.strip("metal", 24, (96, 98, 100), rough=130, spec=120, metal=60)
    s.shade(0, 0.8, 1, 1, 0.8)
    return sheet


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


def tower(sheet, level):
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


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_housing"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    models = {
        "cwp_flats_slab_01": lambda i: slab(sheet, i, 0.92, 0.26, 5, "panel", "stairs", 12),
        "cwp_flats_slab_02": lambda i: slab(sheet, i, 0.80, 0.27, 4, "render", "render", 8, 0.135),
        "cwp_flats_tower_01": lambda i: tower(sheet, i),
    }
    for name, build in models.items():
        kit.publish(out, name, TEXTURE, [build(i) for i in range(3)], yard="home", yard_half=0.5, world_half=0.8,
                    source="flats.py")


if __name__ == "__main__":
    main()
