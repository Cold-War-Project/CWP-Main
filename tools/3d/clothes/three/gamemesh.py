"""The three-piece suit's game mesh: the common step for three layers in front, shirt and tie, waistcoat, open jacket, which stay in this order in every
pose and on every build. Cloth that nobody can see stays in until all is done, because what lies on it takes bones and body shapes from it; only
then it is left out. What is sewn on is glued to the cloth below it. Step 4.

    python3 run.py three gamemesh [draft]                            draft: the texture layout is searched for a moment only
"""
import hashlib
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

import vest
from form import BREAK_Y, border
from garment import common
from ride import glued, poses

BUTTONS = [("button_0", ("front_r",)), ("button_1", ("front_r",))] + [("vest_button_%d" % i, ("vest_l",) if i < 5 else ("vest_r",)) for i in range(6)]
RIDES = [("flap_l", ("front_l", "back")), ("flap_r", ("front_r", "back")), ("welt", ("front_l",))]      # what moves with the cloth below it
TRUNK = "front_l", "front_r", "back"
LET_OUT = dict(fat=[((15.2, 124.5, 5.6), 3.7, 0.95), ((14.0, 132.7, -12.0), 3.3, 0.75)])      # where a body shape needs more room in a pose: place, how far round it, cm
LIFTED = dict(fat=[("lapel", (12.3, 136.3, -11.7), 2.6, 0.45), ("collar", (6.8, 146.0, 4.0), 2.5, 0.20)])      # and what lies on the jacket, where that came through its edge
FIRM = dict(button=(1.6, 3.4), vest=(0.9, 1.9))                      # the cloth stays stiff so many cm round a button, and is soft again there
APART = 0.35                                                         # so far the layers stay apart on every build, if they are on the plain one
LOOSE = dict(gaunt=0.30, thin=0.30, fat=0.7, infant=0.6, thick=0.15, old=0.35)               # cm
UNDER = dict(fat=0.7, infant=0.5, old=0.4, thick=0.3)               # cm
INWARD = dict(fat=(3.0, 80), thick=(0.8, 80), infant=(5.0, 85))        # cm, and round which height
FILLED = dict(fat=0.35, infant=0.35, thick=0.15, old=0.1)               # so much of the folds over the belly goes; two builds together add up
PAIRS = [dict(zip(two, much)) for two in (("fat", "old"), ("thick", "fat"), ("old", "gaunt"), ("thin", "old"), ("infant", "thick")) for much in ((0.7, 0.7), (1, 1))]      # body shapes that come together
WORKERS = 2                                                          # searches for the texture layout side by side

common(globals(), lines=[
    # A sleeve is sewn to the trunk at its armhole only; joined wherever two borders come near each other, it was sewn to the side seam as well.
    ("            m = dist < reach\n", "            m = (dist < reach) & ((d['rc'][:, 0] < 12) | (not p.name.startswith('sleeve')))\n"),
    ("        w = (a[:, None] / len(W) * sure).ravel()\n", "        w = (a[:, None] / len(W) * sure * np.where(turned_under(p, rc), 0.02, 1)).ravel()\n"),
    # body shapes: no front lies on the other one
    ("(y < BREAK_Y + 12.5)      # the right front under the left one", "(y < 0)"),
    ('    right = of("lapel_r", "flap_r", "button_1", "facing_r")\n', '    right = of("lapel_r", "flap_r", "button", "facing_r")\n'),
    ('under, cuff = of("shirt", "stand", "tie", "trousers"), of("cuff")', 'under, cuff = of("shirt", "stand", "tie", "trousers", "vest"), of("cuff")'),
    ('    legs = of("trousers")\n', '    legs = of("trousers", "vest")\n'),
    # at the break the lapel hangs on the front's turned edge; counted as standing still it held that back
    ("smooth(np.where(shell[:, None], F[s], 0), A, key, 6)", "smooth(np.where((shell | lapels)[:, None], F[s], 0), A, key, 6)"),
    ("        d[shell] = soft[shell]\n", "        d[shell] = soft[shell]\n        d = hanging(G['stand'], fallen(q, d, shell & ~sleeve), shell & ~sleeve)\n"
     "        d = let_out(s, G['stand'], d, N0, shell, sleeve)\n"),
    ("        d[lies] += (ride(over, d) - d[lies]) * lies_t\n", "        d = layered(G, name, q, d, N0, key, A)\n"),
    ('behind = onto(q[shirt], q, part(of("front", "lapel", "collar")))', 'behind = onto(q[shirt], q, part(of("vest_l", "vest_r")))'),
    ('held(of("lapel_l", "flap_l", "facing_l", "welt", "square", "button_0"), np.isin(part, ("front_l", "back")))',
     'held(of("lapel_l", "flap_l", "facing_l", "welt"), np.isin(part, ("front_l", "back")))'),
    ('held(of("lapel_r", "flap_r", "facing_r", "button_1"), np.isin(part, ("front_r", "back")))',
     'held(of("lapel_r", "flap_r", "facing_r", "button"), np.isin(part, ("front_r", "back")))'),
    ('fronts = tri[(np.char.startswith(part, "front") | np.char.startswith(part, "lapel"))[tri[:, 0]]]', 'fronts = tri[np.isin(part, ("vest_l", "vest_r"))[tri[:, 0]]]')])
