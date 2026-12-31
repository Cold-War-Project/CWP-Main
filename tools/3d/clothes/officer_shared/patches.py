"""Blurs on a texture that keep to a piece's own patch. The common ones (texels.py) take in whatever lies beside it on the texture: along
seams, on boards and tabs, and between the two halves of the belt the painted light came out up to a fifth too light or too dark."""
import numpy as np
from scipy.ndimage import gaussian_filter


class Apart:
    """For Texels: each piece is smoothed by itself."""

    def patches(self):
        """Of each piece its texels, their places in a picture of its own, and that picture's size."""
        for i in range(len(self.pieces)):
            m = np.nonzero(self.piece == i)[0]
            if len(m):
                y, x = self.y[m] - self.y[m].min(), self.x[m] - self.x[m].min()
                yield m, (y, x), (y.max() + 1, x.max() + 1)

    def blur(self, a, sigma):
        out = np.zeros(a.shape, np.float32)
        for m, at, size in self.patches():
            im, w = np.zeros(size + a.shape[1:], np.float32), np.zeros(size, np.float32)
            im[at], w[at] = a[m], 1
            k = gaussian_filter(w, sigma, mode="constant")[at]
            out[m] = gaussian_filter(im, (sigma, sigma) + (0,) * (a.ndim - 1), mode="constant")[at] / k.reshape((-1,) + (1,) * (a.ndim - 1))
        return out

    def level(self, a, sigma):
        """The large form of `a` (n, 3) alone. At a border there is only one side to go by: a plain blur is off by half the turn of the
        surface there, and two pieces would meet at a seam in a step. So the slope is taken into account."""
        out = np.zeros(a.shape, np.float32)
        for m, at, size in self.patches():
            y, x = (c / sigma for c in at)
            def soft(v):
                im = np.zeros(size + v.shape[1:])
                im[at] = v
                return gaussian_filter(im, (sigma, sigma) + (0,) * (v.ndim - 1), mode="constant")[at]
            w, wx, wy = soft(np.ones(len(m))), soft(x), soft(y)
            xx, yy, xy = soft(x * x) - 2 * x * wx + x * x * w, soft(y * y) - 2 * y * wy + y * y * w, soft(x * y) - x * wy - y * wx + x * y * w
            wx, wy = wx - x * w, wy - y * w
            xx, yy = xx + 0.12 * w, yy + 0.12 * w                     # a narrow strip with turned edges says little about the slope across it
            b = soft(a[m])
            bx, by = soft(a[m] * x[:, None]) - x[:, None] * b, soft(a[m] * y[:, None]) - y[:, None] * b
            k = xx * yy - xy ** 2, xy * wy - wx * yy, wx * xy - xx * wy
            out[m] = (k[0][:, None] * b + k[1][:, None] * bx + k[2][:, None] * by) / (w * k[0] + wx * k[1] + wy * k[2])[:, None]
        return out


# the common step's wide blur, and what takes its place: for the exchanges in a garment's bake.py
RELIEF = ("    relief = tx.blur(N, 2.5 * px) - tx.blur(N, 55 * px)\n", "    relief = tx.blur(N, 2.5 * px) - tx.level(N, 55 * px)\n")
