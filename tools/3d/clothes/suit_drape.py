"""Lays the jacket on the standing figure and lets it fold. Writes jacket.npz to the work folder. Step 1."""
import pickle
import sys
import time

import numpy as np
import scipy.sparse as sp
from scipy.interpolate import griddata

import drape
from body import WORK
from clay import normals
from form import BUTTON_Y, Half, Jacket, triangles
from stand import BODY_W, BONES, NB, arm_weights, arms, blend, figure, matrices, step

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


def lift(J, X, M, gap, reach=1.2):
    """Raise cloth points wherever the body (as the game shrinks it under clothes) comes closer than `gap`.
    M: the pose of the body; sleeves are held off the arms, the rest off the trunk."""
    from body import ROOT
    from gamefiles import read_mesh
    from occlusion import cast
    from stand import BODY, HEAD, HEAD_AT, posed
    p = BODY.p + sum(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_shrink_%s.mesh" % k)[0].p - BODY.p for k in ("arms", "chest", "belly"))
    V = np.r_[posed(p, BODY_W, M), HEAD.p + HEAD_AT]                 # the head's mesh reaches down to the shoulders
    T = np.r_[BODY.tri, HEAD.tri + len(p)]
    arm = np.r_[BODY_W[:, ARMS].sum(1)[BODY.tri].mean(1), np.zeros(len(HEAD.tri))]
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
            q, m = X[part], n[part]
            over, under = cast(q - m * 0.02, m, V, t, 2.5), cast(q + m * 0.02, -m, V, t, 2.5)
            need[part] = np.where(over < reach, over + gap[part], np.clip(gap[part] - under, 0, None))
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
    c0 = np.array([a for a, _ in ARM])
    e0 = np.linalg.inv(arms()[0]["elbow"])
    for k in np.linspace(0, 1, KEYS):
        f = {a: b * k for a, b in FLEX.items()}
        p = X0.copy()
        B = blend(arm[slv], matrices(**f)) @ back
        p[slv] = np.einsum("vij,vj->vi", B[:, :3, :3], X0[slv]) + B[:, :3, 3]
        goal.append(p)
        gn.append(normals(p, tri))
        D = arms(**f)[0]["elbow"] @ e0
        c = c0.copy()
        c[2:] = c[2:] @ D[:3, :3].T + D[:3, 3]
        caps.append([np.r_[c[i] * [s, 1, 1], c[i + 1] * [s, 1, 1], ARM[i][1], ARM[i + 1][1]] for s in (1, -1) for i in range(3)])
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
    t = row / 1.0
    c = np.clip(t / 5, 0, 1)
    outer = 0.5 + 0.5 * gn[0][:, 0] * J.side                          # the padded crown of the sleeve stays full
    head = np.clip((t - 18) / 22, 0, 1) * outer + (1 - outer)
    lo = np.where(slv, -0.15 - 3.8 * c * np.clip(head, 0.12, 1), lo)
    hi = np.where(slv, 0.15 + 1.5 * c, hi)
    kt = np.where(slv, 6 + 3000 * (1 - c) + 60 * (1 - np.clip(head, 0, 1)), kt)
    cu = np.clip((t - (nrow - 5)) / 4, 0, 1) * slv
    lo, hi, kt = np.maximum(lo, np.where(cu > 0, -4 + 3.7 * cu, -9)), np.minimum(hi, np.where(cu > 0, 1.8 - 1.5 * cu, 9)), np.maximum(kt, 400 * cu)
    for s in (1, -1):
        e = J.g[s]["low"][:, :4]
        q = bump(X0[e][..., 1], BUTTON_Y, 1.2)
        kt[e] = np.maximum(kt[e], 2e4 * q)
        lo[e], hi[e] = np.where(q > 0.3, -0.45, lo[e]), np.where(q > 0.3, -0.25, hi[e])
    capv = np.zeros((n, 2), int)
    for s, a in ((1, 0), (-1, 3)):
        capv[J.g[s]["sleeve"][3:]] = (a, a + 3)
    # the body's side, for the sleeve to rest against
    P = X0[J.g[1]["low"]].reshape(-1, 3)
    gy, gz = np.mgrid[80.0:128, -16.0:12]
    rows = griddata(P[:, 1:], P[:, 0], (gy, gz), method="linear", fill_value=0.0) + 0.5

    rng = np.random.default_rng(seed)
    nz = rng.normal(size=n)
    A = sp.csr_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n))
    A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(40):
        nz = A @ nz
    p = goal[0] + gn[0] * (nz / nz.std() * 0.08 * np.clip(hi, 0, 1))[:, None]
    t0 = time.time()
    p = drape.run(p, 1 / np.maximum(m, 1e-4), E.astype(np.int64), L0 * sc, ke, b.astype(np.int64), kb, np.stack([1 / h1, 1 / h2], 1),
                  goal, gn, lo, hi, kt, caps, capv, rows, np.where(slv, J.side, 0), 80.0, -16.0, 1.0, steps, 1 / 1200, 8.0, 0.25, 981.0)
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


def open_folds(J, X, least=0.42, rounds=400):
    """Creases must not fold over themselves: the game draws only one side of the cloth, and few triangles."""
    from scipy.ndimage import gaussian_filter
    from surface import unit
    X = X.copy()
    for s in (1, -1):
        g = J.g[s]["sleeve"]
        for k in range(rounds):
            P = X[g]
            du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
            dv = np.gradient(P, axis=0)
            n = unit(np.cross(dv, du)) * s
            r = round_the_arm(P, s)
            if k == 0:
                sign = np.sign((n * r).sum(-1).mean())
            bad = np.clip((least - sign * (n * r).sum(-1)) / 0.3, 0, 1)
            bad[:3] = 0
            if k % 20 == 0 and bad.max() < 0.35:
                break
            w = np.clip(gaussian_filter(bad, 1.5, mode=("nearest", "wrap")) * 2.0, 0, 1)[1:-1, :, None]
            mean = (np.roll(P, -1, 1)[1:-1] + np.roll(P, 1, 1)[1:-1] + P[:-2] + P[2:]) / 4
            Q = P.copy()
            Q[1:-1] += 0.8 * w * (mean - P[1:-1])
            X[g[1:]] = Q[1:]
        print("sleeve folds opened in %d rounds, steepest %.2f" % (k, (sign * (n * r).sum(-1))[3:].min()))
    return X


if __name__ == "__main__":
    J = clear(cut())
    p, g = lay(J)
    p = overlap(J, open_folds(J, p))
    y = p[:, 1]
    p = lift(J, p, matrices(**FLEX), 0.45 + 0.40 * step((y - 128) / 8) + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (np.abs(p[:, 0]) > 19))
    pickle.dump(dict(jacket=J, laid=p, design=g), open(WORK + "/jacket.pkl", "wb"))
