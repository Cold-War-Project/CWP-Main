"""The game mesh of the woman's suit: the common gamemesh.py with her body, a skirt instead of trousers, and what the shapes of
her body do to it (two more than the man has: the bust). Step 4: writes game.pkl. CWP_DRAFT=1 packs the texture in seconds, not as well."""
import os
import pickle

import numpy as np

from gameview import BUST
from hers import hers

hers(globals(), main=False,
     swap=[('female_body_bs_%s.mesh" % s)', 'female_body_bs_%s.mesh" % BUST.get(s, s))'), ('female_body_bs_%s.mesh" % k)', 'female_body_bs_%s.mesh" % BUST.get(k, k))'),
           ("HEAD_AT[1] < 157)", "HEAD_AT[1] < 147)"), ("HEAD_AT[1] < 152)", "HEAD_AT[1] < 142)")])

of_common, settle_common, charts_common = weights, settle, charts
KINDS = []                                                           # of the pieces, in the order of the charts
ROOM = 0.67                                                          # cm that blouse, buttons and lining keep from the wool in the texture


def charts(parts, pieces):
    KINDS[:] = [p.kind for p in pieces]
    return charts_common(parts, pieces)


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
    return parts


def weights(q, p):
    """Bone weights of points of piece p on the standing figure."""
    if p.name != "skirt":
        return of_common(q, p)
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


def shapes(G, pieces):
    """The suit on every body shape. The jacket and the skirt follow the body, the blouse follows chest and neck as one, and what
    lies on something moves exactly as the triangle under it, so that no layer comes through another."""
    name = np.array([p.name for p in pieces])[G["piece"]]
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist")) for b in BONES])
    share = G["W"][:, arm].sum(1)
    src = body_moves()
    q, tri, key, y = G["p"], G["tri"], G["seam"], G["stand"][:, 1]
    of = lambda *k: np.any([np.char.startswith(name.astype(str), x) for x in k], 0)
    # facings only lie on the fronts: welded to them, they would hold the fronts' edges back
    key = np.unique(key + of("facing") * (key.max() + 1), return_inverse=True)[1].ravel()
    shell, sleeve, ring, skirt = of("front", "back", "sleeve"), of("sleeve"), of("shirt_collar", "stand"), of("skirt")
    blouse, cuff = of("shirt", "stand"), of("cuff")
    lapels, on = of("lapel", "collar"), of("lapel", "collar", "flap", "button", "facing")
    A = smoother(key, tri)
    N0 = vertex_normals(q, tri, key)
    room = above(q, G["n"], skin())                                  # hems turned inwards look at the skin: leave them out
    hips = step((98 - y) / 8) * (shell & ~sleeve)
    upper = step((y - 103) / 6) * sleeve
    pit = np.exp(-((np.abs(G["stand"]) - [16.5, 116.5, 3.5]) ** 2 @ [1 / 9, 1 / 36, 1 / 16])) * (G["stand"][:, 2] > 0) * shell      # behind the armpit, for arms on the back
    keep = shell | ring | skirt | of("shirt_front")
    chest = of("shirt_front") * step((np.abs(q[:, 0]) - 0.5) / 2) * step((y - 112) / 6)      # its few triangles span the collar bones
    least = np.where(keep & (room > 0), np.minimum(room + 0.6 * pit + 0.35 * chest, 0.60 + 1.2 * hips + 0.4 * upper + 1.0 * pit + 0.45 * chest), -9)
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
    shirt = of("shirt_front")                                        # past the opening it stays behind the jacket
    behind = onto(q[shirt], q, part(of("front", "lapel", "collar")))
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
        for k, p in enumerate(pieces):
            if p.kind == "button":
                m = G["piece"] == k
                d[m] = d[m].mean(0)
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
