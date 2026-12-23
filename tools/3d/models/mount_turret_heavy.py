"""The model mount_turret_heavy, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *


def tube(p, foot, tip, stations, strip, n=8):
    """Round barrel along the line from foot to tip; stations are (y, radius). Returns the last ring."""
    d = np.subtract(tip, foot) / math.dist(foot, tip)
    up, turns = np.array((0, d[2], -d[1])), [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[tuple(np.add(foot, d * (y - foot[1]) / d[1]) + r * (math.cos(a) * np.array((1, 0, 0)) + math.sin(a) * up)) for a in turns] for y, r in stations]
    for a, b in zip(rings, rings[1:]):
        loft(p, a, b, strip)
    return rings[-1]


def turret(barrels, k, tubbed=True):
    """Armoured gun house; k = 1 is a 16-inch triple turret. tubbed puts a light gun on the roof."""
    def build(sheet, level):
        p = docks.Part(sheet)
        uv = sheet.uv
        w = (0.40 + 0.115 * barrels) * k / 2
        v = w * 0.87
        z0, z1 = 0.064, 0.028 + 0.27 * k  # a floor below 0.08 would be cut into a grid by kit.split_ground
        p.cylinder(0, 0, -0.03, z0 + 0.002, w * 0.96, w * 0.96, 16, "steel", 0.8)

        # Gun house: faceted walls, bevelled roof plate that falls towards the front
        low, high = ([(h * f, y * k) for f, y in q] + [(-h * f, y * k) for f, y in q[::-1]] for h, q in
                     ((w, ((0.74, -0.44), (1, -0.12), (1, 0.36), (0.80, 0.50))), (v, ((0.80, -0.25), (1, -0.06), (1, 0.36), (0.80, 0.48)))))
        base = [(*q, z0) for q in low]
        roof = [(*q, z1 - 0.034 * k * (i in (0, 7))) for i, q in enumerate(high)]
        lid = [(*q, r[2] + 0.012 * k) for q, r in zip(grow(high, -0.016 * k), roof)]
        for i in range(8):
            j = (i + 1) % 8
            p.panel([base[i], base[j], roof[j], roof[i]], "gun", 0.05 if i in (1, 5) else 0.03 * i)  # no hatch behind the hoods and ears
            p.panel([roof[i], roof[j], lid[j], lid[i]], "steel")
        p.face(base[::-1], [uv("dark", 0.1 * i, 0.5) for i in range(8)])
        for part in ((7, 0, 1, 6), (1, 2, 3, 4, 5, 6)):
            p.face([lid[i] for i in part], [uv("deck", 0.5 + lid[i][1] * 0.06, 0.5 + lid[i][0]) for i in part])
        top = lid[2][2]

        # Guns in their blast bags
        for i in range(barrels):
            x = (i - (barrels - 1) / 2) * (0.19 if barrels > 2 else 0.228) * k
            foot, tip = (x, -0.30 * k, 0.15 * k + 0.02), (x, -1.26 * k, 0.215 * k + 0.02)
            for strip, line in (("dark", ((-0.29, 0.066), (-0.42, 0.058), (-0.465, 0.034))),
                                ("steel", ((-0.44, 0.038), (-0.76, 0.035), (-0.775, 0.028), (-1.17, 0.019), (-1.195, 0.024), (-1.26, 0.023))),
                                ("dark", ((-1.26, 0.023), (-1.235, 0.012)))):
                end = tube(p, foot, tip, [(y * k, r * k) for y, r in line], strip)
            p.face(end, [uv("dark", 0.01 * i, 0.5) for i in range(8)])

        # Range finder ears, sight hoods in the walls, periscopes and hatches
        for s in (-1, 1):
            z = z1 - 0.085 * k
            p.bar((s * v * 0.95, 0.25 * k, z), (s * w * 1.16, 0.25 * k, z), 0.13 * k, "house_plain", 0.095 * k, width_b=0.11 * k, caps=True)
            p.bar((s * v * 0.98, 0.02 * k, z - 0.01 * k), (s * w * 1.06, 0.02 * k, z - 0.01 * k), 0.07 * k, "steel", 0.055 * k, caps=True)
            a, b = sorted((s * w * 1.05, s * w * 1.13))
            y, h = 0.187 * k, 0.024 * k
            p.panel([(a, y, z - h), (b, y, z - h), (b, y, z + h), (a, y, z + h)], "glass")
            for x, y, a, b, h in ((0.62, 0.02, 0.026, 0.034, 0.034), (0.30, 0.02, 0.022, 0.028, 0.028), (0.62, 0.23, 0.045, 0.052, 0.014)):
                p.box(s * x * v - a * k, (y - b) * k, s * x * v + a * k, (y + b) * k, top - 0.002, top + h * k, "steel", "house_plain")

        # Ladder, rails and the light gun
        p.bar((0, 0.508 * k, z0 + 0.01), (0, 0.490 * k, top + 0.01), max(0.07 * k, 0.045), "mast", 0.014)
        for s in (-1, 1):
            rail = [(s * f * v, y * k, top) for f, y in ((0.18, 0.455), (0.75, 0.455), (0.93, 0.35))]
            railing(p, rail, 0.075 * k, 0.3, 1)
            x, y, _ = rail[-1]
            thin(p, [(x, y - 0.007, top), (x, y + 0.007, top), (x, y + 0.007, top + 0.075 * k), (x, y - 0.007, top + 0.075 * k)], "steel")
        if tubbed:
            y = 0.29 * k
            tub(p, 0, 0, y, top, 0.11 * k, 0, 0.062 * k)
            p.bar((0, y, top), (0, y, top + 0.08 * k), 0.036 * k, "steel", width_b=0.024 * k)
            p.bar((0, y + 0.05 * k, top + 0.072 * k), (0, y - 0.17 * k, top + 0.092 * k), 0.024 * k, "dark", width_b=0.014 * k)
        return p, {"gun": (0, -1.27 * k, 0.215 * k + 0.02)}
    return build


def build(sheet, level):
    return turret(3, 1.0)(sheet, level)
