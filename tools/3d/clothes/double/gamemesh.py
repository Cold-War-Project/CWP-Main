"""The double-breasted suit's game mesh: the common step for a front that is closed in two layers down to the hem. Cloth that nobody can see stays
in until all is done, because what lies on it takes bones and body shapes from it; only then it is left out. What is sewn on is glued to the
cloth below it, and the right front goes in every pose and on every build with the left one over it. Step 4.

    python3 run.py double gamemesh [draft]                           draft: the texture layout is searched for a moment only
"""
import hashlib
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from form import BREAK_Y, HEM_Y, border, covered
from garment import common
from ride import glued, poses

BUTTONS = [("button_%d" % i, ("front_l",) if i < 5 else ("front_r",)) for i in range(6)]
RIDES = [("flap_l", ("front_l", "back")), ("flap_r", ("front_r", "back")), ("welt", ("front_l",))]      # what moves with the cloth below it
TRUNK = "front_l", "front_r", "back"
LET_OUT = dict(fat=[((15.7, 124.2, 5.7), 3.7, 0.95), ((14.5, 132.7, -12.0), 3.3, 0.75), ((17.8, 80.6, -7.2), 5.0, 0.6)],      # where a body shape needs more room in a pose: place, how far round it, cm
               infant=[((16.5, 69.0, -7.0), 5.5, 0.7), ((19.0, 68.0, 0.0), 4.5, 0.9)])
LIFTED = dict(fat=[("lapel", (12.8, 137.3, -11.5), 2.6, 0.45), ("collar", (6.8, 146.0, 4.0), 2.5, 0.20)])      # and what lies on the jacket, where that came through its edge
FIRM = (3.3, 4.8), (3.3, 7.0)                                        # the cloth stays stiff so many cm round a button, and is soft again there: lower rows, top row
ROUND = 1.1                                                          # how much of the corner between front edge and lapel a stout man has cut round
WORKERS = 2                                                          # searches for the texture layout side by side

common(globals(), lines=[
    # A sleeve is sewn to the trunk at its armhole only; joined wherever two borders come near each other, it was sewn to the side seam as well.
    ("            m = dist < reach\n", "            m = (dist < reach) & ((d['rc'][:, 0] < 12) | (not p.name.startswith('sleeve')))\n"),
    ("        w = (a[:, None] / len(W) * sure).ravel()\n", "        w = (a[:, None] / len(W) * sure * np.where(turned_under(p, rc), 0.02, 1)).ravel()\n"),
    # body shapes: the right front goes with the left one as far up as they lie one over the other; the skirt falls from a belly
    ("(y < BREAK_Y + 12.5)      # the right front under the left one", "(y < 129)"),
    ('    right = of("lapel_r", "flap_r", "button_1", "facing_r")\n', '    right = of("lapel_r", "flap_r", "button_5", "facing_r")\n'),
    # at the break the lapel hangs on the front's turned edge; counted as standing still it held that back: a dent at the button of a stout man
    ("smooth(np.where(shell[:, None], F[s], 0), A, key, 6)", "smooth(np.where((shell | lapels)[:, None], F[s], 0), A, key, 6)"),
    ("        d[shell] = soft[shell]\n", "        d[shell] = soft[shell]\n        d = plumb(G['stand'], fallen(q, d, shell & ~sleeve), shell & ~sleeve)\n"
     "        d = let_out(s, G['stand'], d, N0, shell, sleeve)\n"),
    ('held(of("lapel_l", "flap_l", "facing_l", "welt", "square", "button_0"), np.isin(part, ("front_l", "back")))',
     'held(of("lapel_l", "flap_l", "facing_l", "welt", "button_0", "button_1", "button_2", "button_3", "button_4"), np.isin(part, ("front_l", "back")))'),
    ('held(of("lapel_r", "flap_r", "facing_r", "button_1"), np.isin(part, ("front_r", "back")))',
     'held(of("lapel_r", "flap_r", "facing_r", "button_5"), np.isin(part, ("front_r", "back")))')])
_shapes, _tie_back = shapes, tie_back                                # noqa: F821


