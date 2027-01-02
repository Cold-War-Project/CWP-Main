"""The safari suit's game mesh: the suit's step for a jacket that is closed up to a short V. What is sewn on it takes its bones and its body shapes
from the cloth below; the collar lies on that cloth, only its fold behind goes with the neck, and the strip inside it goes down into the skin. The cloth under pockets and
collar stays in the mesh until all is done; only then the triangles that nobody can see are left out. Step 4. (After the Zhongshan suit's.)

    python3 run.py safari gamemesh [draft]                        draft: the texture layout is searched for a moment only
"""
import hashlib
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

import neck
from form import covered
from garment import common
from pieces import INSIDE
from ride import glued, moved, poses

# A sleeve is sewn to the trunk at its armhole only. Joined wherever two borders come near each other, a sleeve that hung beside the side
# seam was sewn to that as well, 4 cm further down, and a raised arm pulled the jacket's side open.
common(globals(), lines=[("            m = dist < reach\n", "            m = (dist < reach) & ((d['rc'][:, 0] < 12) | (not p.name.startswith('sleeve')))\n"),
                         ("        w = (a[:, None] / len(W) * sure).ravel()\n", "        w = (a[:, None] / len(W) * sure * np.where(turned_under(p, rc), 0.02, 1)).ravel()\n")])

TRUNK, NECK = ("front_l", "front_r", "back"), ("collar", "inner")
RIDES = [("%s_%s" % (k, t), ("front_" + t, "back")) for t in "lr" for k in ("bag_breast", "flap_breast", "bag_side", "flap_side")]      # what moves with the cloth below it
BUTTONS = [("button_%d" % i, ("front_l",)) for i in range(4)] + [("button_%s_%s" % (k, t), ("flap_%s_%s" % (k, t),)) for t in "lr" for k in ("breast", "side")]
FIRM = 2.4, 4.6                                                      # the cloth stays stiff so many cm round a front button, and is soft again there
WORKERS = 2                                                          # searches for the texture layout side by side


def turned_under(p, rc):
    """Which places lie on the turned edge of a piece, behind its rounding. The mesh is settled on the cloth by all its places alike, and the wide
    strip that goes in there pushed the edge itself out, by up to 0.3 cm: the collar's fold stood off like a lip."""
    (r, c), e = np.moveaxis(rc, -1, 0), 1.01
    if p.name.startswith("sleeve"):
        return r > len(p.P) - INSIDE - 4                             # of its hem the rows from the third on
    if not hasattr(p, "core"):
        return (c < p.c0 - e) & (p.name == "front_l") if hasattr(p, "c0") else np.zeros(r.shape, bool)
    return (r < p.r0 - e) | (c < p.c0 - e) | (r > p.r0 + p.core[0] - 1 + e) | (c > p.c0 + p.core[1] - 1 + e)


def starts(names, *k):
    return np.any([np.char.startswith(np.asarray(names).astype(str), x) for x in k], 0)


def ride(at, d):
    return (d[at[0]] * at[1][..., None]).sum(1)


def smooth_wrist(G, name, cm=9.0):
    """Which way the four-cornered places near a sleeve's end are cut in two. The sleeve turns with the hand there, and a crossed arm wrings the mesh: along
    some diagonals it broke into dents of up to 140 degrees, which the game's shading of corners (SSAO) drew as short dark strokes beside the cuff, whatever
    the textures were. Of two diagonals the one is taken that dents less over all of the game's poses, its four neighbours counted too."""
    A, much = poses()
    for k in ("sleeve_l", "sleeve_r"):
        rows = G["rc"][:, 0]
        low = rows[name == k].max() - INSIDE - 3                     # the turned edge; 6 rows are about 1 cm
        on = (name == k) & (rows >= low - 6 * cm) & (rows <= low)
        pick = np.where(on[G["tri"]].all(1))[0]
        ids, T = np.unique(G["tri"][pick], return_inverse=True)
        T, flat = T.reshape(-1, 3), G["flat"][ids]
        P = moved(A, G["W"][ids], G["stand"][ids]).transpose(1, 0, 2)      # point, pose, xyz
        face = lambda a, b, c: unit(np.cross(P[b] - P[a], P[c] - P[a]))      # noqa: F821
        turn = lambda a, b, c: cross2(flat[b] - flat[a], flat[c] - flat[a])      # noqa: F821
        way = np.sign(np.median([turn(*t) for t in T]))

        def dent(a, f, g, e):
            """Of an edge at point a between the faces f and g, e the far corner of g: how sharply it bends inwards, squared, over the poses."""
            inwards = ((P[e] - P[a]) * f).sum(-1) > 0
            return float((much * inwards * np.arccos(np.clip((f * g).sum(-1), -1, 1)) ** 2).sum())
        before, done = None, 0
        for _ in range(20):
            at = {(t[i], t[(i + 1) % 3]): (j, t[(i + 2) % 3]) for j, t in enumerate(T.tolist()) for i in range(3)}
            F = [face(*t) for t in T]
            whole = sum(dent(a, F[i], F[at[b, a][0]], at[b, a][1]) for (a, b), (i, _) in at.items() if a < b and (b, a) in at)
            before = whole if before is None else before
            used, gains = set(), []
            for (a, b), (i, c) in at.items():
                if a > b or (b, a) not in at:
                    continue
                j, e = at[b, a]
                if (c, e) in at or (e, c) in at or min(way * turn(a, e, c), way * turn(e, b, c)) < 0.12 * np.linalg.norm(flat[c] - flat[e]) ** 2 * 0.5:
                    continue                                         # no proper four-cornered place
                f, g = face(a, e, c), face(e, b, c)
                near = [(at[y, x], new, old, x) for x, y, new, old in ((c, a, f, F[i]), (b, c, g, F[i]), (a, e, f, F[j]), (e, b, g, F[j])) if (y, x) in at]
                was = dent(a, F[i], F[j], e) + sum(dent(x, old, F[n], o) for (n, o), new, old, x in near)
                now = dent(c, f, g, b) + sum(dent(x, new, F[n], o) for (n, o), new, old, x in near)
                if now < was - 1e-3:
                    gains.append((was - now, i, j, a, b, c, e, [n for (n, _), *_ in near]))
            for gain, i, j, a, b, c, e, near in sorted(gains, key=lambda x: (-x[0], x[1:3])):
                if used & {i, j, *near}:
                    continue
                T[i], T[j] = (a, e, c), (e, b, c)
                used |= {i, j, *near}
                done += 1
            if not used:
                break
        G["tri"][pick] = ids[T]
        print("  %s: %d diagonals near its end turned, its dents over all poses %.0f before, %.0f after" % (k, done, before, whole))


