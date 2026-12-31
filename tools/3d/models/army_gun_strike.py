"""The model army_gun_strike, a long-range strike battery of 2000 to 2046, built by tools/3d/army.py.

Armoured 6x6 lorry, nose to -y, six large rocket tubes in a cradle on a turntable over the rear axles, raised 35 degrees
over the cab. Green pods on a sand vehicle: fresh rounds arrive in their own paint, and the six tubes stay readable."""
from army import *

RAISE, TURN = 35.0, -6.0  # degrees; turned a little to the left, clear of the mast on the right
PIVOT = (0.0, 1.16, 0.88)  # trunnions of the cradle
MOUTH, TAIL = -1.50, 0.24  # the ends of the pod along y of the cradle, before it is raised
BORE, PITCH = 0.135, 0.30
WAIST, ROOF = 0.92, 1.30  # heights of the cab
AXLES = (-1.08, 0.60, 1.20)
R = 0.28
SIZE = 0.95  # drawn a little too long for the space at the front


def raised(y, z):
    a = math.radians(RAISE)
    return y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)


def spot(y, z):
    """A point on the middle plane of the raised cradle, in the space of the model."""
    y, z = raised(y, z)
    t = math.radians(TURN)
    return tuple(SIZE * c for c in (PIVOT[0] - y * math.sin(t), PIVOT[1] + y * math.cos(t), PIVOT[2] + z))


SPOTS = {"loc_cannon": spot(MOUTH - 0.12, 0.40)}


@contextmanager
def cradle(p):
    """What follows is drawn level, tubes to -y, trunnions at the origin, and comes out raised. No p.at inside."""
    with p.at(PIVOT[0], PIVOT[1], TURN, PIVOT[2]):
        keep = p.face
        p.face = lambda points, uvs: keep([(x, *raised(y, z)) for x, y, z in points], uvs)
        try:
            yield
        finally:
            del p.face  # the method of the class shows again


def lathe(p, x, z, line, n):
    """Turned shape about an axis along y. line: (y, radius, strip of the piece that ends here), walked from the back to
    the front; where it walks back again the faces look inwards, so one line draws a tube with its bore."""
    turn = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    for (y0, r0, _), (y1, r1, strip) in zip(line, line[1:]):
        long = max(math.hypot(y1 - y0, r1 - r0) * 0.17, 0.01)
        for k in range(n):
            a, b = turn[k], turn[(k + 1) % n]
            corners = [(y0, r0, a, 0), (y0, r0, b, 0), (y1, r1, b, long), (y1, r1, a, long)]
            if r0 < 1e-6:
                corners.pop(0)
            elif r1 < 1e-6:
                corners.pop(2)
            p.face([(x + r * math.cos(c), y, z + r * math.sin(c)) for y, r, c, _ in corners],
                   [p.sheet.uv(strip, u + 0.1, 0.5 - 0.42 * math.sin(c)) for _, _, c, u in corners])


def prism(p, line, w0, w1, strip="sand", skip=()):
    """Plates of an outline (y, z), anticlockwise seen from +x; half as wide as w0 at its foot, w1 at its top."""
    z0, z1 = min(z for _, z in line), max(z for _, z in line)
    y0, y1 = min(y for y, _ in line), max(y for y, _ in line)
    w = lambda z: w0 + (w1 - w0) * (z - z0) / (z1 - z0)
    p.poly([(w(z), y, z) for y, z in line], strip, 1, (y0, y1), z0, z1, p.fit(strip, y1 - y0, z1 - z0))
    p.poly([(-w(z), y, z) for y, z in line[::-1]], strip, 1, (y0, y1), z0, z1, p.fit(strip, y1 - y0, z1 - z0))
    for i, (a, b) in enumerate(zip(line, line[1:] + line[:1])):
        if i in skip:
            continue
        long, wa, wb = math.dist(a, b), w(a[1]), w(b[1])
        q = [(wa, *a), (-wa, *a), (-wb, *b), (wb, *b)]
        if long < wa or wa < 0.1:
            p.quad(q, strip, p.fit(strip, 2 * wa, max(long, 0.1)))
        else:
            halves(p, q, strip)


