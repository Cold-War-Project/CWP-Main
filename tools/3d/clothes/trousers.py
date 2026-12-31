"""The suit's trousers: one grid for each leg, cut as a tailor does, from the middle of the front round the outside to the
middle of the back. Down to the fork the front edge follows the seam at the front of the body, then the curve of the crotch
seam to the fork point under it; the back edge comes the same way from behind; from there down both edges run together as
the inside seam. So the two legs share the whole crotch seam and nothing is open but waist and hem.
Four panels lie side by side: front seam, pressed crease, side seam, pressed crease behind, back seam. Those lines are
always the same columns of the grid (0, 1, 2, 3 and 4 times PANEL), whatever the cut.
Their few folds are drawn (FOLDS); then the cloth gets the length they need and settles over them (slack.py), both legs in one
net, so that it hangs over the fork as one piece.
The game never shows feet (its lowest camera sees 53 cm above the ground), so there are no shoes.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

import folds
import slack
import thin
from stand import BODY_W, BONES, figure, step
from surface import grid_normals, refine, unit

TOP, FORK, HEM = 97.5, 76.2, 4.0                           # waist, lowest point of the crotch seam, hem
FLY = 3.6                                                  # width of the fly's stitched flap
PANEL, UPPER, LOWER = 14, 22, 72                           # cells: across a panel, above and below the fork (about 1 cm each)
FINE = 4                                                   # the finished grid is that much finer
MIRROR = np.array([-1.0, 1, 1])
#        height  inside  outside  front   back     (cm on the standing figure; inside counts below the fork)
CUT = np.array([(102, 0, 12.4, -14.0, 3.6), (97, 0, 13.4, -14.4, 5.6), (93.5, 0, 14.6, -13.7, 8.2), (89, 0, 16.0, -12.7, 10.8), (84, 0, 17.2, -12.0, 11.6),
                (76.2, 0, 18.0, -11.4, 11.0), (72, 0.8, 18.1, -10.7, 10.2), (60, 2.9, 18.2, -8.6, 9.6), (45, 5.0, 18.4, -6.2, 10.4),
                (30, 6.6, 18.2, -4.4, 11.1), (15, 7.0, 17.9, -3.8, 11.3), (4, 7.2, 17.7, -4.6, 11.0)], float)[::-1]
PRESS = 1.35, 4.0                                          # how far the pressed creases stand out, and how far beside them it shows
SHARP = 0.65                                               # how pointed the leg's section is at them below the fork: 0 = round
# The folds, for each leg: a bowed line through three points (cm round the leg from the front seam, height), its height, then
# the width of the flat side above it, of the steep side below, and the depth of the hollow under that (a share). A pressed
# pair has few: two or three from the fork over the thigh, a soft one over the hip, and what the knee has left.
FOLDS = {1: [(((4.5, 78.0), (11.0, 75.6), (18.5, 76.6)), 0.46, 3.2, 0.90, 0.6), (((6.5, 74.4), (11.0, 71.6), (17.0, 72.8)), 0.55, 3.0, 0.65, 0.7),
             (((8.5, 71.2), (12.5, 69.6), (16.0, 70.8)), 0.36, 1.6, 0.60, 0.6), (((5.5, 81.6), (11.0, 79.6), (19.5, 80.6)), 0.34, 3.4, 1.30, 0.5),
             (((10.0, 67.4), (13.4, 66.6), (17.0, 67.4)), 0.16, 2.6, 1.10, 0.4), (((14.0, 86.0), (22.0, 83.4), (31.0, 84.4)), 0.30, 4.0, 1.80, 0.4),
             (((16.0, 51.6), (22.0, 49.4), (29.0, 50.6)), 0.51, 3.2, 1.10, 0.5), (((21.0, 46.8), (27.0, 44.8), (34.0, 46.4)), 0.54, 3.0, 1.00, 0.5),
             (((4.0, 48.6), (9.0, 46.8), (14.5, 47.8)), 0.30, 3.0, 1.40, 0.4), (((33.0, 50.4), (39.0, 48.8), (46.0, 50.4)), 0.54, 3.0, 1.00, 0.5)],
         -1: [(((4.0, 76.8), (10.0, 74.2), (18.5, 71.6)), 0.62, 3.4, 0.70, 0.7), (((10.5, 71.0), (14.0, 69.4), (18.5, 69.8)), 0.34, 1.8, 0.70, 0.6),
              (((5.5, 80.8), (12.5, 79.0), (20.0, 80.2)), 0.36, 3.4, 1.20, 0.5), (((9.0, 84.4), (14.5, 83.2), (21.0, 84.4)), 0.24, 3.0, 1.40, 0.4),
              (((6.0, 70.4), (9.0, 69.2), (12.0, 69.8)), 0.20, 1.6, 0.80, 0.5), (((20.0, 87.0), (27.0, 84.4), (35.0, 85.4)), 0.30, 4.0, 1.80, 0.4),
              (((17.0, 50.2), (23.5, 48.0), (31.0, 49.2)), 0.57, 3.2, 1.00, 0.5), (((15.0, 45.6), (21.0, 44.2), (28.0, 45.6)), 0.39, 2.6, 1.10, 0.5),
              (((3.0, 49.4), (8.0, 47.8), (13.0, 48.6)), 0.27, 3.0, 1.40, 0.4), (((32.0, 49.4), (38.0, 47.6), (45.0, 49.2)), 0.54, 3.0, 1.00, 0.5)]}
RELIEF = 0.5                                               # how much of a fold's height the mesh has; its light comes from the normal map
THIGH = 0.55, 78.0, 5.0                                    # beside the fly: how much of what the hips hold goes with the thigh, round which height, how far up and down


def oval(r, n):
    """Height (0..1) of a rounded square's outline at r (-1..1) of its half width."""
    return np.clip(1 - np.clip(np.abs(r), 0, 1) ** n, 0, None) ** (1 / n)


