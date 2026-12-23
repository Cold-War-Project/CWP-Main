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


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_housing"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name in ("cwp_flats_slab_01", "cwp_flats_slab_02", "cwp_flats_tower_01"):
        if not kit.wanted(name):
            continue
        build = kit.model(name[4:].replace("tower_01", "tower"))
        kit.publish(out, name, TEXTURE, [build(sheet, i) for i in range(3)], yard="home", yard_half=0.5, world_half=0.8,
                    source="flats.py")


if __name__ == "__main__":
    main()