_shapes, _tie_back, _weights = shapes, tie_back, weights             # noqa: F821


def weights(q, p):
    """The waistcoat has no sleeves: an arm does not move it."""
    return torso_weights(q, neck=COLLARBONE) if p.name.startswith("vest") else _weights(q, p)      # noqa: F821


def tucked(p):
    """How far points of the shirt front are covered by the waistcoat: 0 in its opening, 1 a little further out."""
    return step((np.abs(p[:, 0]) - vest.v_edge(p[:, 1]) - 0.5) / 2.0)[:, None]      # noqa: F821


def turned_under(p, rc):
    """Which places lie on the turned edge of a piece, behind its rounding. The mesh is settled on the cloth by all its places alike, and the wide
    strip that goes in there pushed the edge itself out, by up to 0.3 cm."""
    (r, c), e = np.moveaxis(rc, -1, 0), 1.01
    if p.name.startswith("sleeve"):
        return r > len(p.P) - 3
    if not hasattr(p, "core"):
        return (c < p.c0 - e) | (r < p.r0 - e) if p.name.startswith("front") else np.zeros(r.shape, bool)      # its edge and its hem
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
    lined(parts, pieces)
    broader(parts, pieces)
    for d, p in zip(parts, pieces):                                  # in the corner of edge and hem all rows lie on one spot: counted as the hem's inside, it painted the outside black
        if p.name.startswith("front"):
            r, c = d["rc"].T
            d["rc"][:, 0] = np.where((r < p.r0) & (c <= p.c0), p.r0, r)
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


def lined(parts, pieces, deep=0.35, over=0.7, below=92):
    """Settled by itself, a facing of few points came to lie in the folds of its front instead of behind them, and its foot ended above the turned hem, so
    that one saw the background between the two. Below the waist it goes behind the front again, and its border in between front and turned edge, `over`
    of the way from the end of the turned edge to the fold."""
    of = {p.name: (d, p) for d, p in zip(parts, pieces)}
    for s in "lr":
        (f, p), (d, _) = of["front_" + s], of["facing_" + s]
        (r, c), t, P = f["rc"].T, f["tri"], f["P"]
        plain = (r >= p.r0) & (c >= p.c0)
        low = (r == 0) & (c <= np.unique(c[r > 0])[3])               # the turned hem's corner hung out below the slanting edge, a black nick in it
        out = unit(f["N"][(c == p.c0) & (r == np.unique(r)[2])][0])      # noqa: F821
        P[low] += np.array([0, 0.28, 0]) - 0.15 * out
        q, low, (i, j) = d["P"], step((below - d["P"][:, 1]) / 4)[:, None], d["rc"].T      # noqa: F821
        corner, share, _ = onto(q, P, t[plain[t].all(1)])            # noqa: F821
        foot, n = (P[corner] * share[..., None]).sum(1), unit((f["N"][corner] * share[..., None]).sum(1))      # noqa: F821
        gone = np.maximum(((q - foot) * n).sum(1) + deep, 0)[:, None]
        rim = (i == 0) | (j == 0)
        d["N"] = unit(d["N"] * (1 - low) - n * low)                # noqa: F821
        q = q - n * gone * low * ~rim[:, None]
        edges = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)

        def nearest(q, line):
            e = edges[line[edges].all(1)]
            a, b = P[e[:, 0]], P[e[:, 1]] - P[e[:, 0]]
            k = np.clip(((q[:, None] - a) * b).sum(-1) / np.maximum((b * b).sum(-1), 1e-9), 0, 1)
            at = a + k[..., None] * b
            far = np.linalg.norm(at - q[:, None], axis=2)
            return at[np.arange(len(q)), far.argmin(1)], far.min(1)

        end, far = nearest(q, (r == r.min()) | (c == c.min()))       # where the turned hem and the turned edge end
        fold, _ = nearest(end, ((r == np.unique(r)[1]) & (c > 0)) | ((c == np.unique(c)[1]) & (r > 0)))      # the lines next to them
        end[(i == 0) & (j == 0)] = fold[(i == 0) & (j == 0)] = P[(r == 0) & (c == 0)][0] - 0.12 * out      # the corner of the two
        to = end + (fold - end) * over
        d["P"] = q + (to - q) * (rim & (far < 2.5))[:, None] * low


