"""The model port_container, built by tools/3d/docks.py, which also paints its texture."""
from docks import *


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x0, x1 = 2.40, -0.50, 0.27
    pier(p, level, x0, -long, x1, 0)
    z = QUAY + 0.002
    if level < 2:
        p.flat(0.225, -long + 0.03, 0.262, 0, z, "rail")
        p.flat(0.005, -long + 0.03, 0.042, 0, z, "rail")
    ship_crane(p, level, 0.125, -1.03, "ochre")
    ship_crane(p, level, 0.125, -1.74, "ochre")
    # Two yards of stacks, boxes 0.21 x 0.056 x 0.056, one height per slot
    rng = np.random.default_rng(1970)
    w, h, step, depth = 0.056, 0.056, 0.062, 0.21
    xs = [-0.455 + step * i for i in range(7)]
    rows = [-0.40 - 0.235 * i for i in range(8)]
    for r, y in enumerate(rows):
        tiers = np.clip(rng.integers(1, 5, 7) - (r in (0, 7)), 0, 4)
        tiers[3] = 0  # lane between the yards
        kinds = rng.integers(0, 5, (7, 4))
        if level == 0:
            for i, x in enumerate(xs):
                t = 0
                while t < tiers[i]:
                    run = 2 if t + 2 <= tiers[i] and kinds[i][t] == 1 else 1
                    for e in range(run):
                        zz = QUAY + (t + e) * h
                        last = t + e == tiers[i] - 1
                        if last:
                            p.box(x, y - depth / 2, x + w, y + depth / 2, zz, zz + h, BOXES[kinds[i][t]], offset=0.1 * i)
                        else:  # no lid under another box
                            for a, b in (((x, y - depth / 2), (x + w, y - depth / 2)), ((x + w, y - depth / 2), (x + w, y + depth / 2)),
                                         ((x + w, y + depth / 2), (x, y + depth / 2)), ((x, y + depth / 2), (x, y - depth / 2))):
                                p.wall_of(a, b, zz, zz + h, BOXES[kinds[i][t]], 0.1 * i)
                    t += run
        elif level == 1:
            for i, j in ((0, 1), (2, 2), (4, 4), (5, 6)):
                if max(tiers[i], tiers[j]):
                    p.box(xs[i], y - depth / 2, xs[j] + w, y + depth / 2, QUAY, QUAY + max(tiers[i], tiers[j]) * h, BOXES[kinds[i][0]])
        else:
            for part in (range(0, 3), range(4, 7)):
                high = np.mean([tiers[i] for i in part])
                if r in (0, 3, 6) and high:
                    other = min(r + 2, 7)
                    p.box(xs[part[0]], rows[other] - depth / 2, xs[part[-1]] + w, y + depth / 2, QUAY, QUAY + max(high, 1.5) * h,
                          BOXES[(r // 3 + part[0]) % 5], BOXES[(r // 3 + part[0] + 2) % 5])
    if level < 2:
        yard_crane(p, level, -0.364, -0.99, 0.215, "steel")
        yard_crane(p, level, -0.116, -1.69, 0.215, "steel")
    p.box(-0.47, -0.22, -0.20, -0.05, QUAY, QUAY + 0.13, "render", "steel")  # gate office
    if level < 2:
        p.box(-0.14, -0.20, 0.02, -0.15, QUAY + 0.075, QUAY + 0.09, "steel")  # canopy over the gate
        for x in (-0.13, 0.01):
            p.bar((x, -0.175, QUAY), (x, -0.175, QUAY + 0.075), 0.01, "steel")
    for x, y in ((-0.485, -0.27), (0.02, -2.34), (-0.485, -2.34), (0.10, -0.08))[:4 if level == 0 else 2]:
        lamp_mast(p, level, x, y, 0.50, 0.035)
    lorry(p, level, 0.12, -1.26, 5, "box_blue")
    lorry(p, level, -0.06, -0.26, 2, "box_red")
    lorry(p, level, 0.13, -0.40, 176, "box_green")

    # Cellular ship alongside
    q.at(0.405, -1.28)
    q.hull(1.50, 0.215, -0.10, 0.105, "hull", "steel", SHIP if level < 2 else SHIP_FAR, 0.04)
    q.box(-0.085, 0.44, 0.085, 0.56, 0.10, 0.29, "house", "steel")
    if level < 2:
        q.box(-0.102, 0.432, 0.102, 0.485, 0.275, 0.318, "house", "steel")
        q.box(-0.025, 0.575, 0.025, 0.625, 0.10, 0.30, "ochre", "dark")
        q.bar((0, 0.50, 0.29), (0, 0.50, 0.38), 0.010, "steel")
    bays = 5
    for b in range(bays):
        y = 0.31 - b * 0.18
        if level == 0:
            for i in range(3):
                high = 1 + int(rng.integers(0, 3)) - (b == 2)
                if high > 0:
                    q.box(-0.093 + i * 0.063, y - 0.082, -0.033 + i * 0.063, y + 0.082, 0.10, 0.10 + high * 0.05, BOXES[int(rng.integers(0, 5))], offset=0.2 * i)
        elif level == 1:
            q.box(-0.093, y - 0.082, 0.093, y + 0.082, 0.10, 0.10 + 0.05 * (1 + b % 2), BOXES[(b * 2) % 5])
        elif b in (0, 3):
            q.box(-0.093, y - 0.25, 0.093, y + 0.08, 0.10, 0.18, BOXES[(b * 2) % 5])
    return p, q
