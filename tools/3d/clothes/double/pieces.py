"""The double-breasted suit's cloth and parts as finished pieces. Its closed front is two layers deep: the right front and its lapel go in under the
left one, sink there and are left out where nobody can see them. Step 3."""
import numpy as np
from scipy.ndimage import distance_transform_edt

from form import BUTTONS, covered
from garment import common
from suit_parts import flap_row

FRONT = np.array([0, 4, 8, 12, 16, 20, 24, 29, 34])                  # columns of the fronts: as far apart as on the other suits
CALM = "lapel", "collar", "flap", "welt", "button"                   # what lies on the cloth keeps it calm underneath
DEEP, FROM, OVER = 0.85, 0.3, 2.8                                    # under the left front the right one sinks so deep: from so many cm inside its border, all of it after so many
HIDDEN = 3.1                                                         # and so far inside it is left out
NEAR = 5                                                             # lines of a facing between the roll and the front
_t = np.linspace(0, 1, 101)
FLAP_LINES = tuple(np.interp((0, 0.36, 0.70, 0.88, 0.97), flap_row(_t), _t))      # a flap's own lines, given as shares of its height; the last three go round its corner

common(globals(), FRONT=FRONT, FLAP_LINES=FLAP_LINES, SIDE=np.array([34, 40, 47, 54]), FACING=(0, 5, 10), TROUSER_TRIANGLES=2080, OVER_SKIN=None, LAP=0.30, lines=[
    ('    if "button_1" in parts:\n        parts = dict(parts, button_1=parts["button_1"] - np.array([ASIDE, 0, 0]))\n', ""),
    ('on_top = [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r", "flap_l", "flap_r", "welt", "button_0", "button_1", "square") if k in parts]',
     "on_top = [v for k, v in parts.items() if k.startswith(CALM)]"),
    ("    on_top.append(X[edge[np.abs(X[edge[:, 0], 1] - LOW_BUTTON_Y).argmin(), :5]])      # so does the open buttonhole\n", ""),
    ("    S = folds.round_the_body(J, X)\n", "    S = folds.places(J, X)\n"),
    (("        at = refine(S[g][..., None], K)[..., 0]\n", "        depth = 0.42 if s > 0 else 0.36\n"),
     "        at = np.concatenate([refine(S[s][g], K), P[..., 1:2]], -1)\n        big, small = folds.trunk(at, folds.calm(P, on_top))\n"),
    # the left front's edge goes down into the right one: when he bends, one saw in between the two from the side
    ("        depth = 0.42 if s > 0 else 0.36\n", "        depth = dict(r0=0.42, c0=1.15) if s > 0 else 0.36\n"),
    (("    q = np.stack([refine(S[g][..., None], K)[..., 0], P[..., 1]], -1)\n", "    Q, m, use, r0, c0, mesh = folded(P, n, big, small, flip, (\"r0\",), 0.40)\n"),
     # each half by itself: in the seam the places jump from his one side to the other, and on what lay between the two the fronts' folds stood as thorns
     "    q = [refine(S[s][g[:, c]], K) for s, c in ((1, slice(h.nb + 1)), (-1, slice(h.nb, None)))]\n"
     "    q = np.concatenate([np.concatenate([q[0], q[1][:, 1:]], 1), P[..., 1:2]], -1)\n"
     "    big, small = folds.trunk(q, folds.calm(P, on_top))\n"),
    ("    half = np.r_[nf - FRONT[::-1], 33, 40]\n    C = lines(half * K, (80 - half) * K)\n", "    half = np.r_[nf - FRONT[::-1], nf + 7, nf + 14]\n    C = lines(half * K, (2 * h.nb - half) * K)\n"),
    ("        t = np.clip(np.arange(len(L)) / 34.0, 0, 1)[:, None, None]   # its lower end sinks into the front edge\n        L = L + np.array([0, 0, 1.2]) * (1 - t) ** 2\n", ""),
    ("    for i in (0, 1):\n        P = parts[\"button_%d\" % i]\n", "    for i in range(6):\n        P = parts[\"button_%d\" % i]\n"),
    ("np.linspace(0, 32, 17), side=1, disc=n0", "np.linspace(0, 32, 17), side=-1 if i == 5 else 1, disc=n0"),
    ("np.linspace(0, nr - 1, 11), np.array([0, 0.11, 0.22, 0.32, 0.41, 0.5, 0.59, 0.68, 0.78, 0.89, 1]) * (nw - 1)",
     "np.linspace(0, nr - 1, 8), np.array([0, 0.12, 0.24, 0.35, 0.43, 0.5, 0.57, 0.65, 0.76, 0.88, 1]) * (nw - 1)"),
    ("lines(np.r_[0, 0.025, 0.065, 0.12, 0.20, 0.32, 0.45, 0.58, 0.70, 0.81, 0.90, 1] * (nr - 1))", "lines(np.r_[0, 0.04, 0.10, 0.18, 0.29, 0.43, 0.57, 0.71, 0.85, 1] * (nr - 1))"),
    ("    if FACING:                                                       # only now: the right front has just been pushed back under the left one\n        out += [facing(p) for p in out if p.name.startswith(\"front\")]\n",
     "    out += [facing(p) for p in out if p.name.startswith('front')]\n")])
