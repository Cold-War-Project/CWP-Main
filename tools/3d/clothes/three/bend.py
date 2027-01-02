"""Folds of wearing. The common files lay folds out by hand. Here the man in the suit moves, sleeves and trunk follow his bones as they do in the game,
and the cloth has to find room: too much length in the crook and at the waist, too little on the elbow and across the back. Then he
lets his arms down again, and what creased keeps a part of its crease."""
import math

import threads  # before numba
import numba as nb
import numpy as np
from scipy.ndimage import gaussian_filter

from slack import FAST, Net, _normals, noise
from stand import arm_weights, arms, blend, matrices, step
from surface import unit


@nb.njit(**FAST)
def _move(x, im, e, rest, ke, b, bw, kb, arch, flat, near, out, goals, caps, rad, kt, lo, hi, part, far, slide, steps, dt, drag, g, give, keep, when, calm):
    """XPBD with many short steps. goals: (keys, points, 3), where the cut lies in every pose; caps: (keys, 2, 2, 3) the arm's two bones; part: points
    that hang on the hand, far: cm past the elbow; lo, hi: how far a point may leave the cut along its normal; keep: the share of a sharp bend that stays; when: from which to which step."""
    n, keys = len(x), len(goals)
    v, old, nor, gn = np.zeros_like(x), np.empty_like(x), np.empty_like(x), np.empty_like(x)
    goal, cap = np.empty_like(x), np.empty((2, 2, 3))
    i2 = 1.0 / (dt * dt)
    for s in range(steps):
        t = min(s / (steps * 0.94), 1.0) * (keys - 1)
        k0 = min(int(t), keys - 2)
        f1 = t - k0
        for i in range(n):
            for c in range(3):
                goal[i, c] = goals[k0, i, c] * (1 - f1) + goals[k0 + 1, i, c] * f1
        for p in range(2):
            for q in range(2):
                for c in range(3):
                    cap[p, q, c] = caps[k0, p, q, c] * (1 - f1) + caps[k0 + 1, p, q, c] * f1
        _normals(x, near, nor)
        _normals(goal, near, gn)
        d = max(0.0, 1.0 - drag * dt)
        for i in range(n):
            for c in range(3):
                old[i, c] = x[i, c]
                v[i, c] *= d
            if im[i] > 0:
                v[i, 1] -= g * dt
            speed = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2)
            f = dt if speed < calm else dt * calm / speed
            for c in range(3):
                x[i, c] += v[i, c] * f
        m = len(e)
        for r in range(m):
            q = r if s % 2 == 0 else m - 1 - r
            i, j = e[q, 0], e[q, 1]
            w = im[i] + im[j]
            if w == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            la = -(L - rest[q]) / (w + i2 / ke[q]) / L
            x[i, 0] += im[i] * la * dx
            x[i, 1] += im[i] * la * dy
            x[i, 2] += im[i] * la * dz
            x[j, 0] -= im[j] * la * dx
            x[j, 1] -= im[j] * la * dy
            x[j, 2] -= im[j] * la * dz
        m = len(b)
        fix = keep * dt / max((when[1] - when[0]) * dt, 1e-9) if when[0] <= s < when[1] else 0.0
        for r in range(m):
            q = r if s % 2 == 0 else m - 1 - r
            i, j, k = b[q, 0], b[q, 1], b[q, 2]
            wa, wc = bw[q, 0], bw[q, 1]
            wb = -wa - wc
            S = im[i] * wa * wa + im[j] * wb * wb + im[k] * wc * wc
            if S == 0:
                continue
            a = arch[q] * out[j]
            c0 = wa * x[i, 0] + wb * x[j, 0] + wc * x[k, 0] - a * nor[j, 0] - flat[q, 0]
            c1 = wa * x[i, 1] + wb * x[j, 1] + wc * x[k, 1] - a * nor[j, 1] - flat[q, 1]
            c2 = wa * x[i, 2] + wb * x[j, 2] + wc * x[k, 2] - a * nor[j, 2] - flat[q, 2]
            much = math.sqrt(c0 * c0 + c1 * c1 + c2 * c2)
            if fix > 0 and much > give:                              # a sharp bend stays in part
                more = (c0 * nor[j, 0] + c1 * nor[j, 1] + c2 * nor[j, 2]) * out[j]
                arch[q] += more * fix * (1 - give / much)
            soft = i2 / kb[q] * (1.0 + (much / give) ** 2)
            la = -1.0 / (S + soft)
            c0, c1, c2 = c0 * la, c1 * la, c2 * la
            x[i, 0] += im[i] * wa * c0
            x[i, 1] += im[i] * wa * c1
            x[i, 2] += im[i] * wa * c2
            x[j, 0] += im[j] * wb * c0
            x[j, 1] += im[j] * wb * c1
            x[j, 2] += im[j] * wb * c2
            x[k, 0] += im[k] * wc * c0
            x[k, 1] += im[k] * wc * c1
            x[k, 2] += im[k] * wc * c2
        # the plane in which upper arm and forearm meet in the crook: neither goes through it
        ux, uy, uz = cap[0, 1, 0] - cap[0, 0, 0], cap[0, 1, 1] - cap[0, 0, 1], cap[0, 1, 2] - cap[0, 0, 2]
        wx, wy, wz = cap[1, 1, 0] - cap[1, 0, 0], cap[1, 1, 1] - cap[1, 0, 1], cap[1, 1, 2] - cap[1, 0, 2]
        lu, lw = math.sqrt(ux * ux + uy * uy + uz * uz) + 1e-9, math.sqrt(wx * wx + wy * wy + wz * wz) + 1e-9
        px, py, pz = ux / lu + wx / lw, uy / lu + wy / lw, uz / lu + wz / lw
        lp = math.sqrt(px * px + py * py + pz * pz) + 1e-9
        px, py, pz = px / lp, py / lp, pz / lp
        # the sleeve's end may slide along the forearm as a whole
        sx, count = 0.0, 0
        for i in range(n):
            if part[i] > 0.99:
                sx += ((x[i, 0] - goal[i, 0]) * wx + (x[i, 1] - goal[i, 1]) * wy + (x[i, 2] - goal[i, 2]) * wz) / lw
                count += 1
        sx = sx / max(count, 1) * slide * (1.0 if s < 0.72 * steps else max(0.0, 1 - (s / steps - 0.72) / 0.12))
        for i in range(n):
            if im[i] == 0:
                for c in range(3):
                    x[i, c] = goal[i, c]
                continue
            gx, gy, gz = goal[i, 0], goal[i, 1], goal[i, 2]
            stiff = kt[i]
            if part[i] > 0:
                gx, gy, gz = gx + sx * wx / lw * part[i], gy + sx * wy / lw * part[i], gz + sx * wz / lw * part[i]
                stiff = kt[i] + 4000.0 * part[i]
            a = im[i] / (im[i] + i2 / stiff)
            x[i, 0] += a * (gx - x[i, 0])
            x[i, 1] += a * (gy - x[i, 1])
            x[i, 2] += a * (gz - x[i, 2])
            h = ((x[i, 0] - gx) * gn[i, 0] + (x[i, 1] - gy) * gn[i, 1] + (x[i, 2] - gz) * gn[i, 2]) * out[i]
            h = (min(max(h, lo[i]), hi[i]) - h) * out[i]
            x[i, 0] += h * gn[i, 0]
            x[i, 1] += h * gn[i, 1]
            x[i, 2] += h * gn[i, 2]
            if rad[0, 0] == 0:
                for c in range(3):
                    v[i, c] = (x[i, c] - old[i, c]) / dt
                continue
            for p in range(2):                                       # the arm inside
                ax, ay, az = cap[p, 0, 0], cap[p, 0, 1], cap[p, 0, 2]
                bx, by, bz = cap[p, 1, 0] - ax, cap[p, 1, 1] - ay, cap[p, 1, 2] - az
                f = ((x[i, 0] - ax) * bx + (x[i, 1] - ay) * by + (x[i, 2] - az) * bz) / (bx * bx + by * by + bz * bz)
                f = min(max(f, 0.0), 1.0)
                dx, dy, dz = x[i, 0] - ax - f * bx, x[i, 1] - ay - f * by, x[i, 2] - az - f * bz
                L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                R = rad[p, 0] * (1 - f) + rad[p, 1] * f
                if L < R:
                    for c, h in ((0, dx), (1, dy), (2, dz)):
                        x[i, c] += h / L * (R - L)
            h = (x[i, 0] - cap[0, 1, 0]) * px + (x[i, 1] - cap[0, 1, 1]) * py + (x[i, 2] - cap[0, 1, 2]) * pz
            if far[i] < -1.0 and h > -0.08:
                h = h + 0.08
            elif far[i] > 1.0 and h < 0.08:
                h = h - 0.08
            else:
                h = 0.0
            x[i, 0] -= h * px
            x[i, 1] -= h * py
            x[i, 2] -= h * pz
            for c in range(3):
                v[i, c] = (x[i, c] - old[i, c]) / dt
        if s % 7 == 0:                                               # friction on the arm is what takes the speed out
            for i in range(n):
                for c in range(3):
                    v[i, c] *= 0.96
    return x


