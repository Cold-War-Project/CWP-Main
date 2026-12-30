"""Lays the jacket on the standing figure and lets it fold. Writes jacket.npz to the work folder. Step 1."""
import pickle
import time

import numpy as np
import scipy.sparse as sp
from scipy.interpolate import griddata

import drape
import slack
from body import WORK
from clay import normals
from form import BUTTON_Y, Half, Jacket, quads, triangles
from stand import BODY_W, BONES, NB, arm_share, arm_weights, arms, blend, figure, matrices, step, torso_weights

# The elbows are bent a little further than when the arms just hang: the folds of a worn sleeve sit in the
# crook of the arm, and most portraits bend the arm.
FLEX = dict(flex=34.0, inward=10.0, twist=14.0)
KEYS = 13
ARMS = [i for i, b in enumerate(BONES) if any(k in b for k in ("elbow", "forearm", "wrist", "fi_", "prop", "shoulder", "deltoid"))]
ARM = [((19.6, 133.0, -0.4), 5.0), ((25.1, 112.0, 2.0), 3.8), ((26.4, 100.0, -1.8), 4.15), ((27.1, 87.5, -6.1), 3.35)]


def bump(t, a, b):
    return np.exp(-(((t - a) / b) ** 2))


def cut():
    """The design surface, smoothed; both halves."""
    h = Half()
    w = np.full(h.count, 0.012)
    w[h.hole] = 1.0
    w[h.front[-1]] = 0.3
    w[h.sleeve[1:]] = 0.01
    w[h.sleeve[-3:]] = 0.2
    w[h.low[:, 0]] = w[h.front[:, 0]] = 0.3
    return Jacket(h, h.fair(h.X, w))


def body_under(M, shrunk=("arms", "chest", "belly")):
    """The body as the game shrinks it under clothes, in pose M: points, triangles, the arms' share in each triangle."""
    from body import ROOT
    from gamefiles import read_mesh
    from stand import BODY, HEAD, HEAD_AT, posed
    p = BODY.p + sum(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_shrink_%s.mesh" % k)[0].p - BODY.p for k in shrunk)
    V = np.r_[posed(p, BODY_W, M), HEAD.p + HEAD_AT]                 # the head's mesh reaches down to the shoulders
    return V, np.r_[BODY.tri, HEAD.tri + len(p)], np.r_[BODY_W[:, ARMS].sum(1)[BODY.tri].mean(1), np.zeros(len(HEAD.tri))]


def too_close(q, n, V, T, gap, reach=1.2):
    """How far points q have to move along n to lie `gap` above the skin."""
    from occlusion import cast
    over, under = cast(q - n * 0.02, n, V, T, 2.5), cast(q + n * 0.02, -n, V, T, 2.5)
    return np.where(over < reach, over + gap, np.clip(gap - under, 0, None))


def lift(J, X, M, gap):
    """Raise cloth points wherever the body comes closer than `gap`; sleeves are held off the arms, the rest off the trunk."""
    V, T, arm = body_under(M)
    slv = np.zeros(J.count, bool)
    for s in (1, -1):
        slv[J.g[s]["sleeve"][1:]] = True
    X, tri = X.copy(), triangles(J.quads())
    E, _ = J.springs()
    A = sp.csr_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (J.count, J.count))
    A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(3):
        n = normals(X, tri)
        need = np.zeros(J.count)
        for part, t in ((slv, T[arm > 0.3]), (~slv, T[arm < 0.9])):
            need[part] = too_close(X[part], n[part], V, t, gap[part])
        soft = need.copy()
        for _ in range(60):                                          # spread the lift, keep its height
            soft = np.maximum(A @ soft, need)
        for _ in range(12):
            soft = A @ soft
        X += n * soft[:, None]
    return X


def clear(J):
    """Room under the design; below the waist also for trousers."""
    J.X = lift(J, J.X, matrices(), 0.55 + 0.75 * step((97 - J.X[:, 1]) / 10))
    return J


