"""The mesh the game loads: points and triangles from the pieces' grids, texture layout, bone weights, body shapes.
Step 4: writes game.pkl.

    p, n        points and normals in the bind pose          stand, stand_n   the same on the standing figure
    uv, uv1     texture layout, layout of the cloth pattern   tri              triangles
    piece       which piece a point belongs to                rc               its place on that piece's fine grid
    ix, w       four bones and weights                        shapes           {name: (points, normals)} in the bind pose
    made        p, n, ix, w before the elbows: the sleeves as they were made
"""
import threads  # before numpy
import pickle

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg                                          # noqa: F401
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

import trousers
from body import ROOT, WORK
from form import ARMHOLE_BACK, BREAK_Y, edge_x, roll_x
from gamefiles import read_mesh
from gameview import BODY, HEAD, SHAPES
from layout import cross2, flatten, pack, stretch, turned
from occlusion import cast
from surface import unit
from stand import BODY_W, BONES, HEAD_AT, JOINT, REST, about, arm_share, arm_weights, arms, blend, matrices, posed, step, torso_weights
from suit_drape import FLEX

SIZE = 2048
CM_PER_REPEAT = 54.0                     # one repeat of the cloth pattern, as on vanilla's clothes
# the elbow, in the crook and on its point: over how many cm each way the arm's bones change over, and how far past the joint
CROOK = 3.0, 1.0
POINT = 2.6, -2.6
SIDES = 5.0                              # and at the sides, between the two, over so much more: with a hand at the ear single points stood out there like teeth
HELD = 0.4                               # the sleeve keeps its form in this share of the bend that it was made in
# The cloth's pattern lies on the sleeves as they are worn: in the crook on an arm with the first share of that bend (0 hangs), on the elbow's
# point on one with the second (crossed arms), and there only by the third number; for the rest as the sleeve was made. None: all of it as made.
PATTERN = 0.0, 1.94, 0.5
# behind the armpit: the middle of the place where the cloth goes wholly with the arm, from the lower end of the back's armhole, and its reach
PIT = (0, -0.6, 0), (3.0, 4.0, 3.0)
COLLARBONE = (138, 142), (5, 13), (0.9, 0.12)      # beside the neck: from which height on, how far out, how much more of it there
# On this build the shirt collar's fold stands further off the neck again, by this share of OFF_NECK (suit_parts.py).
LOOSER = dict(infant=0.6)
# On these builds all cloth beside the neck stands so many cm further off it, or a raised arm lets the shoulder out between the two collars.
BESIDE = dict(fat=0.9, infant=0.5)
WHERE = [(50, 0), (72, 1), (100, 1), (130, 0)]      # at which angle round the neck (0 in front) how much of that
SUNK = 0.15, 0.40, 0.50                  # and how much deeper there lies what a collar hides: the jacket on the shoulder, its fronts beside the throat, the shirt's upper corner
# How the game's poses lift a thigh, in degrees: raised, turned outward, spread. On every build the pocket flaps are lifted until they lie CLEAR cm
# above the jacket then, but LIFT cm at most: in a deep fold under a belly they go in with the cloth, as real ones do.
LEG = (17, 15, 8), (25, 5, 5)
CLEAR, LIFT = 0.25, 0.5
CUFF_ROOM = 0.9                          # inside the sleeve the shirt's cuff keeps on every build the room to the wrist that it has on the plain one, up to so many cm
TIE_ROOM = 0.35                          # where the fronts are closed over the tie it stays as far behind them on every build as on the plain one, or so far


# ---------------------------------------------------------------- points and triangles
def cloth(p):
    """Points and normals of the fine surface that the game mesh is laid on."""
    P, n = getattr(p, "mesh", (p.P, p.n))
    return np.where(p.use[..., None], P, 0), np.where(np.isfinite(n), n, 0)


def points(p):
    """A piece's part of the game mesh, its doubled points welded."""
    P, N = cloth(p)
    if hasattr(p, "free"):                                           # thinned out: no grid any more
        rc, tri = p.free
        V, M = p.at(P, *rc.T), unit(p.at(N, *rc.T))
        return dict(P=V, N=M, tri=tri if p.flip > 0 else tri[:, ::-1], rc=rc.astype(float), start=unrolled(p, rc))
    R, C, q = p.game()
    V, M = p.at(P, R, C).reshape(-1, 3), unit(p.at(N, R, C)).reshape(-1, 3)
    # cut each quad along the diagonal that lies closer to the cloth
    r, c = R.ravel(), C.ravel()
    mid = p.at(P, r[q].mean(1), c[q].mean(1))
    d = [np.linalg.norm((V[q[:, i]] + V[q[:, i + 2]]) / 2 - mid, axis=1) + 0.02 * np.linalg.norm(V[q[:, i]] - V[q[:, i + 2]], axis=1) for i in (0, 1)]
    a = d[0] <= d[1]
    tri = np.concatenate([q[a][:, [0, 1, 2]], q[a][:, [0, 2, 3]], q[~a][:, [0, 1, 3]], q[~a][:, [1, 2, 3]]])
    # weld neighbours that lie on the same spot (closed ends, the middle of a button)
    same = np.arange(len(V)).reshape(R.shape)
    for axis in (0, 1):
        for i in range(1, R.shape[axis]):
            x, y = np.take(same, i, axis), np.take(same, i - 1, axis)
            m = np.linalg.norm(V[x] - V[y], axis=1) < 1e-4
            x[m] = y[m]
            if axis == 0:
                same[i] = x
            else:
                same[:, i] = x
    tri = same.ravel()[tri]
    e = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
    tri = tri[(np.linalg.norm(e, axis=1) > 1e-4)]
    keep, inv = np.unique(tri, return_inverse=True)
    return dict(P=V[keep], N=M[keep], tri=inv.reshape(-1, 3), rc=np.c_[r, c][keep], start=start(p, V.reshape(*R.shape, 3), R, C)[keep])


