"""Looks for one layer coming through another: draws a dressed body from several sides, over all poses of the game
and many body shapes, and counts
  - pixels of skin that cloth should cover (some of it is a fair look into a neck opening or a sleeve),
  - pixels where a lower layer lies in front of the one that belongs over it,
  - pixels of shirt that come through the jacket at neck and shoulders, of those parts alone that it hides when he stands,
from afar, and from close by at both wrists, the fork and (shirt only) the neck (three directions each); and it lists edges of the trousers and
cuffs that are open where they should be sewn together.
    python3 poke.py ENTITY [look ...]        looks: names from LOOKS, or "all"; default: plain
The layers' names come from the last build (game.pkl), so run it on the garment that was built last.
"""
import math
import threads  # before numpy
import pickle
import sys

import numpy as np
from scipy.ndimage import uniform_filter

import gamerender as gr
from body import ROOT, WORK
from gamefiles import every, first, read_mesh
from gameview import BODY, HEAD, camera, cylindrical, find_asset, inverse_bind, look, nodes, pose_matrices
from occlusion import cast
from stand import BODY_W, BONES, HEAD_AT, JOINT, REST

SHRUNK = ("shrink_arms", "shrink_chest", "shrink_belly", "shrink_legs")
LOOKS = {"plain": {}, "fat": {"fat": 1}, "gaunt": {"gaunt": 1}, "thin": {"thin": 1}, "thick": {"thick": 1}, "old": {"old": 1}, "infant": {"infant": 1},
         "fat old": {"fat": 0.7, "old": 0.7}, "thick fat": {"thick": 0.8, "fat": 0.5}, "old gaunt": {"old": 1, "gaunt": 0.6}, "thin old": {"thin": 0.8, "old": 0.6},
         "half fat": {"fat": 0.5}, "infant thick": {"infant": 0.6, "thick": 0.6}}
