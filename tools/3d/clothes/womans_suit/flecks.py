"""Looks for flecks: small patches of skin, blouse, lining or background right in the middle of the cloth, where one sees in under an
edge or through a seam. poke.py does not find them, because each layer lies where it belongs. All poses, from the directions of the
cameras that the game's windows use, and from seven more round her.
    python3 run.py womans_suit flecks ENTITY [look ...]      looks: names from poke.LOOKS; default: the ones in USUAL
A line for each kind: what shows, between which pieces, how often, how many pixels (760 x 860 pictures), the worst places as
pose | look | direction (a camera, or degrees round her from camera_body). First the pixels by direction: the game's cameras should
have next to none. What one may well see there is left out (`fair`). The names come from the last build, as in poke.py.
"""
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np
from scipy.ndimage import binary_dilation, find_objects, label

USUAL = ("plain", "thin", "gaunt", "old", "bust small", "heaviest", "heavy short", "fat")
CAMERAS = ("camera_body", "camera_event_left", "camera_event_right", "camera_duel_01", "camera_duel_02")      # 0, 10, -10, 20 and -40 degrees
TURNS = (45, 90, 135, 180, -135, -90, -45)
CLOTH = ("front", "back", "sleeve", "lapel", "collar", "flap", "button", "skirt")
SIZE, MOST = (760, 860), 220                                         # a patch larger than MOST pixels is an opening


def islands(i, inside):
    """Patches of pixels outside `inside` that it surrounds wholly: (mask, ring round it, box) of each."""
    lab, n = label(~inside)
    size = np.bincount(lab.ravel(), minlength=n + 1)
    for k, box in enumerate(find_objects(lab), 1):
        if not 2 <= size[k] <= MOST or any(s.start == 0 or s.stop == m for s, m in zip(box, lab.shape)):
            continue
        box = tuple(slice(s.start - 1, s.stop + 1) for s in box)
        m = lab[box] == k
        yield i[box][m], i[box][binary_dilation(m) & ~m]


def fair(what, around):
    """Hands, cuffs and the inner side of the fronts; the lining at the hem; the gap between arm and body; the blouse and the bow's ends between the lapels."""
    return what in ("hand", "cuff", "facing") or what == "lining" and "collar" not in around or what == "background" and "sleeve" in around \
        or what in ("shirt_front", "shirt_front_bow", "shirt_yoke", "bow_end") and "lapel" in around


def look(job):
    import poke
    entity, name, some = job
    d = poke.Dressed(entity)
    G = poke.inner(entity)
    own = np.array(G["names"])[G["piece"][G["tri"][:, 0]]]
    own = np.array([n[:-2] if n.endswith(("_l", "_r")) else n for n in own])      # both sides alike
    piece = np.r_[np.where(d.skin[:-len(own)], "skin", "hand"), own]     # what no cloth should cover counts as hand
    cloth = np.char.startswith(piece[:, None], np.array(CLOTH)).any(1)
    views = [(c, poke.camera(c), 0) for c in CAMERAS] + [("%d" % t, poke.camera("camera_body"), t) for t in TURNS]
    shaped, out = d.shape(poke.LOOKS[name]), []
    for clip in some:
        class C:
            m, dx = poke.pose_matrices(clip, 40), 0.0
        d.nodes = poke.nodes(C)
        P = d.pose(shaped, C.m)
        for view, cam, turn in views:
            i, _ = d.seen(P, turn, cam, size=SIZE)
            for hit, ring in islands(i, (i >= 0) & cloth[np.maximum(i, 0)]):
                what = "background" if (hit < 0).mean() > 0.5 else Counter(piece[hit[hit >= 0]]).most_common(1)[0][0]
                around = " + ".join(sorted(k for k, _ in Counter(piece[ring[ring >= 0]]).most_common(2)))
                if not fair(what, around):
                    out.append((what, around, len(hit), clip, name, view))
    return out


def main():
    import poke
    from threads import THREADS
    entity, looks = sys.argv[1], sys.argv[2:] or USUAL
    jobs = [(entity, name, poke.clips()[k::3]) for name in looks for k in range(3)]
    kinds = defaultdict(list)
    with Pool(min(THREADS, len(jobs))) as pool:
        for found in pool.imap_unordered(look, jobs, 1):
            for f in found:
                kinds[f[:2]].append(f[2:])
    seen = Counter()
    for v in kinds.values():
        for f in v:
            seen[f[3]] += f[0]
    print("pixels by direction: " + "; ".join("%s %d" % (k, seen[k]) for k in (*CAMERAS, *map(str, TURNS))))
    for (what, where), v in sorted(kinds.items(), key=lambda x: -sum(f[0] for f in x[1])):
        v.sort(key=lambda f: (f[3] not in CAMERAS, -f[0]))                # what the game shows comes first
        print("%-13s in %-17s %4d times, %5d px; worst: %s" % (what, where, len(v), sum(f[0] for f in v), "; ".join("%s | %s | %s: %d" % (*f[1:], f[0]) for f in v[:3])))


if __name__ == "__main__":
    import flecks                                                    # the worker processes look for it under this name
    flecks.main()
