"""Long through truss with a curved upper chord, walkways on brackets and concrete end piers."""
from bridges import DEEP, TRACK, Part

FACE, X, LOW, END, BAYS = 1.90, 0.430, 0.120, 1.95, 10
HEADS = {1: 1.020, 2: 1.075, 3: 1.110, 4: 1.130, 5: 1.137}  # upper chord at the joints, counted from the end


def build(sheet, level):
    p = Part(sheet, level, "truss")
    p.surface(TRACK, "open", (-FACE, FACE), X - 0.01, FACE)
    p.abutment(FACE, 0.47, 0.150, [(0.520, 2.06, 0.215), (0.560, 2.34, 0.150), (0.640, 2.82, 0.075), (0.722, 3.322, -0.02)], 0.06, inner=TRACK - 0.01,
               faces="lrte" if level < 2 else "lrt", shelves=level < 2)  # from afar the end piers and the ground hide the rest

    start = p.mark()
    step = 2 * END / BAYS
    foot = lambda k: (X, -END + k * step, LOW)
    head = lambda k: (X, -END + k * step, HEADS[min(k, BAYS - k)])
    if level < 2:
        p.bar(foot(0), foot(BAYS), 0.046, 0.066, "bar_red", caps=level == 0)
    else:  # deck and walkway hide its sides
        p.ribbon([(X, -END, 0.153), (X, END, 0.153)], 0.050, 0.087, "bar_red", faces="t")
    p.bar(foot(0), head(1), 0.060, 0.052, "bar_red")
    p.bar(head(BAYS - 1), foot(BAYS), 0.060, 0.052, "bar_red")
    chain = p.pick(range(1, BAYS), range(1, BAYS), (1, 3, 5, 7, 9))
    for a, b in zip(chain, chain[1:]):
        p.bar(head(a), head(b), 0.050, 0.050, "bar_red", caps=level == 0 and (a == 1 or b == BAYS - 1))
    for k in range(1, BAYS):
        if level < 2:
            p.bar(foot(k), head(k), 0.034, 0.026, "bar_red")
        else:  # a flat band with two faces
            (x, y, z), top = foot(k), head(k)[2]
            band = [(x, y - 0.015, z), (x, y + 0.015, z), (x, y + 0.015, top), (x, y - 0.015, top)]
            p.quad(band, "bar_red", 0.03)
            p.quad([(x - 0.002, *q[1:]) for q in band[::-1]], "bar_red", 0.03)
    for k in range(1, BAYS - 1):  # diagonals fall towards the middle
        if level < 2 or k % 2:
            j = k + 1 if level < 2 else k + 2
            a, b = (head(k), foot(j)) if k < BAYS / 2 else (foot(k), head(j))
            if level == 0:
                p.bar(a, b, 0.024, 0.022, "bar_red")
            elif level == 1:
                p.rod(a, b, 0.014, "bar_red")
            else:
                band = [(X + 0.0015, a[1] - 0.017, a[2]), (X + 0.0015, a[1] + 0.017, a[2]), (X + 0.0015, b[1] + 0.017, b[2]), (X + 0.0015, b[1] - 0.017, b[2])]
                band = band if b[2] > a[2] else band[::-1]
                p.quad(band, "bar_red", 0.3)
                p.quad([(X - 0.0015, *q[1:]) for q in band[::-1]], "bar_red", 0.3)
    if level < 2:
        for k in range(1, BAYS):
            _, y, z = head(k)
            out = 0.0345 if k in (1, BAYS - 1) else 0.0295  # the end posts are wider
            p.plate(X + out, y, z - 0.032, 0.12, 0.085, 2, 1)
            if level == 0:
                p.plate(X + 0.0275, y, LOW + 0.036, 0.12, 0.085, 2, 1)
                p.plate(X - out, y, z - 0.032, 0.12, 0.085, 2, -1)
    # walkway on brackets outside the truss
    walk = [(0.520, -1.98, 0.172), (0.520, 1.98, 0.172)]
    p.ribbon(walk, 0.115, 0.160, "bar_red", "walk", p.pick("lrtbe", "lrt", "rt"), 0.02)
    p.handrail([(0.570, -1.98, 0.172), (0.570, 1.98, 0.172)], 0.100, "galv", 2, 0.195, 0.005, 3)
    for k in range(BAYS + 1) if level < 2 else ():
        _, y, _ = foot(k)
        if level == 0:
            p.bar((0.450, y, 0.085), (0.572, y, 0.155), 0.016, 0.016, "bar_red")
            p.box(X + 0.018, y - 0.014, X + 0.060, y + 0.014, 0.045, 0.110, "bar_red")
    if level == 0:
        p.ribbon([(X - 0.03, -FACE, 0.09), (X - 0.03, FACE, 0.09)], 0.02, 0.040, "web_red", faces="r")
    # end piers with a bearing block and a refuge beside the track
    for way in (-1, 1):
        a, b = sorted((way * 1.894, way * 2.075))  # clear of the end of the wing wall at FACE
        if level == 2:  # pier and post in one
            p.box(0.590, a, 0.640, b, DEEP, 0.36, "wall", top="top")
            p.quad([(0.590, a, 0.158), (0.590, b, 0.158), (0.445, b, 0.158), (0.445, a, 0.158)], "top", 0.06)
            q = [(0.445, way * 1.894, DEEP), (0.590, way * 1.894, DEEP), (0.590, way * 1.894, 0.158), (0.445, way * 1.894, 0.158)]
            p.quad(q if way > 0 else [q[1], q[0], q[3], q[2]], "wall", 0.06)
            continue
        p.box(0.445, a, 0.640, b, DEEP, 0.158, "wall", top="top")
        if level < 2:
            p.box(0.590, a + 0.02, 0.640, b - 0.02, 0.158, 0.36, "wall", top="top")
            if level == 0:
                p.box(0.583, a + 0.012, 0.647, b - 0.012, 0.36, 0.378, "pale", top="top")
        if level == 0:
            y = way * 1.985
            p.plate(0.6445, y, 0.28, 0.09, 0.055, 0, 1)
            p.plate(X + 0.0345, way * 1.93, 0.07, 0.06, 0.05, 1, 1)
        if level == 0:
            p.handrail([(x, y, z) for x, y, z in sorted(((0.545, way * 2.10, 0.205), (0.600, way * 2.62, 0.105)), key=lambda q: q[1])],
                       0.085, "galv", 1, 0.17, 0.005)
    p.twin(start, x=-1, slide=0)

    # bracing over the track; its underside stays above 1.0, clear of the trains
    for k in p.pick(chain, chain, (1, 9)):
        _, y, z = head(k)
        p.bar((-X, y, z), (X, y, z), 0.034, 0.030, "bar_red")
        if level == 0 and k < BAYS - 1:
            n = head(k + 1)
            p.bar((-X, y, z), (X, n[1], n[2]), 0.016, 0.016, "bar_red")
            p.bar((X, y, z - 0.002), (-X, n[1], n[2] - 0.002), 0.016, 0.016, "bar_red")
    if level < 2:
        for y in (-1, 1):  # knees of the portals
            for x in (-1, 1) if level == 0 else ():
                p.bar((x * X, y * 1.62, 0.90), (x * 0.30, y * 1.565, 1.012), 0.020, 0.020, "bar_red")
            if level == 0:
                p.rubble(0.60, *sorted((y * FACE, y * (FACE - 0.03))), top=-0.05, spread=0.10)
    return [p.finish("truss%d" % level)]
