"""The wide suit's mesh. Its fronts turn, its lapels reach the sleeves and its tie lies wide behind the fronts: on the body shapes all
three need more care than the common file takes, hence the additions here. And its sleeves break at the elbow."""
import pickle

import numpy as np

from run import like
from suit_parts import off_neck

name, __name__ = __name__, "gamemesh"                                # the common file's last lines wait for what is added here
like(globals())
__name__ = name

TURNED = {}
PIT = np.array([17.9, 125.6, 4.0]), np.array([3.0, 4.0, 3.0])        # behind the armpit: middle and reach of the place where the cloth goes wholly with the arm
COLLARBONE = (138, 142), (5, 13), (0.9, 0.12)                        # beside the neck: from which height on, how far out, how much more of it there
CROOK, POINT = (3.0, 1.0), (2.6, -2.6)                               # in the crook, on the elbow's point: over how many cm each way the arm's bones change over, and how far past the joint
LOOSER = dict(infant=0.6)                                            # on this build the shirt collar's fold stands further off the neck again, by this share of what it does on every build
# on these builds all cloth beside the neck stands further off it, or a raised arm lets the shoulder out between the two collars: by how many
# cm, at which angle round the neck (0 in front) how much of that, and how much deeper there lies what the jacket's collar hides
BESIDE, WHERE, SUNK = dict(fat=0.9, infant=0.5), [(50, 0), (72, 1), (100, 1), (130, 0)], 0.15
HELD = 0.4                                                           # the sleeve keeps its form in this share of the bend that it was made in
_smooth, _shapes, _grain, _torso_weights, _pull = smooth, shapes, grain, torso_weights, pull


def elbows(G, pieces):
    """Sleeves that break at the elbow. The common weights change over from upper arm to forearm within 11 cm in the crook and 5 on
    the elbow's point, vanilla's coats within 2 and 6: ours bent like a hose when the arms were crossed. On the point the change
    lies further up the arm: so the forearm's cloth makes the corner, which was cut off there. The sleeve was made on half bent arms;
    it keeps its form close to hanging, so that a hanging one gets no new crease, and all further bending goes by the new weights.
    The bake needs it as it was made: that stays in G["made"]."""
    G["made"] = {k: G[k] for k in ("p", "n", "ix", "w")}
    W, (_, (S, E, H)) = G["W"].copy(), arms(**FLEX)
    for i, p in enumerate(pieces):
        if p.name.startswith("sleeve"):
            m, side, mid = np.where(G["piece"] == i)[0], [p.side, 1, 1], cloth(p)[0].mean(1)
            far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]      # cm along the sleeve, by the cloth's own rows
            far -= far[np.linalg.norm(mid - E * side, axis=1).argmin()]
            row = np.clip(np.round(G["rc"][m, 0]).astype(int), 0, len(mid) - 1)
            down, out = unit(np.gradient(mid, axis=0))[row], G["stand"][m] - mid[row]
            out = unit(out - (out * down).sum(1, keepdims=True) * down)
            k = np.clip(0.5 + 0.5 * out @ (unit(unit(H - E) - unit(E - S)) * side), 0, 1) ** 1.5      # 1 in the crook, 0 on the elbow's point
            half, past = (k * a + (1 - k) * b for a, b in zip(CROOK, POINT))
            e = step((far[row] - past + half) / (2 * half))
            up, el, fo = (BONES.index("bn_%s_%s" % ("l" if p.side > 0 else "r", b)) for b in ("deltoid", "elbow", "forearm"))
            arm, f = W[m][:, [up, el, fo]].sum(1), W[m, fo] / np.maximum(W[m, el] + W[m, fo], 1e-9)
            W[m, up], W[m, el], W[m, fo] = arm * (1 - e), arm * e * (1 - f), arm * e * f
    n = np.bincount(G["seam"])
    ix, w, W = four(np.stack([np.bincount(G["seam"], x) / n for x in W.T], 1)[G["seam"]])
    m, M = abs(W - G["W"]).sum(1) > 1e-6, matrices(**{k: v * HELD for k, v in FLEX.items()})
    A, q, n = np.linalg.inv(blend(W[m], M)) @ blend(G["W"][m], M), G["p"].copy(), G["n"].copy()
    q[m] = np.einsum("vij,vj->vi", A[:, :3, :3], q[m]) + A[:, :3, 3]
    n[m] = back(unit(np.einsum("vb,bij,vj->vi", G["W"][m], M[:, :3, :3], n[m])), W[m], M)
    G.update(p=q, n=n, ix=ix, w=w, W=W)


def torso_weights(p):
    """More of the collarbone beside the neck, as skin and vanilla's coats have it: on a fat body with the arms before the chest a
    patch of the shoulder came out beside the shirt's collar."""
    W, (x, y, _) = _torso_weights(p), np.abs(np.asarray(p, float)).T
    spine, sides = BONES.index("bn_sp_thoracic"), [BONES.index("bn_%s_clavicle" % s) for s in "lr"]
    (low, high), out, much = COLLARBONE
    more = W[:, sides] * (step((y - low) / (high - low)) * np.interp(x, out, much))[:, None]
    W[:, sides] += more
    W[:, spine] -= more.sum(1)
    return W


