"""Head shapes for the preview and the fit check. The game's genes for the skull are bone animations added to the pose: a hat follows
them only as far as its bones do."""
import os
import sys
from pathlib import Path

import numpy as np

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