def lengths(V):
    """Mean way along the columns and down the rows of a grid; points at the origin do not count."""
    import warnings
    ok = np.linalg.norm(V, axis=-1) > 0
    du = np.where(ok[:, 1:] & ok[:, :-1], np.linalg.norm(np.diff(V, axis=1), axis=-1), np.nan)
    dv = np.where(ok[1:] & ok[:-1], np.linalg.norm(np.diff(V, axis=0), axis=-1), np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return (np.r_[0, np.cumsum(np.nan_to_num(np.nanmean(d, i), nan=0.5))] for i, d in ((0, du), (1, dv)))


def start(p, V, R, C):
    """First guess of the flat layout: lengths along the grid lines (or a disc)."""
    if hasattr(p, "disc"):
        rad = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, 0], axis=0), axis=1))]
        a = np.linspace(0, 2 * np.pi, V.shape[1])
        return np.stack([rad[:, None] * np.cos(a), rad[:, None] * np.sin(a)], -1).reshape(-1, 2)
    u, v = lengths(V)
    return np.stack(np.broadcast_arrays(u[None, :], v[:, None]), -1).reshape(-1, 2).astype(float)


def unrolled(p, rc):
    """The same for a thinned piece, from its fine grid."""
    u, v = lengths(cloth(p)[0])
    return np.stack([np.interp(rc[:, 1], np.arange(len(u)), u), np.interp(rc[:, 0], np.arange(len(v)), v)], 1)


def join(parts, pieces, reach=0.30):
    """Border points of front, back and sleeves that face each other across a seam get one place."""
    shell = [(d, p) for d, p in zip(parts, pieces) if p.name.startswith(("front", "back", "sleeve"))]
    for i, (d, p) in enumerate(shell):
        for e, q in shell[:i]:
            dist, near = cKDTree(e["P"]).query(d["P"])
            m = dist < reach
            d["P"][m] = e["P"][near[m]]
    return parts


def settle(parts, pieces, hold=0.04, k=7):
    """Move the points of the game mesh so that its flat triangles lie as close to the fine cloth as they can,
    half above and half below it. Points shared by two pieces stay together."""
    P = np.concatenate([d["P"] for d in parts])
    n0 = np.cumsum([0] + [len(d["P"]) for d in parts])
    key = np.unique(np.round(P / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    m = key.max() + 1
    W = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, k) for b in np.linspace(0, 1, k) if a + b <= 1 + 1e-9])
    A, B = sp.csr_matrix((m, m)), np.zeros((m, 3))
    for d, p, o in zip(parts, pieces, n0):
        t = d["tri"]
        rc = np.einsum("kj,tjc->tkc", W, d["rc"][t])
        fine, sure = cloth(p)[0], p.at(p.use[..., None].astype(float), rc[..., 0], rc[..., 1])[..., 0] > 0.999
        S = p.at(fine, rc[..., 0], rc[..., 1])
        a = np.linalg.norm(np.cross(d["P"][t[:, 1]] - d["P"][t[:, 0]], d["P"][t[:, 2]] - d["P"][t[:, 0]]), axis=1) / 2
        w = (a[:, None] / len(W) * sure).ravel()
        i = np.repeat(np.arange(w.size), 3)
        M = sp.csr_matrix((np.tile(W, (len(t), 1)).ravel(), (i, key[t + o][:, None].repeat(len(W), 1).ravel())), (w.size, m))
        A = A + M.T @ sp.diags(w) @ M
        B += M.T @ (w[:, None] * S.reshape(-1, 3))
    V0 = np.zeros((m, 3))
    V0[key] = P
    h = hold * A.diagonal() + 1e-6
    V = np.stack([sp.linalg.spsolve((A + sp.diags(h)).tocsc(), B[:, i] + h * V0[:, i]) for i in range(3)], 1)
    move = V - V0
    size = np.linalg.norm(move, axis=1, keepdims=True)
    V = V0 + move * np.minimum(1, 0.5 / np.maximum(size, 1e-9))
    for d, a, b in zip(parts, n0, n0[1:]):
        d["P"] = V[key[a:b]]
    return parts


def charts(parts, pieces):
    """Flat layout of every piece in cm, its cloth's grain running down the texture."""
    for d, p in zip(parts, pieces):
        uv = d["start"] if p.kind == "button" else flatten(d["P"], d["tri"], d["start"])
        s = uv[d["tri"]]
        if cross2(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]).sum() < 0:  # texture coordinates run right and down: not mirrored
            uv = uv * [-1, 1]
        # turn it so that the rows (the grain) run down
        t = d["tri"]
        J = np.stack([uv[t[:, 1]] - uv[t[:, 0]], uv[t[:, 2]] - uv[t[:, 0]]], 1)
        dr = np.stack([d["rc"][t[:, 1], 0] - d["rc"][t[:, 0], 0], d["rc"][t[:, 2], 0] - d["rc"][t[:, 0], 0]], 1)
        area = np.abs(np.linalg.det(J))
        ok = area > 1e-6
        g = np.linalg.solve(J[ok], dr[ok][..., None])[..., 0]
        g = (unit(g) * area[ok][:, None]).sum(0)
        a = np.arctan2(g[1], g[0]) - np.pi / 2 if p.kind != "button" else 0.0
        c, s_ = np.cos(-a), np.sin(-a)
        uv = uv @ np.array([[c, -s_], [s_, c]]).T
        d["flat"] = uv - uv.min(0)
    return parts


# ---------------------------------------------------------------- bones
LOOP = {}


def armhole(J, X):
    """The seam between sleeve and body on both sides: from it the arm's pull is measured."""
    for s in (1, -1):
        LOOP[s] = X[np.asarray(J.hole[s])]


def pull(q, s, on_arm):
    """Share of the arm in the weights: 0 on the trunk, 1 on the sleeve. Behind the armpit the skin belongs to the arm alone, the cloth at
    the seam did so by three fifths only: with an arm on the back it stayed behind, and a patch of skin came out on fat bodies."""
    a = arm_share(q, LOOP[s], on_arm)
    return a + (1 - a) * np.exp(-(((q * [s, 1, 1] - np.round(ARMHOLE_BACK[0] + PIT[0], 3)) / PIT[1]) ** 2).sum(1))


def with_hand(A, q, s):
    """The end of the sleeve and the shirt cuff turn with the hand as far as the wrist inside them does, or it comes through."""
    _, (S, E, H) = arms(**FLEX)
    u = (H - E) / np.linalg.norm(H - E)
    k = step(((q * [s, 1, 1] - H) @ u + 3.2) / 5.4)
    A = A * (1 - k[:, None])
    A[:, BONES.index("bn_%s_wrist" % ("l" if s > 0 else "r"))] += k
    return A