def room(p, n, which):
    """Free space between the design and the body under it, along the normal."""
    import trimesh
    (v, t), _ = figure()
    m = trimesh.Trimesh(v, t[~(BODY_W[:, ARMS].sum(1) > 0.5)[t].any(1)], process=False)
    out = np.full(len(p), 3.0)
    i = np.where(which)[0]
    loc, ray, _ = m.ray.intersects_location(p[i] + n[i] * 0.01, -n[i], multiple_hits=False)
    d = np.linalg.norm(loc - p[i][ray], axis=1)
    out[i[ray]] = np.minimum(d, 3.0)
    return out


def cones(D):
    """The arms inside the sleeves as rounded cones, three for each side; D: how the elbow has turned."""
    c = np.array([a for a, _ in ARM])
    c[2:] = c[2:] @ D[:3, :3].T + D[:3, 3]
    return [np.r_[c[i] * [s, 1, 1], c[i + 1] * [s, 1, 1], ARM[i][1], ARM[i + 1][1]] for s in (1, -1) for i in range(3)]


def room_in_sleeve(row, last, out):
    """How far a sleeve's cloth may leave its cut (inwards, outwards), the pull back to it, and the share of the cuff.
    row: rows from the armhole, last: the cuff's; out: how much the cloth faces away from the body."""
    c = np.clip(row / 5, 0, 1)
    outer = 0.5 + 0.5 * out                                          # the padded crown of the sleeve stays full
    head = np.clip((row - 18) / 22, 0, 1) * outer + (1 - outer)
    cuff = np.clip((row - last + 4) / 4, 0, 1)
    lo = np.maximum(-0.15 - 3.8 * c * np.clip(head, 0.12, 1), np.where(cuff > 0, -4 + 3.7 * cuff, -9))
    hi = np.minimum(0.15 + 1.5 * c, np.where(cuff > 0, 1.8 - 1.5 * cuff, 9))
    return lo, hi, np.maximum(6 + 3000 * (1 - c) + 60 * (1 - np.clip(head, 0, 1)), 400 * cuff), cuff


def side_table(J):
    """The body's side, for the sleeve to rest against: x at (y, z)."""
    P = J.X[J.g[1]["low"]].reshape(-1, 3)
    gy, gz = np.mgrid[80.0:128, -16.0:12]
    return griddata(P[:, 1:], P[:, 0], (gy, gz), method="linear", fill_value=0.0) + 0.5