def broader(parts, pieces, much=2.6):
    """The layout, with more room for the turned edge of an open front, which one sees: its rounding was a strip less than a texel wide, and by how the
    rest happened to lie it got teeth and dark dashes. For the layout alone it is so much broader than in truth."""
    true = [d["P"] for d in parts]
    for d, p in zip(parts, pieces):
        if p.name.startswith("front"):
            r, c = d["rc"].T
            edge = np.stack([np.interp(r, np.arange(len(p.P)), np.nan_to_num(p.P[:, p.c0, k])) for k in range(3)], 1)
            k = 1 + (much - 1) * step((edge[:, 1:2] - 73) / 4)          # noqa: F821  not at the hem, whose own turned edge lies there
            d["P"] = np.where((c < p.c0)[:, None], edge + (d["P"] - edge) * k, d["P"])
    charts(parts, pieces)                                            # noqa: F821
    for d, P in zip(parts, true):
        d["P"] = P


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
    """Behind, the skirt goes with the thigh from higher up, or the trousers' seat came out through the back. In front the edges hang from above: where
    they went with the thigh from the hip on, a man who only stood with his feet apart had them swing out in a curve below his waistcoat."""
    x, y, z = q.T
    back, left = step((z + 5) / 8)[:, None], step(x / 13 + 0.5)      # noqa: F821
    g = 0.95 * step((99 - y) / 16) * step(np.abs(x) / 9 + 0.35)      # noqa: F821
    W, all_ = W.copy(), W[:, HIPS].sum(1, keepdims=True)
    free = (1 - back) * step((16 - np.abs(x)) / 8)[:, None] * (1 - step((100 - y) / 34))[:, None]      # noqa: F821
    hang = np.stack([np.ones(len(q)), 0 * x, 0 * x], 1) * all_
    W[:, HIPS] += (hang - W[:, HIPS]) * free
    W[:, HIPS] += (all_ * np.stack([1 - g, g * left, g * (1 - left)], 1) - W[:, HIPS]) * back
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


def on_the_cloth(G, W, name):
    """What is sewn on goes with the cloth below in every pose, a button as one piece. Facing and lining go with the fronts, the shirt past the opening
    with the waistcoat, the waistcoat's hem with the trousers that it covers, its hidden side with the jacket."""
    V, W, (A, much) = G["stand"], W.copy(), poses()
    part = lambda *k: G["tri"][np.isin(name[G["tri"][:, 0]], k)]
    legs = G["tri"][starts(name, "trousers")[G["tri"][:, 0]]]
    for s in "lr":                                                   # what the jacket hides goes with that: held by the chest alone it came through before the arm
        m = name == "vest_" + s
        k = step((np.abs(V[m, 0]) - border(V[m, 1]) - 1.5) / 4)[:, None]      # noqa: F821
        W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("front_" + s)), W) * k      # noqa: F821
    m = np.isin(name, ("vest_l", "vest_r"))
    k = step((101 - V[m, 1]) / 7)[:, None]                            # noqa: F821
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, legs), W) * k         # noqa: F821
    firm(V, W, name)
    for n, base in RIDES + BUTTONS:
        m = name == n
        q = V[m].mean(0, keepdims=True) if "button" in n else V[m]
        t, b, _ = onto(q, V, part(*base))                            # noqa: F821
        W[m] = glued(A, much, q, V, W, t, b)
    for n, base in (("facing_l", ("front_l",)), ("facing_r", ("front_r",)), ("lining", TRUNK)):
        m = name == n
        W[m] = ride(onto(V[m], V, part(*base)), W)                   # noqa: F821
    for m, base in borders(G, name):
        W[m] = ride(onto(V[m], V, base), W)                          # noqa: F821
    m = name == "shirt_front"
    k = tucked(V[m])
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("vest_l", "vest_r")), W) * k      # noqa: F821
    k = step((np.abs(V[m, 0]) - 10.6) / 3)[:, None]                  # noqa: F821  past the waistcoat's shoulder with the jacket over it
    W[m] = W[m] * (1 - k) + ride(onto(V[m], V, part("front_l", "front_r")), W) * k      # noqa: F821
    x, y, z = V.T                                                    # the seam of the trousers' seat goes with the jacket over it: it came out when a leg stood back
    k = starts(name, "trousers") * step((y - 76) / 5) * step((6 - np.abs(x)) / 4) * step(z / 6)      # noqa: F821
    m = k > 0
    W[m] = W[m] * (1 - k[m, None]) + ride(onto(V[m], V, part("back")), W) * k[m, None]      # noqa: F821
    return W


