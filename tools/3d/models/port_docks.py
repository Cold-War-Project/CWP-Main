"""The model port_docks, built by tools/3d/docks.py, which also paints its texture."""
from docks import *


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x0, x1 = 2.30, -0.45, 0.27
    pier(p, level, x0, -long, x1, 0)
    z = QUAY + 0.002
    if level < 2:
        p.flat(0.115, -long + 0.05, 0.205, 0, z, "rail")
        p.flat(-0.45 + 0.012, -long + 0.05, -0.45 + 0.062, 0, z, "rail")
    for k, (a, b) in enumerate(((-1.03, -0.20), (-2.05, -1.22))):  # transit sheds
        p.gable(-0.375, a, -0.045, b, QUAY, QUAY + 0.135, QUAY + 0.195, "shed", "roof")
        if level < 2:
            p.box(-0.235, a + 0.06, -0.185, b - 0.06, QUAY + 0.17, QUAY + 0.222, "house", "roof")  # ridge monitor
        if level == 0:
            p.box(-0.045, a + 0.03, -0.012, b - 0.03, QUAY, QUAY + 0.022, "quay", "deck")  # loading bank
            for i in range(3):
                p.cylinder(-0.29, a + 0.17 + i * 0.25, QUAY + 0.15, QUAY + 0.205, 0.013, 0.013, 5, "steel", 1, cap="dark")
    cranes = ((-0.42, 68, "ochre", 50), (-1.12, 100, "green", 57), (-1.80, 128, "ochre", 46))
    for y, turn, colour, rise in cranes:
        portal_crane(p, level, 0.16, y, turn, colour, rise)
    p.box(-0.37, -0.15, -0.16, -0.03, QUAY, QUAY + 0.15, "house", "steel")  # harbour office
    if level < 2:
        for y, strip in ((-0.72, "box_red"), (-0.88, "box_red"), (-1.42, "box_grey"), (-1.58, "box_red"), (-2.02, "box_green")):
            goods_wagon(p, 0.16, y, strip)
        for y in (-0.10, -1.125, -2.16):
            lamp_mast(p, level, -0.02, y)
    piles = ((-0.10, -2.19, 0.10, 0.07), (-0.24, -2.20, 0.11, 0.10), (-0.33, -2.16, 0.07, 0.05), (-0.22, -1.125, 0.10, 0.06), (-0.32, -1.12, 0.07, 0.09))
    for i, (x, y, size, high) in enumerate(piles[:5 if level < 2 else 1]):
        p.box(x - size / 2, y - size / 2.4, x + size / 2, y + size / 2.4, QUAY, QUAY + high, "crate", offset=i * 0.19)
    if level == 0:
        for i in range(7):
            p.box(0.012 + (i % 2) * 0.022, -0.55 - i * 0.21, 0.044 + (i % 2) * 0.022, -0.50 - i * 0.21, QUAY, QUAY + 0.03 + 0.012 * (i % 3), "crate", offset=i * 0.13)
        lorry(p, level, -0.02, -1.20, 12, "box_ochre")
        lorry(p, level, -0.10, -0.12, 85, "box_green")
    freighter(q, level, 0.385, -1.50)
    return p, q