def edge_in(parts, pieces):
    """Low in the skirt the left front's turned edge stays where the fine cloth has it. Little holds it while the mesh settles, and near the hem it had
    swung out by 0.3 cm: a dark wedge beside the corner."""
    p, d = next((p, d) for p, d in zip(pieces, parts) if p.name == "front_l")
    (r, c), P = d["rc"].T, d["P"]
    at = lambda k: p.at(p.P, r[k], c[k])
    i, j = np.where((c < 1) & (P[:, 1] < 84))[0], np.where((c > 1) & (c < p.c0 - 1))[0]
    j = j[np.abs(r[i][:, None] - r[j][None]).argmin(1)]
    P[i] = P[j] + at(i) - at(j)


def on_top(G, name, least=0.16):
    """The collar's edge lies on the jacket's game mesh all along. Both meshes have corners of their own: at the back corners of the neck one of
    the jacket's came out over the edge."""
    q, tri, collar = G["stand"], G["tri"], np.where(name == "collar")[0]
    ground, (r, c) = tri[np.isin(name[tri[:, 0]], TRUNK)], G["rc"][collar].T
    rows, lines = np.unique(np.round(r, 1)), np.unique(np.round(c, 1))
    lack = np.zeros(len(rows))
    for line in lines[-3:-1]:                                        # its edge, and where it turns in
        i = collar[np.abs(c - line) < 0.06]
        i = i[np.argsort(G["rc"][i, 0])]
        f = np.linspace(0, 1, 9)[:, None, None]
        s = (q[i[:-1]] * (1 - f) + q[i[1:]] * f).transpose(1, 0, 2).reshape(-1, 3)
        at = onto(s, q, ground)                                      # noqa: F821
        h = ((s - ride(at, q)) * unit(ride(at, G["stand_n"]))).sum(1).reshape(-1, 9)      # noqa: F821
        need, a = np.clip(least - h, 0, 0.4).max(1), np.searchsorted(rows, np.round(G["rc"][i, 0], 1))
        np.maximum.at(lack, a[:-1], need), np.maximum.at(lack, a[1:], need)
    where = q[collar[np.abs(c - lines[-3]) < 0.06]]
    at = np.round(G["rc"][collar[np.abs(c - lines[-3]) < 0.06], 0], 1)
    under = np.interp(rows, *(a[np.argsort(at)] for a in (at, covered(-where[:, 0], where[:, 1]) * (where[:, 2] < -9))))
    lack[under > -0.4] = 0                                           # the right lapel's beginning goes in under the left front
    up = np.interp(r, rows, lack) * np.interp(c, [lines[-6], lines[-4], lines[-2], lines[-1]], [0, 1, 1, 0])
    at = onto(q[collar], q, ground)                                  # noqa: F821
    q[collar] += unit(ride(at, G["stand_n"])) * up[:, None]          # noqa: F821
    print("  the collar's edge: lifted off the jacket by at most %.2f cm, at %d of %d rows" % (lack.max(), (lack > 0).sum(), len(rows)))


def up_the_neck(V, line):
    """Of points round the neck: 0 where the collar lies on the jacket, 1 from its fold on. line: the seam between the two, from the middle in
    front to the middle behind."""
    round_ = lambda q: np.arctan2(np.abs(q[:, 0]), -(q[:, 2] + 3.5))
    line = line[line[:, 0] > 0.3]
    return step((V[:, 1] - np.interp(round_(V), round_(line), line[:, 1]) - 0.2) / 2.7)      # noqa: F821


