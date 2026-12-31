"""What is sewn on the jacket and worn under it: lapels, collar, pockets, buttons, shirt, tie. Step 2.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure, laid on the
folded jacket. Outlines are given as seen from the front, the wearer's left side; the right side is its mirror.
"""
import threads  # before numpy
import pickle

import numpy as np

from body import WORK
from form import BREAK_Y, BUTTON_Y, EDGE_X, roll_x, swing
from stand import step
from surface import Fair, Skin, grid_normals, refine, spline, unit

LOW_BUTTON_Y = BUTTON_Y - 10.8

# ---------------------------------------------------------------- outlines (front view, left side)
GORGE = np.array([5.15, 140.6])            # gorge seam meets the roll line
NOTCH = np.array([9.2, 137.4])             # inner corner of the notch
POINT = np.array([13.0, 136.1])            # tip of the lapel
TIP2 = np.array([11.8, 140.1])             # tip of the collar
LAPEL_EDGE = np.array([(EDGE_X, BREAK_Y - 0.4), (-0.9, 111.6), (1.9, 115.6), (6.1, 122.3), (9.8, 129.2), tuple(POINT)])
COLLAR_FRONT = (12.0, 142.3)               # the collar's edge goes on from TIP2 over this point and then round the neck
COLLAR_EDGE = [(11.7, 145.9, -3.4), (11.0, 146.5, 0.6), (9.3, 146.3, 3.6), (6.2, 145.6, 5.8), (3.0, 145.1, 6.7), (0, 145.0, 7.0)]
# Side pocket flaps: front upper corner (cm round from the centre front, height), width, height, how far the mouth drops.
FLAP = 8.4, 91.6, 15.0, 5.3, 0.9
# Breast pocket: its lower corners, its height, and which share of its length goes down under the lapel.
WELT = (7.3, 125.8), (15.0, 127.6), 2.35, 0.24
# A white handkerchief in it, folded straight: its ends as shares of the pocket's length, how far it stands out. None: no such thing.
SQUARE = None
CUFF = 1.45                                # how far the shirt cuff comes out of the sleeve
# The front of the shirt: half width, how much wider it is at the top, how fast its upper edge falls to the sides, and how close
# it lies behind the jacket up there (None: as the chest does). One looks past it to the shoulder's skin if the lapel is narrow.
SHIRT = 11.2, 4.2, 0.55, None
# The shirt collar's band: how far it goes on down to the neck behind and at the sides, seen when a man leans forward. 0: not at all.
BAND_DEEP = 3.0
# Room between throat and shirt collar: at which angle round the neck, from the front, how many cm further out its fold stands.
OFF_NECK = [(8, 0), (26, 0.60), (75, 0.60), (105, 0.30), (140, 0)]
# The tie. Knot: height of its upper end, length; half widths and depths from there down. Blade: height of its upper end (inside
# the knot), half widths at these distances from there, how strongly dimple and pleats show, how far it sways from the middle.
KNOT = 144.9, 4.7, [1.80, 2.05, 1.98, 1.64, 1.42, 1.33], [1.15, 1.55, 1.65, 1.56, 1.44, 1.32]
BLADE = 141.2, [(0, 1.00), (1.0, 1.12), (2.2, 1.38), (4.5, 1.80), (9, 2.30), (16, 2.80), (24, 3.30), (33, 3.80)], 1.0, 0.25


def jacket_skin(d, side):
    """The folded jacket's body, refined, as something to lay cloth on (without the sleeves)."""
    J, X = d["jacket"], d["laid"]
    p, n = [], []
    for k in ("low", "front", "back"):
        for s in ((side,) if side else (1, -1)):
            g = refine(X[J.g[s][k]], 2)
            p.append(g.reshape(-1, 3))
            n.append(grid_normals(g, s).reshape(-1, 3))
    return Skin(np.concatenate(p), np.concatenate(n))