def halves(p, q, strip):
    """A broad plate in two lengths of the strip, so that its texture is not drawn out into grain. Its sides 1-2 and
    3-0 are the long ones, the seam runs between them."""
    a, b, c, d = (np.array(k, float) for k in q)
    m, n = (a + b) / 2, (c + d) / 2
    for one in ((b, c, n, m), (d, a, m, n)):
        p.quad([tuple(k) for k in one], strip, p.fit(strip, math.dist(one[0], one[1]), math.dist(one[1], one[2])))


def flank(s, y0, y1, z0, z1, x0, x1=None):
    """Upright quad on the side s (-1 left, 1 right) at x0, leaning to x1 at its top."""
    x1 = x0 if x1 is None else x1
    if s < 0:
        y0, y1 = y1, y0
    return [(s * x0, y0, z0), (s * x0, y1, z0), (s * x1, y1, z1), (s * x1, y0, z1)]


def slab(p, q, lift, face, rim="sand"):
    """A plate standing `lift` proud of the quad it lies on; only its face where the rim is too small to see."""
    q = [np.array(c, float) for c in q]
    n = np.cross(q[1] - q[0], q[3] - q[0])
    top = [c + n * lift / np.linalg.norm(n) for c in q]
    if face == "pane":
        p.quad(top, "canopy", 0.09, 0.02, (0.4, 1.0))  # between two frames of the strip
    elif face in CELLS:
        p.pic(top, face)
    else:
        p.quad(top, face, p.fit(face, math.dist(q[0], q[1]), max(math.dist(q[0], q[3]), 0.05)))
    if p.level == 0 or p.level == 1 and lift > 0.015:
        for i in range(4):
            j = (i + 1) % 4
            p.quad([q[i], q[j], top[j], top[i]], rim, 0.08)


def tyre(p, s, y):
    """Broad cross-country tyre with a sunk rim and a hub that stands out."""
    n = (12, 8, 6)[p.level]
    a = 0.10
    line = [(a, 0, ""), (a, R, "rubber"), (-a * 0.7, R, "rubber"), (-a, R * 0.92, "rubber"), (-a, R * 0.60, "rubber"),
            (-a + 0.035, R * 0.54, "dark"), (-a - 0.02, R * 0.26, "sand"), (-a - 0.02, 0, "steel")]
    if p.level == 1:
        line = [(a, 0, ""), (a, R, "rubber"), (-a, R, "rubber"), (-a, R * 0.58, "rubber"), (-a - 0.005, 0, "sand")]
    elif p.level == 2:
        line = [(a, R, ""), (-a, R, "rubber"), (-a, 0, "rubber")]
    with p.at(s * 0.52, y, 90 * s, R):
        lathe(p, 0, 0, line, n)