# ---------------------------------------------------------------- everything together
def build(pieces, J, X):
    from suit_parts import neck_line
    armhole(J, X)                                                    # noqa: F821
    parts = []
    for p in pieces:
        hide, p.hide = p.hide, np.zeros_like(p.hide)
        parts.append(points(p))                                      # noqa: F821
        p.hide = hide
    join(parts, pieces)                                              # noqa: F821
    whole = [i for i, p in enumerate(pieces) if p.kind != "button"]
    settle([parts[i] for i in whole], [pieces[i] for i in whole])    # noqa: F821
    edge_in(parts, pieces)
    charts(parts, pieces)                                            # noqa: F821
    show = [~(p.at(p.hide[..., None].astype(float), *d["rc"].T)[:, 0] > 0.5)[d["tri"]].all(1) for d, p in zip(parts, pieces)]
    dens = [p.dense for p in pieces]                                 # texture: more room where the camera looks
    scale, place = pack([d["flat"] * k for d, k in zip(parts, dens)], [d["tri"][s] for d, s in zip(parts, show)])
    uv, uv1, on_cloth = [], [], grain(parts, pieces)                 # noqa: F821
    for d, p, k, (q, o) in zip(parts, pieces, dens, place):
        uv.append(turned(d["flat"] * k, q) * scale + o)              # noqa: F821
        uv1.append(on_cloth[p.name] / CM_PER_REPEAT)                 # noqa: F821
        d["turns"], d["px"] = q, scale * k * SIZE                    # noqa: F821
    n0 = np.cumsum([0] + [len(d["P"]) for d in parts])
    G = dict(stand=np.concatenate([d["P"] for d in parts]), stand_n=np.concatenate([d["N"] for d in parts]), uv=np.concatenate(uv), uv1=np.concatenate(uv1),
             tri=np.concatenate([d["tri"] + o for d, o in zip(parts, n0)]), piece=np.repeat(np.arange(len(parts)), np.diff(n0)), rc=np.concatenate([d["rc"] for d in parts]),
             px=[d["px"] for d in parts], names=[p.name for p in pieces], flat=np.concatenate([d["flat"] for d in parts]), turns=[d["turns"] for d in parts])
    name = np.array(G["names"])[G["piece"]]
    on_top(G, name)
    line = (neck_line(dict(jacket=J, laid=X), 1) + neck_line(dict(jacket=J, laid=X), -1)) / 2
    seam = G["seam"] = np.unique(np.round(G["stand"] / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    n = np.bincount(seam)
    even = lambda W: np.stack([np.bincount(seam, W[:, b]) / n for b in range(W.shape[1])], 1)[seam]      # points of a seam move as one
    W = np.concatenate([weights(d["P"], p) for d, p in zip(parts, pieces)])      # noqa: F821
    m = np.isin(name, TRUNK)
    W[m] = evened(skirt(W[m], G["stand"][m]), G["stand"][m])
    W = on_the_cloth(G, four(even(W))[2], name, line)                # noqa: F821
    G["ix"], G["w"], W = four(even(W))                               # noqa: F821
    M = matrices(**FLEX)                                             # noqa: F821
    B = np.linalg.inv(blend(W, M))                                   # noqa: F821
    G["p"] = np.einsum("vij,vj->vi", B[:, :3, :3], G["stand"]) + B[:, :3, 3]
    G["W"], G["n"] = W, back(G["stand_n"], W, M)                     # noqa: F821
    elbows(G, pieces)                                                # noqa: F821
    smooth_wrist(G, name)
    pattern(G, pieces)                                               # noqa: F821
    shapes(G, pieces, name, line)
    return seen(G, np.concatenate(show))


def seen(G, show):
    """Without the triangles that nobody can see, and without those of no area: where the sleeve meets the armhole two corners can fall together."""
    a = G["stand"][G["tri"]]
    flat = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) < 1e-5
    print("  left out: %d hidden triangles, %d without area" % ((~show).sum(), (flat & show).sum()))
    show = show & ~flat
    tri = G["tri"][show]
    keep, inv = np.unique(tri, return_inverse=True)
    for k in ("stand", "stand_n", "uv", "uv1", "piece", "rc", "flat", "seam", "ix", "w", "W", "p", "n"):
        G[k] = G[k][keep]
    G["made"] = {k: a[keep] for k, a in G["made"].items()}
    G["shapes"] = {s: (p[keep], n[keep]) for s, (p, n) in G["shapes"].items()}
    G["seam"] = np.unique(G["seam"], return_inverse=True)[1].ravel()
    G["tri"] = inv.reshape(-1, 3)
    return G


def pack(charts, tris, seeds=range(4)):
    """As the common one, with fewer workers: other work goes on beside this. The same charts keep the layout of the last run."""
    from layout import packed
    draft = "draft" in sys.argv
    mark = hashlib.sha256(b"".join(np.round(c, 3).tobytes() + t.tobytes() for c, t in zip(charts, tris)) + bytes([draft])).hexdigest()
    store = Path(WORK) / "layout.pkl"                                # noqa: F821
    if store.exists():
        was, found = pickle.loads(store.read_bytes())
        if was == mark:
            return found
    if draft:
        found = packed(charts, tris, 0, tries=60)
    else:
        with Pool(WORKERS) as pool:
            found = max(pool.starmap(packed, [(charts, tris, s) for s in seeds], 1), key=lambda a: a[0])
    store.write_bytes(pickle.dumps((mark, found)))
    return found


# ---------------------------------------------------------------- bones
HIPS = [BONES.index(b) for b in ("body_root", "bn_l_hip", "bn_r_hip")]      # noqa: F821
STRIP = 2.6                                                          # half of the width in which the fronts lie over each other, and a little more


def skirt(W, q):
    """The skirt is closed in front. There it goes with the thighs the more, the lower it is, and its middle with both of them alike, so that
    the left front stays on the right one when the legs part and the pockets keep their form. (From the field jacket.) Behind it goes with
    the thigh from higher up, as the suits' does: the seat of the trousers came out through it when a leg stood back."""
    x, y, z = q.T
    back = step((z + 7) / 10)[:, None]                               # noqa: F821
    def legs(g, left):
        return np.stack([1 - g, g * left, g * (1 - left)], 1)
    front = legs(0.92 * step((102 - y) / 24), 0.5 + 0.5 * np.sign(x) * step((np.abs(x) - STRIP) / 11))      # noqa: F821
    behind = legs(0.95 * step((99 - y) / 16) * step(np.abs(x) / 9 + 0.35), step(x / 13 + 0.5))      # noqa: F821
    W, all_ = W.copy(), W[:, HIPS].sum(1, keepdims=True)
    W[:, HIPS] = all_ * (front * (1 - back) + behind * back)
    return W


def evened(W, q, wide=2.0):
    """Below the armpit the arm's share runs out evenly. At its back corner it fell from two thirds to a tenth within 2 cm: over a raised arm the
    cloth there turned inside out, and the game draws nothing where one looks at the back of it."""
    x, y, _ = q.T
    seam = cKDTree(np.concatenate([LOOP[1], LOOP[-1]])).query(q)[0]   # noqa: F821
    k = step((np.abs(x) - 10) / 3) * step((y - 111) / 4) * step((129 - y) / 3) * step((seam - 0.4) / 1.5)      # noqa: F821
    m, near = k > 0, cKDTree(q)
    W = W.copy()
    d, i = near.query(q[m], 40, distance_upper_bound=3 * wide)
    w = np.where(np.isfinite(d), np.exp(-0.5 * (d / wide) ** 2), 0)
    soft = (w[..., None] * W[np.minimum(i, len(q) - 1)]).sum(1) / w.sum(1, keepdims=True)
    W[m] += (soft - W[m]) * k[m, None]
    return W


def firm(V, W, name):
    """Where a front button is sewn on, both fronts move as one piece with it. In a deep bow the cloth folded up under the buttons and they sank in; now
    it folds between them, where two rows of the mesh share the bend. (From the double-breasted suit.)"""
    m = np.where(np.isin(name, ("front_l", "front_r")))[0]
    for n, _ in BUTTONS[:4]:
        at = V[name == n].mean(0)
        d = (V[m] - at)[:, :2]
        r = np.hypot(*d.T) + 9 * (V[m, 2] > 0)
        w = np.exp(-(r / 0.8) ** 2) * (name[m] == "front_l")
        k = step((FIRM[1] - r) / (FIRM[1] - FIRM[0]))[:, None]       # noqa: F821
        W[m] = W[m] * (1 - k) + (w[:, None] * W[m]).sum(0) / w.sum() * k


def under_pockets(V, W, name, wide=4.5):
    """Under the breast pockets and their flaps the cloth goes evenly with breast and arm. Near the armhole the arm's share rose so fast that a raised
    arm pulled the flap's outer corner up into a point. What is sewn on follows the cloth, so it is evened out there and nowhere else."""
    was = W.copy()
    for s in "lr":
        m = np.where(name == "front_" + s)[0]
        d = cKDTree(V[np.isin(name, ("bag_breast_" + s, "flap_breast_" + s))]).query(V[m])[0]
        seam = cKDTree(np.concatenate([LOOP[1], LOOP[-1]])).query(V[m])[0]      # noqa: F821
        k = step((4.0 - d) / 3.0) * step((seam - 0.3) / 1.5)         # noqa: F821
        w = np.exp(-0.5 * (np.linalg.norm(V[m][:, None] - V[m][None], axis=2) / wide) ** 2) * np.exp(-d / 3)      # most by what lies under the pocket itself
        soft = w @ was[m] / w.sum(1, keepdims=True)
        W[m] = was[m] + (soft - was[m]) * k[:, None]


def turned_hem(G, W, name):
    """The hem's turned edge goes with the cloth's lower edge. It lies deeper, and where the bones change fast it took others than the face: the
    right front's came out through it in a thin dark line when a leg stood forward."""
    r, c = G["rc"].T
    for n in TRUNK:
        m = np.where(name == n)[0]
        low, edge = m[r[m] < 1], m[(r[m] > 1) & (r[m] < 6)]
        W[low] = W[edge[np.abs(c[low][:, None] - c[edge][None]).argmin(1)]]


def under_left(q):
    """How far points of the right side go with the left front over them: 0 where they lie free, 1 where it covers them."""
    return step((covered(-q[:, 0], q[:, 1]) + 1.6) / 2.0) * (q[:, 2] < -5)      # noqa: F821


def on_the_cloth(G, W, name, line):
    """What is sewn on goes with the cloth in every pose, a button as one piece, and the right front with the left one over it. So does the collar; only
    its fold beside and behind the neck goes with the breast bone alone, as stand collars do in the game: it keeps its form while the
    shoulders move. The strip inside the collar goes from that fold over to the skin."""
    V, W, (A, much) = G["stand"], W.copy(), poses()
    part = lambda *k: G["tri"][np.isin(name[G["tri"][:, 0]], k)]
    m = np.where(name == "front_r")[0]
    k = under_left(V[m])
    m, k = m[k > 0], k[k > 0, None]
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("front_l")), W) * k      # noqa: F821
    under_pockets(V, W, name)
    firm(V, W, name)
    turned_hem(G, W, name)
    for n, base in RIDES + BUTTONS:
        m = name == n
        q = V[m].mean(0, keepdims=True) if n.startswith("button") else V[m]
        t, b, _ = onto(q, V, part(*base))                            # noqa: F821
        W[m] = glued(A, much, q, V, W, t, b)
    m = np.isin(name, NECK)
    t, b, _ = onto(V[m], V, part(*TRUNK))                            # noqa: F821
    k = up_the_neck(V[m], line)[:, None]
    W[m] = glued(A, much, V[m], V, W, t, b) * (1 - k)
    W[m, BONES.index("bn_sp_thoracic")] += k[:, 0]                   # noqa: F821
    m = np.where(name == "inner")[0]
    t = step(G["rc"][m, 0] / 5)[:, None]                             # noqa: F821
    W[m] = W[m] * (1 - t) + of_skin(V[m]) * t
    m = name == "throat"
    W[m] = of_skin(V[m])
    m = name == "lining"
    W[m] = ride(onto(V[m], V, part(*TRUNK)), W)                      # noqa: F821
    x, y, z = V.T                                                    # the seam of the trousers' seat goes with the jacket over it: it came out when a leg stood back
    k = starts(name, "trousers") * step((y - 76) / 5) * step((6 - np.abs(x)) / 4) * step(z / 6)      # noqa: F821
    m = k > 0
    W[m] = W[m] * (1 - k[m, None]) + ride(onto(V[m], V, part("back")), W) * k[m, None]      # noqa: F821
    return W


