"""The three-piece suit's cloth and parts as finished pieces. Its jacket is open: both fronts show their edge all the way down, and past the one
the inside of the other, which a facing closes down to the waistcoat. Step 3."""
import numpy as np
from scipy.ndimage import distance_transform_edt

import vest
from form import BREAK_Y
from garment import common
from suit_drape import VESTED
from suit_parts import flap_row

CALM = "lapel", "collar", "flap", "welt"                             # what lies on the cloth keeps it calm underneath; not the two buttons of an open front: a dish stood round each, dark on a stout man
FURTHER = 1.9                                                        # so much further round goes a facing below the waistcoat
NEAR = 5                                                             # lines of a facing between the roll and the front
_t = np.linspace(0, 1, 101)
FLAP_LINES = tuple(np.interp((0, 0.36, 0.70, 0.88, 0.97), flap_row(_t), _t))      # a flap's own lines, given as shares of its height; the last three go round its corner
VEST_ROWS = 88.4, 90.4, 92.7, 95.0, 97.3, 100.8, 105.5, 110.0, 114.5, 118.0, 120.3, 123.8, 128.0, 133.0, 138.0      # heights at the waistcoat's edge
VEST_COLUMNS = 0, 0.10, 0.25, 0.48, 1

common(globals(), FRONT=np.array([0, 4, 8, 12, 16, 21, 26]), FLAP_LINES=FLAP_LINES, FACING=(0, 4, 8, 12, 16), SLEEVE_TRIANGLES=1720, TROUSER_TRIANGLES=1840,
       OVER_SKIN=0.28, LAP=0.20, lines=[
    ('    if "button_1" in parts:\n        parts = dict(parts, button_1=parts["button_1"] - np.array([ASIDE, 0, 0]))\n', ""),
    ('on_top = [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r", "flap_l", "flap_r", "welt", "button_0", "button_1", "square") if k in parts]',
     "on_top = [v for k, v in parts.items() if k.startswith(CALM)]"),
    ("    on_top.append(X[edge[np.abs(X[edge[:, 0], 1] - LOW_BUTTON_Y).argmin(), :5]])      # so does the open buttonhole\n", ""),
    ("    S = folds.round_the_body(J, X)\n", "    S = folds.places(J, X)\n"),
    (("        at = refine(S[g][..., None], K)[..., 0]\n", "        depth = 0.42 if s > 0 else 0.36\n"),
     "        at = np.concatenate([refine(S[s][g], K), P[..., 1:2]], -1)\n        big, small = folds.trunk(at) * folds.calm(P, on_top), np.zeros(at.shape[:2])\n"),
    ("        depth = 0.42 if s > 0 else 0.36\n", "        depth = 0.42\n"),
    (("    q = np.stack([refine(S[g][..., None], K)[..., 0], P[..., 1]], -1)\n", "    Q, m, use, r0, c0, mesh = folded(P, n, big, small, flip, (\"r0\",), 0.40)\n"),
     # each half by itself: in the seam the places jump from his one side to the other, and on what lay between the two the fronts' folds stood as thorns
     "    q = [refine(S[s][g[:, c]], K) for s, c in ((1, slice(h.nb + 1)), (-1, slice(h.nb, None)))]\n"
     "    q = np.concatenate([np.concatenate([q[0], q[1][:, 1:]], 1), P[..., 1:2]], -1)\n"
     "    big, small = folds.trunk(q) * folds.calm(P, on_top), np.zeros(q.shape[:2])\n"),
    ("    for i in (0, 1):\n        P = parts[\"button_%d\" % i]\n", "    for name in [k for k in parts if 'button_' in k]:\n        P = parts[name]\n"),
    ('out.append(Piece("button_%d" % i, "button"', 'out.append(Piece(name, "button"'),
    ("np.linspace(0, 32, 17), side=1, disc=n0", "np.linspace(0, 32, 17 if name[0] == 'b' else 13), side=1 if name[0] == 'v' and name[-1] != '5' else -1, disc=n0"),
    ("np.linspace(0, nr - 1, 11), np.array([0, 0.11, 0.22, 0.32, 0.41, 0.5, 0.59, 0.68, 0.78, 0.89, 1]) * (nw - 1)",
     "np.linspace(0, nr - 1, 9), np.array([0, 0.14, 0.27, 0.39, 0.5, 0.61, 0.73, 0.86, 1]) * (nw - 1)"),
    ("lines(np.r_[0, 0.025, 0.065, 0.12, 0.20, 0.32, 0.45, 0.58, 0.70, 0.81, 0.90, 1] * (nr - 1))", "lines(np.r_[0, 0.03, 0.08, 0.15, 0.25, 0.37, 0.50, 0.64, 0.80, 1] * (nr - 1))"),
    # what sinks under lapel, collar and flap keeps off the waistcoat all the way down
    ("np.where(q[:, 1:2] > 130, ", "np.where(q[:, 1:2] > 0, ")])