def widths(y, cut):
    """The cut's four numbers at heights y, smoothed."""
    h = np.linspace(TOP + 6, HEM - 6, 2001)
    i, o, f, b = (gaussian_filter1d(np.interp(h, cut[:, 0], cut[:, k]), 2.33 / (h[0] - h[1]), mode="nearest") for k in (1, 2, 3, 4))
    at = lambda q: np.interp(-y, -h, q)
    i = np.where(y >= FORK - 1e-9, 0, np.maximum(at(i) - np.interp(-FORK, -h, i) * np.exp((y - FORK) / 3), 0))      # both legs share the edge down to the fork
    return i, at(o), at(f), at(b)


def outline(y, cut):
    """Outline of a leg at heights y, front seam to back seam (rows, columns, 3), and x of crease, side seam, crease behind."""
    y = np.asarray(y, float)[:, None]
    i, o, f, b = widths(y, cut)
    z0, xc = (f + b) / 2, (i + o) / 2
    x = xc + (o - xc) * np.sin(np.linspace(-np.pi / 2, np.pi / 2, 801))[None]
    rel = (x - xc) / (o - xc)
    out = []
    for end, start, square, sharp in ((f, 81.5, 4.4, SHARP), (b, 86.0, 2.2, 0.8 * SHARP)):
        flat = 2.35 - sharp * step((80 - y) / 18)                    # further down the panels turn away from the pressed creases at once
        n = flat + (square - flat) * step((y - 52) / 22)
        trunk = z0 + (end - z0) * oval(x / o, 2.35)                  # half of the body's outline
        full = np.where(rel < 0, end, z0 + (end - z0) * oval(rel, flat))
        notch = np.where(rel < 0, (z0 - end) * (1 - oval(rel, n)), 0)        # between the legs
        # the crotch seam itself dives under the body, the cloth beside it turns in slowly: the front stays full down to the fork
        s = np.clip((start - y) / (start - FORK), 0, 1)
        near = np.exp(-((x - i) / 0.5) ** 2)
        out.append(trunk + (full - trunk) * step((92 - y) / 22) + notch * (near * (1 - np.sqrt(1 - s * s)) + (1 - near) * step((start + 1.5 - y) / 13)))
    P = np.stack([np.c_[x, x[:, -2::-1]], np.broadcast_to(y, (len(y), 1601)), np.c_[out[0], out[1][:, -2::-1]]], -1)
    return P, np.c_[xc + 0.02 * o * step((y - 74) / 10), o, xc * (1 - 0.14 * step((y - 74) / 12))]


