"""Gold embroidery of a general's kepi: a branch of oak leaves between toothed lines on the band, braid in threes up the crown, a knot of
braid on its top. Everything is relief and a share of gold (`P.gold`); its colour comes with the strap's slot."""
import numpy as np
from scipy.spatial import cKDTree

from bake import smooth

MIDDLE, LEAF, EVERY = 2.42, (1.28, 0.70), 2.05                       # height of the branch on the band; half length and half width of a leaf; cm from one leaf to the next on the same side
LEAN, OFF = np.radians(43), 0.96                                     # how far the leaves stand off the branch, and their middles' distance from it
LINES = 0.36, 4.50                                                   # height of the toothed lines
BRAID, APART = 0.15, 0.41                                            # half width of a braid, from one to the next of three
SOFT = 0.045                                                         # half a texel: gold ends softly, or its edge comes out in steps


def oak(x, y, cx, cy, turn):
    """An oak leaf: (cm in from its edge, height 0..1). Widest beyond its middle, three lobes on either side, a rib and side ribs."""
    long, wide = LEAF
    u, v = ((x - cx) * np.cos(turn) + (y - cy) * np.sin(turn)) / long, (-(x - cx) * np.sin(turn) + (y - cy) * np.cos(turn)) / wide
    k = np.clip(u, -1, 1)
    w = np.sqrt(1 - k * k) * (0.82 + 0.24 * k) * (0.77 + 0.23 * np.cos(2 * np.pi * (1.55 * k - 0.22)))
    d = np.minimum((w - np.abs(v)) * wide, (1 - np.abs(u)) * long)
    rib = np.exp(-(v * wide / 0.055) ** 2)
    side = 0.5 + 0.5 * np.cos(2 * np.pi * (1.55 * u - 0.22 - 0.55 * np.abs(v)))
    return d, (1 - np.exp(-np.clip(d, 0, None) / 0.10)) * (0.62 + 0.38 * np.maximum(rib, 0.55 * side))


def branch(s, h, long):
    """(cm in from the edge, height) of a winding branch with leaves and acorns that runs from the back round both sides to the front;
    s: cm along the band from the front's middle, long: half its length."""
    every = long / max(round(long / EVERY), 1)
    x, y = np.abs(s), h - MIDDLE
    way = 0.20 * np.sin(2 * np.pi * x / every)
    best = 0.085 - np.abs(y - way)
    high = 0.75 * np.sqrt(np.clip(1 - ((y - way) / 0.09) ** 2, 0, 1))
    for up in (1, -1):
        first = np.round(x / every - (0.5 if up > 0 else 1.0))
        for j in (-1, 0, 1):
            at = (first + j + (0.5 if up > 0 else 1.0)) * every
            parts = [oak(x, y, at, up * OFF, np.pi - up * LEAN)]
            a = np.hypot((x - at + 0.34 * every) / 0.20, (y - up * 0.42) / 0.24)      # an acorn in the corner under the leaf's tip
            parts.append(((1 - a) * 0.22, 0.95 * np.sqrt(np.clip(1 - a * a, 0, 1))))
            for d, z in parts:
                best, high = np.maximum(best, d), np.maximum(high, np.where(d > 0, z, 0))
    return best, high


def three(e):
    """(cm in from the edge, height) of three braids side by side; e: cm across them from the middle one. Each has a groove along its middle."""
    d = np.abs(np.abs(e) - APART * np.clip(np.round(np.abs(e) / APART), 0, 1))
    return BRAID - d, np.sqrt(np.clip(1 - (d / BRAID) ** 2, 0, 1)) * (1 - 0.45 * np.exp(-(d / 0.05) ** 2))


def rope(e, along, half, twist=0.32):
    """The same of a twisted cord; e: cm across it."""
    return half - np.abs(e), np.sqrt(np.clip(1 - (e / half) ** 2, 0, 1)) * (0.78 + 0.22 * np.cos(2 * np.pi * (along / twist + 0.4 * e / half)))


def put(P, s, shape, high, where=1.0):
    """Lay gold on a piece: it stands out, is darker in its hollows, and the cloth beside it lies in its shade."""
    d, h = shape
    on = smooth(-SOFT, SOFT, d) * where
    P.gold[s.m] = np.maximum(P.gold[s.m], on)
    P.h[s.m] += high * h * where
    P.dark[s.m] += 0.40 * smooth(-0.28, -SOFT, d) * (1 - on) * where + 0.34 * on * (1 - np.clip(h, 0, 1))


def embroider(P, cap, column, row):
    front, back = (P.sheet["band_" + t] for t in ("front", "back"))
    def arc(p):
        """cm along the outside of a band's piece, at each of its columns."""
        return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p.P[len(p.P) // 2 + 14], axis=0), axis=1))]
    a, b = arc(front.p), arc(back.p)
    long = a[-1] / 2 + b[-1] / 2
    for s, along in ((front, a - a[-1] / 2), (back, a[-1] / 2 + b)):
        x = np.interp(s.c, np.arange(len(along)), along)
        x = np.where(x > long, x - 2 * long, x)                      # past the middle of the back
        h = cap.level(P.tx.P[s.m])[1]
        out = (s.r > s.p.inside + 2).astype(float)
        put(P, s, branch(x, h, long), 0.095, out)
        for y in LINES:                                              # toothed lines: a cord with a row of short stitches beside it
            e = (h - y) * np.sign(MIDDLE - y)
            put(P, s, rope(e, x, 0.13), 0.06, out)
            tooth = 0.10 - np.hypot(np.clip(np.abs(e - 0.21) - 0.05, 0, None), (np.mod(x, 0.34) - 0.17) * 1.15)
            put(P, s, (tooth, np.clip(tooth / 0.10, 0, 1) ** 0.5), 0.05, out)
    w = cap.welt
    for t in ("front", "back"):
        s = P.sheet["side_" + t]
        p, n = s.p, s.p.P.shape[1] - 1
        for at in ((0.5,) if t == "back" else (0.5 - 90 / 194, 0.5, 0.5 + 90 / 194)):
            d, u, side = s.line(column(p, at * n), big=30.0)
            put(P, s, three(d * side), 0.055)
        d, u, _ = s.line(row(p, 0), big=30.0)
        put(P, s, rope(d - 0.18, u, 0.19), 0.06)
        d, u, _ = s.line(row(p, len(p.P) - 1), big=30.0)
        put(P, s, (w * 1.5 - d, 0.8 + 0.2 * np.cos(2 * np.pi * u / 0.32)), 0.02, smooth(w * 2.2, w * 1.4, d))
    # the top: the braids run on over its edge to a knot of four loops
    s = P.sheet["top"]
    d, u, _ = s.line(row(s.p, len(s.p.P) - 1), big=30.0)
    put(P, s, (w * 1.5 - d, 0.8 + 0.2 * np.cos(2 * np.pi * u / 0.32)), 0.02, smooth(w * 2.2, w * 1.4, d))
    x, _, z = cap.level(P.tx.P[s.m])
    z = z - (cap.rim[1] + cap.rim[2]) / 2
    q = np.radians(np.linspace(0, 360, 1441))
    k = 5.6 * np.abs(np.cos(2 * q)) ** 0.75
    near = cKDTree(np.c_[k * np.sin(q), k * np.cos(q)]).query(np.c_[x, z])[0]
    put(P, s, (0.22 - near, np.sqrt(np.clip(1 - (near / 0.22) ** 2, 0, 1))), 0.055)
    out = smooth(5.5, 5.8, np.hypot(x, z))
    for e in (x, z):
        put(P, s, three(e), 0.055, out)
