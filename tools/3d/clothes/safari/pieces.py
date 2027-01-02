"""The safari jacket's cloth and parts as finished pieces: fronts that close up to a short V, the open collar and the strip inside it, patch pockets
with flaps, eight buttons, sleeves that end without a shirt cuff. Step 3. (After the Zhongshan suit's.)"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
from scipy.spatial import cKDTree

from garment import common

# Rows of the game mesh at the front edge, and above the armhole's line: where the pockets and their flaps begin and end, and close
# together along the neck.
ROWS = np.array([72.65, 75.4, 79.0, 82.0, 84.8, 87.6, 90.2, 92.6, 95.0, 97.4, 99.8, 102.2, 104.6, 107.0, 109.4, 111.8, 114.2, 116.6, 119.0, 121.2, 123.2])
UP = np.array([0, 4, 8, 11, 13, 16, 19, 22, 25, 28, 32, 36])
ROUND = np.array([0, 4, 7, 10, 13, 16, 19, 22, 26])                  # columns of the chest, close enough for a belly
CALM = "collar", "bag", "flap", "button"                     # what lies on the cloth keeps it calm underneath
RELIEF = 0.7                                                         # how much of a fold's height the game mesh has on the trunk; the normal map has all of it
DEEP = 1.15                                                          # the normal map's folds on the trunk, against those of the settled cloth: the game's own coats have deeper ones than a real coat
ARM_DEEP = 1.35                                                      # the same for the sleeves
INSIDE = 4                                                           # rows of the fine grid from a sleeve's turned edge to the wrist

common(globals(), HEMS=ROWS, UP_FRONT=UP, FRONT=ROUND, FACING=(), SLEEVE_TRIANGLES=1395, SLEEVE_RELIEF=0.60, lines=[
    ('for a in (d["sleeves"][s], d["plain"][s]))', 'for a in (d["plain"][s] + ARM_DEEP * (combed(d["sleeves"][s]) - d["plain"][s]), d["plain"][s]))'),
    ('    if "button_1" in parts:\n        parts = dict(parts, button_1=parts["button_1"] - np.array([ASIDE, 0, 0]))\n', ""),      # all are closed
    ('on_top = [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r", "flap_l", "flap_r", "welt", "button_0", "button_1", "square") if k in parts]',
     "on_top = [v for k, v in parts.items() if k.startswith(CALM)]"),
    ("    on_top.append(X[edge[np.abs(X[edge[:, 0], 1] - LOW_BUTTON_Y).argmin(), :5]])      # so does the open buttonhole\n",
     "    on_top.append(X[edge[X[edge[:, 0], 1] > 84][:, :4]])                 # so does the closed front\n"),
    ("        use2[r0 + rb + 1:, :c0] = False\n", ""),                # the edge is turned all the way up,
    ("        depth = 0.42 if s > 0 else 0.36\n", "        depth = dict(r0=0.42, c0=1.25) if s > 0 else 0.36\n"),      # the left one down into the right front: when he bends, one
                                                                     # saw in between the two from the side
    ('            both.append(extended(a, flip, ("r1",), 0.16, 1.0, n=m))\n', '            both.append(funnel(*extended(a, flip, ("r1",), 0.16, 1.0, n=m), s=s))\n'),
    ("big, small = folds.trunk(at, s, waist=0.6) * quiet, ", "big, small = np.zeros(at.shape[:2]), "),      # creases() gives all of the folds: what was drawn, as cloth
    ("big = np.c_[folds.trunk(q[:, :half + 1], 1, waist=0.7), folds.trunk(q[:, half + 1:], -1, waist=0.7)]", "big = np.zeros(P.shape[:2])"),
    # a sleeve's last stretch is smooth, so next to nothing was left of its mesh there, and with crossed arms its end had a long straight corner
    ("        rc, tri = thin.tube(low, SLEEVE_TRIANGLES,", "        seen = seen * (1 + 5 * np.clip((np.arange(len(seen))[:, None] - (na - 9) * K) / (4 * K), 0, 1))\n        rc, tri = thin.tube(low, SLEEVE_TRIANGLES,"),
    ("(3 if SLEEVE_END else 2, 5)", "(2, 5, 5 + INSIDE)"),
    (("    # ------------------------------------------------ lapels and collar\n", "    # ------------------------------------------------ trousers: every part of a leg"),
     "    out += round_the_neck(parts) + pockets(parts) + buttons(parts)\n    on_its_lines(out)\n"),
    (('    for s, tag in ((1, "l"), (-1, "r")):\n        P = refine(parts["cuff_" + tag], 2)\n', "    out.append(lining(out, d))\n"), ""),      # nor a shirt cuff or a tie
    ('p.name.startswith(("lapel", "collar", "flap", "welt"))]', 'p.name.startswith(("collar", "flap", "bag"))]')])


_lining = lining                                                     # noqa: F821


def lining(pieces, d):
    """The common one, which goes on here nearly to the front edges: when a stout man's skirts parted, one saw in under them and out at the back."""
    from types import SimpleNamespace
    return _lining(pieces, dict(d, jacket=SimpleNamespace(h=SimpleNamespace(nf=6 + 5))))