_build, _closed, _sunken = build, closed, sunken                     # noqa: F821


def build(d, parts):
    from suit_parts import jacket_skin
    parts = dict(parts)
    for k, s in (("collar_l", 1), ("collar_r", -1)):
        parts[k] = settled(parts[k], jacket_skin(d, s))
    pieces = _build(d, parts)
    by = {p.name: p for p in pieces}
    for t in "lr":
        grow(by["lapel_" + t], by["front_" + t])
    both = [waistcoat(parts["vest_" + t], parts["at_" + t], s) for t, s in (("l", 1), ("r", -1))]
    both[1].hide |= hidden_by(both[1], both[:1]) > 0.8
    rounded(pieces)
    for t in "lr":
        tapered(by["front_" + t])
    for k in ("button_0", "button_1"):
        sewn(by[k], by["front_r"])
    return pieces + both


def waistcoat(P, at, side):
    """One front of the waistcoat with its folds; `at` are the places (s, y) of its points, which the bake draws pockets and buttonholes by."""
    flip = sign_out(P, spine(P))                                     # noqa: F821
    n, Q = grid_normals(P, flip), at.reshape(-1, 2)                  # noqa: F821
    h = sum(folds.fold(Q, **f) for f in vest.FOLDS).reshape(at.shape[:2])      # noqa: F821
    near = np.min([np.hypot(*(at - b).transpose(2, 0, 1)) for b in vest.BUTTONS], 0)
    h *= step((near - 0.7) / 1.2) * step((vest.welt(at)[0] + 0.1) / -1.0) * step((np.abs(np.arange(P.shape[1])) - 4) / 8)      # noqa: F821
    Q, m, use, r0, c0, mesh = folded(P, n, h, 0 * h, flip, ("r0", "c0"), dict(r0=0.45, c0=0.40))      # noqa: F821
    rows = np.interp(VEST_ROWS, at[:, 0, 1], np.arange(len(at)))
    R = lines([0, 3.5], r0 + np.r_[0, rows, len(at) - 1])            # noqa: F821
    C = lines([0, 3.5], c0 + np.array(VEST_COLUMNS) * (at.shape[1] - 1))      # noqa: F821
    return Piece("vest_" + "rl"[side > 0], "wool", Q, m, use, R, C, side=side, r0=r0, c0=c0, K=1, flip=flip, mesh=mesh, core=at.shape[:2], spot=at, dense=1.0)      # noqa: F821


def sewn(button, front, gap=-0.03):
    """A button on the folds as the game mesh has them: turned as the cloth under it lies, and moved along its axis until it just touches that."""
    from types import SimpleNamespace
    front = SimpleNamespace(P=front.mesh[0], n=front.mesh[1], use=front.use)
    v, t = triangles_of(front)                                       # noqa: F821
    P, c = button.P.reshape(-1, 3), np.nanmean(button.P.reshape(-1, 3), 0)
    Q = np.nan_to_num(front.P.reshape(-1, 3), nan=1e3)
    d = np.linalg.norm(Q - c, axis=1)
    near = Q[d < d.min() + 1.0]
    n = np.linalg.svd(near - near.mean(0), full_matrices=False)[2][2]
    n *= np.sign(n @ np.nansum(front.n.reshape(-1, 3)[d < d.min() + 1.0], 0))
    a = np.linalg.svd(P - c, full_matrices=False)[2][2]
    a *= np.sign(a @ n)
    w = np.cross(a, n)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    R = np.eye(3) + K + K @ K / (1 + a @ n)
    P = (P - c) @ R.T + c
    far = cast(P + 2 * n, np.repeat(-n[None], len(P), 0), v, t, 5.0) - 2      # noqa: F821
    move = gap - far[far < 2.9].min()
    button.P[:] = (P + n * move).reshape(button.P.shape)
    button.n[:] = button.n @ R.T
    print("  %s turned by %.0f degrees and moved %.2f cm onto the folds" % (button.name, np.degrees(np.arccos(a @ n)), move))


