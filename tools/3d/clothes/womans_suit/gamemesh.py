"""The game mesh of the woman's suit: the common gamemesh.py with her body, a skirt instead of trousers, and what the shapes of
her body do to it (two more than the man has: the bust). Step 4: writes game.pkl. CWP_DRAFT=1 packs the texture in seconds, not as well."""
import os
import pickle
from functools import lru_cache

import numpy as np

from gameview import BUST
from hers import hers
from occlusion import cast

hers(globals(), main=False,
     swap=[('female_body_bs_%s.mesh" % s)', 'female_body_bs_%s.mesh" % BUST.get(s, s))'), ('female_body_bs_%s.mesh" % k)', 'female_body_bs_%s.mesh" % BUST.get(k, k))'),
           ("HEAD_AT[1] < 157)", "HEAD_AT[1] < 147)"), ("HEAD_AT[1] < 152)", "HEAD_AT[1] < 142)"),
           ('m = where("shirt_front")', 'm = where("shirt_front", "shirt_front_bow", "shirt_yoke_l", "shirt_yoke_r")'),
           ('where("front_l", "front_r")[G["tri"][:, 0]]])\n    k = tucked', 'where("front_l", "front_r", "back")[G["tri"][:, 0]]])\n    k = tucked')])

of_common, settle_common, charts_common = weights, settle, charts
KINDS = []                                                           # of the pieces, in the order of the charts
ROOM = 0.67                                                          # cm that blouse, buttons and lining keep from the wool in the texture


def sides(d, p):
    """Which side of the bow's doubled strip each point belongs to, 0 or 1. The first goes on past the second folded edge."""
    side = np.zeros(len(d["P"]), int)
    side[d["tri"]] = (np.searchsorted(p.edges, d["rc"][d["tri"]][..., 1].mean(1)) % 2)[:, None]
    return side


def charts(parts, pieces):
    """The common one, but the two sides of the bow's loops lie apart in the texture: each has directions of its own, and where they
    share texels along the folded edge, it shows teeth."""
    KINDS[:] = [p.kind for p in pieces]
    sheets, of = [], []
    for d, p in zip(parts, pieces):
        if not hasattr(p, "edges"):
            sheets.append(d)
            of.append(p)
            continue
        side, c, start = sides(d, p), d["rc"][:, 1], d["start"].copy()
        round_ = c.max()                                             # the last column is the first once more
        start[(side == 0) & (c > np.mean(p.edges)), 0] -= start[c == round_, 0].max()
        d["sheets"] = []
        for k in (0, 1):
            m = np.nonzero(side == k)[0]
            _, at, spot = np.unique(np.c_[d["rc"][m, 0], c[m] % round_], axis=0, return_index=True, return_inverse=True)
            new = np.zeros(len(side), int)
            new[m] = spot.ravel()
            e = dict(P=d["P"][m][at], rc=d["rc"][m][at], start=start[m][at], tri=new[d["tri"][side[d["tri"][:, 0]] == k]])
            d["sheets"].append((m, spot.ravel(), e))
            sheets.append(e)
            of.append(p)
    charts_common(sheets, of)
    for d in parts:
        x = 0.0
        if "sheets" in d:
            d["flat"] = np.zeros((len(d["P"]), 2))
        for m, spot, e in d.pop("sheets", ()):
            d["flat"][m] = e["flat"][spot] + [x, 0]
            x += e["flat"][:, 0].max() + ROOM
    return parts


def roomy(c, t, r):
    """A chart with a border of width r round it. The smaller levels of the texture mix what lies side by side, and undyed or
    white cloth in the edge of dark cloth shows as light specks."""
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1)
    e, n = np.unique(e, axis=0, return_counts=True)
    a, b = c[e[n == 1, 0]], c[e[n == 1, 1]]
    u = unit(b - a) * r
    v = u[:, ::-1] * [1, -1]
    box = np.stack([a - u - v, b + u - v, b + u + v, a - u + v], 1)
    i = len(c) + 4 * np.arange(len(box))[:, None]
    return np.r_[c, box.reshape(-1, 2)], np.r_[t, i + [0, 1, 2], i + [0, 2, 3]]


