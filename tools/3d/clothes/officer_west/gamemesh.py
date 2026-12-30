"""The tunic's game mesh: the suit's step with what is sewn on the tunic, and with the pattern coordinates of its trimmings. Step 4.

    python3 run.py officer_west gamemesh [draft]                     draft: the texture layout is searched for a moment only
"""
import pickle
import sys
from multiprocessing import Pool

import numpy as np

from base import common

# What moves with what lies under it: first the cloth, then the metal on it.
RIDES = [(k + t, base) for t, front in (("l", "front_l"), ("r", "front_r")) for k, base in (
    ("flap_", (front,)), ("pocket_", (front,)), ("pflap_", (front,)), ("strap_", (front, "back")))] + [("ribbons_0", ("front_l",)), ("ribbons_1", ("front_l",)),
                                                                                                  ("tabline_l", ("collar",)), ("tabline_r", ("collar",))]
METAL = [("button_%d" % i, ("front_l",)) for i in range(4)] + [(k + t, (base + t,)) for t in "lr" for k, base in (
    ("badge_", "lapel_"), ("button_flap_", "pflap_"), ("button_strap_", "strap_"), ("star_0_", "strap_"), ("star_1_", "strap_"))] + [("button_tab_" + t, ("collar",)) for t in "lr"]

common(globals(), lines=[
    ('for n, base in (("welt", "front_l"), ("square", "front_l"), ("flap_l", "front_l"), ("flap_r", "front_r"), ("facing_l", "front_l"), ("facing_r", "front_r")):      # they move with the front\n', "for n, base in ():\n"),
    ('    G["ix"], G["w"], W = four(W)\n', '    G["ix"], G["w"], W = four(on_the_cloth(G, W, where))\n'),
    ("    shapes(G, pieces)\n    return G\n", "    shapes(G, pieces)\n    still_on(G, where)\n    return G\n"),
    ('of("lapel", "collar", "flap", "welt", "square", "button", "facing")', 'of("lapel", "collar", "flap", "pocket", "pflap", "ribbons", "strap")'),
    ('right = of("lapel_r", "flap_r", "button_1", "facing_r")',
     'right = of("lapel_r", "flap_r", "pocket_r", "pflap_r", "strap_r")\n    cords = [(name == n, onto(q[name == n], q, part(of(*base)))) for n, base in RIDES if n.startswith("tabline")]\n    metal = [(name == n, onto(q[name == n], q, part(of(*base)))) for n, base in METAL]\n    rims = turned_edges(G, pieces)'),
    ("        d[lies] += (ride(over, d) - d[lies]) * lies_t\n", "        d[rims[0]] = d[rims[1]]\n        d[lies] += (ride(over, d) - d[lies]) * lies_t\n"),
    ("        d[lapels] += (ride(neck, d) - d[lapels]) * near_neck\n", "        d[lapels] += (ride(neck, d) - d[lapels]) * near_neck\n        for m, at in cords:\n            d[m] = ride(at, d)\n"),
    ('        for k in ("flap_l", "flap_r"): ', "        for k in (): "),      # lengthened, a flap reaches over cloth that bends elsewhere, and sinks into it
    ("        for k, p in enumerate(pieces):\n            if p.kind == \"button\":\n                m = G[\"piece\"] == k\n                d[m] = d[m].mean(0)\n",
     "        for m, at in metal:                                          # it tilts with the cloth under it, but keeps its form\n            d[m] = stiff(q[m], ride(at, d))\n")])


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
    """As the common one, with four workers: other work goes on beside this."""
    from layout import packed
    if "draft" in sys.argv:
        return packed(charts, tris, 0, tries=100)
    with Pool(4) as pool:
        return max(pool.starmap(packed, [(charts, tris, s) for s in seeds], 1), key=lambda a: a[0])


# The fourth slot of the pattern masks holds everything that is trimmed in a colour of its own. Its pattern repeats only once in 54 cm
# and has four stripes, one above the other; which of them a trimming gets is decided by where its pattern coordinates lie.
STRIPES = dict(tab=0, line=1, braid=2, metal=3)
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
        elif p.kind == "line":
            out[p.name] = q - q.mean(0) + [0, middle("line")]
        elif p.name.startswith("sleeve"):
            a, b = braid_rows(p)
            m = np.abs(d["rc"][:, 0] - (a + b) / 2) < 25
            v = q[m, 1] - np.polyval(np.polyfit(d["rc"][m, 0], q[m, 1], 1), d["rc"][m, 0]) + np.polyval(np.polyfit(d["rc"][m, 0], q[m, 1], 1), (a + b) / 2)
            out[p.name] = q + [0, middle("braid") - v.mean()]
            print("  braid on %s: within %.1f cm of its stripe's middle" % (p.name, np.abs(v - v.mean()).max() + (BRAID[1] - BRAID[0]) / 2))
        elif p.name == "collar":
            r = np.abs(d["rc"][:, 0] - p.r0 - (p.core[0] - 1) / 2) / ((p.core[0] - 1) / 2)      # 1 at both front ends, 0 behind
            m = r > 0.68
            out[p.name] = q + [0, middle("tab") - (q[m, 1].min() + q[m, 1].max()) / 2]
            print("  tabs on the collar: within %.1f cm of their stripe's middle" % (np.ptp(q[m, 1]) / 2))
    return out


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))           # noqa: F821
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    G = build(pieces, d["jacket"], d["laid"])                        # noqa: F821
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))                   # noqa: F821
    report(G, pieces)                                                # noqa: F821