# what lies under what
LAYERS = [("skin", "shirt stand tie front back sleeve lapel collar cuff trousers"), ("shirt_front stand", "shirt_collar tie front lapel collar"), ("tie", "front lapel"),
          ("shirt_collar", "front lapel collar"), ("trousers", "front back"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r button_1", "front_l lapel_l"),
          ("front_l", "lapel_l collar flap_l welt button_0"), ("front_r", "lapel_r collar flap_r button_1"), ("back", "collar"), ("welt", "lapel_l"), ("lapel", "collar")]
VIEWS = (0, 40, -40, 90, -90, 180)
SIZE = (380, 430)
CLOSE = {"wrist l": "bn_l_wrist", "wrist r": "bn_r_wrist", "fork": (0, 77, -4), "neck": "bn_h_neck_1"}      # looked at from close by, from 0, +30 and -30 degrees


def covered():
    """Body triangles that suit and shirt cover (bind pose), those of the neck, and the wrist inside the cuffs."""
    p = BODY.p
    arm = np.array([any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist", "_fi_")) for b in BONES])
    E, W = JOINT["elbow"], JOINT["wrist"]
    u = (W - E) / np.linalg.norm(W - E)
    past = (np.abs(p[:, 0:1]) * [1, 0, 0] + p * [0, 1, 1] - W) @ u        # cm past the wrist: the cuff ends about 1 cm past it
    limb = BODY_W[:, arm].sum(1) > 0.5
    ok = np.where(limb, past < -0.5, (p[:, 1] > 8) & (p[:, 1] < 146))
    h = HEAD.p + HEAD_AT
    return ok[BODY.tri].all(1), (h[:, 1] < 145)[HEAD.tri].all(1), (limb & (past < 1.6) & (past > -9))[BODY.tri].all(1)


def open_edges(G):
    """Edges of trousers and cuffs with cloth on one side only, except round their ends: (piece, place)."""
    at = np.unique(np.round(G["stand"] / 0.002).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    names = np.array(G["names"])[G["piece"]]
    out = []
    for kind in ("trousers", "cuff_l", "cuff_r"):
        t = at[G["tri"][np.char.startswith(names[G["tri"][:, 0]].astype(str), kind)]]
        e, n = np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), axis=0, return_counts=True)
        P, row = np.zeros((at.max() + 1, 3)), np.zeros(at.max() + 1)
        P[at], row[at] = G["stand"], G["rc"][:, 0]
        m = e[n == 1]
        m = P[m[row[m[:, 0]] != row[m[:, 1]]]].mean(1)               # waist, hem and the cuffs' ends run along one row
        out += [(kind, np.round(q, 1)) for q in m]
    return out


def hidden_shirt(G):
    """Triangles of the shirt that lie wholly under the jacket on the standing figure, and those of the jacket; the inner wall of its
    roll is left out, because that lies behind the shirt's collar by right."""
    V, N, T = G["stand"], G["stand_n"], G["tri"]
    name = np.array(G["names"])[G["piece"]].astype(str)
    of = lambda names: np.any([np.char.startswith(name, k) for k in names.split()], 0)
    wall = of("lapel collar") & (G["rc"][:, 1] < 5.01)
    jacket = of("front back sleeve lapel collar")[T[:, 0]] & ~wall[T].all(1)
    under = cast(V + N * 0.02, N, V, T[jacket], 3.0) < 3.0
    return of("shirt")[T[:, 0]] & under[T].all(1), jacket


def with_hips(p, mats):
    """A place on the standing body, moved along with the hips."""
    return (mats["body_root"] @ np.linalg.inv(REST["body_root"]) @ np.r_[p, 1.0])[:3]


class Dressed:
    """Body, head and one garment as bare geometry: fast to pose and to draw."""

    def __init__(self, entity):
        folder, tree, e = find_asset(entity)
        px = next(p for p in every(tree, "pdxmesh") if first(p, "name") == first(e, "pdxmesh"))
        files = {first(b, "id"): folder / first(b, "type") for b in every(px, "blend_shape")}
        self.meshes = [(BODY, lambda s: ROOT + "male_body/blendshapes/male_body_bs_%s.mesh" % s, SHRUNK),
                       (HEAD, lambda s: ROOT + "male_head/blendshapes/male_head_bs_%s_body.mesh" % s if s in ("fat", "gaunt", "infant") else None, ())]
        names = {first(a, "name")[8:]: str(files[first(a, "blend_shape")]) for a in every(e, "attribute") if first(a, "blend_shape") in files}
        for m in read_mesh(str(folder / first(px, "file"))):
            self.meshes.append((m, names.get, ()))
        self.inv = [inverse_bind(m.skeleton) for m, _, _ in self.meshes]
        o = np.cumsum([0] + [len(m.p) for m, _, _ in self.meshes])
        self.tri = np.concatenate([m.tri + k for (m, _, _), k in zip(self.meshes, o)])
        b, n, w = covered()
        self.skin = np.concatenate([b, n, np.zeros(len(self.tri) - len(b) - len(n), bool)])
        self.wrist = np.r_[w, np.zeros(len(self.tri) - len(b), bool)]
        G = pickle.load(open(WORK + "/game.pkl", "rb"))
        self.open = open_edges(G)
        piece = np.array(G["names"])[G["piece"][G["tri"][:, 0]]]
        if len(b) + len(n) + len(piece) != len(self.tri):
            raise SystemExit("game.pkl is from another build than the garment's files")
        piece = np.r_[np.full(len(b) + len(n), "skin"), piece]
        pick = lambda names: np.any([np.char.startswith(piece, k) for k in names.split()], 0)
        self.pairs = [(a + " > " + c, self.wrist if a == "wrist" else pick(a) & (self.skin if a == "skin" else True), pick(c)) for a, c in LAYERS]
        self.pairs.append(("shirt", *(np.r_[np.zeros(len(b) + len(n), bool), m] for m in hidden_shirt(G))))

    def shape(self, shapes):
        out = []
        for m, path, tags in self.meshes:
            p = m.p.copy()
            for s, w in [*shapes.items(), *((t, 1.0) for t in tags)]:
                if path(s):
                    p += w * (read_mesh(path(s))[0].p - m.p)
            out.append(p)
        return out

    def pose(self, shaped, mats):
        out = []
        for (m, _, _), inv, p in zip(self.meshes, self.inv, shaped):
            M = np.array([mats.get(b, np.eye(4)) @ i for b, i in zip(m.bones, inv)])
            w = np.where(m.ix < 0, 0, m.w)
            w = np.c_[w[:, :3], 1 - w[:, :3].sum(1)]
            B = np.einsum("vk,vkij->vij", w, M[np.clip(m.ix, 0, None)])
            out.append(np.einsum("vij,vj->vi", B[:, :3, :3], p) + B[:, :3, 3])
        return np.concatenate(out)

    def seen(self, P, turn, cam, only=None, size=SIZE, at=(0, 118, -6), zoom=1.05):
        """Triangle numbers seen in every pixel (of the triangles in `only`), and 1 / depth."""
        k, n = camera(cam) if isinstance(cam, str) else cam, self.nodes
        tgt = np.asarray(at, float)
        eye = cylindrical(k["pos"][0], k["pos"][1], k["pos"][2] + turn) + n.get(k["node"], 0) - (np.array(k["look"], float) + n.get(k["lnode"], 0)) + tgt
        view = look(eye, tgt)
        f = 1 / math.tan(math.radians(k["fov"]) / 2) * zoom
        w, h = size
        q = P @ view[:3, :3].T + view[:3, 3]
        iw = 1 / q[:, 2]
        tri = self.tri if only is None else self.tri[only]
        i, z = gr.raster((0.5 + 0.5 * f * q[:, 0] * iw * h / w) * w, (0.5 - 0.5 * f * q[:, 1] * iw) * h, iw, tri, np.zeros(len(tri), np.int64), np.array([-1]),
                         np.zeros((len(P), 2)), np.zeros(4, np.float32), np.zeros((1, 14), np.int64), np.ones((1, 3), np.int64), w, h, 16, 0.0)[:2]
        return i, z

    def test(self, clip, shaped, frame=40, views=VIEWS, cam=camera("camera_body")):
        """Pixels of skin in each view, where they are on the body, and pixels of every wrong pair of layers."""
        mats = pose_matrices(clip, frame)

        class C:
            m, dx = mats, 0.0
        self.nodes = nodes(C)
        P = self.pose(shaped, mats)
        counts, where, wrong, close = [], np.zeros(len(self.skin), int), {}, {}
        looks = [(t, None, {}) for t in views]
        looks += [(t, k, dict(at=mats[a][:3, 3] if isinstance(a, str) else with_hips(a, mats), zoom=5.0, size=(400, 400) if k == "neck" else (200, 200))) for k, a in CLOSE.items() for t in (0, 30, -30)]
        for t, near, how in looks:
            i, z = self.seen(P, t, cam, **how)
            on = i >= 0
            k = i[on & self.skin[np.maximum(i, 0)]]
            if near == "neck":                                       # the throat is bare by right
                k = k[:0]
            elif near:
                close[near] = close.get(near, 0) + len(k)
            else:
                counts.append(len(k))
            np.add.at(where, k, 1)
            for name, inner, outer in self.pairs:
                if (near == "neck") != (name == "shirt") or near and ("wrist" in near) != name.startswith("wrist"):
                    continue
                m = on & inner[np.maximum(i, 0)]
                if m.any():
                    j, y = self.seen(P, t, cam, outer, **how)
                    behind = np.where(j >= 0, 1 / np.maximum(y, 1e-9), 1e9) - 1 / np.maximum(z, 1e-9)
                    bad = m & (behind > 0) & (behind < (0.6 if name.startswith("wrist") else 2.5))      # single lines are only edges that sink into the layer below
                    wrong[name] = wrong.get(name, 0) + int((bad & (uniform_filter(bad.astype(np.float32), 3) > 0.7)).sum())
        self.close = close
        return counts, where, wrong


def clips():
    from pathlib import Path
    names = sorted(p.stem[len("male_body_"):] for p in Path(ROOT + "male_body").glob("male_body_*.anim"))
    return [n for n in names if n not in ("bind_pose", "height", "infant_proportions") and "head_" not in n]


if __name__ == "__main__":
    d = Dressed(sys.argv[1])
    print("open edges: " + ("; ".join("%s at %s" % (k, tuple(map(float, q))) for k, q in d.open[:12]) or "none"))
    wanted = sys.argv[2:] or ["plain"]
    total = np.zeros(len(d.skin), int)
    for name in LOOKS if wanted == ["all"] else wanted:
        shaped = d.shape(LOOKS[name])
        bad, worst, pairs, near = 0, [], {}, {}
        for clip in clips():
            c, where, wrong = d.test(clip, shaped)
            total += where
            bad += sum(c)
            worst.append((max(c), clip, c))
            for k, v in d.close.items():
                n, m, w = near.get(k, (0, 0, ""))
                near[k] = n + v, max(m, v), clip if v > m else w
            for k, v in wrong.items():
                n, m, w = pairs.get(k, (0, 0, ""))
                pairs[k] = n + v, max(m, v), clip if v > m else w
        n, m, w = pairs.pop("shirt", (0, 0, ""))
        shirt = "%d%s" % (n, " (%s %d)" % (w, m) if n else "")
        worst.sort(reverse=True)
        print("%-12s %3d poses, skin pixels in all views %6d; worst: %s" % (name, len(worst), bad, "; ".join("%s %s" % (k, "/".join(map(str, c))) for _, k, c in worst[:4])), flush=True)
        print("             close by, skin: " + "; ".join("%s %d (%s %d)" % (k, n, w, m) for k, (n, m, w) in near.items()), flush=True)
        print("             shirt through the jacket, close by: " + shirt, flush=True)
        print("             wrong order: " + ("; ".join("%s %d (%s %d)" % (k, n, w, m) for k, (n, m, w) in sorted(pairs.items(), key=lambda x: -x[1][0]) if n > 20) or "none"), flush=True)
    nb = len(BODY.tri)
    p, h = BODY.p[BODY.tri].mean(1), (HEAD.p + HEAD_AT)[HEAD.tri].mean(1)
    mid = np.r_[p, h, np.zeros((len(total) - nb - len(h), 3))]
    for i in np.argsort(-total)[:12]:
        if total[i]:
            print("   %5d px  %s triangle %5d at (%.0f, %.0f, %.0f)" % (total[i], "body" if i < nb else "neck", i if i < nb else i - nb, *mid[i]))