def of_skin(q, near=6):
    """Bone weights of the body's skin round points q of the standing figure."""
    from stand import BODY, BODY_W, posed
    from suit_drape import FLEX
    d, i = cKDTree(posed(BODY.p, BODY_W, matrices(**FLEX))).query(q, near)      # noqa: F821
    w = 1 / (d + 0.3) ** 2
    return (BODY_W[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)


# ---------------------------------------------------------------- body shapes
SPREAD = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 6) for b in np.linspace(0, 1, 6) if a + b < 1.001])      # places on a triangle
BAGS = tuple("bag_%s_%s" % (k, t) for k in ("breast", "side") for t in "lr")
OVER = [("bag", TRUNK), ("flap", TRUNK + BAGS), ("collar", TRUNK)]   # what may not be pierced by what it is sewn on, in this order


class Layers:
    """Keeps what is sewn on above the cloth under it. Both have points of their own: where a body shape makes the cloth
    bulge between them, it would come through. Every place of the upper piece's outer face knows its place on the outer face
    of the lower one; heights are measured, and pieces lifted, straight away from the trunk below them all. (From the field jacket.)"""

    def __init__(self, q, N, tri, name, least=0.10):
        first, face = name[tri[:, 0]], unit(np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]]))      # noqa: F821
        self.tri, self.jobs, self.most = tri, [], 0
        ground = tri[np.isin(first, TRUNK)]
        for top, base in OVER:
            looks = lambda t, f: (unit(ride(onto(q[t].mean(1), q, ground), N)) * f).sum(1)      # noqa: F821  (1: a face turned outwards)
            own, low = starts(first, top), np.isin(first, base)
            out = looks(tri, face) > 0.6
            t, under, m = tri[own & out], tri[low & out], np.unique(tri[own])
            s = np.einsum("kj,tjc->tkc", SPREAD, q[t]).reshape(-1, 3)
            outer = np.unique(t)
            near = outer[np.linalg.norm(q[m][:, None] - q[outer][None], axis=2).argmin(1)]      # rims and inner sides go with the outer face
            job = dict(t=t, at=onto(s, q, under), up=onto(s, q, ground), m=m, near=near, way=onto(q[m], q, ground))      # noqa: F821
            h = self.height(q, N, job)
            # the game adds shapes up, an old heavy man has two of them: each may use up half of the plain figure's height at most.
            # Where a piece dives into a seam it goes on doing so; what lies beside the cloth and not over it is left alone
            v = s - ride(job["at"], q)
            beside = np.linalg.norm(v - h[:, None] * unit(ride(job["up"], N)), axis=1) > 0.4      # noqa: F821
            job["want"] = np.where((np.abs(h) < 2.5) & ~beside, np.where(h > least, least + 0.5 * (h - least), h - 0.01), -9)
            self.jobs.append(job)

    def height(self, P, N, job):
        s = np.einsum("kj,tjc->tkc", SPREAD, P[job["t"]]).reshape(-1, 3)
        return ((s - ride(job["at"], P)) * unit(ride(job["up"], N))).sum(1)      # noqa: F821

    def lift(self, P, normals, seam):
        """P with the pierced places lifted off the cloth under them. normals: gives the normals of points P."""
        P = P.copy()
        for job in self.jobs:
            t, m, N = job["t"], job["m"], normals(P)
            way, gone = unit(ride(job["way"], N)), np.zeros(len(m))  # noqa: F821
            for _ in range(8):
                lack = np.clip(job["want"] - self.height(P, N, job), 0, None)
                if lack.max() < 0.01:
                    break
                lack = lack.reshape(len(t), -1)
                up = np.zeros(len(P))
                for k in range(3):                                   # a corner answers for what lies near it
                    np.maximum.at(up, t[:, k], (lack * np.minimum(1.5 * SPREAD[:, k], 1.0)).max(1))
                w = np.zeros(seam.max() + 1)
                np.maximum.at(w, seam[m], up[job["near"]])
                more = np.minimum(w[seam[m]], 1.5 - gone)
                P[m] += way * more[:, None]
                gone += more
            self.most = max(self.most, gone.max())
        return P