def worn(P, N, s, flex, path, W=None, longer=(0.012, 0.035), bend=16.0, give=0.3, keep=0.6, pull=18.0, steps=4500, dt=1 / 1500, skin=(5.3, 4.9, 4.7, 3.3),
         seed=3, slide=1.0, g=250.0, loose=(-20, 13)):
    """P, N: the plain sleeve on the arm in pose `flex` (rows, columns running round, 3) and its normals; path: [(share of the time, degrees added to flex)];
    W: bone weights. Returns the sleeve after the arm went this way. Where it ends in another pose than it began in, the folds are carried
    back to the first one. longer: the ease, as a share, round and along; loose: where it lies, cm from the elbow."""
    R, C = P.shape[:2]
    n = np.arange(R * C).reshape(R, C)
    net = Net([np.c_[n, n[:, :1]]], [(n[:, -1:], n[:, 1:2])])
    _, (S, E, H) = arms(**flex)
    mirror = np.array([s, 1, 1])
    mid = P.mean(1)
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]
    at = np.linalg.norm(mid - E * mirror, axis=1).argmin()
    far = np.repeat((long - long[at])[:, None], C, 1)
    # where the cut lies in every pose
    q = P.reshape(-1, 3)
    W = arm_weights(q, s, flex) if W is None else W
    B0 = np.linalg.inv(blend(W, matrices(**flex)))
    bind = np.einsum("vij,vj->vi", B0[:, :3, :3], q) + B0[:, :3, 3]
    goals, caps = [], []
    for u in np.linspace(0, 1, 61):
        now = {k: flex.get(k, 0) + np.interp(u, [p[0] for p in path], [p[1].get(k, 0) for p in path]) for k in set(flex) | {k for p in path for k in p[1]}}
        B = blend(W, matrices(**now))
        goals.append(np.einsum("vij,vj->vi", B[:, :3, :3], bind) + B[:, :3, 3])
        _, (a, b, c) = arms(**now)
        caps.append([[a * mirror, b * mirror], [b * mirror, c * mirror]])
    last = B @ B0                                                    # from the first pose to the last one
    goals, caps = np.array(goals), np.array(caps, float)
    # lengths: the cut's own, and the ease a sleeve has
    d = q[net.E[:, 1]] - q[net.E[:, 0]]
    L = np.linalg.norm(d, axis=1)
    row = lambda i: np.asarray(i) // C
    down = np.abs(row(net.E[:, 1]) - row(net.E[:, 0])) * np.median(np.diff(long)) / L
    ease = ease_field(far.ravel()[net.E[:, 0]], loose)
    rest = L * (1 + ease * (longer[0] * (1 - np.clip(down, 0, 1) ** 2) + longer[1] * np.clip(down, 0, 1) ** 2))
    cell = np.median(L[~net.slant])
    ke = np.where(net.slant, 1.2e4, 6e4) * np.median(L) / L
    gn = N.reshape(-1, 3)
    nor = np.empty_like(q)
    _normals(q, net.near, nor)
    out = np.sign((nor * gn).sum(1))
    Bn = net.B
    d1, d2 = q[Bn[:, 0]] - q[Bn[:, 1]], q[Bn[:, 2]] - q[Bn[:, 1]]
    h1, h2 = np.linalg.norm(d1, axis=1), np.linalg.norm(d2, axis=1)
    arch = ((d1 / h1[:, None] + d2 / h2[:, None]) * gn[Bn[:, 1]]).sum(1)
    kb = np.where(net.askew, 0.5, 1.0) * bend
    a = np.linalg.norm(np.cross(np.roll(P, -1, 1)[1:] - P[:-1], P[1:] - np.roll(P, -1, 1)[:-1]), axis=-1) / 2 * 0.030
    mass = (np.r_[a[:1], a] + np.r_[a, a[-1:]]).ravel() / 2
    im = 1 / np.maximum(mass, 1e-5)
    im[:C] = 0
    hand = step((far.ravel() - far.max() + 2.0) / 1.5)
    rng = np.random.default_rng(seed)
    x = q + gn * (0.10 * noise((R, C), (4, 4), rng, round_=True)[:, :C] * ease_field(far, loose)).reshape(-1, 1)
    kt = np.full(len(q), pull * cell ** 2)
    x = _move(x, im, net.E, rest, ke, Bn, np.stack([1 / h1, 1 / h2], 1), kb, arch.copy(), np.zeros((len(Bn), 3)), net.near, out, goals, caps,
              np.array([[skin[0], skin[1]], [skin[2], skin[3]]]), kt, np.full(len(q), -9.0), np.full(len(q), 9.0), hand, far.ravel(), slide, steps, dt, 2.0, g, give / cell * cell, keep, np.array([0.35 * steps, 0.60 * steps]), 90.0)
    assert np.isfinite(x).all()
    x = np.linalg.solve(last[:, :3, :3], (x - last[:, :3, 3])[..., None])[..., 0]      # back to the first pose
    x[:C] = P[0]
    return x.reshape(P.shape)


