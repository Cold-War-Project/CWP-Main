"""The five pairs of glasses as shapes, in millimetres of the real thing, and where they sit on the plain head.

A front is drawn flat, as an optician's drawing: x to the wearer's left, y up, both from the middle of the bridge at half the
height of the lenses; then it gets its curve (every lens is a piece of a ball, turned a little outwards), its tilt (the
lower rim nearer to the cheeks) and its place before the eyes. The temples are drawn on the head itself, from the hinge over the
ear. Everything is made for the wearer's left side and mirrored.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from solid import Part, at, curve, disc, ellipse, facing, fan, grid, length, outward, pair, spaced, tube, unit

# ---------------------------------------------------------------- outlines
def lens(A, B, un, ut, lt, ln, top=1.0, out=1.0, low=1.5, nose=1.5, full=0.6):
    """Outline of a lens A wide and B high, clockwise, about its own middle. un, ut, lt, ln: its upper corner at the nose, upper
    and lower corner at the temple, lower corner at the nose as x, y and how far the rounding reaches; top, out, low, nose: how
    much the four sides swell."""
    C, reach, swell = [np.array(c[:2], float) for c in (un, ut, lt, ln)], [c[2] for c in (un, ut, lt, ln)], [top, out, low, nose]
    far = [np.hypot(*(C[(i + 1) % 4] - C[i])) for i in range(4)]
    reach = [min(reach[i], 0.47 * far[i], 0.47 * far[i - 1]) for i in range(4)]
    sides, line = [], []
    for i in range(4):
        d, t = C[(i + 1) % 4] - C[i], np.linspace(0, 1, 400)[:, None]
        sides.append(C[i] + d * t + np.array([-d[1], d[0]]) / far[i] * swell[i] * 4 * t * (1 - t))
    for i in range(4):
        e, f, r = sides[i], sides[(i + 1) % 4], reach[(i + 1) % 4]
        end = length(e)[-1] - r
        line.append(at(e, np.linspace(reach[i], end, 160)))
        a, a1, b, b1 = at(e, [end])[0], at(e, [end - 0.5])[0], at(f, [r])[0], at(f, [r + 0.5])[0]
        p, q, t = a + unit(a - a1) * full * r, b + unit(b - b1) * full * r, np.linspace(0, 1, 120)[1:-1, None]
        line.append((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * p + 3 * t * t * (1 - t) * q + t ** 3 * b)
    p = np.concatenate(line)
    p = at(p, np.linspace(0, length(p, True)[-1], 720, endpoint=False), True)
    p = gaussian_filter1d(p, 7, axis=0, mode="wrap")
    lo, hi = p.min(0), p.max(0)
    p = (p - (lo + hi) / 2) / (hi - lo) * [A, B]
    return p if (p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)).sum() < 0 else p[::-1]


def across(p, closed=True):
    """Unit vectors to the left of a line, that is out of a clockwise outline."""
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    d = unit(d)
    return np.stack([-d[:, 1], d[:, 0]], 1)


def angle(p):
    """Direction from the lens's middle in degrees: 0 temple, 90 brow, 180 nose, -90 cheek."""
    return np.degrees(np.arctan2(p[:, 1], p[:, 0]))


def stretch(L, a, b, step=None):
    """The part of an outline from direction a clockwise to direction b."""
    t = angle(L)
    i, j = np.argmin(np.abs(t - a)), np.argmin(np.abs(t - b))
    p = L[np.arange(i, j if j > i else j + len(L)) % len(L)]
    return p if step is None else at(p, np.linspace(0, length(p)[-1], max(3, int(length(p)[-1] / step))))