def turned_under(p, rc):
    """Which places lie on the turned edge of a piece, behind its rounding. The mesh is settled on the cloth by all its places alike, and the wide
    strip that goes in there pushed the edge itself out, by up to 0.3 cm."""
    (r, c), e = np.moveaxis(rc, -1, 0), 1.01
    if p.name.startswith("sleeve"):
        return r > len(p.P) - 3
    if not hasattr(p, "core"):
        return (c < p.c0 - e) | (r < p.r0 - e) if p.name == "front_l" else np.zeros(r.shape, bool)      # its edge and its hem
    return (r < p.r0 - e) | (c < p.c0 - e) | (r > p.r0 + p.core[0] - 1 + e) | (c > p.c0 + p.core[1] - 1 + e)


def starts(names, *k):
    return np.any([np.char.startswith(np.asarray(names).astype(str), x) for x in k], 0)


def ride(at, d):
    return (d[at[0]] * at[1][..., None]).sum(1)


# ---------------------------------------------------------------- everything together
def build(pieces, J, X):
    armhole(J, X)                                                    # noqa: F821
    parts = []
    for p in pieces:
        hide, p.hide = p.hide, np.zeros_like(p.hide)
        parts.append(points(p))                                      # noqa: F821
        p.hide = hide
    join(parts, pieces)                                              # noqa: F821
    whole = [i for i, p in enumerate(pieces) if p.kind != "button"]
    settle([parts[i] for i in whole], [pieces[i] for i in whole])    # noqa: F821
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
    seam = G["seam"] = np.unique(np.round(G["stand"] / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    n = np.bincount(seam)
    even = lambda W: np.stack([np.bincount(seam, W[:, b]) / n for b in range(W.shape[1])], 1)[seam]      # points of a seam move as one
    W = np.concatenate([weights(d["P"], p) for d, p in zip(parts, pieces)])      # noqa: F821
    m = np.isin(name, TRUNK) | starts(name, "lapel")
    W[m] = skirt(W[m], G["stand"][m])
    m = np.isin(name, TRUNK)
    W[m] = evened(W[m], G["stand"][m])
    W = on_the_cloth(G, four(even(W))[2], name)                      # noqa: F821
    G["ix"], G["w"], W = four(even(W))                               # noqa: F821
    M = matrices(**FLEX)                                             # noqa: F821
    B = np.linalg.inv(blend(W, M))                                   # noqa: F821
    G["p"] = np.einsum("vij,vj->vi", B[:, :3, :3], G["stand"]) + B[:, :3, 3]
    G["W"], G["n"] = W, back(G["stand_n"], W, M)                     # noqa: F821
    elbows(G, pieces)                                                # noqa: F821
    pattern(G, pieces)                                               # noqa: F821
    shapes(G, pieces)
    return seen(G, np.concatenate(show) & ~buried(G, name))


def buried(G, name):
    """The end of the right lapel, a hand's breadth inside the left front, where nobody can look in. The lapel's own border counts as a place that shows,
    and so it stayed; when a stout man bows low the left front folds there, and it came out through the fold."""
    x, y, z = G["stand"].T
    return (np.isin(name, ("front_r", "lapel_r")) & (covered(-x, y) > 5) & (z < -5))[G["tri"]].all(1)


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


def pack(charts, tris, seeds=range(16)):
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


def skirt(W, q):
    """The skirt is closed in front: both layers go over from one thigh to the other alike, evenly over the whole width in which they overlap, so that
    the left front stays on the right one when the legs part. Behind it goes with the thigh from higher up, as the other suits' does."""
    x, y, z = q.T
    back = step((z + 7) / 10)[:, None]                               # noqa: F821
    def legs(g, left):
        return np.stack([1 - g, g * left, g * (1 - left)], 1)
    far, even = step((96 - y) / 20), np.clip((97 - y) / 27, 0, 1)    # noqa: F821
    far += 0.65 * (even - far) * step((5 - x) / 12)                  # noqa: F821  the front's edge hangs straighter: it bent below the last button when a hip went out
    front = legs(0.93 * far, step(x / 24 + 0.5))                     # noqa: F821
    behind = legs(0.95 * step((99 - y) / 16) * step(np.abs(x) / 9 + 0.35), step(x / 13 + 0.5))      # noqa: F821
    W, all_ = W.copy(), W[:, HIPS].sum(1, keepdims=True)
    W[:, HIPS] = all_ * (front * (1 - back) + behind * back)
    return W


def evened(W, q, wide=2.0):
    """Below the armpit the arm's share runs out evenly. At its back corner it fell from two thirds to a tenth within 2 cm: over a raised arm the
    cloth there turned inside out, and the game draws nothing where one looks at the back of it. (From the Zhongshan suit.)"""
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


def under_left(q):
    """How far points of the right side go with the left front over them: 0 where they lie free, 1 where it covers them."""
    return step((covered(-q[:, 0], q[:, 1]) + 2.0) / 2.5) * (q[:, 2] < -5)      # noqa: F821


def on_the_cloth(G, W, name):
    """The right front under the left one goes with that. What is sewn on goes with the cloth below in every pose, a button as one piece. Facing,
    lining and the shirt past the opening go with the fronts."""
    V, W, (A, much) = G["stand"], W.copy(), poses()
    part = lambda *k: G["tri"][np.isin(name[G["tri"][:, 0]], k)]
    firm(V, W, name, "l")
    m = name == "lapel_l"                                            # where it begins it lies on the front, and the same triangles carry it
    k = step((BREAK_Y + 14 - V[m, 1]) / 9)[:, None]                  # noqa: F821
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("front_l")), W) * k      # noqa: F821
    m = np.where(np.isin(name, ("front_r", "lapel_r")))[0]
    k = under_left(V[m])
    m, k = m[k > 0], k[k > 0, None]
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("front_l")), W) * k      # noqa: F821
    firm(V, W, name, "r")
    for n, base in RIDES + BUTTONS:
        m = name == n
        q = V[m].mean(0, keepdims=True) if n.startswith("button") else V[m]
        t, b, _ = onto(q, V, part(*base))                            # noqa: F821
        W[m] = glued(A, much, q, V, W, t, b)
    for n, base in (("facing_l", ("front_l",)), ("facing_r", ("front_r",)), ("lining", TRUNK)):
        m = name == n
        W[m] = ride(onto(V[m], V, part(*base)), W)                   # noqa: F821
    for m, base in borders(G, name):
        W[m] = ride(onto(V[m], V, base), W)                          # noqa: F821
    m = name == "shirt_front"
    k = tucked(V[m])                                                 # noqa: F821
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("front_l", "front_r")), W) * k      # noqa: F821
    x, y, z = V.T                                                    # the seam of the trousers' seat goes with the jacket over it: it came out when a leg stood back
    k = starts(name, "trousers") * step((y - 76) / 5) * step((6 - np.abs(x)) / 4) * step(z / 6)      # noqa: F821
    m = k > 0
    W[m] = W[m] * (1 - k[m, None]) + ride(onto(V[m], V, part("back")), W) * k[m, None]      # noqa: F821
    return W


