"""The model army_air_fighter, an air superiority jet of 1950 to 1990, built by tools/3d/army.py.

Swept wing, intake in the nose round a small shock cone, bubble canopy with a spine running into one tall fin; two
missiles under the wings and a drop tank under the belly. Bare metal with a dark anti-glare panel and red bands."""
from army import *

# Hull from the lip of the intake to the jet pipe: y, half width, middle, height above it, depth below it.
HULL = [(-1.70, 0.186, 0.000, 0.186, 0.186), (-1.64, 0.200, 0.000, 0.200, 0.200), (-1.40, 0.222, 0.000, 0.224, 0.220),
        (-1.08, 0.242, 0.000, 0.250, 0.238), (-0.60, 0.256, 0.000, 0.268, 0.256), (0.00, 0.262, 0.000, 0.270, 0.262),
        (0.50, 0.254, 0.004, 0.260, 0.252), (0.92, 0.234, 0.012, 0.236, 0.230), (1.06, 0.225, 0.016, 0.226, 0.221),
        (1.40, 0.196, 0.026, 0.194, 0.194), (1.60, 0.174, 0.030, 0.174, 0.174)]
# Lifting surfaces: distance out, leading edge y, chord, thickness. The first station lies inside the hull.
WING = [(0.14, -0.66, 1.34, 0.090), (0.66, -0.12, 0.94, 0.058), (1.20, 0.44, 0.54, 0.030), (1.38, 0.64, 0.38, 0.014)]
TAIL = [(0.10, 1.06, 0.56, 0.042), (0.58, 1.47, 0.32, 0.020), (0.68, 1.57, 0.24, 0.010)]
FIN = [(0.16, 0.66, 1.02, 0.064), (0.62, 1.14, 0.62, 0.036), (0.80, 1.325, 0.47, 0.026), (0.92, 1.46, 0.36, 0.012)]
SECTION = [(0.0, 0.0), (0.10, 0.62), (0.38, 1.0), (0.72, 0.62), (1.0, 0.04)]  # share of the chord, share of half the thickness
RED = (0.2945, 0.311)  # the red band of the strip `missile`


def wing_place(s):
    return lambda out, y, h: (s * out, y, -0.055 - 0.035 * out + h)  # drooping a little


def tail_place(s):
    return lambda out, y, h: (s * out, y, 0.03 + h)


def fin_place(out, y, h):
    return h, y, out


def outward(p, points, uvs, middle):
    """A face that shows its front to whoever stands away from middle."""
    q = np.array(points, float)
    n = np.cross(q[2] - q[0], q[-1] - q[1])
    if n @ (q.mean(0) - np.array(middle, float)) < 0:
        points, uvs = points[::-1], uvs[::-1]
    p.face(points, uvs)


def loft(p, rings, strips, tiles, inside=False, closed=True):
    """Skin over rings of (points, middle); strips(i, k) names the strip of a face, tiles are the s of each ring."""
    n = len(rings[0][0])
    for i, ((a, ma), (b, mb)) in enumerate(zip(rings, rings[1:])):
        for k in range(n if closed else n - 1):
            j = (k + 1) % n
            strip = strips(i, k) if callable(strips) else strips
            t0, t1 = (abs(1 - 2 * v / (n if closed else n - 1)) for v in (k, k + 1))  # both flanks alike
            s0, s1 = RED if strip == "missile_red" else tiles[i:i + 2]
            uv = lambda s, t: p.sheet.uv("missile" if strip == "missile_red" else strip, s, t)
            points = [a[k], a[j], b[j], b[k]]
            mid = (np.array(ma) + mb) / 2
            if inside:
                mid = 2 * np.mean(points, 0) - mid
            outward(p, points, [uv(s0, t0), uv(s0, t1), uv(s1, t1), uv(s1, t0)], mid)


def ring(y, r, n, x=0.0, z=0.0):
    turns = [2 * math.pi * k / n - math.pi / 2 for k in range(n)]
    return [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in turns], (x, y, z)