def weights(q, p):
    """Bone weights of points of piece p on the standing figure. Beside the neck the cloth has more of the collarbone, as skin and vanilla's
    coats have it: with less, the shoulder came out beside the shirt's collar when an arm was raised or the shoulders went forward."""
    if p.name.startswith("trousers"):
        return trousers.weights(q, p.side)
    W = torso_weights(q, neck=COLLARBONE)
    for s in (1, -1):
        if p.side == -s and (p.name.startswith("sleeve") or p.name.startswith("cuff")):
            continue
        A = arm_weights(q, s, FLEX)
        if p.name.startswith(("cuff", "sleeve")):
            A = with_hand(A, q, s)
        if p.name.startswith("cuff"):
            a = np.ones(len(q))
        elif p.name.startswith("sleeve"):
            a = pull(q, s, np.ones(len(q), bool))
        else:
            a = np.where(q[:, 0] * s > 4, pull(q, s, np.zeros(len(q), bool)), 0)
        W = W * (1 - a[:, None]) + A * a[:, None]
    return W


def tucked(p):
    """How far points of the shirt front are covered by the jacket: 0 in the opening, 1 from a hand's breadth inside."""
    return step((np.abs(p[:, 0]) - np.where(p[:, 1] > BREAK_Y, roll_x(p[:, 1]), 0) - 0.8) / 3.0)[:, None]


def four(W):
    ix = np.argsort(-W, 1, kind="stable")[:, :4]
    w = np.take_along_axis(W, ix, 1)
    w = np.where(w < 0.004, 0, w)
    w /= w.sum(1, keepdims=True)
    D = np.zeros_like(W)
    np.put_along_axis(D, ix, w, 1)
    return np.where(w > 0, ix, -1), w, D


def round_arm(G, i, p):
    """Of a sleeve's points: their numbers, how far past the elbow they lie (cm along the sleeve, by the cloth's own rows), and their place
    round the arm, 1 in the crook, 0 on the elbow's point."""
    _, (S, E, H) = arms(**FLEX)
    m, side, mid = np.where(G["piece"] == i)[0], [p.side, 1, 1], cloth(p)[0].mean(1)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]
    far -= far[np.linalg.norm(mid - E * side, axis=1).argmin()]
    row = np.clip(np.round(G["rc"][m, 0]).astype(int), 0, len(mid) - 1)
    down, out = unit(np.gradient(mid, axis=0))[row], G["stand"][m] - mid[row]
    out = unit(out - (out * down).sum(1, keepdims=True) * down)
    return m, far[row], 0.5 + 0.5 * out @ (unit(unit(H - E) - unit(E - S)) * side)


def elbows(G, pieces):
    """Sleeves that break at the elbow. arm_weights() changes over from upper arm to forearm within 11 cm in the crook and 5 on the
    elbow's point, vanilla's coats do so within 2 and 6: ours bent like a hose when the arms were crossed. On the point the change
    lies further up the arm: so the forearm's cloth makes the corner, which was cut off there. The sleeve was made on half bent arms;
    it keeps its form close to hanging, so that a hanging one gets no new crease, and all further bending goes by the new weights.
    The bake needs it as it was made: that stays in G["made"]."""
    G["made"] = {k: G[k] for k in ("p", "n", "ix", "w")}
    W = G["W"].copy()
    for i, p in enumerate(pieces):
        if p.name.startswith("sleeve"):
            m, far, k = round_arm(G, i, p)
            k = np.clip(k, 0, 1)
            sides, k = 4 * k * (1 - k), k ** 1.5
            half, past = (k * a + (1 - k) * b for a, b in zip(CROOK, POINT))
            half = half + SIDES * sides
            e = step((far - past + half) / (2 * half))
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


def pattern(G, pieces):
    """The cloth's pattern on the sleeves once more. grain() has it from the half bent arm that a sleeve is made on: since the sleeve breaks
    within a hand's breadth, a check in the crook of a hanging arm came out two thirds taller than its neighbours, and one on the point of a
    crossed one by three quarters. Every triangle gets the size that it is mostly seen with. Shape and paint stay as they are."""
    hangs, crossed, much = PATTERN

    def worn(share):
        B = blend(G["W"], matrices(**{a: b * share for a, b in FLEX.items()}))
        return np.einsum("vij,vj->vi", B[:, :3, :3], G["p"]) + B[:, :3, 3]

    def sizes(V, t):                                                 # the squares of two sides of every triangle, and between them their product
        u, v = V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]
        return np.stack([(u * u).sum(1), (u * v).sum(1), (v * v).sum(1)], 1)

    A, B = worn(hangs), worn(crossed)
    for i, p in enumerate(pieces):
        if p.name.startswith("sleeve"):
            m, _, k = round_arm(G, i, p)
            t = G["tri"][G["piece"][G["tri"][:, 0]] == i]
            k = step(2 * k[t - m[0]].mean(1) - 0.5)[:, None]
            g = k * sizes(A, t) + (1 - k) * (much * sizes(B, t) + (1 - much) * sizes(G["stand"], t))
            C, x = np.zeros((len(t), 3, 3)), np.sqrt(np.maximum(g[:, 0], 1e-10))
            C[:, 1, 0], C[:, 2, 0], C[:, 2, 1] = x, g[:, 1] / x, np.sqrt(np.maximum(g[:, 2] - (g[:, 1] / x) ** 2, 1e-9))
            old = G["uv1"][m] * CM_PER_REPEAT
            new = flatten(C, t - m[0], old, 200)
            a, b = new - new.mean(0), old - old.mean(0)
            U, _, V = np.linalg.svd(a.T @ b)                         # turned and shifted back to where it lay
            G["uv1"][m] = (a @ U @ np.diag([1, np.sign(np.linalg.det(U @ V))]) @ V + old.mean(0)) / CM_PER_REPEAT