class Feet:
    """What has to stay below other cloth on every body shape: the last line of what is turned in round collar, bags and flaps (on a heavy man's
    right shoulder it had come out, and one looked in between the two)."""

    def __init__(self, G, pieces, name):
        q, N, tri, (r, c) = G["p"], G["n"], G["tri"], G["rc"].T
        self.jobs = []                                               # points, what they stay below, and by how much if they were as deep on the plain build
        for top, base in OVER:
            for p in [p for p in pieces if p.name.startswith(top)]:
                R, C = p.P.shape[:2]
                end = c > C - 1.5
                if top == "collar":
                    end |= ((r < 0.5) | (r > R - 1.5)) & (c > p.c0)
                else:
                    end |= (c < 0.5) | (r > R - 1.5) | (r < 0.5) & (top == "flap")
                self.jobs.append((np.where((name == p.name) & end)[0], tri[np.isin(name[tri[:, 0]], base)], -0.12))
        self.plain = [self.high(q, N, m, under)[0] for m, under, _ in self.jobs]

    @staticmethod
    def high(P, N, m, under):
        at = onto(P[m], P, under)                                    # noqa: F821
        way, v = unit(ride(at, N)), P[m] - ride(at, P)               # noqa: F821
        return (v * way).sum(1), way, v

    def sink(self, P, N):
        """P, its feet back in the cloth; how far they had come out at most."""
        P, most = P.copy(), 0
        for (m, under, deep), h0 in zip(self.jobs, self.plain):
            h, way, _ = self.high(P, N, m, under)
            out = np.clip(h - np.maximum(np.minimum(h0, -0.02), deep), 0, 0.9)
            P[m] -= way * out[:, None]
            most = max(most, out.max(initial=0))
        return P, most