def cab(p):
    fine, shown = p.level == 0, p.level < 2
    w, t = 0.60, 0.53
    low = [(-1.50, 0.56), (-0.74, 0.56), (-0.74, WAIST), (-1.58, WAIST), (-1.62, 0.70)]
    high = [(-1.58, WAIST), (-0.74, WAIST), (-0.74, ROOF), (-1.34, ROOF)]
    prism(p, low, w, w, skip=(2,))
    prism(p, high, w, t, skip=(0,))
    # windscreen: two thick panes
    at = lambda x, f: (x * (w + (t - w) * f) / w, -1.58 + 0.24 * f, WAIST + (ROOF - WAIST) * f)
    for a, b in ((-0.52, -0.03), (0.03, 0.52)):
        slab(p, [at(a, 0.16), at(b, 0.16), at(b, 0.82), at(a, 0.82)], 0.018, "pane")
    for s in (-1, 1):
        lean = lambda z: w + (t - w) * (z - WAIST) / (ROOF - WAIST)
        slab(p, flank(s, -1.36, -0.98, 1.00, 1.22, lean(1.00), lean(1.22)), 0.016, "pane")
        if not shown:
            continue
        slab(p, flank(s, -1.42, -0.92, 0.60, WAIST - 0.01, w), 0.022, "sand")  # door armour
        a, b = sorted((s * 0.38, s * 0.63))
        p.box(a, -1.40, b, -0.76, 0.555, 0.58, "dark", top="sand", below=True)  # mudguard
        slab(p, [(a, -1.63, 0.36), (b, -1.63, 0.36), (b, -1.63, 0.53), (a, -1.63, 0.53)], 0.012, "sand")
        x = s * 0.50
        slab(p, [(x - 0.055, -1.642, 0.39), (x + 0.055, -1.642, 0.39), (x + 0.055, -1.642, 0.50), (x - 0.055, -1.642, 0.50)], 0.008, "headlamp", "dark")
        a, b = sorted((s * 0.70, s * 0.79) if fine else (s * 0.57, s * 0.68))  # without its arm it sits on the door post
        p.box(a, -1.58, b, -1.54, 1.00, 1.20, "sand", back="dark", top="dark", below=True)
        if fine:
            slab(p, flank(s, -0.90, -0.79, 1.03, 1.19, lean(1.03), lean(1.19)), 0.012, "pane")
            p.tube((s * 0.55, -1.52, 1.12), (s * 0.74, -1.56, 1.14), 0.010, "dark", 3)  # arm of the mirror
            a, b = sorted((s * 0.622, s * 0.645))
            p.box(a, -1.02, b, -0.96, 0.80, 0.82, "dark", top="dark", below=True)  # handle
            a, b = sorted((s * 0.46, s * 0.64))
            p.box(a, -0.76, b, -0.70, 0.30, 0.33, "steel", top="steel", below=True)  # step
            p.tube((s * 0.55, -0.73, 0.33), (s * 0.55, -0.73, 0.56), 0.012, "steel", 3)
            p.tube((s * 0.22, -1.63, 0.40), (s * 0.22, -1.70, 0.40), 0.022, "dark", 5, "dark")  # tow eye
    # bumper and radiator
    p.box(-0.64, -1.63, 0.64, -1.42, 0.34, 0.56, "sand", top="sand", back="dark", below=shown)
    front = lambda x0, x1, z0, z1, y=-1.622: [(x0, y + (z0 - 0.70) * 0.18, z0), (x1, y + (z0 - 0.70) * 0.18, z0), (x1, y + (z1 - 0.70) * 0.18, z1), (x0, y + (z1 - 0.70) * 0.18, z1)]
    p.quad(front(-0.40, 0.40, 0.70, 0.89), "dark", 0.2)
    if shown:
        for k in range(5 if fine else 3):
            z = 0.715 + k * (0.036 if fine else 0.062)
            slab(p, front(-0.40, 0.40, z, z + (0.018 if fine else 0.03)), 0.012, "sand")
        # on the roof: hatch, smoke dischargers, satellite dome, rolled net
        p.drum(-0.22, -1.05, ROOF, ROOF + 0.05, 0.17, "sand", cap="sand")
        p.tube((-0.44, -0.80, ROOF + 0.055), (0.44, -0.80, ROOF + 0.055), 0.075, "net", 8 if fine else 5, "net")
        for s in (-1, 1):
            for k in range(4 if fine else 0):
                x = s * (0.46 - k * 0.055)
                p.tube((x, -1.30, ROOF + 0.02), (x + s * 0.02, -1.41, ROOF + 0.09), 0.024, "dark", 4, "dark")
            if not fine:
                p.tube((s * 0.28, -1.35, ROOF + 0.05), (s * 0.49, -1.35, ROOF + 0.05), 0.045, "dark", 4, "dark")
    if fine:
        p.drum(0.30, -1.16, ROOF, ROOF + 0.07, 0.075, "grey", 0.06, "grey")
        p.box(-0.29, -0.93, -0.15, -0.90, ROOF + 0.05, ROOF + 0.07, "dark", top="dark")
        p.box(-0.32, -1.21, -0.12, -1.17, ROOF + 0.05, ROOF + 0.10, "sand", back="canopy", top="sand")  # periscopes
        for x in (-0.28, 0.28):
            p.tube((x - 0.01, -0.80, ROOF + 0.055), (x + 0.02, -0.80, ROOF + 0.055), 0.080, "dark", 8, "dark")
            p.tube((x - 0.18, -1.565, 0.99), (x + 0.02, -1.50, 1.14), 0.007, "dark", 3)  # wiper
        p.tube((0.45, -0.95, ROOF), (0.47, -0.90, ROOF + 0.55), 0.007, "dark", 3)  # whip aerial


