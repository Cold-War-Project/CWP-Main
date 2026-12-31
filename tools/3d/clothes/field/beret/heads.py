"""Head shapes for the preview and the fit check. The game's genes for the skull are bone animations added to the pose: a hat follows
them only as far as its bones do."""
import os
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent), str(HERE.parent.parent.parent)]

import gameview as gv
from body import world
from gameview import BODY, HEAD, ROOT

# the genes that reach the scalp; 0.5 = none. 0.2 to 0.8 is what nearly everybody has (gene ranges in common/ethnicities)
GENES = "head_height", "head_top_height", "head_top_width", "head_width", "head_profile", "forehead_angle", "forehead_height", "forehead_roundness", "forehead_width", "forehead_brow_height"


def file(gene):
    for name in ("male_head_%s.anim" % gene, "male_head_head_%s.anim" % gene):
        if os.path.exists(ROOT + "male_head/" + name):
            return ROOT + "male_head/" + name
    raise KeyError(gene)


def times(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0)
    bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def at(gene, v):
    """The gene's animation at v (0..1): move, turn, scale of every bone."""
    n, t, q, s = gv.animation(file(gene))
    x = v * (len(t) - 1)
    i = min(int(x), len(t) - 2)
    f = x - i
    q1 = q[i + 1] * np.where((q[i] * q[i + 1]).sum(-1, keepdims=True) < 0, -1, 1)
    q = q[i] * (1 - f) + q1 * f
    return n, t[i] * (1 - f) + t[i + 1] * f, q / np.linalg.norm(q, axis=-1, keepdims=True), s[i] * (1 - f) + s[i + 1] * f


def matrices(clip, frame, genes):
    """gameview.pose_matrices with head shapes."""
    m = gv.pose_matrices(clip, frame)
    if clip == "bind":
        path = ROOT + "male_head/male_head_bind_pose.anim"
    else:
        path = ROOT + "male_head/male_head_%s.anim" % clip
        path = path if os.path.exists(path) else ROOT + "male_head/male_head_idle1_1.anim"
    names, t, q, s = gv.animation(path)
    f = min(frame, len(t) - 1)
    T, Q, S = t[f].copy(), q[f].copy(), s[f].copy()
    for g, v in genes.items():
        n0, t0, q0, s0 = at(g, 0.5)
        n1, t1, q1, s1 = at(g, v)
        assert n1 == names and n0 == names
        T, Q, S = T + t1 - t0, times(Q, times(q0 * [-1, -1, -1, 1], q1)), S * s1 / s0
    idx, W = world(names, T[None], Q[None], S[None], gv.parents(HEAD.skeleton))
    root = m["bn_sp_thoracic"] @ np.linalg.inv(W[0, idx["head_root"]])
    out = dict(m)
    for n, i in idx.items():
        out[n] = root @ W[0, i]
    out["bn_h_l_clavicle"], out["bn_h_r_clavicle"] = m["bn_l_clavicle"], m["bn_r_clavicle"]
    return out


def bind(genes):
    """Bones of the head in the pose its mesh is drawn in, with head shapes."""
    names, t, q, s = gv.animation(ROOT + "male_head/male_head_bind_pose.anim")
    T, Q, S = t[0].copy(), q[0].copy(), s[0].copy()
    for g, v in genes.items():
        _, t0, q0, s0 = at(g, 0.5)
        _, t1, q1, s1 = at(g, v)
        T, Q, S = T + t1 - t0, times(Q, times(q0 * [-1, -1, -1, 1], q1)), S * s1 / s0
    idx, W = world(names, T[None], Q[None], S[None], gv.parents(HEAD.skeleton))
    return {n: W[0, i] for n, i in idx.items()}


# bones that hold still when the face moves
STILL = ["bn_h_" + b for b in ("head", "head_mid", "skull", "skull_l_side", "skull_r_side", "forehead_main", "forehead_mid", "forehead_l_side", "forehead_r_side", "midhead_l_side", "midhead_r_side")]
NAMES = [b.split(":")[-1] for b in HEAD.bones]
HOME = gv.inverse_bind(HEAD.skeleton)


def skinned(P, ix, w, bones, M):
    """Points moved by the bones they hang on."""
    T = np.array([M[b] @ HOME[NAMES.index(b)] for b in bones])
    w = np.where(ix < 0, 0, w)
    w = np.c_[w[:, :3], 1 - w[:, :3].sum(1)]
    T = np.einsum("vc,vcij->vij", w, T[np.maximum(ix, 0)])
    return np.einsum("vij,vj->vi", T[:, :3, :3], P) + T[:, :3, 3], T[:, :3, :3]


def some(count, low=0.2, high=0.8):
    """Head shapes to try things on: none, each gene alone at both ends, then mixtures of all."""
    out = [{}] + [{g: v} for g in GENES for v in (low, high)]
    rng = np.random.default_rng(7)
    while len(out) < count:
        out.append({g: float(np.clip(0.5 + rng.choice([-1, 1]) * abs(rng.normal(0, 0.15)), low, high)) for g in GENES})
    return out[:count]


def follow(P, spread):
    """Four bones for each point, chosen so that under every head shape it goes where the skin below it goes (evened out over `spread`
    cm). Only bones that hold still when the face moves."""
    p, t, top = HEAD.p, HEAD.tri, HEAD.p[:, 1].max()
    area = np.zeros(len(p))
    np.add.at(area, t.ravel(), np.repeat(np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) / 6, 3))
    use = (p[:, 1] > top - 14) & ~((np.abs(p[:, 0]) > 7.3) & (p[:, 1] < top - 9.0)) & ~((p[:, 1] < top - 10) & (p[:, 2] < 0))
    q = p[use]
    d = ((q[cKDTree(q).query(P)[1]][:, None] - q[None]) ** 2).sum(-1)
    k = area[use] * np.exp(-d / 2 / np.broadcast_to(spread, len(P))[:, None] ** 2)
    k /= k.sum(1, keepdims=True)
    A, D = [], []                                                    # what each bone does to the points, what the skin does
    for g in GENES:
        for v in (0.15, 0.85):
            M = bind({g: v})
            D.append(k @ (skinned(q, HEAD.ix[use], HEAD.w[use], NAMES, M)[0] - q))
            T = [M[b] @ HOME[NAMES.index(b)] for b in STILL]
            A.append(np.stack([P @ m[:3, :3].T + m[:3, 3] - P for m in T], -1))
    A, D = np.stack(A, 1).reshape(len(P), -1, len(STILL)), np.stack(D, 1).reshape(len(P), -1)
    ix, w, off = np.zeros((len(P), 4), int), np.zeros((len(P), 4)), np.zeros(len(P))
    for i, (a, d) in enumerate(zip(A, D)):
        a1, d1 = np.r_[a, np.full((1, len(STILL)), 30.0), 0.05 * np.eye(len(STILL))], np.r_[d, 30.0, np.zeros(len(STILL))]
        best = np.argsort(-nnls(a1, d1)[0])[:4]
        x = nnls(a1[:, best], d1)[0]
        ix[i], w[i] = [NAMES.index(STILL[b]) for b in best], x / x.sum()
        off[i] = np.abs(a[:, best] @ w[i] - d).max()
    return ix, w, off