def folded(P, n, big, small, flip, sides, drop, use=None):
    """A part of the trunk with its folds, and the calmer cloth that the game mesh follows: the same folds, soft and with a part of their
    height. Its triangles are wider than an edge: with the drawn folds in full, one that caught the bottom of two of them was a dark facet."""
    h = big + small
    cells = [np.nanmedian(np.linalg.norm(np.diff(P, axis=k), axis=-1)) for k in (0, 1)]
    out = []
    for q in (DEEP * h, RELIEF * gaussian_filter(h, [1.1 / c for c in cells], mode="nearest")):
        Q, m = folds.press(P, n, q, flip)                            # noqa: F821
        out.append(extended(Q if use is None else np.where(use[..., None], Q, np.nan), flip, sides, 0.14, drop, n=m))      # noqa: F821
    return (*out[0], out[1][:2])


def combed(P, soft=(0.55, 0.45), much=0.0003, steep=0.74):
    """A sleeve without the rows of short wrinkles that settling leaves where a drawn fold ends: waves as narrow as its net allows, side by
    side like the teeth of a comb. Found as what swings to and fro within 0.35 cm, and smoothed there only; all other folds stay sharp. And
    no crease is steeper than about 42 degrees: narrow ones that were looked like cuts in the cloth."""
    c = [np.median(np.linalg.norm(np.diff(P, axis=k), axis=-1)) for k in (0, 1)]
    flat = dict(mode=("nearest", "wrap"))

    def normals(P):
        a = np.concatenate([P[:, -3:], P, P[:, :3]], 1)
        return unit(np.cross(np.gradient(a, axis=0), np.gradient(a, axis=1)))[:, 3:-3]      # noqa: F821
    evenly = lambda P, cm: np.stack([gaussian_filter(P[..., k], [cm / q for q in c], **flat) for k in range(3)], -1)
    n = normals(P)
    for ax in (1, 0):
        f = lambda cm: gaussian_filter1d(P, cm / c[ax], axis=ax, mode=flat["mode"][ax])
        w, k = ((f(0.10) - f(0.35)) * n).sum(-1), int(round(0.35 / c[ax]))
        both = [np.maximum(-np.sign(w) * np.roll(w, j, ax), 0) for j in (k, -k)]
        t = np.minimum(np.abs(w), np.minimum(*both))
        t[:6] = t[-6:] = 0
        t = maximum_filter(gaussian_filter(t, [0.35 / c[0], 0.5 / c[1]], **flat), [int(1.2 / q) for q in c], **flat)
        t = gaussian_filter(np.clip(t / (much if ax else 3 * much), 0, 1), [0.3 / q for q in c], **flat)
        P = P + (f(soft[1 - ax]) - P) * t[..., None]
    wide = normals(evenly(P, 2.0))
    for _ in range(12):
        bad = (normals(P) * wide).sum(-1) < steep
        bad[:14] = False                                             # not the seam at the armhole
        if not bad.any():
            break
        t = gaussian_filter(maximum_filter(bad.astype(float), [int(0.9 / q) for q in c], **flat), [0.25 / q for q in c], **flat)
        P = P + (evenly(P, 0.30) - P) * t[..., None]
    return P


