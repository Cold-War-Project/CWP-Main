"""The model army_tank_carrier, a tracked infantry fighting vehicle of 1950 to 1990, built by tools/3d/army.py.

A low boxy hull with a long sloped front, a small turret with an autocannon and one missile tube, firing ports along
both sides, hatches over the squad and two thick rear doors. No single real vehicle: the parts are those of the type."""
from army import *

OUTER, INNER = 0.70, 0.49  # the tracks across x
WHEELS = [-0.93 + 0.375 * k for k in range(6)]
SPROCKET, IDLER = (-1.235, 0.285, 0.15), (1.235, 0.265, 0.14)  # y, z, radius
# hull above the tracks: z, front, rear, half width
RINGS = [(0.45, -1.48, 1.40, 0.70), (0.61, -1.15, 1.40, 0.70), (0.87, -0.60, 1.375, 0.59)]
ROOF = RINGS[-1][0]
TURRET = (0.0, -0.04)
TRUNNION, REACH, PITCH = (0.0, -0.36, 1.015), 1.12, math.radians(5)


def along(d, x=0.0, up=0.0):
    """A point d in front of the gun's trunnion, on the raised barrel."""
    return (TRUNNION[0] + x, TRUNNION[1] - d * math.cos(PITCH) - up * math.sin(PITCH), TRUNNION[2] + d * math.sin(PITCH) + up * math.cos(PITCH))


SPOTS = {"loc_cannon": along(REACH + 0.02)}


@contextmanager
def frame(p, origin, u, v):
    """What follows lies on a plane: x along u, y along v, z outwards."""
    o, u, v = (np.array(q, float) for q in (origin, u, v))
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
    n = np.cross(u, v)
    keep = p.face
    p.face = lambda points, uvs: keep([tuple(o + q[0] * u + q[1] * v + q[2] * n) for q in points], uvs)
    try:
        yield
    finally:
        del p.face  # the method of the class shows again


def side(p, s):
    """The sloped upper side, s = 1 right, -1 left: x runs to the rear on the right and to the front on the left."""
    (z0, _, _, a), (z1, _, _, b) = RINGS[1:]
    return frame(p, (s * a, 0, z0), (0, s, 0), (s * (b - a), 0, z1 - z0))


def glacis(p):
    (z0, y0, _, _), (z1, y1, _, _) = RINGS[1:]
    return frame(p, (0, y0, z0), (1, 0, 0), (0, y1 - y0, z1 - z0))


def rear(p):
    return frame(p, (0, 1.40, 0), (-1, 0, 0), (0, 0, 1))


def skin(p, points, out, strip="olive", shift=0.0, high=0.42, rows=(0.0, 1.0)):
    """Flat face of any outline, turned to look along `out`, its plate marks level and at one scale."""
    q = [np.array(v, float) for v in points]
    n = sum((np.cross(a - q[0], b - q[0]) for a, b in zip(q[1:], q[2:])), np.zeros(3))
    if n @ np.array(out, float) < 0:
        q, n = q[::-1], -n
    n /= np.linalg.norm(n)
    u = np.array((-n[1], n[0], 0)) if abs(n[2]) < 0.95 else np.array((1.0, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    ups = [c @ v for c in q]
    low, tall = min(ups), max(max(ups) - min(ups), 1e-6)
    p.face([tuple(c) for c in q], [p.sheet.uv(strip, shift + 48 / 1024 / high * (c @ u), rows[1] - (rows[1] - rows[0]) * (h - low) / tall) for c, h in zip(q, ups)])


def disc(p, x, y, z, r, s, strip, n, turn=0.0):
    """Round face looking to s along x."""
    skin(p, [(x, y + r * math.cos(turn + 2 * math.pi * k / n), z + r * math.sin(turn + 2 * math.pi * k / n)) for k in range(n)], (s, 0, 0), strip, 0.37 * y, 0.5)


def ring(p, x0, x1, y, z, r0, r1, s, strip, n, tread=False):
    """Faces between two circles across x; the second may be smaller or deeper. A tread has no faces towards the ground."""
    for k in range(n):
        if tread and math.sin(2 * math.pi * (k + 0.5) / n) < -0.6:
            continue
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        c, m = lambda x, r, t: (x, y + r * math.cos(t), z + r * math.sin(t)), (a + b) / 2
        out = (0, math.cos(m), math.sin(m)) if x0 != x1 and r0 == r1 else (s, 0.0, 0.0)
        q = [c(x0, r0, a), c(x0, r0, b), c(x1, r1, b), c(x1, r1, a)]
        nrm = np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0])
        p.quad(q if nrm @ np.array(out) > 0 else [q[1], q[0], q[3], q[2]], strip, 0.05, 0.05 * k)


