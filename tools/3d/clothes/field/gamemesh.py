"""The field jacket's game mesh: as the common gamemesh.py, with its own rules for what rides on what. Step 4, writes game.pkl.

Everything sewn on the jacket takes bones and body shapes from the cloth under it, tabs from the sleeve; the inside of the
collar follows the neck. Triangles that are hidden under other cloth are left out only at the very end."""
import pickle

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

from body import WORK
from common import common
from form import OPEN_Y
from layout import turned
from stand import BONES, JOINT, blend, matrices, step
from suit_drape import FLEX, sleeve_axis
from surface import unit
from tight import pack

suit = common("gamemesh")
LOOP, armhole, onto, above, skin = suit.LOOP, suit.armhole, suit.onto, suit.above, suit.skin
SIZE, CM_PER_REPEAT = suit.SIZE, suit.CM_PER_REPEAT
TRUNK = "front_l", "front_r", "back"
SEWN = "band", "chest_", "skirt_", "strap_", "button_strap", "collar"      # rides on the trunk


def torso_weights(p, common=suit.torso_weights):
    """More of the collarbone beside the neck, as skin and vanilla's coats have it: with less, the skin comes through when an arm
    is raised or the shoulders go forward (as on the narrow suit)."""
    W, (x, y, _) = common(p), np.abs(np.asarray(p, float)).T
    spine, sides = BONES.index("bn_sp_thoracic"), [BONES.index("bn_%s_clavicle" % s) for s in "lr"]
    more = W[:, sides] * (step((y - 138) / 4) * np.interp(x, (5, 13), (0.9, 0.12)))[:, None]
    W[:, sides] += more
    W[:, spine] -= more.sum(1)
    return W


suit.torso_weights = torso_weights                               # weights() of the common file calls it by this name


def starts(names, *k):
    return np.any([np.char.startswith(np.asarray(names).astype(str), x) for x in k], 0)


def carried(names):
    """What rides on what: (mask, names of the pieces under it)."""
    out = [(starts(names, *SEWN), TRUNK)]
    for t in "lr":
        out.append((starts(names, "cuff_") & np.char.endswith(np.asarray(names).astype(str), "_" + t), ("sleeve_" + t,)))
    return out


def ride(at, d):
    return (d[at[0]] * at[1][..., None]).sum(1)


def bones(parts, pieces, G, name):
    W = np.concatenate([suit.weights(d["P"], p) for d, p in zip(parts, pieces)])
    part = lambda *k: G["tri"][np.isin(name[G["tri"][:, 0]], k)]
    with open(WORK + "/jacket.pkl", "rb") as f:
        d = pickle.load(f)
    for i, p in enumerate(pieces):
        if p.name.startswith("sleeve"):
            m, axis = G["piece"] == i, sleeve_axis(d["laid"][d["jacket"].g[p.side]["sleeve"]], p.side)
            a, c, side, front = (at_row(k, G["rc"][m, 0] / p.K) for k in axis)
            q = G["stand"][m] - c
            W[m] = bent(W[m], a, np.degrees(np.arctan2((q * front).sum(1), (q * side).sum(1))), 0 if p.side > 0 else 1)
    m = np.isin(name, TRUNK)
    W[m] = skirt(W[m], G["stand"][m])
    own = W.copy()
    for m, base in carried(name):
        W[m] = ride(onto(G["stand"][m], G["stand"], part(*base)), W)
    # the collar lies on the jacket at its edge, at its fold it stands round the neck
    for i, p in enumerate(pieces):
        if p.name == "collar":
            m = G["piece"] == i
            k = step((G["rc"][m, 1] - p.c0) / (0.5 * p.core[1]))[:, None]
            W[m] = own[m] * (1 - k) + W[m] * k
        if p.kind == "button":                                       # stiff: moves as one
            m = G["piece"] == i
            W[m] = W[m].mean(0)
    m = name == "shirt_front"                                        # past the opening the undershirt goes with the jacket over it
    k = tucked(G["stand"][m])
    W[m] = W[m] * (1 - k) + ride(onto(G["stand"][m], G["stand"], part("front_l", "front_r")), W) * k
    return W


HIPS = [BONES.index(b) for b in ("body_root", "bn_l_hip", "bn_r_hip")]
STRIP = 2.6                                                      # half of the front strip's width and a little more


