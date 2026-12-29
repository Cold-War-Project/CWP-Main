"""The model oil_field, built by tools/3d/extraction.py, which also paints its texture."""
from extraction import *

FLARE = (0.82, 0.82, 0.62)
# x, y, turn, angle of the crank in degrees, paint of the beam
PUMPS = ((-0.62, -0.66, 25, 20, RED), (0.02, -0.62, -35, 150, YELLOW), (0.62, -0.62, 15, 250, RED), (-0.72, 0.02, 65, 300, YELLOW), (0.36, 0.72, -20, 90, RED))
DERRICK = (-0.42, 0.60)
BUND = (0.12, -0.12, 0.90, 0.30)


def pumpjack(p, x, y, turn, phase, tone, pad=True):
    """Nodding donkey, its head to -y before the turn. About 215, 64 and 18 triangles."""
    at, L, a = stand(x, y, turn), p.level, math.radians(phase)
    pivot, tilt = 0.190, math.radians(15) * math.sin(a)
    c, s = math.cos(tilt), math.sin(tilt)

    def on(v, w):
        """Point on the beam: v along it, w above its axis."""
        return v * c - w * s, pivot + v * s + w * c

    beam_ = [on(-0.115, -0.010), on(0.105, -0.010), on(0.105, 0.010), on(-0.115, 0.012)]
    horse = [on(-0.115, -0.058), on(-0.100, -0.030), on(-0.100, 0.030), on(-0.128, 0.036), on(-0.146, 0.010), on(-0.146, -0.028)]
    if L == 2:
        prism(p, at, [horse[0], beam_[1], beam_[2], horse[3]], 0.012, tone, open_=(0,))
        return prism(p, at, [(-0.045, -0.05), (0.125, -0.05), (0.100, 0.075), (0.0, pivot)], 0.022, "steel", open_=(0,))
    if pad:
        crate(p, -0.040, -0.075, 0.040, 0.150, DEEP, 0.016, "concrete", "concrete", at=at)
    prism(p, at, beam_, 0.0085, tone, open_=(1, 3) if L else ())
    prism(p, at, horse if L == 0 else [horse[0], horse[2], horse[3], horse[5]], 0.011, tone)
    crank, r = (0.086, 0.070), 0.034
    pin = crank[0] + r * math.cos(a), crank[1] + r * math.sin(a)
    if L:
        for u in (-0.020, 0.020):
            for v in (-0.045, 0.040):
                rod(p, at(u * 1.5, v, 0.0), at(u * 0.3, 0, pivot), 0.011, "steel")
        crate(p, -0.026, 0.052, 0.026, 0.122, 0.0, 0.085, "steel", tone, at=at)
        rod(p, at(0, *pin), at(0, *on(0.100, 0)), 0.012, "steel")
        return rod(p, at(0, -0.140, 0.0), at(0, *on(-0.140, 0)), 0.008, "steel")
    for u in (-0.028, 0.028):  # samson post
        for v in (-0.048, 0.042):
            rod(p, at(u, v, 0.012), at(u * 0.25, 0, pivot - 0.006), 0.010, "steel")
        rod(p, at(u * 0.72, -0.033, 0.070), at(u * 0.72, 0.029, 0.070), 0.007, "steel")
        rod(p, at(u, *pin), at(u * 0.6, *on(0.100, 0)), 0.007, "steel")  # pitman
        t = np.array((math.cos(a), math.sin(a)))
        n = np.array((-t[1], t[0]))
        far, near = np.array(crank) - t * 0.046, np.array(crank) + t * 0.036
        prism(p, at, [tuple(q) for q in (far + n * 0.022, far - n * 0.022, near - n * 0.007, near + n * 0.007)], 0.005, ("hazard", 0.05, 0.02) if u > 0 else "steel", u=u)
    crate(p, -0.018, 0.064, 0.018, 0.108, 0.012, 0.086, "steel", tone, at=at)
    crate(p, -0.020, 0.120, 0.020, 0.146, 0.014, 0.044, ("louvre", 0.04, 0.01), "steel", at=at)
    rod(p, at(0, -0.147, 0.045), at(0, *on(-0.146, -0.020)), 0.006, "coal")
    lathe(p, *at(0, -0.147, 0)[:2], [(0.012, -0.03), (0.008, 0.050)], 5, "signal", 0.1, rows=(0.05, 0.4), cap="steel")
    rod(p, at(-0.024, -0.147, 0.022), at(0.024, -0.147, 0.022), 0.010, "steel")


def pumps(p):
    for q in PUMPS:
        pumpjack(p, *q)