_build, _closed = build, closed                                      # noqa: F821


def build(d, parts):
    from suit_parts import jacket_skin
    parts = dict(parts)
    for k, s in (("collar_l", 1), ("collar_r", -1)):
        parts[k] = settled(parts[k], jacket_skin(d, s))
    pieces = _build(d, parts)
    by = {p.name: p for p in pieces}
    grow(by["lapel_l"], by["front_l"])
    give_way(by["shirt_front"], by["tie_blade"])
    turned_up(by["front_l"])
    rounded(pieces)
    for k in ("front_l", "front_r"):                                 # where no flap, lapel or button presses on it, for the painter
        by[k].bare = folds.calm(np.nan_to_num(by[k].P), [v for n, v in parts.items() if n.startswith(CALM)])      # noqa: F821
    return pieces


def rounded(pieces, wide=0.85, near=1.0, far=3.2):
    """The end of the shoulder, round as the wadding in a sleeve's head makes it: pad and cloth alone met there in a corner like a box's. Jacket and
    sleeve take the mean of all cloth within `wide` cm, and so stay together at the seam."""
    for s, tag in ((1, "l"), (-1, "r")):
        some = [next(p for p in pieces if p.name == k) for k in ("front_" + tag, "back", "sleeve_" + tag)]
        seam, most = some[-1].P[0].copy(), 0
        for sheets in ([(p.P, p.n) for p in some], [p.mesh[:2] for p in some]):      # the fine cloth, and the calmer one that the game mesh follows
            at, V, N, A = [], [], [], []
            for Q, n in sheets:
                i = np.where(np.isfinite(Q).all(-1) & np.isfinite(n).all(-1) & (Q[..., 0] * s > 14) & (Q[..., 1] > 134))
                area = np.linalg.norm(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)), axis=-1)
                at, V, N, A = at + [i], V + [Q[i][::2]], N + [n[i][::2]], A + [np.nan_to_num(area[i][::2])]
            V, N, A = (np.concatenate(a) for a in (V, N, A))
            for (Q, n), i in zip(sheets, at):
                off = np.linalg.norm(Q[i][:, None] - seam[None], axis=-1).min(1)
                k = (1 - step((off - near) / (far - near))) * step((Q[i][:, 1] - 136) / 4)      # noqa: F821
                i, k = tuple(a[k > 0] for a in i), k[k > 0, None]
                w = np.exp(-0.5 * (np.linalg.norm(Q[i][:, None] - V[None], axis=-1) / wide) ** 2) * A
                w /= w.sum(1, keepdims=True)
                move = (w @ V - Q[i]) * k
                Q[i] += move
                n[i] = unit(n[i] + (unit(w @ N) - n[i]) * k)         # noqa: F821
                most = max(most, np.linalg.norm(move, axis=1).max())
        print("the end of the shoulder is rounded by up to %.2f cm" % most)