def wheel(p, s, y, z, r, toothed=False):
    """Road wheel: rubber tyre, dished steel disc, hub."""
    n = (11 if not toothed else 8, 8, 6)[p.level]
    x = s * (OUTER - 0.02)
    if p.level:  # flat pictures of wheels, in front of the flat side of the track
        x = s * (OUTER + 0.006)
        disc(p, x, y, z, r, s, "rubber", n)
        disc(p, x + s * 0.004, y, z, r * 0.74, s, "olive", n)
        if p.level == 1:
            disc(p, x + s * 0.008, y, z, r * 0.24, s, "steel", 4)
        return
    ring(p, x - s * 0.13, x, y, z, r, r, s, "rubber" if not toothed else "steel", n, True)
    ring(p, x, x, y, z, r, r * 0.80, s, "rubber" if not toothed else "steel", n)
    ring(p, x, x - s * 0.035, y, z, r * 0.80, r * 0.66, s, "olive", n)
    disc(p, x - s * 0.035, y, z, r * 0.66, s, "olive", n)
    ring(p, x - s * 0.035, x + s * 0.006, y, z, r * 0.27, r * 0.27, s, "olive", 5)
    disc(p, x + s * 0.006, y, z, r * 0.27, s, "steel", 5)


def track(p, s):
    level = p.level
    def arc(c, r, a0, a1, n):
        return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    n, t = (5, 3, 2)[level], 0.032
    def line(extra):  # anticlockwise seen from the right: along the ground to the rear, up, forwards, down
        return [(-0.98, 0.032 - extra), (0.98, 0.032 - extra)] + arc(IDLER, IDLER[2] + extra, -52, 90, n) + arc(SPROCKET, SPROCKET[2] + extra, 90, 232, n)
    out, inn = line(t), line(0.0)
    m, run = len(out), 0.0
    a, b = s * INNER, s * OUTER
    for i in range(m):
        j = (i + 1) % m
        (y0, z0), (y1, z1) = out[i], out[j]
        (v0, w0), (v1, w1) = inn[i], inn[j]
        long = math.dist(out[i], out[j])
        rep, normal = long / 1.05, (0, z1 - z0, y0 - y1)
        q = [(a, y0, z0), (a, y1, z1), (b, y1, z1), (b, y0, z0)]
        if s < 0:  # the same loop from the other side
            q = [q[3], q[2], q[1], q[0]]
        p.quad(q, "track", rep, run)
        if level == 0:
            q = [(b, y0, z0), (b, y1, z1), (b, v1, w1), (b, v0, w0)]
            p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], "track", rep, run, (0.0, 0.2))
        if level == 0 and i in (0, 1, 2, 2 + n, m - 2, m - 1):  # the inside, but not behind the end wheels
            q = [(a, v1, w1), (a, v0, w0), (b, v0, w0), (b, v1, w1)]
            p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], "dark", rep)
        if level == 0:
            for k in range(max(1, round(long / 0.11))):  # grousers, so that the edge of the track is not a clean line
                if 1 < i < 1 + n or i > m - n - 1 or i == 0:
                    f = (k + 0.5) / max(1, round(long / 0.11))
                    c, d = np.array((y0 + (y1 - y0) * f, z0 + (z1 - z0) * f)), np.array((y1 - y0, z1 - z0)) / long
                    if c[1] < 0.02:
                        continue
                    o = np.array((d[1], -d[0]))
                    lo, hi = c - d * 0.02, c + d * 0.02
                    lt, ht = lo + o * 0.018, hi + o * 0.018
                    x0, x1 = sorted((a, b))
                    p.quad([(x0, *lt), (x0, *ht), (x1, *ht), (x1, *lt)], "steel", 0.2)
                    p.quad([(x0, *lo), (x0, *lt), (x1, *lt), (x1, *lo)], "dark", 0.2)
                    p.quad([(x0, *ht), (x0, *hi), (x1, *hi), (x1, *ht)], "dark", 0.2)
        run += rep
    if level:  # the edge of the track, and the dark between the wheels
        skin(p, [(b, *q) for q in out], (s, 0, 0), "steel")
        skin(p, [(s * (OUTER + 0.003), *q) for q in inn], (s, 0, 0), "dark")
    skin(p, [(a, *q) for q in out], (-s, 0, 0), "dark")  # seen from the front, under the nose
    for y in WHEELS:
        wheel(p, s, y, 0.196, 0.163)
    for y, z, r in (SPROCKET, IDLER):
        wheel(p, s, y, z, r * 0.94, True)
    if level == 0:
        for y in (-0.56, 0.20, 0.95):  # return rollers
            disc(p, s * 0.66, y, 0.385, 0.045, s, "olive", 6)