def derrick(p):
    """Drilling rig on its substructure, with mud tanks, engine house and a stack of drill pipe."""
    L, (x, y), at = p.level, DERRICK, stand(*DERRICK, 0)
    floor_, top = 0.110, 0.980
    low, high = square(at, 0.092, floor_), square(at, 0.026, top)
    if L == 2:
        lattice(p, low, high, 10, strip="mast")
        crate(p, x - 0.036, y - 0.036, x + 0.036, y + 0.036, top - 0.008, top + 0.012, RED, "steel", under="steel")
        return crate(p, x - 0.13, y - 0.12, x + 0.13, y + 0.22, DEEP, floor_ + 0.02, "clad", "roof")
    crate(p, x - 0.125, y - 0.115, x + 0.125, y + 0.125, floor_ - 0.016, floor_, YELLOW, "steel", under="steel")
    for u in (-0.110, 0.110):
        for v in (-0.100, 0.110):
            crate(p, x + u - 0.010, y + v - 0.010, x + u + 0.010, y + v + 0.010, -0.05, floor_ - 0.014, POST)
    if L == 0:
        trestle(p, low, high, 5, 0.013, "signal", False)
    else:
        lattice(p, low, high, 10, strip="mast")
    crate(p, x - 0.036, y - 0.036, x + 0.036, y + 0.036, top - 0.008, top + 0.004, RED, "steel", under="steel")
    barn(p, corner_ring(x - 0.110, y + 0.135, x + 0.120, y + 0.290), 0.110, 0.150, "clad")
    for k, u in enumerate((-0.40, -0.27)[:2 - L]):  # mud tanks
        crate(p, x + u, y - 0.06, x + u + (0.11, 0.24)[L], y + 0.16, DEEP, 0.058, "tank", "water")
    beam(p, (x, y - 0.360, 0.010), (x, y - 0.115, floor_ - 0.008), 0.040, 0.010, YELLOW, "steel", "steel")  # catwalk
    crate(p, x + 0.040, y - 0.360, x + 0.115, y - 0.150, 0.0, 0.026, ("pipe", 0.15, 0.02), ("track", 0.05, 0, (0.2, 0.8)))
    if L:
        return
    crate(p, x - 0.012, y - 0.012, x + 0.012, y + 0.012, top + 0.004, top + 0.036, RED, RED)
    rod(p, (x, y, floor_), (x, y, top * 0.62), 0.008, "coal")
    crate(p, x - 0.013, y - 0.013, x + 0.013, y + 0.013, top * 0.60, top * 0.66, ("hazard", 0.03, 0), "steel", under="steel")
    deck(p, x - 0.062, y - 0.095, x + 0.062, y - 0.030, 0.560, "f", 2)
    crate(p, x + 0.045, y + 0.025, x + 0.115, y + 0.110, floor_, floor_ + 0.062, "clad", "roof")
    stairs(p, (x - 0.150, y - 0.170, -0.005), (x - 0.150, y + 0.040, floor_ - 0.006))
    duct(p, ((x - 0.24, y + 0.10, 0.050), (x - 0.24, y + 0.10, 0.075), (x - 0.10, y + 0.22, 0.075)), 0.010, 4, "pipe", 0.1)
    for u in (-0.05, 0.03):
        lathe(p, x + u, y + 0.262, [(0.009, 0.110), (0.009, 0.185)], 5, "steel", 0.1, cap="coal")


def tanks(p):
    """Stock tanks in a bund, joined by a gangway."""
    L, (x0, y0, x1, y1), n = p.level, BUND, (12, 8, 6)[p.level]
    if L < 2:
        basin(p, x0, y0, x1, y1, 0.050)
    else:
        crate(p, x0, y0, x1, y1, DEEP, 0.040, "concrete", "concrete")
    y = (y0 + y1) / 2
    for k, (x, r, h) in enumerate(((x0 + 0.150, 0.105, 0.190), (x0 + 0.385, 0.105, 0.190), (x0 + 0.625, 0.118, 0.215))):
        lathe(p, x, y, [(r, 0.0 if L == 0 else DEEP), (r, h)], n, "tank", 0.8, 0.3 * k)
        if L == 2:
            disc(p, x, y, h, r, 2, n)
        else:
            lathe(p, x, y, [(r + 0.003, h - 0.002), (0, h + 0.026)], n, "column" if k == 2 else "tank", 0.6, 0.2 * k, (0.55, 0.95))
        if L == 0:
            ladder(p, (x, y - r - 0.012, 0.0), (x, y - r - 0.012, h + 0.030), -90, 0.020, 0.04)
            lathe(p, x, y, [(0.012, h + 0.020), (0.012, h + 0.040)], 5, "steel", 0.1, cap="steel")
    if L == 0:
        beam(p, (x0 + 0.13, y + 0.02, 0.216), (x0 + 0.56, y + 0.02, 0.216), 0.028, 0.008, YELLOW, "steel", None, YELLOW)
        rail(p, (x0 + 0.13, y + 0.008, 0.224), (x0 + 0.56, y + 0.008, 0.224), 4)