def firm(V, W, name):
    """Where a button is sewn on, the cloth moves as one piece with it. In a deep bow the front folded up under the buttons and they sank in by almost
    their own radius; now it folds between them."""
    for n, (base,) in BUTTONS:
        m, (full, far) = np.where(name == base)[0], FIRM[n.split("_")[0]]
        r = np.hypot(*(V[m] - V[name == n].mean(0))[:, :2].T)
        w = np.exp(-(r / 0.8) ** 2)
        k = step((far - r) / (far - full))[:, None]                  # noqa: F821
        W[m] = W[m] * (1 - k) + (w[:, None] * W[m]).sum(0) / w.sum() * k


def borders(G, name):
    """The two long borders of each facing and the triangles that they go with: the near one, from the break on up, the inner wall of the roll that it
    closes, the far one the waistcoat."""
    c, tri, y = G["rc"][:, 1], G["tri"], G["stand"][:, 1]
    last = c[starts(name, "facing")].max()
    wall, kind = (c[tri] < 5.5).all(1), name[tri[:, 0]]
    for s in "lr":
        m = name == "facing_" + s
        yield np.where(m & (c < 0.1) & (y > BREAK_Y + 1))[0], tri[wall & np.isin(kind, ("lapel_" + s, "collar"))]
        yield np.where(m & (c > last - 0.1) & (y > 93))[0], tri[kind == "vest_" + s]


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


def hanging(q, d, on, wide=9.0):
    """Each front edge hangs straight on every body: from the break down it moves aside evenly, and with it, less and less, the cloth beside it. It went
    out over the waist of a stout man and in again below."""
    x, y, z = q.T
    d = d.copy()
    for s in (1, -1):
        front = on & (z < -5) & (x * s > 0)
        off = np.abs(x * s - border(y))
        Y = np.arange(BREAK_Y + 3, 67, -0.5)
        w = np.exp(-((y[front][:, None] - Y) / 1.5) ** 2) * np.exp(-(off[front] / 0.8) ** 2)[:, None] + 1e-9
        was = (w * d[front][:, :1]).sum(0) / w.sum(0)
        lean, at = np.polyfit(Y - 90, was, 1)
        now = (at + 0.6 * lean * (Y - 90) - was) * step((BREAK_Y + 3 - Y) / 8)      # noqa: F821
        d[:, 0] += np.interp(y, Y[::-1], now[::-1]) * step(1 - off / wide) * front      # noqa: F821
    return d


def let_out(s, q, d, n, shell, sleeve):
    """A body shape can have room enough while it stands and still come through in a pose. There its jacket is let out a little: fat, behind the armpit,
    for hands on the back, and before the shoulder, for hands held up, trunk and sleeve alike; infant, over the thighs, for knees that bend."""
    x, y, z = q.T
    k = np.zeros(len(q))
    for (a, b, c), far, much in LET_OUT.get(s, ()):
        k = np.maximum(k, much * np.exp(-((np.abs(x) - a) ** 2 + (y - b) ** 2 + (z - c) ** 2) / far ** 2))
    d = d + n * (k * shell)[:, None]
    if s == "infant":                                                # straight forward, so that the front's edge stays straight
        fold = np.exp(-((np.abs(x) - 12) ** 2 + (y - 91) ** 2) / 36)      # where the hip bends it most
        d[:, 2] -= (1.5 * step((103 - y) / 12) * step((y - 68) / 14) + 0.9 * fold) * step((-1 - z) / 6) * (shell & ~sleeve)      # noqa: F821
    return d