def lay(J, seed=5, steps=3000, verbose=True):
    X0, n = J.X, J.count
    tri = triangles(J.quads())
    arm = np.zeros((n, NB))
    slv = np.zeros(n, bool)
    row = np.zeros(n)
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        k = g[1:].ravel()
        arm[k], slv[k] = arm_weights(X0[k], s), True
        row[g] = np.arange(len(g))[:, None]
    nrow = J.g[1]["sleeve"].shape[0]
    # the design bends its elbow while the cloth follows
    goal, gn, caps = [], [], []
    back = np.linalg.inv(blend(arm[slv], matrices()))
    e0 = np.linalg.inv(arms()[0]["elbow"])
    for k in np.linspace(0, 1, KEYS):
        f = {a: b * k for a, b in FLEX.items()}
        p = X0.copy()
        B = blend(arm[slv], matrices(**f)) @ back
        p[slv] = np.einsum("vij,vj->vi", B[:, :3, :3], X0[slv]) + B[:, :3, 3]
        goal.append(p)
        gn.append(normals(p, tri))
        caps.append(cones(arms(**f)[0]["elbow"] @ e0))
    goal, gn, caps = np.array(goal), np.array(gn), np.array(caps)

    # springs: the design's lengths, longer or shorter where a worn suit gives or pulls
    E, kind = J.springs()
    L0 = np.linalg.norm(X0[E[:, 0]] - X0[E[:, 1]], axis=1)
    mid = (X0[E[:, 0]] + X0[E[:, 1]]) / 2
    x, y, z = np.abs(mid[:, 0]), mid[:, 1], mid[:, 2]
    es = slv[E].any(1)
    r = row[E].mean(1) / (nrow - 1)
    sc = np.ones(len(E))
    up, rnd = kind == 1, kind == 0
    sc += es * up * (0.012 + 0.036 * bump(r, 0.60, 0.18) + 0.014 * bump(r, 0.32, 0.12))
    but = np.sqrt(x ** 2 + ((y - BUTTON_Y) / 1.0) ** 2)
    rear, fore = np.clip((z + 3) / 6, 0, 1), np.clip((-z - 5) / 5, 0, 1)
    sc -= ~es * rnd * 0.13 * np.exp(-((but / 7.0) ** 2)) * fore       # the closed button pulls
    sc += ~es * up * (0.050 * bump(y, 106, 8) * rear + 0.045 * bump(y, 108, 9) * bump(x, 16, 5) + 0.022 * bump(y, 112, 10) * fore)
    sc += ~es * rnd * (0.030 * bump(y, 122, 8) * bump(x, 15.5, 4) + 0.022 * bump(y, 124, 9) * rear + 0.012 * bump(y, 84, 9))
    ke = np.where(kind == 2, 6e3, 6e4) * L0.mean() / L0
    b = J.lines()
    h1, h2 = (np.linalg.norm(X0[b[:, i]] - X0[b[:, 1]], axis=1) for i in (0, 2))
    kb = np.where(slv[b].any(1), 420.0 + 2600.0 * np.clip(1 - row[b].mean(1) / 26, 0, 1), 600.0)      # the crown of the sleeve is padded

    f = X0[tri]
    ar = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) / 2
    m = np.zeros(n)
    for i in range(3):
        np.add.at(m, tri[:, i], ar / 3 * 0.030)

    # how far the cloth may leave the cut: little on the lined chest and shoulders, freely in waist and sleeves
    px, py, pz = np.abs(X0[:, 0]), X0[:, 1], X0[:, 2]
    canvas = step((py - 121) / 11)
    soft = 1 - canvas
    lo, hi, kt = -(1.7 * soft + 0.10), 0.35 * soft + 0.10, 8 + 4000 * canvas ** 2
    lo = np.maximum(lo, -np.maximum(room(X0, gn[0], ~slv) - 0.45, 0.1))
    kt += 220 * step((97 - py) / 8) * (1 - canvas)                    # the hips hold the skirt up
    lo, hi, kt = (np.where(slv, a, b) for a, b in zip(room_in_sleeve(row, nrow - 1, gn[0][:, 0] * J.side), (lo, hi, kt)))
    for s in (1, -1):
        e = J.g[s]["low"][:, :4]
        q = bump(X0[e][..., 1], BUTTON_Y, 1.2)
        kt[e] = np.maximum(kt[e], 2e4 * q)
        lo[e], hi[e] = np.where(q > 0.3, -0.45, lo[e]), np.where(q > 0.3, -0.25, hi[e])
    capv = np.zeros((n, 2), int)
    for s, a in ((1, 0), (-1, 3)):
        capv[J.g[s]["sleeve"][3:]] = (a, a + 3)
    rows = side_table(J)

    rng = np.random.default_rng(seed)
    nz = rng.normal(size=n)
    A = sp.csr_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n))
    A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(40):
        nz = A @ nz
    p = goal[0] + gn[0] * (nz / nz.std() * 0.08 * np.clip(hi, 0, 1))[:, None]
    t0 = time.time()
    p = drape.run(p, 1 / np.maximum(m, 1e-4), E.astype(np.int64), L0 * sc, ke, b.astype(np.int64), kb, np.stack([1 / h1, 1 / h2], 1),
                  goal, gn, lo, hi, kt, caps, capv, rows, np.where(slv, J.side, 0), 80.0, -16.0, 1.0, steps, 1 / 1200, 8.0, 0.25, 981.0, np.zeros(len(b)))
    if verbose:
        d = np.linalg.norm(p - goal[-1], axis=1)
        print("cloth: %d points, %.0f s, moved %.1f cm at most" % (n, time.time() - t0, d.max()))
    assert np.isfinite(p).all()
    return p, goal[-1]


def overlap(J, p):
    """The left front lies on the right one: part them where they cross."""
    p = p.copy()
    n = normals(p, triangles(J.quads()))
    for s, a in ((1, 0.20), (-1, -0.42)):
        for k in ("low", "front"):
            i = np.unique(J.g[s][k])
            x, y, z = p[i, 0] * s, p[i, 1], p[i, 2]
            f = step((6.5 - x) / 4.5) * step((121 - y) / 6) * (z < 0)
            p[i] += n[i] * (a * f)[:, None]
    return p


