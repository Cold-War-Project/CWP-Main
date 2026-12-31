"""Moustaches close up: at rest, mouth open, happy, scheming, wide and narrow mouth, fat, old.
    python faces.py OUT.png MOUSTACHE[,MOUSTACHE] COLOUR[,..] [CASE,CASE] [HAIR]"""
import sys

import heads
import view
from gameview import HEAD, find_asset, first, picture, read_mesh, sheet, every
from heads import HIGH, LOW

heads.CASES.update({
    "open": dict(mouth_open=HIGH),
    "wide mouth": dict(mouth_width=HIGH, mouth_corner_height=HIGH, jaw_width=HIGH),
    "narrow mouth": dict(mouth_width=LOW, mouth_corner_height=LOW, mouth_upper_lip_size=HIGH),
    "forward": dict(mouth_forward=HIGH, mouth_upper_lip_size=HIGH, mouth_height=HIGH),
})
_mesh = heads.Head.mesh


def mesh(self, m, moved):
    """The moustache follows the fat head by its own shape file."""
    import gameview as gv
    shape = getattr(self, "fat_shape", None)
    if shape and m.name == shape[0]:
        moved = list(moved) + [(shape[1], 1.0)]
    return _mesh(self, m, moved)


heads.Head.mesh = mesh


def face(case, entity, colour, hair=None):
    import gameview as gv
    entity += "" if entity.endswith("_entity") else "_entity"
    c = heads.character(case, entity, colour)
    if hair:
        c.hair(hair + "_entity", view.COLOUR[colour])
    if case == "fat":
        folder, tree, e = gv.find_asset(entity)
        c.fat_shape = entity[:-7] + "Shape", str(folder / (entity[:-7] + "_bs_fat.mesh"))
    return c


if __name__ == "__main__":
    out, ents, cols = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(",")
    cases = sys.argv[4].split(",") if len(sys.argv) > 4 else ["plain"]
    hair = sys.argv[5] if len(sys.argv) > 5 else None
    ims = []
    for e in ents:
        for col in cols:
            for k in cases:
                c = face(k, e, col, hair)
                ims += [picture([c], "camera_head", (300, 250), turn=t, zoom=3.6, shift=(0, -0.42)) for t in ((0, 38) if len(cases) > 1 else (0, 38, 80))]
    sheet(ims, 6).save(out)
