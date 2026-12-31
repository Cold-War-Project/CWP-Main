"""Keeps the skin of the neck inside the collars of a heavy man.

The head has neck bones of its own, which a garment cannot use: when he turns or leans, the muscle beside his neck rises out of the
shoulders and comes out in front of the collar. So on that body shape everything round the neck, all layers alike, stands as far
off as the worst of the game's poses needs.
"""
import numpy as np
from scipy.spatial import cKDTree


def skins(shape, frames=(0, 40)):
    """For every pose: (its name, what the body's bones do from the bind pose, the points of the skin round the neck). And the triangles."""
    from body import ROOT
    from gamefiles import read_mesh
    from gameview import BODY, HEAD, inverse_bind, pose_matrices
    from poke import SHRUNK, clips
    from ride import LEFT_OUT
    from stand import BONES, HEAD_AT, INV
    p = BODY.p + sum(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_%s.mesh" % k)[0].p - BODY.p for k in SHRUNK + ((shape,) if shape else ()))
    h = read_mesh(ROOT + "male_head/blendshapes/male_head_bs_%s_body.mesh" % shape)[0].p if shape in ("fat", "gaunt", "infant") else HEAD.p
    n, parts = 0, []
    tri = []
    for m, q, lift in ((BODY, p, 0), (HEAD, h, HEAD_AT)):
        at = m.p + lift
        near = (np.abs(at[:, 0]) < 17) & (at[:, 1] > 135) & (at[:, 1] < 153)
        t = m.tri[near[m.tri].all(1)]
        use, t = np.unique(t, return_inverse=True)
        w = np.where(m.ix < 0, 0, m.w)
        w = np.c_[w[:, :3], 1 - w[:, :3].sum(1)][use]
        parts.append((m.bones, inverse_bind(m.skeleton), np.c_[q[use], np.ones(len(use))], np.clip(m.ix, 0, None)[use], w))
        tri.append(t.reshape(-1, 3) + n)
        n += len(use)
    out = []
    for clip in clips():
        if clip in LEFT_OUT:
            continue
        for f in frames:
            mats = pose_matrices(clip, f)
            S = []
            for bones, inv, q, ix, w in parts:
                M = np.array([mats.get(b, np.eye(4)) @ i for b, i in zip(bones, inv)])
                S.append(np.einsum("vk,vkij,vj->vi", w, M[ix], q)[:, :3])
            out.append((clip, np.array([mats.get(b, np.eye(4)) @ i for b, i in zip(BONES, INV)]), np.concatenate(S)))
    return out, np.concatenate(tri)


def clear(G, shape="fat", parts=("shirt_collar", "collar", "stand", "front", "back"), room=0.15, most=1.2, wide=2.4, low=140.0):
    """Moves the garment round the neck off the skin on one body shape. Says how much was needed."""
    from gamemesh import above, unit, vertex_normals
    name = np.array(G["names"])[G["piece"]].astype(str)
    V, N, tri = G["stand"], G["stand_n"], G["tri"]
    P, n = G["shapes"][shape]
    near = (V[:, 1] > low) & (np.abs(V[:, 0]) < 16)
    way = V - [0, 0, -3.5]
    way[:, 1] = 0.35 * np.hypot(way[:, 0], way[:, 2])                # away from the neck, and up from the shoulders
    out = np.where(near & (np.einsum("vi,vi->v", N, unit(way)) > 0.35) & np.any([np.char.startswith(name, k) for k in parts], 0))[0]
    need, where = np.zeros(len(out)), ""
    found, st = skins(shape)
    for clip, A, S in found:
        q = np.einsum("vb,bij,vj->vi", G["W"][out], A[:, :3], np.c_[P[out], np.ones(len(out))])
        m = unit(np.einsum("vb,bij,vj->vi", G["W"][out], A[:, :3, :3], n[out]))
        k = np.clip(room - above(q, m, (S, st)), 0, 2.4)
        if k.max() > need.max(initial=0):
            where = clip
        need = np.maximum(need, k)
    d, i = cKDTree(V[out]).query(V[near], 60, distance_upper_bound=3 * wide)
    w = np.where(np.isfinite(d), np.exp(-(d / wide) ** 2), 0)
    i = np.minimum(i, len(out) - 1)
    much = np.minimum(need, most)[i]
    push = (w * much).max(1)                                         # the same for every layer at one place
    to = unit((w[..., None] * n[out][i]).sum(1) + 1e-9)
    fade = np.clip((V[near][:, 1] - low) / 2.5, 0, 1)
    P[near] += to * (push * fade)[:, None]
    print("  the neck's skin on %s: %d of %d points need room, most %.2f cm (%s); moved by up to %.2f" % (shape, (need > 0).sum(), len(out), need.max(), where, (push * fade).max()))
    return need


def hidden(d, shaped):
    """Triangles of the skin round the neck that the garment hides on the standing figure of this build."""
    from gameview import pose_matrices
    from occlusion import cast
    P, skin = d.pose(shaped, pose_matrices("idle1_1", 0)), d.tri[:, 0] < sum(len(m.p) for m, _, _ in d.meshes[:2])
    n = np.zeros_like(P)
    f = np.cross(P[d.tri[:, 1]] - P[d.tri[:, 0]], P[d.tri[:, 2]] - P[d.tri[:, 0]])
    for i in range(3):
        np.add.at(n, d.tri[:, i], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    use = np.unique(d.tri[skin])
    use = use[(np.abs(P[use, 0]) < 18) & (P[use, 1] > 130) & (P[use, 1] < 160)]
    under = np.zeros(len(P), bool)
    under[use] = cast(P[use] + n[use] * 0.02, n[use], P, d.tri[~skin], 4.0) < 4.0
    return skin & under[d.tri].all(1)


def in_front(d, clip, shaped, away, frame=40):
    """Pixels of skin round the neck that come out from under the cloth, close by from three sides. d: poke.py's dressed figure, away: hidden()."""
    from gameview import camera, nodes, pose_matrices
    from scipy.ndimage import uniform_filter
    mats = pose_matrices(clip, frame)

    class C:
        m, dx = mats, 0.0
    d.nodes = nodes(C)
    P = d.pose(shaped, mats)
    n = 0
    for t in (0, 30, -30):
        i, _ = d.seen(P, t, camera("camera_body"), at=mats["bn_h_neck_1"][:3, 3], zoom=5.0, size=(400, 400))
        bad = (i >= 0) & away[np.maximum(i, 0)]
        n += int((bad & (uniform_filter(bad.astype(np.float32), 3) > 0.7)).sum())
    return n
