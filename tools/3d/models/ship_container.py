"""The model ship_container, built by tools/3d/ships.py, which also paints its texture."""
from ships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 8.4, 1.16, 0.40, "side_blue", "deck", (FINE, MIDDLE, FAR)[level], 0.26)
    smoke = deckhouse(p, level, 1.90, 2.62, 0.96, d, 4, (2.44, 0.13, 0.20))
    rng = kit.np.random.default_rng(7)
    wide, long, high = 0.165, 0.50, 0.135
    bays = [(-2.95 + k * 0.56, 4 if k == 0 else 6, (2, 3, 3)[min(k, 2)]) for k in range(8)] + [(3.18, 5, 2)]
    for y, across, tiers in bays:
        y -= long / 2
        for row in range(across):
            x = (row - across / 2) * wide
            stack = tiers - int(rng.integers(0, 2)) if level == 0 else tiers
            colours = [BOXES[int(rng.integers(0, 5))] for _ in range(tiers)]
            offsets = [int(rng.integers(0, 4)) / 4 for _ in range(tiers)]
            if level == 2:
                if row % 2 == 0:
                    p.box(x + 0.002, y, x + min(2, across - row) * wide - 0.002, y + long, d + 0.02, d + 0.02 + stack * high, colours[0])
                continue
            for i in range(stack):
                if level == 1 and i:
                    continue
                z0, z1 = d + 0.02 + i * high, d + 0.02 + (i + 1 if level == 0 else stack) * high
                hidden = "" if level == 0 else ("l" if row else "") + ("r" if row < across - 1 else "")
                p.box(x + 0.003, y, x + wide - 0.003, y + long, z0, z1 - 0.003, colours[i], offset=offsets[i], open_sides=hidden)
    if level < 2:
        p.bar((0, -3.42, d + 0.1), (0, -3.42, d + 0.72), 0.04, "white", width_b=0.025)
    return p, {"funnel": smoke}
