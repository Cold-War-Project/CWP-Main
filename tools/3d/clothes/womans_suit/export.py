"""Writes the files the game loads. Women's jackets close right over left: the suit is cut and sewn like the man's, and turned over
here, so what the other steps call left ends up on her right. The texture layout stays, so nothing is baked twice. There are two
meshes, one with each blouse; they share the textures, and every cloth has an entity for both.
Step 5:  python3 export.py OUT_DIR
"""
import pickle
import re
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


BOTH = dict(collar=NAME, bow=NAME + "_bow")                          # blouse: name of its mesh


def renamed(text, name):
    """The common .asset for another mesh with the same textures."""
    return re.sub(NAME + r"(?!_(?:diffuse|normal|properties|masks)\.dds)", name, text)


if __name__ == "__main__":
    from gamemesh import only

    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    whole, pieces = (pickle.load(open(WORK + "/%s.pkl" % k, "rb")) for k in ("game", "pieces"))
    text = ""
    for which, name in BOTH.items():
        G = only(whole, pieces, which)
        pickle.dump(G, open(WORK + "/game_%s.pkl" % which, "wb"))      # for poke.py and flecks.py: which piece a point belongs to
        G = turned_over(G)
        write_mesh(out / (name + ".mesh"), name + "Shape", G, G["p"], G["n"], True)
        for s, (p, n) in G["shapes"].items():
            write_mesh(out / ("%s_bs_%s.mesh" % (name, s)), "%s_bs_%sShape" % (name, s), G, p, n, False)
        head, body = asset(G["shapes"]).split("\n", 1)
        text += (head.replace("One mesh, one entity for each cloth.", "Two meshes that share their textures, each with an entity for every cloth.") + "\n" if not text else "") + renamed(body, name)
        print("%s: %d points, %d triangles, %d body shapes, %d cloths" % (name, len(G["p"]), len(G["tri"]), len(G["shapes"]), len(CLOTHS)))
    (out / (NAME + ".asset")).write_text(text, encoding="utf-8-sig", newline="\n")