def ease_field(far, loose):
    return step((far - loose[0]) / 7) * step((loose[1] - far) / 7)


# ---------------------------------------------------------------- the trunk
def sewn(J):
    """The trunk as one net: both halves, each of a strip in front, one at the side and one behind. Returns the net over new numbers, and the old number of each."""
    nf, ns = J.h.nf, J.h.ns
    strips, beyond = [], []
    for s in (1, -1):
        low, front, back = (np.asarray(J.g[s][k]) for k in ("low", "front", "back"))
        a, c = np.r_[low[:, :nf + 1], front[1:]], np.r_[low[:, nf + ns:], back[1:]]
        o = np.r_[np.asarray(J.g[-s]["low"])[:, nf + ns:], np.asarray(J.g[-s]["back"])[1:]]
        k = len(low)
        strips += [a, low[:, nf:nf + ns + 1], c]
        beyond += [(a[:, :1], np.r_[low[:, nf + 1:nf + 2], a[k:, -1:]]), (low[:, nf - 1:nf], low[:, nf + ns + 1:nf + ns + 2]),
                   (np.r_[low[:, nf + ns - 1:nf + ns], c[k:, :1]], o[:, -2:-1])]
    old = np.unique(np.concatenate([g.ravel() for g in strips]))
    new = np.full(J.count, -1)
    new[old] = np.arange(len(old))
    return Net([new[g] for g in strips], [(new[a], new[b]) for a, b in beyond]), old