def turned(p, outline, n, strip, x=0.0, z=0.0, inside=False, tile=0.12):
    """Body of revolution along y: outline is [(y, radius)]; strip one name, or one for each piece."""
    y0 = outline[0][0]
    loft(p, [ring(y, max(r, 0.0005), n, x, z) for y, r in outline], strip if isinstance(strip, str) else lambda i, k: strip[i],
         [(y - y0) * tile for y, _ in outline], inside)


def disc(p, y, r, n, strip, front):
    points, mid = ring(y, r, n)
    outward(p, points, [p.sheet.uv(strip, 0.02 * a, 0.5 + 0.4 * (c / r)) for a, _, c in points], (0, y + (0.1 if front else -0.1), 0))


def hull(p):
    n = (24, 14, 8)[p.level]
    rows = [HULL[i] for i in (range(11), (0, 2, 3, 5, 7, 8, 10), (0, 3, 5, 7, 8, 10))[p.level]]
    glare = (2, 1, 1)[p.level]
    rings = []
    for y, wide, mid, above, below in rows:
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n - math.pi / 2
            pts.append((wide * math.cos(a), y, mid + math.sin(a) * (above if math.sin(a) > 0 else below)))
        rings.append((pts, (0, y, mid)))

    def strips(i, k):
        if rows[i][0] == 0.92:
            return "missile_red"
        if rows[i + 1][0] <= -1.0 and n // 2 - glare <= k < n // 2 + glare:
            return "night"
        return "silver"
    loft(p, rings, strips, [r[0] * 0.10 for r in rows])
    # The intake: a bright lip, the dark duct and the shock cone standing in it.
    if p.level == 2:
        disc(p, -1.70, 0.186, n, "dark", True)
        turned(p, [(-1.90, 0), (-1.70, 0.10)], 5, "night")
    else:
        turned(p, [(-1.70, 0.186), (-1.715, 0.174)], n, "steel")
        turned(p, [(-1.715, 0.174), (-1.68, 0.160)], n, "steel", inside=True)
        turned(p, [(-1.68, 0.160), (-1.52, 0.150)], n, "dark", inside=True)
        disc(p, -1.52, 0.150, n, "dark", True)
        turned(p, [(-1.90, 0), (-1.74, 0.058), (-1.52, 0.098)], (14, 8)[p.level], "night")
    # Jet pipe: burnt steel, hollow, a glow at its bottom.
    turned(p, [(1.60, 0.176), (1.66, 0.166), (1.78, 0.138)] if p.level == 0 else [(1.60, 0.174), (1.78, 0.138)], n, "steel", z=0.03)
    if p.level < 2:
        turned(p, [(1.78, 0.138), (1.62, 0.120)], n, "dark", z=0.03, inside=True)
    with p.at(0, 0, 0, 0.03):
        disc(p, 1.62 if p.level < 2 else 1.78, 0.122 if p.level < 2 else 0.138, n, "flame" if p.level < 2 else "dark", False)


def shell(p, rows, strips, tiles, n):
    """Half a tube on the hull's back: rows of y, half width, foot, top."""
    rings = []
    for y, wide, foot, top in rows:
        rings.append(([(wide * math.cos(a), y, foot + (top - foot) * math.sin(a)) for a in (math.pi * k / n for k in range(n + 1))], (0, y, foot - 0.05)))
    for i, ((a, ma), (b, mb)) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            t0, t1 = (1 - math.sin(math.pi * v / n) for v in (k, k + 1))
            uv = lambda s, t: p.sheet.uv(strips, s, 0.28 + 0.69 * t if strips == "canopy" else 0.03 + 0.94 * t)  # the pale top row of the glass would look like paint
            outward(p, [a[k], a[k + 1], b[k + 1], b[k]], [uv(tiles[i], t0), uv(tiles[i], t1), uv(tiles[i + 1], t1), uv(tiles[i + 1], t0)], (np.array(ma) + mb) / 2)
    return rings


