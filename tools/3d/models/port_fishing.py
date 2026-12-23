"""The model port_fishing, built by tools/3d/docks.py, which also paints its texture."""
from docks import *


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    x, bend, long = 0.50, -0.80, 2.05
    pier(p, level, -x, bend, x, 0)
    pier(p, level, -0.13, -long + 0.13, 0.13, bend)
    pier(p, level, -0.36, -long, 0.36, -long + 0.13)
    # Cold store with ice tower, open market hall, smokehouse
    p.box(-0.46, -0.44, 0.02, -0.06, QUAY, QUAY + 0.21, "render", "steel")
    p.box(-0.17, -0.34, -0.01, -0.12, QUAY + 0.21, QUAY + 0.34, "render", "steel")
    if level < 2:
        p.box(-0.47, -0.45, 0.03, -0.44, QUAY + 0.105, QUAY + 0.118, "steel")  # canopy over the bank
        p.box(-0.46, -0.50, 0.02, -0.44, QUAY, QUAY + 0.022, "quay", "deck")
        for k in (-0.40, -0.31):
            p.box(k, -0.30, k + 0.06, -0.20, QUAY + 0.21, QUAY + 0.245, "box_grey", "dark")
    p.gable(0.09, -0.70, 0.36, -0.10, QUAY, QUAY + 0.12, QUAY + 0.175, "shed", "roof")
    if level < 2:
        p.box(0.20, -0.62, 0.25, -0.18, QUAY + 0.155, QUAY + 0.200, "house", "roof")
        p.box(0.41, -0.24, 0.48, -0.12, QUAY, QUAY + 0.10, "roof", "steel")
        p.cylinder(0.445, -0.18, QUAY + 0.10, QUAY + 0.24, 0.016, 0.013, 6 if level == 0 else 4, "roof", 1, cap="dark")
    # Net racks on the quay and along the pier
    racks = ((-0.41, -0.63, 0.24, "box_blue"), (-0.30, -0.63, 0.24, "box_green"), (-0.19, -0.63, 0.24, "box_red"), (0.0, -1.22, 0.30, "box_green"), (0.0, -1.64, 0.26, "box_blue"))
    for i, rack in enumerate(racks):
        if level < 2:
            net_rack(p, level, *rack)
        elif i in (0, 1, 3, 4):
            a, y, size, strip = rack
            p.panel([(a + 0.03, y - size / 2, QUAY), (a + 0.03, y + size / 2, QUAY), (a, y + size / 2, QUAY + 0.11), (a, y - size / 2, QUAY + 0.11)], strip)
            p.panel([(a - 0.03, y + size / 2, QUAY), (a - 0.03, y - size / 2, QUAY), (a, y - size / 2, QUAY + 0.11), (a, y + size / 2, QUAY + 0.11)], strip)
    # Landing crane and stacks of fish boxes
    p.at(0.08, -0.92)
    p.bar((0, 0, QUAY), (0, 0, QUAY + 0.27), 0.022 if level < 2 else 0.03, "ochre")
    p.bar((0, 0, QUAY + 0.13), (0.17, 0.02, QUAY + 0.33), 0.016 if level < 2 else 0.024, "ochre")
    if level < 2:
        p.bar((0, 0, QUAY + 0.27), (0.17, 0.02, QUAY + 0.33), 0.006, "dark")
    p.at()
    if level < 2:
        for i, (a, y, c) in enumerate(((-0.07, -0.94, 0.05), (-0.075, -1.02, 0.035), (0.42, -0.42, 0.06), (0.43, -0.52, 0.04), (0.42, -0.62, 0.05), (-0.08, -1.90, 0.045), (0.22, -1.98, 0.05), (-0.24, -1.98, 0.035), (-0.02, -0.56, 0.045), (0.03, -0.64, 0.03))):
            p.box(a - 0.03, y - 0.027, a + 0.03, y + 0.027, QUAY, QUAY + c, "crate", offset=0.17 * i)
    lorry(p, level, -0.05, -0.75, 92, "box_grey")
    for a, y in ((0.105, -1.02), (-0.105, -1.44), (0.33, -1.94), (-0.33, -1.94), (-0.47, -0.76)):
        lamp_mast(p, level, a, y, 0.26, 0.022)
    boats = ((0.215, -1.17, 3, "hull_blue", 0.40), (0.22, -1.63, -2, "hull", 0.42), (-0.215, -1.10, 176, "hull_red", 0.38), (-0.22, -1.60, 2, "hull_blue", 0.44), (0.36, -1.20, -4, "hull_red", 0.38))
    for i, (a, y, turn, body, size) in enumerate(boats):
        if level < 2 or i < 4:
            trawler(q, level, a, y, turn, body, size)
    return p, q