def turned_up(p, high=2.3, deep=0.6, start=5.0):
    """The hem of the left front is turned up on the inside as far as the lining starts. Looking in below the near side of a stout man's skirt one
    saw the far corner from behind, and the background through it. It costs no points: the last line of the turned edge lies higher up."""
    k = p.r0 + int(np.argmin(np.abs(p.P[p.r0:p.r0 + 60, p.c0, 1] - p.P[p.r0, p.c0, 1] - high)))
    for Q, n in ((p.P, p.n), p.mesh):
        inward = -n[k, np.maximum(np.arange(Q.shape[1]), p.c0)]
        w = step((start - Q[k, :, 0]) / 2.5)                         # noqa: F821
        w[:p.c0] = np.clip(np.arange(p.c0) / 2, 0, 1)                # the edge of the front keeps its own foot
        for row, f in ((0, 1.0), (1, 0.5)):
            to = Q[2] * (1 - f) + (Q[k] + inward * deep) * f
            Q[row] += (to - Q[row]) * w[:, None]
            m = n[row] + (inward - n[row]) * w[:, None]
            n[row] = m / np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-9)


def moored(facing, lapel, collar, shirt, deep=0.45, behind=0.13):
    """A facing's two long borders, now that all the rest lies where it stays. The near one lies close behind the inner wall of the roll, halfway down
    it, along the lapel and on along the collar to the side of the neck; the far one goes down into the shirt. Where they ended short of it, one saw
    the background through the slits, past the lapel from the side or under a raised arm. In gamemesh.py they go with roll and shirt. From the gorge
    on up it lies behind the wall's lower end: higher up it came out before the wall, black against it."""
    P, half = facing.P, lapel.c0 // 2
    down = [0.5 * step((q.P[:, half, 1] - 137.5) / 2.5)[:, None] for q in (lapel, collar)]      # noqa: F821
    wall = [q.P[:, half] * (1 - f) + q.P[:, 0] * f - q.n[:, half] * behind for q, f in zip((lapel, collar), down)]
    there = lapel.use[:, half], collar.use[:, half] & (collar.P[:, half, 0] * facing.side > 0) & (collar.P[:, half, 2] < -1)
    wall = np.concatenate([w[u] for w, u in zip(wall, there)])
    wall, y = wall[np.argsort(wall[:, 1])], P[:, NEAR, 1]
    near = np.stack([np.interp(y, wall[:, 1], w) for w in wall.T], 1)
    k = step((y - wall[0, 1] - 1) / 2)[:, None]                      # noqa: F821
    near = P[:, NEAR] + (near - P[:, NEAR]) * k
    f = (np.arange(NEAR) / NEAR)[None, :, None]
    P[:, :NEAR] = near[:, None] * (1 - f) + P[:, NEAR][:, None] * f
    # its rows are those of the roll, or the long straight pieces of the one leave the other; further up round the neck every second one
    rows = [q.P[i, half, 1][u[i]] for q, u in zip((lapel, collar), there) for i in [np.unique(q.r.round().astype(int))]]
    up = np.sort(rows[1])
    rows = np.sort(np.concatenate([rows[0], up[up < 143], up[up >= 143][::2]]))
    rows = rows[np.r_[True, np.diff(rows) > 0.9] & (rows > y[0] + 1.5) & (rows < y[-1] - 1.0)]
    low = facing.r[(facing.r > 4) & (y[facing.r.astype(int)] < rows[0] - 1.5)][::2]
    facing.r = np.r_[0, low, np.interp(rows, y, np.arange(len(y))), len(P) - 1]

    v, t = triangles_of(shirt)                                       # noqa: F821
    first, last = int(facing.c[-2]), P.shape[1] - 1
    q, n = P[:, last], grid_normals(P[:, NEAR:], facing.flip)[:, -1]  # noqa: F821  the normal looks at the body
    far = cast(q - n, n, v, t, 6.0) - 1                              # noqa: F821
    hit = far < 4.9
    far = np.interp(np.arange(len(far)), np.flatnonzero(hit), far[hit])
    k = (np.clip((np.arange(last + 1) - first) / (last - first), 0, 1) ** 1.3)[None, :, None]
    P += k * (far + deep)[:, None, None] * n[:, None]
    facing.n = grid_normals(P, facing.flip)                          # noqa: F821
    none = np.linalg.norm(P[:, 0] - P[:, NEAR], axis=-1) < 0.1       # below the roll the near border has no width and so no normal of its own: the front's
    facing.n[none, :NEAR] = facing.n[none, NEAR:NEAR + 1]
    print("  %s: %d rows, %d of %d fine ones end in the shirt, %.1f to %.1f cm further down" % (facing.name, len(facing.r), hit.sum(), len(hit), far.min(), far.max()))