def lay_leaf(skin, crest, outer, nw, gap, roll, reach=1.3, pin_outer=1.0, rounds=12, lift=None, t_crest=None):
    """A leaf of cloth folded over at the crest and lying on the skin down to its outer edge.
    crest, outer: (n, 3); gap: distance from the skin; roll: extra height at the fold, gone after `reach` cm."""
    n = len(crest)
    w = np.linspace(0, 1, nw)[None, :, None]
    P = crest[:, None] * (1 - w) + outer[:, None] * w
    width = np.linalg.norm(outer - crest, axis=1)[:, None] * w[..., 0]
    g = gap + roll * np.exp(-(width / reach) ** 2)
    if lift is not None:
        g = g + lift
    weight = np.full(P.shape[:2], 0.6)
    weight[:, 0] = 40
    weight[:, -1] = 40 * pin_outer
    for r in range(rounds):
        q = P.reshape(-1, 3)
        h, m = skin.height(q)
        move = g.ravel() - h
        free = np.repeat(w[..., 0], n, 0).ravel()
        move = np.where(free < 0.35, np.maximum(move, 0), move)          # near the fold it may stand off
        d, near = skin.tree.query(q)
        d = q - skin.p[near]
        aside = np.linalg.norm(d - (d * skin.n[near]).sum(1)[:, None] * skin.n[near], axis=1)
        move *= 1 - step((aside - 0.35) / 0.6)                           # past the neck seam there is nothing to lie on
        Q = (q + m * move[:, None]).reshape(P.shape)
        Q[:, 0] = crest
        P = Fair(P, weight)(Q)
    return P


def to_centre(points, n=None, t=None):
    """Smooth curve through points that end at the centre back, level there: the other half is its mirror image."""
    p = np.asarray(points, float)
    d = spline(np.r_[p, p[-2::-1] * [-1, 1, 1]], 6001)[:3001]
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    t = np.linspace(0, 1, n) if t is None else np.asarray(t, float)
    return np.stack([np.interp(t * a[-1], a, d[:, i]) for i in range(3)], -1)


def crest_line(skin, hug=0.32):
    """The fold: up the roll line, then close along the shirt collar round the neck to the centre back."""
    y = np.linspace(BREAK_Y - 0.4, 143.0, 24)
    x = roll_x(y)
    x[0] = EDGE_X
    p = skin.drop(x, y)
    h, n = skin.height(p)
    rise = 0.35 + 0.55 * np.clip((y - BREAK_Y) / 9, 0, 1)
    p = p + n * rise[:, None]
    neck = np.array([(7.0, 145.9, -5.9), (7.75, 147.9, -2.6), (7.65, 148.8, 0.5), (6.3, 149.25, 3.2), (3.6, 149.4, 4.9), (0, 149.4, 5.5)])
    line = to_centre(np.r_[p[::3], neck], 241)
    shirt = refine(shirt_collar(1), 3)
    shirt = Skin(shirt, grid_normals(shirt, 1 if (grid_normals(shirt)[..., 0] * shirt[..., 0]).mean() > 0 else -1))
    for _ in range(3):
        h, n = shirt.height(line)
        line = line + n * ((hug - h) * step((line[:, 1] - 140.6) / 3.6))[:, None] * [1, 0, 1]
    line[-1, 0] = 0
    return to_centre(line[::6], 241)