def funnel(Q, m, use, r0, c0, s, up=1.8, into=0.6):
    """The sleeve's grid, on its end a funnel from the turned edge up to the wrist and `into` cm in: with no shirt cuff in it one
    would look past the hand into the empty sleeve, and through it."""
    from stand import arms, figure
    from suit_drape import FLEX
    E, H = (q * [s, 1, 1] for q in arms(**FLEX)[1][1:])
    ax, e = unit(H - E), Q[-1]                                       # noqa: F821
    far = ((e - H) @ ax)[:, None]
    out = unit(e - H - far * ax)                                     # noqa: F821
    at = H + (far - up) * ax
    to = at + out * (cast(at, out, *figure(**FLEX)[0], 9.0)[:, None] - into)      # noqa: F821
    n = unit(np.cross(np.gradient(e, axis=0), to - e))               # noqa: F821  (it looks at the hand)
    n *= np.sign((n @ ax).sum())
    f = (np.arange(1, INSIDE + 1) / INSIDE)[:, None, None]
    print("  sleeve %+d: from its edge %.1f to %.1f cm in to the wrist" % (s, *np.percentile(np.linalg.norm(to - e, axis=1), [0, 100])))
    return np.concatenate([Q, e + (to - e) * f]), np.concatenate([m, np.repeat(n[None], INSIDE, 0)]), np.concatenate([use, np.repeat(use[-1:], INSIDE, 0)]), r0, c0


# ---------------------------------------------------------------- the neck
def round_the_neck(parts):
    """The collar, turned in at its fold and all round its edge, and the strip inside it."""
    out = []
    L = refine(parts["collar"], 2)                                   # noqa: F821
    flip = sign_out(L, spine(L))                                     # noqa: F821
    Q, m, use, r0, c0 = extended(L, flip, ("c0", "c1", "r0", "r1"), 0.14, dict(c0=0.6, c1=0.42, r0=0.42, r1=0.42))      # noqa: F821
    nr, nw = L.shape[:2]
    use[:r0, :c0], use[r0 + nr:, :c0] = False, False
    out.append(Piece("collar", "wool", Q, m, use, [0, r0 - 1], lines([0], c0 - 1.0, c0 + np.array([0, 0.10, 0.30, 0.55, 0.80, 0.94, 1]) * (nw - 1), c0 + nw, c0 + nw + 4),      # noqa: F821
                     side=0, r0=r0, c0=c0, K=2, flip=flip, dense=1.25, core=(nr, nw)))
    P = parts["inner"]
    flip = -sign_out(P, np.broadcast_to([0, 146, -3.5], P.shape))    # noqa: F821  (it looks at the throat)
    n = grid_normals(P, flip)                                        # noqa: F821
    out.append(Piece("inner", "wool", P, n, None, [0, 2, 4, 6], np.linspace(0, P.shape[1] - 1, 41).round(), side=0, K=1, flip=flip, dense=0.9))      # noqa: F821
    P = parts["throat"]
    flip = sign_out(P, np.broadcast_to([0, 140, 0], P.shape))        # noqa: F821
    out.append(Piece("throat", "wool", P, grid_normals(P, flip), None, np.arange(len(P)), np.arange(P.shape[1]), side=0, K=1, flip=flip, dense=0.25))      # noqa: F821
    return out