def tapered(p):
    """Where the turned edge of a front ends in the turned hem, it narrows to nothing: its end hung out under the hem like a rag."""
    r = np.arange(len(p.P))
    k = step((r - p.r0 - 1) / 5)[:, None, None]                      # noqa: F821
    low = r <= p.r0 + 6
    c = step((np.arange(p.P.shape[1]) - p.c0 - 1) / 9)[None, :, None]      # noqa: F821  and so does the turned hem, from the other side
    for Q, n in ((p.P, p.n), p.mesh[:2]):                            # the fine cloth, and the calmer one that the game mesh follows
        Q[low, :p.c0] = (Q[:, :p.c0] * k + (Q - 0.08 * n)[:, p.c0:p.c0 + 1] * (1 - k))[low]
        Q[:p.r0] = Q[:p.r0] * c + (Q - 0.08 * n)[p.r0:p.r0 + 1] * (1 - c)
        n[p.r0:p.r0 + 3, :p.c0 + 3] = n[p.r0:p.r0 + 3, p.c0 + 3:p.c0 + 4]      # where all its points lie on one spot they have no side of their own: a black nick in the corner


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


def facing(p, deep=0.42):
    """The inner side of a front, from its edge inwards, hem to neck. moored() lays its two borders. Below the waistcoat it reaches twice as far round:
    past its end one saw through the front to the background, from the side and most of all on the smallest build."""
    (Q, n), wide = p.mesh, FACING[-1] * p.K + 1                      # noqa: F821
    a = (Q - n * deep)[p.r0:, p.c0:]
    at = np.arange(wide) * (1 + FURTHER * step((95 - a[:, :1, 1]) / 7))      # noqa: F821
    i = np.minimum(at.astype(int), a.shape[1] - 2)
    r, f = np.arange(len(a))[:, None], (at - i)[..., None]
    a = a[r, i] * (1 - f) + a[r, i + 1] * f
    low = np.pad(Q[0, p.c0:], ((0, 1), (0, 0)), mode="edge")         # the turned hem's end, as far round as the row above it
    a[0], turned = low[i[0]] * (1 - f[0]) + low[i[0] + 1] * f[0], p.use[p.r0:, 0].copy()    # here the turned hem ends, and there the turned edge
    a[turned, 0] = Q[p.r0:, 0][turned]
    a = np.concatenate([np.repeat(a[:, :1], NEAR, 1), a], 1)
    r = p.r[p.r >= p.r0] - p.r0
    return Piece("facing" + p.name[-2:], "wool", a, grid_normals(a, -p.flip), None, np.r_[0, r[r > 1]], np.r_[0, NEAR + np.array(FACING) * p.K],      # noqa: F821
                 side=p.side, K=p.K, flip=-p.flip, dense=0.34, turned=turned)


