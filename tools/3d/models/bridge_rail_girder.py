"""Two steel plate girders with the track between them, on a trestle in the middle."""
from bridges import DEEP, TRACK, Part

FACE, X, HIGH = 0.79, 0.405, 0.400


def crown(y, end=0.86, bend=0.16):
    """Upper edge of the girder, rounded down at the ends."""
    over = max(abs(y) - (end - bend), 0) / bend
    return 0.205 + (HIGH - 0.205) * max(1 - over ** 2, 0) ** 0.5


def build(sheet, level):
    p = Part(sheet, level, "girder")
    p.surface(TRACK, "open", (-FACE, FACE), X, FACE)
    p.abutment(FACE, 0.44, 0.125, [(0.455, p.end - 0.002, 0.150)], kerb=0.02, inner=TRACK - 0.01, apron=0.11)

    start = p.mark()
    curve = p.pick((0.70, 0.75, 0.80, 0.835, 0.86), (0.70, 0.78, 0.83, 0.86), (0.70, 0.86))
    ys = [-y for y in reversed(curve)] + ([-0.35, 0, 0.35] if level == 0 else [0]) + list(curve)
    path = [(X, y, crown(y)) for y in ys]
    p.ribbon(path, 0.020, 0.050, "web_red", faces="lre", tall=0.35)
    p.ribbon([(x, y, z + 0.012) for x, y, z in path], 0.066, lambda y: crown(y), "bar_red", faces="lrteb"[:p.pick(5, 4, 3)], tall=0.02)
    if level < 2:
        p.ribbon([(X, -0.86, 0.062), (X, 0.86, 0.062)], 0.066, 0.046, "bar_red", faces="lrte", tall=0.02)
    bays = p.pick(12, 6, 0)
    for k in range(bays + 1 if bays else 0):  # stiffeners outside, knees inside
        y = 0.72 * (2 * k / bays - 1)
        top = crown(y)
        p.box(X + 0.009, y - 0.005, X + 0.031, y + 0.005, 0.062, top, "bar_red")
        if k % 2 == 0:
            for q in (-1, 1):
                tri = [(X - 0.010, y + q * 0.004, 0.165), (X - 0.045, y + q * 0.004, 0.165), (X - 0.010, y + q * 0.004, top - 0.02)]
                p.poly(tri if q > 0 else tri[::-1], "bar_red", 0, (X - 0.06, X), 0.1, 0.45, 0.1)
                if q > 0:
                    a, b = tri[1], tri[2]
                    p.quad([(b[0], y + 0.004, b[2]), (a[0], y + 0.004, a[2]), (a[0], y - 0.004, a[2]), (b[0], y - 0.004, b[2])], "bar_red", 0.1)
    # handrail along the top flange, with a line of cable clips
    if level < 2:
        p.handrail([(X, -0.64, HIGH + 0.010), (X, 0.64, HIGH + 0.010)], 0.105, "bar_red", 2, 0.16, 0.0048)
    if level == 0:
        p.rod((X + 0.036, -0.80, 0.30), (X + 0.036, 0.80, 0.30), 0.007, "galv")
        p.plate(X + 0.0355, 0.60, 0.235, 0.085, 0.052, 0, 1)
    # trestle: raking steel legs on a concrete foot
    p.bar((0.445, 0, DEEP + 0.13), (X, 0, 0.05), 0.045, 0.05, "bar_red")
    if level < 2:
        p.box(X - 0.035, -0.045, X + 0.035, 0.045, 0.028, 0.048, "bar_red", top="bar_red")
    p.twin(start, x=-1)

    if level < 2:
        p.box(-0.42, -0.025, 0.42, 0.025, 0.0, 0.032, "bar_red", top="bar_red")
        for q in (-1, 1):
            p.bar((q * 0.43, 0, -0.17), (-q * 0.40, 0, 0.0), 0.018, 0.018, "bar_red")
        for way in (-1, 1):
            p.rubble(0.42, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.04, spread=0.08)
    p.box(-0.48, -0.055, 0.48, 0.055, DEEP, -0.165, "wall", top="top")
    if level < 2:  # switch box beside the track end
        p.box(0.425, 0.856, 0.475, 0.903, 0.10, 0.235, "galv", top="galv")
        p.plate(0.4795, 0.8795, 0.180, 0.046, 0.10, 9, 1)
        p.box(-0.475, -0.903, -0.425, -0.856, 0.10, 0.235, "galv", top="galv")
        p.plate(-0.4795, -0.8795, 0.180, 0.046, 0.10, 9, -1)
    return [p.finish("girder%d" % level)]