# ---------------------------------------------------------------- pockets and buttons
def pockets(parts):
    """The bags, open above where the flap hides it, and the flaps. Both get their rows and columns from the cloth below (on_its_lines)."""
    from suit_parts import BREAST, SIDE
    out = []
    for name in [k for k in parts if k.startswith(("bag", "flap"))]:
        L = refine(parts[name], 2)                                   # noqa: F821
        flip, k = sign_out(L, spine(L)), BREAST if "breast" in name else SIDE      # noqa: F821
        sides = ("c0", "c1", "r1") if name.startswith("bag") else ("c0", "c1", "r0", "r1")
        deep = 0.35 + (k["off"][0] if name.startswith("bag") else 0.10)
        Q, m, use, r0, c0 = extended(L, flip, sides, 0.13 if name.startswith("bag") else 0.11, dict.fromkeys(sides, deep))      # noqa: F821
        nr, nw = L.shape[:2]
        out.append(Piece(name, "wool", Q, m, use, lines([0, r0 - 1] if r0 else [], r0 + nr, r0 + nr + 4), lines([0], c0 - 1, c0 + nw, c0 + nw + 4),      # noqa: F821
                         side=side_of(name), r0=r0, c0=c0, K=2, flip=flip, core=(nr, nw), dense=1.15 if "breast" in name else 1.0))
    return out


def buttons(parts):
    out = []
    for name in [k for k in parts if k.startswith("button")]:
        P = parts[name]
        rings, spokes = P.shape[:2]
        n0 = unit(P[0, 0] - P[-1].mean(0))                           # noqa: F821
        if not name[-1].isdigit():
            P = P + 0.07 * n0                                        # a flap bends under its button when an arm is raised: its rim went under
        flip = 1 if np.nanmean((grid_normals(P)[1:4] * n0).sum(-1)) > 0 else -1      # noqa: F821
        n = grid_normals(np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1), flip)[:, 3:-3]      # noqa: F821  (its columns run round)
        n[0] = n0
        few = 17 if name[-1].isdigit() else 13                       # small ones get fewer points
        out.append(Piece(name, "button", P, n, None, [0, rings - 4, rings - 1], np.linspace(0, spokes - 1, few), side=side_of(name), disc=n0, K=1, flip=flip, dense=1.7))      # noqa: F821
    return out


def side_of(name):
    return -1 if name.endswith("_r") else 1


# ---------------------------------------------------------------- the same lines above and below
def crossed(line, base, axis):
    """Where along a line of points (n, 3) the game mesh of piece `base` has its rows (axis 0) or columns (1): cm from its start."""
    ok = np.argwhere(np.isfinite(base.P).all(-1))
    on = ok[cKDTree(base.P[tuple(ok.T)]).query(line)[1], axis].astype(float)
    on = np.convolve(np.pad(on, 4, mode="reflect", reflect_type="odd"), np.ones(9) / 9, "valid")      # whole steps of the fine grid: smoothed
    cm = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    o = np.argsort(on)
    return np.interp([v for v in (base.c if axis else base.r) if on.min() < v < on.max()], on[o], cm[o]), cm


def merged(own, given, near, wide):
    """The cloth's lines, without those that come too close to one of the piece's own; where the gaps are too wide, one more."""
    own = np.asarray(own, float)
    at = np.sort(np.r_[own, [v for v in given if np.abs(own - v).min() > near]])
    return np.sort(np.r_[at, [(a + b) / 2 for a, b in zip(at, at[1:]) if b - a > wide]])