def firm(V, W, name, side):
    """Where a button is sewn on, the cloth moves as one piece with it. In a deep bow the front folded up under the buttons and they sank in by almost
    their own radius; now it folds between them. Below the top row it gets two rows of the mesh for that: when one had to take the whole bend of a chest
    thrown back, the steep light drew it as a dark band."""
    m = np.where(np.isin(name, ("front_" + side, "lapel_" + side)))[0]
    for n, (base,) in BUTTONS:
        if base != "front_" + side:
            continue
        at = V[name == n].mean(0)
        r = np.hypot(*(V[m] - at)[:, :2].T) + 9 * (V[m, 2] > 0)
        here = name[m] == base
        w = np.exp(-(r / 0.8) ** 2) * here
        full, far = FIRM[int(at[1] > 112)]
        k = step((far - r) / (far - full))[:, None]                  # noqa: F821
        W[m] = W[m] * (1 - k) + (w[:, None] * W[m]).sum(0) / w.sum() * k


def borders(G, name):
    """The two long borders of each facing and the triangles that they go with: the near one the inner wall of the roll that it closes, the far one the
    shirt."""
    c, tri = G["rc"][:, 1], G["tri"]
    last = c[starts(name, "facing")].max()
    wall, kind = (c[tri] < 5.5).all(1), name[tri[:, 0]]
    for s in "lr":
        m = name == "facing_" + s
        yield np.where(m & (c < 0.1))[0], tri[wall & np.isin(kind, ("lapel_" + s, "collar"))]
        yield np.where(m & (c > last - 0.1))[0], tri[kind == "shirt_front"]