def order(G, name, q, n, key):
    """Which layer must stay over which: [(points of the outer one, its triangles, points of the inner one, its triangles, how far apart they are on the
    plain build, seen from either side, the outer triangle over each inner point, and how far each point lies past what one sees of it)]. First the waistcoat over shirt, tie and trousers, then the
    jacket over the waistcoat."""
    if "order" not in G:
        tri, coat = G["tri"], np.isin(name, ("vest_l", "vest_r"))
        y, z = G["stand"][:, 1:].T
        low = starts(name, "shirt_front", "tie_blade") | starts(name, "trousers") & (y > 84) & (z < 2)
        beside, near = np.arange(len(q)), step((y - 92) / 6)         # noqa: F821  the turned edge of an open front looks sideways: lifted along its own normal it was thrown across the waistcoat, so it goes with the cloth beside it
        for f in ("front_l", "front_r"):
            m, c = name == f, G["rc"][:, 1]
            edge, cloth = np.flatnonzero(m & (c <= 5)), np.flatnonzero(m & (c > 5))
            beside[edge] = cloth[cKDTree(G["stand"][cloth]).query(G["stand"][edge])[1]]
        G["order"], past = [], step((np.abs(G["stand"][:, 0]) - border(y) - 2) / 2.5)      # noqa: F821
        for upper, lower in ((coat, low), (np.isin(name, TRUNK), coat)):
            up, T, down, L = np.where(upper)[0], tri[upper[tri[:, 0]]], np.where(lower)[0], tri[lower[tri[:, 0]]]
            G["order"].append((up, T, down, L, cast(q[up] + 2 * n[up], -n[up], q, L, 6.0) - 2, cast(q[down], n[down], q, T, 6.0), onto(q[down], q, T)[0], past * (lower is coat), (beside, near * (beside != np.arange(len(q))))))      # noqa: F821
    return G["order"]


def raised(at, P, n, key, A, apart=APART):
    """Offsets that lift an outer layer of `order` where points P have an inner one closer under it than on the plain build, and closer than `apart`.
    Where nobody sees the inner one it gives way instead."""
    up, T, down, L, was, rise, t, past, (beside, edge) = at
    need = np.zeros(len(P))
    now = cast(P[up] + 5 * n[up], -n[up], P, L, 9.0) - 5             # noqa: F821  below 0: it has come through
    need[up] = np.where((was < 3) & (now < 3.9), np.clip(np.minimum(was, apart) - now, 0, 5), 0) * (1 - past[up]) * (1 - edge[up])
    now = cast(P[down] - 5 * n[down], n[down], P, T, 11.0) - 5       # noqa: F821
    lack = np.where((rise < 3) & (now < 5.9), np.clip(np.minimum(rise, apart) - now, 0, 5), 0)
    np.maximum.at(need, t.ravel(), np.repeat(lack * (1 - past[down]), 3))
    w = np.zeros(A.shape[0])
    np.maximum.at(w, key, need)
    top = w.copy()
    for _ in range(14):                                              # far round it: raised only where the other came through, it stood out there like a spike
        w = np.maximum(A @ w, top)
    on = np.zeros(len(P), bool)
    on[up] = True
    w = w[key] * on
    w[down] -= 1.1 * lack * past[down]
    d = n * w[:, None]
    return d + (d[beside] - d) * edge[:, None]


def layered(G, name, q, d, n, key, A):
    """Offsets d of points q with the layers in their order again. A body shape moves each by itself."""
    tri = G["tri"]
    for at in order(G, name, q, n, key):
        for _ in range(3):
            d = d + raised(at, q + d, unit(n + vertex_normals(q + d, tri, key) - vertex_normals(q, tri, key)), key, A)      # noqa: F821
    return d


def together(G, name, q, n, key, A):
    """Two body shapes at once add up their offsets, and with them the layers came through each other again: each of the two gets its share of what is
    lacking then, and what lies on the jacket goes with it."""
    tri, on_it = G["tri"], starts(name, "lapel", "collar", "flap", "welt", "button", "facing", "lining")
    base = onto(q[on_it], q, tri[np.isin(name, TRUNK)[tri[:, 0]]])   # noqa: F821
    for look in PAIRS:
        for at in order(G, name, q, n, key):
            for _ in range(2):
                P = q + sum(w * (G["shapes"][s][0] - q) for s, w in look.items())
                more = raised(at, P, unit(n + vertex_normals(P, tri, key) - vertex_normals(q, tri, key)), key, A)      # noqa: F821
                more[on_it] = ride(base, more)
                for s in look:
                    G["shapes"][s] = G["shapes"][s][0] + more / sum(look.values()), None