def hull(p):
    level = p.level
    # belly between the tracks
    y0, y1, z0, z1 = -1.06, 1.40, 0.18, RINGS[0][0]
    front = RINGS[0][1]
    skin(p, [(-INNER, y0, z0), (INNER, y0, z0), (INNER, front, z1), (-INNER, front, z1)], (0, -1, -0.5), rows=(0.2, 1))
    skin(p, [(-INNER, y1, z0), (INNER, y1, z0), (INNER, y1, z1), (-INNER, y1, z1)], (0, 1, 0), rows=(0.4, 1))
    for s in (-1, 1):
        skin(p, [(s * INNER, y0, z0), (s * INNER, y1, z0), (s * INNER, y1, z1), (s * INNER, front, z1)], (s, 0, 0), "dark" if level == 0 else "olive")
        if level < 2:  # underside of the front corner and the shelf over the track
            skin(p, [(s * INNER, front, z1), (s * OUTER, front, z1), (s * OUTER, y1, z1), (s * INNER, y1, z1)], (0, 0, -1), "dark")
    for i, ((z0, a0, b0, w0), (z1, a1, b1, w1)) in enumerate(zip(RINGS, RINGS[1:])):
        rows = ((0.45, 1.0), (0.0, 0.95))[i]
        skin(p, [(-w0, a0, z0), (w0, a0, z0), (w1, a1, z1), (-w1, a1, z1)], (0, -1, 1), rows=(rows[0], rows[1] - 0.15))
        skin(p, [(-w0, b0, z0), (w0, b0, z0), (w1, b1, z1), (-w1, b1, z1)], (0, 1, 0), rows=rows)
        for s in (-1, 1):
            skin(p, [(s * w0, a0, z0), (s * w0, b0, z0), (s * w1, b1, z1), (s * w1, a1, z1)], (s, 0, 0), shift=0.2 * s, rows=rows)
    z, a, b, w = RINGS[-1]
    skin(p, [(-w, a, z), (w, a, z), (w, b, z), (-w, b, z)], (0, 0, 1), high=0.8, rows=(0.1, 0.7))
    if level == 2:
        return
    for s in (-1, 1):  # flaps before and behind the tracks
        x0, x1 = sorted((s * (INNER + 0.01), s * OUTER))
        for y, k in ((-1.478, -1), (1.40, 1)):
            q = [(x0, y - 0.0, 0.46), (x1, y, 0.46), (x1, y + k * 0.015, 0.33), (x0, y + k * 0.015, 0.33)]
            skin(p, q, (0, k, 0), "rubber")
            skin(p, [(c[0], c[1] - k * 0.004, c[2]) for c in q], (0, -k, 0), "rubber")
        p.box(*((OUTER - 0.002, -1.12) if s > 0 else (-OUTER - 0.018, -1.12)), *((OUTER + 0.018, 1.38) if s > 0 else (-OUTER + 0.002, 1.38)), 0.44, 0.475, "olive", top="olive", below=True)  # rubbing strake