def skirt(W, q):
    """The skirt hangs from the hips and is closed in front: it goes with the thighs the more, the lower it is, and its middle
    with both of them alike, so that the strip there keeps its width when the legs part."""
    x, y, z = q.T
    back = step((z + 7) / 10)
    g = 0.90 * ((1 - back) * step((103 - y) / 28) + back * step((101 - y) / 25))
    f = 0.5 + 0.5 * np.sign(x) * step((np.abs(x) - STRIP) / 11)
    W, all_ = W.copy(), W[:, HIPS].sum(1)
    W[:, HIPS] = all_[:, None] * np.stack([1 - g, g * f, g * (1 - f)], 1)
    return W


CROOK = 2.2, 3.6                                                 # over how many cm each way the sleeve goes over to the forearm: in the crook, on the elbow
ARM_BONES = [[BONES.index("bn_%s_%s" % (t, k)) for k in ("deltoid", "elbow", "forearm")] for t in "lr"]


def at_row(k, r):
    """Values given for every row of the net, at rows r between them."""
    i = np.arange(len(k))
    return np.interp(r, i, k) if k.ndim == 1 else np.stack([np.interp(r, i, k[:, j]) for j in range(k.shape[1])], 1)


def bent(W, a, turn, t):
    """The sleeve's weights at the elbow by the cloth's own rows (a: cm past the elbow, turn: degrees round the arm, 90 in the
    crook). They change as quickly as vanilla's do, most quickly in the crook: with crossed arms the forearm then begins at a
    clear line, and the arm does not bend like a hose."""
    up, el, fo = ARM_BONES[t]
    W, all_ = W.copy(), W[:, ARM_BONES[t]].sum(1)
    k = 0.5 + 0.5 * np.cos(np.radians(turn - 95))
    half = CROOK[1] + (CROOK[0] - CROOK[1]) * k ** 1.5
    e = step((a + half) / (2 * half))
    f = np.where(W[:, el] + W[:, fo] > 1e-6, W[:, fo] / np.maximum(W[:, el] + W[:, fo], 1e-6), 0)
    W[:, up], W[:, el], W[:, fo] = all_ * (1 - e), all_ * e * (1 - f), all_ * e * f
    return W


def tucked(q):
    """How far points of the undershirt are covered: 0 in the opening, 1 from three fingers inside."""
    return step((np.abs(q[:, 0]) - np.interp(q[:, 1], [OPEN_Y, 134.4, 138.0, 141.3], [0, 0.9, 2.0, 3.1]) - 0.5) / 2.5)[:, None]


# What may not be pierced by what it is sewn on, in this order: (names, the cloth under it)
OVER = [("chest_bag", TRUNK), ("skirt_bag", TRUNK), ("strap_", TRUNK), ("band", TRUNK), ("chest_flap", TRUNK + ("chest_bag_l", "chest_bag_r")),
        ("skirt_flap", TRUNK + ("skirt_bag_l", "skirt_bag_r")), ("collar", TRUNK + ("band", "strap_l", "strap_r")), ("cuff_tab", ("sleeve_l", "sleeve_r"))]
SPREAD = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 6) for b in np.linspace(0, 1, 6) if a + b < 1.001])      # places on a triangle


class Layers:
    """Keeps what is sewn on above the cloth under it. Both have points of their own: where a body shape makes the cloth
    bulge between them, it would come through. Every place of the upper piece's outer face knows its place on the outer face
    of the lower one; heights are measured, and pieces lifted, straight away from the trunk or the sleeve below them all."""

    def __init__(self, q, N, tri, name, least=0.10):
        first, face = name[tri[:, 0]], unit(np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]]))
        self.tri, self.jobs, self.most = tri, [], 0
        for top, base in OVER:
            ground = tri[np.isin(first, TRUNK if base[0] in TRUNK else base)]
            looks = lambda t, f: (unit(ride(onto(q[t].mean(1), q, ground), N)) * f).sum(1)      # 1: a face turned outwards
            own, low = starts(first, top), np.isin(first, base)
            out = looks(tri, face) > 0.6
            t, under, m = tri[own & out], tri[low & out], np.unique(tri[own])
            s = np.einsum("kj,tjc->tkc", SPREAD, q[t]).reshape(-1, 3)
            outer = np.unique(t)
            near = outer[np.linalg.norm(q[m][:, None] - q[outer][None], axis=2).argmin(1)]      # rims and inner sides go with the outer face
            job = dict(t=t, at=onto(s, q, under), up=onto(s, q, ground), m=m, near=near, way=onto(q[m], q, ground))
            h = self.height(q, N, job)
            # the game adds shapes up, an old heavy man has two of them: each may use up half of the plain figure's height at most.
            # Where a piece dives into a seam it goes on doing so; what lies beside the cloth and not over it is left alone
            v = s - ride(job["at"], q)
            beside = np.linalg.norm(v - h[:, None] * unit(ride(job["up"], N)), axis=1) > 0.4
            job["want"] = np.where((np.abs(h) < 2.5) & ~beside, np.where(h > least, least + 0.5 * (h - least), h - 0.01), -9)
            self.jobs.append(job)

    def height(self, P, N, job):
        s = np.einsum("kj,tjc->tkc", SPREAD, P[job["t"]]).reshape(-1, 3)
        return ((s - ride(job["at"], P)) * unit(ride(job["up"], N))).sum(1)

    def lift(self, P, normals, seam):
        """P with the pierced places lifted off the cloth under them. normals: gives the normals of points P."""
        P = P.copy()
        for job in self.jobs:
            t, m, N = job["t"], job["m"], normals(P)
            way, gone = unit(ride(job["way"], N)), np.zeros(len(m))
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


