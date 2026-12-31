"""The tunic's game mesh: the suit's step with what is sewn on the tunic, and with the pattern coordinates of its trimmings. Step 4.

    python3 run.py officer_west gamemesh [draft]                     draft: the texture layout is searched for a moment only
"""
import hashlib
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from base import common                                              # (first: it makes officer_shared importable)
import neck

# What moves with what lies under it: first the cloth, then the metal on it.
RIDES = [(k + t, base) for t, front in (("l", "front_l"), ("r", "front_r")) for k, base in (
    ("flap_", (front,)), ("pocket_", (front,)), ("pflap_", (front,)), ("strap_", (front, "back")))] + [("ribbons_0", ("front_l",)), ("ribbons_1", ("front_l",)),
                                                                                                  ("tab_l", ("collar",)), ("tab_r", ("collar",))]
METAL = [("button_%d" % i, ("front_l",)) for i in range(4)] + [(k + t, (base + t,)) for t in "lr" for k, base in (
    ("badge_", "lapel_"), ("button_flap_", "pflap_"), ("button_strap_", "strap_"), ("star_0_", "strap_"), ("star_1_", "strap_"))] + [("button_tab_" + t, ("tab_" + t,)) for t in "lr"]

common(globals(), lines=[
    ('for n, base in (("welt", "front_l"), ("square", "front_l"), ("flap_l", "front_l"), ("flap_r", "front_r"), ("facing_l", "front_l"), ("facing_r", "front_r")):      # they move with the front\n', "for n, base in ():\n"),
    ('    G["ix"], G["w"], W = four(W)\n', '    G["ix"], G["w"], W = four(on_the_cloth(G, W, where))\n'),
    ("    shapes(G, pieces)\n    return G\n", "    shapes(G, pieces)\n    still_on(G, where)\n    return G\n"),
    ('of("lapel", "collar", "flap", "welt", "square", "button", "facing")', 'of("lapel", "collar", "flap", "pocket", "pflap", "ribbons", "strap")'),
    ('right = of("lapel_r", "flap_r", "button_1", "facing_r")',
     'right = of("lapel_r", "flap_r", "pocket_r", "pflap_r", "strap_r")\n    tabs = [(name == n, onto(q[name == n], q, part(of(*base)))) for n, base in RIDES if n.startswith(("tab_", "under_"))]\n    metal = [(name == n, onto(q[name == n], q, part(of(*base)))) for n, base in METAL]\n    rims = turned_edges(G, pieces)'),
    ("        d[lies] += (ride(over, d) - d[lies]) * lies_t\n", "        d[rims[0]] = d[rims[1]]\n        d[lies] += (ride(over, d) - d[lies]) * lies_t\n"),
    ("        d[lapels] += (ride(neck, d) - d[lapels]) * near_neck\n", "        d[lapels] += (ride(neck, d) - d[lapels]) * near_neck\n        for m, at in tabs:\n            d[m] = ride(at, d)\n"),
    ('        for k in ("flap_l", "flap_r"): ', "        for k in (): "),      # lengthened, a flap reaches over cloth that bends elsewhere, and sinks into it
    ("        for k, p in enumerate(pieces):\n            if p.kind == \"button\":\n                m = G[\"piece\"] == k\n                d[m] = d[m].mean(0)\n",
     "        for m, at in metal:                                          # it tilts with the cloth under it, but keeps its form\n            d[m] = stiff(q[m], ride(at, d))\n")])


suit_shapes, suit_weights = shapes, torso_weights                    # noqa: F821
UNDER, ROOM, SIDE = 0.75, 0.3, 0.5                                   # front and back under the coat's collar: cm below it, cm left over the skin, share of the points beside
GAP, DEEP, OFF = 0.35, 0.80, 0.30                                    # the shirt's collar: cm from the coat over it (on fat the second), and from the skin under it


def torso_weights(p):
    """As in the narrow suit: more of the collarbone beside the neck, as the skin has it, or the skin comes through beside the collar when
    an arm is raised or the shoulders go forward."""
    W, (x, y, _) = suit_weights(p), np.abs(np.asarray(p, float)).T
    spine, sides = BONES.index("bn_sp_thoracic"), [BONES.index("bn_%s_clavicle" % s) for s in "lr"]      # noqa: F821
    more = W[:, sides] * (step((y - 138) / 4) * np.interp(x, (5, 13), (0.9, 0.12)))[:, None]      # noqa: F821
    W[:, sides] += more
    W[:, spine] -= more.sum(1)
    return W


