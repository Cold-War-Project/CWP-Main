"""The model cart_farm: flat farm wagon on car wheels with a load of hay, built by tools/3d/road_vehicles.py.

The horses are vanilla's pair in harness, attached by road_vehicles.publish() at HORSES. Their mesh brings its own pole
and swingletrees, so the wagon only has the socket that this pole ends in and the fork behind it.
"""
from road_vehicles import *

HORSES = dict(y=-0.37, scale=0.84)  # origin of vanilla's pair, whose pole ends 0.40 behind it at scale 1
HEAD, TAIL, BED = 0.0, 0.690, 0.160  # ends and half width of the platform
UNDER, FLOOR = 0.160, 0.174
AXLES, WHEEL, TRACK = (0.115, 0.560), 0.076, 0.174
FOOT, RAIL = (0.161, FLOOR), (0.222, 0.300)  # ladder sides, x and z of the lower and the upper edge
HAY = 0.530  # where the hay ends and the open tail begins
# Hay across: x and z from the right edge of the floor up to the crown; then its slices: y, share of width, share of height
ACROSS = (((0.153, 0.175), (0.196, 0.284), (0.220, 0.342), (0.158, 0.422), (0.056, 0.456)), ((0.153, 0.175), (0.214, 0.334), (0.104, 0.444)))
ALONG = ((-0.020, 0.86, 0.66), (0.040, 0.99, 0.93), (0.145, 1.03, 0.98), (0.265, 0.97, 1.05), (0.375, 1.03, 0.97), (0.480, 0.98, 0.95), (HAY + 0.015, 0.84, 0.62))
CROWN = 0.480  # top of the highest slice


def ladder(p, side, level):
    """Sloping side: two rails with rungs between them."""
    at = lambda y, f, out=0: (side * (FOOT[0] + (RAIL[0] - FOOT[0]) * f + out), y, FOOT[1] + (RAIL[1] - FOOT[1]) * f)
    y0, y1 = HEAD - 0.030, TAIL + 0.025
    if level == 2:  # only the rail, clear of the coarser hay
        ring = [at(y0, 0.70, 0.010), at(y1, 0.70, 0.010), at(y1, 1.05, 0.010), at(y0, 1.05, 0.010)]
        for way in (1, -1):
            p.panel([(x + 0.0004 * way * side, y, z) for x, y, z in ring][::way * side], "cart", rows=(0.05, 0.6))
        return
    p.bar(at(y0, 1), at(y1, 1), 0.016 if level == 0 else 0.020, "planks", caps=True)
    if level == 0:
        p.bar(at(y0 + 0.02, 0.08), at(y1 - 0.02, 0.08), 0.014, "planks", caps=True)
    count = (9, 4)[level]
    for k in range(count):
        y = y0 + 0.035 + (y1 - y0 - 0.07) * k / (count - 1)
        if level == 0:
            p.bar(at(y, 0.08), at(y, 1.0 if k % 4 else 1.16), 0.010 if k % 4 else 0.015, "planks", caps=k % 4 == 0)
        else:
            ring = [at(y - 0.008, 0.05), at(y + 0.008, 0.05), at(y + 0.008, 1), at(y - 0.008, 1)]
            for way in (1, -1):
                p.panel([(x + 0.0004 * way * side, y, z) for x, y, z in ring][::way * side], "planks", rows=(0.0, 0.3))


def gate(p, y, lean, top, level):
    """Upright frame across an end of the platform."""
    at = lambda x, f: (x * (1 + 0.22 * f), y + lean * f, FLOOR + (top - FLOOR) * f)
    if level == 2:
        return
    for x in (-0.115, 0.115):
        p.bar(at(x, -0.05), at(x, 1), 0.014, "planks", caps=True)
    for f in ((0.30, 0.62, 0.94), (0.45, 0.92) if lean < 0 else (0.80,))[level]:
        p.bar(at(-0.158, f), at(0.158, f), 0.009, "planks", 0.022, caps=True)


