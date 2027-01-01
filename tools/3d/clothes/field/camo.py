"""The camouflage prints, drawn by rule and not from any scan: which colour lies where on a tile of 54 cm that repeats without a seam.
    prints(name) -> (N, N, 3): share of the second, third and fourth colour; the first is the ground.

Every print is a sum of soft noise cut at a height. What tells one print from the other is the size of its spots in cm, how far they are
drawn out sideways, and what their edges are like: lobed for leaves, frayed for a brush, stepped for the Soviet print."""
import numpy as np

TILE = 54.0                                                          # cm
N = 512                                                              # texels of the finished tile
FINE = 2                                                             # drawn this much finer, then averaged: clean edges


class Drawing:
    def __init__(self, seed):
        self.n = N * FINE
        self.rng = np.random.default_rng(seed)
        self.k = np.fft.fftfreq(self.n, 1 / self.n)
        a = (np.arange(self.n) + 0.5) / self.n * TILE
        self.y, self.x = np.meshgrid(a, a, indexing="ij")

    def noise(self, sx, sy=None, lean=0.0):
        """Soft noise, mean 0, spread 1; sx, sy: size of its spots in cm, across and down; lean: turned by so many degrees."""
        sy = sx if sy is None else sy
        kx, ky = self.k[None] * 2 * np.pi / TILE, self.k[:, None] * 2 * np.pi / TILE
        c, s = np.cos(np.radians(lean)), np.sin(np.radians(lean))
        u, v = kx * c + ky * s, -kx * s + ky * c
        r2 = (u * sx) ** 2 + (v * sy) ** 2
        w = r2 * np.exp(-r2)                                          # a band, so that spots have a size instead of every size
        f = np.fft.ifft2(np.fft.fft2(self.rng.standard_normal((self.n, self.n))) * w).real
        return f / f.std()

    def bent(self, f, dx, dy):
        """The field with every point fetched from somewhere else (cm)."""
        q = TILE / self.n
        a, b = (self.y + dy) / q - 0.5, (self.x + dx) / q - 0.5
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        u, v = a - i, b - j
        g = lambda p, q: f[p % self.n, q % self.n]
        return (g(i, j) * (1 - v) + g(i, j + 1) * v) * (1 - u) + (g(i + 1, j) * (1 - v) + g(i + 1, j + 1) * v) * u

    def cut(self, f, share):
        """True on that share of the tile where f is highest."""
        return f > np.quantile(f, 1 - share)

    def done(self, *spots):
        """Later colours lie over earlier ones."""
        a = np.stack([s.astype(float) for s in spots] + [np.zeros((self.n, self.n))] * (3 - len(spots)), -1)
        return a.reshape(N, FINE, N, FINE, 3).mean((1, 3))


def leaf(seed=25, size=1.0, shares=(0.40, 0.33, 0.14)):
    """Four colours, 1948 on paper, 1967 in the field: lobed green and brown spots that grip into each other, black twigs over them."""
    d = Drawing(seed)
    s = size
    wx, wy = 1.1 * s * d.noise(2.6 * s), 1.1 * s * d.noise(2.6 * s)
    fray = lambda: 0.36 * d.noise(0.95 * s) + 0.17 * d.noise(0.45 * s)
    green = d.bent(d.noise(4.6 * s, 3.1 * s, 20) + fray(), wx, wy)
    brown = d.bent(d.noise(4.4 * s, 2.7 * s, -25) + fray(), wy, -wx)
    # a twig follows the line where a noise is nought; it swells, thins out and forks where two such lines meet
    line = d.bent(d.noise(3.4 * s, 2.3 * s, 12), 0.8 * wx, 0.8 * wy)
    slope = np.hypot(*np.gradient(line, TILE / d.n))
    usual = np.median(slope)
    off = np.abs(line) / np.maximum(slope, 0.55 * usual)              # cm from that line
    thick = s * (0.42 + 0.55 * d.noise(3.2 * s) + 0.24 * d.noise(0.9 * s) + 0.10 * d.noise(0.4 * s)) * np.clip(slope / usual / 0.8, 0.25, 1)
    return d.done(d.cut(green, shares[0]), d.cut(brown, shares[1]), d.cut(thick - off, shares[2]))