def lapel_and_collar(d, s):
    """Grids of one lapel and one half of the collar; s = +1 left (on top), -1 right."""
    skin = jacket_skin(d, s)
    m = np.array([s, 1.0, 1.0])
    base = Skin(skin.p * m, skin.n * m)                                   # work on the left side in every case
    line = crest_line(base)
    fine = to_centre(line[::4], 1201)
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    ig = np.argmin(np.linalg.norm(fine[:800, :2] - GORGE, axis=1))        # where collar and lapel part
    G = fine[ig]
    on = lambda xy, gap: base.press(base.drop(*np.asarray(xy, float).reshape(-1, 2).T), gap)
    gap = 0.42
    # lapel: rows from the break to the gorge
    nr, nw = 61, 21
    t = np.linspace(0, 1, nr)
    edge = spline(LAPEL_EDGE, t=t)
    crest = spline(fine[:ig + 1:8], t=t)
    outer = on(edge, gap)
    top2 = spline([G[:2], NOTCH], 9)[:, :2]
    k = np.linalg.norm(NOTCH - G[:2]) / (np.linalg.norm(NOTCH - G[:2]) + np.linalg.norm(POINT - NOTCH))
    lap = lay_leaf(base, crest, outer, nw, gap, 0.42)
    if s < 0:                                                             # the right one dives under the left near the button
        f = np.clip(1 - t / 0.30, 0, 1)[:, None, None]
        lap += -0.55 * f * base.height(lap.reshape(-1, 3))[1].reshape(lap.shape)
    # the top row follows gorge seam and notch
    w = np.linspace(0, 1, nw)
    seam2 = np.stack([np.interp(w, [0, k, 1], [G[i], NOTCH[i], POINT[i]]) for i in (0, 1)], -1)
    row = on(seam2, gap)
    row[0] = G
    h = np.exp(-(np.linalg.norm(row - G, axis=1) / 1.3) ** 2)
    row += base.height(row)[1] * (0.45 * h)[:, None]
    row[0] = G
    lap = blend_row(lap, -1, row, 14)
    # collar: rows from the gorge to the centre back, laid a little past it so that the halves meet without a crease
    nc, past = 57, 14
    tc = np.linspace(0, 1, nc)
    crest = to_centre(np.r_[fine[ig:-6:8], fine[-1:]], t=tc)
    front = on([TIP2, COLLAR_FRONT], gap)
    side = base.press(np.array(COLLAR_EDGE), gap)
    side[-1, 0] = 0
    outer = to_centre(np.r_[front, side], t=tc)
    outer[1:] = base.press(outer[1:], gap)
    outer[-1, 0] = 0
    wrap = lambda a: np.r_[a, a[-2:-2 - past:-1] * [-1, 1, 1]]
    both = Skin(np.r_[base.p, base.p * [-1, 1, 1]], np.r_[base.n, base.n * [-1, 1, 1]])
    col = lay_leaf(both, wrap(crest), wrap(outer), nw, gap, 0.5, reach=1.6)
    out = grid_normals(col, 1 if (grid_normals(col)[:nc, :, 0]).mean() > 0 else -1)
    col += out * (0.17 * step(np.r_[tc, tc[-2:-2 - past:-1]] / 0.3)[:, None] * np.sin(np.pi * w ** 0.7))[..., None]      # soft, not ironed flat
    col = col[:nc]
    row2 = np.stack([np.interp(w, [0, k, 1], [G[i], NOTCH[i], TIP2[i]]) for i in (0, 1)], -1)
    r2 = on(row2, gap)
    r2 += base.height(r2)[1] * (0.45 * np.exp(-(np.linalg.norm(r2 - G, axis=1) / 1.3) ** 2))[:, None]
    r2[w <= k + 1e-9] = np.stack([np.interp(w[w <= k + 1e-9], w, row[:, i]) for i in range(3)], -1)
    r2[0] = G
    col = blend_row(col, 0, r2, 12)
    col[-1, :, 0] = 0
    return lap * m, col * m


def blend_row(P, i, row, reach):
    """Bend a grid so that its first or last row becomes `row`, fading out over `reach` rows."""
    P = P.copy()
    d = row - P[i]
    r = np.arange(len(P))
    r = r if i == 0 else r[::-1]
    f = np.clip(1 - r / reach, 0, 1)
    f = f * f * (3 - 2 * f)
    return P + f[:, None, None] * d[None]


# ---------------------------------------------------------------- pockets and buttons
def at_arc(d, s, y, a):
    """Points on the jacket at height y, a centimetres round from the centre front, and the way round."""
    low = d["laid"][d["jacket"].g[s]["low"]]
    g = refine(low, 2)
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float))
    out = np.empty(y.shape + (3,))
    for i in np.ndindex(y.shape):
        row = np.array([[np.interp(y[i], g[:, j, 1], g[:, j, k]) for k in (0, 2)] for j in range(0, g.shape[1], 2)])
        x = row[:, 0] * s
        j0 = np.argmax(x > 0.0)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))]
        c = np.interp(0.0, x[j0 - 1:j0 + 1], t[j0 - 1:j0 + 1]) if j0 else t[0] - np.abs(x[0])
        q = np.array([np.interp(c + a[i], t, row[:, k]) for k in (0, 1)])
        out[i] = q[0], y[i], q[1]
    return out