# ---------------------------------------------------------------- body shapes
def body_moves():
    """Points of body and neck in the bind pose, their arm share and their offsets for every body shape."""
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist", "_fi_")) for b in BONES])
    share = BODY_W[:, arm].sum(1)
    hand = BODY_W[:, np.array(["_fi_" in b or "wrist" in b for b in BONES])].sum(1) > 0.6
    neck = np.where(HEAD.p[:, 1] + HEAD_AT[1] < 157)[0]
    p = np.r_[BODY.p[~hand], HEAD.p[neck] + HEAD_AT]
    a = np.r_[share[~hand], np.zeros(len(neck))]
    D = {}
    for s in SHAPES:
        d = read_mesh(ROOT + "male_body/blendshapes/male_body_bs_%s.mesh" % s)[0].p - BODY.p
        e = np.zeros((len(neck), 3))
        if s in ("fat", "gaunt", "infant"):
            e = (read_mesh(ROOT + "male_head/blendshapes/male_head_bs_%s_body.mesh" % s)[0].p - HEAD.p)[neck]
        D[s] = np.r_[d[~hand], e]
    return p, a, D


def follow(q, share, src, near=1.6, far=0.35):
    """Offsets for points q from the body near them: {shape: (n, 3)}. near, far: reach, and its growth with distance."""
    p, a, D = src
    d, i = cKDTree(p).query(q, 80)
    s = near + far * d[:, :1]
    w = np.exp(-(d ** 2 - d[:, :1] ** 2) / (2 * s ** 2)) * (np.clip(1 - np.abs(share[:, None] - a[i]), 0, 1) ** 2 + 0.01)
    w /= w.sum(1, keepdims=True)
    return {k: (v[i] * w[..., None]).sum(1) for k, v in D.items()}


def onto(q, V, T, k=24):
    """The nearest point of a surface: its triangle's corners, their shares, the distance."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    k = min(k, len(T))
    _, near = cKDTree((a + b + c) / 3).query(q, k)
    best, out, tri = np.full(len(q), 1e9), np.zeros((len(q), 3)), np.zeros(len(q), int)
    for j in range(k):
        t = near[:, j]
        A, e, f, p = a[t], b[t] - a[t], c[t] - a[t], q - a[t]
        ee, ef, ff, pe, pf = (e * e).sum(1), (e * f).sum(1), (f * f).sum(1), (p * e).sum(1), (p * f).sum(1)
        det = np.maximum(ee * ff - ef * ef, 1e-12)
        u, v = (pe * ff - pf * ef) / det, (pf * ee - pe * ef) / det
        s1, s2 = np.clip(pe / np.maximum(ee, 1e-12), 0, 1), np.clip(pf / np.maximum(ff, 1e-12), 0, 1)
        g = f - e
        s3 = np.clip(((p - e) * g).sum(1) / np.maximum((g * g).sum(1), 1e-12), 0, 1)
        inside = (u >= 0) & (v >= 0) & (u + v <= 1)
        for U, W, ok in ((u, v, inside), (s1, 0 * s1, ~inside), (0 * s2, s2, ~inside), (1 - s3, s3, ~inside)):
            dist = np.linalg.norm(p - U[:, None] * e - W[:, None] * f, axis=1)
            m = ok & (dist < best)
            best[m], tri[m] = dist[m], t[m]
            out[m] = np.stack([1 - U - W, U, W], 1)[m]
    return T[tri], out, best


def smoother(key, tri):
    """One smoothing pass over the mesh with its seams closed, as a matrix on the seam points."""
    m = key.max() + 1
    T = key[tri]
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
    e = np.r_[e, e[:, ::-1]]
    A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m))
    A.data[:] = 1
    return sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def smooth(X, A, key, times):
    m = A.shape[0]
    n = np.bincount(key, minlength=m)[:, None]
    Y = np.zeros((m, X.shape[1]))
    np.add.at(Y, key, X)
    Y /= n
    for _ in range(times):
        Y = 0.5 * Y + 0.5 * (A @ Y)
    return Y[key]


def turned_edges(G, pieces):
    """Points of the turned edges and hems of fronts and back, and for each the point of the edge that it belongs to."""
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
    return np.array(points, int), np.array(edge, int)


def seams(G):
    """The number of its place for each point, the same for all that share one. The facing only lies on the front: welded to it, it would hold
    the front's edge back, so it has numbers of its own."""
    facing = np.array([k.startswith("facing") for k in G["names"]])[G["piece"]]
    return np.unique(G["seam"] + facing * (G["seam"].max() + 1), return_inverse=True)[1].ravel()


def vertex_normals(P, tri, key):
    """Smooth normals over welded points."""
    f = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    N = np.zeros((key.max() + 1, 3))
    for i in range(3):
        np.add.at(N, key[tri[:, i]], f)
    return unit(N)[key]


def grain(parts, pieces):
    """Where each point lies on the cloth, in cm. The parts of a trouser leg are one piece of cloth: their stripes go on. The stripes of
    a shirt run down its collar points, as they do on the jacket's collar."""
    out = {p.name: d["flat"][:, ::-1] * [1, -1] if p.name.startswith(("collar", "shirt_collar")) else d["flat"] * [-1, 1] if p.name == "tie_knot" else d["flat"]      # the stripes of a knot lean the other way
           for d, p in zip(parts, pieces)}
    rc = {p.name: [tuple(a) for a in d["rc"]] for d, p in zip(parts, pieces) if p.name.startswith("trousers")}
    for t in "lr":
        for a, b in (("front", "low"), ("back", "low"), ("top", "front")):
            a, b = "trousers_%s_%s" % (a, t), "trousers_%s_%s" % (b, t)
            at = {k: i for i, k in enumerate(rc[b])}
            both = np.array([(i, at[k]) for i, k in enumerate(rc[a]) if k in at])
            A, B = out[a][both[:, 0]], out[b][both[:, 1]]
            U, _, V = np.linalg.svd((A - A.mean(0)).T @ (B - B.mean(0)))
            R = U @ np.diag([1, np.sign(np.linalg.det(U @ V))]) @ V      # turned and shifted, never stretched
            out[a] = (out[a] - A.mean(0)) @ R + B.mean(0)
            print("  %s follows %s to %.2f cm" % (a, b, np.linalg.norm(out[a][both[:, 0]] - B, axis=1).mean()))
    return out