def coat_over(G):
    """The coat's triangles that lie over the shirt's collar: not the inner wall of the roll, which lies behind it by right."""
    name = np.array(G["names"])[G["piece"]].astype(str)
    of = lambda *k: np.any([np.char.startswith(name, x) for x in k], 0)      # noqa: E731
    wall = of("lapel", "collar") & (G["rc"][:, 1] < 5.01)
    return G["tri"][of("front", "back", "sleeve", "lapel", "collar")[G["tri"][:, 0]] & ~wall[G["tri"]].all(1)]


def under_the_collar(G, W, where, soft=1.0):
    """What the coat hides of the shirt's collar moves like the coat over it, from `soft` cm inside. With weights of its own it rose further
    with the collarbone and came through when an arm was raised."""
    m = where("shirt_collar_l", "shirt_collar_r")
    q, n, coat = G["stand"][m], G["stand_n"][m], coat_over(G)
    free = cast(q + n * 0.02, n, G["stand"], coat, 3.0) >= 3.0       # noqa: F821
    t, b, _ = onto(q, G["stand"], coat)                              # noqa: F821
    k = step(cKDTree(q[free]).query(q)[0] / soft)[:, None]           # noqa: F821
    W[m] = W[m] * (1 - k) + (W[t] * b[..., None]).sum(1) * k


def rolled(G, soft=6.5, reach=5.5):
    """The edge where lapels and collar roll over runs on in one line on every body shape. Its upper part goes with the shirt's collar and its
    lower part with the chest, and on a heavy man those two part: the edge had steps."""
    name, rc, V = np.array(G["names"])[G["piece"]].astype(str), G["rc"], G["stand"]
    line = []
    for part, up in (("lapel_l", 1), ("collar", 1), ("lapel_r", -1)):
        i = np.where((name == part) & (rc[:, 1] == rc[name == part, 1].min()))[0]
        line.append(i[np.argsort(rc[i, 0])][::up])
    line = np.concatenate(line)
    line = line[np.r_[True, np.linalg.norm(np.diff(V[line], axis=0), axis=1) > 0.05]]      # (the ends of the pieces meet)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[line], axis=0), axis=1))]
    k = len(s)
    a, b = np.diff(s)[:-1], np.diff(s)[1:]                           # as a thin rod that is held by springs, and fast at its ends
    bend = np.zeros((k - 2, k))
    r = np.arange(k - 2)
    bend[r, r], bend[r, r + 1], bend[r, r + 2] = 2 / (a * (a + b)), -2 / (a * b), 2 / (b * (a + b))
    h = np.gradient(s)
    hold = h * np.where((s < 1.5) | (s > s[-1] - 1.5), 1e3, 1.0)
    M = np.linalg.solve(np.diag(hold) + soft ** 4 * bend.T @ np.diag((a + b) / 2) @ bend, np.diag(hold))
    far, near = cKDTree(V[line]).query(V, 6)
    w = np.exp(-(far ** 2 - far[:, :1] ** 2) / 2)
    w = w / w.sum(1, keepdims=True) * (1 - step(far[:, :1] / reach)) * np.where(np.char.startswith(name, "shirt") | np.char.startswith(name, "tie") | (name == "stand"), 0, 1)[:, None]      # noqa: F821
    m = name == "shirt_front"
    w[m] = 0
    under = np.where(m)[0][tucked(V[m])[:, 0] > 0]                   # what the lapels hide of the shirt goes with them # noqa: F821
    g = np.exp(-(far[under] ** 2 - far[under, :1] ** 2) / 2)
    w[under] = g / g.sum(1, keepdims=True) * (1 - step(far[under, :1] / reach)) * tucked(V[under])      # noqa: F821
    for kind, (P, _) in G["shapes"].items():
        d = (P - G["p"])[line]
        more = M @ d - d
        go = (more[near] * w[..., None]).sum(1)
        for i in np.unique(G["piece"][np.char.startswith(name, "button") | np.char.startswith(name, "badge")]):
            go[G["piece"] == i] = go[G["piece"] == i].mean(0)        # metal keeps its form
        P += go
        print("  roll on %s: moved by up to %.2f cm" % (kind, np.linalg.norm(go, axis=1).max()))


