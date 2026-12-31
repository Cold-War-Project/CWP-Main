"""The narrow suit's mesh: on every body shape the shirt's collar under the jacket keeps its distance."""
import pickle

import numpy as np

from run import like

name, __name__ = __name__, "gamemesh"                                # the common file's last lines wait for what is added here
like(globals(), CROOK=(3.0, 2.0), SIDES=2.5,                         # so slim a sleeve gaped in the crook of a thick arm: it breaks further down, and evenly enough
     BESIDE=dict(fat=1.3, infant=0.9), SUNK=(0.15, 0, 0.5))          # its collars lie closer to the neck: on two builds they need more room there than the first suit's
__name__ = name
GAP, OFF = 0.30, 0.70                       # the shirt's collar: cm from the jacket over it and from the skin under it
_seated = seated


def seated(G, pieces):
    """The common file's, and then once more what the jacket hides of the shirt's collar: it lies on the upper part of the shirt's, whose
    edge a thick neck pushes out further. It is drawn in until it lies GAP below the jacket, or as far as the skin lets it."""
    _seated(G, pieces)
    part, tri, key, col = np.array(G["names"])[G["piece"]].astype(str), G["tri"], seams(G), G["rc"][:, 1]
    of = lambda *k: np.any([np.char.startswith(part, x) for x in k], 0)
    wall = of("lapel", "collar") & (col < 5.01)                      # the roll's inner wall lies behind the shirt collar by right
    jacket = tri[of("front", "back", "sleeve", "lapel", "collar")[tri[:, 0]] & ~wall[tri].all(1)]
    V, N, N0 = G["stand"], G["stand_n"], vertex_normals(G["p"], tri, key)
    for name in ("shirt_collar_l", "shirt_collar_r"):
        m = np.where(part == name)[0]
        edge = np.unique(col[m])[-3]                                 # the last two columns are the edge's thickness: they go with it
        like_edge = np.array([np.argmin(np.abs(G["rc"][m, 0] - a) * 1e3 + np.abs(col[m] - min(b, edge))) for a, b in G["rc"][m]])
        hidden = cast(V[m] + N[m] * 0.02, N[m], V, jacket, 3.0) < 3.0
        for s, (P, n) in G["shapes"].items():
            if s == "fat":                                           # pushed off by itself it came out through the jacket's collar; on other builds it closes the gap
                P[m] = P[m][like_edge] + G["p"][m] - G["p"][m][like_edge]
            far, down = cast(P[m] + n[m] * 3.5, -n[m], P, jacket, 6.0), cast(P[m], -n[m], *skin(s), 4.0)
            need = (hidden & (far < 6)) * np.clip(GAP - 3.5 + far, 0, np.maximum(down - OFF, 0))      # a build whose jacket lies further out shows more of it: that part stays
            P[m] -= (n[m] * need[:, None])[like_edge]
    for s, (P, _) in G["shapes"].items():
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))


if __name__ == "__main__":
    pieces, d = (pickle.load(open(WORK + "/%s.pkl" % k, "rb")) for k in ("pieces", "jacket"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    report(G, pieces)
