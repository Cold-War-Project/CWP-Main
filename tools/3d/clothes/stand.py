"""The figure the suit is cut on: the game's body standing with its arms down, and the way back to the bind pose.

Portraits nearly always show hanging or bent arms, while the files hold the body with its arms spread at
45 degrees. So everything is modelled on the standing figure and taken back to the bind pose at the end
through its own bone weights: in the game the cloth then looks as it was modelled.
"""
import math

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from body import ROOT
from gameview import BODY, HEAD, inverse_bind, pose_matrices

BONES = BODY.bones
NB = len(BONES)
INV = inverse_bind(BODY.skeleton)
REST = {b: np.linalg.inv(m) for b, m in zip(BONES, INV)}
HEAD_AT = REST["bn_sp_thoracic"][:3, 3]
JOINT = {k: REST["bn_l_" + k][:3, 3] for k in ("clavicle", "shoulder", "elbow", "wrist")}
MIRROR = np.diag([-1.0, 1, 1, 1])


def about(r, a, b):
    """Turn by r about a, then carry a to b."""
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r.as_matrix(), np.asarray(b) - r.apply(a)
    return m


def _mean(bone, clips=("idle1_1", "idle3_1", "emotions_idleHappy")):
    q = []
    for clip in clips:
        m = pose_matrices(clip, 0)
        for s in "lr":
            b = bone.replace("_l_", "_%s_" % s)
            d = REST["bn_sp_thoracic"] @ np.linalg.inv(m["bn_sp_thoracic"]) @ m[b] @ np.linalg.inv(REST[b])
            r = Rot.from_matrix(d[:3, :3]).as_rotvec()
            q.append(Rot.from_rotvec(r if s == "l" else r * [1, -1, -1]))
    return Rot.concatenate(q).mean()


_R = None


def arms(flex=0.0, inward=0.0, twist=0.0):
    """Bone matrices (bind -> standing) of the left arm. flex, inward, twist: degrees added at the elbow."""
    global _R
    if _R is None:
        _R = [_mean("bn_l_" + k) for k in ("deltoid", "shoulder", "elbow", "wrist")]
    rd, rs, re, rw = _R
    S, E, W = JOINT["shoulder"], JOINT["elbow"], JOINT["wrist"]
    more = Rot.from_euler("z", -inward, degrees=True) * Rot.from_euler("x", flex, degrees=True)
    re, rw = more * re, more * rw
    E2 = rd.apply(E - S) + S
    W2 = re.apply(W - E) + E2
    axis = (W2 - E2) / np.linalg.norm(W2 - E2)
    tw = Rot.from_rotvec(axis * math.radians(twist))
    return dict(shoulder=about(rs, S, S), deltoid=about(rd, S, S), elbow=about(re, E, E2), forearm=about(tw * re, E, E2),
                sleeve=about(re, E, E2), wrist=about(tw * rw, W, W2)), (S, E2, W2)


def matrices(**k):
    """All 69 bones, both arms."""
    arm, _ = arms(**k)
    out = np.tile(np.eye(4), (NB, 1, 1))
    for i, b in enumerate(BONES):
        s = b.split("_")
        if len(s) > 2 and s[1] in ("l", "r"):
            m = arm.get(s[2], arm["wrist"] if s[2] in ("fi", "prop") else None)
            if m is not None:
                out[i] = m if s[1] == "l" else MIRROR @ m @ MIRROR
    return out


def full(ix, w):
    """Dense weights, one column a bone."""
    W = np.zeros((len(ix), NB))
    for k in range(4):
        np.add.at(W, (np.arange(len(ix)), np.clip(ix[:, k], 0, None)), np.where(ix[:, k] < 0, 0, w[:, k]))
    return W / W.sum(1, keepdims=True)


BODY_W = full(BODY.ix, BODY.w)


def blend(W, M):
    return np.einsum("vb,bij->vij", W, M)


def posed(p, W, M):
    B = blend(W, M)
    return np.einsum("vij,vj->vi", B[:, :3, :3], p) + B[:, :3, 3]


def unposed(p, W, M):
    B = np.linalg.inv(blend(W, M))
    return np.einsum("vij,vj->vi", B[:, :3, :3], p) + B[:, :3, 3]


def figure(**k):
    """Body and head standing: (vertices, triangles) of each."""
    return (posed(BODY.p, BODY_W, matrices(**k)), BODY.tri), (HEAD.p + HEAD_AT, HEAD.tri)


# ---------------------------------------------------------------- bone weights for cloth
def step(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


SPINE_Y = np.array([90.0, 98, 104, 109, 113, 118, 124])
SPINE = np.array([(1, 0, 0), (0.84, 0.15, 0.01), (0.58, 0.37, 0.05), (0.32, 0.52, 0.16), (0.14, 0.44, 0.42), (0.03, 0.16, 0.81), (0, 0.02, 0.98)])


def torso_weights(p, clavicle=0.85, legs=1.0):
    """Smooth weights for cloth on the trunk (standing or bind pose: the trunk is the same)."""
    p = np.asarray(p, float)
    x, y, z = p.T
    W = np.zeros((len(p), NB))
    r, l, t = (np.interp(y, SPINE_Y, SPINE[:, i]) for i in range(3))
    k = r + l + t
    c = clavicle * step((y - 130) / 11) * step((np.abs(x) - 4.5) / 8.5)
    b = step((z + 7) / 10)                                           # the seat goes with the legs, the front only at the thighs
    g = legs * (0.85 * b * step((99 - y) / 17) + 0.60 * (1 - b) * step((89 - y) / 17)) * step(np.abs(x) / 9 + 0.35)
    left = step(x / 8 + 0.5)
    W[:, BONES.index("body_root")] = r / k * (1 - g)
    W[:, BONES.index("bn_sp_lumbar")] = l / k
    W[:, BONES.index("bn_sp_thoracic")] = t / k * (1 - c)
    for s, f in (("l", left), ("r", 1 - left)):
        W[:, BONES.index("bn_%s_clavicle" % s)] = t / k * c * f
        W[:, BONES.index("bn_%s_hip" % s)] = r / k * g * f
    return W


def arm_weights(p, s=1, flex_pose=None):
    """Weights along the arm for cloth given in the standing pose; s = +1 left, -1 right."""
    _, (S, E, H) = arms(**(flex_pose or {}))
    p = np.asarray(p, float) * [s, 1, 1]
    u1, u2 = (E - S) / np.linalg.norm(E - S), (H - E) / np.linalg.norm(H - E)
    bis = u1 + u2
    bis /= np.linalg.norm(bis)
    d = (p - E) @ bis                                    # past the elbow, square to its bend
    e = step((d + 5.5) / 11)
    lo = np.clip((p - E) @ u2 / np.linalg.norm(H - E), 0, 1)
    W = np.zeros((len(p), NB))
    n = "bn_%s_" % ("l" if s > 0 else "r")
    f = 0.9 * np.clip(lo / 0.95, 0, 1)                               # as the arm itself: evenly down to the wrist
    W[:, BONES.index(n + "deltoid")] = 1 - e                         # the body has its whole upper arm on this one bone
    W[:, BONES.index(n + "elbow")] = e * (1 - f)
    W[:, BONES.index(n + "forearm")] = e * f
    return W