def shapes(G, pieces):
    """As in the narrow suit: a thick neck pushes the shirt's collar out through the coat's. What the coat hides of it on the plain build is
    drawn in again until it lies GAP below the coat, or as far as the skin lets it. On the fattest neck front and back come through the
    coat's own collar as well, and are pressed in first."""
    suit_shapes(G, pieces)
    rolled(G)
    neck.clear(G)
    name, tri, key, col = np.array(G["names"])[G["piece"]].astype(str), G["tri"], G["seam"], G["rc"][:, 1]
    of = lambda *k: np.any([np.char.startswith(name, x) for x in k], 0)      # noqa: E731
    V, N, coat = G["stand"], G["stand_n"], coat_over(G)
    shell, over = of("front", "back"), coat[of("lapel", "collar")[coat[:, 0]]]
    m = np.where(shell)[0]
    m = m[cast(V[m] - N[m] * 0.1, N[m], V, over, 3.0) < 3.0]         # noqa: F821
    front = tri[shell[tri[:, 0]]]
    P, n = G["shapes"]["fat"]
    up, down = 2.0 - cast(P[m] + n[m] * 2.0, -n[m], P, over, 3.9), cast(P[m], -n[m], *skin("fat"), 4.0)      # noqa: F821
    own, near = np.zeros(key.max() + 1), np.zeros(key.max() + 1)
    np.maximum.at(own, key[m], np.where(up > -1.9, np.clip(UNDER - up, 0, np.clip(down - ROOM, 0, 1)), 0))
    a = np.where(shell & (V[:, 1] > 140) & (np.abs(V[:, 0]) < 13))[0]      # and under the shirt's, where that has come to lie over them
    up2, down = 1.2 - cast(P[a] + n[a] * 1.2, -n[a], P, tri[of("shirt_collar")[tri[:, 0]]], 2.4), cast(P[a], -n[a], *skin("fat"), 4.0)      # noqa: F821
    np.maximum.at(own, key[a], np.where(up2 > -1.2, np.clip(GAP - up2, 0, np.clip(down - ROOM, 0, 1.2)), 0))
    np.maximum.at(near, key[front], own[key[front]].max(1)[:, None])
    print("  front and back under the collar on fat: %d of %d points stood out, pressed in by up to %.2f cm" % ((up < 0).sum(), len(m), own.max()))
    P[shell] -= (n * np.maximum(own, SIDE * near)[key, None])[shell]
    for part in ("shirt_collar_l", "shirt_collar_r", "shirt_front"):
        m = np.where((name == part) & ((part != "shirt_front") | (V[:, 1] > 137)))[0]      # of the shirt's front the corners beside the neck
        edge = np.unique(col[m])[-3] if part != "shirt_front" else np.inf      # a collar's last two columns are its edge's thickness: they go with it
        like_edge = np.array([np.argmin(np.abs(G["rc"][m, 0] - a) * 1e3 + np.abs(col[m] - min(b, edge))) for a, b in G["rc"][m]])
        hidden = cast(V[m] + N[m] * 0.02, N[m], V, coat, 3.0) < 3.0  # noqa: F821
        for s, (P, n) in G["shapes"].items():
            up, down = 3.5 - cast(P[m] + n[m] * 3.5, -n[m], P, coat, 6.0), cast(P[m], -n[m], *skin(s), 4.0)      # noqa: F821
            need = hidden * (up > -2.4) * (down < 4) * np.clip((DEEP if s == "fat" else GAP) - up, 0, np.maximum(down - OFF, 0))      # (where neither is met, it stays)
            print("  %s on %s: %d of %d hidden points stood out by up to %.2f cm, drawn in by up to %.2f" % (part, s, (hidden & (up < 0)).sum(), hidden.sum(), -np.maximum(up * hidden, -2.5).min(), need.max()))
            P[m] -= (n[m] * need[:, None])[like_edge]
    normals_again(G)


def normals_again(G):
    """Normals of the body shapes after their points were moved once more."""
    N0 = vertex_normals(G["p"], G["tri"], G["seam"])                 # noqa: F821
    for P, n in G["shapes"].values():
        n[:] = unit(G["n"] + vertex_normals(P, G["tri"], G["seam"]) - N0)      # noqa: F821


def turned_edges(G, pieces):
    """Points on the turned edges of fronts and back, and those on the cloth beside them: a body shape moves both alike. Lifted off the
    body each along its own normal, the front edge went aside and stood out from under the lapel."""
    a, b = [], []
    for i, p in enumerate(pieces):
        if p.name.startswith(("front", "back")):
            m = np.nonzero(G["piece"] == i)[0]
            at = {tuple(rc): k for rc, k in zip(G["rc"][m], m)}
            for (r, c), k in at.items():
                to = at.get((max(r, p.r0), max(c, p.c0)), k)
                if to != k:
                    a.append(k), b.append(to)
    return np.array(a), np.array(b)