class Frame:
    """Measures of a pair and the way from its drawing to the head."""

    def __init__(self, name, A, B, bridge, shape, tilt=8.0, wrap=5.0, base=130.0, pupil=4.0, gap=13.0, **more):
        self.name, self.A, self.B, self.bridge, self.more = name, A, B, bridge, more
        self.lens, self.xc = lens(A, B, **shape), (A + bridge) / 2
        self.tilt, self.wrap, self.base, self.pupil, self.gap = np.radians(tilt), np.tan(np.radians(wrap)), base, pupil, gap
        self.__dict__.update(more)

    def outline(self, wider=0.0):
        """The lens's outline in the front's own measure, `wider` mm further out."""
        return self.lens + across(self.lens) * wider + [self.xc, 0]

    def depth(self, xy):
        """How far back the front's middle surface lies. Between the lenses it runs level from one side to the other."""
        x, y = np.abs(xy[..., 0]), xy[..., 1]
        ball = lambda x: ((x - self.xc) ** 2 + y ** 2) / (2 * self.base) + (x - self.xc) * self.wrap
        n = self.bridge / 2 + 1.0
        slope = (n - self.xc) / self.base + self.wrap
        return np.where(x > n, ball(x), ball(n) - slope * n / 2 * (1 - (x / n) ** 2))

    def lay(self, xy, back=0.0):
        """Points of the drawing on that surface, moved `back` mm along its normal (minus is forward)."""
        xy = np.asarray(xy, float)
        e = 0.05
        z = self.depth(xy)
        gx, gy = ((self.depth(xy + d) - z) / e for d in ([e, 0], [0, e]))
        n = unit(np.stack([-gx, -gy, np.ones_like(z)], -1))
        return np.concatenate([xy, z[..., None]], -1) + n * np.broadcast_to(np.asarray(back, float), z.shape)[..., None]

    def place(self, p, head):
        """Drawing (mm, three numbers a point) to head (cm)."""
        c, s, mm = np.cos(self.tilt), np.sin(self.tilt), head["mm"]
        turn = lambda p: np.stack([p[..., 0], p[..., 1] * c + p[..., 2] * s, -p[..., 1] * s + p[..., 2] * c], -1)
        eye = turn(self.lay(np.array([[head["eye"][0] / mm, self.pupil]]), 1.0))[0]
        p = turn(np.asarray(p, float)) * mm + [0, head["eye"][1] - eye[1] * mm, head["eye"][2] - (self.gap + eye[2]) * mm]
        return seated(p, head.get("seat", {}).get(self.name, (0, 0, 0)), pivot(head))


def pivot(head):
    """The middle of the bridge, about which a front tilts."""
    return np.array([0, head["eye"][1] - 0.5, head["eye"][2] - 1.4])


def seated(p, seat, about):
    """Points moved up and back (cm) and tilted (radians, lower rim to the front) as one piece."""
    c, s = np.cos(seat[2]), np.sin(seat[2])
    d = p - about
    return np.stack([p[..., 0], about[1] + d[..., 1] * c - d[..., 2] * s + seat[0], about[2] + d[..., 1] * s + d[..., 2] * c + seat[1]], -1)


# ---------------------------------------------------------------- pieces of a front
def plate(f, inner, outer, n, front, back, edge=0.9, closed=True, chart="front", kind="plastic", rear=0.0):
    """A milled piece between two outlines: its polished face, both broken edges, the walls and the back. front, back: how far
    it reaches before and behind the lens (numbers, or functions of the outer point). Where a closed one touches the middle of the
    face it stays open, for its mirrored half."""
    if closed:                                                       # once round from the middle of the bridge to its lower side; one more pair there
        low = np.argmax(outer[:, 0] < 1e-6 if outer[0, 0] > 1e-6 else np.r_[False, outer[1:, 0] < 1e-6])
        j = np.argmin(np.hypot(*(inner - outer[low]).T))
        H, O = pair(inner[: j + 1], outer[: low + 1], n - 1)
        rest = np.concatenate([inner[j:], inner[:1]])
        H = np.concatenate([H, at(rest, [length(rest)[-1] / 2])])
        O = np.concatenate([O, (outer[:1] + outer[low : low + 1]) / 2])
        mid = np.isin(np.arange(n), [0, n - 2, n - 1])
        O[mid, 0] = 0
    else:
        H, O = pair(inner, outer, n)
        mid = np.zeros(n, bool)
    nh, no = across(H, closed), across(O, closed)
    if closed:
        no[0], no[n - 2], no[n - 1] = [0, 1], [0, -1], [0, 0]
    front, back = (np.array([v(o) for o in O]) if callable(v) else np.full(n, float(v)) for v in (front, back))
    wide = np.hypot(*(O - H).T)
    e = np.minimum(edge, 0.3 * wide)[:, None]
    rows = [f.lay(H, back), f.lay(H, -(front - e[:, 0])), f.lay(H + nh * e, -front), f.lay(O - no * e, -front),
            f.lay(O, -(front - e[:, 0])), f.lay(O, back)]
    P = np.stack(rows + rows[:1], 1)
    if closed:
        P = np.concatenate([P, P[:1]])
    way = (length(H, closed) + length(O, closed)) / 2
    across_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]
    q = grid(P, kind, chart, u=way[:len(P)], v=across_)
    if closed:                                                       # no wall inside the bridge
        m = np.r_[mid, mid[:1]]
        r, c = np.divmod(q.tri, P.shape[1])
        inside = m[r].all(1) & (c.min(1) >= 3) & (c.max(1) <= 5)
        q.tri = q.tri[~inside]
        return [outward(q)]
    return [outward(q)] + [fan(P[i, :-1], kind, chart + "_end%d" % (i != 0), P[i, 0] - P[j, 0]) for i, j in ((0, 1), (-1, -2))]