def pack(charts, tris):
    """The common search for a tight texture layout with five workers, or one short search for a draft."""
    from multiprocessing import Pool
    from layout import packed
    charts, tris = zip(*[(c, t) if k == "wool" else roomy(c, t, ROOM) for c, t, k in zip(charts, tris, KINDS)])
    if os.environ.get("CWP_DRAFT"):
        return packed(charts, tris, 0, tries=40)
    with Pool(5) as pool:
        return max(pool.starmap(packed, [(charts, tris, s, 512, 1, 600) for s in range(5)], 1), key=lambda a: a[0])


def settle(parts, pieces, **how):
    """The common one, but the lower corner of each front keeps its place: there all rows meet in one point, and with nothing to
    hold them the pass pushes them out over the hem."""
    was = [d["P"].copy() for d in parts]
    settle_common(parts, pieces, **how)
    for d, p, P in zip(parts, pieces, was):
        if p.name.startswith(("front", "facing")):
            m = np.linalg.norm(P - cloth(p)[0][0, 0], axis=1) < 0.6
            d["P"][m] = P[m]
    lift(parts, pieces)
    for d, p in zip(parts, pieces):                                  # a thin strip in tight folds and few triangles: each point faces as the triangles of its side do
        if hasattr(p, "edges"):
            d["N"] = vertex_normals(d["P"], d["tri"], np.unique(np.c_[np.round(d["P"] / 0.002), sides(d, p)], axis=0, return_inverse=True)[1].ravel())
    return parts


