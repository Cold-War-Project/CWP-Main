"""The models village_europe_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


def pair(p):
    """A collective's house for two families under one asbestos-cement roof, each half with its own door, dormer and plot."""
    L, box, rise = p.level, (-0.200, -0.060, 0.200, 0.095), 0.62
    eave = STOREY
    patch(p, [(-0.27, -0.26), (0.24, -0.27), (0.31, -0.20), (0.33, 0.12), (0.29, 0.28), (0.10, 0.31), (-0.24, 0.30), (-0.31, 0.22), (-0.33, -0.12)], "pasture")
    ridge = house(p, box, "yellow", "cement", rise=rise, chimney=0.5)
    pitch = rise * 2
    for s in (-1, 1):
        side = "rl"[s < 0]
        dormer(p, stand(s * 0.105, box[1] + 0.022, 0, eave + 0.022 * pitch), 0.060, 0.034, pitch, "cement", "cream")
        # Porch on the end wall, so that the two families do not meet at the door.
        x0, x1 = sorted((s * 0.200, s * 0.238))
        porch = x0, -0.030, x1, 0.030
        leanto(p, porch, side, 0.042, 0.056, "cream", "cement", blank=side)
        door(p, porch, side, 0.5, 0 if s < 0 else 1, high=0.040, wide=0.028)
        window(p, box, side, 0.5, eave + 0.008, 0, 0.034, 0.034)
        aerial(p, s * 0.150, 0.0175, ridge - 0.006, 0.060)
        # Shed for coal, rabbits and tools behind each half.
        shed_ = (s * 0.215 - 0.060, 0.205, s * 0.215 + 0.060, 0.270)
        leanto(p, shed_, "f", 0.050, 0.062, "planks", "rust" if s < 0 else "tin", blank="f", back=True)
        if L < 2:
            picture(p, shed_, "f", 0.30, 0.0, 0.030, 0.042, cell("entries", 2, 16))
            picture(p, shed_, "f", 0.70, 0.018, 0.024, 0.020, cell("panes", 14, 16))
    beds(p, (-0.275, -0.225, -0.110, -0.100), (0, 1, 7), turn=True)
    beds(p, (0.095, -0.225, 0.255, -0.100), (6, 4, 0), turn=True)
    patch(p, [(-0.040, -0.27), (0.040, -0.27), (0.030, -0.06), (-0.030, -0.06)], "earth", 0.002, True, edge=False)
    fence(p, [(-0.285, -0.240), (-0.045, -0.240)], 0.026)
    fence(p, [(0.045, -0.240), (0.275, -0.240)], 0.026)
    fence(p, [(0.0, 0.110), (0.0, 0.290)], 0.028, rails=1)
    laundry(p, (-0.060, 0.135), (-0.060, 0.270), seed=1)
    woodpile(p, (0.055, 0.225, 0.120, 0.250), 0.034, "rust")
    for x, y in ((-0.210, 0.105), (0.212, 0.105)) if L == 0 else ():  # rain barrels under the gutters
        tank(p, x, y, -0.02, "drum", 0.010, 0.044)
    if L == 0:
        beds(p, (-0.170, -0.082, -0.050, -0.066), (5,), turn=True)
        beds(p, (0.050, -0.082, 0.170, -0.066), (5,), turn=True)
    trees(p, ((0.285, 0.130), (-0.290, 0.135)), 0.050)
    car(p, 0.080, 0.155, 72, 10)


def cottage(p):
    """A farm worker's brick house of two storeys with a kitchen wing at right angles, workshop and yard: an L."""
    L = p.level
    main, wing = (-0.170, -0.130, 0.030, 0.010), (0.030, -0.105, 0.130, -0.005)
    patch(p, [(-0.28, -0.24), (0.20, -0.25), (0.31, -0.10), (0.29, 0.27), (-0.05, 0.31), (-0.30, 0.20)], "earth")
    patch(p, [(-0.28, -0.24), (0.00, -0.24), (0.00, -0.13), (-0.17, -0.13), (-0.28, -0.05)], "pasture", 0.002, edge=False)
    ridge = house(p, main, "brick", "tile", 2, rise=0.56, chimney=0.22)
    low = house(p, wing, "brick", "tile", rise=0.60, chimney=0.86, blank="r")
    door(p, main, "f", joint(p, main, "f", "brick"), 12, hood="oldtile")
    door(p, wing, "b", 0.5, 1, wide=0.048)
    window(p, main, "l", 0.5, 2 * STOREY + 0.008, 0, 0.028, 0.030)
    window(p, wing, "r", 0.5, 0.020, 12, 0.040, 0.030)
    aerial(p, -0.030, -0.060, ridge - 0.006, 0.065)
    # Workshop with a tin roof, once a stable: whitewashed stone, big doors to the yard.
    barn = (0.075, 0.090, 0.215, 0.215)
    house(p, barn, "whitestone", "rust", turn=True, rise=0.40, high=0.084, blank="fbrl")
    picture(p, barn, "f", 0.5, 0.0, 0.070, 0.056, cell("wide", 1, 8))
    window(p, barn, "f", 0.5, 0.086, 15, 0.024, 0.020)
    if L < 2:
        lean = (-0.005, 0.110, 0.075, 0.205)
        leanto(p, lean, "l", 0.066, 0.082, None, "tin", open=True)
        upright(p, (0.075, 0.205), (-0.005, 0.205), -0.03, 0.068, plain(p, "planks", 0.08))
        upright(p, (-0.005, 0.204), (0.075, 0.204), -0.03, 0.068, plain(p, "planks", 0.08))
    tractor(p, 0.030, 0.150, 90, 0)
    beds(p, (-0.260, 0.050, -0.080, 0.180), (0, 3, 2, 1), turn=True)
    outhouse(p, -0.090, 0.225, 0)
    woodpile(p, (0.045, -0.004, 0.115, 0.016), 0.032)
    hedge(p, (-0.275, -0.232), (-0.075, -0.232), 0.024)
    hedge(p, (-0.030, -0.232), (0.090, -0.232), 0.024)
    trees(p, ((-0.235, -0.120), (0.255, 0.030), (-0.215, 0.225)), 0.056)
    fence(p, [(-0.290, -0.020), (-0.290, 0.190), (-0.130, 0.250)], 0.028)
    laundry(p, (0.150, -0.150), (0.250, -0.070), seed=3)


def build(variant):
    """Workers' and collective farmers' houses of the 1950s to 1970s."""
    def one(sheet, level):
        p = Part(sheet, level)
        (pair, cottage)[variant - 1](p)
        return p.done()
    return one