def bridge_line(f, wide, top, end, arch, over, under, step=6.0):
    """Outer line of half a plastic front, clockwise from the middle of the bridge: over the lens, round the end piece, below the
    lens, up along the nose and under the bridge. wide: width of the rim by direction; top, end, arch: points that are drawn;
    over, under: the directions between which it follows the lens."""
    a = angle(f.lens)
    k = np.array(sorted(wide), float)
    w = np.interp(a, np.r_[k - 360, k, k + 360], [wide[i] for i in sorted(wide)] * 3)
    O = f.lens + across(f.lens) * w[:, None]
    parts = []
    for s in (over, under):
        i = [np.argmin(np.abs(a - x)) for x in s]
        p = O[np.arange(i[0], i[1] if i[1] > i[0] else i[1] + len(O)) % len(O)]
        parts.append(at(p, np.linspace(0, length(p)[-1], max(3, int(length(p)[-1] / step)))) + [f.xc, 0])
    c = np.concatenate([np.array(k, float).reshape(-1, 2) for k in (top, parts[0], end, parts[1], arch)])
    line = curve(c, 1400, closed=False)
    line[[0, -1], 0] = 0
    return np.concatenate([line, np.stack([np.zeros(60), np.linspace(line[-1, 1], line[0, 1], 61)[1:]], 1)])


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def wire(f, xy, section, back=0.0, closed=False, chart="wire", kind="metal", caps=(True, True)):
    """A wire that lies on the front's surface."""
    P = f.lay(xy, back)
    up = np.array([0.0, 0.0, -1.0])                                  # the section's second measure is front to back
    return tube(P, section, up, kind, chart, closed=closed, caps=caps, crease=100)


def dart(f, at, before, long=5.2):
    """The small metal arrow of the fifties on the face of a front: a piece of its own, for painted on it smears at an angle.
    at: its head; it runs to larger x."""
    xy = np.array([(0, 0), (1.0, 1.05), (1.0, 0.58), (long, 0.58), (long, -0.58), (1.0, -0.58), (1.0, -1.05)])
    return fan(f.lay(xy + at, -before), "metal", "dart", [0, 0, -1], draw=np.c_[xy, 0 * xy[:, 0]], info={"round": (20.0, 0.0, 0.0)})


def glass(f, n=22, inside=-0.3, before=0.6):
    """The front side of a lens. Its edge reaches a little into the rim, so that no light comes between them."""
    q = f.outline(-inside)
    ring = spaced(q, n, True)[::-1]
    return facing(disc(ring, lambda xy: f.lay(xy, -before), "lens", "lens", zone="lens"), [0, 0, -1])


# ---------------------------------------------------------------- temples
def temple_path(start, head, drop=1.9, turn=66.0, radius=1.0, n=(5, 5, 2)):
    """From the hinge straight to the top of the ear, round it, and down behind it. Returns points (cm) and the share 0..1."""
    ear, back = np.array(head["ear"], float), np.array(head["behind"], float)
    flat = lambda p: np.array([p[1], p[2]])
    d = unit(flat(ear) - flat(start))
    t = np.radians(turn) * np.linspace(0, 1, 40)
    a0 = np.arctan2(d[0], d[1])
    arc = np.cumsum(np.stack([np.sin(a0 - t), np.cos(a0 - t)], 1), 0) * radius * (t[1] - t[0]) + flat(ear)
    tip = arc[-1] + np.array([np.sin(a0 - t[-1]), np.cos(a0 - t[-1])]) * np.linspace(0, drop, 30)[1:, None]
    line = np.concatenate([flat(start) + (flat(ear) - flat(start)) * np.linspace(0, 1, 60)[:-1, None], arc, tip])
    s = length(line)
    e = s[59]
    x = np.interp(s, [0, e, e + 1.4, s[-1]], [start[0], ear[0], ear[0] - 0.12, back[0]])
    x = gaussian_filter1d(x, 5, mode="nearest")
    x[0] = start[0]
    P = np.c_[x, line]
    k = np.r_[np.linspace(0, e, n[0]), e + np.linspace(0, t[-1] * radius + 0.4, n[1])[1:], np.linspace(e + t[-1] * radius + 0.4, s[-1], n[2] + 1)[1:]]
    return np.stack([np.interp(k, s, P[:, i]) for i in range(3)], 1), k / s[-1], e / s[-1]