def give_way(shirt, tie, room=0.28, deep=4.0):
    """Where the closed fronts push the tie back, the shirt goes back with it: at the tip of the opening it lay before the tie's end."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    v, t = triangles_of(tie)                                         # noqa: F821
    P, ok = shirt.P, shirt.use
    far = np.full(ok.shape, 99.0)
    far[ok] = cast(P[ok] + [0, 0, deep], np.tile([0, 0, -1.0], (ok.sum(), 1)), v, t, 2 * deep) - deep      # noqa: F821
    back = np.where(far < deep - 0.01, np.clip(room - far, 0, 3), 0)
    size = [3.0 / np.nanmedian(np.linalg.norm(np.diff(P, axis=a), axis=-1)) for a in (0, 1)]
    back = gaussian_filter(maximum_filter(back, [int(s) | 1 for s in size], mode="nearest"), [s / 3.4 for s in size], mode="nearest")
    P[..., 2] += back
    shirt.n = grid_normals(P, shirt.flip)                            # noqa: F821
    print("the shirt gives way to the tie by up to %.2f cm" % back.max())


def grow(lapel, front, over=18, inside=2):
    """The left lapel starts low and slanted: its first `over` rows run straight from a point on the front's edge to the first full section, turned
    edge and all. Within the roll the front's own turned edge goes on for some lines of the game mesh, or one looks in between the two. (From
    the wide suit, as `settled`.)"""
    c, P = lapel.c0, lapel.P
    end = np.where(front.use[:, 0])[0][-1]
    start = np.repeat(front.P[end, front.c0][None], P.shape[1], 0)
    start[:c] = front.P[end, :c]
    f = (np.arange(over) / over)[:, None, None]
    P[:over] = start * (1 - f) + P[over] * f
    a = np.where(lapel.use[..., None], P, np.nan)[:over + 3]
    n = unit(np.cross(np.gradient(a, axis=0), np.gradient(a, axis=1)) * lapel.flip)      # noqa: F821
    n[0] = n[1]                                                      # a point has none of its own
    good = np.isfinite(n[:over]).all(-1)
    lapel.n[:over][good] = n[:over][good]
    front.use[end:int(front.r[front.r > end][inside - 1]) + 1, :c] = True


def settled(P, skin, rows=14):
    """The collar's first row bends round the notch. The common file pulls the next ones along on straight lines, under the round
    chest: a crease ran up from the notch. Here they lie as high above it as the rows before and after them."""
    P, k = P.copy(), rows + 1
    f = step(np.arange(k) / rows)[:, None]                           # noqa: F821
    high = lambda a: skin.height(a.reshape(-1, 3))
    want = high(P[0])[0] * (1 - f) + high(P[rows])[0] * f
    for _ in range(4):
        h, n = high(P[:k])
        P[:k] += n.reshape(k, -1, 3) * (want - h.reshape(k, -1))[..., None]
    return P


# ---------------------------------------------------------------- what lies over what
def hidden_by(p, above):
    """How far (cm) each point of p lies from the nearest place that is not covered by other pieces. Unlike in `under` the piece's own
    border is no such place where it is covered too. (From the Zhongshan suit.)"""
    V, T, n = [], [], 0
    for q in above:
        v, t = triangles_of(q)                                       # noqa: F821
        V.append(v), T.append(t + n)
        n += len(v)
    ok = p.use & np.isfinite(p.P).all(-1) & np.isfinite(p.n).all(-1)
    hit = np.zeros(p.use.shape, bool)
    hit[ok] = cast(p.P[ok], p.n[ok], np.concatenate(V), np.concatenate(T), 3.2) < 3.2      # noqa: F821
    hit |= ~ok                                                       # where there is no cloth nothing can be seen of it
    r, c = getattr(p, "r0", 0), getattr(p, "c0", 0)                  # a turned edge looks the other way; it is as hidden as the cloth before it
    e, f = (r + p.core[0], c + p.core[1]) if hasattr(p, "core") else hit.shape
    hit = hit[np.clip(np.arange(hit.shape[0]), r, e - 1)][:, np.clip(np.arange(hit.shape[1]), c, f - 1)]
    size = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
    return distance_transform_edt(np.pad(hit, 1, mode="edge"), sampling=size)[1:-1, 1:-1]


def cover(pieces):
    """The right side goes down under the left one, and what nobody can see is left out."""
    by = {p.name: p for p in pieces}
    left = [by["front_l"], by["lapel_l"]]
    for name in ("front_r", "lapel_r"):
        p = by[name]
        x, y, z = np.moveaxis(np.where(p.use[..., None], p.P, 0), -1, 0)
        t = step((covered(-x, y) - FROM) / (OVER - FROM)) * (z < -5)      # noqa: F821
        for q in (p.P, *getattr(p, "mesh", ())[:1]):
            q[..., 2] += DEEP * t
        p.hide |= hidden_by(p, left) > HIDDEN
    for s in "lr":
        by["front_" + s].hide |= under(by["front_" + s], [by["lapel_" + s], by["collar"]], 1.7)      # noqa: F821
    by["back"].hide |= under(by["back"], [by["collar"]], 1.7)        # noqa: F821
    w = by["welt"]                                                   # the breast pocket's end goes down under the lapel: bent double, a stout man had it come through there
    w.hide |= under(w, [by["lapel_l"]], 0.6)                         # noqa: F821
    w.P -= w.n * (0.45 * step(hidden_by(w, [by["lapel_l"]]) / 0.8))[..., None]      # noqa: F821
    for p in (by[k] for k in ("front_l", "front_r", "back")):        # nobody looks in between the two collars: on a thick neck this edge stood out there
        k = under(p, [by["collar"]], 0)                              # noqa: F821
        cm = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
        p.hide |= k & (distance_transform_edt(k | ~p.use, sampling=cm) > 1.7) & (p.P[..., 1] > 139)


def behind(tie, fronts, room=0.35, deep=3.0):
    """Where the fronts are closed over it, the tie goes back until it lies `room` behind their innermost cloth, whole rows alike. What of
    them is left out of the mesh does not count."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    V, T, n = [], [], 0
    for p in fronts:
        v, t = triangles_of(p)                                       # noqa: F821
        t = t[~p.hide.ravel()[t].all(1)]
        V, T, n = V + [v], T + [t + n], n + len(v)
    P, ok = tie.P, tie.use
    far = np.full(ok.shape, 9.0)
    far[ok] = cast(P[ok] + [0, 0, deep], np.tile([0, 0, -1.0], (ok.sum(), 1)), np.concatenate(V), np.concatenate(T), 2 * deep) - deep      # noqa: F821
    low = np.nanmean(np.where(ok, P[..., 1], np.nan), 1) < 131
    back = np.where(low, np.where(far < 2.9, np.clip(room - far, 0, 2), 0).max(1), 0)
    back = gaussian_filter1d(maximum_filter1d(back, 13, mode="nearest"), 6, mode="nearest")
    P[..., 2] += back[:, None]
    print("the tie goes back by up to %.2f cm behind the fronts" % back.max())


