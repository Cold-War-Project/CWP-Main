"""Welded Warren truss, open at the top."""
from bridges import TRACK, Part

FACE, X, LOW, HIGH, END, BAYS = 1.12, 0.425, 0.125, 0.700, 1.16, 6


def build(sheet, level):
    p = Part(sheet, level, "warren")
    p.surface(TRACK, "open", (-FACE, FACE), X - 0.01, FACE)
    p.abutment(FACE, 0.44, 0.115, [(0.455, 1.24, 0.150), (0.460, p.end - 0.002, 0.080)], kerb=0.02, inner=TRACK - 0.01)

    start = p.mark()
    step = 2 * END / BAYS
    feet = [(X, -END + k * step, LOW) for k in range(BAYS + 1)]
    heads = [(X, -END + (k + 0.5) * step, HIGH) for k in range(BAYS)]
    p.bar(feet[0], feet[-1], 0.046, 0.062, "bar_green", caps=level < 2)
    p.bar((X, heads[0][1] - 0.068, HIGH), (X, heads[-1][1] + 0.068, HIGH), 0.052, 0.050, "bar_green", caps=level < 2)
    for k, head in enumerate(heads):
        stout = 0.042 if k in (0, BAYS - 1) else 0.032
        p.bar(feet[k], head, 0.040, stout if k == 0 else 0.030, "bar_green")
        p.bar(head, feet[k + 1], 0.040, stout if k == BAYS - 1 else 0.030, "bar_green")
    if level < 2:
        for k, (x, y, z) in enumerate(heads):  # hangers and the frames that hold the top chord upright
            p.bar((X, y, LOW), (X, y, HIGH), 0.020, 0.018, "bar_green")
            if level == 0:
                p.bar((X + 0.045, y, LOW - 0.035), (X + 0.012, y, HIGH - 0.10), 0.014, 0.014, "bar_green")
        for spots, z, high in ((feet[1:-1], LOW + 0.030, 0.085), (heads, HIGH - 0.026, 0.080)):  # joint plates
            for _, y, _ in spots:
                p.plate(X + 0.0245, y, z, 0.13, high, 3, 1)
                if level == 0:
                    p.plate(X - 0.0245, y, z, 0.13, high, 3, -1)
        # rail for the inspectors inside the truss
        p.rod((X - 0.024, -0.98, 0.30), (X - 0.024, 0.98, 0.30), 0.005, "galv")
        if level == 0:
            p.rod((X - 0.024, -0.98, 0.24), (X - 0.024, 0.98, 0.24), 0.005, "galv")
    for k in range(p.pick(13, 6, 0)):  # ends of the cross girders
        y = -END + 0.06 + k * (2 * END - 0.12) / p.pick(12, 5, 1)
        p.box(X + 0.018, y - 0.012, X + 0.050, y + 0.012, 0.050, 0.098, "bar_green", top="bar_green")
    if level < 2:
        p.ribbon([(X - 0.03, -FACE, 0.096), (X - 0.03, FACE, 0.096)], 0.02, 0.045, "web_green", faces="r")
        for y in (-FACE - 0.045, FACE + 0.045):
            p.box(X - 0.035, y - 0.035, X + 0.035, y + 0.035, 0.055, 0.092, "dark", top="bar_green")
    if level == 0:
        p.plate(X + 0.0265, heads[0][1] + 0.19, HIGH, 0.09, 0.036, 0, 1)
        y0, y1 = feet[0][1], heads[0][1]  # step irons on the end post
        for k in range(1, 9):
            f = k / 9.5
            y, z = y0 + (y1 - y0) * f, LOW + (HIGH - LOW) * f + 0.028
            p.rod((X - 0.03, y, z), (X + 0.03, y, z), 0.004, "galv")
    p.twin(start, x=-1, slide=0)

    if level < 2:
        for way in (-1, 1) if level == 0 else ():
            p.rubble(0.43, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.04, spread=0.09)
        p.box(-0.40, -0.03, 0.40, 0.03, 0.02, 0.06, "bar_green")
    return [p.finish("warren%d" % level)]