def front(p):
    """Trim vane, lamps, engine louvres, driver's hatch, tow hooks."""
    level = p.level
    fine = level == 0
    (z0, y0, _, _), (z1, y1, _, _) = RINGS[:2]
    with frame(p, (0, y0, z0), (1, 0, 0), (0, y1 - y0, z1 - z0)):  # the lower slope
        p.box(-0.50, 0.05, 0.50, 0.43, 0.018, 0.048, "olive", top="olive", below=False)  # trim vane, folded flat
        if level < 2:
            for x in (-0.34, 0.0, 0.34):
                p.box(x - 0.018, 0.06, x + 0.018, 0.42, 0.048, 0.066, "olive", top="steel")
        if fine:
            for x in (-0.42, 0.42):
                p.tube((x, 0.43, 0.03), (x, 0.52, 0.02), 0.014, "steel", 4)
            for x in (-0.17, 0.17):
                p.box(x - 0.03, 0.02, x + 0.03, 0.07, 0.0, 0.055, "steel", top="steel")
    if level == 2:
        return
    with glacis(p):
        p.box(0.08, 0.17, 0.50, 0.50, 0, 0.022, "olive", top="olive")  # engine deck
        p.pic([(0.11, 0.20, 0.026), (0.47, 0.20, 0.026), (0.47, 0.47, 0.026), (0.11, 0.47, 0.026)], "louvres")
        for k in range(4 if fine else 2):  # spare links on the other half
            x = -0.52 + (0.115 if fine else 0.23) * k
            w = 0.10 if fine else 0.21
            p.quad([(x, 0.20, 0.034), (x + w, 0.20, 0.034), (x + w, 0.38, 0.034), (x, 0.38, 0.034)], "track", 1 / 16 * (1 if fine else 2), k / 16)
            p.quad([(x, 0.20, 0), (x + w, 0.20, 0), (x + w, 0.20, 0.034), (x, 0.20, 0.034)], "dark", 0.1)
            if fine:
                for a, b in ((x, -1), (x + w, 1)):
                    q = [(a, 0.20, 0), (a, 0.38, 0), (a, 0.38, 0.034), (a, 0.20, 0.034)]
                    p.quad(q if b > 0 else [q[1], q[0], q[3], q[2]], "dark", 0.1)
        for s in (-1, 1):  # lamps behind bars
            x = s * 0.585
            p.box(x - 0.055, 0.0, x + 0.055, 0.07, 0, 0.115, "olive", top="olive")
            p.pic([(x - 0.05, -0.004, 0.012), (x + 0.05, -0.004, 0.012), (x + 0.05, -0.004, 0.108), (x - 0.05, -0.004, 0.108)], "headlamp")
            if fine:
                for d in (-0.07, 0.07):
                    p.tube((x + d, -0.05, 0), (x + d, -0.05, 0.14), 0.008, "steel", 3)
                    p.tube((x + d, -0.05, 0.14), (x + d, 0.09, 0.14), 0.008, "steel", 3)
                p.tube((x - 0.07, -0.05, 0.14), (x + 0.07, -0.05, 0.14), 0.008, "steel", 3)
    p.drum(-0.33, -0.47, ROOF, ROOF + 0.035, 0.125, "olive", cap="olive", sides=(10, 7)[level])  # driver
    if fine:
        for a in (-32, 0, 32):
            with p.at(-0.33, -0.47, a, ROOF):
                p.cube(-0.035, -0.165, 0.035, -0.125, 0, 0.05, "olive")
                p.quad([(-0.028, -0.167, 0.015), (0.028, -0.167, 0.015), (0.028, -0.167, 0.045), (-0.028, -0.167, 0.045)], "canopy", 0.08, 0.02)
        for s in (-1, 1):
            p.tube((s * 0.30, -1.36, 0.36), (s * 0.30, -1.48, 0.33), 0.022, "steel", 5, "steel")
            p.tube((s * 0.30, -1.46, 0.30), (s * 0.30, -1.46, 0.40), 0.018, "steel", 4, "steel")