def bar(thick, high, soft):
    """Section of a plastic temple: flat, the two outer edges broken."""
    x, y = thick / 2, high / 2
    return np.array([(x, y - soft), (x - soft, y), (-x, y), (-x, -y), (x - soft, -y), (x, -y + soft)])


def flat_wire(thick, high, soft):
    """Section of a metal temple."""
    return ellipse(thick, high, 6, turn=np.pi / 6)


def temple(f, start, head, sizes, kind="plastic", chart="temple", share=(0, 1), n=(5, 5, 2), section=None, **path):
    """A temple with its section given by (share, thickness mm, height mm, broken edge mm) rows. `along` of its points is 0 at the
    hinge, 1 on the ear, more behind it."""
    P, s, ear = temple_path(start, head, n=n, **path)
    k = np.array(sizes, float)
    m = (s >= share[0] - 1e-9) & (s <= share[1] + 1e-9)
    P, s = P[m], s[m]
    size = lambda t: [np.interp(s[0] + t * (s[-1] - s[0]), k[:, 0], k[:, i]) * head["mm"] for i in (1, 2, 3)]
    # the share along the path is not the share of its points' distances once cut, so give each ring its own section
    way = length(P) / length(P)[-1]
    shape = lambda t: (section or bar)(*size(np.interp(t, way, (s - s[0]) / (s[-1] - s[0]))))
    return millimetres(tube(P, shape, [0, 1, 0], kind, chart, zone="temple", along=s / ear, crease=62 if section is None else 100,
                             info={"round": (52.0, 40.0, 15.0)} if section is None else {}), head)


# ---------------------------------------------------------------- nose pads
def millimetres(parts, head):
    """What was drawn on the head in cm gets its chart in mm, as the fronts have."""
    for q in parts:
        q.uv, q.draw = q.uv / head["mm"], q.draw / head["mm"]
    return parts


def hinge(f, xy, back, head, size=(3.2, 6.0, 4.0), chart="hinge"):
    """The metal joint behind an end piece: in the corner, seen from inside through the far lens, or as a sleeve on the temple's end."""
    w, h, d = size
    c = f.lay(np.array([xy]), back)[0]
    x, y, z = np.meshgrid([-w / 2, w / 2], [-h / 2, h / 2], [0, d], indexing="ij")
    p = c + np.stack([x, y, z], -1).reshape(-1, 3)
    faces = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (1, 3, 7, 5)] + [(0, 2, 6, 4)] * (chart == "sleeve")   # a sleeve shows its front beside the rim
    out = []
    for k in faces:
        a, b, _, e = p[list(k)]
        uv = np.array([(0, 0), (np.linalg.norm(b - a), 0), (np.linalg.norm(b - a), np.linalg.norm(e - a)), (0, np.linalg.norm(e - a))])
        out.append(facing(Part(p[list(k)], uv, [(0, 1, 2), (0, 2, 3)], "metal", chart, zone="temple", info={"round": (16.0, 0.0, 0.0)} if chart == "sleeve" else {},
                               draw=p[list(k)] - p.mean(0)), p[list(k)].mean(0) - p.mean(0)))
    return on_head(f, out, head)