def flap(d, s, skin):
    """Side pocket flap: rows downwards from the pocket mouth, columns towards the back."""
    nr, nc = 15, 41
    u, v = np.linspace(0, 1, nc), np.linspace(0, 1, nr)
    a0, y0, wide, high, drop = FLAP
    U, V = np.meshgrid(u, v)
    # rounded lower corners: the sides draw in towards the lower edge
    r1, r2 = 2.2, 1.5
    low = V * high
    ins = lambda r: np.where(low > high - r, r - np.sqrt(np.clip(r * r - (low - high + r) ** 2, 0, None)), 0)
    A = a0 + ins(r1) + U * (wide + 0.4 * V - ins(r1) - ins(r2))
    Y = y0 - drop * (A - a0) / wide - low
    P = at_arc(d, s, Y, A)
    lift = 0.42 + 0.03 * V + 0.10 * V ** 2 * (np.abs(2 * U - 1) ** 3)
    h, n = skin.height(P.reshape(-1, 3))
    return P + n.reshape(P.shape) * lift[..., None]


def welt(d, skin):
    """Breast pocket on the wearer's left: rows downwards, columns towards the arm."""
    nr, nc = 9, 33
    U, V = np.meshgrid(np.linspace(0, 1, nc), np.linspace(0, 1, nr))
    P, n = on_pocket(skin, U, WELT[2] * (1 - V))
    lift = (0.27 + 0.07 * (1 - V)) * (0.25 + 0.75 * step(U / WELT[3]) if WELT[3] else 1)
    return P + n * lift[..., None]


def on_pocket(skin, along, up):
    """Points of the chest and the way out from them, given as shares along the breast pocket and cm above its lower edge."""
    a, b = np.array(WELT[0]), np.array(WELT[1])
    q = a + (b - a) * along[..., None] + np.array([0.12, 1.0]) * up[..., None]
    P = skin.drop(q[..., 0].ravel(), q[..., 1].ravel())
    return P.reshape(q.shape[:-1] + (3,)), skin.height(P)[1].reshape(q.shape[:-1] + (3,))


def square(skin, deep=0.6):
    """The handkerchief: a band of folded linen, rows downwards; its lower part, `deep` cm, is inside the pocket."""
    U, V = np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 13))
    a, b, out = SQUARE
    P, n = on_pocket(skin, a + (b - a) * U, WELT[2] + out - (out + deep) * V)
    above = step((out + 0.2 - (out + deep) * V) / 0.5)                    # thicker where the welt no longer presses it flat
    return P + n * (0.08 + 0.26 * above)[..., None]


def button(centre, normal, r, thick, rings=9, spokes=33):
    """A sew-through button: grid of (ring, spoke); a raised rim round a shallow dish."""
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    a = np.cross([0, 1.0, 0], n)
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    t = np.linspace(0, 2 * np.pi, spokes)
    q = np.r_[0, 0.35, 0.6, 0.72, 0.82, 0.90, 0.97, 1.0, 1.0][:rings]
    h = np.r_[0.72, 0.72, 0.76, 0.90, 1.0, 0.97, 0.78, 0.5, 0.0][:rings] * thick
    return np.asarray(centre) + (q[:, None, None] * r) * (np.cos(t)[None, :, None] * a + np.sin(t)[None, :, None] * b) + h[:, None, None] * n


# ---------------------------------------------------------------- shirt and tie
def shirt_depth(x, y):
    """Depth of the shirt front, from the chest under it."""
    f = np.interp(y, [104, 108, 112, 118, 124, 130, 136, 139, 142, 145, 147], [-13.6, -14.8, -15.8, -16.1, -15.6, -14.7, -13.2, -12.3, -11.4, -10.9, -10.8])
    k = np.interp(y, [104, 118, 130, 136, 142, 147], [0.018, 0.013, 0.012, 0.020, 0.050, 0.10])
    return f + k * np.asarray(x) ** 2


