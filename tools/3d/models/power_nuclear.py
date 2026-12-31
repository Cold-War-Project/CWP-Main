"""The model power_nuclear, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_chemical import *

TOWERS = {"locator_chimney": (-0.595, 0.580, 0.84), "locator_chimney_2": (0.010, 0.580, 0.84)}  # x, y, rim
SHAPE = ((0.270, 0.062), (0.232, 0.200), (0.198, 0.350), (0.173, 0.500), (0.161, 0.630), (0.164, 0.740), (0.176, 0.840))  # radius, height
TURBINES = (-0.840, -0.060, 0.340, 0.155, 0.185, 0.232)  # x0, y0, x1, y1, eave, ridge
DOME = (-0.500, -0.370, 0.165)  # x, y, radius
BLOCK = (0.000, -0.530, 0.320, -0.160)
VENT = (0.375, -0.225, 0.960)  # x, y, top of the thin stack
PYLONS = ((0.800, 0.770), (0.800, 0.130), (0.800, -0.510))
ARMS = ((0.205, 0.068), (0.255, 0.054), (0.300, 0.040))  # height, half length
PLAIN = ("concrete", 0.3, 0.02, (0.15, 0.75))
GREY = ("steel", 0.05, 0.01, (0.3, 0.7))
ROAD = ("concrete", 0.4, 0.55, (0.35, 0.75))


# ---------------------------------------------------------------- pieces

def slab(p, x0, y0, x1, y1, z, walls, top=0.016):
    """Plain flat-roofed building: concrete foot, walls of one strip, parapet."""
    if p.level < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.02, "concrete")
    p.box(x0, y0, x1, y1, 0.02 if p.level < 2 else DEEP, z, walls)
    if p.level == 2:
        return p.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "roof", 0.3)
    parapet(p, x0, y0, x1, y1, z, top, 0.010)


def pylon(p, x, y, high=0.335):
    """Lattice mast with three pairs of arms along x. 138 triangles, 42 at level 1, 24 at level 2."""
    L, foot, waist, z = p.level, 0.036, 0.013, 0.185
    if L == 2:  # an A with two arms still reads as a pylon
        for s in (-1, 1):
            rod(p, (x + foot * s, y, -0.03), (x + 0.003 * s, y, high), 0.014, "steel")
        for h, a in ARMS[::2]:
            rod(p, (x - a, y, h), (x + a, y, h), 0.012, "steel")
        return
    corners_ = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i, (s, t) in enumerate(corners_):
        low, mid, top = (x + foot * s, y + foot * t, -0.03), (x + waist * s, y + waist * t, z), (x + 0.004 * s, y + 0.004 * t, high)
        if L:
            rod(p, low, (*mid[:2], high * 0.8), 0.009, "steel")
            continue
        pipe(p, (low, mid, top), 0.0045, 3, "steel")
        u, v = corners_[(i + 1) % 4]
        for a, b in ((0.0, 0.42), (0.42, 0.75)):  # one diagonal a face and field, turned from field to field
            r0, r1 = (foot + (waist - foot) * f for f in (a, b))
            q, w = (s, t), (u, v)
            if a:
                q, w = w, q
            rod(p, (x + r0 * q[0], y + r0 * q[1], z * a), (x + r1 * w[0], y + r1 * w[1], z * b), 0.006, "steel")
    for h, a in ARMS:
        rod(p, (x - a, y, h), (x + a, y, h), 0.009, "steel")
        if L == 0:
            for s in (-1, 1):
                rod(p, (x + a * s, y, h), (x + 0.006 * s, y, h + 0.026), 0.005, "steel")


def wire(p, a, b, sag=0.03):
    """Cable hanging between two points. 12 triangles, 6 at level 1 or without a sag."""
    a, b = np.array(a, float), np.array(b, float)
    pipe(p, (a, (a + b) / 2 - (0, 0, sag), b) if p.level == 0 and sag else (a, b), 0.0018, 3, "steel")


# ---------------------------------------------------------------- the outline: towers and reactors

def natural_draught(p, x, y):
    """Cooling tower: waisted shell on slanting legs over a basin, open at the top."""
    L, sides = p.level, (20, 13, 9)[p.level]
    if L < 2:
        lathe(p, x, y, [(0.286, DEEP), (0.286, 0.012)], sides, "concrete", 1)
    lathe(p, x, y, [(0.284, 0.008 if L < 2 else DEEP / 2), (0.268, 0.064)], sides, "legs", 1)
    rings = SHAPE if L == 0 else [SHAPE[k] for k in ((0, 1, 2, 4, 6) if L == 1 else (0, 2, 4, 6))]
    lathe(p, x, y, rings, sides, "shell", 2, x)
    r, z = SHAPE[-1]
    if L == 2:
        ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        skin = dark(p)  # a dull black lid: from this far it reads as the open mouth
        return p.face([(x + r * c, y + r * s, z) for c, s in ring], [p.sheet.uv(skin[0], skin[2] + 0.015 + 0.012 * c, 0.7 - 0.2 * s) for c, s in ring])
    # The inside is seen from above: it gets darker downwards and ends in a dark floor.
    lip = [(r, z), (r + 0.006, z + 0.002), (r + 0.006, z + 0.012), (r - 0.010, z + 0.012)] if L == 0 else [(r, z), (r - 0.010, z)]
    lathe(p, x, y, lip, sides, "concrete", 1, rows=(0.2, 0.7))
    lathe(p, x, y, [lip[-1], (0.152, 0.700)], sides, "steel", 0.03, 0.012, (0.65, 0.4), cap="coal")


def towers(p):
    for x, y, _ in TOWERS.values():
        natural_draught(p, x, y)


def domed_reactor(p):
    """Pressurised water reactor: containment with ring beam and buttresses, fuel building, auxiliary building."""
    L, (x, y, r), sides = p.level, DOME, (18, 14, 8)[p.level]
    wall, high = 0.300, 0.125
    slab(p, x - 0.150, y + 0.050, x + 0.170, -0.150, 0.170, "concrete")
    slab(p, -0.835, -0.440, x - 0.120, -0.215, 0.200, "clad")
    lathe(p, x, y, [(r, DEEP), (r, wall if L < 2 else wall + 0.018)], sides, "concrete", 1, rows=(0.05, 0.95))
    n = (5, 3, 2)[L]
    cap = [(r * math.cos(math.pi / 2 * k / n), wall + 0.018 + high * math.sin(math.pi / 2 * k / n)) for k in range(n)] + [(0, wall + 0.018 + high)]
    if L < 2:
        lathe(p, x, y, [(r, wall), (r + 0.009, wall + 0.004), (r + 0.009, wall + 0.018), cap[0]][:4 if L == 0 else 3], sides, "steel", 1)
        if L:
            cap[0] = (r + 0.009, wall + 0.018)
    lathe(p, x, y, cap, sides, "shell", 1, 0.3, rows=(0.75, 0.12))
    if L == 2:
        return
    for a in (-150, -90, -30):  # buttresses that anchor the tendons
        at = stand(x, y, a + 90)
        crate(p, -0.016, -r - 0.012, 0.016, -r + 0.02, -0.03, wall + 0.018, PLAIN, PLAIN, "b", at)
    if L:
        return
    a = stand(x, y, 30)
    crate(p, -0.034, -r - 0.026, 0.034, -r + 0.03, -0.03, 0.085, PLAIN, "roof", "b", a, f=cell("doors", 2, 8))  # equipment lock
    lathe(p, x, y, [(0.020, wall + 0.018 + high - 0.006), (0.020, wall + high + 0.030), (0, wall + high + 0.036)], 6, "steel", 0.1)
    ladder(p, (x + r * 0.70, y - r * 0.74, 0.0), (x + r * 0.70, y - r * 0.74, wall + 0.03), -46, 0.018, 0.07)
    k = 9  # handrail round the ring beam
    ring = [(x + (r + 0.004) * math.cos(2 * math.pi * i / k), y + (r + 0.004) * math.sin(2 * math.pi * i / k)) for i in range(k)]
    for i in range(k):
        line(p, (*ring[i], wall + 0.045), (*ring[(i + 1) % k], wall + 0.045), 0.006)
        line(p, (*ring[i], wall + 0.015), (*ring[i], wall + 0.045), 0.006)
    gateway(p, (-0.790, -0.440), (-0.700, -0.440), 0.110, cell("doors", 1, 8))
    for q in ((-0.780, -0.330), (-0.690, -0.330)):
        roof_vent(p, *q, 0.202, 0.018, 0.045, "box", 0)
    crate(p, x + 0.080, -0.260, x + 0.150, -0.190, 0.172, 0.205, ("louvre", 0.1, 0.005), cell("machines", 2, 16))


def block_reactor(p):
    """Gas-cooled reactor: a plain block in three steps, and the thin stack that vents it."""
    L, (x0, y0, x1, y1) = p.level, BLOCK
    crate(p, x0, y0, x1, y1, DEEP, 0.020, "concrete")
    p.box(x0, y0, x1, y1, 0.020, 0.170, "concrete")
    a, b, c, d = x0 + 0.030, y0 + 0.030, x1 - 0.030, y1
    p.quad([(x0, y0, 0.170), (x1, y0, 0.170), (x1, y1, 0.170), (x0, y1, 0.170)], "roof", 0.4)
    p.box(a, b, c, d, 0.170, 0.375, "clad")
    e, f, g, h = a + 0.050, b + 0.060, c - 0.050, d - 0.040
    if L == 2:
        p.quad([(a, b, 0.375), (c, b, 0.375), (c, d, 0.375), (a, d, 0.375)], "roof", 0.4)
        crate(p, e, f, g, h, 0.375, 0.430, "clad", "roof")
    else:
        parapet(p, a, b, c, d, 0.375, 0.014, 0.010, "steel")
        p.box(e, f, g, h, 0.375, 0.430, "monitor", ends="clad")
        parapet(p, e, f, g, h, 0.430, 0.012, 0.008, "steel")
    x, y, top = VENT
    zs = (DEEP, top * 0.62, top * 0.81, top)
    n = (8, 6, 4)[L]
    for k in range(3):
        r = [0.034 - 0.014 * max(z, 0) / top for z in zs[k:k + 2]]
        lathe(p, x, y, list(zip(r, zs[k:k + 2])), n, "signal" if k else "concrete", 0.5, 0.1 * k, cap="coal" if k == 2 else None)
    if L == 2:
        return
    duct(p, ((c - 0.01, y, 0.225), (x, y, 0.225)), 0.020, (6, 4)[L], "column")
    for k in range(1, 4):  # ribs of concrete between which the cladding hangs
        q = a + (c - a) * k / 4
        crate(p, q - 0.007, b - 0.010, q + 0.007, b, 0.165, 0.389, PLAIN, PLAIN, "b")
    if L:
        return
    for k in (1, 2):
        q = b + (d - b) * k / 3
        for s, w in ((c, 0.010), (a, -0.010)):
            u, v = sorted((s, s + w))
            crate(p, u, q - 0.007, v, q + 0.007, 0.165, 0.389, PLAIN, PLAIN, "l" if w > 0 else "r")
    for z in zs[1:3]:  # galleries
        r = 0.034 - 0.014 * z / top
        lathe(p, x, y, [(r - 0.002, z - 0.010), (r + 0.015, z), (r + 0.015, z + 0.012), (r - 0.002, z + 0.013)], n, "steel", 0.3, rows=(0.2, 0.8))
    for s in (-0.007, 0.007):
        rod(p, (x + 0.037, y + s, 0.0), (x + 0.025, y + s, top - 0.02), 0.006)
    gateway(p, (0.060, y0), (0.150, y0), 0.115, cell("doors", 1, 8))
    gateway(p, (0.215, y0), (0.265, y0), 0.080, cell("doors", 4, 8))
    railing(p, (x0 + 0.004, y0 + 0.004), (x1 - 0.004, y0 + 0.004), 0.170, 5)
    railing(p, (x1 - 0.004, y0 + 0.004), (x1 - 0.004, y1 - 0.02), 0.170, 5)
    for q in (0.075, 0.120):
        roof_vent(p, q, b + 0.030, 0.377, 0.014, 0.036, "fan", 0)
    stairs(p, (x1 + 0.016, y0 + 0.02, -0.005), (x1 + 0.016, y0 + 0.20, 0.166))


# ---------------------------------------------------------------- turbines and water

def turbine_hall(p):
    """Long hall for the turbines with the taller bay of the feed water tanks in front of it."""
    L, (x0, y0, x1, y1, eave, ridge) = p.level, TURBINES
    hall(p, TURBINES, "cladwin", 1, (-0.74, 0.24, 0.045, 0.21, 0.262, 0.284))
    slab(p, -0.720, -0.150, 0.330, y0 + 0.002, 0.232, "cladwin")
    if L == 2:
        return
    if L == 0:
        gateway(p, (x1, -0.010), (x1, 0.100), 0.130, cell("doors", 1, 8))
        gateway(p, (x0, 0.100), (x0, -0.010), 0.130, cell("doors", 2, 8))
        for k in range(5):
            roof_vent(p, -0.62 + 0.21 * k, -0.105, 0.234, 0.015, 0.045, ("cowl", "box")[k % 2], 0)
    # Cooling water mains to both towers.
    for i, (_, tower) in enumerate(TOWERS.items()):
        y, x = 0.205 + 0.045 * i, tower[0] + 0.06 * (1 - i)
        duct(p, ((0.500, y, 0.026), (x, y, 0.026), (x, 0.330, 0.026)), 0.019, (6, 4)[L], "column")


def pump_house(p):
    """Pumps for the cooling water, and the tanks for pure water."""
    L, x0, y0, x1, y1 = p.level, 0.470, 0.150, 0.690, 0.285
    slab(p, x0, y0, x1, y1, 0.110, "control")
    for x, y, r, high in ((0.500, -0.330, 0.072, 0.130), (0.660, -0.330, 0.072, 0.130), (0.485, -0.105, 0.048, 0.175))[:3 if L < 2 else 2]:
        n = (12, 9, 5)[L]
        lathe(p, x, y, [(r, DEEP), (r, high)], n, "tank", 1, x)
        if L == 2:
            lathe(p, x, y, [(r, high), (0, high + 0.022)], n, "steel", 1)
            continue
        lathe(p, x, y, [(r, high), (r * 0.5, high + 0.016), (0, high + 0.021)][::1 + L], n, "column", 1, rows=(0.9, 0.6))
        if L == 0:
            ladder(p, (x + r * 0.5 + 0.004, y - r * 0.87 - 0.008, 0), (x + r * 0.5 + 0.004, y - r * 0.87 - 0.008, high + 0.01), -60, 0.018, 0.04)
    if L == 2:
        return
    if L == 0:
        duct(p, ((0.500, -0.255, 0.030), (0.500, -0.190, 0.030), (0.660, -0.190, 0.030), (0.660, -0.262, 0.030)), 0.011, 5, "pipe")
        for k in range(3):
            roof_vent(p, 0.515 + 0.065 * k, 0.22, 0.112, 0.016, 0.03, "fan", 0)
        gateway(p, (0.550, y0), (0.620, y0), 0.075, cell("doors", 2, 8))


# ---------------------------------------------------------------- electricity

def transformer(p, x, y):
    """Main transformer between fire walls, cooling ribs and three bushings on it."""
    crate(p, x - 0.026, y - 0.036, x + 0.026, y + 0.036, -0.03, 0.058, ("louvre", 0.1, 0.005), GREY)
    if p.level:
        return
    for k in (-1, 0, 1):
        lathe(p, x, y + 0.022 * k, [(0.006, 0.056), (0.003, 0.094)], 5, "signal", 0.1, rows=(0.1, 0.45), cap="steel")
    vessel(p, (x - 0.018, y - 0.03, 0.078), (x - 0.018, y + 0.03, 0.078), 0.008, "steel", 5, 0.2, False)
    crate(p, x - 0.034, y + 0.044, x + 0.034, y + 0.052, -0.03, 0.090, PLAIN, PLAIN)


def switchyard(p):
    """Portals with busbars behind the pump house, transformers beside the hall, three pylons along the right."""
    L, x0, x1, rows = p.level, 0.370, 0.690, (0.400, 0.560, 0.720)
    for q in PYLONS:
        pylon(p, *q)
    if L == 2:
        for y in (0.450, 0.630):
            crate(p, x0, y, x1, y + 0.060, DEEP, 0.050, "machines", GREY)
        return
    if L == 0:
        crate(p, x0 - 0.015, 0.370, x1 + 0.015, 0.850, DEEP, 0.006, "concrete", ("concrete", 0.4, 0.1, (0.55, 0.9)))
    xs = (x0, (x0 + x1) / 2, x1)
    for y in rows:
        for x in xs[::1 + L]:
            rod(p, (x, y, 0.0), (x, y, 0.150), 0.012, "steel")
        beam(p, (x0 - 0.01, y, 0.128), (x1 + 0.01, y, 0.128), 0.012, 0.014, "truss", "steel", "steel", "steel")
    for x in (0.410, 0.490, 0.570, 0.650) if L == 0 else ():
        wire(p, (x, rows[0], 0.122), (x, rows[2], 0.122), 0)
        for y in (0.480, 0.790):  # breakers on stands
            rod(p, (x, y, 0.0), (x, y, 0.040), 0.010, "steel")
            lathe(p, x, y, [(0.007, 0.038), (0.004, 0.078)], 4, "signal", 0.1, rows=(0.1, 0.4), cap="steel")
    for y in (0.460, 0.640):
        crate(p, x0 + 0.02, y, x1 - 0.02, y + 0.035, 0.0, 0.034, "machines", GREY)
    for k, y in enumerate((-0.020, 0.095)):
        transformer(p, 0.405, y)
        if L == 0:
            wire(p, (0.405, y, 0.092), (0.420 + 0.06 * k, rows[0], 0.124), 0.012)
    # The line that leaves the works, and its first span from the last portal.
    for a, b in zip(PYLONS, PYLONS[1:]):
        for z, half in ARMS[::2][:2 - L]:
            for s in (-1, 1):
                wire(p, (a[0] + half * s, a[1], z - 0.008), (b[0] + half * s, b[1], z - 0.008), 0.030)
    for z, half in ARMS[:2]:
        wire(p, (x1 - 0.02, rows[2], 0.135), (PYLONS[0][0] - half, PYLONS[0][1], z - 0.008), 0.008)


# ---------------------------------------------------------------- the front

def front(p):
    """Offices, emergency diesels, gate house and the double fence."""
    L = p.level
    slab(p, -0.800, -0.770, -0.400, -0.650, 0.140, "control")
    slab(p, -0.265, -0.400, -0.075, -0.250, 0.090, "clad")
    if L == 2:
        return
    gate = (-0.120, 0.050)  # x of the gate posts
    skinned(p, [(gate[0] + 0.02, -0.930, 0.003), (gate[1] - 0.02, -0.930, 0.003), (gate[1] - 0.02, -0.590, 0.003), (gate[0] + 0.02, -0.590, 0.003)], ROAD)
    skinned(p, [(-0.800, -0.625, 0.004), (0.720, -0.625, 0.004), (0.720, -0.555, 0.004), (-0.800, -0.555, 0.004)], ROAD)
    for d, high in ((0.935, 0.030), (0.885, 0.036)):
        line_ = ((gate[1], -d), (d, -d), (d, d), (-d, d), (-d, -d), (gate[0], -d))
        for a, b in zip(line_, line_[1:]):  # the bars of the louvres look like strands of wire between posts
            n = round(math.dist(a, b) * (1.2 - 0.1 * L))  # lengths, so that it follows the ground
            for k in range(n):
                c, d = along(a, b, k / n), along(a, b, (k + 1) / n)
                for u, v in (beside(c, d, 0.001), beside(d, c, 0.001)):
                    upright(p, u, v, -0.014, high, ("louvre", 0.8 * math.dist(c, d), 0))
    # Pad with casks of spent fuel.
    if L == 0:
        crate(p, 0.300, -0.850, 0.520, -0.700, -0.05, 0.010, PLAIN, PLAIN)
    for k in range(6 if L == 0 else 3):
        lathe(p, 0.340 + 0.070 * (k % 3), -0.740 - 0.070 * (k // 3), [(0.022, -0.03), (0.022, 0.064)], (7, 5)[L], "column", 0.2, 0.1, (0.65, 0.95), cap="column")
    slab(p, gate[1] + 0.012, -0.870, gate[1] + 0.110, -0.790, 0.062, "control", 0.010)
    lorry(p, 0.560, -0.590, 90, 2, 0.15)
    if L:
        return
    for y in (-0.935, -0.885):  # barriers, posts
        for x in gate:
            crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, -0.03, 0.058, PLAIN, PLAIN)
        beam(p, (gate[0], y, 0.026), (gate[1], y, 0.026), 0.006, 0.008, ("hazard", 0.4, 0), ("hazard", 0.4, 0), "steel")
    for x, y in ((-0.910, -0.910), (0.910, -0.910), (0.910, 0.910), (-0.910, 0.910)):
        rod(p, (x, y, -0.03), (x, y, 0.105), 0.008, "steel")  # lamps between the fences
        crate(p, x - 0.010, y - 0.010, x + 0.010, y + 0.010, 0.103, 0.111, ("glow", 0.02, 0.1, (0.7, 0.95)), "steel")
    for x in (-0.225, -0.170, -0.115):
        lathe(p, x, -0.290, [(0.008, 0.085), (0.008, 0.150)], 5, "rust", 0.1, cap="coal")
        upright(p, (x - 0.018, -0.401), (x + 0.018, -0.401), 0.012, 0.062, cell("doors", 4, 8))
    crate(p, -0.640, -0.735, -0.560, -0.685, 0.142, 0.172, ("louvre", 0.1, 0.005), cell("machines", 1, 16))
    gateway(p, (-0.620, -0.770), (-0.570, -0.770), 0.060, cell("doors", 3, 8))


def build(sheet, level):
    """Nuclear power station: two cooling towers, a domed and a plain reactor, turbine hall and switchyard."""
    p = Part(sheet, level)
    for piece in (towers, domed_reactor, block_reactor, turbine_hall, pump_house, switchyard, front):
        piece(p)
    return p.done(), dict(TOWERS)