def lining(pieces, d, high=90.0, low=81.0, deep=0.42, start=5.5):
    """The inside of the skirt as one ring: from behind the left front round the back and the right side to the right front's edge. One looks in
    at it from below where the legs part, and the game draws no cloth from behind. Over the back it ends at `low`: nobody looks in
    higher up there, and where the legs part its few large triangles came out through the back. start: where it begins on the left
    front, cm from the middle; so far both ends lie one over the other."""
    by, grid, cols, n0 = {p.name: p for p in pieces}, [], [], 0
    for name in ("front_l", "back", "front_r"):
        p = by[name]
        (Q, n), c, first = p.mesh, p.c, 0
        if name != "back":
            first = p.c0 + (int(np.argmax(Q[p.r0 + 30, p.c0:, 0] > start)) if name == "front_l" else 0)
            c = np.r_[first, c[c > first + (6 if name == "front_l" else 0)]]
        rows = np.arange(p.r0, p.r0 + int(np.argmax(np.nanmean(Q[p.r0:p.up, first:, 1], 1) > high)) + 1)
        a, c = (Q[rows] - n[rows] * deep)[:, first:], c - first
        a[0] = Q[0, first:]                                          # the turned hem ends here
        if name == "front_r":
            a, c = a[:, ::-1], (a.shape[1] - 1 - c)[::-1]
        grid.append(a[:, 1:] if grid else a)
        cols.append(c + n0)
        n0 += a.shape[1] - 1
    least = min(len(a) for a in grid)
    P, j = np.concatenate([a[:least] for a in grid], 1), np.arange(n0 + 1)
    w = [a.shape[1] for a in grid]
    hem, k = np.nanmean(P[0, :, 1]), step((np.minimum(j - w[0], w[0] + w[1] - j) + 1) / 45)      # noqa: F821  0 on the fronts, 1 over the middle of the back
    i = np.arange(least)[:, None] * (1 - k * (high - low) / (high - hem))
    m = np.minimum(i.astype(int), least - 2)
    P = P[m, j] + (P[m + 1, j] - P[m, j]) * (i - m)[..., None]
    flip = -sign_out(P, spine(P))                                    # noqa: F821
    return Piece("lining", "lining", P, grid_normals(P, flip), None, np.array([0, 0.30, 0.62, 1]) * (least - 1), lines(*cols), side=0,      # noqa: F821
                 K=by["back"].K, flip=flip, dense=0.28)