def canopy(p):
    n = (10, 6, 4)[p.level]
    spine = [(-0.42, 0.120, 0.20, 0.425), (-0.10, 0.108, 0.20, 0.410), (0.50, 0.080, 0.20, 0.345), (1.00, 0.040, 0.18, 0.265)]
    shell(p, spine if p.level < 2 else spine[::3], "silver", [0.1 * r[0] for r in (spine if p.level < 2 else spine[::3])], n)
    glass = [(-1.12, 0.050, 0.225, 0.245), (-0.98, 0.112, 0.215, 0.345), (-0.86, 0.138, 0.215, 0.425), (-0.68, 0.150, 0.215, 0.470),
             (-0.50, 0.142, 0.215, 0.462), (-0.34, 0.122, 0.215, 0.425)]
    glass = [glass[i] for i in (range(6), (0, 2, 3, 5), (0, 2, 5))[p.level]]
    shell(p, glass, "canopy", [0.01 + 0.11 * (r[0] + 1.12) / 0.78 for r in glass], n)
    if p.level == 2:
        return
    for y, wide, top in ((-0.86, 0.142, 0.431), (-0.40, 0.132, 0.445))[:2 if p.level == 0 else 1]:  # frames
        shell(p, [(y - 0.014, wide, 0.21, top), (y + 0.014, wide + 0.002, 0.21, top + 0.006)], "steel", (0, 0.05), n)


