"""The narrow suit's game mesh: beside the neck the jacket goes with the shoulder as the skin does, and on every body shape the
shirt under it keeps its distance."""
import pickle

import numpy as np

from run import like

UNDER, ROOM, SIDE = 0.75, 0.6, 0.5         # front and back under the jacket's collar: cm below it, cm left over the skin, share of the points beside
GAP, OFF = 0.40, 0.35                       # the shirt's collar: cm from the jacket over it and from the skin under it

if __name__ == "__main__":
    import gamemesh as g                                             # as a module, so that build() finds the shapes() below
    pieces, d = (pickle.load(open(g.WORK + "/%s.pkl" % k, "rb")) for k in ("pieces", "jacket"))
    G = g.build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(g.WORK + "/game.pkl", "wb"))
    g.report(G, pieces)
else:
    like(globals())
    common, common_weights = shapes, torso_weights

    def torso_weights(p):
        """More of the collarbone beside the neck, as skin and vanilla's coats have it: with less, the skin comes through when an
        arm is raised or the shoulders go forward."""
        W, (x, y, _) = common_weights(p), np.abs(np.asarray(p, float)).T
        spine, sides = BONES.index("bn_sp_thoracic"), [BONES.index("bn_%s_clavicle" % s) for s in "lr"]
        more = W[:, sides] * (step((y - 138) / 4) * np.interp(x, (5, 13), (0.9, 0.12)))[:, None]
        W[:, sides] += more
        W[:, spine] -= more.sum(1)
        return W

    def shapes(G, pieces):
        """The jacket's collar rides on the upper part of the shirt's, whose edge a thick neck pushes out further: what the jacket hides
        of the shirt is drawn in again until it lies GAP below it, or as far as the skin lets it. Before that, front and back are
        pressed in under the jacket's own collar: their triangles are large there and came through it on a fat neck. Only on that shape: on the others it brings the
        shirt through."""
        common(G, pieces)
        name, tri, key, col = np.array(G["names"])[G["piece"]].astype(str), G["tri"], G["seam"], G["rc"][:, 1]
        of = lambda *k: np.any([np.char.startswith(name, x) for x in k], 0)
        wall = of("lapel", "collar") & (col < 5.01)                  # the roll's inner wall lies behind the shirt collar by right
        jacket = tri[of("front", "back", "sleeve", "lapel", "collar")[tri[:, 0]] & ~wall[tri].all(1)]
        V, N = G["stand"], G["stand_n"]
        N0 = vertex_normals(G["p"], tri, key)
        shell, over = of("front", "back"), jacket[of("lapel", "collar")[jacket[:, 0]]]
        m = np.where(shell)[0]
        m = m[cast(V[m] - N[m] * 0.1, N[m], V, over, 3.0) < 3.0]
        front = tri[shell[tri[:, 0]]]
        P, n = G["shapes"]["fat"]
        up, down = 2.0 - cast(P[m] + n[m] * 2.0, -n[m], P, over, 3.9), cast(P[m], -n[m], *skin("fat"), 4.0)
        own, near = np.zeros(key.max() + 1), np.zeros(key.max() + 1)
        np.maximum.at(own, key[m], np.where(up > -1.9, np.clip(UNDER - up, 0, np.clip(down - ROOM, 0, 1)), 0))
        np.maximum.at(near, key[front], own[key[front]].max(1)[:, None])
        P[shell] -= (n * np.maximum(own, SIDE * near)[key, None])[shell]
        for part in ("shirt_collar_l", "shirt_collar_r"):
            m = np.where(name == part)[0]
            edge = np.unique(col[m])[-3]                             # the last two columns are the edge's thickness: they go with it
            like_edge = np.array([np.argmin(np.abs(G["rc"][m, 0] - a) * 1e3 + np.abs(col[m] - min(b, edge))) for a, b in G["rc"][m]])
            hidden = cast(V[m] + N[m] * 0.02, N[m], V, jacket, 3.0) < 3.0
            for s, (P, n) in G["shapes"].items():
                up, down = 3.5 - cast(P[m] + n[m] * 3.5, -n[m], P, jacket, 6.0), cast(P[m], -n[m], *skin(s), 4.0)
                need = hidden * np.clip(GAP - up, 0, np.maximum(down - OFF, 0))
                P[m] -= (n[m] * need[:, None])[like_edge]
        for s, (P, n) in G["shapes"].items():
            m = of("shirt_collar")
            n[m] = unit(G["n"] + vertex_normals(P, tri, key) - N0)[m]
