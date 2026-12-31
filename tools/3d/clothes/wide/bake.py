"""The wide suit's textures: buttonhole and dart where its lapel and flap are, a slimmer body for the shading, calm elbows."""
from run import like

name, __name__ = __name__, "bake"                                    # the common file's last lines wait for what is added here
like(globals(), DART=((9.2, 119.0), (9.2, 105.5), (9.9, 90.3)), LAPEL_HOLE=((13.5, 131.9), (11.3, 132.4)),
     PLAIN=[((9.4, 79, -0.5), (11.3, 46, 1.6), 5.5, 4.5), ((-9.4, 79, -0.5), (-11.3, 46, 1.6), 5.5, 4.5), ((-4.5, 91, -1), (4.5, 91, -1), 7.2, 7.2),
            ((0, 96, -4), (0, 122, -4.2), 9.2, 9.6), ((0, 134, -1.5), (0, 156, -4.6), 5.6, 5.6), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)])
__name__ = name
_limbs, _Texels, _write = limbs, Texels, write


def Texels(G, pieces, size):
    """The relief is measured on the sleeves as they were made: gamemesh.py gives them other weights at the elbow afterwards."""
    return _Texels({**G, **G["made"]}, pieces, size)


def limbs(tx, fine=2.2, relief=1.6, held=0.65, close=0.8, deepest=0.24):
    """These sleeves have low folds, and the light draws them well by itself. By the common measure every shallow hollow was painted
    dark, whether it had an edge or not, and the whole round of the arm light but for the crook and the armpit: soft dark patches, like
    stains. Here the paint keeps to what bends more sharply than the cloth within 0.8 cm of it, the thin light line on a ridge and the
    crease beside it, and else only strengthens the light from above on the form. In the crook of a hanging arm every fold lies across
    the light, and painted in full it was a black bar. And no hollow takes away more than about a quarter: the few deepest stood out
    as dark spots.
    The cuffs are rings: shaded by their place on the texture they were light on one side of the ring's seam and dark on the other, a
    hard edge that only a white shirt had hidden. They keep their creases and what the sky and the sleeve do to them."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    from sleeves import place
    folds, on = _limbs(tx)
    for i, p in enumerate(tx.pieces):
        if p.name.startswith("sleeve"):
            m = tx.piece == i
            F = bends(*(np.concatenate([a[:, -31:-1], a, a[:, 1:31]], 1) for a in (p.P, p.n)))
            to_a_cm = [1 / np.median(np.linalg.norm(np.diff(p.P, axis=k), axis=-1)) for k in (0, 1)]      # rows and columns
            F[..., 1] = gaussian_filter(F[..., 0], [close * k for k in to_a_cm], mode=("nearest", "wrap"))
            at = [np.clip(x, 0, k - 1) for x, k in zip(tx.rc[m].T, F.shape)]
            f = np.stack([map_coordinates(F[..., c], at, order=1) for c in range(5)], 1)
            cm, angle, _, _ = place(tx.P[m], p.side)
            hem = smooth(42.5, 45.5, cm)                             # the turned hem bends and leans more than any fold: it would get a dark band above it
            f[:, 0] -= f[:, 1] * (1 - hem)
            crook = smooth(14, 19, cm) * smooth(33, 27, cm) * smooth(5, 50, angle) * smooth(180, 150, angle)
            f = f * [fine, 0, relief, relief, relief] * (1 - held * crook)[:, None] * np.c_[np.ones((len(f), 2)), np.tile(1 - 0.75 * hem, (3, 1)).T]
            low = f[:, 2:] @ unit(np.array([0, 0.80, -0.60]))
            dark = 0.243 * np.clip(-f[:, 0] / 0.8, 0, 1) + 0.42 * np.clip(-1.26 * low, 0, 0.8)      # what write() will take away for bend and slope
            less = deepest * np.tanh(dark / deepest) / np.maximum(dark, 1e-6)
            f[:, 0] = np.where(f[:, 0] < 0, np.maximum(f[:, 0], -0.8) * less, f[:, 0])
            f[:, 2:] *= np.where(low < 0, less, 1)[:, None]
            folds[m] = f
        elif p.name.startswith("cuff"):
            on |= tx.piece == i
    return folds, on


def sky(tx, ao, kept=0.25, armpit=(11.5, 15.0), least=(0.60, 0.66)):
    """Below the armpit the light that the sky cannot reach is painted by a quarter only: in the sleeves' own shallow hollows it made
    a soft dark patch each. And in the armpit itself never quite black: sleeve and trunk touch there on a hanging arm, whose own shadow
    is dark enough, and with a lifted hat the painted black was a hole."""
    from sleeves import place
    far, near = (a.copy() for a in ao)
    for i, p in enumerate(tx.pieces):
        m = tx.piece == i
        if p.name.startswith("sleeve"):
            much = 1 - (1 - kept) * smooth(*armpit, place(tx.P[m], p.side)[0])
            far[m], near[m] = 1 - (1 - far[m]) * much, 1 - (1 - near[m]) * much
        if p.name.startswith(("sleeve", "front", "back")):
            x, y, _ = np.abs(tx.P[m]).T
            top = (150, 140) if p.name.startswith("sleeve") else (133, 128)      # on the trunk only beside the armpit: further up lies the lapel's point with its shadow
            under = smooth(12, 15, x) * smooth(112, 118, y) * smooth(*top, y)
            far[m], near[m] = np.maximum(far[m], least[0] * under), np.maximum(near[m], least[1] * under)
    return far, near


def write(out, tx, P, N, n, ao, kind):
    _write(out, tx, P, N, n, sky(tx, ao), kind)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