def flanks(p):
    """Firing ports with a vision block above each, exhaust, tools and tow rope."""
    level = p.level
    fine = level == 0
    for s in (-1, 1):
        with side(p, s):
            for y in (0.02, 0.36, 0.70, 1.04):
                x = s * y
                if fine:
                    p.drum(x, 0.095, 0, 0.022, 0.058, "olive", 0.052, "olive", sides=8)
                    p.drum(x, 0.095, 0.022, 0.038, 0.026, "steel", cap="dark", sides=4)
                    p.cube(x - 0.055, 0.185, x + 0.055, 0.235, 0, 0.032, "olive")
                    p.quad([(x - 0.045, 0.193, 0.034), (x + 0.045, 0.193, 0.034), (x + 0.045, 0.228, 0.034), (x - 0.045, 0.228, 0.034)], "canopy", 0.09, 0.02)
                elif level == 1:
                    p.drum(x, 0.095, 0, 0.022, 0.058, "olive", 0.05, "dark", sides=6)
                    p.quad([(x - 0.05, 0.185, 0.012), (x + 0.05, 0.185, 0.012), (x + 0.05, 0.235, 0.012), (x - 0.05, 0.235, 0.012)], "canopy", 0.09, 0.02)
                else:
                    p.quad([(x - 0.05, 0.05, 0.006), (x + 0.05, 0.05, 0.006), (x + 0.05, 0.15, 0.006), (x - 0.05, 0.15, 0.006)], "dark", 0.1)
            if level < 2 and s > 0:  # engine exhaust
                p.box(-0.62, 0.05, -0.24, 0.20, 0, 0.03, "olive", top="olive")
                p.pic([(-0.60, 0.06, 0.034), (-0.26, 0.06, 0.034), (-0.26, 0.19, 0.034), (-0.60, 0.19, 0.034)], "louvres")
            if level < 2 and s < 0:  # tool box
                p.box(0.20, 0.03, 0.58, 0.17, 0, 0.075, "olive", top="olive")
                if fine:
                    for x in (0.28, 0.50):
                        p.box(x - 0.012, 0.10, x + 0.012, 0.172, 0.075, 0.084, "steel", top="steel")
        if fine:  # tow rope on the upright part, sagging between its hooks
            x = s * (OUTER + 0.014)
            line = [(-0.86, 0.575), (-0.55, 0.535), (-0.20, 0.565), (0.15, 0.53), (0.50, 0.565), (0.85, 0.53), (1.20, 0.57)]
            for a, b in zip(line, line[1:]):
                p.tube((x, *a), (x, *b), 0.014, "steel", 3)
            for y, z in line[::3]:
                p.box(*sorted((s * OUTER, s * (OUTER + 0.03)))[:1], y - 0.015, max(s * OUTER, s * (OUTER + 0.03)), y + 0.015, z - 0.022, z + 0.022, "dark", top="dark")
    if fine:  # shovel and pickaxe handle above the ports on the left
        p.tube((-0.60, -0.30, 0.885), (-0.60, 0.45, 0.885), 0.014, "tarp", 4)


