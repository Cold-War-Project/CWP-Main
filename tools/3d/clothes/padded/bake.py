"""The padded suit's textures: dart and buttonhole where its flap and lapel are, and trousers with two pleats at the waistband."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from run import like

OPEN = dict(tie_blade=0.60, shirt_front=0.65)                        # how much of the sky's shade is left there
RING = dict(front_l=0.55, front_r=0.40)                              # and round the button on it
COARSE = 4                                                           # from this level of the mask on

if __name__ == "__main__":
    import bake                                                      # as a module, so that it finds the legwork() below
    bake.main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
else:
    like(globals(), DART=((9.4, 117.5), (9.7, 103.0), (10.2, 87.9)), LAPEL_HOLE=((12.0, 130.5), (9.9, 131.2)),
         PLAIN=[((9, 79, -0.5), (10.6, 46, 1.2), 6.0, 5.0), ((-9, 79, -0.5), (-10.6, 46, 1.2), 6.0, 5.0), ((-4.5, 91, -1), (4.5, 91, -1), 7.5, 7.5),
                ((0, 99, -3.0), (0, 122, -4.2), 7.8, 10.0), ((0, 134, -1.5), (0, 156, -4.6), 5.4, 5.6), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)])
    sewing, common, heaven = tailor, legwork, sky
    files, dds = dds, SimpleNamespace(**vars(dds))

    def save(path, img, fmt):
        """The common one. In the mask's small levels wool, shirt, tie and lining are mixed, and a thin edge seen from its side takes its colour from
        them: on dark cloth a portrait of 90 pixels had light specks down the fronts. There all is wool but what is wholly shirt or tie."""
        files.save(path, img, fmt)
        if not path.endswith("_masks.dds"):
            return
        raw, at, img = bytearray(Path(path).read_bytes()), 128, img / 255
        for level in range(int(np.log2(len(img))) + 1):
            h, w = img.shape[:2]
            size = max(h // 4, 1) * max(w // 4, 1) * 16
            if level >= COARSE:
                shirt, tie = (np.clip(img[..., k] / 0.4 - 1.5, 0, 1) for k in (2, 1))
                raw[at:at + size] = files.encode(np.stack([1 - shirt - tie, tie, shirt, 0 * tie], -1) * 255.0, "DXT5")
            at, img = at + size, (img[::2, ::2] + img[1::2, ::2] + img[::2, 1::2] + img[1::2, 1::2]) / 4 if h > 1 else img
        assert at == len(raw)
        Path(path).write_bytes(raw)

    dds.save = save

    def tailor(P, J):
        sewing(P, J)
        drape(P, P.sheet["back"])

    def drape(P, s, crease=0.16, hollow=0.12, above=0.14, deepest=0.26):
        """The back is seen in the shade, where no light draws its folds: they are painted, as the game's coats have them, a thin light line on each ridge
        and the crease beside it, a broad hollow darker and a slope lighter or darker by how it leans. deepest: what all of it takes away at most."""
        p = s.p
        Q, N = (np.where(np.isfinite(a), a, 0)[p.r0:] for a in (p.P, p.n))
        Pu, Pv = np.gradient(Q, axis=1), np.gradient(Q, axis=0)
        u, v = (np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 0.02) for a in (Pu, Pv))
        spread = lambda a, cm: gaussian_filter(a, (cm / np.median(v), cm / np.median(u), 0)[:a.ndim], mode="nearest")
        bend = lambda n: (np.gradient(n, axis=1) * Pu / u ** 2 + np.gradient(n, axis=0) * Pv / v ** 2).sum(-1)
        soft = [unit(spread(N, cm)) for cm in (0.35, 1.3, 5.0)]      # the last one is the body's own round
        fine = bend(soft[0])
        F = np.stack([fine - spread(fine, 0.8), bend(soft[1]) - bend(soft[2]), (soft[0] - soft[2]) @ unit(np.array([0, 0.80, 0.60]))], -1)
        F = on_grid(F, np.c_[np.clip(s.tx.rc[s.m, 0] - p.r0, 0, None), s.tx.rc[s.m, 1]])
        print("the back's folds: " + ", ".join("%s %s" % (k, np.round(np.percentile(a, (1, 5, 50, 95, 99)), 3)) for k, a in zip(("crease", "hollow", "slope"), F.T)))
        fine, wide, lean = np.tanh(F / [0.20, 0.12, 0.16]).T
        down = lambda a: np.clip(-a, 0, 1)
        dark = crease * down(fine) + hollow * down(wide) + above * down(lean)
        P.dark[s.m] += deepest * np.tanh(dark / deepest)
        P.lit[s.m] += 0.55 * (crease * down(-fine) ** 1.3 + 0.4 * hollow * down(-wide) + 0.6 * above * down(-lean))

    def sky(tx, ao):
        """On a stout build the fronts stand further apart than on the one that is painted: the shade beside the lapels then lies open on tie and
        shirt, a dark band on the one and as if soiled on the other. Both get a share of it only. So does the cloth round the buttons: under a belly
        it is pressed flat, and the ring of shade stood out on both sides of the lower one like the corners of an eye."""
        far, near = heaven(tx, ao)
        names = np.array([p.name for p in tx.pieces])[tx.piece]
        for front, button in (("front_l", "button_0"), ("front_r", "button_1")):
            m = names == front
            q = tx.P[m] - tx.P[names == button].mean(0)
            much = 1 - (1 - RING[front]) * smooth(1.9, 1.3, np.hypot(q[:, 0], q[:, 1]))
            far[m], near[m] = 1 - (1 - far[m]) * much, 1 - (1 - near[m]) * much
        for i, p in enumerate(tx.pieces):
            if p.name in OPEN:
                m = tx.piece == i
                far[m], near[m] = 1 - (1 - far[m]) * OPEN[p.name], 1 - (1 - near[m]) * OPEN[p.name] ** 0.5
        return far, near

    def legwork(P):
        """The common seams and creases; the pleat that leads into the crease is laid towards the pocket, and there is a second one behind it."""
        common(P)
        m = trousers.PANEL * trousers.FINE
        for tag in "lr":
            for n in ("front", "top"):
                s = P.sheet["trousers_%s_%s" % (n, tag)]
                y = s.p.P[..., 1]
                at = lambda h, c: float(np.interp(-h, -y[:, int(round(c))], np.arange(len(y))))
                for c, low, high in ((m, 80.0, 0.13), (1.42 * m, 85.0, 0.10)):
                    pts = np.c_[np.linspace(at(93.4, c), at(low, c), 60), np.full(60, float(c))]
                    r, k = np.round(pts).astype(int).T
                    on = np.nonzero(s.p.use[r, k])[0]
                    if len(on) < 2:
                        continue
                    d, u, side = s.line(pts[on[0]:on[-1] + 1])
                    f = np.where(side > 0, d, -d)
                    less = 1 - smooth(0, 93.4 - low, 93.4 - s.P[:, 1])
                    P.h[s.m] += high * less * smooth(-0.08, 0.08, f) * smooth(2.6, 0.2, np.clip(f, 0, None))
                    P.dark[s.m] += 0.35 * less * bump(np.minimum(f, 0), 0.22) * (f < 0.1)