def shirt_front(d):
    """The front of the shirt, wide enough to vanish under the jacket on both sides."""
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    u, v = np.meshgrid(np.linspace(-1, 1, 97), np.linspace(0, 1, 118))
    X = u * (SHIRT[0] + SHIRT[1] * step((v * 39 - 22) / 9))
    Y = 106.0 + v * (39 - SHIRT[2] * np.clip(np.abs(X) - 7, 0, None))
    Z = gaussian_filter1d(shirt_depth(X, Y), 5, axis=0, mode="nearest")
    # long soft folds hanging from the collar points towards the waist
    for x0, y0, x1, y1, w, h in ((3.6, 137, 1.6, 114, 0.9, 0.20), (5.4, 139, 4.4, 118, 1.0, 0.24), (-3.3, 137, -1.2, 113, 0.9, 0.20), (-5.6, 139, -4.0, 119, 1.0, 0.22), (7.0, 137, 6.6, 120, 1.1, 0.2), (-6.9, 137, -6.4, 121, 1.1, 0.2)):
        t = np.clip((y0 - Y) / (y0 - y1), 0, 1)
        c = x0 + (x1 - x0) * t
        Z -= h * np.sin(np.pi * t) ** 0.7 * np.exp(-((X - c) / w) ** 2)
    over = np.minimum(Z, skin_depth(X, Y) - 0.6)                         # in front of the skin
    Z = np.where(np.abs(X) > 4.5, Z + gaussian_filter(over - Z, 2.0), Z)
    need = np.zeros_like(Z)                                              # and behind the jacket
    for s in (1, -1):
        skin = jacket_skin(d, s)
        on = (X * s > roll_x(Y) + 0.8) & (X * s > 0)
        q = skin.drop(X[on], Y[on])
        need[on] = np.maximum(q[:, 2] + 0.65 + 0.5 * step((np.abs(X[on]) - 9) / 4) - Z[on], 0)
        if SHIRT[3]:
            Z[on] += np.minimum(q[:, 2] + SHIRT[3] - Z[on], 0) * step((np.abs(X[on]) - 8) / 4) * step((Y[on] - 130) / 6)
    for _ in range(30):
        need = np.maximum(gaussian_filter(need, 1.5), need * (np.abs(X) > roll_x(Y) + 0.8))
    return np.stack([X, Y, Z + gaussian_filter(need, 1.5)], -1)