def chassis(p):
    fine, shown = p.level == 0, p.level < 2
    p.box(-0.25, -1.42, 0.25, 1.56, 0.32, 0.54, "dark", below=fine)
    for y in AXLES:
        for s in (-1, 1):
            tyre(p, s, y)
        if fine:
            p.tube((-0.42, y, R), (0.42, y, R), 0.045, "dark", 6)
    p.box(-0.62, -0.72, 0.62, 1.60, 0.56, 0.62, "sand", below=True)  # deck, also the mudguard of the rear wheels
    halves(p, [(-0.62, -0.72, 0.62), (0.62, -0.72, 0.62), (0.62, 1.60, 0.62), (-0.62, 1.60, 0.62)], "sand")
    p.box(-0.62, -0.66, -0.36, 0.26, 0.28, 0.56, "sand", below=shown)  # bins on the left
    if not shown:
        p.box(0.38, -0.62, 0.62, 0.22, 0.30, 0.56, "olive")
        return
    for y in (-0.63, -0.33, -0.03):
        slab(p, flank(-1, y, y + 0.26, 0.31, 0.53, 0.62), 0.014, "sand")
        if fine:
            slab(p, flank(-1, y + 0.10, y + 0.16, 0.47, 0.50, 0.634), 0.012, "steel", "dark")
    p.tube((0.49, -0.60, 0.42), (0.49, 0.20, 0.42), 0.13, "sand", 8 if fine else 6, "sand")  # fuel
    for y in (-0.46, 0.04) if fine else ():
        p.tube((0.49, y, 0.42), (0.49, y + 0.04, 0.42), 0.137, "steel", 8, "steel")
    for s in (-1, 1):
        # jacks down, taking the weight off the springs
        for y in (0.305, 1.66):
            x = s * 0.53 if y > 1 else s * 0.56
            p.tube((x, y, 0.20 if fine else 0.03), (x, y, 0.60), 0.045, "sand", 6 if fine else 4, "sand" if y > 1 else None)
            if fine:
                p.tube((x, y, 0.03), (x, y, 0.24), 0.028, "steel", 5)
            p.box(x - 0.085, y - 0.085, x + 0.085, y + 0.085, 0, 0.035, "steel", top="steel")
        if fine:
            slab(p, [(s * 0.34 + 0.06, 1.60, 0.565), (s * 0.34 - 0.06, 1.60, 0.565), (s * 0.34 - 0.06, 1.60, 0.61), (s * 0.34 + 0.06, 1.60, 0.61)], 0.012, "flame", "dark")
            p.quad(flank(s, 1.52, 1.53, 0.30, 0.56, 0.60), "rubber", 0.1)
            a, b = sorted((s * 0.42, s * 0.62))
            p.sheet2([(b, 1.53, 0.28), (a, 1.53, 0.28), (a, 1.53, 0.56), (b, 1.53, 0.56)], "rubber", 0.1)  # mud flap
    p.box(-0.40, 1.56, 0.40, 1.64, 0.36, 0.54, "sand", top="sand", below=True)
    if fine:
        p.tube((0, 1.62, 0.42), (0, 1.72, 0.42), 0.035, "dark", 6, "dark")
        for y in (0.42, 1.40):  # tread plates on the deck
            for s in (-1, 1):
                slab(p, [(s * 0.53 - 0.07, y - 0.10, 0.62), (s * 0.53 + 0.07, y - 0.10, 0.62), (s * 0.53 + 0.07, y + 0.10, 0.62), (s * 0.53 - 0.07, y + 0.10, 0.62)], 0.008, "steel")


