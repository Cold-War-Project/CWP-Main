"""The wide suit's mesh: its fronts have an inner side, from under the lapel's roll to the lining of the skirt, and its sleeve ends are
closed inside, for the game draws no back sides. Its lapels rise out of the front edge in a short clean line, and what lies under
these wide lapels, the collar and the flaps lies deeper, the tie behind the buttoned front too."""
import numpy as np

from run import like
from stand import step
from suit_parts import jacket_skin

like(globals(), FACING=(0, 5, 9, 13), SLEEVE_TRIANGLES=1900, TROUSER_TRIANGLES=2260)
_build, _cover = build, cover


def build(d, parts):
    """The common file sinks a lapel's lower end into the front, 1.2 cm deep and over 34 fine rows. So low and so slanted, the front
    came out again between the fold and the edge of the left one: that one grows out of the front edge instead."""
    parts, i = dict(parts), np.arange(len(parts["lapel_l"]))[:, None] * 3
    parts["lapel_l"] = parts["lapel_l"] - np.array([0, 0, 1.2]) * (np.clip(1 - i / 34, 0, 1) ** 2)[..., None]
    for k, s in (("collar_l", 1), ("collar_r", -1)):
        parts[k] = settled(parts[k], jacket_skin(d, s))
    parts["button_1"] = parts["button_1"] - np.array([0.40, 0, 0])   # clear of the left front, which would lie on it
    pieces = _build(d, parts)
    by = {p.name: p for p in pieces}
    grow(by["lapel_l"], by["front_l"])
    for k, base in (("flap_l", "front_l"), ("flap_r", "front_r"), ("welt", "front_l")):
        foot(by[k], [by[base], by["back"]])
        if k != "welt":                                              # flaps this large show their round corners: one line more there
            by[k].r = np.r_[by[k].r[:4], by[k].r0 + np.array([0.70, 0.86, 0.96]) * (by[k].core[0] - 1), by[k].r[-2:]]
    for s in "lr":
        rolled(by["facing_" + s], by["lapel_" + s])
        sleeve_end(by["sleeve_" + s], by["cuff_" + s])
    by["stand"].n = unit(by["stand"].n + [0, 3, 0])                  # on a thin neck one sees its inner side: turned upwards it is grey, as white cloth in shade is, not black
    return pieces