def pads(f, head, y=-4.0, behind=4.2, size=(10.5, 5.6, 2.0), root=196.0, lean=14.0):
    """A nose pad on its bent arm. y, behind: middle of the pad (mm below the drawing's axis, mm behind the lens); it lies on the
    side of the nose, which `head` knows. root: where the arm leaves the rim, as a direction from the lens's middle."""
    mm = head["mm"]
    a = f.place(np.array([[0.0, y, behind]]), head)[0]
    q, n = head["nose"](a[1], a[2])                                  # point of the skin at that height and depth, and its normal
    c = q + n * (size[2] / 2 + 0.2) * mm
    down = unit(np.array([np.sin(np.radians(lean)), -np.cos(np.radians(lean)), 0.0]))   # pads stand apart below, as the nose does
    down = unit(down - n * (down @ n))
    wide = np.cross(n, down)
    t, r = np.linspace(-1, 1, 5), 6
    g = np.arange(r + 1) * 2 * np.pi / r
    k = np.sqrt(np.clip(1 - (t * 0.94) ** 2, 0, 1))
    P = np.stack([[c + (down * size[0] / 2 * v + wide * np.cos(b) * size[1] / 2 * w + n * np.sin(b) * size[2] / 2 * w ** 0.6) * mm for b in g] for v, w in zip(t, k)])
    pad = [outward(grid(P, "pad", "pad", zone="pad", crease=80, along=np.ones(5), info={"slide": n}))]
    i = np.argmin(np.abs(angle(f.lens) - (root if root <= 180 else root - 360)))
    s = f.place(f.lay(f.outline(0.2)[i:i + 1], 0.6), head)[0]
    e = c + n * (size[2] / 2 - 0.4) * mm
    back = np.array([0.0, 0.0, 1.0])
    way = curve(np.array([s, s + back * 0.16 + (e - s) * [0.0, 0.1, 0.1], s * 0.35 + e * 0.65 + back * 0.22 + n * 0.10, e + n * 0.07, e]), 60, closed=False)
    arm = tube(at(way, np.linspace(0, length(way)[-1], 6)), ellipse(1.0 * mm, 1.0 * mm, 4), [0, 1, 0], "metal", "arm", caps=(False, False), zone="pad", crease=120, along=np.linspace(0, 1, 6), info={"slide": n})
    return millimetres(pad + arm, head)


# ---------------------------------------------------------------- the five
def horn_rimmed(head):
    """Heavy top line, nearly straight, blunt corners; lenses wide above and narrow below."""
    f = Frame("cwp_glasses_horn_rimmed", 50, 40, 19, dict(un=(-24, 19, 11), ut=(25, 19.4, 9), lt=(23.4, -20, 14), ln=(-18.5, -20, 17), top=1.0, out=0.8, low=1.4, nose=1.2),
              tilt=8, wrap=5, pupil=4.0, gap=12.5)
    line = bridge_line(f, {90: 5.8, 60: 6.0, 20: 5.1, -10: 3.7, -40: 2.9, -65: 2.6, -105: 2.6, -140: 3.0, -165: 3.8, 180: 4.4, 130: 5.5}, [(0, 19.0), (2.4, 19.0), (6.0, 19.7), (10.5, 22.6)],
                       [(59, 25.4), (64.0, 25.0), (67.0, 24.4), (67.6, 22.2), (67.5, 16), (66.8, 10.4), (65.2, 4.6)], [(7.9, 1), (6.6, 6.0), (4.2, 8.9), (1.6, 9.8), (0, 9.8)], (128, 56), (-6, -152))
    H = f.outline(-0.6)
    H = np.roll(H, -np.argmin(np.hypot(*(H - line[0]).T)), 0)
    back = lambda o: 1.9 + 2.6 * smooth(62.5, 65.5, o[0]) + 2.2 * smooth(14.5, 9.5, o[0]) * smooth(8, 2, o[1]) * smooth(-17, -9, o[1])
    P = plate(f, H, line, 36, 2.3, back, 0.9)
    start = f.place(f.lay(np.array([[65.8, 18.4]]), 5.0), head)[0]
    T = temple(f, start, head, [(0, 4.2, 12.0, 0.9), (0.25, 4.0, 9.8, 0.9), (0.6, 3.4, 6.6, 0.8), (0.8, 3.0, 5.8, 0.8), (0.95, 2.8, 6.4, 0.8), (1, 2.2, 4.6, 0.7)])
    return f, on_head(f, P + [glass(f)], head) + T + hinge(f, (63.4, 18.2), 4.2, head)