def pull(q, s, on_arm):
    """Behind the armpit the skin belongs to the arm alone, the cloth at the seam did so by three fifths only. With an arm on the back
    it stayed behind, and a patch of skin came out on fat bodies."""
    a = _pull(q, s, on_arm)
    return a + (1 - a) * np.exp(-(((q * [s, 1, 1] - PIT[0]) / PIT[1]) ** 2).sum(1))


def smooth(X, A, key, times):
    """Turned edges and hems go with the edge that they belong to. Smoothed by themselves, as narrow as they are, they stay behind
    the wide cloth beside them and are drawn out to a strip."""
    Y = _smooth(X, A, key, times)
    Y[TURNED["points"]] = Y[TURNED["edge"]]
    return Y


def grain(parts, pieces):
    """The knot shows two whole drops of the paisley: unshifted, the end of one stood in the middle of its lower edge like a ring.
    The stripes of the shirt run down its collar points, as they do on the jacket's collar: along it they lay level across them."""
    cm = _grain(parts, pieces)
    cm["tie_knot"] = cm["tie_knot"] + 4.05
    for k in ("shirt_collar_l", "shirt_collar_r"):
        cm[k] = cm[k][:, ::-1] * [1, -1]
    return cm


def turned_edges(G, pieces):
    """Points of the turned edges and hems of fronts and back, and the point of the edge to which each belongs."""
    points, edge = [], []
    for i, p in enumerate(pieces):
        if p.name in ("front_l", "front_r", "back"):
            at = {tuple(rc): k for rc, k in zip(G["rc"][G["piece"] == i], np.where(G["piece"] == i)[0])}
            r1, c1 = p.r[p.r >= p.r0][0], p.c[p.c >= p.c0][0]
            for (r, c), k in at.items():
                e = at.get((max(r, r1), max(c, c1)), k)
                if e != k:
                    points.append(k)
                    edge.append(e)
    return dict(points=np.array(points), edge=np.array(edge))


def lean(a, n, m):
    """Vectors a, turned the way that takes the directions n to the directions m."""
    v, c = np.cross(n, m), (n * m).sum(1, keepdims=True)
    return a * c + np.cross(v, a) + v * (v * a).sum(1, keepdims=True) / (1 + c)


def feet(G, pieces):
    """Flaps and breast pocket: the end of their turned edge, which runs into the jacket. Its points, for each of them the one inside
    the edge that knows the way down, the jacket under it, and how high above that it lies (so below 0)."""
    out = []
    for i, p in enumerate(pieces):
        if p.name.startswith(("flap", "welt")):
            m = np.where(G["piece"] == i)[0]
            rc, low, up = G["rc"][m], np.array([p.r0, p.c0]), np.array([p.r0, p.c0]) + p.core - 1
            inside = np.where(((rc >= low) & (rc <= up)).all(1))[0]
            near = m[inside[cKDTree(rc[inside]).query(np.clip(rc, low, up))[1]]]
            base = G["tri"][np.isin(np.array(G["names"])[G["piece"][G["tri"][:, 0]]], ("front_l" if p.side > 0 else "front_r", "back"))]
            h = high(G["p"], G["n"], m, near, base)
            out.append((m[h < -0.05], near[h < -0.05], base, h[h < -0.05]))
    return out


def high(P, N, m, near, base):
    return cast(P[m] + N[near] * 2, -N[near], P, base, 6.0) - 2


def beside(q, part, far):
    """The way of every point for `far` cm more room beside the neck. It dies away slowly, up to 22 cm out: within 4 cm the hidden edge of
    the fronts came out black through the jacket's own collar. That edge sinks a little too, but not as far out as the collar's rim lies:
    there one would look in under it."""
    out = np.hypot(q[:, 0], q[:, 2] + 3.5)
    way = off_neck(q, 1, WHERE) - q                                  # as long as WHERE says for this angle
    hidden = np.isin(part, ("front_l", "front_r", "back", "lining")) * np.linalg.norm(way, axis=1) * step((q[:, 1] - 143) / 2.5) * (1 - step((out - 10.5) / 2))
    return way * (far * step((q[:, 1] - 139) / 5) * (1 - step((out - 13) / 9)))[:, None] - [0, SUNK, 0] * hidden[:, None]


