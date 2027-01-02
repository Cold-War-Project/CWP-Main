"""Names of the double-breasted suit and its cloths, and a last look at what goes into the files."""
import numpy as np

from garment import common

common(globals(), NAME="cwp_male_suit_double_01", FOLDER="gfx/models/portraits/cwp_clothes/male_suit_double_01",
       CLOTHS=("navy", "navy_stripe", "charcoal", "mid_grey", "brown", "glen_check"), VARIATION="cwp_suit_double_%s",
       lines=[('if __name__ == "__main__":\n', "def main():\n")])
shortest = [np.inf, np.inf]


def tangents(p, n, uv, tri, common=tangents):                        # noqa: F821
    """As the common file has them, for the mesh and for every body shape. A normal or tangent without length is NaN in the game's shader, and our own
    renderer does not show it: no file is written with one."""
    ta = common(p, n, uv, tri)
    for i, (name, a) in enumerate((("normal", n), ("tangent", ta[:, :3]))):
        long = np.linalg.norm(a, axis=1)
        bad = np.flatnonzero(~(np.abs(long - 1) < 0.01))             # (NaN is not near 1 either)
        if len(bad):
            raise SystemExit("%d points have a %s that is not 1 long: %s" % (len(bad), name, bad[:20].tolist()))
        shortest[i] = min(shortest[i], long.min())
    if not (np.isfinite(p).all() and np.isfinite(uv).all()):
        raise SystemExit("a point has no place")
    return ta


if __name__ == "__main__":
    main()                                                           # noqa: F821
    print("the shortest normal is %.5f long, the shortest tangent %.5f" % tuple(shortest))