def separators(p):
    """Separators, heater and manifold; flow lines from the wells on low sleepers."""
    L = p.level
    if L == 2:
        return
    crate(p, -0.44, 0.05, -0.06, 0.27, DEEP, 0.014, "concrete", "concrete")
    for y, k, r in ((0.105, "tank", 0.036), (0.205, "column", 0.032)):
        vessel(p, (-0.36, y, 0.076), (-0.17, y, 0.076), r, k, (8, 4)[L], 0.6, L == 0)
        for x in (-0.325, -0.205) if L == 0 else ():
            crate(p, x - 0.010, y - 0.030, x + 0.010, y + 0.030, 0.012, 0.056, "concrete")
    column(p, -0.105, 0.155, [(0.024, 0), (0.024, 0.230)], 0.040)
    lines = (((-0.105, 0.120, 0.050), (0.02, 0.09, 0.050), (0.17, 0.09, 0.050)), ((-0.62, -0.46, 0.030), (-0.50, -0.12, 0.030), (-0.30, 0.03, 0.030)),
             ((0.02, -0.44, 0.030), (-0.14, -0.20, 0.030), (-0.24, 0.05, 0.030)), ((0.50, -0.42, 0.030), (0.02, -0.26, 0.030), (-0.18, 0.05, 0.030)))
    for k, q in enumerate(lines[:4 * (1 - L)]):
        duct(p, cut(q, 0.35), 0.010, (4, 3)[L], ("pipe", "pipe", "steel", "tank")[k], 0.3)
    if L:
        return
    duct(p, ((-0.17, 0.205, 0.112), (0.02, 0.36, 0.112), (0.76, 0.76, 0.112), (FLARE[0], FLARE[1], 0.112)), 0.009, 4, "steel", 0.3)
    for f in (0.15, 0.5, 0.85):
        q = along((0.02, 0.36), (0.76, 0.76), f)
        rod(p, (*q, -0.03), (*q, 0.105), 0.009, "steel")
    for x in (-0.34, -0.26, -0.18):  # valves on the manifold
        rod(p, (x, 0.040, 0.0), (x, 0.040, 0.075), 0.012, "steel")
        lathe(p, x, 0.040, [(0.016, 0.075), (0, 0.083)], 5, "signal", 0.05, rows=(0.1, 0.4))


def flare(p):
    x, y, top = FLARE
    n = (6, 4, 3)[p.level]
    lathe(p, x, y, [(0.014, DEEP), (0.012, top * 0.66)], n, "column", 0.1, rows=(0.55, 0.95))
    lathe(p, x, y, [(0.012, top * 0.66), (0.014, top)], n, "signal", 0.2, cap="coal")
    flame(p, x, y, top, 0.022, 0.095)
    if p.level == 0:
        crate(p, x - 0.030, y - 0.030, x + 0.030, y + 0.030, DEEP, 0.024, "concrete", "concrete")
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            rod(p, (x + 0.110 * c, y + 0.110 * s, -0.02), (x + 0.012 * c, y + 0.012 * s, top * 0.66), 0.006, "coal")


def tracks(p):
    if p.level == 2:
        return
    road(p, ((-0.96, -0.30), (-0.40, -0.36), (0.30, -0.32), (0.96, -0.36)), 0.095)
    road(p, ((-0.56, -0.34), (-0.62, 0.20), (-0.44, 0.36), (0.96, 0.46))[2 * p.level:], 0.090)
    lorry(p, 0.58, -0.34, 88, 0, 0.18)
    block(p, 0.62, 0.52, 0.84, 0.64, None, 0.080, "clad", 1, edge=0)
    if p.level:
        return
    door(p, (0.70, 0.52), (0.76, 0.52), 0.060, 3)
    pickup(p, -0.32, -0.36, -88)
    pickup(p, -0.58, 0.14, 8)
    pickup(p, 0.56, 0.58, 0)
    mast(p, 0.02, 0.32, 0.200, 45)
    for k, (x, y) in enumerate(((-0.13, 0.42), (-0.10, 0.45), (-0.06, 0.42))):
        barrel(p, x, y, k=k)


def shrubs(p):
    for x, y, size in ((-0.90, 0.88, 0.040), (-0.84, 0.74, 0.030), (0.06, 0.92, 0.036), (0.92, -0.86, 0.034), (-0.24, -0.88, 0.036), (-0.92, -0.92, 0.030))[:6 - 6 * p.level]:
        tree(p, x, y, size)


def build(sheet, level):
    """Oil field: pumpjacks, drilling derrick, stock tanks, separators, flare."""
    p = Part(sheet, level)
    for piece in (pumps, derrick, tanks, separators, flare, tracks, shrubs):
        piece(p)
    return p.done(), {"locator_chimney": FLARE}