def doors(p):
    """Two thick rear doors, lamps, water can and rolled bedding."""
    level = p.level
    with rear(p):
        for s in (-1, 1) if level < 2 else ():  # tail lamps, a small amber glass in a dark box
            p.quad([(s * 0.575 - 0.03, 0.52, 0.037), (s * 0.575 + 0.03, 0.52, 0.037), (s * 0.575 + 0.03, 0.555, 0.037), (s * 0.575 - 0.03, 0.555, 0.037)], "brass", 0.05)
        for s in (-1, 1):
            a, b = sorted((s * 0.018, s * 0.46))
            e = 0.05  # bulged: the doors hold fuel
            lo = [(a, 0.24, 0), (b, 0.24, 0), (b, 0.83, -0.03), (a, 0.83, -0.03)]
            hi = [(a + e / 2, 0.24 + e, 0.085), (b - e / 2, 0.24 + e, 0.085), (b - e / 2, 0.83 - e, 0.07), (a + e / 2, 0.83 - e, 0.07)]
            for i in range(4):
                j = (i + 1) % 4
                p.quad([lo[i], lo[j], hi[j], hi[i]], "olive", 0.06, 0.1 * i, (0.3, 1.0))
            p.quad(hi, "olive", 0.09, 0.30 + 0.17 * s)
            if level == 2:
                continue
            m = (a + b) / 2
            p.drum(m, 0.64, 0.06, 0.098, 0.05, "olive", cap="dark", sides=(8, 6)[level])
            p.box(m - 0.05, 0.72, m + 0.05, 0.765, 0.06, 0.09, "olive", top="canopy")
            x = s * 0.075
            p.box(x - 0.014, 0.42, x + 0.014, 0.56, 0.07, 0.108, "steel", top="steel")  # handle
            x = s * 0.575
            p.box(x - 0.05, 0.50, x + 0.05, 0.60, 0, 0.035, "dark", top="dark")  # tail lamp
            if level == 0:
                for z in (0.34, 0.72):  # hinges
                    p.tube((s * 0.47, z - 0.04, 0.02), (s * 0.47, z + 0.04, 0.02), 0.022, "steel", 4)
                p.tube((s * 0.52, 0.66, 0), (s * 0.52, 0.66, 0.05), 0.012, "steel", 3)
                p.tube((s * 0.62, 0.66, 0), (s * 0.60, 0.66, 0.05), 0.012, "steel", 3)
                p.tube((s * 0.51, 0.66, 0.05), (s * 0.62, 0.66, 0.05), 0.012, "steel", 3)
                p.box(s * 0.25 - 0.10, 0.185, s * 0.25 + 0.10, 0.215, 0, 0.12, "steel", top="steel", below=True)  # step


def roof(p):
    """Hatches of the squad, one of them open, and kit tied down beside them."""
    level = p.level
    fine = level == 0
    for s in (-1, 1):
        for y in (0.66, 0.99):
            a, b = sorted((s * 0.03, s * 0.40))
            if (s, y) == (1, 0.66) and level < 2:  # open: lip, black hole, lid standing at its hinge
                p.box(a, y, b, y + 0.29, ROOF, ROOF + 0.02, "olive", top="dark")
                lid = [(b + 0.01, y + 0.29, ROOF + 0.01), (b + 0.01, y, ROOF + 0.01), (b + 0.10, y + 0.01, ROOF + 0.35), (b + 0.10, y + 0.28, ROOF + 0.35)]
                p.quad(lid, "olive", 0.08, 0.4)
                back = [(c[0] + 0.028, c[1], c[2] - 0.008) for c in lid]
                p.quad([back[1], back[0], back[3], back[2]], "olive", 0.08, 0.6)
                for i in (1, 2, 3):
                    j = (i + 1) % 4
                    p.quad([lid[i], lid[j], back[j], back[i]][::-1], "olive", 0.08)
            else:
                p.box(a, y, b, y + 0.29, ROOF, ROOF + 0.03, "olive", top="olive")
                if fine:
                    x = s * 0.30
                    p.box(x - 0.06, y + 0.10, x + 0.06, y + 0.13, ROOF + 0.03, ROOF + 0.05, "steel", top="steel")
                    for v in (0.05, 0.24):
                        p.tube((s * 0.41, y + v - 0.03, ROOF + 0.02), (s * 0.41, y + v + 0.03, ROOF + 0.02), 0.018, "steel", 4, "steel")
    if level == 2:
        return
    # bedding along the left edge, strapped
    n = (7, 5)[level]
    p.tube((-0.50, 0.55, ROOF + 0.065), (-0.50, 1.22, ROOF + 0.065), 0.068, "tarp", n, "tarp")
    if fine:
        for y in (0.68, 1.08):
            p.tube((-0.50, y - 0.014, ROOF + 0.065), (-0.50, y + 0.014, ROOF + 0.065), 0.075, "dark", n)
        with p.at(0.50, 1.14, 90, ROOF, 0.72):
            p.jerry(0, 0)
    for x, y, high in ((-0.52, 1.32, 0.50), (0.52, -0.38, 0.42)):  # aerials
        p.drum(x, y, ROOF, ROOF + 0.06, 0.022, "dark", cap="dark", sides=(6, 4)[level])
        p.tube((x, y, ROOF + 0.05), (x * 1.02, y + 0.05, ROOF + high), 0.008, "dark", 3)