def middle(p):
    """Between cab and launcher: power pack, crane, mast, the crew's things."""
    fine, shown = p.level == 0, p.level < 2
    p.box(0.02, -0.68, 0.58, -0.36, 0.62, 1.06, "sand", top="sand")
    n, end = 6 if fine else 4, "sand" if shown else None
    # loading crane, folded over the pack
    foot, knee, tip = (-0.44, -0.50, 1.30), (0.26, -0.50, 1.66), (0.44, -0.50, 1.20)
    p.box(-0.56, -0.64, -0.32, -0.36, 0.62, 0.80, "sand", top="sand")
    p.tube((-0.44, -0.50, 0.80), foot, 0.075, "sand", n, end)
    p.tube((-0.50, -0.50, 1.26), knee, 0.060, "sand", 4, end)
    p.tube(knee, tip, 0.045, "sand", 4, end)
    # telescopic mast
    p.tube((0.53, -0.22, 0.62), (0.53, -0.22, 1.35), 0.040, "sand", n, end)
    p.tube((0.53, -0.22, 1.35), (0.53, -0.22, 2.02), 0.027, "steel", n if shown else 3, "steel")
    if not shown:
        return
    p.tube((0.53, -0.22, 2.02), (0.53, -0.22, 2.52), 0.016, "steel", 4, "steel")
    p.drum(0.53, -0.22, 2.40, 2.52, 0.055, "grey", cap="grey", sides=8 if fine else 5)
    for a, b in (((0.33, -0.22, 2.24), (0.73, -0.22, 2.24)), ((0.53, -0.42, 2.24), (0.53, -0.02, 2.24))):
        p.tube(a, b, 0.012, "dark", 3)
    p.tube((0.50, -0.70, 0.80), (0.50, -0.70, 1.44), 0.036, "steel", n, "dark")  # exhaust
    slab(p, flank(1, -0.65, -0.39, 0.68, 1.00, 0.58), 0.010, "dark")
    for k in range(6 if fine else 3):
        z = 0.70 + k * (0.05 if fine else 0.10)
        slab(p, flank(1, -0.65, -0.39, z, z + (0.025 if fine else 0.05), 0.59), 0.012, "sand")
    for k in range(3):
        p.jerry(-0.52, -0.22 + 0.13 * k, 0, 0.62) if fine or k < 2 else None
    if fine:
        p.tube((-0.40, -0.42, 0.98), (-0.02, -0.42, 1.48), 0.028, "steel", 5)  # ram of the crane
        p.tube((0.44, -0.50, 1.20), (0.44, -0.50, 1.10), 0.022, "dark", 4, "dark")  # hook block
        p.tube((-0.36, 0.16, 0.70), (0.30, 0.16, 0.70), 0.075, "tarp", 6, "tarp")
        p.box(0.05, -0.16, 0.40, 0.05, 0.62, 0.80, "olive", top="olive")
        p.pic([(0.40, -0.16, 0.62), (0.40, 0.05, 0.62), (0.40, 0.05, 0.80), (0.40, -0.16, 0.80)], "case")
        for z in (1.0, 1.35):
            p.drum(0.53, -0.22, z - 0.03, z + 0.03, 0.055, "dark", cap="dark", sides=6)
        for k in range(2):  # cables from the pack to the launcher
            line = [(0.10 + 0.05 * k, -0.36, 0.90), (0.12 + 0.05 * k, -0.20, 0.86), (0.18 + 0.04 * k, 0.12, 0.84), (0.22 + 0.04 * k, 0.55, 0.70)]
            for a, b in zip(line, line[1:]):
                p.tube(a, b, 0.012, "dark", 3)