def large_square(head):
    """Large lenses with well rounded corners, sides leaning inwards below; a thin rim, stouter only at the nose."""
    f = Frame("cwp_glasses_large_square", 58, 48, 16.5, dict(un=(-27, 22, 15), ut=(29, 23.5, 14), lt=(26, -24, 15), ln=(-20, -24, 19), top=1.2, out=1.0, low=1.2, nose=1.4),
              tilt=8, wrap=5, pupil=5.0, gap=13)
    line = bridge_line(f, {90: 2.2, 60: 2.3, 35: 2.8, 15: 3.2, -10: 2.8, -40: 2.2, -60: 2.0, -100: 2.0, -140: 2.8, -165: 4.0, 175: 4.4, 150: 4.0, 120: 2.6}, [(0, 11.6), (1.6, 11.6), (3.8, 12.2), (6.8, 15.4)],
                       [], [(5.4, -2), (4.8, 1.2), (3.4, 3.6), (1.3, 4.3), (0, 4.3)], (143, 26), (20, -170))
    H = f.outline(-0.6)
    H = np.roll(H, -np.argmin(np.hypot(*(H - line[0]).T)), 0)
    back = lambda o: 1.6 + 2.6 * smooth(12.5, 7.5, o[0]) * smooth(4, -2, o[1]) * smooth(-20, -12, o[1])
    P = plate(f, H, line, 40, 1.8, back, 0.7)
    start = f.place(f.lay(np.array([[69.4, 13.4]]), 3.8), head)[0]
    T = temple(f, start, head, [(0, 3.2, 6.6, 0.8), (0.25, 3.0, 5.6, 0.8), (0.62, 2.8, 4.6, 0.7), (0.8, 2.7, 5.0, 0.7), (0.95, 2.6, 5.8, 0.7), (1, 2.0, 4.4, 0.6)])
    return f, on_head(f, P + [glass(f)], head) + T + hinge(f, (69.3, 13.4), 1.2, head, (3.0, 5.8, 3.2), "sleeve")


def browline(head):
    """A plastic brow, stout at the temple and running out towards the nose, over lenses in thin metal."""
    f = Frame("cwp_glasses_browline", 51, 39.5, 20, dict(un=(-23, 18.5, 14), ut=(24.5, 19, 14), lt=(22, -19.5, 20), ln=(-19.5, -19.5, 20), top=1.4, out=1.4, low=2, nose=1.5),
              tilt=8, wrap=5, pupil=4.0, gap=13)
    H = stretch(f.outline(-0.5) - [f.xc, 0], 161, 19) + [f.xc, 0]
    O = curve([(8.5, 8.2), (7.8, 10.2), (7.9, 13.2), (10.2, 17.8), (16, 21.8), (26, 24.3), (38, 25.2), (50, 24.9), (60, 23.9), (66.8, 22.8), (69.6, 21.6), (70.3, 18.6), (70.2, 14.4), (69.4, 12.8), (66.9, 12.3), (65.9, 10.6), (65.4, 8.2)], 900, closed=False)
    P = plate(f, H, O, 26, 2.5, lambda o: 1.9 + 2.4 * smooth(63, 67, o[0]), 1.0, closed=False, chart="brow") + [dart(f, (63.0, 17.6), 2.6)]
    rim = f.outline(0.35)
    low = stretch(np.c_[rim, f.lens], 90, 91)[:, :2]                  # once round, from the top
    a = angle(low - [f.xc, 0])
    low = low[(a < 22) | (a > 157)]
    W = wire(f, spaced(low, 22), ellipse(1.5, 2.2, 6), 0.0)
    B = curve([(-9.5, 12.6), (-7, 13.8), (-3, 14.9), (0, 15.2), (3, 14.9), (7, 13.8), (9.5, 12.6)], 200, closed=False)
    B = at(B, np.linspace(0, length(B)[-1], 9))
    bridge = tube(f.lay(B, -1.2 - 1.2 * np.cos(B[:, 0] / 9.5 * np.pi / 2)), ellipse(3.6, 2.0, 6), [0, 0, -1], "metal", "bridge", caps=(False, False), crease=100)
    start = f.place(f.lay(np.array([[68.2, 17.8]]), 4.8), head)[0]
    T = temple(f, start, head, [(0, 3.8, 7.8, 0.9), (0.25, 3.6, 6.4, 0.8), (0.62, 3.0, 4.8, 0.7), (0.8, 2.9, 5.2, 0.7), (0.95, 2.7, 6.0, 0.7), (1, 2.1, 4.4, 0.6)])
    return f, on_head(f, P + W + [glass(f, inside=0.0)], head) + on_head(f, bridge, head, middle=True) + pads(f, head) + T + hinge(f, (65.4, 17.6), 4.0, head)


