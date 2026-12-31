"""The clipping check with the tunic's layers: pockets, their flaps, straps, ribbons, tabs and buttons lie on the coat."""
import sys

import numpy as np

from base import common


def worn(G, entity):
    """The mesh this cloth wears: the one without tabs, unless its name says that it has them."""
    drop = [k for k in G["names"] if "tab_" in k and "_tabs_" not in entity]
    keep = ~np.isin(G["piece"], [G["names"].index(k) for k in drop])
    at = np.cumsum(keep) - 1
    return dict(G, tri=at[G["tri"][keep[G["tri"]].all(1)]], **{k: G[k][keep] for k in ("stand", "stand_n", "piece", "rc")})


common(globals(), lines=[('pickle.load(open(WORK + "/game.pkl", "rb"))', 'worn(pickle.load(open(WORK + "/game.pkl", "rb")), entity)')])
LAYERS = [("skin", "shirt stand tie front back sleeve lapel collar cuff trousers pocket flap pflap strap"), ("shirt_front stand", "shirt_collar tie front lapel collar"), ("tie", "front lapel"),
          ("shirt_collar", "front lapel collar"), ("trousers", "front back flap"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r", "front_l lapel_l"),
          ("front_l", "lapel_l collar flap_l pocket_l pflap_l ribbons button"), ("front_r", "lapel_r collar flap_r pocket_r pflap_r button_flap_r"), ("pocket_l", "pflap_l"), ("pocket_r", "pflap_r"),
          ("front sleeve back", "strap"), ("back", "collar"), ("lapel", "collar badge"), ("collar", "tab button_tab")]


def check(entity, wanted):
    """What the common file does when it is run as a step."""
    d = Dressed(entity)                                              # noqa: F821
    print("open edges: " + ("; ".join("%s at %s" % (k, tuple(map(float, q))) for k, q in d.open[:12]) or "none"))
    for name in LOOKS if wanted == ["all"] else wanted:              # noqa: F821
        shaped = d.shape(LOOKS[name])                                # noqa: F821
        bad, worst, pairs, near = 0, [], {}, {}
        for clip in clips():                                         # noqa: F821
            c, _, wrong = d.test(clip, shaped)
            bad += sum(c)
            worst.append((max(c), clip, c))
            for table, new in ((near, d.close), (pairs, wrong)):
                for k, v in new.items():
                    n, m, w = table.get(k, (0, 0, ""))
                    table[k] = n + v, max(m, v), clip if v > m else w
        n, m, w = pairs.pop("shirt", (0, 0, ""))
        worst.sort(reverse=True)
        print("%-12s %3d poses, skin pixels in all views %6d; worst: %s" % (name, len(worst), bad, "; ".join("%s %s" % (k, "/".join(map(str, c))) for _, k, c in worst[:4])))
        print("             close by, skin: " + "; ".join("%s %d (%s %d)" % (k, n, w, m) for k, (n, m, w) in near.items()))
        print("             shirt through the coat, close by: %d%s" % (n, " (%s %d)" % (w, m) if n else ""))
        print("             wrong order: " + ("; ".join("%s %d (%s %d)" % (k, n, w, m) for k, (n, m, w) in sorted(pairs.items(), key=lambda x: -x[1][0]) if n > 20) or "none"), flush=True)


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2:] or ["plain"])
