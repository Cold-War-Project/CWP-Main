"""How well a pair of glasses sits, on every head the sliders can make.

    python3 fit.py props_glasses_02_entity cwp_glasses_browline_entity      a table, in millimetres
    python3 fit.py --heads cwp_glasses_browline_entity                      and the heads where it sits worst

Heads: the plain one; every slider alone at both ends; ageing, fat and gaunt; the narrowest and widest with small and large noses; and 240
drawn from vanilla's peoples (headview.random_head), each in a frame of an idle or an emotion clip, so eyes blink and brows and cheeks move.
Zones (told from where a point lies on the plain head): nose, brow, cheek, lid (what lies before the eye), side (temple before
the ear), ear. cut: how deep the worst point is under the skin; gap: how far the nearest point is from it. Glasses must touch at
the nose and at the ear and nowhere else, so for those two the gap is a fault as well.
"""
import sys

import numpy as np

from headview import genes, random_head, sex_root
from skin import DROP, Plain, Skin

ZONES = ("nose", "brow", "cheek", "lid", "side", "ear")
ONCE = ("head_bs_fat_head", "head_bs_gaunt_head", "head_bs_old_1", "head_bs_old_ears_01", "head_bs_old_nose_01", "head_bs_old_nose_02", "head_bs_old_nose_03",
        "head_bs_old_eyes_01", "head_bs_old_eyes_02", "head_bs_old_eyes_03", "head_bs_old_forehead_01", "head_bs_old_forehead_02", "head_bs_old_forehead_03")
CLIPS = ("idle1_1", "idle2_1", "idle3_1", "idle3_3", "idle5_1", "idle8_2", "emotions_idleBoastful", "emotions_idleHappy", "emotions_idleProud", "emotions_idleScheming")
SKIP = ("mouth", "chin", "jaw", "neck", "nose_nostril", "nose_tip", "height", "eye_shut")   # nowhere near glasses


def singles(sex="male"):
    """[(name, sliders)] of every slider alone."""
    out = [("plain", {})]
    for g in sorted(genes(sex)):
        if not g.startswith(SKIP):
            out += [("%s %+d" % (g, v), {g: v}) for v in (-1, 1)]
    return out + [(k[8:], {k: 1.0}) for k in ONCE]


def corners():
    """[(name, sliders)] of sliders that add up: narrow and wide heads, their ears close or far out, nose and brow small or large."""
    width, face = ("head_width", "head_top_width"), ("nose_length", "nose_size", "nose_forward", "nose_ridge_angle", "forehead_brow_forward")
    return [("width %+d, ears %+d, face %+d" % (w, e, f), {**dict.fromkeys(width, w), "ear_out": e, **dict.fromkeys(face, f)})
            for w in (-1, 0, 1) for e in (-1, 0, 1) for f in (-1, 0, 1) if (w, e, f) != (0, 0, 0)]


def crowd(n=240, sex="male", first=0):
    """[(name, sliders, clip, frame)] of random people in the middle of something."""
    r = np.random.default_rng(7)
    return [("head %d" % i, random_head(i, sex), CLIPS[r.integers(len(CLIPS))], int(r.integers(0, 200))) for i in range(first, first + n)]


def zones(p, sex="male"):
    """Zone number of each point of a pair on the plain head."""
    y, x, z = p[:, 1] - DROP[sex], np.abs(p[:, 0]), p[:, 2]
    k = np.full(len(p), 3)
    k[(y > 47.6)] = 1
    k[(y < 45.2)] = 2
    k[x < 1.75] = 0
    k[z > -8] = 4
    k[z > -1] = 5
    return k


def sit(skin, p, zone):
    """Nearest distance of each zone in mm (minus: under the skin)."""
    d = skin.gap(p) * 10
    return np.array([d[zone == k].min() if (zone == k).any() else 99 for k in range(6)])


def between(p, tri, step=0.35):
    """More points on long edges, for a straight temple has corners only at its ends: (corner, corner, share of the second)."""
    e = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0)
    n = np.ceil(np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1) / step).astype(int)
    rows = [(a, b, k / m) for (a, b), m in zip(e, n) for k in range(1, m)]
    r = np.array(rows).reshape(-1, 3)
    return r[:, 0].astype(int), r[:, 1].astype(int), r[:, 2:]


def dense(p, more):
    a, b, t = more
    return np.concatenate([p, p[a] * (1 - t) + p[b] * t])


def measure(entity, folder=None, sex="male", n=240, heads=None):
    """[(name, six distances)] for all the heads."""
    c = Plain(sex)
    parts = c.worn(entity, folder)
    more = [between(p, m.tri) for m, p, _ in parts]
    zone = zones(np.concatenate([dense(p, k) for (_, p, _), k in zip(parts, more)]), sex)
    out = []
    for name, sl, *clip in heads or singles(sex) + corners() + crowd(n, sex):
        s = Skin(sl, *clip, sex=sex)
        q = np.concatenate([dense(p, k) for (_, p, _), k in zip(s.head.worn(entity, folder), more)]) @ s.back[:3, :3].T + s.back[:3, 3]
        out.append((name, sit(s, q, zone)))
    return out


def table(rows, name):
    print("%-34s %s" % (name, " ".join("%14s" % z for z in ZONES)))
    f = lambda a: " ".join("%14s" % x for x in a)
    kind = np.array([1 if n.startswith("width ") else 2 if n.startswith("head ") else 0 for n, _ in rows])
    for i, title in enumerate(("each slider alone", "several at their ends at once", "random heads, moving")):
        A = np.array([d for _, d in rows])[kind == i]
        if len(A):
            print("  %-32s %s" % (title + ": deepest cut", f("%.1f" % max(0, -x) for x in A.min(0))))
            print("  %-32s %s" % ("  cut over 0.5 mm, % of heads", f("%.0f" % x for x in 100 * (A < -0.5).mean(0))))
            print("  %-32s %s" % ("  gap median / 95% / most", f("%.1f/%.1f/%.1f" % (np.median(x), np.percentile(x, 95), x.max()) for x in A.T)))


def main(args):
    show = "--heads" in args
    for e in [a for a in args if not a.startswith("--")]:
        sex = "female" if "female" in e else "male"
        rows = measure(e, sex=sex)
        table(rows, e)
        if show:
            for k, z in enumerate(ZONES):
                r = sorted(rows, key=lambda r: r[1][k])
                print("  %-6s deepest: %s" % (z, ", ".join("%s %.1f" % (n, d[k]) for n, d in r[:6])))
                if z in ("nose", "ear"):
                    print("  %-6s farthest: %s" % (z, ", ".join("%s %.1f" % (n, d[k]) for n, d in r[:-7:-1])))


if __name__ == "__main__":
    main(sys.argv[1:])
