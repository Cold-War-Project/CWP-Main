"""The model port_shipyard, built by tools/3d/docks.py, which also paints its texture."""
from docks import *


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x, slip, head = 2.05, 0.50, 0.185, -0.50
    # Two arms and the ground behind them, with the slip running down into the sea
    for a, b, c, d, gap in ((-x, -long, -slip, head, "b"), (slip, -long, x, head, "b"), (-x, head, x, 0, "f")):
        if level < 2:
            p.box(a, b, c, d, -0.03, QUAY, "quay", "deck", open_sides=gap)
            for key, m, n in (("f", (a, b), (c, b)), ("r", (c, b), (c, d)), ("b", (c, d), (a, d)), ("l", (a, d), (a, b))):
                if key != gap:
                    p.wall_of(m, n, DEEP, -0.03, "deck")
        else:
            p.box(a, b, c, d, DEEP, QUAY, "quay", "deck", open_sides=gap)
    low = -0.16
    p.panel([(slip, -long, low), (slip, head, QUAY), (-slip, head, QUAY), (-slip, -long, low)], "deck")
    p.wall_of((-slip, -long), (slip, -long), DEEP, low, "deck")

    def ground(y):
        return QUAY + (low - QUAY) * (y - head) / (-long - head)

    # The ship on the slip, stern first to the sea: plated aft, open frames towards the bow
    y0, y1 = -1.80, -0.60  # sea end, land end
    wide = 0.125
    form = [(-1.80, 0.55), (-1.70, 0.90), (-1.50, 1.0), (-1.02, 1.0), (-0.80, 0.72), (-0.62, 0.10)]
    if level == 2:
        form = [form[0], form[2], form[3], form[5]]
    top = lambda y: ground(y) + 0.285 + 0.02 * max(0, (y + 1.0) / 0.4)
    keel = lambda y: ground(y) + 0.025
    for (ya, wa), (yb, wb) in zip(form, form[1:]):
        wa, wb = wa * wide, wb * wide
        done = 1.0 if yb <= -1.0 else 0.62
        ha, hb = keel(ya) + (top(ya) - keel(ya)) * done, keel(yb) + (top(yb) - keel(yb)) * done
        ring_r = [(wa * 0.75, ya, keel(ya)), (wb * 0.75, yb, keel(yb)), (wb, yb, hb), (wa, ya, ha)]
        ring_l = [(-wb * 0.75, yb, keel(yb)), (-wa * 0.75, ya, keel(ya)), (-wa, ya, ha), (-wb, yb, hb)]
        p.panel(ring_r, "plates", offset=ya)
        p.panel(ring_l, "plates", offset=-ya)
        p.panel([(wa, ya, ha - 0.006), (wb, yb, hb - 0.006), (-wb, yb, hb - 0.006), (-wa, ya, ha - 0.006)], "steel" if done == 1 else "dark")
    a, w = form[0]
    w *= wide
    p.panel([(-w * 0.75, a, keel(a)), (w * 0.75, a, keel(a)), (w, a, top(a)), (-w, a, top(a))], "plates")
    # the step where the finished deck ends
    y = -1.02
    done = keel(y) + (top(y) - keel(y)) * 0.62
    p.panel([(wide, y, done - 0.01), (-wide, y, done - 0.01), (-wide, y, top(y)), (wide, y, top(y))], "dark")
    p.box(-0.085, -1.66, 0.085, -1.40, top(-1.53) - 0.03, top(-1.53) + 0.075, "plates", "steel")  # deckhouse
    if level < 2:
        for y in (-1.30, -1.13):  # open hatches
            p.box(-0.06, y - 0.05, 0.06, y + 0.05, top(y) - 0.02, top(y) + 0.012, "box_red", "dark")
    if level < 2:
        ribs = 7 if level == 0 else 4
        for k in range(ribs):
            y = -0.96 + 0.30 * k / (ribs - 1)
            f = np.interp(y, [f[0] for f in form], [f[1] for f in form]) * wide
            lowest = keel(y) + (top(y) - keel(y)) * 0.5
            for side in (-1, 1):
                p.bar((side * f * 0.97, y, lowest), (side * f, y, top(y) + 0.01), 0.011, "box_red")
            if k % 2 == 0:
                p.bar((-f, y, top(y)), (f, y, top(y)), 0.010, "box_red")
        # staging along both sides
        count = 6 if level == 0 else 4
        for side in (-1, 1):
            for k in range(count):
                y = -1.72 + 0.98 * k / (count - 1)
                p.bar((side * 0.158, y, ground(y)), (side * 0.158, y, top(y) + 0.02), 0.010, "timber")
            for lift in (0.10, 0.20) if level == 0 else (0.16,):
                ya, yb = -1.75, -0.72
                p.bar((side * 0.152, ya, ground(ya) + lift), (side * 0.152, yb, ground(yb) + lift), 0.034, "timber", 0.007)
    if level == 0:
        for k in range(8):  # keel blocks
            y = -1.74 + k * 0.15
            p.box(-0.10, y - 0.012, 0.10, y + 0.012, ground(y) - 0.01, ground(y) + 0.03, "timber")
    # Plating shed at the head of the slip, workshop on one arm
    p.gable(-0.46, -0.43, -0.02, -0.03, QUAY, QUAY + 0.20, QUAY + 0.27, "shed", "roof_grey")
    p.gable(0.02, -0.43, 0.46, -0.03, QUAY, QUAY + 0.20, QUAY + 0.27, "shed", "roof_grey")
    p.gable(0.29, -1.36, 0.47, -0.60, QUAY, QUAY + 0.12, QUAY + 0.165, "render", "roof")
    if level < 2:
        for x0 in (-0.265, 0.215):
            p.box(x0, -0.40, x0 + 0.05, -0.06, QUAY + 0.245, QUAY + 0.297, "house", "roof_grey")
        for x0 in (-0.30, 0.18):  # tall doors facing the slip
            p.wall_of((x0, -0.433), (x0 + 0.12, -0.433), QUAY, QUAY + 0.155, "box_ochre")
    hammerhead(p, level, -0.335, -1.12, 70)
    hammerhead(p, level, 0.335, -1.72, -52, 0.52)
    if level < 2:
        p.flat(-0.262, -long + 0.04, -0.212, -0.52, QUAY + 0.002, "rail")
        stacks = ((-0.41, -0.66, 0.10, 0.17, 0.022, "plates"), (-0.41, -0.86, 0.10, 0.15, 0.035, "box_grey"), (-0.40, -1.42, 0.12, 0.20, 0.028, "plates"),
                  (-0.41, -1.68, 0.09, 0.15, 0.020, "box_grey"), (0.42, -1.48, 0.09, 0.15, 0.03, "timber"), (0.255, -0.85, 0.05, 0.16, 0.02, "plates"))
        for x0, y, a, b, c, strip in stacks:
            p.box(x0 - a / 2, y - b / 2, x0 + a / 2, y + b / 2, QUAY, QUAY + c, strip)
        p.box(-0.45, -1.98, -0.30, -1.84, QUAY, QUAY + 0.09, "render", "steel")
        p.box(-0.47, -1.30, -0.39, -1.00, QUAY, QUAY + 0.04, "plates")  # hull section waiting
    if level == 0:
        lorry(p, level, 0.25, -1.30, 4, "box_green")
        goods_wagon(p, -0.237, -0.72, "box_grey")
        goods_wagon(p, -0.237, -1.52, "box_red")
        p.cylinder(0.40, -0.52, QUAY, QUAY + 0.34, 0.020, 0.014, 7, "roof", 1, cap="dark")
    elif level == 1:
        p.cylinder(0.40, -0.52, QUAY, QUAY + 0.34, 0.020, 0.014, 5, "roof", 1)
    for x0, y in ((-0.20, -0.47), (0.21, -1.42), (-0.205, -1.95)):
        lamp_mast(p, level, x0, y, 0.30, 0.035)
    return p, None
