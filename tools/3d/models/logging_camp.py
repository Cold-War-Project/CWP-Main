"""The model logging_camp, built by tools/3d/rural.py, which also paints its texture."""
from rural import *


def log(p, a, b, r=0.012, sides=5):
    """One trunk with its cut ends."""
    pipe(p, (a, b), r, sides if p.level == 0 else 4, "bark", (0.1, 0.9))
    d = np.array(b, float) - np.array(a, float)
    d /= np.linalg.norm(d)
    u = np.cross(d, (0, 0, 1.0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    for q, way in ((a, -1), (b, 1)):
        ring = [np.array(q) + r * (math.cos(t) * u + math.sin(t) * v) for t in [2 * math.pi * (k + 0.5) / 6 for k in range(6)]]
        p.face(ring[::way], [p.sheet.uv("ends", 0.5 / 64 + 0.4 / 64 * math.cos(k * math.pi / 3), 0.167 + 0.14 * math.sin(k * math.pi / 3)) for k in range(6)][::way])


def stack(p, x, y, turn, long, wide, high, loose=3, seed=1):
    """Pile of logs along its own y: sloping sides of bark in three courses, cut ends, loose trunks on top."""
    L, at, h, v, top = p.level, stand(x, y, turn), wide / 2, long / 2, wide * 0.27
    rows = 3 if L < 2 else 1
    line = [(-h, -0.03 if L else -0.02)] + [(-h + (h - top) * k / rows, high * k / rows) for k in range(1, rows + 1)]
    outline = line + [(-u, w) for u, w in line[::-1]]
    for i, ((u, w), (s, t)) in enumerate(zip(outline, outline[1:])):
        p.quad([at(u, v, w), at(u, -v, w), at(s, -v, t), at(s, v, t)], "bark", long * 1.6, seed * 0.17 + i * 0.31, (0.0, 1.0))
    for way in (1, -1):
        ring = [at(u, -v * way, w) for u, w in outline][::-way]
        p.face(ring, [p.sheet.uv("ends", seed * 0.13 + (u + h) / (21 * max(high, 0.07)) * way, 1 - max(w, 0) / max(high, 0.07)) for u, w in outline][::-way])
    rng = np.random.default_rng(seed)
    for k in range(loose if L == 0 else 0):
        u = -top + 2 * top * (k + 0.5) / loose
        a, b = rng.uniform(-0.015, 0.015, 2)
        log(p, at(u, -v + a, high + 0.006), at(u + rng.uniform(-0.006, 0.006), v + b, high + 0.006))


def ground(p):
    field(p, -0.75, -0.5, 0.75, 0.375, "earth", 0.001, seed=1, edge=p.level == 0)
    if p.level < 2:
        field(p, 0.05, -0.87, 0.25, -0.5, "earth", 0.001, True, seed=2, edge="frl" if p.level == 0 else False)


def sawmill(p):
    """Open shed over the saw, with a boarded end, log deck, cyclone and sawdust."""
    L, x0, y0, x1, y1, eave = p.level, -0.42, 0.02, 0.20, 0.22, 0.110
    roof(p, x0, y0, x1, y1, eave, 0.190, "roof", "boards", lip=0.02)
    if L == 2:
        return crate(p, x0, y0, x1, y1, -0.03, eave, "boards")
    p.side((x1, y1), (x0, y1), -0.03, eave, "boards")
    upright(p, (x0, y1 - 0.005), (x1, y1 - 0.005), -0.03, eave, ("wood", 0.4, 0, (0, 1)))
    crate(p, x0, y0, -0.24, y1, -0.03, eave, "boards", skip="b")  # closed part
    crate(p, x1 - 0.006, y0 + 0.09, x1, y1, -0.03, eave, "boards")
    upright(p, (x0 + 0.05, y0 - 0.005), (x0 + 0.14, y0 - 0.005), 0.0, 0.085, cell("doors", 0, 8))
    for x in (-0.09, 0.05, x1 - 0.006) if L == 0 else (-0.02, x1 - 0.006):
        crate(p, x - 0.006, y0, x + 0.006, y0 + 0.012, -0.03, eave, "wood")
    # Saw bench with a log on its carriage.
    crate(p, -0.20, 0.090, 0.17, 0.130, -0.02, 0.030, "steel", "wood")
    crate(p, -0.05, 0.125, -0.01, 0.175, 0.0, 0.075, coat(1), "steel")
    log(p, (-0.18, 0.105, 0.043), (0.02, 0.105, 0.043), 0.013)
    # Log deck on the right.
    for y in (0.07, 0.17) if L == 0 else ():
        crate(p, x1, y - 0.006, x1 + 0.20, y + 0.006, -0.03, 0.026, "wood", "wood")
    for k in range(6 if L == 0 else 3):
        x = x1 + 0.020 + (0.032 if L == 0 else 0.060) * k
        log(p, (x, 0.030, 0.038), (x + 0.004, 0.215, 0.038), 0.012 if L == 0 else 0.020)
    # Cyclone over the sawdust.
    x, y = -0.30, 0.300
    lathe(p, x, y, [(0.008, 0.120 if L == 0 else 0.03), (0.034, 0.175), (0.034, 0.215), (0, 0.232)], 8 if L == 0 else 5, "silo", 0.3)
    pipe(p, ((x, 0.15, 0.130), (x, 0.15, 0.200), (x, y, 0.200)), 0.011, 5 if L == 0 else 3, "silo", (0.1, 0.5))
    if L == 0:
        for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod(p, (x + s * 0.03, y + t * 0.03, -0.03), (x + s * 0.026, y + t * 0.026, 0.185), 0.007, "steel")
    heap(p, x, y, 0.070, 0.060, 0.055, "chips", 8)


def bark_heap(p):
    """Conveyor that throws bark on a heap."""
    L = p.level
    heap(p, -0.655, 0.10, 0.125, 0.140, 0.120, "chips", 10, seed=4)
    if L == 2:
        return
    a, b = np.array((-0.40, 0.11, 0.045)), np.array((-0.640, 0.11, 0.165))
    side, up = np.array((0, 0.016, 0)), np.array((0, 0, 0.016))
    for s in (side, -side):
        o = [a - s, b - s, b - s + up, a - s + up] if s[1] < 0 else [b - s, a - s, a - s + up, b - s + up]
        p.quad(o, "steel", 0.3)
    p.quad([b - side + up, a - side + up, a + side + up, b + side + up], "chips", 0.4)
    p.quad([a - side, b - side, b + side, a + side], "steel", 0.3)
    p.quad([b + side, b - side, b - side + up, b + side + up], "steel", 0.05)
    if L == 0:
        for f in (0.35, 0.8):
            q = a + (b - a) * f
            for s in (side, -side):
                rod(p, (q[0], q[1] + s[1] * 1.5, -0.03), q + s, 0.007, "steel")


def timber(p):
    """Piles of sawn boards on bearers, air between them."""
    L = p.level
    for i, (x, y, high) in enumerate(((-0.62, -0.18, 0.070), (-0.62, -0.30, 0.085), (-0.62, -0.42, 0.055), (-0.44, -0.18, 0.090), (-0.44, -0.30, 0.060), (-0.44, -0.42, 0.080))):
        if L == 2 and i % 3:
            continue
        crate(p, x - 0.072, y - 0.042, x + 0.072, y + 0.042, 0.008 if L == 0 else -0.02, high, cell("goods", 8 + i % 3, 16), cell("goods", 8 + (i + 1) % 3, 16, rows=(0, 0.6)))
        if L == 0:
            for u in (-0.05, 0.05):
                crate(p, x + u - 0.006, y - 0.044, x + u + 0.006, y + 0.044, -0.03, 0.008, "wood")


def log_lorry(p, x, y, turn):
    """Lorry with a trailer loaded with trunks, nose to -y before the turn."""
    L, at = p.level, stand(x, y, turn)
    if L == 2:
        return
    lorry_cab = cell("vehicles", 1, 16)
    crate(p, -0.021, -0.150, 0.021, -0.112, 0.012 if L == 0 else -0.01, 0.062, lorry_cab, coat(12), at=at, l=cell("vehicles", 1, 16, True), f=cell("vehicles", 3, 16), b=dark(p))
    crate(p, -0.014, -0.112, 0.014, 0.130, 0.014 if L == 0 else -0.01, 0.024, "steel", "steel", at=at)
    q = at(0, 0.020, 0)
    base = len(p.verts)
    stack(p, q[0], q[1], turn, 0.215, 0.054, 0.046, 0)
    p.verts[base:] = [(a, b, max(c, -0.004) + 0.026) for a, b, c in p.verts[base:]]
    if L:
        return
    for v in (-0.070, 0.105):  # stakes
        for u in (-0.026, 0.026):
            rod(p, at(u, v, 0.02), at(u * 1.05, v, 0.076), 0.006, "steel")
    for s in (-1, 1):
        for v in (-0.130, -0.075, 0.085, 0.112):
            wheel(p, at, s * 0.023, v, 0.011, 0.008)


def loader(p, x, y, turn):
    """Crane on tracks holding a trunk in its grab."""
    L, at = p.level, stand(x, y, turn)
    if L == 2:
        return crate(p, -0.03, -0.04, 0.03, 0.04, -0.02, 0.075, coat(3), coat(3), at=at)
    for s in (-1, 1):
        u, v = sorted((s * 0.018, s * 0.034))
        crate(p, u, -0.042, v, 0.042, -0.01, 0.022, dark(p), "steel", at=at)
    turned = stand(x, y, turn - 25)
    crate(p, -0.028, -0.026, 0.028, 0.046, 0.024, 0.056, coat(3), coat(3), at=turned)
    crate(p, -0.027, -0.034, -0.003, 0.004, 0.030, 0.080, cell("vehicles", 5, 16), coat(3), at=turned)
    knee, tip = turned(0.012, -0.115, 0.170), turned(0.012, -0.200, 0.120)
    pipe(p, (turned(0.012, -0.015, 0.050), knee, tip), 0.0075, 4, "steel", (0.2, 0.6))
    hang = np.array(tip) - (0, 0, 0.055)
    rod(p, tip, hang, 0.006, "steel")
    along_ = np.array(turned(1, 0, 0)) - np.array(turned(0, 0, 0))
    log(p, hang - along_ * 0.085, hang + along_ * 0.085, 0.012)
    if L == 0:
        rod(p, turned(0.012, -0.045, 0.050), turned(0.012, -0.080, 0.125), 0.008, "steel")
        for d in (-0.012, 0.012):
            pipe(p, (hang + (0, 0, 0.018), hang + np.array(turned(0, d * 1.6, 0)) - np.array(turned(0, 0, 0)) + (0, 0, 0.004), hang + np.array(turned(0, d * 0.7, 0)) - np.array(turned(0, 0, 0)) - (0, 0, 0.014)), 0.003, 3, "steel")


def stump(p, x, y, r):
    if p.level < 2:
        lathe(p, x, y, [(r * 1.35, -0.03), (r, 0.018)], 6 if p.level == 0 else 4, "bark", 0.05, x)
        n = 6 if p.level == 0 else 4
        p.face([(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), 0.0185) for k in range(n)],
               [p.sheet.uv("ends", 0.5 / 64 + 0.4 / 64 * math.cos(2 * math.pi * k / n), 0.167 + 0.14 * math.sin(2 * math.pi * k / n)) for k in range(n)])


def forest(p):
    """What is left of the wood round the clearing, and the stumps."""
    L = p.level
    firs = ((-0.82, 0.62), (-0.66, 0.74), (-0.50, 0.60), (-0.30, 0.80), (-0.10, 0.64), (0.12, 0.82), (0.36, 0.72), (0.62, 0.82), (0.80, 0.62), (0.84, 0.30),
            (-0.86, 0.36), (-0.88, -0.62), (-0.74, -0.80), (0.86, -0.74), (0.56, 0.56), (-0.52, -0.84))
    for i, (x, y) in enumerate(firs[:: 1 if L < 2 else 2]):
        fir(p, 0.93 * x, 0.93 * y, 0.062 + 0.012 * (i * 5 % 4))
    for i, (x, y) in enumerate(((-0.18, 0.46), (0.05, 0.50), (0.28, 0.50), (0.44, 0.44), (0.72, 0.46), (-0.44, 0.44), (-0.70, 0.46), (-0.84, -0.30), (-0.30, -0.64),
                                (-0.55, -0.64), (0.60, -0.60), (0.66, -0.82), (0.84, -0.45), (0.84, -0.05), (0.40, -0.84), (-0.12, -0.80))[:: 1 + L]):
        stump(p, x, y, 0.013 + 0.003 * (i % 3))


def camp(p):
    """Office hut, fuel tank, a tractor hauling a trunk."""
    L = p.level
    with grown(p, (0.61, 0.215), (0.625, 0.235), 1.2):
        house(p, 0.52, 0.16, 0.70, 0.27, "boards", "roof", 1, rise=0.4, high=0.068, chimney=False)
    if L == 2:
        return
    log(p, (0.36, -0.60, 0.010), (0.46, -0.735, 0.012), 0.013)
    tractor(p, 0.33, -0.555, 217, 0)
    if L == 0:
        pipe(p, ((0.56, 0.10, 0.040), (0.66, 0.10, 0.040)), 0.020, 7, "silo", (0.1, 0.6))
        for x, way in ((0.56, -1), (0.66, 1)):
            p.face([(x, 0.10 + 0.020 * math.cos(2 * math.pi * k / 7), 0.040 + 0.020 * math.sin(2 * math.pi * k / 7)) for k in range(7)][::way], [p.sheet.uv("steel", 0.02 * k, 0.5) for k in range(7)])
            crate(p, x - 0.012 * way - 0.004, 0.085, x - 0.012 * way + 0.004, 0.115, -0.03, 0.030, "steel")
        pile(p, 0.44, 0.19, 0.49, 0.24, 0.036, 6)
        car(p, 0.62, 0.03, 90, 11)


def build(sheet, level):
    """Logging camp with a sawmill in a clearing."""
    p = Part(sheet, level)
    for piece in (ground, sawmill, bark_heap, timber, camp, forest):
        piece(p)
    stack(p, 0.45, -0.20, 90, 0.26, 0.170, 0.095, 4, 1)
    stack(p, 0.45, -0.40, 90, 0.26, 0.150, 0.080, 3, 2)
    stack(p, -0.20, -0.36, 90, 0.24, 0.160, 0.090, 3, 3)
    if level < 2:
        stack(p, 0.66, -0.30, 0, 0.24, 0.090, 0.050, 2, 4)
    log_lorry(p, 0.06, -0.24, 180)
    loader(p, 0.20, -0.30, 60)
    return p.done()
