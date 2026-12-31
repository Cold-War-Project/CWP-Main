"""The narrow suit's mesh: the fronts have a facing, slimmer sleeves and legs do with fewer triangles. The shirt front lies midway
between skin and jacket, and the pocket flaps close down to the jacket at their edges."""
import numpy as np
from scipy.ndimage import gaussian_filter

from run import like

like(globals(), FACING=(0, 9, 21), SLEEVE_TRIANGLES=1920, TROUSER_TRIANGLES=2310)
common = build


def build(d, parts):
    parts = dict(parts)
    for k in ("flap_l", "flap_r"):                                   # no further off at the corners than elsewhere
        P = parts[k]
        v, u = np.meshgrid(*(np.linspace(0, 1, n) for n in P.shape[:2]), indexing="ij")
        parts[k] = P - grid_normals(P, sign_out(P, spine(P))) * (0.10 * v ** 2 * abs(2 * u - 1) ** 3)[..., None]
    out = common(d, parts)
    between(out)
    for p in out:
        if p.name.startswith("flap"):
            foot(p, out)
    return out


def layers(pieces, names, step=2):
    """The pieces whose names start so as one set of triangles."""
    V, T, n = [], [], 0
    for p in pieces:
        if p.name.startswith(names):
            v, t = triangles_of(p, step)
            V, T, n = V + [v], T + [t + n], n + len(v)
    return np.concatenate(V), np.concatenate(T)


def between(pieces, most=0.5):
    """Lifts the hidden front of the shirt off the chest where the jacket leaves room: when an arm comes forward the skin beside the
    neck rises, and one looks at it past the collar."""
    from stand import matrices
    from suit_drape import FLEX, body_under
    p = next(q for q in pieces if q.name == "shirt_front")
    jacket, body = layers(pieces, ("front", "lapel", "collar", "shirt_collar")), body_under(matrices(**FLEX))[:2]
    for _ in range(2):
        P, m = p.P.reshape(-1, 3), p.n.reshape(-1, 3)
        up, down = cast(P, m, *jacket, 4.0), cast(P, -m, *body, 4.0)
        rise = np.where((up < 4) & (down < 4), np.clip((up - down) / 2, 0, most), 0)
        p.P = p.P + p.n * gaussian_filter(rise.reshape(p.P.shape[:2]), 6)[..., None]
        p.n = grid_normals(p.P, p.flip)


def foot(p, pieces, deep=0.30):
    """Draws the edge of a flap down into the jacket: else one sees the background between the two at the outline."""
    jacket = layers(pieces, ("front", "back"), 1)
    (r0, c0), (nr, nc) = (p.r0, p.c0), p.core
    inner = np.clip(np.arange(p.P.shape[0]), r0, r0 + nr - 1)[:, None], np.clip(np.arange(p.P.shape[1]), c0, c0 + nc - 1)[None]
    m = p.n[inner]                                                   # the way down is that of the cloth inside the edge
    ring = np.zeros(p.P.shape[:2], int)
    for k, a in ((1, 1), (2, 0)):
        ring[[a, -1 - a]], ring[:, [a, -1 - a]] = np.maximum(ring[[a, -1 - a]], k), np.maximum(ring[:, [a, -1 - a]], k)
    e = p.use & (ring == 2)
    far = cast(p.P[e] + m[e], -m[e], *jacket, 4.0)
    down = np.zeros(p.P.shape[:2])
    down[e] = np.where(far < 4, np.maximum(far - 1 + deep, 0), 0)
    p.P = np.where(p.use[..., None], p.P - m * down[..., None], p.P)