def on_the_cloth(G, W, where):
    """What lies on the cloth goes with it in every pose; metal does it as one piece."""
    from ride import glued, poses
    if "shirt_collar_l" in G["names"]:
        under_the_collar(G, W, where)
    A, W, V = poses(), four(W)[2], G["stand"]                        # noqa: F821
    for n, base in RIDES + METAL:
        m = where(n)
        q = V[m].mean(0, keepdims=True) if (n, base) in METAL else V[m]
        t, b, _ = onto(q, V, G["tri"][where(*base)[G["tri"][:, 0]]])      # noqa: F821
        W[m] = glued(A, q, V, W, t, b)
    return W


def still_on(G, where, builds=("fat", "old", "thick", "thin")):
    """Says how far what lies on the cloth sinks into it at worst, in any pose, on the plain build and on others."""
    from ride import poses, sunk
    A, V = poses(stand=False), G["stand"]
    for n, base in RIDES:
        m = where(n)
        t, b, _ = onto(V[m], V, G["tri"][where(*base)[G["tri"][:, 0]]])      # noqa: F821
        print("  %-12s sinks at most: " % n + ", ".join("%.2f %s" % (sunk(A, P[m], P, G["W"], t, b, G["W"][m]).max(), k) for k, P in [("plain", G["p"])] + [(k, G["shapes"][k][0]) for k in builds]))


def stiff(p, d):
    """The turn and shift of points p that comes closest to moving them by d."""
    a, b = p - p.mean(0), p + d - (p + d).mean(0)
    U, _, V = np.linalg.svd(a.T @ b)
    R = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V
    return a @ R + (p + d).mean(0) - p


def pack(charts, tris, seeds=range(4)):
    """As the common one, with four workers: other work goes on beside this. The same charts keep the layout of the last run."""
    from layout import packed
    draft = "draft" in sys.argv
    mark = hashlib.sha256(b"".join(np.round(c, 3).tobytes() + t.tobytes() for c, t in zip(charts, tris)) + bytes([draft])).hexdigest()
    store = Path(WORK) / "layout.pkl"                                # noqa: F821
    if store.exists():
        was, found = pickle.loads(store.read_bytes())
        if was == mark:
            return found
    if draft:
        found = packed(charts, tris, 0, tries=100)
    else:
        with Pool(4) as pool:
            found = max(pool.starmap(packed, [(charts, tris, s) for s in seeds], 1), key=lambda a: a[0])
    store.write_bytes(pickle.dumps((mark, found)))
    return found


# The fourth slot of the pattern masks holds everything that is trimmed in a colour of its own. Its pattern repeats only once in 54 cm
# and has four stripes, one above the other; which of them a trimming gets is decided by where its pattern coordinates lie.
STRIPES = dict(tab=0, braid=2, metal=3)
BRAID = 7.6, 9.5                                                     # from the sleeve's end up


def braid_rows(p):
    """The braid on the sleeve as rows of its fine grid: lower and upper edge. (The grid's last rows turn back inside.)"""
    mid = np.nanmean(p.P[:, ::6], 1)
    end = int(np.linalg.norm(mid - mid[0], axis=1).argmax())
    y = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid[:end + 1], axis=0), axis=1))]
    return [float(np.interp(y[-1] - cm, y, np.arange(len(y)))) for cm in BRAID]


suit_grain = grain                                                   # noqa: F821


def grain(parts, pieces):
    """Places on the cloth in cm; trimmed pieces are shifted so that their trimming falls into the middle of its stripe."""
    out = suit_grain(parts, pieces)
    middle = lambda name: (STRIPES[name] + 0.5) / 4 * CM_PER_REPEAT  # noqa: F821
    for d, p in zip(parts, pieces):
        q = out[p.name]
        if p.kind == "button":
            out[p.name] = q - q.mean(0) + [0, middle("metal")]
        elif p.kind == "tab":
            out[p.name] = q - (q.min(0) + q.max(0)) / 2 + [0, middle("tab")]
        elif p.name.startswith("sleeve"):
            a, b = braid_rows(p)
            m = np.abs(d["rc"][:, 0] - (a + b) / 2) < 25
            v = q[m, 1] - np.polyval(np.polyfit(d["rc"][m, 0], q[m, 1], 1), d["rc"][m, 0]) + np.polyval(np.polyfit(d["rc"][m, 0], q[m, 1], 1), (a + b) / 2)
            out[p.name] = q + [0, middle("braid") - v.mean()]
            print("  braid on %s: within %.1f cm of its stripe's middle" % (p.name, np.abs(v - v.mean()).max() + (BRAID[1] - BRAID[0]) / 2))
    return out


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))           # noqa: F821
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    G = build(pieces, d["jacket"], d["laid"])                        # noqa: F821
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))                   # noqa: F821
    report(G, pieces)                                                # noqa: F821