# ---------------------------------------------------------------- body shapes
def fallen(q, d, on, top=112.0, less=0.12, mid=-1.0):
    """A closed jacket does not tuck in under a belly, it falls from it. Offsets d of points q; `on`: the jacket's trunk. Below the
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


def plumb(q, d, on, wide=11.0, low=98.0, high=115.0):
    """The front edge hangs straight on every body: from the button down it moves aside evenly, half of what leans it out again, and with it, less and
    less, the cloth on both sides of it. It went in over the hips of a stout man and out again at the hem. Between the lower button and the lapel it
    bends in one bow. Edge and fold meet in a corner there, which on a stout man stood open below the lapel: on him it is cut round, by each shape as
    far as it pushes the edge out, because they add up: a stout man may be old as well."""
    x, y, z = q.T
    front = on & (z < -5)
    near = np.exp(-((x - border(y)) / 0.8) ** 2)
    Y = np.arange(high + 4, 67, -0.5)
    w = np.exp(-((y[front][:, None] - Y) / 1.5) ** 2) * near[front][:, None] + 1e-9
    was = (w * d[front][:, :1]).sum(0) / w.sum(0)
    mid, below = (BREAK_Y + HEM_Y) / 2, Y < BREAK_Y + 1
    lean, at = np.polyfit(Y[below] - mid, was[below], 1)

    def bow(f):
        ends = [np.polyfit(Y[k] - h, f[k], 1) for h in (low, high) for k in [np.abs(Y - h) < 2.5]]
        return np.where((Y > low) & (Y < high), CubicHermiteSpline([low, high], [e[1] for e in ends], [e[0] for e in ends])(Y), f)

    k = np.flatnonzero((z < -5) & (np.abs(x - border(y)) < 0.45) & (y > 90) & (y < high + 8))
    k = k[np.argsort(y[k])]
    rim = [r[x[r].argmin()] for r in np.split(k, np.flatnonzero(np.diff(y[k]) > 0.35) + 1)]      # the outline, row by row
    cut = np.interp(Y, y[rim], x[rim])
    now = bow(np.where(Y > low + 3, was, at + 0.5 * lean * (Y - mid))) + ROUND * np.clip(-at / 1.6, 0, 1) * (bow(cut) - cut)
    d = d.copy()
    d[:, 0] += np.interp(y, Y[::-1], (now - was)[::-1]) * step(1 - np.abs(x - border(y)) / wide) * front      # noqa: F821
    return d


def let_out(s, q, d, n, shell, sleeve):
    """A body shape can have room enough while it stands and still come through in a pose. There its jacket is let out a little: fat, behind the armpit,
    for hands on the back, and before the shoulder, for hands held up, trunk and sleeve alike, and at the side of the thigh, for a leg put forward;
    infant, over the thighs, for knees that bend, and at the hem, where the skirt's drops lie close to them."""
    x, y, z = q.T
    k = np.zeros(len(q))
    for (a, b, c), far, much in LET_OUT.get(s, ()):
        k = np.maximum(k, much * np.exp(-((np.abs(x) - a) ** 2 + (y - b) ** 2 + (z - c) ** 2) / far ** 2))
    d = d + n * (k * shell)[:, None]
    if s == "infant":                                                # straight forward, so that the front's edge stays straight
        fold = np.exp(-((np.abs(x) - 12) ** 2 + (y - 91) ** 2) / 36)      # where the hip bends it most
        d[:, 2] -= (1.5 * step((103 - y) / 12) * step((y - 68) / 14) + 1.5 * fold) * step((-1 - z) / 6) * (shell & ~sleeve)      # noqa: F821
    return d