def hay(p, level):
    uv = p.sheet.uv
    half = ACROSS[min(level, 1)]
    ring = half + tuple((-x, z) for x, z in half[::-1])
    slices = [ALONG[i] for i in (range(7), (0, 1, 5, 6), (0, 1, 5, 6))[level]]
    rows = []
    for n, (y, wide, high) in enumerate(slices):
        row = []
        for k, (x, z) in enumerate(ring):
            bump = 0.007 * math.sin(2.3 * k + 1.9 * n) if level == 0 and 0 < k < len(ring) - 1 else 0
            row.append((x * wide + bump, y + bump, FLOOR + (z - FLOOR) * high + bump))
        rows.append(row)
    # The strip goes up and down between the points, several times over the load, and keeps its shape along it.
    fold = (0, 1, 2, 1) if level == 0 else (0, 2)
    t = lambda k: 0.03 + 0.47 * fold[k % len(fold)]
    s = lambda y: 0.1 + y * p.sheet.strips["hay"][1] / p.sheet.size / 0.17
    for (ya, *_), a, (yb, *_), b in zip(slices, rows, slices[1:], rows[1:]):
        for k in range(len(ring) - 1):
            p.face([a[k], b[k], b[k + 1], a[k + 1]], [uv("hay", s(ya), t(k)), uv("hay", s(yb), t(k)), uv("hay", s(yb), t(k + 1)), uv("hay", s(ya), t(k + 1))])
    for row in (rows[0], rows[-1][::-1]):
        p.face(row, [uv("hay", 0.5 + 0.22 * x, 1 - 4 * (z - FLOOR)) for x, _, z in row])


def running_gear(p, level):
    for y in AXLES:
        for side in (-1, 1):
            tractor_wheel(p, side * TRACK, y, WHEEL, 0.040, 4, (10, 7, 5)[level], "tyre", ((0.50, -0.008),) if level == 0 else (), inside=level < 2)
        if level == 0:
            p.bar((-0.145, y, WHEEL), (0.145, y, WHEEL), 0.020, "dark")
    if level == 2:
        return p.panel([(-0.020, -0.095, 0.168), (0.020, -0.095, 0.168), (0.020, HEAD, 0.165), (-0.020, HEAD, 0.165)], "steel")
    p.bar((0, -0.095, 0.152), (0, -0.010 if level == 0 else 0.060, 0.150), 0.038, "steel", 0.042, caps=True)  # socket of the pole
    if level == 0:
        for side in (-1, 1):  # fork behind it
            p.bar((side * 0.080, AXLES[0], 0.108), (side * 0.012, -0.035, 0.146), 0.016, "steel")
        p.box(-0.090, AXLES[0] - 0.045, 0.090, AXLES[0] + 0.045, 0.118, UNDER, "steel")  # turntable
        for side in (-1, 1):
            p.bar((side * 0.060, AXLES[0] + 0.045, 0.130), (side * 0.060, AXLES[1], 0.130), 0.018, "planks", 0.026)


def goods(p, level):
    """What stands on the open tail."""
    if level == 2:
        return p.box(-0.120, HAY + 0.03, 0.120, TAIL - 0.02, FLOOR, 0.265, "sacks", open_sides="f")
    for x, y in ((-0.108, 0.612), (-0.030, 0.628)):
        milk_churn(p, x, y, FLOOR, 0.036, 0.125, 5 - level, level == 0)
    p.at(0.083, 0.612, FLOOR, 82)
    jute_sack(p, 0, 0, 0, 0.140, 0.090, 0.066, 2, level == 0)
    if level == 0:
        p.at(0.086, 0.620, FLOOR + 0.052, 100)
        jute_sack(p, 0, 0, 0, 0.130, 0.084, 0.060, 4)
    p.at()


def lashing(p):
    """Pole laid along the load and tied down at both ends."""
    front, back = (0.004, -0.050, CROWN - 0.006), (-0.008, 0.640, CROWN + 0.002)
    p.bar(front, back, 0.015, "planks", caps=True)
    p.bar((0.003, -0.036, front[2]), (0.030, HEAD - 0.024, 0.250), 0.007, "rope")
    p.bar((-0.008, 0.628, back[2]), (-0.040, TAIL + 0.020, 0.290), 0.007, "rope")


def build(sheet, level):
    p = docks.Part(sheet)
    p.box(-BED, HEAD, BED, TAIL, UNDER, FLOOR, "cart", "planks")
    if level < 2:
        p.panel([(-BED, HEAD, UNDER), (-BED, TAIL, UNDER), (BED, TAIL, UNDER), (BED, HEAD, UNDER)], "dark")
    running_gear(p, level)
    for side in (-1, 1):
        ladder(p, side, level)
    gate(p, HEAD - 0.004, -0.045, 0.400, level)
    gate(p, TAIL - 0.006, 0.030, 0.295, level)
    hay(p, level)
    goods(p, level)
    if level == 0:
        lashing(p)
    return p