def lift(parts, pieces, room=0.10, steps=12):
    """The loops of the bow lie on the lapels and hang over their edges. Their few flat triangles would cut a corner there and let the
    lapel through: raises them until every spot of them, not only each point, is clear of what is below. The ends lie on the blouse."""
    names = [p.name for p in pieces]
    share = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9) if a + b <= 1 + 1e-9])
    for movers, below in (("bow_end", ("shirt_front_bow",)), ("bow_loop", ("front", "lapel", "collar", "shirt_front_bow", "bow_end"))):
        ground = [d for d, n in zip(parts, names) if n.startswith(below) and n != "collar_stand"]
        n0 = np.cumsum([0] + [len(d["P"]) for d in ground])
        S = np.concatenate([d["P"] for d in ground]), np.concatenate([d["tri"] + o for d, o in zip(ground, n0)])
        for d, n in zip(parts, names):
            if not n.startswith(movers):
                continue
            t, was = d["tri"], d["P"].copy()
            key = np.unique(np.round(was / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()      # doubled points go together
            for _ in range(steps):
                X = np.einsum("kj,tjc->tkc", share, d["P"][t]).reshape(-1, 3)
                front = X - [0, 0, 6.0]                                # how far behind it, seen from the front, the first thing lies
                gap = cast(front, np.tile([0, 0, 1.0], (len(X), 1)), *S, 9.0) - 6.0
                lack = np.where(gap < 2.9, np.clip(room - gap, 0, 1.2), 0).reshape(len(t), -1)
                if lack.max() < 0.01:
                    break
                up = np.zeros(len(was))
                for j in range(3):
                    np.maximum.at(up, key[t[:, j]], (lack * np.minimum(1, 1.6 * share[:, j])).max(1))
                d["P"][:, 2] -= up[key]
            print("%s: raised %d of %d points by up to %.2f cm, still short by %.2f" % (n, (np.abs(d["P"] - was).max(1) > 0.01).sum(), len(was), np.abs(d["P"] - was).max(), lack.max()))


@lru_cache(maxsize=None)
def necklines():
    """The blouse's collar and its band as points, and how high each lies between the lower edge (0) and the fold (1)."""
    from scipy.spatial import cKDTree
    parts = pickle.load(open(WORK + "/parts.pkl", "rb"))
    leaf = np.concatenate([parts["shirt_collar_l"], parts["shirt_collar_r"]])
    up = np.broadcast_to(np.linspace(1, 0, leaf.shape[1]), leaf.shape[:2])
    band = parts["bow_band"]
    rows = np.broadcast_to(np.minimum(np.arange(len(band)) / 14, 1)[:, None], band.shape[:2])
    return {k: (cKDTree(P.reshape(-1, 3)), u.ravel()) for k, P, u in (("collar", leaf, up), ("bow", band, rows))}, parts["bow_knot"].reshape(-1, 3).mean(0)


def with_neck(q, name, most=0.70):
    """How far the blouse's points go with the lowest bone of the neck: most at the fold, not at all at the collar's lower edge, and
    little in front, where a gap would open at the throat. The game's high collars do the same; without it the neck comes through
    the fold when she bends her head."""
    lines, knot = necklines()
    if name.startswith(("bow_knot", "bow_loop", "bow_end")):         # the knot as the band behind it, loops and ends less and less
        s = with_neck(knot[None], "bow_band", most)[0]
        return s * (1 - step((np.linalg.norm(q - knot, axis=1) - 1.2) / 3.0) * (name != "bow_knot"))
    which = ("collar", "bow") if "yoke" in name else ("bow",) if "bow" in name else ("collar",)
    out, turn = 0, np.degrees(np.arctan2(np.abs(q[:, 0]), -q[:, 2] - 3.4))      # 0 in front, 90 at the side
    most = most * (0.3 + 0.7 * step((turn - 10) / 45))
    low = 0.45 * np.exp(-((turn - 42) / 20) ** 2)                    # there she bends her neck over the band and would squash it
    for k in which:
        tree, up = lines[k]
        far, i = tree.query(q)
        share = low + (1 - low) * step(up[i]) if k == "bow" else step(up[i])
        out = out + most * share * (1 if name in ("stand", "bow_band") else 1 - step((far - 0.6) / 1.2)) / len(which)
    return out


def weights(q, p):
    """Bone weights of points of piece p on the standing figure."""
    if p.name != "skirt":
        W = of_common(q, p)
        if p.name == "bow_knot":                                     # stiff: moves as one
            W[:] = W.mean(0)
        if p.kind == "shirt" and not p.name.startswith("cuff"):
            s = with_neck(q, p.name)[:, None]
            W = W * (1 - s) + s * (np.array(BONES) == "bn_sp_cervical")
        return W
    # A tube round both legs: at the sides it goes with the thigh, between them each half shares both, and hardly any of it knows
    # the knee, or it would bend like a trouser leg. Under the jacket it moves as the jacket does.
    x, y = q[:, 0], q[:, 1]
    left = step(x / 19 + 0.5)
    middle = np.exp(-(x / 7.5) ** 2)
    hip = step((90 - y) / 18) * (0.93 - 0.20 * middle)
    knee = 0.72 * step((56 - y) / 27)
    W = np.zeros((len(q), len(BONES)))
    W[:, BONES.index("body_root")] = 1 - hip
    for s, f in (("l", left), ("r", 1 - left)):
        W[:, BONES.index("bn_%s_hip" % s)] = hip * f * (1 - knee)
        W[:, BONES.index("bn_%s_knee" % s)] = hip * f * knee
    k = step((y - 72) / 12)[:, None]
    return W * (1 - k) + torso_weights(q) * k


def grain(parts, pieces):
    """Where each point lies on the cloth, in cm."""
    return {p.name: d["flat"][:, ::-1] * [1, -1] if p.name == "collar" else d["flat"] for d, p in zip(parts, pieces)}


def levelled(G, pieces, d, key):
    """Moves d of the jacket's points, but a belly that sags does not drag the cloth down with it: below the waist every height
    sinks by one measure all round, the one at the side seams, so that hem, pocket flaps and buttons stay level. The points
    slide straight up or down on the surface that d makes, so its form stays."""
    q, S, tri = G["p"], G["stand"], G["tri"]
    names = [p.name for p in pieces]
    body = np.isin(G["piece"], [names.index(k) for k in ("front_l", "front_r", "back")])
    side = body & (np.abs(S[:, 0]) > 13) & (S[:, 1] < WAIST + 4) & (np.abs(S[:, 2] + 1.0) < 9)
    sinks = np.polynomial.Polynomial.fit(q[side, 1], d[side, 1], 2)
    P = q + d
    w = step((WAIST + 2 - q[:, 1]) / 9)
    goal = P[:, 1] * (1 - w) + (q[:, 1] + sinks(q[:, 1])) * w
    out = P - [0, 0, AXIS_Z]
    away = np.hypot(out[:, 0], out[:, 2])                            # distance from the body's upright axis, by angle and height
    new, n = np.zeros((key.max() + 1, 3)), np.zeros(key.max() + 1)
    for i, p in enumerate(pieces):
        m = np.where((G["piece"] == i) & body)[0]
        if not len(m):
            continue
        rc, back_ = G["rc"][m], p.name == "back"
        turn = np.arctan2(out[:, 0], out[:, 2] if back_ else -out[:, 2]) * 16
        lies = (rc >= [p.r0, p.c0]).all(1)                           # not what is turned in at hem and edge: that goes with the line beside it
        top, as_ = m[lies], cKDTree(rc[lies]).query(rc)[1]
        t = tri[np.isin(tri, top).all(1)]
        flat = np.c_[turn, P[:, 1]]
        A, B, C = (flat[t[:, k]][None] for k in range(3))
        X = np.c_[turn[top], goal[top]][:, None]
        cross = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
        area = cross(B - A, C - A)
        area = np.where(np.abs(area) < 1e-9, np.nan, area)
        b, c = cross(X - A, C - A) / area, cross(B - A, X - A) / area
        r = (1 - b - c) * away[t[:, 0]] + b * away[t[:, 1]] + c * away[t[:, 2]]
        r = np.where((b >= -1e-6) & (c >= -1e-6) & (b + c <= 1 + 1e-6), r, np.nan)
        k = np.nanargmin(np.c_[np.abs(r - away[top, None]), np.full(len(top), 1e9)], 1)      # past the end of the cloth it hangs straight down
        more = np.c_[r, away[top]][np.arange(len(top)), k] - away[top]
        move = d[top] + np.c_[out[top, 0] / away[top] * more, goal[top] - P[top, 1], out[top, 2] / away[top] * more]
        np.add.at(new, key[m], move[as_])
        np.add.at(n, key[m], 1)
    d = d.copy()
    done = body & (w > 0)
    d[done] = new[key[done]] / n[key[done], None]
    return d


def at_(a, on):
    """Values for some points, given where `on` is true, as a list for all points."""
    out = np.zeros((len(on),) + a.shape[1:])
    out[on] = a
    return out


def only(G, pieces, which):
    """The game mesh with one of the two blouses ("collar" or "bow"): its points, numbered anew, and its triangles, without those
    that sewing the sleeves in has left with two corners on one spot."""
    a, b, c = np.moveaxis(G["seam"][G["tri"]], 1, 0)
    tri = G["tri"][(a != b) & (b != c) & (c != a)]
    has = np.array([getattr(p, "only", which) == which for p in pieces])[G["piece"]]
    has &= np.isin(np.arange(len(has)), tri)
    new = np.cumsum(has) - 1
    out = dict(G, tri=new[tri[has[tri[:, 0]]]], shapes={s: (p[has], n[has]) for s, (p, n) in G["shapes"].items()})
    out.update({k: v[has] for k, v in G.items() if isinstance(v, np.ndarray) and len(v) == len(has) and k != "tri"})
    return out


def shapes(G, pieces):
    """The suit on every body shape. The jacket and the skirt follow the body, the blouse follows chest and neck as one, and what
    lies on something moves exactly as the triangle under it, so that no layer comes through another."""
    name = np.array([p.name for p in pieces])[G["piece"]]
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist")) for b in BONES])
    share = G["W"][:, arm].sum(1)
    src = body_moves()
    q, tri, key, y = G["p"], G["tri"], G["seam"], G["stand"][:, 1]
    of = lambda *k: np.any([np.char.startswith(name.astype(str), x) for x in k], 0)
    # facings only lie on the fronts: welded to them, they would hold the fronts' edges back. And what lifts the blouse's collar off
    # her would press the band inside it into her neck
    key = np.unique(key + of("facing", "stand") * (key.max() + 1), return_inverse=True)[1].ravel()
    shell, sleeve, ring, skirt = of("front", "back", "sleeve"), of("sleeve"), of("shirt_collar", "stand", "bow_band"), of("skirt")
    blouse, cuff = of("shirt", "stand", "bow"), of("cuff")
    lapels, on = of("lapel", "collar"), of("lapel", "collar", "flap", "button", "facing")
    A = smoother(key, tri)
    N0 = vertex_normals(q, tri, key)
    room = above(q, G["n"], skin())                                  # hems turned inwards look at the skin: leave them out
    hips = step((98 - y) / 8) * (shell & ~sleeve)
    upper = step((y - 103) / 6) * sleeve
    pit = np.exp(-((np.abs(G["stand"]) - [16.5, 116.5, 3.5]) ** 2 @ [1 / 9, 1 / 36, 1 / 16])) * (G["stand"][:, 2] > 0) * shell      # behind the armpit, for arms on the back
    keep = shell | ring | skirt | of("shirt_front", "shirt_yoke")
    chest = of("shirt_front") * step((np.abs(q[:, 0]) - 0.5) / 2) * step((y - 112) / 6)      # its few triangles span the collar bones
    # the inside of the blouse's collar and of the band looks at her neck: what pushes cloth off the skin would push it in there
    within = of("stand") | of("bow_band") & (G["rc"][:, 0] > 15)
    least = np.where(keep & ~within & (room > 0), np.minimum(room + 0.6 * pit + 0.35 * chest, 0.60 + 1.2 * hips + 0.4 * upper + 1.0 * pit + 0.45 * chest), -9)
    part = lambda m: tri[m[tri[:, 0]]]
    edge = np.where(y > BREAK_Y, roll_x(y), edge_x(y))
    lies = of("front_r") & (G["stand"][:, 0] > edge - 2.5) & (G["stand"][:, 2] < -7) & (y < BREAK_Y + 7.0)      # the front under the other one
    over = onto(q[lies], q, part(of("front_l")))
    lies_t = step((G["stand"][:, 0] - edge + 2.5) / 2.5)[lies, None]
    right = of("lapel_r", "flap_r", "facing_r")
    groups = [(on & right, part(of("front_r", "back"))), (on & ~right & ~of("collar"), part(of("front_l", "back"))), (of("collar"), part(shell & ~sleeve)), (of("lining"), part(shell & ~sleeve))]
    groups = [(m, onto(q[m], q, t)) for m, t in groups]
    neck = onto(q[lapels], q, part(of("shirt_collar")))
    wrists = []
    for s in (1, -1):
        E, H = (JOINT[j] * [s, 1, 1] for j in ("elbow", "wrist"))
        past = (q - H) @ (H - E) / np.linalg.norm(H - E)             # cm past the wrist
        m = (sleeve | cuff) & (q[:, 0] * s > 0)
        way = unit(q - H - past[:, None] * (H - E) / np.linalg.norm(H - E))
        outside = (G["n"] * way).sum(1) > 0.5
        tight = m & cuff & outside                                   # the cuff lies closer to the wrist than the sleeve
        wrists.append((m, m & sleeve & (past > -7) & outside, tight, np.minimum(above(q[tight], way[tight], skin()), 0.30), np.where(cuff, 1.0, step((past + 8) / 5)), way))
    shirt = of("shirt_front", "shirt_yoke")                          # past the opening it stays behind the jacket
    behind = onto(q[shirt], q, part(of("front", "back", "lapel", "collar")))
    under_it = tucked(G["stand"][shirt])
    ride = lambda at, d: (d[at[0]] * at[1][..., None]).sum(1)
    near_neck = (1 - step((neck[2] - 1.0) / 3.5))[:, None]
    # how deep the skirt lies under the jacket, and which way out is: there it keeps its place under the jacket's cloth
    covered = np.where(skirt)[0][y[skirt] > HEM]
    lid = onto(q[covered], q, part(of("front", "back")))
    lid_t = step((y[covered] - HEM) / 4.0)[:, None]
    throat = ring & (np.abs(q[:, 0]) < 2.2) & (q[:, 2] < -7)         # where the two halves of the blouse's collar meet
    F, U = follow(q, share, src), follow(q, share, src, 3.2, 0.2)
    near = lambda x, y, z, w: np.exp(-((np.abs(G["stand"][:, 0]) - x) ** 2 + (y - G["stand"][:, 1]) ** 2 / 1.7 + (z - G["stand"][:, 2]) ** 2) / w) * keep
    # a thick arm needs more room behind and before it, a thick neck more where the collar's edge lies on the shoulder
    stout = dict(fat=2.6 * near(16.0, 117.3, 4.4, 13) + 0.6 * near(10.0, 135.5, 1.5, 14) + 0.5 * near(12.0, 132.5, -3.5, 14), thick=1.2 * near(16.0, 117.0, 4.4, 13),
                 infant=1.3 * near(14.5, 118.0, -6.0, 22))
    neckband = part(of("shirt_collar"))
    room = above(q, G["n"], (q, neckband))
    clear = np.where(lapels & (room > 0) & (room < 2.4), np.minimum(room, 0.45), -9)      # the jacket's collar over the blouse's
    # what of the blouse lies under its collar or band stays there: how deep, at most 3 mm
    under_ring = []
    for m, lid_ in ((of("shirt_front") & ~of("shirt_front_bow"), of("shirt_collar")), (of("shirt_yoke"), of("shirt_collar")), (of("shirt_yoke"), of("bow_band")), (of("shirt_front_bow"), of("bow_band"))):
        deep = -above(q[m], G["n"][m], (q, part(lid_)))
        under_ring.append((np.where(m)[0][(deep > 0) & (deep < 1.5)], part(lid_), np.minimum(deep, 0.30)[(deep > 0) & (deep < 1.5)]))
    # the band inside the collar goes with it, all at the fold and less and less below
    band, leaf = np.where(of("stand"))[0], np.where(of("shirt_collar"))[0]
    row, column = G["rc"][band].T
    rim = band[row == row.max()][np.unique(column, return_inverse=True)[1]]
    fold = leaf[cKDTree(G["stand"][leaf]).query(G["stand"][rim])[1]]
    # the bow's ends lie on the blouse, its loops on lapels, blouse and ends, and go with them, but where they come out of the knot
    # they go with that
    middle, bow = q[name == "bow_knot"].mean(0), []
    for m, under in ((of("bow_end"), of("shirt_front_bow")), (of("bow_loop"), of("lapel", "collar", "front", "shirt_front_bow", "bow_end") & ~of("collar_stand"))):
        under = part(under)
        lie = onto(q[m], q, under)
        up = unit((G["n"][lie[0]] * lie[1][..., None]).sum(1))
        up = unit(smooth(at_(up, m), A, key, 12))[m]                 # away from what is under them
        bow.append((m, under, lie, up, np.minimum(above(q[m], up, (q, under)), 0.25), step((np.linalg.norm(q[m] - middle, axis=1) - 1.2) / 3.0)[:, None]))
    G["shapes"] = {}
    for s in F:
        d = np.zeros_like(q)
        d[shell] = smooth(np.where(shell[:, None], F[s], 0), A, key, 6)[shell]
        d = levelled(G, pieces, d, key)
        d[blouse] = U[s][blouse]
        d[skirt] = smooth(np.where(skirt[:, None], F[s], 0), A, key, 10)[skirt]
        t = np.clip(step((np.abs(q[:, 0]) - 1.2) / 4.0) + step((128.5 - q[:, 1]) / 6) + step((q[:, 2] + 10.0) / 4), 0, 1)[blouse, None]
        p, n = q[throat], np.tile([0, 0.3, -0.954], (throat.sum(), 1))
        close = d[throat].mean(0)                                    # it stays closed, and off the skin
        close = close + n[0] * np.clip(np.max(np.minimum(above(p, n, skin()), 0.4) - above(p + close, n, skin(s))), 0, 3)
        d[blouse] += (close - d[blouse]) * (1 - t)
        d = np.where(keep[:, None], keep_clear(q + d, tri, key, N0, G["n"], A, skin(s), least + stout.get(s, 0)) - q, d)
        d[lies] += (ride(over, d) - d[lies]) * lies_t
        d[covered] += (ride(lid, d) - d[covered]) * lid_t
        for m, at in groups:
            d[m] = ride(at, d)
        d[lapels] += (ride(neck, d) - d[lapels]) * near_neck
        d[lapels] = (keep_clear(q + d, tri, key, N0, G["n"], A, ((q + d).copy(), neckband), clear) - q)[lapels]
        for k in ("flap_l", "flap_r"):                               # a pocket flap does not get shorter where the cloth under it does
            m = name == k
            r = np.clip((G["rc"][m, 0] - 5) / (np.ptp(G["rc"][m, 0]) - 10), 0, 1)
            long = lambda a: a[r == 1].mean(0) - a[r == 0].mean(0)
            was, now = long(q[m]), long((q + d)[m])
            d[m] += unit(now) * (np.linalg.norm(was) - np.linalg.norm(now)) * r[:, None] + G["n"][m] * 0.35 * r[:, None] * abs(np.linalg.norm(was) - np.linalg.norm(now))
        for m, near_end, tight, off, k, way in wrists:               # the sleeve's end and the cuff keep their form: one even stretch for both
            X = np.c_[q, np.ones(len(q))]
            even = X @ np.linalg.lstsq(X[near_end], d[near_end], rcond=None)[0]
            lack = np.clip(0.45 - above((q + even)[near_end], way[near_end], skin(s)), 0, 2)
            lack = max(lack.max(), np.clip(off - above((q + even)[tight], way[tight], skin(s)), 0, 2).max())
            d[m] += ((even + way * lack - d) * k[:, None])[m]
        d[shirt] += (ride(behind, d) - d[shirt]) * under_it
        for m, over_it, deep in under_ring:
            for _ in range(3):
                d[m] -= G["n"][m] * np.clip(above((q + d)[m], G["n"][m], (q + d, over_it)) + deep, 0, 1.5)[:, None]
        for k, p in enumerate(pieces):
            if p.kind == "button" or p.name == "bow_knot":
                m = G["piece"] == k
                d[m] = d[m].mean(0)
        knot = d[name == "bow_knot"].mean(0)
        for m, under, lie, up, high, free in bow:
            d[m] = knot + (smooth(at_(ride(lie, d), m), A, key, 12)[m] - knot) * free
            for _ in range(4):                                       # and nothing comes through them from below
                need = np.clip(high - above((q + d)[m], up, (q + d, under)), 0, 2)
                need = np.maximum(smooth(at_(need[:, None], m), A, key, 4)[m, 0], need)
                d[m] += up * need[:, None]
        d[band] += (d[fold] - d[rim]) * ((row / row.max()) ** 2)[:, None]
        P = q + d
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))


HEM = 80.5                                                           # above it the jacket covers the skirt
WAIST = 104.0
AXIS_Z = -2.0

if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    report(G, pieces)