def launcher(p):
    fine, shown = p.level == 0, p.level < 2
    with p.at(PIVOT[0], PIVOT[1], TURN):
        p.drum(0, -0.20, 0.62, 0.70, 0.46, "sand", cap="sand", sides=(14, 10, 5)[p.level])
        for s in (-1, 1):  # cheeks that carry the trunnions
            line = [(-0.42, 0.70), (0.20, 0.70), (0.10, 0.96), (-0.10, 0.96)]
            with p.at(s * 0.30, 0):
                prism(p, line, 0.045, 0.045, skip=(0,))
            if shown:
                y, z = raised(-0.92, 0.0)
                p.tube((s * 0.17, -0.52, 0.72), (s * 0.17, (y - 0.52) / 2, (z + PIVOT[2] + 0.72) / 2), 0.055, "sand", 7 if fine else 4, "sand")
                p.tube((s * 0.17, (y - 0.52) / 2, (z + PIVOT[2] + 0.72) / 2), (s * 0.17, y, z + PIVOT[2] + 0.02), 0.032, "steel", 6 if fine else 3)
        if not shown:
            y, z = raised(-0.92, 0.0)
            p.tube((0, -0.52, 0.70), (0, y, z + PIVOT[2] + 0.02), 0.09, "steel", 3)
    with cradle(p):
        wide, foot, top = 0.49, 0.08, 0.72
        p.box(-0.40, MOUTH + 0.24, 0.40, TAIL - 0.04, -0.02, foot, "sand", top="sand", below=True)  # bed of the cradle
        if not shown:
            p.box(-wide + 0.03, MOUTH, wide - 0.03, TAIL, foot, top - 0.03, "olive", top="olive", below=True)
            for y in (MOUTH + 0.10, TAIL - 0.18):
                p.box(-wide, y, wide, y + 0.10, foot - 0.02, top, "sand", top="sand", below=True)
            for i in range(6):
                lathe(p, (i % 3 - 1) * PITCH, foot + 0.17 + 0.29 * (i // 3), [(MOUTH - 0.012, BORE - 0.01, ""), (MOUTH - 0.012, 0, "dark")], 6)
            return
        n, lip = (12, 7)[p.level], MOUTH - 0.08
        for i in range(6):
            x, z = (i % 3 - 1) * PITCH, foot + 0.17 + 0.29 * (i // 3)
            # the bore is only as deep as the tube stands out of the front frame, which is a whole plate
            line = [(TAIL, 0, ""), (TAIL, BORE, "dark"), (lip, BORE, "olive"), (lip, BORE - 0.024, "steel"), (MOUTH + 0.015, 0, "dark")]
            if fine:
                line = [(TAIL - 0.02, 0, ""), (TAIL + 0.02, BORE * 0.6, "dark"), (TAIL - 0.05, BORE, "steel")] + line[2:]
            lathe(p, x, z, line, n)
            lathe(p, x, z, [(MOUTH + 0.01, 0.075, ""), (lip + 0.005, 0, "missile")], 7 if fine else 3)  # nose of the rocket
        frames = (MOUTH + 0.02, MOUTH + 0.52, MOUTH + 1.06, TAIL - 0.12) if fine else (MOUTH + 0.02, MOUTH + 0.76, TAIL - 0.12)
        for k, y in enumerate(frames):
            p.box(-wide, y, wide, y + 0.055, foot - 0.02, top, "sand", top="sand", below=True)
        for s in (-1, 1):  # longerons at the corners, a rail between the rows
            for z in (foot + 0.01, top - 0.03) + ((0.40,) if fine else ()):
                p.tube((s * (wide - 0.02), MOUTH + 0.03, z), (s * (wide - 0.02), TAIL - 0.08, z), 0.026, "sand", 4)
        # armour of the cradle: a plate low on each side, elevation gear behind it
        for s in (-1, 1):
            a, b = sorted((s * 0.485, s * 0.53))
            p.box(a, -0.62, b, 0.16, -0.06, 0.30, "sand", top="sand", below=True)
            p.tube((s * 0.30, 0, 0), (s * 0.57, 0, 0.0), 0.085, "steel", 8 if fine else 4, "steel")
        if fine:
            for s in (-1, 1):
                for y in (-0.52, -0.22):
                    slab(p, flank(s, y, y + 0.22, 0.02, 0.22, 0.53), 0.012, "sand")
                for y in (MOUTH + 0.045, TAIL - 0.09):  # lifting eyes
                    p.box(s * 0.36 - 0.03, y - 0.012, s * 0.36 + 0.03, y + 0.012, top, top + 0.05, "steel", top="steel")
                p.tube((s * 0.545, -0.90, 0.12), (s * 0.545, 0.0, 0.34), 0.010, "dark", 3)
            p.box(-0.12, -0.86, 0.12, -0.60, top - 0.03, top + 0.05, "sand", top="sand")  # sight and its lens
            p.quad([(-0.08, -0.863, top - 0.01), (0.08, -0.863, top - 0.01), (0.08, -0.863, top + 0.04), (-0.08, -0.863, top + 0.04)], "canopy", 0.05, 0.02)


def build(sheet, level):
    p = Part(sheet, level)
    with p.at(0, 0, scale=SIZE):
        chassis(p)
        cab(p)
        middle(p)
        launcher(p)
    return p.done()
