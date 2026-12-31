"""Pieces for destroyers, frigates and corvettes, on top of fittings.py."""
from fittings import *

# Fine bow, long parallel middle, broad transom
SLIM = ((0, 0.56, 0.44), (0.012, 0.62, 0.50), (0.05, 0.73, 0.62), (0.10, 0.83, 0.76), (0.17, 0.92, 0.90), (0.27, 0.99, 0.98), (0.40, 1, 1),
        (0.54, 1, 0.97), (0.64, 0.96, 0.86), (0.71, 0.89, 0.71), (0.77, 0.80, 0.54), (0.83, 0.67, 0.37), (0.88, 0.52, 0.235), (0.92, 0.37, 0.135),
        (0.955, 0.215, 0.065), (0.982, 0.09, 0.026), (1, 0.018, 0.012))
SLIMMER = (SLIM, tuple(SLIM[i] for i in range(17) if i not in (1, 6)), tuple(SLIM[i] for i in (0, 2, 4, 5, 7, 9, 11, 13, 14, 16)))


def true_deck(p, wide):
    """After shaped_hull on a narrow ship: lay the plating of the steel deck at its true size."""
    first, tall = p.sheet.strips["deck"]
    for i, ((x, y, _), (_, v)) in enumerate(zip(p.verts, p.uvs)):
        if first <= (1 - v) * p.sheet.size <= first + tall:
            p.uvs[i] = p.sheet.uv("deck", y * 0.056, 0.5 + x / wide)


def drum(p, a, b, r, strip, cap="dark", n=6):
    """Lying cylinder from a to b with both ends closed."""
    a, b = np.array(a, float), np.array(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    u = np.cross(along, (0, 0, 1.0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    low, high = ([tuple(e + r * (u * math.cos(t) + v * math.sin(t))) for t in turns] for e in (a, b))
    loft(p, low, high, strip)
    for ring in (low[::-1], high):
        p.face(ring, [p.sheet.uv(cap, 0.01 * math.cos(t), 0.5 + 0.4 * math.sin(t)) for t in turns])


def stack(p, level, y, w, long, z0, z1, rake):
    """Narrow oval funnel with a dark cap, a hoop and thin steam pipes."""
    p.smoke = getattr(p, "smoke", []) + [(0, y + rake, z1 + 0.03)]
    n = (12, 10, 6)[level]

    def ring(f, size, lift=0.0):
        turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
        return [(w / 2 * size * math.cos(a), y + rake * f + long / 2 * size * math.sin(a), z0 + (z1 - z0) * f + lift) for a in turns]
    if level == 2:
        loft(p, ring(0, 1), ring(1, 0.96), "funnel")
        return slab_top(p, [q[:2] for q in ring(1, 0.96)], z1, "dark")
    loft(p, ring(0, 1), ring(0.82, 0.96), "funnel", (1, 0.24))
    loft(p, ring(0.82, 0.96), ring(0.82, 1.07), "dark")
    loft(p, ring(0.82, 1.07), ring(1, 1.03), "funnel", (0.21, 0.0))
    loft(p, ring(1, 1.03), ring(0.95, 0.88), "dark")
    slab_top(p, [q[:2] for q in ring(0.95, 0.88)], z0 + (z1 - z0) * 0.95, "dark")
    if level:
        return
    loft(p, ring(0.45, 0.975), ring(0.45, 1.05, 0.012), "dark")
    loft(p, ring(0.45, 1.05, 0.012), ring(0.45, 0.97, 0.024), "steel")
    for k in (-1, 0, 1):  # grating
        v, u = y + rake + k * long * 0.22, w * 0.46 * math.sqrt(1 - (k * 0.44) ** 2)
        p.bar((-u, v, z1 - 0.004), (u, v, z1 - 0.004), 0.013, "steel")
    for u, v, up in ((-0.030, -0.53, 0.05), (0.030, -0.53, 0.02), (0, 0.55, 0.04)):
        p.bar((u, y + v * long, z0), (u, y + v * long + rake, z1 + up), 0.021, "steel", caps=True)


def torpedoes(p, level, y, z, turn):
    """Five tubes on a turntable, mouths to local -y."""
    p.at(0, y, z, turn)
    if level:
        p.box(-0.10, -0.15, 0.10, 0.15, 0, 0.055, "dark")
        for k in range(-2, 3) if level == 1 else (0,):
            p.bar((0.054 * k, 0.26, 0.079), (0.054 * k, -0.28, 0.079), (0.044, 0.26)[level - 1], "house_plain", 0.052, caps=True)
        return p.at()
    p.cylinder(0, 0, -0.005, 0.03, 0.135, 0.125, 12, "steel", 0.3, cap="dark")
    p.box(-0.10, -0.15, 0.10, 0.15, 0.028, 0.055, "dark")
    for k in range(-2, 3):
        drum(p, (0.054 * k, 0.24, 0.079), (0.054 * k, -0.28, 0.079), 0.0265, "house_plain")
    p.box(-0.125, 0.236, 0.125, 0.262, 0.060, 0.096, "steel")  # breeches
    for v in (-0.17, 0.14):
        p.box(-0.140, v - 0.012, 0.140, v + 0.012, 0.045, 0.112, "steel")
    p.box(-0.075, -0.03, 0.075, 0.075, 0.095, 0.165, "gun", "steel")  # trainer's cab
    p.at()


def pair_gun(p, level, x, y, z, turn):
    """Twin 40 mm mounting, pointing to local -y."""
    p.at(x, y, z, turn)
    if level:
        p.bar((0, 0.05, 0.07), (0, -0.20, 0.17), 0.07, "dark", 0.02)
        return p.at()
    p.box(-0.055, -0.045, 0.055, 0.060, 0, 0.085, "gun", "steel")
    thin(p, [(-0.075, -0.052, 0.03), (0.075, -0.052, 0.03), (0.075, -0.066, 0.125), (-0.075, -0.066, 0.125)], "gun")
    for u in (-0.024, 0.024):
        p.bar((u, 0.05, 0.085), (u, -0.215, 0.195), 0.019, "dark", width_b=0.012)
    p.at()


def float_ring(p, x, y, z, side, long=0.20, high=0.10):
    """Oval life float with its net, lashed to a wall whose face lies at x."""
    uv, turns = p.sheet.uv, [math.pi * (k + 0.5) / 4 for k in range(8)]
    rings = [[(x + side * out, y + side * long / 2 * size * math.cos(t), z + high / 2 * size * math.sin(t)) for t in turns]
             for out, size in ((-0.004, 1.0), (0.030, 0.92), (0.022, 0.55))]
    for a, b, strip in ((rings[0], rings[1], "raft"), (rings[1], rings[2], "raft")):
        loft(p, a, b, strip, (0.7, 0.3))
    p.face(rings[2], [uv("net", q[1] * 0.5, 0.5 + (q[2] - z) * 4) for q in rings[2]])