def turret(p):
    level = p.level
    fine = level == 0
    n = (14, 10, 8)[level]
    def plan(f, z, back=0.0):  # a circle drawn out a little to the front, flattened there for the gun
        out = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n - math.pi / 2
            x, y = math.cos(a) * 0.43, math.sin(a) * (0.47 if math.sin(a) < 0 else 0.43)
            out.append((x * f, max(y, -0.43) * f + back, z))
        return out
    rows = [(1.0, ROOF, 0), (1.0, ROOF + 0.05, 0), (0.74, ROOF + 0.225, 0.02), (0.64, ROOF + 0.25, 0.02)]
    if level == 2:
        rows = [rows[0], (0.72, ROOF + 0.25, 0.02)]
    with p.at(*TURRET):
        rings = [plan(f, z, b) for f, z, b in rows]
        for i, (lo, hi) in enumerate(zip(rings, rings[1:])):
            t = ((0.75, 1.0), (0.1, 0.75), (0.0, 0.1))[i] if level < 2 else (0.0, 1.0)
            for k in range(n):
                j = (k + 1) % n
                p.quad([lo[k], lo[j], hi[j], hi[k]], "olive", 0.30 / n, 0.55 + 0.30 * k / n, t)
        skin(p, rings[-1], (0, 0, 1), shift=0.2, high=0.6, rows=(0.1, 0.7))
    # mantlet, gun and the machine gun beside it
    thick = (1.0, 1.15, 1.3)[level]
    sides = (8, 6, 4)[level]
    if level < 2:
        p.tube(along(0.02, -0.12), along(0.02, 0.12), 0.085, "olive", (10, 6)[level], "olive")
        p.tube(along(0.05), along(0.36), 0.050, "olive", sides, "dark")
        p.tube(along(0.36), along(REACH - 0.12), 0.027 * thick, "steel", sides)
        p.tube(along(REACH - 0.13), along(REACH), 0.041 * thick, "dark", sides, "dark")
        p.tube(along(0.05, 0.085), along(0.24, 0.085), 0.017, "dark", 4, "dark")
    else:
        p.tube(along(0.0), along(REACH), 0.036, "steel", 4, "dark")
    if fine:
        for d in (0.10, 0.33):
            p.tube(along(d), along(d + 0.025), 0.056, "steel", sides, "steel")
        for d in (0.03, 0.09):
            p.tube(along(REACH - d - 0.008), along(REACH - d + 0.008), 0.047, "steel", sides, "steel")
    # the missile in its launch tube, over the gun and to the right
    top, x, pitch = ROOF + 0.25, 0.17, math.radians(6)
    aim = lambda d: (x, 0.16 - d * math.cos(pitch), top + 0.115 + d * math.sin(pitch))
    n = (10, 7, 4)[level]
    p.tube(aim(0), aim(0.70), 0.062, "olive", n, "dark" if level == 2 else None)
    if level < 2:
        p.tube(aim(0.70), aim(0.74), 0.071, "sand", n, "sand")
        p.tube(aim(-0.04), aim(0.0), 0.071, "sand", n, "sand")
        p.box(x - 0.04, -0.14, x + 0.04, 0.10, top - 0.03, top + 0.085, "steel", top="steel")  # its rail
    if fine:
        p.tube(aim(0.34), aim(0.37), 0.068, "steel", n)
        p.box(x - 0.055, -0.02, x + 0.055, 0.07, top + 0.17, top + 0.225, "olive", top="olive")  # tracker of the missile
        p.quad([(x - 0.045, -0.022, top + 0.175), (x + 0.045, -0.022, top + 0.175), (x + 0.045, -0.022, top + 0.22), (x - 0.045, -0.022, top + 0.22)], "canopy", 0.08, 0.02)
    # commander's cupola and the gunner's sight
    cx, cy = -0.12, 0.06
    p.drum(cx, cy, top - 0.01, top + 0.055, 0.125, "olive", 0.115, "olive", sides=(12, 8, 5)[level])
    if level < 2:
        p.dome(cx, cy + 0.01, top + 0.055, 0.092, 0.035, "olive")
        p.box(-0.135, -0.235, -0.015, -0.115, top - 0.02, top + 0.09, "olive", top="olive")
        p.quad([(-0.122, -0.238, top + 0.02), (-0.028, -0.238, top + 0.02), (-0.028, -0.238, top + 0.08), (-0.122, -0.238, top + 0.08)], "canopy", 0.09, 0.02)
    if fine:
        for k in range(5):
            with p.at(cx, cy, 72 * k + 36, top):
                p.cube(-0.028, -0.142, 0.028, -0.112, 0.012, 0.052, "canopy", "olive")
    if level == 2:
        return
    # smoke dischargers low on both cheeks
    for s in (-1, 1):
        for k in range(3 if fine else 2):
            a = math.radians(24 + 13 * k if fine else 28 + 18 * k)
            base = np.array((s * 0.37 * math.sin(a) * 1.05, TURRET[1] - 0.39 * math.cos(a), ROOF + 0.10))
            d = np.array((s * math.sin(a) * 0.8, -math.cos(a) * 0.8, 0.55))
            p.tube(base, base + d * 0.15, 0.030 if fine else 0.036, "olive", 6 if fine else 5, "dark")
    # rear basket with rolled canvas and ammunition boxes
    y = TURRET[1] + 0.47
    p.tube((-0.24, y, ROOF + 0.13), (0.24, y, ROOF + 0.13), 0.072, "tarp", (7, 5)[level], "tarp")
    if fine:
        for x in (-0.14, 0.14):
            p.tube((x - 0.014, y, ROOF + 0.13), (x + 0.014, y, ROOF + 0.13), 0.079, "dark", 7)
        for z in (0.06, 0.19):
            for a, b in (((-0.29, y - 0.13), (-0.29, y + 0.09)), ((-0.29, y + 0.09), (0.29, y + 0.09)), ((0.29, y + 0.09), (0.29, y - 0.13))):
                p.tube((*a, ROOF + z), (*b, ROOF + z), 0.009, "steel", 3)
        for x in (-0.29, 0.0, 0.29):
            p.tube((x, y + 0.09, ROOF + 0.05), (x, y + 0.09, ROOF + 0.20), 0.009, "steel", 3)


def build(sheet, level):
    p = Part(sheet, level)
    for s in (-1, 1):
        track(p, s)
    hull(p)
    front(p)
    flanks(p)
    doors(p)
    roof(p)
    turret(p)
    return p.done()