def round_the_arm(q, s):
    """Unit vectors from the bent arm's axis to points q of a sleeve."""
    _, (S, E, H) = arms(**FLEX)
    p = q * [s, 1, 1]
    u1, u2 = (E - S) / np.linalg.norm(E - S), (H - E) / np.linalg.norm(H - E)
    t = np.clip(((p - E) @ (u1 + u2) / np.linalg.norm(u1 + u2) + 3) / 6, 0, 1)[..., None]
    out = [p - A - ((p - A) @ u)[..., None] * u for A, u in ((S, u1), (E, u2))]
    out = out[0] * (1 - t) + out[1] * t
    return out / np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-9) * [s, 1, 1]


def opened(P, s, least=0.42, rounds=400, fixed=1):
    """Creases of a sleeve (rows, columns running round, 3) must not fold over themselves: the game draws only one side
    of the cloth, and few triangles. least: smallest cosine between the cloth and the way out from the arm."""
    from scipy.ndimage import gaussian_filter
    from surface import unit
    P = P.copy()
    for k in range(rounds):
        du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
        dv = np.gradient(P, axis=0)
        n = unit(np.cross(dv, du)) * s
        r = round_the_arm(P, s)
        if k == 0:
            sign = np.sign((n * r).sum(-1).mean())
        bad = np.clip((least - sign * (n * r).sum(-1)) / 0.3, 0, 1)
        bad[:3 * fixed] = 0
        if k % 20 == 0 and bad.max() < 0.35:
            break
        w = np.clip(gaussian_filter(bad, 1.5, mode=("nearest", "wrap")) * 2.0, 0, 1)[1:-1, :, None]
        mean = (np.roll(P, -1, 1)[1:-1] + np.roll(P, 1, 1)[1:-1] + P[:-2] + P[2:]) / 4
        P[1:-1] += 0.8 * w * (mean - P[1:-1])
    print("sleeve folds opened in %d rounds, steepest %.2f" % (k, (sign * (n * r).sum(-1))[3 * fixed:].min()))
    return P


def open_folds(J, X):
    X = X.copy()
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        X[g[1:]] = opened(X[g], s)[1:]
    return X


# ---------------------------------------------------------------- second pass: the sleeves again, finer
# The sleeve is cut for the hanging arm and settled on an arm that is bent and reaches forward, half way to the crossed or
# folded arms of most portraits. What that leaves over in the crook and at the armpit, and drags askew between them, lies down
# in folds, as on a worn coat. Settled on the hanging arm it has none where the raised arm shows it: a smooth balloon.
RAISED = dict(FLEX, flex=FLEX["flex"] + 4, lift=18.0, out=3.0)
# On top of that a sleeve is longer than the arm in it, by these shares (slack.py). at: cm round the arm from its front line,
# outwards positive, and cm below the armhole (the elbow is at 35, the cuff at 61); size: the same way; down: folds run
# across; lean: they run slanting, positive: down towards the body.
SLACK = [
    dict(at=(0.0, 28.0), size=(99, 17), down=0.030),                                # everywhere
    dict(at=(-6.0, 12.0), size=(7, 8), down=0.040, lean=0.040),                     # from the armpit
    dict(at=(-1.0, 23.0), size=(9, 7), down=0.045, lean=0.020),                     # what is pushed up over the crook
    dict(at=(0.0, 34.0), size=(9, 5), down=0.045),                                  # the crook of the arm
    dict(at=(1.0, 43.0), size=(9, 5), down=0.030, lean=0.015),                      # what has slid down the lower arm
    dict(at=(14.0, 30.0), size=(8, 10), down=0.015, lean=-0.060),                   # round the elbow, from outside
    dict(at=(22.0, 20.0), size=(9, 10), down=0.015, lean=-0.050),                   # behind the upper arm
    dict(at=(10.0, 50.0), size=(10, 7), down=0.010, lean=-0.045),                   # the lower arm turns in it
    dict(at=(-10.0, 49.0), size=(8, 7), down=0.015, lean=0.045),
]
# Which of the many ways it can fall: the upper arm, and from the elbow down. New numbers: look at them from all sides, arms
# hanging too, where the crook of some is a crumpled mess.
SEED = {1: (8, 7), -1: (9, 3)}
WAVER = 0.09                                                                        # how far the cloth is dragged now this way, now that, as a strain
DEEP = 0.65, 0.42                                                                   # how far folds go in and out, cm
GRIP = 300.0                                                                        # less: the slack runs together into few big folds; more: many small ones
OPEN = 0.25                                                                         # how steep a fold may be (opened())