def shapes(G, pieces):
    elbows(G, pieces)
    TURNED.update(turned_edges(G, pieces))
    _shapes(G, pieces)
    part, q, tri = np.array(G["names"])[G["piece"]], G["p"], G["tri"]
    of = lambda *k: np.any([np.char.startswith(part.astype(str), x) for x in k], 0)
    key = np.unique(G["seam"] + of("facing") * (G["seam"].max() + 1), return_inverse=True)[1].ravel()
    N0 = vertex_normals(q, tri, key)
    # what lies on the jacket or inside it moves with the cloth under it; here it also turns with it, and so stays as far away as it was
    ride = []
    for m, base in ((of("lapel_l", "flap_l", "facing_l", "welt", "button_0"), ("front_l", "back")), (of("lapel_r", "flap_r", "facing_r", "button_1"), ("front_r", "back")),
                    (of("collar", "lining"), ("front_l", "front_r", "back"))):
        t, b, _ = onto(q[m], q, tri[np.isin(part, base)[tri[:, 0]]])
        ride.append((m, t, b[..., None], q[m] - (q[t] * b[..., None]).sum(1)))
    roll = []                                                        # the facing's edge below the lapel's roll goes with the lapel
    for i, p in enumerate(pieces):
        if p.name.startswith("facing"):
            m = np.where((G["piece"] == i) & (G["rc"][:, 1] == 0) & (G["rc"][:, 0] >= p.on_lapel[0]) & (G["rc"][:, 0] <= p.on_lapel[1]))[0]
            t, b, _ = onto(q[m], q, tri[(part == "lapel" + p.name[-2:])[tri[:, 0]]])
            roll.append((m, t, b[..., None], q[m] - (q[t] * b[..., None]).sum(1)))
    m = np.where(part == "stand")[0]                                 # and the band inside the shirt's collar with that: the common file pushes its front back to the throat
    t, b, _ = onto(q[m], q, tri[of("shirt_collar")[tri[:, 0]]])
    roll.append((m, t, b[..., None], q[m] - (q[t] * b[..., None]).sum(1)))
    wrists = []                                                      # the last ring of a cuff stays in the wrist, or one looks past it into the sleeve
    for s in (1, -1):
        E, H = (JOINT[j] * [s, 1, 1] for j in ("elbow", "wrist"))
        ax, m = unit(H - E), np.where(of("cuff") & (q[:, 0] * s > 0))[0]
        m = m[G["rc"][m, 0] == G["rc"][m, 0].max()]
        out = q[m] - H - ((q[m] - H) @ ax)[:, None] * ax
        wrists.append((m, out / np.linalg.norm(out, axis=1, keepdims=True)))
    neck = onto(q, q, tri[of("shirt_collar")[tri[:, 0]]])[2]         # not at the neck, where they go with the shirt's collar
    loose = np.where(of("lapel", "collar"), step((neck - 1.0) / 3.5), 1)[:, None]
    blade = np.where(part == "tie_blade")[0]
    row = np.unique(G["rc"][blade, 0], return_inverse=True)[1].ravel()
    fronts = tri[of("front", "lapel")[tri[:, 0]]]

    def before(P, deep=3.0):
        """How far the innermost cloth of the fronts lies before each point of the tie; below 0: behind it."""
        return cast(P[blade] + [0, 0, deep], np.tile([0, 0, -1.0], (len(blade), 1)), P, fronts, 2 * deep) - deep

    plain, edges = before(q), feet(G, pieces)
    under = (plain > 0) & (plain < 2.9)
    fold = np.where(of("shirt_collar"))[0]
    up = 1 - step((G["rc"][fold, 1] - G["rc"][fold, 1].min()) / np.ptp(G["rc"][fold, 1]) / 0.7)
    for s, (P, _) in G["shapes"].items():
        P[fold] += off_neck(q[fold], up * LOOSER.get(s, 0)) - q[fold]
        if s in BESIDE:
            P += beside(q, part, BESIDE[s])
        N = vertex_normals(P, tri, key)
        for m, t, b, off in ride:
            P[m] += loose[m] * (lean(off, unit((N0[t] * b).sum(1)), unit((N[t] * b).sum(1))) - off)
        for m, t, b, off in roll:
            P[m] = (P[t] * b).sum(1) + off
        for m, out in wrists:
            far = cast(P[m] + out, -out, *skin(s), 4.0) - 1
            P[m] -= out * np.where(far < 2.9, np.maximum(far + 0.3, 0), 0)[:, None]
        for m, near, base, was in edges:                             # a flap keeps its length and so stands off a round belly: its edge reaches down again
            now = high(P, N, m, near, base)
            P[m] -= N[near] * np.where(now < 3.9, now - was, 0)[:, None]
        now = before(P)
        lack = np.where(under & (now < 2.9), np.clip(np.minimum(plain, 0.35) - now, 0, 2), 0)
        back = np.zeros(row.max() + 1)
        np.maximum.at(back, row, lack)
        for _ in range(2):                                           # whole rows, and the next ones with them: a tie does not bend sharply
            back = np.maximum(back, np.convolve(np.pad(back, 1, mode="edge"), (0.3, 0.4, 0.3), "valid"))
        P[blade, 2] += back[row]
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))
        print("  %s: the tie goes back by up to %.2f cm" % (s, back.max()))


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    report(G, pieces)