def filled(s, G, q, n, key, A, name):
    """A belly fills the cloth over it: of the folds in the fronts at the waist a stout build keeps only a part. They stood at the edge of the light there,
    each a dark dent."""
    share = FILLED.get(s, 0)
    if not share:
        return 0
    y, z = G["stand"][:, 1:].T
    count = np.bincount(key, minlength=A.shape[0])[:, None]
    X = np.stack([np.bincount(key, v, A.shape[0]) for v in q.T], 1) / np.maximum(count, 1)
    flat = X
    for _ in range(6):
        flat = A @ flat
    fold = ((X - flat)[key] * n).sum(1)
    mean = np.bincount(key, fold, A.shape[0]) / np.maximum(count[:, 0], 1)
    for _ in range(10):                                              # the body's own roundness, which smoothing takes away as well
        mean = A @ mean
    k = starts(name, "front") * step((y - 84) / 7) * step((118 - y) / 7) * step((-4 - z) / 4) * step((np.abs(G["stand"][:, 0]) - border(y) - 1) / 3)      # noqa: F821
    return -n * (share * k * (fold - mean[key]))[:, None]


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
    wide = np.flatnonzero((name == "shirt_front") & (np.abs(G["stand"][:, 0]) > 10.6))      # the shirt past the opening is as stout as the jacket over it, or it comes through
    over = onto(q[wide], q, tri[starts(name[tri[:, 0]], "front")])   # noqa: F821
    share = step((np.abs(G["stand"][wide, 0]) - 10.6) / 3)[:, None]  # noqa: F821
    feet = []                                                        # below the waist a facing's border stays at the edge and hem of its front
    for s in "lr":
        m = np.flatnonzero((name == "facing_" + s) & (y < 90) & ((G["rc"][:, 0] == 0) | (G["rc"][:, 1] == 0)))
        feet.append((m, onto(q[m], q, tri[name[tri[:, 0]] == "front_" + s])))      # noqa: F821
    thigh = starts(name, "trousers") * step((y - 68) / 9) * step(-z / 6)      # noqa: F821
    A = smoother(key, tri)                                           # noqa: F821
    together(G, name, q, N0, key, A)                # noqa: F821
    for s, (P, _) in G["shapes"].items():
        if s == "infant":                                            # a child's thighs are thick: under the jacket, where nobody sees it, the cloth lies closer to them
            P -= N0 * 1.7 * (thigh * step((np.abs(x) - 5) / 4))[:, None]      # noqa: F821  between the legs the skin came out
        P = lifted(s, G, pieces, P + filled(s, G, q, N0, key, A, name), N0, name, key)
        for m, at in sewn:
            P[m] = q[m] + ride(at, P) - ride(at, q)
        for m, at in discs:
            P[m] = q[m] + stiff(q[m], ride(at, P) - ride(at, q))
        if s in LOOSE:                                               # round a stout man's side the jacket bends more than a flap of few triangles can: it bit through its far end
            P += N0 * (LOOSE[s] * starts(name, "flap") * step((np.abs(x) - 13) / 5))[:, None]      # noqa: F821
        P[wide] += (q[wide] + ride(over, P) - ride(over, q) - P[wide]) * share
        if s == "fat":                                               # with crossed arms its corner came out at the shoulder
            P[wide] -= N0[wide] * 0.8 * step((np.abs(G["stand"][wide, 0]) - 13.5) / 3)[:, None]      # noqa: F821
        if s in UNDER:                                               # the waistcoat's far end, which nobody sees, stays well under the jacket
            P -= N0 * (UNDER[s] * np.isin(name, ("vest_l", "vest_r")) * step((np.abs(x) - border(y) - 2.5) / 3.5))[:, None]      # noqa: F821
        if s in INWARD:                                              # the hanging hand goes through the skirt of a stout man; between skirt and thigh one saw its fingers
            on = starts(name, "facing")
            P[on] += (N0 * (INWARD[s][0] * np.exp(-((y - INWARD[s][1]) / 9) ** 4) * step((np.abs(x) - 9) / 5))[:, None])[on]      # noqa: F821
        for m, at in feet:
            P[m] = q[m] + ride(at, P) - ride(at, q)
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
