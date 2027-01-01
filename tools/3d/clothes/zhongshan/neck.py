"""Keeps the skin inside the tunic where the game's poses push it out: round the neck of a heavy man and of a child, and in front of a
heavy man's arms.

The head has neck bones of its own, which a garment cannot use: when it turns or leans, the muscle beside the neck rises out of the
shoulders and comes out in front of the collar. A heavy chest does the like before the armpit when the arms go behind the back. So on these
body shapes everything there, all layers alike, stands as far off as the worst of the game's poses needs. (From the officers' tunics.)
"""
import numpy as np
from scipy.spatial import cKDTree


def skins(shape, inside, frames=(0, 40)):
    """For every pose: (its name, what the body's bones do from the bind pose, the points of the skin there). And the triangles. inside: which
    points of the bind pose are meant."""
    from body import ROOT
    from gamefiles import read_mesh
    from gameview import BODY, HEAD, inverse_bind, pose_matrices
    from poke import SHRUNK, clips
    from stand import BONES, HEAD_AT, INV
    p = BODY.p + sum(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_%s.mesh" % k)[0].p - BODY.p for k in SHRUNK + ((shape,) if shape else ()))
    h = read_mesh(ROOT + "male_head/blendshapes/male_head_bs_%s_body.mesh" % shape)[0].p if shape in ("fat", "gaunt", "infant") else HEAD.p
    n, parts, tri = 0, [], []
    for m, q, lift in ((BODY, p, 0), (HEAD, h, HEAD_AT)):
        t = m.tri[inside(m.p + lift)[m.tri].all(1)]
        use, t = np.unique(t, return_inverse=True)
        w = np.where(m.ix < 0, 0, m.w)
        w = np.c_[w[:, :3], 1 - w[:, :3].sum(1)][use]
        parts.append((m.bones, inverse_bind(m.skeleton), np.c_[q[use], np.ones(len(use))], np.clip(m.ix, 0, None)[use], w))
        tri.append(t.reshape(-1, 3) + n)
        n += len(use)
    out = []
    for clip in clips():
        for f in frames:
            mats, S = pose_matrices(clip, f), []
            for bones, inv, q, ix, w in parts:
                M = np.array([mats.get(b, np.eye(4)) @ i for b, i in zip(bones, inv)])
                S.append(np.einsum("vk,vkij,vj->vi", w, M[ix], q)[:, :3])
            out.append((clip, np.array([mats.get(b, np.eye(4)) @ i for b, i in zip(BONES, INV)]), np.concatenate(S)))
    return out, np.concatenate(tri)


def off(G, shape, what, inside, outer, near, fade, room, most, wide):
    """Moves the points `near` off the skin on one body shape, by as much as the points `outer` need. fade: how much of that at each of them.
    Says how much was needed."""
    from gamemesh import above, unit
    P, n = G["shapes"][shape] if shape else (G["p"], G["n"])
    V, need, where = G["stand"], np.zeros(len(outer)), ""
    found, st = skins(shape, inside)
    for clip, A, S in found:
        q = np.einsum("vb,bij,vj->vi", G["W"][outer], A[:, :3], np.c_[P[outer], np.ones(len(outer))])
        m = unit(np.einsum("vb,bij,vj->vi", G["W"][outer], A[:, :3, :3], n[outer]))
        k = np.clip(room - above(q, m, (S, st)), 0, 2.4)
        if k.max() > need.max(initial=0):
            where = clip
        need = np.maximum(need, k)
    d, i = cKDTree(V[outer]).query(V[near], 60, distance_upper_bound=3 * wide)
    w = np.where(np.isfinite(d), np.exp(-(d / wide) ** 2), 0)
    i = np.minimum(i, len(outer) - 1)
    push = (w * np.minimum(need, most)[i]).max(1) * fade[near]       # the same for every layer at one place
    P[near] += unit((w[..., None] * n[outer][i]).sum(1) + 1e-9) * push[:, None]
    print("  the skin %s on %s: %d of %d points need room, most %.2f cm (%s); moved by up to %.2f" % (what, shape or "the plain build", (need > 0).sum(), len(outer), need.max(), where, push.max()))


def clear(G, shape, parts, room=0.15, most=1.2, wide=2.4, low=140.0):
    """Round the neck."""
    from gamemesh import unit
    name, V = np.array(G["names"])[G["piece"]].astype(str), G["stand"]
    near = (V[:, 1] > low) & (np.abs(V[:, 0]) < 16)
    way = V - [0, 0, -3.5]
    way[:, 1] = 0.35 * np.hypot(way[:, 0], way[:, 2])                # away from the neck, and up from the shoulders
    outer = np.where(near & (np.einsum("vi,vi->v", G["stand_n"], unit(way)) > 0.35) & np.any([np.char.startswith(name, k) for k in parts], 0))[0]
    off(G, shape, "round the neck", lambda p: (np.abs(p[:, 0]) < 17) & (p[:, 1] > 135) & (p[:, 1] < 153), outer, near, np.clip((V[:, 1] - low) / 2.5, 0, 1), room, most, wide)


def before_the_arms(G, shape, room=0.10, most=2.0, wide=3.0):
    """At the front of the armpits."""
    from gamemesh import step
    name, V = np.array(G["names"])[G["piece"]].astype(str), G["stand"]
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]
    fade = step((x - 7) / 5) * step((21 - x) / 3) * step((y - 114) / 6) * step((138 - y) / 5) * step((-3 - z) / 3)
    near = fade > 0
    outer = np.where(near & np.char.startswith(name, "front") & (G["stand_n"][:, 2] < -0.2))[0]
    off(G, shape, "before the arms", lambda p: (np.abs(np.abs(p[:, 0]) - 15) < 8) & (p[:, 1] > 114) & (p[:, 1] < 138) & (p[:, 2] < 0), outer, near, fade, room, most, wide)


def under_the_band(G, shape="", room=0.06, most=0.6, wide=1.2):
    """In the throat's opening: a man bent under a sack pushes his breast out below the band, over the front's edge."""
    from gamemesh import step
    band = np.array(G["names"])[G["piece"]].astype(str) == "band"
    fade = np.where(band, step(G["rc"][:, 0] / G["rc"][band, 0].max() / 0.7) * step((3.8 - np.abs(G["stand"][:, 0])) / 1.6), 0)      # not where the collar lies on it
    off(G, shape, "under the band", lambda p: (np.abs(p[:, 0]) < 9) & (p[:, 1] > 116) & (p[:, 1] < 146) & (p[:, 2] < -3), np.where(band & (G["stand_n"][:, 2] < -0.2))[0], band, fade, room, most, wide)