# ---------------------------------------------------------------- everything together
def build(pieces, J, X):
    armhole(J, X)
    parts = join([points(p) for p in pieces], pieces)
    whole = [i for i, p in enumerate(pieces) if p.kind != "button"]
    settle([parts[i] for i in whole], [pieces[i] for i in whole])
    charts(parts, pieces)
    # texture: more room where the camera looks
    dens = [p.dense for p in pieces]
    scale, place = pack([d["flat"] * k for d, k in zip(parts, dens)], [d["tri"] for d in parts])
    uv, uv1, cloth_cm = [], [], grain(parts, pieces)
    for d, p, k, (q, o) in zip(parts, pieces, dens, place):
        uv.append(turned(d["flat"] * k, q) * scale + o)
        uv1.append(cloth_cm[p.name] / CM_PER_REPEAT)
        d["turns"], d["px"] = q, scale * k * SIZE
    n0 = np.cumsum([0] + [len(d["P"]) for d in parts])
    G = dict(stand=np.concatenate([d["P"] for d in parts]), stand_n=np.concatenate([d["N"] for d in parts]), uv=np.concatenate(uv), uv1=np.concatenate(uv1),
             tri=np.concatenate([d["tri"] + o for d, o in zip(parts, n0)]), piece=np.repeat(np.arange(len(parts)), np.diff(n0)), rc=np.concatenate([d["rc"] for d in parts]),
             px=[d["px"] for d in parts], names=[p.name for p in pieces], flat=np.concatenate([d["flat"] for d in parts]), turns=[d["turns"] for d in parts])
    # weights, then back to the pose the file holds
    W = np.concatenate([weights(d["P"], p) for d, p in zip(parts, pieces)])
    where = lambda *n: np.isin(G["piece"], [G["names"].index(k) for k in n])
    for n, base in (("welt", "front_l"), ("square", "front_l"), ("flap_l", "front_l"), ("flap_r", "front_r"), ("facing_l", "front_l"), ("facing_r", "front_r")):      # they move with the front
        if n not in G["names"]:
            continue
        m = where(n)
        t, b, _ = onto(G["stand"][m], G["stand"], G["tri"][where(base)[G["tri"][:, 0]]])
        W[m] = (W[t] * b[..., None]).sum(1)
    m = where("lining")
    t, b, _ = onto(G["stand"][m], G["stand"], G["tri"][where("front_l", "front_r", "back")[G["tri"][:, 0]]])
    W[m] = (W[t] * b[..., None]).sum(1)
    m = where("shirt_front")                                         # and the shirt with the jacket over it, past the opening
    t, b, _ = onto(G["stand"][m], G["stand"], G["tri"][where("front_l", "front_r")[G["tri"][:, 0]]])
    k = tucked(G["stand"][m])
    W[m] = W[m] * (1 - k) + (W[t] * b[..., None]).sum(1) * k
    for i, p in enumerate(pieces):
        if p.kind == "button":                                       # stiff: moves as one
            m = G["piece"] == i
            W[m] = W[m].mean(0)
    seam = np.unique(np.round(G["stand"] / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    n = np.bincount(seam)
    W = np.stack([np.bincount(seam, W[:, b]) / n for b in range(W.shape[1])], 1)[seam]      # points of a seam move as one
    G["seam"] = seam
    G["ix"], G["w"], W = four(W)
    M = matrices(**FLEX)
    B = np.linalg.inv(blend(W, M))
    G["p"] = np.einsum("vij,vj->vi", B[:, :3, :3], G["stand"]) + B[:, :3, 3]
    G["W"] = W
    G["n"] = back(G["stand_n"], W, M)
    elbows(G, pieces)
    if PATTERN:
        pattern(G, pieces)
    shapes(G, pieces)
    return G


def back(n, W, M):
    """Normals for the bind pose: the ones that the game's skinning turns into n on the standing figure."""
    inv = np.array([np.linalg.inv(m[:3, :3]) for m in M])
    fwd = np.array([m[:3, :3] for m in M])
    out = unit(np.einsum("vb,bij,vj->vi", W, inv, n))
    for _ in range(12):                                              # skinning turns, weighs and adds unit vectors
        got = unit(np.einsum("vb,bij,vj->vi", W, fwd, out))
        out = unit(out + np.einsum("vb,bij,vj->vi", W, inv, n - got))
    return out


def skin(shape=None):
    """Body and neck in the bind pose as they are under the suit, with one body shape."""
    move = lambda k: read_mesh(ROOT + "male_body/blendshapes/male_body_bs_%s.mesh" % k)[0].p - BODY.p
    p = BODY.p + sum(move(k) for k in ("shrink_arms", "shrink_chest", "shrink_belly", "shrink_legs") + ((shape,) if shape else ()))
    h = HEAD.p
    if shape in ("fat", "gaunt", "infant"):
        h = read_mesh(ROOT + "male_head/blendshapes/male_head_bs_%s_body.mesh" % shape)[0].p
    low = (HEAD.p[HEAD.tri][:, :, 1] + HEAD_AT[1] < 152).all(1)
    return np.r_[p, h + HEAD_AT], np.r_[BODY.tri, HEAD.tri[low] + len(p)]


def above(P, N, S, far=2.5):
    """Height of cloth points above the skin S = (points, triangles); negative where the skin has come through."""
    over, under = cast(P - N * 0.02, N, *S, far), cast(P + N * 0.02, -N, *S, far)
    return np.where(over < np.minimum(under, 1.8), -over, np.minimum(under, far))


def keep_clear(P, tri, key, N0, n, A, S, least):
    """Lift points that a body shape has brought closer to the skin than `least`."""
    P = P.copy()
    for _ in range(4):
        N = unit(n + vertex_normals(P, tri, key) - N0)
        need = np.clip(least - above(P, N, S), 0, 3.0)
        m = np.bincount(key, minlength=A.shape[0])
        w = np.zeros(A.shape[0])
        np.maximum.at(w, key, need)
        top = w.copy()
        for _ in range(3):
            w = np.maximum(A @ w, top)
        M = np.stack([np.bincount(key, N[:, i]) / m for i in range(3)], 1)
        P += (unit(M) * w[:, None])[key]
    return P


def lean(a, n, m):
    """Vectors a, turned the way that takes the directions n to the directions m."""
    v, c = np.cross(n, m), (n * m).sum(1, keepdims=True)
    return a * c + np.cross(v, a) + v * (v * a).sum(1, keepdims=True) / (1 + c)


def high(P, N, m, near, base):
    return cast(P[m] + N[near] * 2, -N[near], P, base, 6.0) - 2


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


def over_leg(G, P, pieces):
    """The body shape P with its pocket flaps lifted where a raised thigh would push the jacket through them: under a heavy belly the cloth
    folds in there, and the flap kept its place in front of the fold, which lies below the fold's lower side as soon as this turns up."""
    names, tri, start = np.array(G["names"])[G["piece"]], G["tri"], P
    P = P.copy()
    for i, p in enumerate(pieces):
        if not p.name.startswith("flap") or not LEG:
            continue
        m, rc = np.where(G["piece"] == i)[0], G["rc"][G["piece"] == i]
        low, up = np.array([p.r0, p.c0]), np.array([p.r0, p.c0]) + p.core - 1
        face = ((rc >= low) & (rc <= up)).all(1)
        near = np.where(face)[0][cKDTree(rc[face]).query(np.clip(rc, low, up))[1]]      # the turned edges go with the face
        at = np.full(len(P), -1)
        at[m] = np.arange(len(m))
        own = at[tri[(at[tri] >= 0).all(1)]]
        own = own[face[own].all(1)]
        base = tri[np.isin(names[tri[:, 0]], ("front" + p.name[-2:], "back"))]      # the jacket round about, without its turned hem
        d, j = cKDTree(G["p"][m[face]]).query(G["p"][base].mean(1))
        base = base[(d < 9) & ((np.cross(*(G["p"][base[:, k]] - G["p"][base[:, 0]] for k in (1, 2))) * G["n"][m[face]][j]).sum(1) > 0)]
        b, on = np.unique(base, return_inverse=True)
        on = on.reshape(-1, 3)
        A, side = smoother(np.arange(len(m)), own), "bn_%s_" % ("l" if p.side > 0 else "r")
        hip, leg = REST[side + "hip"][:3, 3], np.isin(BONES, [side + k for k in ("hip", "knee", "ankle")])
        for _ in range(3):
            for lift, turn, spread in LEG:
                M = np.tile(np.eye(4), (len(BONES), 1, 1))
                M[leg] = about(Rotation.from_rotvec([lift, -p.side * turn, p.side * spread], degrees=True), hip, hip)
                q, f = posed(P[m], G["W"][m], M), posed(P[b], G["W"][b], M)
                n, k = vertex_normals(q, own, np.arange(len(m))), vertex_normals(f, on, np.arange(len(b)))
                for _ in range(4):
                    n = np.where(face[:, None], A @ n, n)
                n, need = unit(n), np.zeros(len(m))
                t, share, far = onto(q, f, on)                       # points of the flap that lie too low
                v = unit((k[t] * share[..., None]).sum(1))
                high = ((q - (f[t] * share[..., None]).sum(1)) * v).sum(1)
                ok = face & (np.abs(high) > 0.7 * far) & (high < CLEAR)
                need[ok] = ((CLEAR - high) / np.maximum((v * n).sum(1), 0.5))[ok]
                t, share, far = onto(f, q, own)                      # points of the jacket that stand too high under it
                v = unit((n[t] * share[..., None]).sum(1))
                high = (((q[t] * share[..., None]).sum(1) - f) * k).sum(1)
                ok = (far < 2.5) & (np.abs(high) > 0.7 * far) & (high < CLEAR) & ((k * v).sum(1) > 0.3)
                np.maximum.at(need, t[ok].ravel(), np.repeat(((CLEAR - high) / np.maximum((v * k).sum(1), 0.5))[ok], 3))
                w = need = np.minimum(need, LIFT)
                for _ in range(2):
                    w = np.maximum(A @ w, need)
                way = P[m] + np.einsum("vij,vj->vi", np.linalg.inv(blend(G["W"][m][near], M)[:, :3, :3]), n[near] * w[near, None]) - start[m]
                P[m] = start[m] + way * np.minimum(LIFT / np.maximum(np.linalg.norm(way, axis=1), 1e-9), 1)[:, None]
    return P


def beside(q, part, far):
    """The way of every point for `far` cm more room beside the neck. It dies away slowly, up to 22 cm out: within 4 cm the hidden edge of
    the fronts came out black through the jacket's own collar. That edge sinks a little too, but not as far out as the collar's rim lies:
    there one would look in under it. Beside the throat, where raised shoulders put a crease into the collar, it sinks further, and so
    does the upper corner of the shirt's front, which the shoulder lifts through the shirt's collar."""
    from suit_parts import off_neck
    out = np.hypot(q[:, 0], q[:, 2] + 3.5)
    way = off_neck(q, 1, WHERE) - q                                  # as long as WHERE says for this angle
    hidden = np.isin(part, ("front_l", "front_r", "back", "lining")) * np.linalg.norm(way, axis=1) * step((q[:, 1] - 143) / 2.5) * (1 - step((out - 10.5) / 2))
    throat = np.isin(part, ("front_l", "front_r")) * step((-6 - q[:, 2]) / 2) * step((q[:, 1] - 140.5) / 2) * (1 - step((out - 11) / 2))
    corner = (part == "shirt_front") * step((q[:, 1] - 142) / 2) * step((np.abs(q[:, 0]) - 4) / 3)
    down = SUNK[0] * hidden + SUNK[1] * throat + SUNK[2] * corner
    return way * (far * step((q[:, 1] - 139) / 5) * (1 - step((out - 13) / 9)))[:, None] - [0, 1, 0] * down[:, None]


def seated(G, pieces):
    """The body shapes once more. shapes() moves what lies on the jacket, or inside it, exactly as the triangle under it; here it also
    turns with that, and so stays as far away as it is on the plain build. Before that, room beside the neck where a build needs it."""
    from suit_parts import off_neck
    part, q, tri, key = np.array(G["names"])[G["piece"]].astype(str), G["p"], G["tri"], seams(G)
    of = lambda *k: np.any([np.char.startswith(part, x) for x in k], 0)
    N0 = vertex_normals(q, tri, key)

    def held(m, on):
        t, b, _ = onto(q[m], q, tri[on[tri[:, 0]]])
        return m, t, b[..., None], q[m] - (q[t] * b[..., None]).sum(1)

    ride = [held(of("lapel_l", "flap_l", "facing_l", "welt", "square", "button_0"), np.isin(part, ("front_l", "back"))),
            held(of("lapel_r", "flap_r", "facing_r", "button_1"), np.isin(part, ("front_r", "back"))),
            held(of("collar", "lining"), np.isin(part, ("front_l", "front_r", "back")))]
    roll = []                                                        # the facing's edge below the lapel's roll goes with the lapel
    for i, p in enumerate(pieces):
        if p.name.startswith("facing"):
            m = np.where((G["piece"] == i) & (G["rc"][:, 1] == 0) & (G["rc"][:, 0] >= p.on_lapel[0]) & (G["rc"][:, 0] <= p.on_lapel[1]))[0]
            roll.append(held(m, part == "lapel" + p.name[-2:]))
    roll.append(held(np.where(part == "stand")[0], of("shirt_collar")))      # and the band inside the shirt's collar with that: shapes() pushes its front back to the throat
    wrists = []                                                      # the last ring of a cuff stays in the wrist, or one looks past it into the sleeve
    for s in (1, -1):
        E, H = (JOINT[j] * [s, 1, 1] for j in ("elbow", "wrist"))
        ax, m = unit(H - E), np.where(of("cuff") & (q[:, 0] * s > 0))[0]
        m = m[G["rc"][m, 0] == G["rc"][m, 0].max()]
        out = q[m] - H - ((q[m] - H) @ ax)[:, None] * ax
        wrists.append((m, out / np.linalg.norm(out, axis=1, keepdims=True)))
    neck = onto(q, q, tri[of("shirt_collar")[tri[:, 0]]])[2]         # not at the neck, where they go with the shirt's collar
    loose = np.where(of("lapel", "collar"), step((neck - 1.0) / 3.5), 1)[:, None]
    edges, fold = feet(G, pieces), np.where(of("shirt_collar"))[0]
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
        P[:] = over_leg(G, P, pieces)
        for m, near, base, was in edges:                             # a flap keeps its length and so stands off a round belly: its edge reaches down again
            now = high(P, N, m, near, base)
            P[m] -= N[near] * np.where(now < 3.9, now - was, 0)[:, None]
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))