def sleeve_end(sleeve, cuff):
    """The last ring of the sleeve's hem goes in to the cuff, that of the cuff into the wrist. From the front one looks into the sleeve
    of a raised or bent arm, and saw the background past the ends of both."""
    from body import ROOT
    from gamefiles import read_mesh
    from stand import BODY, BODY_W, matrices, posed
    from suit_drape import FLEX
    arm = posed(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_shrink_arms.mesh")[0].p, BODY_W, matrices(**FLEX)), BODY.tri
    end = cuff.P[:-len(STEPS) - 2].mean(1)
    ax = unit(end[-1] - end[0])
    for p, to, deep in ((sleeve, triangles_of(cuff), 0.2), (cuff, arm, 0.3)):
        q = p.P[-1]
        e = q - end[-1] - ((q - end[-1]) @ ax)[:, None] * ax
        e /= np.linalg.norm(e, axis=1, keepdims=True)
        far = cast(q, -e, *to, 3.0)
        move = -e * np.where(far < 2.9, far + deep, 0)[:, None]
        for P, n in ((p.P, p.n), p.mesh) if hasattr(p, "mesh") else ((p.P, p.n),):
            P[-1] += move
            m = unit(np.cross(P[-1] - P[-2], np.gradient(P[-1], axis=0)) * p.flip)
            n[-1] = np.where(np.isfinite(m), m, n[-1])


def foot(p, jacket, deep=0.30):
    """The turned edge of a flap runs on down into the jacket, as far as `deep` under it. It ended up to 0.4 cm above it, and at the
    outline of the hips one saw the background between the two."""
    V, T, n = [], [], 0
    for q in jacket:
        v, t = triangles_of(q)
        V, T, n = V + [v], T + [t + n], n + len(v)
    (nr, nc), i, j = p.core, *(np.arange(k) for k in p.P.shape[:2])
    past = lambda k, a, b: np.clip(np.maximum(a - 1 - k, k - b), 0, 4) / 4      # 0 at the edge itself, 1 at the end of what is turned in
    f = np.maximum(past(i, p.r0, p.r0 + nr)[:, None], past(j, p.c0, p.c0 + nc)[None])
    e = p.use & (f > 0)
    m = p.n[np.clip(i, p.r0, p.r0 + nr - 1)[:, None], np.clip(j, p.c0, p.c0 + nc - 1)[None]][e]      # downwards as the cloth inside the edge has it
    high = cast(p.P[e] + m, -m, np.concatenate(V), np.concatenate(T), 4.0) - 1
    p.P[e] -= m * np.where(high < 2.9, np.maximum(high + deep, 0) * f[e], 0)[:, None]


def grow(lapel, front, over=18, inside=2):
    """The lapel's first `over` rows run straight from a point on the front's edge to the first full section, turned edge and all.
    Within the roll the front's own turned edge goes on for some lines of the game mesh, or one looks in between the two."""
    c, P = lapel.c0, lapel.P
    end = np.where(front.use[:, 0])[0][-1]
    start = np.repeat(front.P[end, front.c0][None], P.shape[1], 0)
    start[:c] = front.P[end, :c]
    f = (np.arange(over) / over)[:, None, None]
    P[:over] = start * (1 - f) + P[over] * f
    a = np.where(lapel.use[..., None], P, np.nan)[:over + 3]
    n = unit(np.cross(np.gradient(a, axis=0), np.gradient(a, axis=1)) * lapel.flip)
    n[0] = n[1]                                                      # a point has none of its own
    good = np.isfinite(n[:over]).all(-1)
    lapel.n[:over][good] = n[:over][good]
    front.use[end:int(front.r[front.r > end][inside - 1]) + 1, :c] = True


def rolled(facing, lapel, past=0.25):
    """Along the lapel the facing's edge goes out to the end of what the lapel has rolled in, and `past` of the way on below it. It lay
    up to 1.7 cm further in: from the side one looked in between the two and saw the background behind the far lapel."""
    a, c = facing.P, int(facing.c[1])
    inner = lapel.P[:, 0] + past * (lapel.P[:, lapel.c0] - lapel.P[:, 0])
    inner = inner[np.isfinite(inner).all(1)]
    inner = inner[np.argsort(inner[:, 1])]
    i = np.where(~facing.turned & (a[:, 0, 1] > inner[0, 1]) & (a[:, 0, 1] < inner[-1, 1]))[0]
    edge = np.stack([np.interp(a[i, 0, 1], inner[:, 1], inner[:, k]) for k in range(3)], 1)[:, None]
    k = (np.arange(c + 1) / c)[None, :, None]
    a[i, :c + 1] = edge * (1 - k) + a[i, c][:, None] * k
    facing.n = grid_normals(a, facing.flip)
    facing.on_lapel = i[[0, -1]]


def settled(P, skin, rows=14):
    """The collar's first row bends round the notch. The common file pulls the next ones along on straight lines, under the round
    chest: a crease ran up from the notch. Here they lie as high above it as the rows before and after them."""
    P, k = P.copy(), rows + 1
    f = step(np.arange(k) / rows)[:, None]
    high = lambda a: skin.height(a.reshape(-1, 3))
    want = high(P[0])[0] * (1 - f) + high(P[rows])[0] * f
    for _ in range(4):
        h, n = high(P[:k])
        P[:k] += n.reshape(k, -1, 3) * (want - h.reshape(k, -1))[..., None]
    return P


def cover(pieces, deep=0.75, start=0.4, full=1.6):
    """The common file's, and then the chest sinks where a lapel or a flap lies on it. start, full: from how many cm inside the
    border, and from where on by all of `deep`. Lapels this wide lie on few large triangles of the chest: on a round one, or with
    the arms on the back, those came through."""
    from scipy.spatial import cKDTree
    _cover(pieces)
    by = {p.name: p for p in pieces}
    right, y = by["front_r"], by["front_r"].P[..., 1]                # beside the break it goes on further under the left front: one saw the tie
    right.hide &= under(right, [by["front_l"], by["lapel_l"]], 1.6) | under(right, [by["lapel_r"], by["collar"]], 1.7) | (y < BREAK_Y - 4)
    shell = [by[k] for k in ("front_l", "front_r", "back")]
    for p in shell:                                                  # nobody looks in between the two collars: on a thick neck this edge stood out there
        k = under(p, [by["collar"]], 0)
        cm = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
        p.hide |= k & (distance_transform_edt(k | ~p.use, sampling=cm) > 1.7) & (p.P[..., 1] > 139)
    on_top = [p for p in pieces if p.name.startswith(("lapel", "collar", "flap", "welt"))]
    hidden = [under(p, on_top, 0) for p in shell]
    seen = cKDTree(np.concatenate([p.P[p.use & ~h] for p, h in zip(shell, hidden)]))      # one for all: they must not part at a seam
    for p, h in zip(shell, hidden):
        q = p.P[h]
        chest = np.maximum(step((-q[:, 2] - 6) / 4), q[:, 1] < 100)  # not on the shoulders: there one looks in under the collar
        near, far = (np.where(under(p, [by["welt"]], 0)[h], a, b) for a, b in ((0.1, start), (1.2, full)))      # so narrow that it needs a rule of its own
        k = deep * (chest * step((seen.query(q)[0] - near) / (far - near)))[:, None]
        p.P[h] -= p.n[h] * k
        p.mesh[0][h] -= p.mesh[1][h] * k
    behind(by["tie_blade"], [by[k] for k in ("front_l", "front_r", "lapel_l", "lapel_r")])


def behind(tie, fronts, room=0.35, deep=3.0):
    """Where the fronts are closed over it, the tie goes back until it lies `room` behind their innermost cloth, whole rows alike."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    V, T, n = [], [], 0
    for p in fronts:
        v, t = triangles_of(p)
        if p.name.startswith("lapel"):                               # its lower end dives behind the other front, where nobody looks
            t = t[v[t][..., 1].min(1) > BREAK_Y + 4]
        V.append(v)
        T.append(t + n)
        n += len(v)
    P, ok = tie.P, tie.use
    far = np.full(ok.shape, 9.0)
    far[ok] = cast(P[ok] + [0, 0, deep], np.tile([0, 0, -1.0], (ok.sum(), 1)), np.concatenate(V), np.concatenate(T), 2 * deep) - deep
    low = np.nanmean(np.where(ok, P[..., 1], np.nan), 1) < BREAK_Y + 7.5
    back = np.where(low, np.where(far < 2.9, np.clip(room - far, 0, 2), 0).max(1), 0)
    back = gaussian_filter1d(maximum_filter1d(back, 13, mode="nearest"), 6, mode="nearest")
    P[..., 2] += back[:, None]
    print("the tie goes back by up to %.2f cm behind the fronts" % back.max())


def facing(p, deep=0.42):
    """The inner side of a front. Up to where the lapel starts it has all of the front's own grid lines: whatever body or pose bends
    the two, they stay side by side. Coarser ones cut through the front on a round belly."""
    (Q, n), wide = p.mesh, FACING[-1] * p.K + 1
    a = (Q - n * deep)[p.r0:, p.c0:p.c0 + wide]
    a[0], turned = Q[0, p.c0:p.c0 + wide], p.use[p.r0:, 0]           # here the turned hem ends, and there the turned edge
    a[turned, 0] = Q[p.r0:, 0][turned]
    r = p.r[p.r >= p.r0] - p.r0
    low = r <= np.where(turned)[0][-1] + 4
    return Piece("facing" + p.name[-2:], "wool", a, grid_normals(a, -p.flip), None, np.r_[0, r[low][1:], r[~low][1::2]], np.array(FACING) * p.K,
                 side=p.side, K=p.K, flip=-p.flip, dense=0.30, turned=turned)


def lining(pieces, d, high=90.0, low=81.0, deep=0.42, under=1.7):
    """The inside of the skirt, from the facing of one front round the back to that of the other. The common one begins 20 cm behind
    the front's edge and ends at 81 cm: with crossed arms one saw the background between the left front and the leg, where the
    jacket's inside should be. Over `under` grid lines it lies below the facing's edge, and there nearer to the cloth. Over the back it
    ends at `low`: nobody looks in higher up there, and where the legs part its few large triangles came out through the back."""
    by, grid, cols, n0 = {p.name: p for p in pieces}, [], [], 0
    for name in ("front_l", "back", "front_r"):
        p = by[name]
        (Q, n), c, start, off = p.mesh, p.c, 0, np.full(p.P.shape[1], deep)
        if name != "back":
            start = p.c0 + int((FACING[-1] - under) * p.K)
            c = np.r_[start, c[c > start + 6]]
            off -= 0.30 * np.clip(1 - (np.arange(len(off)) - start) / 17, 0, 1)
        rows = np.arange(p.r0, p.r0 + int(np.argmax(np.nanmean(Q[p.r0:p.up, start:, 1], 1) > high)) + 1)
        a, c = (Q[rows] - n[rows] * off[:, None])[:, start:], c - start
        a[0] = Q[0, start:]                                          # the turned hem ends here
        if name == "front_r":
            a, c = a[:, ::-1], (a.shape[1] - 1 - c)[::-1]
        grid.append(a[:, 1:] if grid else a)
        cols.append(c + n0)
        n0 += a.shape[1] - 1
    least = min(len(a) for a in grid)
    P, j = np.concatenate([a[:least] for a in grid], 1), np.arange(n0 + 1)
    hem, k = np.nanmean(P[0, :, 1]), step((np.minimum(j, n0 - j) - grid[0].shape[1] + 1) / 45)      # 0 on the fronts, 1 over the middle of the back
    i = np.arange(least)[:, None] * (1 - k * (high - low) / (high - hem))
    m = np.minimum(i.astype(int), least - 2)
    P = P[m, j] + (P[m + 1, j] - P[m, j]) * (i - m)[..., None]
    flip = -sign_out(P, spine(P))
    return Piece("lining", "lining", P, grid_normals(P, flip), None, np.array([0, 0.30, 0.62, 1]) * (least - 1), lines(*cols), side=0,
                 K=by["back"].K, flip=flip, dense=0.28)