def build(pieces, J, X):
    armhole(J, X)
    parts = suit.join([suit.points(p) for p in pieces], pieces)
    whole = [i for i, p in enumerate(pieces) if p.kind != "button"]
    suit.settle([parts[i] for i in whole], [pieces[i] for i in whole])
    suit.charts(parts, pieces)
    show = [p.show if hasattr(p, "show") else np.ones(len(d["tri"]), bool) for d, p in zip(parts, pieces)]
    dens = [p.dense for p in pieces]
    scale, place = pack([d["flat"] * k for d, k in zip(parts, dens)], [d["tri"][s] for d, s in zip(parts, show)])
    uv, uv1 = [], []
    names = [p.name for p in pieces]
    grain = suit.grain(parts, pieces)
    for i, (d, p, k, (q, o)) in enumerate(zip(parts, pieces, dens, place)):
        uv.append(turned(d["flat"] * k, q) * scale + o)
        # each piece is cut from another place of the cloth: a printed pattern must not repeat on both fronts
        j = names.index("trousers_front_" + p.name[-1]) if p.name.startswith("trousers") else i
        uv1.append(grain[p.name] / CM_PER_REPEAT + np.array([0.618, 0.382]) * j % 1)
        d["turns"], d["px"] = q, scale * k * SIZE
    n0 = np.cumsum([0] + [len(d["P"]) for d in parts])
    G = dict(stand=np.concatenate([d["P"] for d in parts]), stand_n=np.concatenate([d["N"] for d in parts]), uv=np.concatenate(uv), uv1=np.concatenate(uv1),
             tri=np.concatenate([d["tri"] + o for d, o in zip(parts, n0)]), piece=np.repeat(np.arange(len(parts)), np.diff(n0)), rc=np.concatenate([d["rc"] for d in parts]),
             px=[d["px"] for d in parts], names=names, flat=np.concatenate([d["flat"] for d in parts]), turns=[d["turns"] for d in parts])
    name = np.array(names)[G["piece"]]
    W = bones(parts, pieces, G, name)
    seam = np.unique(np.round(G["stand"] / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    n = np.bincount(seam)
    W = np.stack([np.bincount(seam, W[:, b]) / n for b in range(W.shape[1])], 1)[seam]      # points of a seam move as one
    G["seam"] = seam
    G["ix"], G["w"], W = suit.four(W)
    M = matrices(**FLEX)
    B = np.linalg.inv(blend(W, M))
    G["p"] = np.einsum("vij,vj->vi", B[:, :3, :3], G["stand"]) + B[:, :3, 3]
    G["W"] = W
    G["n"] = suit.back(G["stand_n"], W, M)
    shapes(G, pieces, name)
    return seen(sunk(G, pieces, np.concatenate(show)), np.concatenate(show))


SINK, DEEP, LIP, SHIRT = 0.5, 1.2, 0.3, 0.45                      # cm; DEEP under the front strip, which bridges the bend of a stooping man; LIP under the strap's outer end


def level(G, pieces, k, show, much=0.06, n=7):
    """Sinks k, less where a triangle reaches from under the cover out into the open: there it may dip by no more than `much` cm."""
    w = np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]) / n
    T = G["tri"][show & (k[G["tri"]].max(1) > much)]
    bare = np.zeros((len(T), len(w)), bool)
    for i in np.unique(G["piece"][T[:, 0]]):
        p, m = pieces[i], G["piece"][T[:, 0]] == i
        size = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
        far = np.min([distance_transform_edt(~getattr(p, k, np.zeros_like(p.hide)), sampling=size) / cm for k, cm in (("hide", 0.7), ("deep", 1.0), ("lip", 0.4))], 0)
        bare[m] = p.at(far[..., None], *np.einsum("sj,tjk->tsk", w, G["rc"][T[m]]).reshape(-1, 2).T)[:, 0].reshape(m.sum(), -1) > 1
    for _ in range(12):
        dip = np.where(bare, k[T] @ w.T, 0)
        less = np.where(w[None] > 0, np.minimum(1, much / np.maximum(dip, 1e-9))[..., None], 1).min(1)
        np.minimum.at(k, T.ravel(), (k[T] * less).ravel())
    return k