def tie_back(G):
    """Where the tie would come out through the fronts that are closed over it, it goes back behind them, whole rows alike."""
    part, q, tri, key = np.array(G["names"])[G["piece"]].astype(str), G["p"], G["tri"], seams(G)
    N0, blade = vertex_normals(q, tri, key), np.where(part == "tie_blade")[0]
    if not len(blade):
        return
    row = np.unique(G["rc"][blade, 0], return_inverse=True)[1].ravel()
    fronts = tri[(np.char.startswith(part, "front") | np.char.startswith(part, "lapel"))[tri[:, 0]]]

    def before(P, deep=3.0):
        """How far the innermost cloth of the fronts lies before each point of the tie; below 0: behind it."""
        return cast(P[blade] + [0, 0, deep], np.tile([0, 0, -1.0], (len(blade), 1)), P, fronts, 2 * deep) - deep

    plain = before(q)
    under = (plain > 0) & (plain < 2.9)
    for s, (P, _) in G["shapes"].items():
        now = before(P)
        lack = np.where(under & (now < 2.9), np.clip(np.minimum(plain, TIE_ROOM) - now, 0, 2), 0)
        back = np.zeros(row.max() + 1)
        np.maximum.at(back, row, lack)
        for _ in range(2):                                           # whole rows, and the next ones with them: a tie does not bend sharply
            back = np.maximum(back, np.convolve(np.pad(back, 1, mode="edge"), (0.3, 0.4, 0.3), "valid"))
        P[blade, 2] += back[row]
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))
        print("  %s: the tie goes back by up to %.2f cm" % (s, back.max()))