def fallen(q, d, on, top=112.0, less=0.12, mid=-1.0):
    """A loose jacket does not tuck in under a belly, it falls from it. Offsets d of points q; `on`: the jacket's trunk. Below the
    widest place the cloth is pushed as far out as there, less a little for every cm further down. And it is neither stretched
    nor pressed together on its way down: where it goes further out, it ends higher up. (From the field jacket.)"""
    v = q[:, [0, 2]] - [0, mid]
    u, y = unit(v), q[:, 1]                                          # noqa: F821
    a = np.degrees(np.arctan2(u[:, 0], -u[:, 1]))
    A, Y = np.arange(-180, 180, 6.0), np.arange(top, 66, -1.0)
    wa = np.exp(-(((a[on][:, None] - A + 180) % 360 - 180) / 9) ** 2)
    wy = np.exp(-((y[on][:, None] - Y) / 1.6) ** 2) + 1e-9
    both = np.einsum("ka,ky->ay", wa, wy)
    was, out, down = (np.einsum("ka,ky,k->ay", wa, wy, f[on]) / both for f in (np.hypot(*v.T), (d[:, [0, 2]] * u).sum(1), d[:, 1]))
    now, low = out.copy(), down.copy()
    for i in range(1, len(Y)):
        now[:, i] = np.maximum(out[:, i], now[:, i - 1] - less)
    long = 1 + np.diff(was, axis=1) ** 2
    low[:, 1:] = low[:, :1] + np.cumsum(1 - np.sqrt(np.maximum(long - np.diff(was + now, axis=1) ** 2, 0.36)), 1)
    k = np.where(on & (y < top), step((top - y) / 8), 0)             # noqa: F821
    more = [map_coordinates(gaussian_filter(m, 1.2, mode=("wrap", "nearest")), [(a + 180) / 6, np.clip(top - y, 0, len(Y) - 1)], order=1, mode="grid-wrap") * k for m in (now - out, low - down)]
    d = d.copy()
    d[:, [0, 2]] += more[0][:, None] * u
    d[:, 1] += more[1]
    return d


