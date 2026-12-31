"""The model barricade_squad, a sandbagged squad position of 1950 to 1990, built by tools/3d/field.py."""
from field import *


def build(sheet, level):
    p = Part(sheet, level)
    # The main wall, low where the squad shoots, and a wing that guards the left flank.
    p.sandbags(p.curve([(-1.55, 0.02), (-0.85, -0.22), (0.2, -0.32), (1.3, -0.26), (2.3, 0.02), (2.95, 0.42)]), 0.50, 0.32)
    p.sandbags(p.curve([(-2.75, 1.55), (-2.72, 0.85), (-2.35, 0.25), (-1.75, -0.12)]), 0.66, 0.34)
    # Earth thrown up in front of it.
    p.parapet(p.curve([(-1.5, -0.36), (-0.6, -0.62), (0.4, -0.70), (1.5, -0.62), (2.5, -0.30)], 0.6), 0.24, 0.75)
    p.foxhole(-3.35, -0.75, 0.44, 12)
    p.foxhole(3.75, -0.55, 0.46, -14)

    # The gun pit under the net: right end, away from the squad's places.
    p.sandbags(p.curve([(3.35, 0.55), (4.1, 0.28), (4.9, 0.62), (5.05, 1.4)]), 0.56, 0.32)
    p.net([(3.05, 0.35), (5.35, 0.25), (5.4, 2.35), (3.1, 2.4)], 1.28, 0.16)
    p.floor([(3.35, 0.75), (4.75, 0.75), (4.85, 2.2), (3.35, 2.2)])
    with p.at(4.1, 1.35, 8):
        p.table(0.8, 0.42, 0.42, "map")
        with p.at(-0.18, 0.05, 0, 0.42):
            p.cube(-0.14, -0.08, 0.14, 0.10, 0, 0.17, "radio", "case", "case")
    p.crate(4.55, 1.95, 0.55, 0.32, 0.28, turn=-12)
    p.crate(4.52, 1.95, 0.42, 0.28, 0.20, 0.28, 6, "ammo")

    # Ammunition within reach, stores at the rear left.
    for x, y, turn, lid in ((1.22, 0.10, 12, True), (2.72, 1.28, 60, False), (-0.55, 0.12, -10, False)):
        p.ammo(x, y, turn, 0, lid)
    p.crate(-2.05, 1.15, 0.56, 0.34, 0.27, turn=78)
    p.crate(-2.12, 1.75, 0.56, 0.34, 0.27, turn=96)
    p.crate(-2.08, 1.45, 0.52, 0.32, 0.24, 0.27, 86)
    p.ammo(-1.98, 0.72, 25, 0, True)
    if level < 2:
        p.drum_can(-2.05, 2.45)
        p.drum_can(-1.72, 2.62)
        p.jerry(-1.62, 2.28, 20)
        p.jerry(-1.42, 2.40, -8)
        p.bagpile(0.85, 1.75, 7, 20)
        p.mast(3.15, 2.45, 2.3)

    # A log shelter behind the left flank, its slit towards the enemy; a duckboard behind the wall.
    with p.at(-3.15, 2.72, 14):
        p.bunker(-0.55, -0.40, 0.55, 0.45, 0.74)
    if level < 2:
        p.sweep(p.curve([(-1.2, 0.98), (0.2, 0.86), (1.5, 0.98), (2.6, 1.40)], 0.7), [(0.17, 0.02), (-0.17, 0.02)], [("duck", 0, 1)])
        with p.at(-1.75, 1.02, 80):
            p.shell_pile(6, 0.34, 0.035)
        with p.at(4.95, 1.75, 90):
            p.shell_pile(3, 0.34, 0.04)

    # Wire in front: pickets with strands, and coils before and behind them.
    fence = [(-3.6, -2.10), (-2.5, -2.35), (-1.3, -2.25), (-0.1, -2.45), (1.1, -2.30), (2.3, -2.42), (3.5, -2.10)]
    p.fence(fence[:: 1 if level < 2 else 2], 0.52)
    for a, b in (((-3.3, -1.72), (-0.6, -1.92)), ((0.0, -1.95), (2.9, -1.78))):
        p.coil(a, b, 0.19)
    if level < 2:
        p.coil((-1.9, -2.68), (1.6, -2.80), 0.19)
        for x, y in ((-3.9, -0.2), (-2.6, -1.35), (-1.2, -1.2), (0.3, -1.35), (1.9, -1.15), (3.1, -1.4), (4.6, -0.5), (-3.1, 1.6), (5.3, 0.9), (2.9, 2.0), (-0.9, -2.9), (2.2, -2.9)):
            p.tuft(x, y, 0.26)
    return p.done()