def shapes(G, pieces):
    """The suit on every body shape. The jacket follows the body, shirt and tie follow chest and neck as one, and
    what lies on something moves exactly as the triangle under it, so that no layer comes through another."""
    name = np.array([p.name for p in pieces])[G["piece"]]
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist")) for b in BONES])
    share = G["W"][:, arm].sum(1)
    src = body_moves()
    q, tri, key = G["p"], G["tri"], seams(G)
    of = lambda *k: np.char.startswith(name.astype(str), k[0]) if len(k) == 1 else np.any([np.char.startswith(name.astype(str), x) for x in k], 0)
    shell, sleeve, ring = of("front", "back", "sleeve"), of("sleeve"), of("shirt_collar", "stand")
    under, cuff = of("shirt", "stand", "tie", "trousers"), of("cuff")
    lapels, on = of("lapel", "collar"), of("lapel", "collar", "flap", "welt", "square", "button", "facing")
    A, (turned_in, its_edge) = smoother(key, tri), turned_edges(G, pieces)
    N0 = vertex_normals(q, tri, key)
    room = above(q, G["n"], skin())                                  # hems turned inwards look at the skin: leave them out
    hips = step((106 - G["stand"][:, 1]) / 8) * (shell & ~sleeve)
    upper = step((G["stand"][:, 1] - 112) / 6) * sleeve
    pit = np.exp(-((np.abs(G["stand"]) - [21.0, 126.0, 3.5]) ** 2 @ [1 / 9, 1 / 36, 1 / 16])) * (G["stand"][:, 2] > 0) * shell      # behind the armpit, for arms on the back
    legs = of("trousers")
    least = np.where((shell | ring | legs) & (room > 0), np.minimum(room + 0.6 * pit, 0.60 + 1.5 * hips + 0.5 * upper + 1.0 * pit), -9)
    part = lambda m: tri[m[tri[:, 0]]]
    y = G["stand"][:, 1]
    edge = np.where(y > BREAK_Y, roll_x(y), edge_x(y))
    lies = of("front_r") & (G["stand"][:, 0] > edge - 2.5) & (G["stand"][:, 2] < -8) & (y < BREAK_Y + 12.5)      # the right front under the left one
    over = onto(q[lies], q, part(of("front_l")))
    lies_t = step((G["stand"][:, 0] - edge + 2.5) / 2.5)[lies, None]
    right = of("lapel_r", "flap_r", "button_1", "facing_r")
    groups = [(on & right, part(of("front_r", "back"))), (on & ~right & ~of("collar"), part(of("front_l", "back"))), (of("collar"), part(shell & ~sleeve)), (of("lining"), part(shell & ~sleeve))]
    groups = [(m, onto(q[m], q, t)) for m, t in groups]
    neck = onto(q[lapels], q, part(of("shirt_collar")))
    wrists, (within, inside) = [], (G["rc"][:, 0] < np.array([getattr(p, "within", (0, 0)) for p in pieces])[G["piece"]].T)
    for s in (1, -1):
        E, H = (JOINT[j] * [s, 1, 1] for j in ("elbow", "wrist"))
        past = (q - H) @ (H - E) / np.linalg.norm(H - E)             # cm past the wrist
        m = (sleeve | cuff) & (q[:, 0] * s > 0)
        way = unit(q - H - past[:, None] * (H - E) / np.linalg.norm(H - E))
        outside = (G["n"] * way).sum(1) > 0.5
        tight = m & cuff & outside & ~within                         # the cuff lies closer to the wrist than the sleeve
        wrists.append((m, m & sleeve & (past > -7) & outside, tight, np.minimum(above(q[tight], way[tight], skin()), 0.35), np.where(cuff, 1.0, step((past + 8) / 5)), way))
    shirt = of("shirt_front")                                        # past the opening it stays behind the jacket
    behind = onto(q[shirt], q, part(of("front", "lapel", "collar")))
    under_it = tucked(G["stand"][shirt])
    ride = lambda at, d: (d[at[0]] * at[1][..., None]).sum(1)
    near_neck = (1 - step((neck[2] - 1.0) / 3.5))[:, None]
    F, U = follow(q, share, src), follow(q, share, src, 3.2, 0.2)
    G["shapes"] = {}
    for s in F:
        d, soft = np.zeros_like(q), smooth(np.where(shell[:, None], F[s], 0), A, key, 6)
        soft[turned_in] = soft[its_edge]                             # smoothed by themselves, as narrow as they are, they stayed behind the wide cloth beside them: a strip
        d[shell] = soft[shell]
        d[under] = U[s][under]
        t = np.clip(step((np.abs(q[:, 0]) - 1.5) / 5.0) + step((139 - q[:, 1]) / 6) + step((q[:, 2] + 12.5) / 4), 0, 1)[under, None]
        knot = d[name == "tie_knot"].mean(0)                         # the collar stays closed over the knot, the knot off the throat
        p = q[(name == "tie_knot") | ring & (np.abs(q[:, 0]) < 3) & (q[:, 2] < -8)]
        n = np.tile([0, 0.3, -0.954], (len(p), 1))
        knot = knot + n[0] * np.clip(np.max(np.minimum(above(p, n, skin()), 0.5) - above(p + knot, n, skin(s))), 0, 3)
        d[under] += (knot - d[under]) * (1 - t)
        blade = np.where(name == "tie_blade")[0]                     # a tie gets no wider on a wide chest
        row = np.unique(G["rc"][blade, 0], return_inverse=True)[1].ravel()
        n_ = np.bincount(row)
        for i in (0, 1):
            d[blade, i] = (np.bincount(row, d[blade, i]) / n_)[row]
        d = np.where((shell | ring | legs)[:, None], keep_clear(q + d, tri, key, N0, G["n"], A, skin(s), least) - q, d)
        d[lies] += (ride(over, d) - d[lies]) * lies_t
        for m, at in groups:
            d[m] = ride(at, d)
        d[lapels] += (ride(neck, d) - d[lapels]) * near_neck
        for k in ("flap_l", "flap_r"):                               # a pocket flap does not get shorter where the cloth under it does
            m = name == k
            r = np.clip((G["rc"][m, 0] - 5) / (np.ptp(G["rc"][m, 0]) - 10), 0, 1)
            long = lambda a: a[r == 1].mean(0) - a[r == 0].mean(0)
            was, now = long(q[m]), long((q + d)[m])
            d[m] += unit(now) * (np.linalg.norm(was) - np.linalg.norm(now)) * r[:, None] + G["n"][m] * 0.35 * r[:, None] * abs(np.linalg.norm(was) - np.linalg.norm(now))
        for m, near_end, tight, off, k, way in wrists:          # the sleeve's end and the shirt cuff keep their form: one even stretch for both
            X = np.c_[q, np.ones(len(q))]
            even = X @ np.linalg.lstsq(X[near_end], d[near_end], rcond=None)[0]
            lack = np.clip(0.45 - above((q + even)[near_end], way[near_end], skin(s)), 0, 2)
            lack = max(lack.max(), np.clip(off - above((q + even)[tight], way[tight], skin(s)), 0, 2).max())
            d[m] += ((even + way * lack - d) * k[:, None])[m]
            i = m & inside                                           # in the sleeve the cuff keeps its room by itself: a stout forearm made all of it as wide
            if i.any():
                d[i] += way[i] * np.clip(np.minimum(above(q[i], way[i], skin()), CUFF_ROOM) - above((q + d)[i], way[i], skin(s)), 0, 2)[:, None]
        d[shirt] += (ride(behind, d) - d[shirt]) * under_it
        for k, p in enumerate(pieces):
            if p.kind == "button":
                m = G["piece"] == k
                d[m] = d[m].mean(0)
        G["shapes"][s] = (q + d, None)
    seated(G, pieces)
    tie_back(G)


def report(G, pieces):
    V, T = len(G["p"]), len(G["tri"])
    print("%d points, %d triangles" % (V, T))
    for i, p in enumerate(pieces):
        m = G["piece"] == i
        t = m[G["tri"][:, 0]]
        a, b, area = stretch(G["stand"], G["tri"][t], G["flat"])
        print("  %-15s %4d points %4d triangles  %5.0f cm2  %.1f px/cm  stretch %.2f..%.2f" % (
            p.name, m.sum(), t.sum(), area.sum(), G["px"][i], np.average(b, weights=area + 1e-9), np.average(a, weights=area + 1e-9)))


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    report(G, pieces)