def left_over(cut, P, most=0.18, askew=0.15):
    """How much longer the cloth is than the place it has on the posed design P, as a strain (rows, columns, 3): round, down, askew."""
    from scipy.ndimage import gaussian_filter
    shut = lambda a: np.concatenate([a[:, -1:], a, a[:, :1]], 1)
    au, av, pu, pv = (np.gradient(shut(a), axis=i)[:, 1:-1] for a in (cut, P) for i in (1, 0))
    dot = lambda a, b: (a * b).sum(-1)
    # the design's grid in its own right-angled frame, then the cut's lengths in that
    L = np.sqrt(dot(pu, pu))
    h = dot(pv, pu) / L
    w = np.sqrt(np.maximum(dot(pv, pv) - h * h, 1e-6))
    v = (av - (h / L)[..., None] * au) / w[..., None]
    u = au / L[..., None]
    down, slant = (dot(v, v) - 1) / 2, dot(u, v) / 2
    even = lambda a: gaussian_filter(a, 4, mode=("nearest", "wrap"))
    return np.stack([0 * down, even(np.clip(down, 0, most)), even(np.clip(slant, -askew, askew))], -1)


def fine_sleeve(J, X, s, k=3):
    """One sleeve, three times as fine, in its folds. X: the first pass, which holds the armhole.
    Returns (rows, columns, 3), columns running round."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    from surface import refine, unit
    g = J.g[s]["sleeve"]
    cut, laid = (refine(a[g], k, True)[:, :-1] for a in (J.X, X))
    R, C = cut.shape[:2]
    tri = triangles(quads(np.arange(R * C).reshape(R, C), True))
    tri = tri if s > 0 else tri[:, ::-1]
    face = lambda P: unit(normals(P.reshape(-1, 3), tri)).reshape(P.shape)

    def moved(P, W, a, b):
        B = blend(W, matrices(**b)) @ np.linalg.inv(blend(W, matrices(**a)))
        return (np.einsum("vij,vj->vi", B[:, :3, :3], P.reshape(-1, 3)) + B[:, :3, 3]).reshape(P.shape)

    # the design on the standing figure, sewn to the armhole of the first pass, and from there to the raised arm
    P0 = moved(cut, arm_weights(cut.reshape(-1, 3), s), {}, FLEX)
    P0 += (laid[0] - P0[0]) * (1 - step(np.arange(R) / (4.0 * k)))[:, None, None]
    q = P0.reshape(-1, 3)
    a = arm_share(q, X[J.hole[s]], np.ones(len(q), bool))[:, None]
    W = torso_weights(q) * (1 - a) + arm_weights(q, s, FLEX) * a
    N0, P = face(P0), moved(P0, W, FLEX, RAISED)
    N = face(P)

    # where a point lies: u round the arm from its front line, v down from the armhole
    d = np.linalg.norm(np.roll(P0, -1, 1) - P0, axis=-1)
    girth = d.sum(1, keepdims=True)
    front = N0[R // 3:R // 2, :, 2].mean(0).argmin()
    ahead = (np.roll(P0, -1, 1) - P0)[:, front, 0].mean() * s > 0    # do the columns run outwards?
    u = np.roll(np.c_[np.zeros(R), np.cumsum(np.roll(d, -front, 1), 1)[:, :-1]], front, 1)
    u = ((u if ahead else girth - u) + girth / 2) % girth - girth / 2
    v = np.r_[np.zeros((1, C)), np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=-1), 0)]
    v *= 61.5 / v[-1]
    # the padded head of the sleeve stays clean but for the armpit, the pressed cuff too; the lower arm is quieter
    top = step((N0 @ [0.6 * s, 0.8, 0] - 0.15) / 0.6) * (1 - step((v - 4) / 12))
    high = step((P0[..., 1] - 126) / 10) * (1 - step((-s * N0[..., 0] - 0.1) / 0.5))
    calm = step((v - 0.5) / 3) * step((58 - v) / 7) * (1 - 0.35 * step((v - 40) / 8)) * (1 - 0.5 * top) * (1 - 0.5 * high)

    down = step((v - 24) / 8)
    even = lambda i, size: sum(w * slack.noise((R, C + 1), size, np.random.default_rng(n + i), (61, 40), True)[:, :-1]
                               for n, w in zip(SEED[s], (1 - down, down)))
    more = left_over(cut, P)
    patchy = np.clip(1 + 0.6 * even(0, 2.4), 0.1, 2.2) * calm
    for t in SLACK:
        far = np.abs(u - t["at"][0])
        w = np.exp(-(np.minimum(far, girth - far) / t["size"][0]) ** 2 - ((v - t["at"][1]) / t["size"][1]) ** 2) * patchy
        more += w[..., None] * [0, t["down"], t.get("lean", 0) * (1 if ahead else -1)]
    more[..., 2] += WAVER * even(3, 2.2) * calm                      # dragged now this way, now that: folds that meet, not ribs
    more[..., 0] = -0.01                                             # taut round the arm, or it falls into flutes along it
    V, T, arm = body_under(matrices(**RAISED))
    from occlusion import cast
    free = cast(P.reshape(-1, 3) + 0.02 * N.reshape(-1, 3), -N.reshape(-1, 3), V, T[arm > 0.3], 6.0).reshape(R, C)
    f = np.clip(1 + 0.5 * even(1, 3.5), 0.35, 2)
    lo, hi = -np.minimum(DEEP[0] * f, np.maximum(free - 0.35, 0.05)) * calm, DEEP[1] * f * calm
    held = np.zeros((R, C))
    held[0] = held[-1] = 1
    start, sunk = 0.2 * even(2, 1.5) * calm, None
    for t, steps, dt, bend, give in ((4, 2500, 1 / 700, 60.0, 0), (2, 1800, 1 / 1200, 40.0, 0.15), (1, 1500, 1 / 2000, 30.0, 0.08)):
        n = np.arange(held[::t, ::t].size).reshape(held[::t, ::t].shape)
        net = slack.Net([np.c_[n, n[:, :1]]], [(n[:, -1:], n[:, 1:2])])
        shut = lambda a: [np.concatenate([a[::t, ::t], a[::t, ::t][:, :1]], 1)]
        sunk = slack.lay(net, shut(P), shut(N), shut(more), shut(lo), shut(hi), shut(start) if sunk is None else [refine(sunk[0][:, :-1], 2, True)],
                         held=shut(held), pull=GRIP, bend=bend, give=give, steps=steps, dt=dt)
    P = opened(moved(P + sunk[0][:, :-1], W, RAISED, FLEX), s, least=OPEN, fixed=k)
    # off the skin
    V, T, arm = body_under(matrices(**FLEX))
    y = P[..., 1]
    gap = 0.45 + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (np.abs(P[..., 0]) > 19)
    for _ in range(3):
        m = face(P)
        need = too_close(P.reshape(-1, 3), m.reshape(-1, 3), V, T[arm > 0.3], gap.ravel()).reshape(R, C)
        need[:2 * k] *= np.linspace(0, 1, 2 * k)[:, None]
        soft = gaussian_filter(maximum_filter(need, 9, mode=("nearest", "wrap")), 3.0, mode=("nearest", "wrap"))
        soft[0] = 0
        P += m * soft[..., None]
    return P


if __name__ == "__main__":
    J = clear(cut())
    p, g = lay(J)
    p = overlap(J, open_folds(J, p))
    y = p[:, 1]
    ball = np.exp(-(((np.abs(p[:, 0]) - 18) / 4) ** 2 + ((y - 139.8) / 4) ** 2 + ((p[:, 2] + 7) / 4) ** 2))      # the shoulder comes forward here when the arms do
    p = lift(J, p, matrices(**FLEX), 0.45 + 0.40 * step((y - 128) / 8) + 0.95 * ball + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (np.abs(p[:, 0]) > 19))
    sleeves = {s: fine_sleeve(J, p, s) for s in (1, -1)}
    pickle.dump(dict(jacket=J, laid=p, design=g, sleeves=sleeves), open(WORK + "/jacket.pkl", "wb"))