def panels(cut, rows=1200):
    """The smooth leg as a dense net: heights of its rows, points (rows, 161, 3), a panel to every 40 columns."""
    y = np.r_[FORK + (TOP - FORK) * np.linspace(1, 0, rows) ** 3, np.linspace(FORK, HEM, rows)[1:]]
    Q, at = outline(y, cut)
    half, v = Q.shape[1] // 2, np.linspace(0, 4, 161)
    along = np.c_[np.zeros(len(y)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)]
    T = np.empty((len(y), len(v), 3))
    for q, a, m, t in zip(Q, along, at, T):
        cm = np.interp(v, np.arange(5), [0, np.interp(m[0], q[:half + 1, 0], a[:half + 1]), a[half], np.interp(m[2], q[half:, 0][::-1], a[half:][::-1]), a[-1]])
        for c in range(3):
            t[:, c] = np.interp(cm, a, q[:, c])
    return y, T


def around(P, k, other=None, n=3):
    """A leg's grid with n more columns on both sides: the other leg above the fork, its own round the seam below."""
    O = P * MIRROR if other is None else other
    top = (np.arange(len(P)) < UPPER * k)[:, None, None]
    return np.concatenate([np.where(top, O[:, n:0:-1], P[:, -n - 1:-1]), P, np.where(top, O[:, -2:-n - 2:-1], P[:, 1:n + 1])], 1)


def normals(P, k, flip=-1, other=None):
    """Normals of a leg, smooth over the crotch seam and the inside seam. other: the other leg, if it is not its mirror."""
    n = grid_normals(around(P, k, other), flip)[:, 3:-3]
    low = np.arange(len(P)) >= UPPER * k
    n[low, 0] = n[low, -1] = unit(n[low, 0] + n[low, -1])
    return n


def mean(P, k):
    """Mean of every point's four neighbours."""
    G = around(P, k)
    return (G[:, 2:-4] + G[:, 4:-2] + np.r_[P[:1], P[:-1]] + np.r_[P[1:], P[-1:]]) / 4


def even(cut):
    """The leg's grid, FINE cells a cm: cells as square as can be, because the rows crowd where the crotch seam runs level.
    Points move only along the surface; seams, creases, waist and hem stay in their columns and rows."""
    y, T = panels(cut)
    n = (y >= FORK - 1e-9).sum()
    S, N = T[:, ::2].reshape(-1, 3), grid_normals(T, -1)[:, ::2].reshape(-1, 3)
    tree = cKDTree(S)
    v = np.arange(4 * PANEL + 1) / PANEL * 40
    # start: each column divided evenly
    C = np.stack([map_coordinates(T[:n, :, c], np.meshgrid(np.arange(n), v, indexing="ij"), order=1) for c in range(3)], -1)
    way = np.r_[np.zeros((1, len(v))), np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=2), 0)]
    R = np.stack([np.interp(np.linspace(0, a[-1], UPPER + 1), a, np.arange(n)) for a in way.T], 1)
    low = np.interp(-np.linspace(FORK, HEM, LOWER + 1)[1:], -y, np.arange(len(y)))
    R = np.r_[R, np.broadcast_to(low[:, None], (LOWER, len(v)))]
    P = np.stack([map_coordinates(T[..., c], [R, np.broadcast_to(v, R.shape)], order=1, mode="nearest") for c in range(3)], -1)
    k = 1
    for rounds in (160, 60, 20):
        r, u = np.arange(len(P)) / k, np.minimum(np.arange(4 * PANEL * k + 1), np.arange(4 * PANEL * k + 1)[::-1]) / (PANEL * k)
        w = (step((r - 6) / 6) * (1 - step((r - UPPER - 14) / 14)))[:, None] * ((u > 0) & (u < 1))
        i = np.where(w.ravel() > 0)[0]
        for _ in range(rounds):
            q = (P + 0.8 * w[..., None] * (mean(P, k) - P)).reshape(-1, 3)
            j = tree.query(q[i])[1]
            q[i] -= ((q[i] - S[j]) * N[j]).sum(1, keepdims=True) * N[j]
            P = q.reshape(P.shape)
        P[UPPER * k:, -1] = P[UPPER * k:, 0]
        # in the cleft both walls lie so close that the way back to the surface is rough
        w = (1 - step((np.abs(r - UPPER + 2) - 7) / 5))[:, None] * (1 - step((u - 0.08) / 0.30)) * (u > 0)
        for _ in range(5 * k * k):
            P = P + 0.8 * w[..., None] * (mean(P, k) - P)
        if k < FINE:
            P, k = refine(P, 2), 2 * k
    return P


