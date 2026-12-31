"""Metal parts that coats and caps share."""
import numpy as np


def dome(centre, normal, r, thick, rings=13, spokes=33):
    """A pressed metal button: grid of (ring, spoke), arched, with a rim."""
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    a = np.cross([0, 1.0, 0], n)
    a /= np.linalg.norm(a)
    b, t = np.cross(n, a), np.linspace(0, 2 * np.pi, spokes)
    q = np.r_[np.linspace(0, 0.84, rings - 5), 0.90, 0.96, 1.0, 1.0, 0.96]
    h = np.r_[1 - 0.42 * np.linspace(0, 1, rings - 5) ** 2, 0.60, 0.55, 0.40, 0.15, -0.10] * thick
    return np.asarray(centre) + q[:, None, None] * r * (np.cos(t)[None, :, None] * a + np.sin(t)[None, :, None] * b) + h[:, None, None] * n


def star(centre, normal, up, r, thick, points=5, inner=0.40, rings=9, each=8):
    """A raised star with an edge from its middle to every tip: grid of (ring, spoke)."""
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    b = np.asarray(up, float) - n * (np.asarray(up, float) @ n)
    b /= np.linalg.norm(b)
    a = np.cross(b, n)
    k = 2 * points
    turn = np.arange(k + 1) * np.pi / points
    c = np.stack([np.sin(turn), np.cos(turn)], 1) * np.where(np.arange(k + 1) % 2 == 0, r, r * inner)[:, None]
    t = np.linspace(0, k, k * each + 1)
    c = np.stack([np.interp(t, np.arange(k + 1), c[:, i]) for i in (0, 1)], 1)
    q = np.r_[np.linspace(0, 1, rings - 1), 1.0]
    h = np.r_[1 - 0.72 * np.linspace(0, 1, rings - 1), 0.0] * thick
    return np.asarray(centre) + q[:, None, None] * (c[:, :1, None].transpose(1, 0, 2) * a + c[:, 1:, None].transpose(1, 0, 2) * b) + h[:, None, None] * n


def laid_as_seen(parts, pieces, names=("star", "order")):
    """Stars lie in the texture as one sees them from the front. Unrolled from a disc, one of their corners came to lie over its neighbour,
    and the enamel on it was a whirl."""
    for d, p in zip(parts, pieces):
        if p.name.startswith(names):
            b = np.array([0, 1.0, 0]) - p.disc * p.disc[1]
            b /= np.linalg.norm(b)
            q = np.stack([(d["P"] - p.P[0, 0]) @ np.cross(b, p.disc), (d["P"] - p.P[0, 0]) @ b], 1)
            e, f = q[d["tri"][:, 1]] - q[d["tri"][:, 0]], q[d["tri"][:, 2]] - q[d["tri"][:, 0]]
            q[:, 0] *= np.sign((e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum())      # not mirrored: as the common step has it
            d["flat"] = q - q.min(0)
    return parts