def in_game(clip, frame=40, arms_=1.0):
    """The bones in a pose of the game, the hips where they are on the standing figure."""
    from gameview import pose_matrices
    from stand import BONES, INV
    m = pose_matrices(clip, frame)
    M = np.array([m.get(b, np.eye(4)) @ i for b, i in zip(BONES, INV)])
    return np.linalg.inv(M[BONES.index("body_root")]) @ M


def worn_trunk(J, X, way, held, room, W, longer, flex, bend=30.0, stiff=None, give=0.12, keep=0.6, pull=12.0, steps=5000, dt=1 / 1500, seed=5, g=200.0, soft=0.9):
    """X: the points of the jacket laid on the figure; way: [(share of the time, bone matrices)]; held: 0..1 for every point, how firmly it stays in its place;
    room: (lo, hi) for every point, how far it may leave the cut; longer: (round, along), the ease as a share, for every point;
    soft: cm over which the folds are evened out. Returns X with the trunk's folds."""
    net, old = sewn(J)
    q, W, held, lo, hi, a, b = X[old], W[old], held[old], room[0][old], room[1][old], longer[0][old], longer[1][old]
    B0 = np.linalg.inv(blend(W, matrices(**flex)))
    bind = np.einsum("vij,vj->vi", B0[:, :3, :3], q) + B0[:, :3, 3]
    times, goals = np.array([w[0] for w in way]), []
    for u in np.linspace(0, 1, 61):
        k = min(max(np.searchsorted(times, u) - 1, 0), len(way) - 2)
        f = np.clip((u - times[k]) / (times[k + 1] - times[k]), 0, 1)
        B = blend(W, way[k][1] * (1 - f) + way[k + 1][1] * f)
        goals.append(np.einsum("vij,vj->vi", B[:, :3, :3], bind) + B[:, :3, 3])
    last, goals = B @ B0, np.array(goals)
    d = q[net.E[:, 1]] - q[net.E[:, 0]]
    L = np.linalg.norm(d, axis=1)
    i = net.E[:, 0]
    steep = (d[:, 1] / L) ** 2
    rest = L * (1 + a[i] * (1 - steep) + b[i] * steep)
    cell = np.median(L[~net.slant])
    ke = np.where(net.slant, 1.2e4, 6e4) * np.median(L) / L
    nor = np.empty_like(q)
    _normals(q, net.near, nor)
    away = q * [1, 0, 1] - [0, 0, -3.0]
    out = np.sign((nor * away).sum(1))
    out[out == 0] = 1
    Bn = net.B
    d1, d2 = q[Bn[:, 0]] - q[Bn[:, 1]], q[Bn[:, 2]] - q[Bn[:, 1]]
    h1, h2 = np.linalg.norm(d1, axis=1), np.linalg.norm(d2, axis=1)
    turn = d1 / h1[:, None] + d2 / h2[:, None]
    gn = nor * out[:, None]
    arch = (turn * gn[Bn[:, 1]]).sum(1)
    flat = turn - arch[:, None] * gn[Bn[:, 1]]
    kb = np.where(net.askew, 0.5, 1.0) * bend * (1 if stiff is None else stiff[old][Bn[:, 1]])
    mass = np.zeros(len(q))
    for g_ in net.grids:
        p = q[g_]
        m = np.linalg.norm(np.cross(p[1:, 1:] - p[:-1, :-1], p[1:, :-1] - p[:-1, 1:]), axis=-1) / 2 * 0.030 / 4
        for k in (g_[:-1, :-1], g_[1:, :-1], g_[:-1, 1:], g_[1:, 1:]):
            np.add.at(mass, k.ravel(), m.ravel())
    im = 1 / np.maximum(mass, 1e-5)
    im[held > 0.999] = 0
    kt = (pull + 4000.0 * held ** 2) * cell ** 2
    rng = np.random.default_rng(seed)
    x = q + gn * (rng.standard_normal(len(q)) * 0.02 * (1 - held))[:, None]
    x = _move(x, im, net.E, rest, ke, Bn, np.stack([1 / h1, 1 / h2], 1), kb, arch.copy(), flat, net.near, out, goals, np.zeros((61, 2, 2, 3)), np.zeros((2, 2)),
              kt, lo, hi, np.zeros(len(q)), np.zeros(len(q)), 0.0, steps, dt, 2.0, g, give, keep, np.array([0.30 * steps, 0.70 * steps]), 90.0)
    assert np.isfinite(x).all()
    x = np.linalg.solve(last[:, :3, :3], (x - last[:, :3, 3])[..., None])[..., 0]
    d = x - q                                                        # broad forms only: a pressed jacket has no crease a finger wide
    for _ in range(int(round(soft ** 2 / (0.25 * cell ** 2)))):
        d += 0.5 * (d[net.near].mean(1) - d) * (1 - held[:, None])
    x = q + d
    h = (d * gn).sum(1)
    print("  trunk worn: folds %.2f to %.2f cm, spread %.2f" % (h.min(), h.max(), h.std()))
    out_ = X.copy()
    out_[old] = x
    return out_