def facing(p, deep=0.42, low=(104.0, 117.0)):
    """The inner side of a front along the opening: from the side one looks past one lapel at the inside of the other. Further down than `low` (left,
    right) the fronts are closed, and nobody sees it. moored() lays its two borders."""
    (Q, m), wide = p.mesh, FACING[-1] * p.K + 1                      # noqa: F821
    first = p.r0 + int(np.argmax(Q[p.r0:, p.c0, 1] > low[p.side < 0]))
    a = (Q - m * deep)[first:, p.c0:p.c0 + wide]
    a = np.concatenate([np.repeat(a[:, :1], NEAR, 1), a], 1)
    r = p.r[p.r > first + 4] - first
    return Piece("facing" + p.name[-2:], "wool", a, grid_normals(a, -p.flip), None, np.r_[0, r, r[-1]], np.r_[0, NEAR + np.array(FACING) * p.K],      # noqa: F821
                 side=p.side, K=p.K, flip=-p.flip, dense=0.30, turned=np.zeros(len(a), bool))


def closed(pieces):
    """What the common file closes, and the edges of lapels and collar besides."""
    by = {p.name: p for p in _closed(pieces)}
    for name, under_ in (("lapel_l", ("front_l",)), ("lapel_r", ("front_r",)), ("collar", ("front_l", "front_r", "back"))):
        rooted(by[name], [by[k] for k in under_])
    folded_over(by["stand"], by["shirt_collar_l"], by["shirt_collar_r"])
    for s in "lr":
        turning(by["lapel_" + s], by["collar"])
        moored(by["facing_" + s], by["lapel_" + s], by["collar"], by["shirt_front"])
    return pieces


