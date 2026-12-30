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