def woodland(seed=36):
    """The leaf print drawn 1.6 times as large, 1981 on; more black, and rougher edges."""
    return leaf(seed, 1.6, (0.42, 0.33, 0.17))


def strokes(d, long, thick, share, dry, wave, lean=0.0):
    """Brush strokes from side to side that taper at both ends; dry: how much the bristles show along their edges."""
    f = d.noise(long, thick, lean) + 0.35 * d.noise(long * 0.45, thick * 0.6, lean)
    f = f + dry * (0.6 * d.noise(long * 0.5, 0.13) + 0.4 * d.noise(long * 0.22, 0.09))
    return d.cut(d.bent(f, 0, wave), share)


def tiger(seed=8):
    """South-East Asia, 1960s: broad black stripes from side to side, slivers of green and brown between them."""
    d = Drawing(seed)
    wave = 0.75 * d.noise(6.5, 3.5) + 0.18 * d.noise(1.6, 1.2)
    return d.done(strokes(d, 5.5, 1.05, 0.44, 0.10, wave), strokes(d, 5.0, 0.80, 0.27, 0.10, wave), strokes(d, 6.0, 0.95, 0.36, 0.12, wave))


def lizard(seed=15):
    """France and Portugal, 1950s on: wide green and brown strokes of an almost dry brush."""
    d = Drawing(seed)
    wave = 1.0 * d.noise(9, 5) + 0.12 * d.noise(1.8, 1.4)
    return d.done(strokes(d, 8.0, 1.75, 0.45, 0.30, wave, 4), strokes(d, 7.5, 1.45, 0.38, 0.32, wave, -4))


def birch(seed=5):
    """Soviet, 1950s to 1980s: pale leaves with stepped edges on green."""
    d = Drawing(seed)
    f = d.bent(d.noise(1.9, 2.5, 15) + 0.45 * d.noise(0.95) + 0.25 * d.noise(5.5), 0.5 * d.noise(2), 0.5 * d.noise(2))
    step = 0.421875                                                   # cm: 128 steps to the tile
    q = int(round(step / TILE * d.n))
    f = np.kron(f[q // 2::q, q // 2::q], np.ones((q, q)))
    return d.done(d.cut(f, 0.37))


PRINTS = dict(leaf=leaf, woodland=woodland, tiger=tiger, lizard=lizard, birch=birch)
_drawn = {}


def prints(name):
    if name not in _drawn:
        _drawn[name] = PRINTS[name]()
    return _drawn[name]


if __name__ == "__main__":
    # a look at all of them: two tiles each way, a bar of 10 cm
    import sys
    from PIL import Image, ImageDraw
    COLOURS = dict(leaf=((.56, .58, .40), (.30, .38, .24), (.33, .25, .17), (.10, .11, .10)), woodland=((.62, .57, .43), (.27, .34, .22), (.32, .24, .17), (.10, .10, .10)),
                   tiger=((.55, .56, .40), (.31, .37, .24), (.40, .31, .20), (.09, .10, .09)), lizard=((.60, .60, .45), (.33, .40, .26), (.42, .28, .19), (0, 0, 0)),
                   birch=((.33, .38, .24), (.68, .67, .50), (0, 0, 0), (0, 0, 0)))
    ims = []
    for name in (sys.argv[2].split(",") if len(sys.argv) > 2 else PRINTS):
        m, c = prints(name), [np.array(v) ** 2.2 for v in COLOURS[name]]
        a = np.broadcast_to(c[0], (N, N, 3))
        for i in range(3):
            a = a + (c[i + 1] - a) * m[..., i:i + 1]
        im = Image.fromarray((np.tile(a, (2, 2, 1)) ** (1 / 2.2) * 255).astype(np.uint8)).resize((700, 700), Image.LANCZOS)
        ImageDraw.Draw(im).rectangle((10, 684, 10 + 700 / 10.8, 690), fill=(255, 255, 255))
        ims.append(im)
        print(name, np.round(m.mean((0, 1)), 3))
    out = Image.new("RGB", (len(ims) * 706 - 6, 700))
    for i, im in enumerate(ims):
        out.paste(im, (i * 706, 0))
    out.save(sys.argv[1])