def turning(lapel, collar, wide=1.9, reach=6.5):
    """The inner wall of the roll leans to the middle along the lapel and goes straight down behind the collar. It turned from the one to the other
    within one line of the game's mesh: from the other side one saw the lapel's pale wall end in a step at the gorge, with a black tooth above
    it. Here it turns evenly, up to `reach` cm on both sides of the gorge."""
    c0, (n, _) = collar.c0, collar.core
    here, there = np.arange(lapel.r0, lapel.r0 + lapel.core[0]), np.arange(collar.r0, collar.r0 + n)
    if collar.P[collar.r0, c0, 0] * lapel.side < 0:
        there = there[::-1]
    there = there[:n // 2]
    along = lambda a, b: np.concatenate([a[here], b[there[1:]]])     # up the lapel, on along the collar: the gorge's row is the same on both
    fold = along(lapel.P[:, 2], collar.P[:, 2])
    wall = along(lapel.P[:, 0], collar.P[:, 0]) - fold
    at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fold, axis=0), axis=1))]
    at -= at[len(here) - 1]
    w = np.exp(-0.5 * ((at[:, None] - at[None]) / wide) ** 2) * np.gradient(at)
    w /= w.sum(1, keepdims=True)
    soft = unit(w @ wall) * (w @ np.linalg.norm(wall, axis=1))[:, None]      # noqa: F821  turned, not shortened
    wall += (soft - wall) * step((reach - np.abs(at)) / (0.6 * reach))[:, None]      # noqa: F821
    for p, rows, v in ((lapel, here, wall[:len(here)]), (collar, there, wall[len(here) - 1:])):
        p.P[rows, 0], p.P[rows, 1] = p.P[rows, 2] + v, p.P[rows, 2] + 0.5 * v
        m = grid_normals(np.where(p.use[:, :c0 + 2, None], p.P[:, :c0 + 2], np.nan), p.flip)[rows, :3]      # noqa: F821
        k, c = np.nonzero(np.isfinite(m).all(-1) & p.use[rows, :3])
        p.n[rows[k], c] = m[k, c]


def folded_over(stand, left, right):
    """The shirt collar is one cloth folded over: the top of its band is the fold of its leaves, point for point in the game's mesh too. Each had lines
    of its own, and between the two one saw the background all round the neck."""
    P, last = stand.P, len(stand.P) - 1
    fold = [q.P[q.r0:, q.c0] for q in (left, right)]
    at = [q.r[q.r >= q.r0] - q.r0 for q in (left, right)]
    n = len(fold[0]) - 1                                             # both leaves end in the middle of the back
    line = np.concatenate([fold[0], fold[1][-2::-1]])
    knots = np.r_[at[0], 2 * n - at[1][-2::-1]]
    if P[last, P.shape[1] // 4, 0] < 0:
        line, knots = line[::-1], 2 * n - knots[::-1]
    along = lambda s: np.stack([np.interp(s, np.arange(len(line)), v) for v in line.T], -1)
    want = along(knots)
    cols = np.linalg.norm(P[last][:, None] - want, axis=-1).argmin(0)
    assert (np.diff(cols) > 0).all(), cols
    move = along(np.interp(np.arange(P.shape[1]), cols, knots)) - P[last]
    P += move * (np.linspace(0, 1, last + 1) ** 2)[:, None, None]
    stand.c = np.unique(np.r_[0, cols, P.shape[1] - 1]).astype(float)
    stand.n = unit(grid_normals(P, stand.flip) + [0, 3, 0])          # noqa: F821
    print("the collar band's top moves by up to %.2f cm onto the fold, %d lines" % (np.linalg.norm(move, axis=-1).max(), len(stand.c)))


def rooted(p, jacket, deep=0.20, reach=1.6):
    """The last line of a turned edge goes down into the jacket. It ended up to 0.25 cm above it: along the shoulder of a stout man, or past
    the far lapel, one saw the background in between. (From the padded suit.)"""
    V, T, n = [], [], 0
    for q in jacket:
        v, t = triangles_of(q)                                       # noqa: F821
        V, T, n = V + [v], T + [t + n], n + len(v)
    edge = p.c0 + p.core[1] - 1
    good = p.use[:, -1] & np.isfinite(p.P[:, -1]).all(1) & np.isfinite(p.n[:, edge]).all(1)
    q, m = p.P[good, -1], p.n[good, edge]
    high = cast(q + m, -m, np.concatenate(V), np.concatenate(T), 4.0) - 1      # noqa: F821
    down = np.where(high < reach, np.clip(high + deep, 0, None), 0)[:, None, None] * m[:, None]
    past = np.arange(1, p.P.shape[1] - edge)
    p.P[np.ix_(good, past + edge)] -= down * (past / past[-1])[None, :, None] ** 2


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