def moored(facing, lapel, collar, vest, deep=0.30, behind=0.13):
    """A facing's two long borders, now that all the rest lies where it stays. The near one lies close behind the inner wall of the roll, halfway down
    it, along the lapel and on along the collar to the side of the neck, and below the break at the turned edge; the far one goes down into the waistcoat
    as far as that reaches. Where they ended short of it, one saw the background through the slits. In gamemesh.py they go with roll and waistcoat. From the gorge
    on up it lies behind the wall's lower end: higher up it came out before the wall, black against it."""
    P, half = facing.P, lapel.c0 // 2
    down = [0.5 * step((q.P[:, half, 1] - 137.5) / 2.5)[:, None] for q in (lapel, collar)]      # noqa: F821
    wall = [q.P[:, half] * (1 - f) + q.P[:, 0] * f - q.n[:, half] * behind for q, f in zip((lapel, collar), down)]
    there = lapel.use[:, half], collar.use[:, half] & (collar.P[:, half, 0] * facing.side > 0) & (collar.P[:, half, 2] < -1)
    wall = np.concatenate([w[u] for w, u in zip(wall, there)])
    wall, y = wall[np.argsort(wall[:, 1])], P[:, NEAR, 1]
    near = np.stack([np.interp(y, wall[:, 1], w) for w in wall.T], 1)
    k = step((y - wall[0, 1]) / 0.8)[:, None]                        # noqa: F821
    near = P[:, NEAR] + (near - P[:, NEAR]) * k
    f = (np.arange(NEAR) / NEAR)[None, :, None]
    P[:, :NEAR] = near[:, None] * (1 - f) + P[:, NEAR][:, None] * f
    # its rows are those of the roll, or the long straight pieces of the one leave the other; further up round the neck every second one
    rows = [q.P[i, half, 1][u[i]] for q, u in zip((lapel, collar), there) for i in [np.unique(q.r.round().astype(int))]]
    up = np.sort(rows[1])
    rows = np.sort(np.concatenate([rows[0], up[up < 143], up[up >= 143][::2]]))
    rows = rows[np.r_[True, np.diff(rows) > 0.9] & (rows > y[0] + 1.5) & (rows < y[-1] - 1.0)]
    low = facing.r[(facing.r > 0) & (y[facing.r.astype(int)] < rows[0] - 1.5)]      # down there it has every line of the front's edge
    facing.r = np.r_[0, low, np.interp(rows, y, np.arange(len(y))), len(P) - 1]

    v, t = triangles_of(vest)                                       # noqa: F821
    first, last = int(facing.c[-2]), P.shape[1] - 1
    q, n = P[:, last], grid_normals(P[:, NEAR:], facing.flip)[:, -1]  # noqa: F821  the normal looks at the body
    far = cast(q - n, n, v, t, 6.0) - 1                              # noqa: F821
    hit = far < 4.9
    far = np.interp(np.arange(len(far)), np.flatnonzero(hit), far[hit])
    on = step((P[:, last, 1] - 91) / 3)                              # noqa: F821  below the waistcoat's hem it hangs free
    k = (np.clip((np.arange(last + 1) - first) / (last - first), 0, 1) ** 1.3)[None, :, None]
    P += k * (on * (far + deep))[:, None, None] * n[:, None]
    facing.n = grid_normals(P, facing.flip)                          # noqa: F821
    for j in range(NEAR, -1, -1):                                    # where the near lines lie on one another they have no normal of their own
        none = np.linalg.norm(facing.n[:, j], axis=1) < 0.5
        facing.n[none, j] = facing.n[none, j + 1]
    print("  %s: %d rows, %d of %d fine ones end in the waistcoat, %.1f to %.1f cm further down" % (facing.name, len(facing.r), hit.sum(), len(hit), far.min(), far.max()))


def sunken(pieces):
    VESTED[0] = True                                                 # the waistcoat counts as body
    _sunken(pieces)
    VESTED[0] = False


def behind(tie, fronts):
    """The tie lies behind the waistcoat from the start (vest.py)."""


def grow(lapel, front, over=18, inside=5):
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
    """What nobody can see is left out."""
    by = {p.name: p for p in pieces}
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


def closed(pieces):
    """What the common file closes, and the edges of lapels and collar besides."""
    by = {p.name: p for p in _closed(pieces)}
    for name, under_ in (("lapel_l", ("front_l",)), ("lapel_r", ("front_r",)), ("collar", ("front_l", "front_r", "back"))):
        rooted(by[name], [by[k] for k in under_])
    folded_over(by["stand"], by["shirt_collar_l"], by["shirt_collar_r"])
    for s in "lr":
        turning(by["lapel_" + s], by["collar"])
        moored(by["facing_" + s], by["lapel_" + s], by["collar"], by["vest_" + s])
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