def on_its_lines(pieces):
    """What is sewn on gets its rows and columns where the mesh of the cloth below has its own: both then bend at the same places. (A flap
    that bent elsewhere went through the coat over a raised thigh, the collar's foot came out over the neck edge as a dark saw.) The
    round corners and the breast flap's curved edge want some of their own."""
    from form import TURN
    from suit_parts import BREAST, SIDE
    by = {p.name: p for p in pieces}
    for p in pieces:
        if not p.name.startswith(("bag", "flap")):
            continue
        f, (nr, nw), (r0, c0) = by["front_l" if p.side > 0 else "front_r"], p.core, (p.r0, p.c0)
        k, isbag = BREAST if "breast" in p.name else SIDE, p.name.startswith("bag")
        r = k["round"] if isbag else k["flap"][3]                    # radius of its lower corners
        for axis in (0, 1):
            line = p.P[r0 + nr // 2, c0:c0 + nw] if axis else p.P[r0:r0 + nr, c0 + nw // 2]
            at, cm = crossed(line, f, axis)
            if axis:
                corner = np.array([0.16, 0.55, 1.0]) * r if isbag else np.array([0.35, 1.0]) * r      # an edge that turns the corner wants points on it
                own = np.r_[0, corner[-1:], cm[-1] / 2, cm[-1] - corner[-1:], cm[-1]]
                new = merged(own, at, 0.9, 2.2 if not isbag and k is BREAST else 3.0)
            else:
                corner = cm[-1] - np.array([1.0, 0.42, 0.10]) * r
                own = np.r_[0, corner, cm[-1]] if isbag or k is SIDE else np.r_[0, corner[:2], cm[-1]]
                new = merged(own, at, 0.9, 4.6)
            old, first, n = (p.c, c0, nw) if axis else (p.r, r0, nr)
            new = np.r_[old[old < first], first + np.interp(new, cm, np.arange(n)), old[old > first + n - 1]]
            if axis:
                p.c = new
            else:
                p.r = new
    # the collar: along its own edge, where the neck line below has its points
    from suit_parts import ROWS as SOME
    p, f, b = (by[k] for k in ("collar", "front_l", "back"))
    nr, nw = p.core
    line = p.P[p.r0:p.r0 + nr, p.c0 + int(0.45 * nw)]                # about where it is sewn on
    edge = np.r_[[f.P[int(r), f.c0] for r in f.r if r >= f.up + TURN * f.K], [q for q in b.P[len(b.P) - 1, b.c.astype(int)] if q[0] > 0.5]]
    edge = edge[np.isfinite(edge).all(1) & (edge[:, 0] > 0.6)]
    at = np.sort(cKDTree(line[:nr // 2 + 1]).query(edge)[1]) / (nr - 1)
    a, c = SOME[0], SOME[0] + SOME[1]                                # the corners of its outline have rows of their own
    keep = list(np.array([0, 0.3 * a, 0.62 * a, a - 1.6, a, a + 1.6, a + 0.36 * SOME[1], a + 0.68 * SOME[1], c - 2.2, c - 0.6, c + 1.0, c + 4.0]) * p.K / (nr - 1))
    for v in at:
        if v - keep[-1] > 0.026 and 0.5 - v > 0.026:
            keep.append(v)
    half = np.r_[keep, 0.5]
    half = np.sort(np.r_[half, [u + (v - u) * k / n for u, v in zip(half, half[1:]) for n in [int(np.ceil((v - u) / 0.055))] for k in range(1, n)]])      # the neck's back corner
    share = np.r_[half, 1 - half[-2::-1]]
    p.r = np.r_[0, p.r0 - 1, p.r0 + share * (nr - 1), p.r0 + nr, p.r0 + nr + 4]
    print("  collar: %d rows" % len(share))


# ---------------------------------------------------------------- what lies over what
def covered(p, above):
    """How far (cm) each point of p lies from the nearest place that is not covered by other pieces. Unlike in `under` the piece's own
    border is no such place where it is covered too."""
    V, T, n = [], [], 0
    for q in above:
        v, t = triangles_of(q)                                       # noqa: F821
        V.append(v), T.append(t + n)
        n += len(v)
    ok = p.use & np.isfinite(p.P).all(-1) & np.isfinite(p.n).all(-1)
    hit = np.zeros(p.use.shape, bool)
    hit[ok] = cast(p.P[ok], p.n[ok], np.concatenate(V), np.concatenate(T), 2.6) < 2.6      # noqa: F821
    hit |= ~ok                                                       # where there is no cloth nothing can be seen of it
    size = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
    return distance_transform_edt(np.pad(hit, 1, mode="edge"), sampling=size)[1:-1, 1:-1]      # noqa: F821


def cover(pieces):
    """The right front goes in under the left one, and what that covers is left out; so is the cloth under the collar and the pockets, and
    the bag under its flap."""
    from form import covered as inside
    by = {p.name: p for p in pieces}
    p, left = by["front_r"], by["front_l"]
    x, y, z = np.moveaxis(np.where(p.use[..., None], p.P, 0), -1, 0)
    t = step((inside(-x, y) - 0.25) / 2.2) * (z < -9) * step((141 - y) / 3)      # noqa: F821
    for q in (p.P, p.mesh[0]):
        q[..., 2] += 0.8 * t
    p.hide |= (covered(p, [left]) > 1.0) & (y > 88)                  # the skirts part when he walks
    by["collar"].hide |= covered(by["collar"], [left]) > 1.0
    c = by["collar"]
    fold = c.P[c.r0:c.r0 + c.core[0], c.c0]
    for s in "lr":
        f = by["front_" + s]
        f.hide |= covered(f, [by["collar"]]) > 1.2
        near = cKDTree(fold).query(np.nan_to_num(f.P, nan=999.0).reshape(-1, 3))[0].reshape(f.hide.shape)
        f.hide |= (near < 2.6) & (f.P[..., 1] > 138.4)               # its edge behind the fold: one saw it come through the strip inside, in rags
        for kind in ("breast_", "side_"):
            bag, flap = by["bag_" + kind + s], by["flap_" + kind + s]
            f.hide |= covered(f, [bag, flap]) > 1.0
            bag.hide |= covered(bag, [flap]) > 1.4
    p = by["back"]
    p.hide |= covered(p, [by["collar"]]) > 1.2
    p.hide |= cKDTree(fold).query(np.nan_to_num(p.P, nan=999.0).reshape(-1, 3))[0].reshape(p.hide.shape) < 2.2
    f = by["front_l"]                                                # low in the skirt its turned edge goes less deep: when the legs part it stood out as a dark wedge
    for q in (f.P, f.mesh[0]):
        k = 1 - 0.88 * step((84 - q[:, f.c0, 1]) / 7)                # noqa: F821
        at = f.c0 - 2
        q[:, :at] = q[:, at:at + 1] + (q[:, :at] - q[:, at:at + 1]) * k[:, None, None]
    x, y, _ = np.moveaxis(np.where(p.use[..., None], p.P, 0), -1, 0)
    for q in (p.P, p.mesh[0]):                                       # round the neck it lies a little deeper: at the corners it came through the collar
        q[..., 1] -= 0.16 * step((y - 142) / 3) * step((11 - np.abs(x)) / 3)      # noqa: F821


def closed(pieces, deep=0.30):
    """The turned edges of what is sewn on run on down into what lies below: of the bags into the jacket, of the flaps into bag and tunic, of
    the collar into the jacket: from the side one looked under it there."""
    by = {p.name: p for p in pieces}
    for p in pieces:
        if p.name.startswith(("bag", "flap", "collar")):
            below = [by["front_l"], by["front_r"], by["back"]] if p.name == "collar" else [by["front_l" if p.side > 0 else "front_r"], by["back"]]
            if p.name.startswith("flap"):
                below.append(by["bag" + p.name[4:]])
            fold = p.P[:, :p.c0].copy()
            foot(p, below, deep if p.name != "collar" else 0.12)     # noqa: F821
            if p.name == "collar":                                   # not its fold: that goes down behind it
                p.P[:, :p.c0] = fold
    return pieces


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