def along(P):
    """cm round the leg from the front seam, row by row."""
    return np.c_[np.zeros(len(P)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]


def pressed(P, k, press=PRESS):
    """The creases ironed in: the panels meet at them at an angle."""
    high, reach = press
    a, y = along(P), P[..., 1]
    ends = step(np.minimum(a, a[:, -1:] - a) / 4)
    h = 0
    for col, much, from_ in ((1, 1.0, 91), (3, 0.9, 86)):
        d = np.abs(a - a[:, [col * PANEL * k]])
        h = h + much * high * (np.exp(-d / reach) - 0.35 * np.exp(-(d / 9) ** 2)) * step((from_ - y) / 14)
    return P + normals(P, k) * (h * ends)[..., None]


def drawn(P, folds_):
    """A leg's folds as heights over its pressed form."""
    a, down = along(P), -P[..., 1]
    turn = np.where(P[..., 1] < FORK, a[:, -1:], 1e6)                # below the fork they go on round the inside seam
    h = np.zeros(a.shape)
    for line, *how in folds_:
        line = np.array(line) * [1, -1]
        x = a - line[1, 0]
        h += folds.ledge(x - turn * np.round(x / turn), down, line - [line[1, 0], 0], *how)
    return h


def legs(room=None, depth=None, cut=CUT, table=FOLDS, press=PRESS):
    """Both legs {1: left, -1: right}: [points, normals, points and normals of the calmer cloth that the game mesh follows],
    (rows, columns, 3) each, rows from the waist down.
    room(P, n), depth(P, n): how far each point may go outwards and inwards (cm), for what is worn over them and the body."""
    rough = even(cut)
    moved = None
    for k, bend, dt in ((2, 6.0, 1 / 1200), (FINE, 2.0, 1 / 2000)):
        P = pressed(rough[::FINE // k, ::FINE // k], k, press)
        n = normals(P, k)
        a, m = along(P), PANEL * k
        both, turn = [P, P * MIRROR], [n, n * MIRROR]
        near = lambda c, w: np.exp(-((a - a[:, [c * m]]) / w) ** 2)
        crease, low = near(1, 0.6) + near(3, 0.6), step((FORK - 2 - P[..., 1]) / 6)
        seams = near(2, 1.2) + (near(0, 1.2) + near(4, 1.2)) * low   # two more layers of cloth lie inside
        lo, hi, high, more = [], [], [], []
        for s, p, q in zip((1, -1), both, turn):
            h = drawn(p, table[s])
            e = slack.longer(p, p + q * h[..., None])
            e = np.stack([gaussian_filter(e[..., i], 1.8 * k, mode="nearest") for i in range(3)], -1)      # evened out: where it goes, the cloth decides
            e[..., 0] = np.minimum(e[..., 0], 0) - 0.004
            f = np.maximum(-h, 0) + 0.12, np.maximum(h, 0) + 0.12
            lo.append(-f[0] if depth is None else -np.minimum(f[0], depth(p, q)))
            hi.append(f[1] if room is None else np.minimum(f[1], room(p, q)))
            high.append(h)
            more.append(e)
        top = np.zeros(a.shape)
        top[0] = 1
        moved = slack.lay(sewn(k), both, turn, more, lo, hi, high if moved is None else [refine(d, 2) for d in moved], held=[top, top],
                          stiff=[1 + 3 * crease + 4 * seams] * 2, bend=bend, pull=300.0, aim=high, firm=1000.0, steps=1500, dt=dt)
    out = {1: [], -1: []}
    for much in (1, RELIEF):
        l, r = (p + much * d for p, d in zip(both, moved))           # (a cell or two of the hidden seam may lie folded over)
        t = slice(0, UPPER * k + 1)
        for q in (0, -1):                                            # one place and one normal along the crotch seam
            l[t, q] = r[t, q] = (l[t, q] + r[t, q]) / 2
        nl, nr = normals(l, k, -1, r), normals(r, k, 1, l)
        for q in (0, -1):
            nl[t, q] = nr[t, q] = unit(nl[t, q] + nr[t, q])
        out[1] += [l, nl]
        out[-1] += [r, nr]
    return out


def sewn(k):
    """Both legs as one net, joined along the crotch seam."""
    R, C, f = (UPPER + LOWER) * k + 1, 4 * PANEL * k + 1, UPPER * k
    ids, n = np.empty((2, R, C), np.int64), 2 * f + 1
    for g in ids:
        g[:f + 1, 0], g[:f, -1], g[f, -1] = np.arange(f + 1), np.arange(f + 1, 2 * f + 1), f
        g[f + 1:, 0] = g[f + 1:, -1] = np.arange(R - f - 1) + n
        n += R - f - 1
        g[:, 1:-1] = np.arange(R * (C - 2)).reshape(R, -1) + n
        n += R * (C - 2)
    up = np.arange(R)[:, None]
    beyond = [(np.where(up <= f, o[:, 1:2], g[:, -2:-1]), np.where(up < f, o[:, -2:-1], g[:, 1:2])) for g, o in (ids, ids[::-1])]
    return slack.Net(list(ids), beyond)


# Texture and game mesh take a leg in parts, so that each gets the detail it is worth: the front, the back, what always
# hangs under the jacket, and all below the knee, which hardly any camera shows. Cuts, in cells from the waist: under the
# jacket's fronts, under its back, at the knee.
CUTS = 14, 20, 48


def parts(shape):
    """Which points of a leg's grid belong to each part, borders included."""
    k = (shape[0] - 1) // (UPPER + LOWER)
    r, c = np.mgrid[:shape[0], :shape[1]]
    a, b, knee = (q * k for q in CUTS)
    m = PANEL * k
    high = r <= knee
    return dict(front=high & (c <= 2 * m) & ((c <= m) | (r >= a)), back=high & (c >= 2 * m) & (r >= b),
                top=(c >= m) & (r <= np.where(c < 2 * m, a, b)), low=r >= knee)


def worth(P, k):
    """How much the game mesh's detail matters at each point: most on front and sides of thigh and knee."""
    v = np.arange(P.shape[1]) / (PANEL * k)
    x, y = np.abs(P[..., 0]), P[..., 1]
    under = step((y - (92 - 20 * step((x - 4) / 6))) / 6)            # the jacket opens in front
    return (0.05 + 0.95 * step((y - 46) / 8)) * (1 - 0.65 * step((v - 2.1) / 0.6)) * (1 - 0.85 * under)


def thinned(L, triangles):
    """The game mesh of both legs, thinned out in one piece so that nothing gapes: {(side, part): ((row, column) of its
    points, triangles)} on the finished grid."""
    k = FINE // 2
    net = sewn(k)
    P = [L[s][2][::2, ::2] for s in (1, -1)]
    R, C = P[0].shape[:2]
    m, f, (a, b, knee) = PANEL * k, UPPER * k, (q * k for q in CUTS)
    mask, fixed = np.zeros((R, C), np.int64), np.zeros((R, C), bool)
    mask[:, 0] |= 1
    mask[f:, -1] |= 1
    mask[:f + 1, -1] |= 8
    mask[0], mask[-1] = mask[0] | 2, mask[-1] | 4
    mask[a:knee + 1, 2 * m] |= 16
    mask[knee] |= 32
    mask[:a + 1, m] |= 64
    mask[a, m:2 * m + 1] |= 128
    mask[b, 2 * m:] |= 256
    ends = np.unique(np.round(np.linspace(0, 4 * m, 13))).astype(int)
    fixed[np.ix_([0, -1], np.r_[ends, m, 2 * m, 3 * m])] = fixed[f, [0, -1]] = True
    r, c = np.mgrid[:R, :C]
    V, rc = np.zeros((net.n, 3)), np.zeros((net.n, 2))
    bits, stay, w = np.zeros(net.n, np.int64), np.zeros(net.n, bool), np.zeros(net.n)
    tri = []
    for g, p, way in zip(net.grids, P, (1, -1)):
        V[g], rc[g] = p, np.stack([r, c * way], -1)
        np.bitwise_or.at(bits, g, mask)
        stay[g] |= fixed
        w[g] = worth(p, k)
        q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
        tri.append(np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    n = len(tri[0])
    T, left = thin.net(V, rc, C - 1, np.concatenate(tri), bits, stay, w, triangles, 1e-3)
    # no triangle has left its part: where it began tells which that is, and on which side of a seam it lies
    r0, c0 = (np.tile(q[:-1, :-1].ravel(), 2) for q in (r, c))
    part = np.where(r0 >= knee, "low", np.where(c0 < m, "front", np.where(r0 < np.where(c0 < 2 * m, a, b), "top", np.where(c0 < 2 * m, "front", "back"))))
    out = {}
    for i, s in enumerate((1, -1)):
        on = left[i * n:(i + 1) * n]
        q = np.abs(rc[T[i * n:(i + 1) * n]])
        q[..., 1] = np.where(q[..., 1] % (C - 1) == 0, (C - 1) * (c0[:, None] >= 2 * m), q[..., 1])
        for name in ("front", "back", "top", "low"):
            at, inv = np.unique(q[on & (part == name)].reshape(-1, 2), axis=0, return_inverse=True)
            out[s, name] = at * (FINE // k), inv.reshape(-1, 3)
    return out


def weights(q, s):
    """Bone weights as the leg inside has them, smoothed."""
    v = figure()[0][0]
    use = np.array([not any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist", "_fi_", "clavicle", "prop")) for b in BONES])
    m = (BODY_W[:, use].sum(1) > 0.98) & (v[:, 1] < 112) & (v[:, 0] * s > -1)
    d, i = cKDTree(v[m]).query(q, 60)
    w = np.exp(-(d ** 2 - d[:, :1] ** 2) / (2 * (2.0 + 0.3 * d[:, :1]) ** 2))
    W = (BODY_W[m][i] * w[..., None]).sum(1)
    other = [BONES.index(b) for b in BONES if b.startswith("bn_%s_" % ("r" if s > 0 else "l"))]
    W[:, BONES.index("body_root")] += W[:, other].sum(1)
    W[:, other] = 0
    # both halves meet in the middle: there they move with the hips
    mid = (1 - step(np.abs(q[:, 0]) / 3.2)) * step((q[:, 1] - 75) / 8)
    legs = [BONES.index(b) for b in BONES if b.startswith("bn_%s_" % ("l" if s > 0 else "r"))]
    W[:, BONES.index("body_root")] += W[:, legs].sum(1) * mid
    W[:, legs] *= (1 - mid)[:, None]
    W /= W.sum(1, keepdims=True)
    # Beside the fly the skin goes with the thigh almost alone, the cloth did so by a half only: with a raised leg the smallest build's
    # skin came out through cloth that had stayed with the hips. The fly itself stays with them.
    (much, y, reach), x, hips, thigh = THIGH, np.abs(q[:, 0]), BONES.index("body_root"), BONES.index("bn_%s_hip" % ("l" if s > 0 else "r"))
    k = much * step((x - 0.8) / 2.2) * (1 - step((x - 7) / 4)) * np.exp(-((q[:, 1] - y) / reach) ** 2) * step((-3 - q[:, 2]) / 4)
    W[:, thigh] += W[:, hips] * k
    W[:, hips] *= 1 - k
    return W