def sunk(G, pieces, show):
    """Lets the cloth down where something sewn on hides it, so that it does not come up through it in any pose. The normals stay.
    At a seam both sides stay up unless both are hidden, or it would open."""
    k = np.zeros(len(G["p"]))
    for i, p in enumerate(pieces):
        if p.name in TRUNK or p.name.startswith(("sleeve", "chest_bag", "skirt_bag")):
            m = G["piece"] == i
            k[m] = p.at(np.max([SINK * p.hide, *(cm * getattr(p, a, 0 * p.hide) for a, cm in (("deep", DEEP), ("lip", LIP)))], 0)[..., None], *G["rc"][m].T)[:, 0]
        if p.name == "shirt_front":                                  # its outer edge, far inside: an arm that goes up pushes it into the collar
            m = G["piece"] == i
            k[m] = SHIRT * step((np.abs(G["stand"][m, 0]) - 6.4) / 1.0)
    old, k = k, level(G, pieces, k.copy(), show)
    print("hidden cloth let down: %d points, %d of them less because a triangle shows (by %.2f cm at most)" % ((old > 0).sum(), (old - k > 0.01).sum(), (old - k).max()))
    least = np.full(G["seam"].max() + 1, 9.0)
    np.minimum.at(least, G["seam"], k)
    k = least[G["seam"]]
    G["p"] = G["p"] - k[:, None] * G["n"]
    G["shapes"] = {s: (P - k[:, None] * n, n) for s, (P, n) in G["shapes"].items()}
    return G


def seen(G, show):
    """Without the triangles that nobody can see."""
    tri = G["tri"][show]
    keep, inv = np.unique(tri, return_inverse=True)
    for k in ("stand", "stand_n", "uv", "uv1", "piece", "rc", "flat", "seam", "ix", "w", "W", "p", "n"):
        G[k] = G[k][keep]
    G["shapes"] = {s: (p[keep], n[keep]) for s, (p, n) in G["shapes"].items()}
    G["tri"] = inv.reshape(-1, 3)
    return G


def fallen(q, d, on, top=112.0, less=0.12, mid=-1.0):
    """A loose jacket does not tuck in under a belly, it falls from it. Offsets d of points q; `on`: the jacket's trunk. Below the
    widest place the cloth is pushed as far out as there, less a little for every cm further down. And it is neither stretched
    nor pressed together on its way down: where it goes further out, it ends higher up."""
    v = q[:, [0, 2]] - [0, mid]
    u, y = unit(v), q[:, 1]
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
    k = np.where(on & (y < top), step((top - y) / 8), 0)
    more = [map_coordinates(gaussian_filter(m, 1.2, mode=("wrap", "nearest")), [(a + 180) / 6, np.clip(top - y, 0, len(Y) - 1)], order=1, mode="grid-wrap") * k for m in (now - out, low - down)]
    d = d.copy()
    d[:, [0, 2]] += more[0][:, None] * u
    d[:, 1] += more[1]
    return d


