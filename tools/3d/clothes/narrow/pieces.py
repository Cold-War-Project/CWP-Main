"""The narrow suit's pieces: its low pocket flaps lie as close at the corners as elsewhere, and the front of its shirt midway between skin
and jacket."""
import numpy as np
from scipy.ndimage import gaussian_filter

from run import like

like(globals(), FLAP_LINES=(0.0, 0.26, 0.66, 0.93))
common = build


def build(d, parts):
    parts = dict(parts)
    for k in ("flap_l", "flap_r"):                                   # no further off at the corners than elsewhere
        P = parts[k]
        v, u = np.meshgrid(*(np.linspace(0, 1, n) for n in P.shape[:2]), indexing="ij")
        parts[k] = P - grid_normals(P, sign_out(P, spine(P))) * (0.10 * v ** 2 * abs(2 * u - 1) ** 3)[..., None]
    out = common(d, parts)
    between(out)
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
