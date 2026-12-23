"""The model mount_turret_medium, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def turret(barrels, k):
    """Armoured gun house; k = 1 is a 16-inch triple turret."""
    def build(sheet, level):
        p = docks.Part(sheet)
        wide = (0.40 + 0.115 * barrels) * k
        p.cylinder(0, 0, -0.03, 0.03, 0.36 * k, 0.36 * k, 16, "steel", 0.8)
        w, v = wide / 2, wide / 2 * 0.86
        low = [(-w * 0.72, -0.44 * k), (w * 0.72, -0.44 * k), (w, -0.16 * k), (w, 0.50 * k), (-w, 0.50 * k), (-w, -0.16 * k)]
        high = [(-v * 0.70, -0.26 * k), (v * 0.70, -0.26 * k), (v, -0.06 * k), (v, 0.48 * k), (-v, 0.48 * k), (-v, -0.06 * k)]
        z0, z1 = 0.028, 0.028 + 0.27 * k
        for i in range(6):
            j = (i + 1) % 6
            p.panel([(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)], "house_plain")
        uv = p.sheet.uv
        p.face([(x, y, z1) for x, y in high], [uv("deck", 0.5 + y * 0.06, 0.5 + x) for x, y in high])
        p.bar((-w * 1.12, 0.30 * k, z1 - 0.05 * k), (w * 1.12, 0.30 * k, z1 - 0.05 * k), 0.075 * k, "steel", caps=True)  # range finder
        for x in ((-1, 0, 1) if barrels == 3 else (-0.6, 0.6)):
            x *= 0.19 * k
            p.bar((x, -0.30 * k, 0.15 * k + 0.02), (x, -0.52 * k, 0.165 * k + 0.02), 0.085 * k, "steel", caps=True)
            p.bar((x, -0.50 * k, 0.163 * k + 0.02), (x, -1.26 * k, 0.215 * k + 0.02), 0.058 * k, "steel", width_b=0.036 * k, caps=True)
        return p, {"gun": (0, -1.27 * k, 0.215 * k + 0.02)}
    return build


def build(sheet, level):
    return turret(3, 0.60)(sheet, level)