def surface(p, stations, place, strip="silver", tip=None):
    """Wing, tailplane or fin; the last piece may wear another colour."""
    shares = [SECTION[i] for i in ((0, 1, 2, 3, 4), (0, 2, 3, 4), (0, 2, 4))[p.level]]
    stations = stations if p.level < 2 else [stations[0], stations[-2], stations[-1]] if tip else [stations[0], stations[-1]]
    last = len(stations) - 2
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        wear = tip if tip and i == last else strip
        for s in (1, -1):
            for (c0, h0), (c1, h1) in zip(shares, shares[1:]):
                points = [place(q[0], q[1] + c * q[2], s * h * q[3] / 2) for q, c, h in ((a, c0, h0), (b, c0, h0), (b, c1, h1), (a, c1, h1))]
                if wear == "missile_red":
                    uvs = [p.sheet.uv("missile", RED[0] + (RED[1] - RED[0]) * c, t) for c, t in ((c0, 0.4), (c0, 0.1), (c1, 0.1), (c1, 0.4))]
                else:
                    uvs = [p.sheet.uv(wear, 0.13 * o, c) for o, c in ((a[0], c0), (b[0], c0), (b[0], c1), (a[0], c1))]
                middle = place((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + (c0 + c1) / 4 * (a[2] + b[2]), 0)
                outward(p, points, uvs, middle)
        if i == last:  # closes the tip
            q = b
            top = [place(q[0], q[1] + c * q[2], h * q[3] / 2) for c, h in shares]
            low = [place(q[0], q[1] + c * q[2], -h * q[3] / 2) for c, h in shares[::-1]]
            outward(p, top + low[1:], [p.sheet.uv("steel", 0.01 * k, 0.5) for k in range(len(top + low) - 1)], place(q[0] - 0.1, q[1] + q[2] / 2, 0))


def patch(p, stations, place, out, share, strip, side=1, lift=0.0025, tile=0.10):
    """Painted plate just above a lifting surface: out and share are its two limits. It must not cross a knee of SECTION."""
    shares = [SECTION[i] for i in ((0, 1, 2, 3, 4), (0, 2, 3, 4), (0, 2, 4))[p.level]]
    points, uvs = [], []
    for o, c, s, t in ((out[0], share[0], 0, 0), (out[1], share[0], 1, 0), (out[1], share[1], 1, 1), (out[0], share[1], 0, 1)):
        lead, chord, thick = (float(np.interp(o, [q[0] for q in stations], [q[i] for q in stations])) for i in (1, 2, 3))
        h = float(np.interp(c, *zip(*shares)))
        points.append(place(o, lead + c * chord, side * (h * thick / 2 + lift)))
        uvs.append(p.sheet.uv(strip, tile * s, t))
    outward(p, points, uvs, place(sum(out) / 2, points[0][1], -side))


def missile(p, x, y, z):
    """Heat-seeking missile 0.92 long: glass eye, four canards, four tail fins."""
    n = (8, 6, 4)[p.level]
    r = 0.030
    if p.level == 2:
        turned(p, [(y - 0.46, 0), (y - 0.36, r), (y + 0.46, r)], n, "missile", x, z)
        return
    turned(p, [(y - 0.46, 0.006), (y - 0.43, 0.020), (y - 0.36, r)], n, "night", x, z)
    turned(p, [(y - 0.36, r), (y + 0.46, r)], n, "missile", x, z, tile=0.9)
    turned(p, [(y + 0.46, r), (y + 0.44, 0.001)], n, "dark", x, z, inside=True)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        for y0, y1, y2, out in ((y - 0.32, y - 0.25, y - 0.20, 0.085), (y + 0.26, y + 0.38, y + 0.46, 0.105))[1 if p.level else 0:]:
            p.sheet2([(x + c * r * 0.8, y0, z + s * r * 0.8), (x + c * r * 0.8, y2, z + s * r * 0.8), (x + c * out, y2, z + s * out), (x + c * out, y1, z + s * out)],
                     "steel", 0.05)


def pylon(p, x, y0, y1, z0, z1, wide=0.016):
    """Blade between wing and load, swept forward at its foot."""
    a, b = [(y0, z1), (y0 + 0.10, z0), (y1, z0), (y1 - 0.03, z1)], wide / 2
    for s in (-1, 1):
        pts = [(x + s * b, y, z) for y, z in a]
        outward(p, pts, [p.sheet.uv("grey", 0.1 * y, 0.5 + z) for y, z in a], (x, (y0 + y1) / 2, (z0 + z1) / 2))
    for (y, z), (yy, zz) in ((a[0], a[1]), (a[2], a[3])):
        outward(p, [(x - b, y, z), (x + b, y, z), (x + b, yy, zz), (x - b, yy, zz)], [p.sheet.uv("steel", 0.01 * k, 0.5) for k in range(4)], (x, (y0 + y1) / 2, (z0 + z1) / 2))


def drop_tank(p):
    n = (14, 8, 5)[p.level]
    z = -0.405
    line = [(-0.66, 0.0), (-0.60, 0.040), (-0.46, 0.078), (-0.22, 0.100), (0.16, 0.100), (0.42, 0.072), (0.66, 0.012)]
    line = [line[i] for i in (range(7), (0, 2, 3, 4, 6), (0, 3, 4, 6))[p.level]]
    turned(p, line, n, ["missile_red" if p.level < 2 and i == (1 if p.level == 0 else 0) else "grey" for i in range(len(line) - 1)], z=z)
    pylon(p, 0, -0.32, 0.26, -0.25, z + 0.08, 0.03)
    if p.level == 0:
        for s in (-1, 1):
            p.sheet2([(s * 0.05, 0.44, z), (s * 0.03, 0.62, z), (s * 0.16, 0.66, z - 0.05), (s * 0.16, 0.56, z - 0.05)], "grey", 0.05)


def details(p):
    """What only level 0 shows, and what level 1 keeps of it."""
    fine = p.level == 0
    for s in (-1, 1):
        place, tail = wing_place(s), tail_place(s)
        for side in (1, -1) if fine else (1,):
            patch(p, WING, place, (0.29, 0.655), (0.75, 0.98), "grey", side)  # flap, aileron, their hinge line
            patch(p, WING, place, (0.675, 1.20), (0.75, 0.98), "grey", side)
            patch(p, WING, place, (0.27, 0.66), (0.725, 0.75), "dark", side)
            patch(p, WING, place, (0.66, 1.20), (0.725, 0.75), "dark", side)
        patch(p, WING, place, (0.66, 1.20), (0.02, 0.095) if fine else (0.02, 0.10), "steel")  # slat
        patch(p, TAIL, tail, (0.22, 0.60), (0.735, 0.76), "dark")
        # Fence across the wing.
        lead, chord = (float(np.interp(0.74, [q[0] for q in WING], [q[i] for q in WING])) for i in (1, 2))
        pts = [place(0.74, lead + c * chord, h) for c, h in ((0.0, 0.0), (0.62, 0.012), (0.60, 0.058), (0.06, 0.050))]
        p.sheet2(pts, "steel", 0.1)
        patch(p, FIN, lambda o, y, h, s=s: (s * h, y, o), (0.34, 0.76), (0.735, 0.765), "dark")
        if not fine:
            continue
        patch(p, WING, place, (0.30, 0.56), (0.14, 0.36), "grey")  # wing-root panel
        patch(p, WING, place, (0.45, 0.58), (0.44, 0.60), "steel")  # undercarriage hatch
        patch(p, WING, place, (0.96, 1.15), (0.42, 0.66), "grey")
        a, b = sorted((s * 1.370, s * 1.390))
        p.box(a, 0.70, b, 0.77, -0.110, -0.096, "brass", top="brass", below=True)  # tip light
        # Cannon in a blister low on the nose, the muzzle dark.
        turned(p, [(-1.42, 0.020), (-1.30, 0.030), (-0.86, 0.034), (-0.66, 0.004)], 6, "steel", s * 0.165, -0.150)
        turned(p, [(-1.58, 0.013), (-1.38, 0.013)], 6, "dark", s * 0.165, -0.150)
        p.quad([(s * 0.165 - 0.012, -1.58, -0.162), (s * 0.165 + 0.012, -1.58, -0.162), (s * 0.165 + 0.012, -1.58, -0.138), (s * 0.165 - 0.012, -1.58, -0.138)], "dark", 0.02)
        # Scoop on the flank, air brake and engine hatch.
        a, b = sorted((s * 0.205, s * 0.262))
        p.box(a, 0.62, b, 0.86, 0.075, 0.125, "steel", top="silver", ends="silver", below=True)
        p.quad([(a + 0.006, 0.617, 0.083), (b - 0.006, 0.617, 0.083), (b - 0.006, 0.617, 0.119), (a + 0.006, 0.617, 0.119)], "dark", 0.05)
        # Strakes under the tail.
        p.sheet2([(s * 0.10, 1.02, -0.17), (s * 0.09, 1.52, -0.13), (s * 0.17, 1.50, -0.26), (s * 0.18, 1.22, -0.29)], "silver", 0.05)
    # Pitot boom under the lip, blade aerial on the spine, parachute housing at the foot of the fin.
    p.tube((0, -1.60, -0.196), (0, -2.02, -0.205), 0.010 if fine else 0.013, "steel", 5 if fine else 3, "steel")
    if fine:
        p.sheet2([(0, 0.10, 0.39), (0, 0.24, 0.37), (0, 0.25, 0.47), (0, 0.19, 0.47)], "night", 0.04)
        turned(p, [(1.34, 0.010), (1.42, 0.044), (1.74, 0.044), (1.78, 0.030)], 8, ["silver", "silver", "steel"], z=0.232)
        with p.at(0, 0, 0, 0.232):
            disc(p, 1.78, 0.030, 8, "dark", False)
        turned(p, [(1.655, 0.002), (1.68, 0.016), (1.82, 0.016), (1.83, 0.001)], 6, "night", z=0.86)  # tail warning set


def build(sheet, level):
    p = Part(sheet, level)
    hull(p)
    canopy(p)
    for s in (-1, 1):
        surface(p, WING, wing_place(s), tip="missile_red")
        surface(p, TAIL, tail_place(s))
        missile(p, s * 0.92, 0.24, -0.215)
        if level < 2:
            pylon(p, s * 0.92, 0.20, 0.60, -0.092, -0.185)
    surface(p, FIN, fin_place, tip="missile_red")
    drop_tank(p)
    if level < 2:
        details(p)
    return p.done()
