"""The clipping check with the tunic's layers: pockets, their flaps, straps, ribbons and buttons lie on the coat."""
import sys

from base import common

common(globals())
LAYERS = [("skin", "shirt stand tie front back sleeve lapel collar cuff trousers pocket flap pflap strap"), ("shirt_front stand", "shirt_collar tie front lapel collar"), ("tie", "front lapel"),
          ("shirt_collar", "front lapel collar"), ("trousers", "front back flap"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r", "front_l lapel_l"),
          ("front_l", "lapel_l collar flap_l pocket_l pflap_l ribbons button"), ("front_r", "lapel_r collar flap_r pocket_r pflap_r button_flap_r"), ("pocket_l", "pflap_l"), ("pocket_r", "pflap_r"),
          ("front sleeve back", "strap"), ("back", "collar"), ("lapel", "collar badge")]

if __name__ == "__main__":
    import numpy as np
    d = Dressed(sys.argv[1])                                         # noqa: F821
    print("open edges: " + ("; ".join("%s at %s" % (k, tuple(map(float, q))) for k, q in d.open[:12]) or "none"))
    wanted = sys.argv[2:] or ["plain"]
    total = np.zeros(len(d.skin), int)
    for name in LOOKS if wanted == ["all"] else wanted:              # noqa: F821
        shaped = d.shape(LOOKS[name])                                # noqa: F821
        bad, worst, pairs, near = 0, [], {}, {}
        for clip in clips():                                         # noqa: F821
            c, where, wrong = d.test(clip, shaped)
            total += where
            bad += sum(c)
            worst.append((max(c), clip, c))
            for table, new in ((near, d.close), (pairs, wrong)):
                for k, v in new.items():
                    n, m, w = table.get(k, (0, 0, ""))
                    table[k] = n + v, max(m, v), clip if v > m else w
        worst.sort(reverse=True)
        print("%-12s %3d poses, skin pixels in all views %6d; worst: %s" % (name, len(worst), bad, "; ".join("%s %s" % (k, "/".join(map(str, c))) for _, k, c in worst[:4])), flush=True)
        print("             close by, skin: " + "; ".join("%s %d (%s %d)" % (k, n, w, m) for k, (n, m, w) in near.items()), flush=True)
        print("             wrong order: " + ("; ".join("%s %d (%s %d)" % (k, n, w, m) for k, (n, m, w) in sorted(pairs.items(), key=lambda x: -x[1][0]) if n > 20) or "none"), flush=True)
