"""Writes the files the game loads. Women's jackets close right over left: the suit is cut and sewn like the man's, and turned over
here, so what the other steps call left ends up on her right. The texture layout stays, so nothing is baked twice.
Step 5:  python3 export.py OUT_DIR
"""
import pickle
import sys
from pathlib import Path

import numpy as np

from hers import hers

hers(globals(), main=False,
     NAME="cwp_female_suit_tailored_01", FOLDER="gfx/models/portraits/cwp_clothes/female_suit_tailored_01",
     CLOTHS=("navy", "charcoal", "grey_flannel", "bottle_green", "tweed", "wine"), VARIATION="cwp_womans_suit_%s")


def turned_over(G):
    """The mirror image of the finished mesh: points, normals, bones and the triangles' sense."""
    names = [b.name.split(":")[-1] for b in BODY.skeleton.c]
    swap = {"_l_": "_r_", "_r_": "_l_"}
    other = np.array([names.index(b[:2] + swap[b[2:5]] + b[5:]) if b[2:5] in swap else i for i, b in enumerate(names)] + [-1])
    flip = lambda a: a * [-1, 1, 1]
    return dict(G, p=flip(G["p"]), n=flip(G["n"]), tri=G["tri"][:, ::-1], ix=other[G["ix"]], shapes={s: (flip(p), flip(n)) for s, (p, n) in G["shapes"].items()})


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    G = turned_over(pickle.load(open(WORK + "/game.pkl", "rb")))
    write_mesh(out / (NAME + ".mesh"), NAME + "Shape", G, G["p"], G["n"], True)
    for s, (p, n) in G["shapes"].items():
        write_mesh(out / ("%s_bs_%s.mesh" % (NAME, s)), "%s_bs_%sShape" % (NAME, s), G, p, n, False)
    (out / (NAME + ".asset")).write_text(asset(G["shapes"]), encoding="utf-8-sig", newline="\n")
    print("%d points, %d triangles, %d body shapes, %d cloths" % (len(G["p"]), len(G["tri"]), len(G["shapes"]), len(CLOTHS)))