def skin_depth(X, Y):
    """Depth of chest and neck, as the game shrinks them under clothes, seen from the front."""
    from body import ROOT
    from gamefiles import read_mesh
    from occlusion import cast
    from stand import BODY, BODY_W, HEAD, HEAD_AT, matrices, posed
    p = BODY.p + sum(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_shrink_%s.mesh" % k)[0].p - BODY.p for k in ("arms", "chest", "belly"))
    V, T = np.r_[posed(p, BODY_W, matrices()), HEAD.p + HEAD_AT], np.r_[BODY.tri, HEAD.tri + len(p)]
    q = np.stack([X.ravel(), Y.ravel(), np.full(X.size, -25.0)], 1)
    z = -25.0 + cast(q, np.tile([0, 0, 1.0], (X.size, 1)), V, T, 40.0)
    return np.where(z < 5, z, 5.0).reshape(X.shape)


CREST = [(0.65, 145.3, -10.9), (3.1, 146.5, -9.4), (5.5, 148.2, -6.3), (6.45, 149.4, -2.9), (5.4, 150.3, 0.6), (2.9, 150.8, 2.5), (0, 150.9, 3.1)]
FALL = [(4.95, 137.8, -12.75), (6.6, 140.9, -10.6), (7.2, 144.0, -7.6), (7.35, 146.4, -2.9), (6.4, 147.3, 1.6), (3.4, 147.5, 3.8), (0, 147.5, 4.4)]


def off_neck(P, much, ring=OFF_NECK):
    """Points further off the neck, first of all the shirt collar's: with a lowered or turned head the throat came out over its fold in a
    ragged line. So much room as here vanilla's waistcoat 02 has all round."""
    way = P * [1, 0, 1] - [0, 0, -3.5]
    return P + unit(way) * (np.interp(np.degrees(np.arctan2(np.abs(way[..., 0]), -way[..., 2])), *zip(*ring)) * much)[..., None]


def shirt_collar(s):
    """One half of the fold-down collar: rows from the front edge to the centre back, columns from fold to edge."""
    nr, nw = 49, 15
    c, f = to_centre(CREST, nr), to_centre(FALL, nr)
    w = np.linspace(0, 1, nw)[:, None]
    P = np.empty((nr, nw, 3))
    for i in range(nr):
        d = f[i] - c[i]
        out = np.array([d[0], 0, d[2]])
        t = i / (nr - 1)
        P[i] = c[i] + d * w + np.outer(np.sin(np.pi * w[:, 0] ** 0.75) * (0.42 - 0.10 * t), out / (np.linalg.norm(out) + 1e-9)) + np.outer(np.sin(np.pi * w[:, 0] ** 0.6) * 0.14, (0, 1, 0))
    return off_neck(P * [s, 1, 1], 1 - step(w[:, 0] / 0.7))          # its outer part stays: there the jacket's collar lies on it


def stand_band():
    """Neck band inside the collar, all round: rows upwards, columns from the left front round the back. Its upper line goes with the fold,
    its lower one a little inwards: on fat bodies the inner edge of the jacket's collar came through."""
    lo = [(0, 142.8, -10.9), (3.6, 143.9, -9.6), (6.6, 145.9, -5.9), (7.3, 146.9, -2.8), (6.2, 147.4, 0.9), (3.4, 147.5, 3.2), (0, 147.5, 3.9)]
    hi = [(0, 145.0, -10.9), (3.2, 146.4, -9.2), (5.6, 148.2, -6.0), (6.5, 149.3, -2.9), (5.4, 150.2, 0.6), (2.9, 150.6, 2.4), (0, 150.7, 2.95)]
    n = 41
    a, b = to_centre(lo, n), to_centre(hi, n)
    w = np.linspace(0, 1, 9)[:, None, None]
    P = a[None] * (1 - w) + b[None] * w
    if BAND_DEEP:
        deep = 0.3 + (BAND_DEEP - 0.3) * step((a[:, 2:] + 8) / 5)
        foot = a + unit([0, 0, -3.5] - a * [1, 0, 1]) * 0.45 * deep - [0, 1, 0] * deep
        P = np.concatenate([foot * (1 - w[:-1]) + a * w[:-1], P + [0, 0.2, 0] * w])      # up to the fold, or a gap shows there
    P = np.concatenate([P, P[:, -2::-1] * [-1, 1, 1]], 1)
    return off_neck(P, np.r_[np.full(len(P) - 9, -0.5), np.linspace(-0.5, 1, 9)][:, None])


def trouser_legs(d):
    """Both legs between jacket and body: their folds may come near neither."""
    import trousers
    from form import triangles
    from occlusion import cast
    from stand import matrices
    from suit_drape import FLEX, body_under
    J, X = d["jacket"], d["laid"]
    T = triangles(J.quads(("low", "front", "back")))

    def room(P, n, gap=0.55, deep=5.0):
        """How far each point may go outwards until it comes near the jacket."""
        far = cast((P - n * deep).reshape(-1, 3), n.reshape(-1, 3), X, T, 9.0).reshape(P.shape[:2]) - deep
        return np.where(far > 9, 9.0, np.maximum(far - gap, 0.05))

    V, B, arm = body_under(matrices(**FLEX), ("arms", "chest", "belly", "legs"))

    def depth(P, n, gap=0.7):
        """And inwards, until it comes near the skin."""
        far = cast(P.reshape(-1, 3), -n.reshape(-1, 3), V, B[arm < 0.3], 9.0).reshape(P.shape[:2])
        return np.where(far > 9, 9.0, np.maximum(far - gap, 0.05))
    return {t: L for t, L in zip("lr", trousers.legs(room, depth).values())}


def tie_blade():
    """The hanging blade: rows downwards from the knot, columns across."""
    nr, nc = 97, 33
    v, u = np.linspace(0, 1, nr), np.linspace(-1, 1, nc)
    top, wide, drape, swings = BLADE
    y = top - 34.0 * v
    dist = top - y
    half = np.interp(dist, *zip(*wide))
    from scipy.ndimage import gaussian_filter1d
    half = gaussian_filter1d(half, 4, mode="nearest")
    sway = swings * np.sin(dist / 33 * np.pi) - 0.2 * swings           # it never hangs dead straight
    X = sway[:, None] + half[:, None] * u[None]
    Y = np.repeat(y[:, None], nc, 1)
    Z = np.interp(y, *zip(*[(BREAK_Y - 3.5, -14.6), (BREAK_Y + 0.5, -16.0), (BREAK_Y + 4, -17.0), (119, -17.15), (125, -16.65), (131, -15.75), (136, -14.75)]
                           + [(h + (top - 141.2), z) for h, z in ((138.4, -14.15), (139.6, -13.70), (140.4, -13.30), (141.2, -12.80))]))
    Z = gaussian_filter1d(Z, 3, mode="nearest")[:, None] + 0.028 * X ** 2      # its upper end is inside the knot
    e = np.clip((np.abs(u) - 0.82) / 0.18, 0, 1)
    Z = Z + 0.22 * e ** 2                                                # folded edges
    dim = np.exp(-(dist / 6.5) ** 1.5) * 0.62 * drape
    Z = Z + dim[:, None] * np.exp(-((X - sway[:, None] - 0.05) / (0.34 + 0.05 * dist[:, None])) ** 2)      # the dimple
    for k, amp, spread in ((0.52, 0.20, 0.16), (-0.55, 0.17, 0.15)):   # pleats running out of the knot
        Z -= drape * amp * step((dist[:, None] - 0.5) / 1.8) * np.exp(-(dist[:, None] / 8.5) ** 1.6) * np.exp(-((u[None] - k) / spread) ** 2)
    return np.stack([X, Y, Z], -1)


def tie_knot():
    """Four-in-hand: rows downwards, columns from the wearer's right round the front to the left."""
    nr, nc = 41, 49
    v, u = np.linspace(0, 1, nr), np.linspace(-1, 1, nc)
    top, long, half, deep = KNOT
    y = top - long * v
    half = np.interp(v, [0, 0.12, 0.35, 0.7, 0.92, 1], half)
    deep = np.interp(v, [0, 0.12, 0.4, 0.75, 0.92, 1], deep)
    from scipy.ndimage import gaussian_filter1d
    half, deep = gaussian_filter1d(half, 2.5, mode="nearest"), gaussian_filter1d(deep, 2.5, mode="nearest")
    a = u * np.pi / 2 * 1.12
    n = 2.5
    X = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / n) * half[:, None]
    D = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / n) * deep[:, None]
    zc = np.interp(v, [0, 0.5, 1], [-11.2, -11.85, -12.6])
    P = np.stack([X + 0.10 * (v[:, None] - 0.4), np.repeat(y[:, None], nc, 1) + 0.10 * X, zc[:, None] - D], -1)
    # the wrap: one long crease from the upper left to the lower right, a short one beside it
    nrm = np.stack([X / half[:, None] ** 2, 0 * X, -D / deep[:, None] ** 2], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-9
    V, U = np.meshgrid(v, u, indexing="ij")
    c1 = np.exp(-((V - (0.62 + 0.22 * U)) / 0.045) ** 2) * np.exp(-((U - 0.15) / 0.75) ** 4)
    c2 = np.exp(-((V - (0.33 - 0.16 * U)) / 0.05) ** 2) * np.clip((U + 0.1) * 1.5, 0, 1) * 0.7
    c3 = np.exp(-((U + 0.05 - 0.25 * (V - 1)) / 0.13) ** 2) * np.clip((V - 0.66) / 0.34, 0, 1) ** 1.2 * 2.4      # the dimple starts in the knot
    P = P - nrm * (0.13 * c1 + 0.11 * c2 + 0.16 * c3)[..., None]
    # turned in above and below, so that it is not a hollow tube

    def turn(ring, up, steps):
        c = np.array([ring[:, 0].mean(), ring[:, 1].mean(), ring[:, 2].max()])
        return [c + (ring - c) * [a, 1, b] + [0, up * h, 0] for a, b, h in steps]
    S = [(0.97, 0.94, 0.07), (0.90, 0.80, 0.11), (0.78, 0.55, 0.08), (0.62, 0.25, 0.0)]
    return np.concatenate([np.array(turn(P[0], 1, S[::-1])), P, np.array(turn(P[-1], -1, S))])


def cuff(d, s, out=CUFF, inside=3.2, less=0.85, room=0.40, wall=0.36):
    """Shirt cuff: rows towards the hand, columns round the wrist; sits inside the sleeve's end.
    room: at least so far off the wrist and the ball of the thumb; wall: at least so far inside the sleeve."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    from occlusion import cast
    from stand import figure
    from suit_drape import FLEX
    S = d["sleeves"][s][::3, ::3]
    end = S[-1]
    c = end.mean(0)
    ax = S[-1].mean(0) - S[-9].mean(0)
    ax /= np.linalg.norm(ax)
    e = end - c
    e -= np.outer(e @ ax, ax)
    r = np.linalg.norm(e, axis=1, keepdims=True)
    u = e / r
    t = np.linspace(-inside, out, 15)
    ring = (0.30 * r.mean() + 0.70 * r - less)[None] * (1 - 0.10 * np.clip(-t / inside, 0, 1) - 0.04 * (t < -0.2))[:, None, None]
    off = ((end - c) @ ax * 0.6)[:, None]
    # the hand widens towards the thumb
    V, T = figure(**FLEX)[0]
    q = c + u[None] * 12 + (t[:, None] + np.linspace(0, 1.2, 5)[:, None, None] + off[None, :, 0])[..., None] * ax      # a little further than the cuff reaches
    skin = 12 - cast(q.reshape(-1, 3), np.broadcast_to(-u, q.shape).reshape(-1, 3), V, T, 12.0).reshape(q.shape[:-1]).max(0)
    skin = gaussian_filter1d(maximum_filter1d(skin.max(0), 5, mode="wrap"), 1.5, mode="wrap")
    ring = np.maximum(ring, skin[None, :, None] + room)
    ring = np.where(t[:, None, None] < 0.2, np.minimum(ring, r[None] - wall), ring)
    ring = gaussian_filter1d(ring, 1.0, axis=0, mode="nearest")
    P = c + ring * u[None] + (t[:, None] + off[None, :, 0])[..., None] * ax
    return np.concatenate([P, P[:, :1]], 1)


if __name__ == "__main__":
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    parts = {}
    for s, n in ((1, "l"), (-1, "r")):
        parts["lapel_" + n], parts["collar_" + n] = lapel_and_collar(d, s)
        sk = jacket_skin(d, s)
        parts["flap_" + n] = flap(d, s, sk)
        parts["shirt_collar_" + n] = shirt_collar(s)
        parts["cuff_" + n] = cuff(d, s)
        if s > 0:
            parts["welt"] = welt(d, sk)
            if SQUARE:
                parts["square"] = square(sk)
        # the upper button is closed and lies on the left front; the lower one shows on the right front
        y = BUTTON_Y if s > 0 else LOW_BUTTON_Y
        c = sk.drop(np.array([s * swing(y)]), np.array([y]))
        h, m = sk.height(c)
        parts["button_%d" % (0 if s > 0 else 1)] = button(c[0] + m[0] * 0.10, m[0], 1.0, 0.36)
    middle = (parts["collar_l"][-1] + parts["collar_r"][-1]) / 2             # the two halves of the collar are one piece of cloth
    parts["collar_l"], parts["collar_r"] = (blend_row(parts["collar_" + n], -1, middle, 14) for n in "lr")
    k = np.linalg.norm(NOTCH - GORGE) / (np.linalg.norm(NOTCH - GORGE) + np.linalg.norm(POINT - NOTCH))
    parts["marks"] = (tuple(GORGE), float(k), tuple(POINT))
    parts["shirt_front"], parts["stand"] = shirt_front(d), stand_band()
    parts["tie_blade"], parts["tie_knot"] = tie_blade(), tie_knot()
    for tag, leg in trouser_legs(d).items():
        parts["trousers_" + tag] = leg
    pickle.dump(parts, open(WORK + "/parts.pkl", "wb"))