def aviator(name, A, B, bridge, shape, head, bars, hinge, thick=(1.6, 2.0), **more):
    """Wire rims, two bars across, pads, thin temples with plastic ends."""
    f = Frame(name, A, B, bridge, shape, **more)
    rim = f.outline(0.45)
    W = wire(f, spaced(rim, 32, True), ellipse(*thick, 6), closed=True)
    out = []
    for i, (line, (w, h), before, *own) in enumerate(bars):
        c = np.array(line, float)
        c = np.concatenate([c[::-1] * [-1, 1], c[1:]])
        q = curve(c, 300, closed=False)
        q = at(q, np.linspace(0, length(q)[-1], 11 if i else 9))
        half = np.abs(c[:, 0]).max()
        size = (lambda t: ellipse(*(np.array([w, h]) * (1 - 0.5 * abs(2 * t - 1) ** 2)), 6)) if own else ellipse(w, h, 6)
        out += tube(f.lay(q, -before * np.cos(q[:, 0] / half * np.pi / 2)), size, [0, 0, -1], *(own or ["metal"]), "bar%d" % i, caps=(bool(own),) * 2, crease=100)
    x, y = hinge
    j = np.argmin(np.hypot(*(rim - hinge).T))
    c = np.array([rim[j], (x - 2.5, y), (x, y), (x + 0.6, y), (x + 0.6, y)])
    d = np.array([0, -0.2, 1.2, 4.0, 7.0])
    lug = curve(f.lay(c, d), 60, closed=False)
    L = tube(at(lug, np.linspace(0, length(lug)[-1], 6)), lambda t: ellipse(1.7, 3.0 + 0.8 * t, 6), [0, 1, 0], "metal", "lug", crease=100)
    start = f.place(lug[-1:], head)[0]
    T = temple(f, start, head, [(0, 1.5, 3.2, 0.3), (0.6, 1.3, 2.4, 0.3), (1, 1.2, 2.2, 0.3)], "metal", "temple", (0, 0.62), section=flat_wire)
    T += temple(f, start, head, [(0, 2.8, 3.8, 0.7), (0.60, 2.8, 3.8, 0.7), (0.72, 3.0, 4.0, 0.8), (0.95, 3.0, 5.0, 0.8), (1, 2.2, 3.6, 0.7)], "tip", "tip", (0.53, 1), section=flat_wire)
    return f, on_head(f, W + L + [glass(f, inside=0.0, before=0.3)], head) + on_head(f, out, head, middle=True) + pads(f, head) + T


def aviator_tinted(head):
    return aviator("cwp_glasses_aviator_tinted", 58, 51, 14, dict(un=(-29, 21, 15), ut=(28, 24, 23), lt=(25, -24, 25), ln=(-14, -25, 17), top=2.2, out=2, low=2, nose=1.2), head,
                   [([(0, 12.0), (2.5, 11.6), (5.5, 9.8), (8.6, 7.0)], (1.8, 2.0), 1.6), ([(0, 21.3), (5, 21.3), (10, 21.1), (14, 20.8), (17.2, 20.5)], (2.4, 2.0), 0.9, "bar")],
                   (69.5, 11.5), pupil=5.0, gap=14.5, tilt=9, wrap=6)


def aviator_clear(head):
    return aviator("cwp_glasses_aviator_clear", 56, 43, 16, dict(un=(-27.5, 21, 11), ut=(27.5, 21, 15), lt=(25.5, -21, 19), ln=(-18.5, -21.5, 18), top=0.7, out=1.2, low=1.4, nose=1.0), head,
                   [([(0, 12.0), (2.5, 11.7), (5.5, 10.4), (9.0, 8.2)], (1.6, 1.9), 1.5), ([(0, 21.0), (6, 21.0), (12, 21.1), (18, 21.4), (24, 21.8)], (1.6, 1.9), 0.8)],
                   (69.0, 13.5), thick=(1.4, 1.8), pupil=4.5, gap=14, tilt=8, wrap=5)


FRAMES = (horn_rimmed, browline, aviator_tinted, aviator_clear, large_square)


def on_head(f, parts, head, middle=False):
    """Moves parts from the drawing to the head. middle: lies on both sides already, do not mirror."""
    out = []
    for q in parts:
        q = q.like(f.place(q.p, head))
        q.middle = middle
        out.append(q)
    return out


def both(parts):
    """The wearer's left side and its mirror image."""
    return [q for p in parts for q in ((p,) if getattr(p, "middle", False) else (p, p.mirrored()))]