def shapes(G, pieces, name):
    """The jacket on every body shape. Its cloth follows the body and keeps clear of it; what is sewn on moves exactly as the
    triangle under it, so that no layer comes through another; pockets keep most of their size."""
    q, tri, key = G["p"], G["tri"], G["seam"]
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist")) for b in BONES])
    share, src = G["W"][:, arm].sum(1), suit.body_moves()
    of = lambda *k: starts(name, *k)
    part = lambda *k: tri[np.isin(name[tri[:, 0]], k)]
    shell, sleeve, legs, shirt, stand = of("front", "back", "sleeve"), of("sleeve"), of("trousers"), of("shirt"), name == "stand"
    A, N0 = suit.smoother(key, tri), suit.vertex_normals(q, tri, key)
    room = above(q, G["n"], skin())
    y = G["stand"][:, 1]
    hips, upper = step((106 - y) / 8) * (shell & ~sleeve), step((y - 112) / 6) * sleeve
    pit = np.exp(-((np.abs(q) - [20.5, 124.5, 3.5]) ** 2 @ [1 / 12, 1 / 30, 1 / 16])) * step((q[:, 2] + 2) / 3) * shell      # behind the armpit, for arms on the back
    least = np.where((shell | legs) & (room > 0), np.minimum(room + 1.4 * pit, 0.60 + 1.5 * hips + 0.5 * upper + 2.0 * pit), -9)
    # the inside of the collar looks at the neck: for it, away from the skin is against its normals
    behind_it = above(q, -G["n"], skin())
    neck_room = np.where(stand & (behind_it > 0), np.minimum(behind_it, 0.35), -9)
    groups = [(m, onto(q[m], q, part(*base))) for m, base in carried(name)]
    neckline = onto(q[stand], q, part(*TRUNK))
    collar = name == "collar"
    neck = onto(q[collar], q, part("stand"))
    near_neck = (1 - step((neck[2] - 0.9) / 3.5))[:, None]
    behind = onto(q[shirt], q, part("front_l", "front_r"))
    under_it = tucked(G["stand"][shirt]) * (name[shirt] == "shirt_front")[:, None]
    wrists = []
    for s in (1, -1):
        E, H = (JOINT[j] * [s, 1, 1] for j in ("elbow", "wrist"))
        past = (q - H) @ (H - E) / np.linalg.norm(H - E)             # cm past the wrist
        m = sleeve & (q[:, 0] * s > 0)
        way = unit(q - H - past[:, None] * (H - E) / np.linalg.norm(H - E))
        outside = (G["n"] * way).sum(1) > 0.5
        wrists.append((m, m & (past > -7) & outside, step((past + 8) / 5), way))
    F, U = suit.follow(q, share, src), suit.follow(q, share, src, 3.2, 0.2)
    layers, on = Layers(q, G["n"], tri, name), of("button_strap", "cuff_button")
    at_button = onto(q[on], q, part("strap_l", "strap_r", "cuff_tab_l", "cuff_tab_r"))
    G["shapes"] = {}
    for s in F:
        d = np.zeros_like(q)
        d[shell] = suit.smooth(np.where(shell[:, None], F[s], 0), A, key, 6)[shell]
        d = fallen(q, d, shell & ~sleeve)
        for m in (legs, shirt):
            d[m] = U[s][m]
        d = np.where((shell | legs)[:, None], suit.keep_clear(q + d, tri, key, N0, G["n"], A, skin(s), least) - q, d)
        d[stand] = ride(neckline, d)
        d[stand] = (suit.keep_clear(q + d, tri[:, ::-1], key, -N0, -G["n"], A, skin(s), neck_room) - q)[stand]
        for m, near_end, k, way in wrists:                           # a sleeve's end keeps its form: one even stretch
            X = np.c_[q, np.ones(len(q))]
            even = X @ np.linalg.lstsq(X[near_end], d[near_end], rcond=None)[0]
            lack = np.clip(0.45 - above((q + even)[near_end], way[near_end], skin(s)), 0, 2).max()
            d[m] += ((even + way * lack - d) * k[:, None])[m]
        for m, at in groups:
            d[m] = ride(at, d)
        d[collar] += (ride(neck, d) - d[collar]) * near_neck
        d[shirt] += (ride(behind, d) - d[shirt]) * under_it
        P = q + d
        d = layers.lift(P, lambda P: unit(G["n"] + suit.vertex_normals(P, tri, key) - N0), key) - q
        d[on] = ride(at_button, d)
        for k, p in enumerate(pieces):
            if p.kind == "button":
                m = G["piece"] == k
                d[m] = d[m].mean(0)
        P = q + d
        G["shapes"][s] = (P, unit(G["n"] + suit.vertex_normals(P, tri, key) - N0))
    print("  sewn-on parts lifted off the cloth by at most %.2f cm" % layers.most)


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    suit.report(G, pieces)
