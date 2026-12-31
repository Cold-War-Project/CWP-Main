"""The files of the western officer's tunic. Its mesh is written twice: once whole, for the cloths that wear coloured tabs on the collar,
and once without those. Both use the same textures. Step 5:  python3 run.py officer_west export OUT_DIR"""
import pickle
import sys
from pathlib import Path

import numpy as np

from run import like

like(globals(), NAME="cwp_male_officer_tunic_west_01", FOLDER="gfx/models/portraits/cwp_clothes/male_officer_tunic_west_01",
     CLOTHS=("army_green", "olive_drab", "khaki", "tropical", "stone", "air_force", "navy", "white"), VARIATION="cwp_officer_west_%s")
TABS = "_tabs"                                                       # the second mesh, and the end of the names of what wears it
WITH_TABS = "khaki", "tropical"
one_asset = asset                                                    # noqa: F821


def without(G, *names):
    """The mesh without some of its pieces."""
    keep = ~np.isin(G["piece"], [G["names"].index(k) for k in names])
    at = np.cumsum(keep) - 1
    out = {k: G[k][keep] for k in ("p", "n", "uv", "uv1", "ix", "w")}
    return dict(out, tri=at[G["tri"][keep[G["tri"]].all(1)]], shapes={s: (p[keep], n[keep]) for s, (p, n) in G["shapes"].items()})


def asset(shapes):
    """One entity for each cloth on the plain mesh, then those with tabs."""
    global CLOTHS
    text, plain = one_asset(shapes), CLOTHS                          # noqa: F821
    CLOTHS = WITH_TABS
    more = one_asset(shapes)
    CLOTHS = plain
    more = more[more.index("\npdxmesh"):]
    for old, new in ((NAME + ".mesh", NAME + TABS + ".mesh"), (NAME + "_bs_", NAME + TABS + "_bs_"), (NAME + "Shape", NAME + TABS + "Shape"), ("_mesh\"", TABS + "_mesh\""), ("_entity\"", TABS + "_entity\"")):      # noqa: F821
        more = more.replace(old, new)
    return text.replace("One mesh, one entity for each cloth.", "One mesh and one with tabs on the collar, one entity for each cloth.") + more


def write_all(out, meshes):
    """Each mesh (its name, what it is) with its body shapes, and one .asset for all."""
    out.mkdir(parents=True, exist_ok=True)
    for name, g in meshes:
        write_mesh(out / (name + ".mesh"), name + "Shape", g, g["p"], g["n"], True)      # noqa: F821
        for s, (p, n) in g["shapes"].items():
            write_mesh(out / ("%s_bs_%s.mesh" % (name, s)), "%s_bs_%sShape" % (name, s), g, p, n, False)      # noqa: F821
        print("%s: %d points, %d triangles, %d body shapes" % (name, len(g["p"]), len(g["tri"]), len(g["shapes"])))
    (out / (NAME + ".asset")).write_text(asset(meshes[0][1]["shapes"]), encoding="utf-8-sig", newline="\n")      # noqa: F821


if __name__ == "__main__":
    G = pickle.load(open(WORK + "/game.pkl", "rb"))                  # noqa: F821
    write_all(Path(sys.argv[1]), ((NAME + TABS, G), (NAME, without(G, "tab_l", "tab_r", "button_tab_l", "button_tab_r"))))      # noqa: F821