def lifted(s, G, pieces, P, n, name, key):
    """The same for the lapels' points and the collar, off the jacket; the end of their turned edge stays down in it. With a raised shoulder the jacket of a
    stout build bit a notch into the upper edge of the lapel's point."""
    q, (r, c), turn = G["stand"], G["rc"].T, np.zeros(len(P))
    for i, p in enumerate(pieces):
        if p.name.startswith(("lapel", "collar")):                   # 0 on the face, 1 at the end of what is turned in
            m, (nr, nw), (rows, columns) = G["piece"] == i, p.core, p.P.shape[:2]
            past = np.maximum((r - p.r0 - nr + 1) / max(rows - p.r0 - nr, 1), (c - p.c0 - nw + 1) / max(columns - p.c0 - nw, 1))
            turn[m] = np.clip(past, 0, 1)[m]
    gorge = np.isin(key, np.intersect1d(key[starts(name, "lapel")], key[name == "collar"]))
    free = step((cKDTree(q[gorge]).query(q)[0] - 0.2) / 1.5) * (1 - turn)      # noqa: F821
    for kind, at, far, much in LIFTED.get(s, ()):
        for side in (1, -1):
            k = np.exp(-((q - np.multiply(at, (side, 1, 1))) ** 2).sum(1) / far ** 2) * free * starts(name, kind)
            P += unit((k[:, None] * n).sum(0)) * much * k[:, None]   # noqa: F821
    return P


def tie_back(G):
    """The common file moves the tie back where it would come out through the fronts. The shirt goes with it: at the tip of the opening of a stout
    build it came through the tie's end. (From the padded suit.)"""
    part = np.array(G["names"])[G["piece"]].astype(str)
    blade, shirt = (np.where(part == n)[0] for n in ("tie_blade", "shirt_front"))
    was = {s: P[blade, 2].copy() for s, (P, _) in G["shapes"].items()}
    _tie_back(G)
    tri, key = G["tri"], seams(G)                                    # noqa: F821
    N0 = vertex_normals(G["p"], tri, key)                            # noqa: F821
    for s, (P, _) in G["shapes"].items():
        o = blade[np.argsort(P[blade, 1])]
        moved = (P[blade, 2] - was[s])[np.argsort(P[blade, 1])]
        P[shirt, 2] += np.interp(P[shirt, 1], P[o, 1], moved) * (1 - step((np.abs(G["p"][shirt, 0]) - 5) / 3.5))      # noqa: F821
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))      # noqa: F821


def stiff(p, d):
    """The turn and shift of points p that comes closest to moving them by d."""
    a, b = p - p.mean(0), p + d - (p + d).mean(0)
    U, _, V = np.linalg.svd(a.T @ b)
    R = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V
    return a @ R + (p + d).mean(0) - p


def shapes(G, pieces):
    """The common step, and last of all the buttons: each tilts with the cloth under it, but keeps its form."""
    _shapes(G, pieces)
    name, q, tri, key = np.array(G["names"])[G["piece"]], G["p"], G["tri"], seams(G)      # noqa: F821
    N0 = vertex_normals(q, tri, key)                                 # noqa: F821
    sewn = [(m, onto(q[m], q, base)) for m, base in borders(G, name)]      # noqa: F821
    discs = [(name == n, onto(q[name == n], q, tri[np.isin(name[tri[:, 0]], base)])) for n, base in BUTTONS]      # noqa: F821
    x, y, z = G["stand"].T
    thigh = starts(name, "trousers") * step((y - 68) / 9) * step(-z / 6)      # noqa: F821
    for s, (P, _) in G["shapes"].items():
        if s == "infant":                                            # a child's thighs are thick: under the jacket, where nobody sees it, the cloth lies closer to them
            P -= N0 * 1.7 * thigh[:, None]
        P = lifted(s, G, pieces, P, N0, name, key)
        for m, at in sewn:
            P[m] = q[m] + ride(at, P) - ride(at, q)
        for m, at in discs:
            P[m] = q[m] + stiff(q[m], ride(at, P) - ride(at, q))
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))      # noqa: F821


def main():
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))           # noqa: F821
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))                   # noqa: F821
    report(G, pieces)                                                # noqa: F821


if __name__ == "__main__":
    import gamemesh                                                  # one module, not two
    gamemesh.main()
