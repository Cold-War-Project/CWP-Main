"""Bone weights for what is sewn on the cloth: pockets, flaps, buttons, the collar's foot.

Weights taken over from the cloth below are not enough where it bends: the cloth's triangles stay flat between their corners, while
a point between them that is moved by mixed weights takes a short cut. A pocket flap then sinks into the coat when a leg is raised.
So the weights are solved for: in every pose of the game the point shall lie where the triangle under it is, at its height above it.
That holds on the other builds too, as long as both have their rows and columns at the same places. (From the officers' tunics.)
"""
import numpy as np
from scipy.optimize import nnls

ALONG = 0.35                                                         # how much a shift along the cloth counts against one away from it
SELDOM = {"sack_idle": 0.15}                                         # a labourer bent under a sack: counted in full it outweighs all other poses


def poses(frame=40, stand=True):
    """What every bone does in each pose of the game, starting from the standing figure, else from the bind pose: (pose, bone, 4, 4), and
    how much each pose counts."""
    from gameview import pose_matrices
    from poke import clips
    from stand import BONES, INV, matrices
    from suit_drape import FLEX
    start = np.asarray(INV) @ np.linalg.inv(matrices(**FLEX)) if stand else np.asarray(INV)
    out, much = [], []
    for clip in clips():
        m = pose_matrices(clip, frame)
        out.append([m.get(b, np.eye(4)) @ i for b, i in zip(BONES, start)])
        much.append(SELDOM.get(clip, 1.0))
    return np.array(out), np.array(much)


def moved(A, W, p):
    """Points p with weights W in every pose: (pose, point, 3)."""
    q = np.einsum("kbij,vj->kvbi", A[:, :, :3], np.c_[p, np.ones(len(p))])
    return np.einsum("kvbi,vb->kvi", q, W)


def wanted(A, q, V, W, tri, share):
    """Where points q on the triangles `tri` (three corners for each point, `share` of each) of the mesh V belong in every pose, and
    which way is up from the cloth there."""
    corner = np.stack([moved(A, W[tri[:, i]], V[tri[:, i]]) for i in range(3)], 2)      # pose, point, corner, xyz
    flat = np.cross(corner[:, :, 1] - corner[:, :, 0], corner[:, :, 2] - corner[:, :, 0])
    n = flat / np.maximum(np.linalg.norm(flat, axis=-1, keepdims=True), 1e-9)
    c0 = V[tri]
    n0 = np.cross(c0[:, 1] - c0[:, 0], c0[:, 2] - c0[:, 0])
    n0 /= np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-9)
    foot = (c0 * share[..., None]).sum(1)
    high = ((q - foot) * n0).sum(1)
    aside = q - foot - high[:, None] * n0                            # past the cloth's edge a point keeps its distance from it
    goal = (corner * share[None, ..., None]).sum(2) + high[None, :, None] * n
    e0, e1 = c0[:, 1] - c0[:, 0], c0[:, 2] - c0[:, 0]
    st = np.stack([np.linalg.lstsq(np.stack([a, b], 1), d, rcond=None)[0] for a, b, d in zip(e0, e1, aside)])
    return goal + (corner[:, :, 1] - corner[:, :, 0]) * st[None, :, :1] + (corner[:, :, 2] - corner[:, :, 0]) * st[None, :, 1:], n


def glued(A, much, q, V, W, tri, share):
    """Weights (point, bone; four bones at most) for points q on the triangles `tri` of the mesh V."""
    goal, n = wanted(A, q, V, W, tri, share)
    plain, much = (W[tri] * share[..., None]).sum(1), np.sqrt(much / much.sum())
    out = np.zeros_like(plain)
    for v in range(len(tri)):
        bones = np.nonzero(W[tri[v]].max(0) > 0.01)[0]
        for few in (False, True):
            if few:                                                  # once more with the four that count
                bones = bones[np.argsort(-w)[:4]]
            d = (np.einsum("kbij,j->kbi", A[:, bones, :3], np.r_[q[v], 1]) - goal[:, v, None]) * much[:, None, None]      # pose, bone, xyz
            up = np.einsum("kbi,ki->kb", d, n[:, v])
            S = (1 - ALONG ** 2) * up.T @ up + ALONG ** 2 * np.einsum("kbi,kci->bc", d, d) + 0.02 * np.eye(len(bones)) + 1e4
            L = np.linalg.cholesky(S)
            w = nnls(L.T, np.linalg.solve(L, 0.02 * plain[v, bones] + 1e4))[0]
        out[v, bones] = w / w.sum()
    return out


def sunk(A, q, V, W, tri, share, w):
    """How far (cm) points with weights w lie below their place, for every pose: (pose, point)."""
    goal, n = wanted(A, q, V, W, tri, share)
    return -((moved(A, w, q) - goal) * n).sum(-1)