def straight(q, d, on, wide=7.0, even=7.0):
    """The front edge stays one clean line on every body: how far it moves aside is evened out up and down, and the cloth beside it goes along. It went in
    and out at each button of a stout man."""
    from form import border
    x, y, z = q.T
    front = on & (z < -5) & (y < BREAK_Y + 1)                        # noqa: F821
    Y = np.arange(BREAK_Y, 69, -0.5)                                 # noqa: F821
    w = np.exp(-((y[front][:, None] - Y) / 1.5) ** 2) * np.exp(-((x[front] - border(y[front])) / 0.8) ** 2)[:, None] + 1e-9
    was = (w * d[front][:, :1]).sum(0) / w.sum(0)
    k = np.exp(-0.5 * ((Y[:, None] - Y) / even) ** 2)
    A = np.stack([np.stack([k.sum(1), k @ Y]), np.stack([k @ Y, k @ Y ** 2])])      # a straight line through the places near by, so that the ends stay
    b = np.stack([k @ was, k @ (Y * was)])
    now = np.einsum("ijk,jk->ik", np.linalg.inv(A.transpose(2, 0, 1)).transpose(1, 2, 0), b)
    now = now[0] + now[1] * Y
    d = d.copy()
    d[:, 0] += np.interp(y, Y[::-1], (now - was)[::-1]) * step(1 - np.abs(x - border(y)) / wide) * front      # noqa: F821
    return d


_join = join                                                         # noqa: F821


def join(parts, pieces):
    """The common one with a wider reach: front and back have deep folds of their own at the side seam, and low in the skirt it stood open."""
    return _join(parts, pieces, 0.65)


class Ring:
    """How the collar changes with the body: it stays on the jacket, its fold beside and behind the neck follows that and keeps off it. Both halves move
    alike, though one front lies on the other. The strip inside ends in the skin on every body."""

    def __init__(self, G, name, part, line):
        q = self.q = G["p"]
        self.m = m = np.where(np.isin(name, NECK))[0]
        self.at = onto(q[m], q, part(*TRUNK))                        # noqa: F821
        self.off = q[m] - ride(self.at, q)
        self.k = up_the_neck(G["stand"][m], line)[:, None]
        self.pair = np.empty(len(m), int)
        for n in NECK:
            i = np.where(name[m] == n)[0]
            self.pair[i] = i[cKDTree(G["stand"][m[i]]).query(G["stand"][m[i]] * [-1, 1, 1])[1]]
        self.way = unit((q[m] - [0, 0, -3.5]) * [1, 0, 1])           # noqa: F821  (out from the neck's middle)
        self.round = np.arctan2(self.way[:, 0], -self.way[:, 2])
        inside = above(q[m], self.way, skin(), 4.0)                    # noqa: F821
        self.top = (name[m] == "inner") & (self.k[:, 0] > 0.6) & (inside < 3.4) & (G["rc"][m, 0] < 0.5)      # what comes closest to the neck
        self.deep = np.where(name[m] == "inner", step(G["rc"][m, 0] / 4), 0)[:, None]      # noqa: F821

    def move(self, P, N0, N, neck_, flesh, room=0.30):
        """P: every point's place so far; N0, N: normals of the cloth before and now; neck_: the shift that follows the neck alone."""
        m, q = self.m, self.q
        foot = ride(self.at, P) + lean(self.off, unit(ride(self.at, N0)), unit(ride(self.at, N))) - q[m]      # noqa: F821
        d = foot * (1 - self.k) + neck_[m] * self.k
        d = (d + d[self.pair] * [-1, 1, 1]) / 2
        t = self.top
        lack = np.clip(room - above(q[m][t] + d[t], self.way[t], flesh), 0, 2.5)      # noqa: F821
        far = (self.round[:, None] - self.round[t][None] + np.pi) % (2 * np.pi) - np.pi
        near = (np.exp(-(far / 0.44) ** 2) * lack[None]).max(1)      # collar and strip give way together, a hand's breadth round about
        P[m] = q[m] + (d + self.way * (near * self.k[:, 0])[:, None]) * (1 - self.deep) + neck_[m] * self.deep


def shapes(G, pieces, name, line):
    """The suit on every body shape. The cloth follows the body and keeps clear of it; the jacket falls from a belly; what is sewn on moves and
    turns with the triangle under it; the collar follows the neck."""
    q, tri, key = G["p"], G["tri"], G["seam"]
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist")) for b in BONES])      # noqa: F821
    share, src = G["W"][:, arm].sum(1), body_moves()                 # noqa: F821
    part = lambda *k: tri[np.isin(name[tri[:, 0]], k)]
    trunk, sleeve, legs = np.isin(name, TRUNK), starts(name, "sleeve"), starts(name, "trousers")
    shell = trunk | sleeve
    A, N0, (turned_in, its_edge) = smoother(key, tri), vertex_normals(q, tri, key), turned_edges(G, pieces)      # noqa: F821
    normals = lambda P: unit(G["n"] + vertex_normals(P, tri, key) - N0)      # noqa: F821
    room = above(q, G["n"], skin())                                  # noqa: F821  (hems turned inwards look at the skin: leave them out)
    x, y, z = G["stand"].T
    hips, upper = step((106 - y) / 8) * trunk, step((y - 112) / 6) * sleeve      # noqa: F821
    pit = np.exp(-((np.abs(G["stand"]) - [21.0, 126.0, 3.5]) ** 2 @ [1 / 9, 1 / 36, 1 / 16])) * (z > 0) * shell      # behind the armpit, for arms on the back
    least = np.where((shell | legs) & (room > 0), np.minimum(room + 0.6 * pit, 0.60 + 1.5 * hips + 0.5 * upper + 1.0 * pit), -9)
    edge = np.where(y > BREAK_Y, roll_x(y), edge_x(y))               # noqa: F821
    lies = (name == "front_r") & (x > edge - 2.5) & (z < -8)         # the right front under the left one
    over, lies_t = onto(q[lies], q, part("front_l")), step((x - edge + 2.5) / 2.5)[lies, None]      # noqa: F821
    wrists = []
    for s in (1, -1):
        E, H = (JOINT[j] * [s, 1, 1] for j in ("elbow", "wrist"))    # noqa: F821
        past = (q - H) @ (H - E) / np.linalg.norm(H - E)             # cm past the wrist
        m = sleeve & (q[:, 0] * s > 0)
        way = unit(q - H - past[:, None] * (H - E) / np.linalg.norm(H - E))      # noqa: F821
        wrists.append((m, m & (past > -7) & ((G["n"] * way).sum(1) > 0.5), step((past + 8) / 5), way))      # noqa: F821
    groups = []
    for n, base in [(r, b) for r, b in RIDES] + [("lining", TRUNK)]:
        m = name == n
        at = onto(q[m], q, part(*base))                              # noqa: F821
        groups.append((m, at, q[m] - ride(at, q)))
    discs = [(name == n, onto(q[name == n], q, part(*base))) for n, base in BUTTONS]      # noqa: F821
    F, U = follow(q, share, src), follow(q, share, src, 3.2, 0.2)    # noqa: F821
    layers, ring = Layers(q, G["n"], tri, name), Ring(G, name, part, line)
    G["shapes"] = {}
    for s in F:
        d, soft = np.zeros_like(q), smooth(np.where(shell[:, None], F[s], 0), A, key, 6)      # noqa: F821
        soft[turned_in] = soft[its_edge]                             # smoothed by themselves, as narrow as they are, they stay behind the wide cloth beside them
        d[shell] = soft[shell]
        d = straight(G["stand"], fallen(q, d, trunk), trunk)
        d[legs] = U[s][legs]
        d = np.where((shell | legs)[:, None], keep_clear(q + d, tri, key, N0, G["n"], A, skin(s), least) - q, d)      # noqa: F821
        d[turned_in] = d[its_edge]
        d[lies] += (ride(over, d) - d[lies]) * lies_t
        if s == "infant":                                            # the boy's belly pushes the right front out through the left one
            d[lies] -= 0.4 * G["n"][lies] * lies_t
        for m, near_end, k, way in wrists:                           # a sleeve's end keeps its form: one even stretch
            X = np.c_[q, np.ones(len(q))]
            even = X @ np.linalg.lstsq(X[near_end], d[near_end], rcond=None)[0]
            lack = np.clip(0.45 - above((q + even)[near_end], way[near_end], skin(s)), 0, 2).max()      # noqa: F821
            d[m] += ((even + way * lack - d) * k[:, None])[m]
        P = q + d
        N = vertex_normals(P, tri, key)                              # noqa: F821
        for m, at, off in groups:
            P[m] = ride(at, P) + lean(off, unit(ride(at, N0)), unit(ride(at, N)))      # noqa: F821
        P[name == "throat"] = (q + U[s])[name == "throat"]
        ring.move(P, N0, N, U[s], skin(s))                           # noqa: F821
        P = layers.lift(P, normals, key)
        G["shapes"][s] = (P, normals(P))
    print("  sewn-on parts lifted off the cloth by at most %.2f cm" % layers.most)
    for s in ("fat", "infant"):
        neck.clear(G, s, NECK + ("front", "back"))
        if s == "fat":
            neck.before_the_arms(G, s)
    feet = Feet(G, pieces, name)
    for s, (P, N) in G["shapes"].items():                            # last of all the buttons: each tilts with the cloth under it, but keeps its form
        P, most = feet.sink(P, N)
        print("  turned edges on %s: put back into the cloth by at most %.2f cm" % (s, most))
        for m, at in discs:
            P[m] = q[m] + stiff(q[m], ride(at, P) - ride(at, q))
        G["shapes"][s] = (P, normals(P))


def stiff(p, d):
    """The turn and shift of points p that comes closest to moving them by d."""
    a, b = p - p.mean(0), p + d - (p + d).mean(0)
    U, _, V = np.linalg.svd(a.T @ b)
    R = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V
    return a @ R + (p + d).mean(0) - p


def main():
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))           # noqa: F821
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))                   # noqa: F821
    report(G, pieces)                                                # noqa: F821


if __name__ == "__main__":
    import gamemesh                                                  # neck.py asks it for its functions: one module, not two
    gamemesh.main()
