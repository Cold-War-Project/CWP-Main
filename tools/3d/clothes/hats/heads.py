"""The heads a hat has to fit, each moved back to where the plain head stands, so that only what sliders, age and faces change is left.

    python3 heads.py                 collects them once (a few minutes) into the work folder and tells which sliders move the skull

Two sets: TRAIN, on which seat.py settles how a hat follows a head, and TEST, on which fit.py measures it. Both hold the plain head
and every slider alone at both ends; TRAIN also every slider half-way and 300 people, TEST 260 other people, each in the middle of
an idle or an emotion clip. Everything in cm.
"""
import os
import tempfile
from pathlib import Path

import numpy as np

from hatview import Head, attributes, genes, random_head, read_mesh, sex_root      # hatview first: it finds the tools
from skin import rest

WORK = Path(os.environ.get("CWP_CLOTHES_WORK", tempfile.gettempdir())) / "hats"
CLIPS = ("idle1_1", "idle2_1", "idle3_1", "idle3_3", "idle5_1", "idle8_2", "emotions_idleBoastful", "emotions_idleHappy", "emotions_idleProud", "emotions_idleScheming")
ONCE = tuple("head_bs_" + k for k in ("fat_head", "gaunt_head", "old_1", "old_ears_01", "old_eyes_01", "old_eyes_02", "old_eyes_03", "old_forehead_01", "old_forehead_02", "old_forehead_03"))
SKIP = ("mouth", "chin", "jaw", "neck", "nose", "height", "eye_shut", "cheek")      # these leave the skull alone
LOW = 40.0                                                           # of the head only what lies higher is kept


def singles(share=1.0):
    out = [("plain", {})] if share == 1 else []
    for g in sorted(genes("male")):
        if not g.startswith(SKIP):
            out += [("%s %+d" % (g, v), {g: v * share}) for v in (-1, 1)]
    return out + [(k[8:], {k: share}) for k in ONCE]


def crowd(n, first):
    r = np.random.default_rng(first)
    return [("head %d" % i, random_head(i), CLIPS[r.integers(len(CLIPS))], int(r.integers(0, 200))) for i in range(first, first + n)]


SETS = {"train": lambda: [(n, s, "idle1_1", 0) for n, s in singles()] + [(n + " half", s, "idle1_1", 0) for n, s in singles(0.5)] + crowd(300, 5000),
        "test": lambda: [(n, s, "idle1_1", 0) for n, s in singles()] + crowd(260, 0)}


def back(c):
    """The movement that brings a posed head back to its modelled place."""
    return rest("male")["bn_h_head"] @ np.linalg.inv(c.m["bn_h_head"])


class Heads:
    """p (heads, points, 3): the skin above LOW; bone (heads, bones, 4, 4): each bone's movement away from the plain head;
    tri: the skin's triangles; attr, value: the heads' blend shapes and their strength; kind: 0 a slider alone, 1 half-way, 2 a person."""

    def __init__(self, which):
        path = WORK / ("heads_%s.npz" % which)
        if not path.exists():
            self.make(which, path)
        d = np.load(path)
        self.names, self.kind, self.p, self.bone = list(d["names"]), d["kind"], d["p"].astype(float), d["bone"].astype(float)
        self.bones, self.tri, self.attr, self.value, self.rest = list(d["bones"]), d["tri"], list(d["attr"]), d["value"], d["rest"].astype(float)
        self.eye = d["eye"].astype(float)

    @staticmethod
    def make(which, path):
        m = read_mesh(sex_root("male")[0] + ".mesh")[0]
        B = rest("male")
        bones = sorted(b for b in B if b.startswith("bn_h_"))
        keep = m.p[:, 1] > LOW
        num = np.full(len(keep), -1)
        num[keep] = np.arange(keep.sum())
        tri = num[m.tri[keep[m.tri].all(1)]]
        P, M, attr, eye, rows = [], [], [], [], SETS[which]()
        for i, (name, s, clip, frame) in enumerate(rows):
            c = Head(s, clip, frame)
            L = back(c)
            p = c.head_mesh()[0][keep] @ L[:3, :3].T + L[:3, 3]
            A = np.array([L @ c.m[b] @ np.linalg.inv(B[b]) for b in bones])
            P.append(p.astype(np.float32)), M.append(A.astype(np.float32)), attr.append(attributes(s))
            eye.append((A[bones.index("bn_h_eye_l_main")] @ [3.42, 46.70, -9.525, 1])[:3])
            if i % 100 == 0:
                print("  %s heads: %d of %d" % (which, i, len(rows)), flush=True)
        names = sorted({a for x in attr for a in x if a.startswith("head_bs_")})
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(path, p=np.array(P), bone=np.array(M), tri=tri, bones=np.array(bones), attr=np.array(names), rest=m.p[keep], eye=np.array(eye),
                            value=np.array([[x.get(a, 0) for a in names] for x in attr]), names=np.array([r[0] for r in rows]),
                            kind=np.array([2 if r[0].startswith("head ") else 1 if r[0].endswith("half") else 0 for r in rows]))


def main():
    h = Heads("train")
    Heads("test")
    m = read_mesh(sex_root("male")[0] + ".mesh")[0]
    keep = m.p[:, 1] > LOW
    top = h.rest[:, 1] > 50
    w = np.zeros(len(m.bones))
    for k in range(4):
        i = m.ix[keep][top][:, k]
        np.add.at(w, np.clip(i, 0, None), np.where(i < 0, 0, m.w[keep][top][:, k]))
    print("bones that carry the skull above y 50:", ", ".join("%s %.2f" % (m.bones[i].split(":")[-1], w[i] / top.sum()) for i in np.argsort(-w)[:14]))
    d = h.p - h.rest
    ring = (h.rest[:, 1] > 48) & (h.rest[:, 1] < 53)
    print("%-28s %7s %7s | mean shift of the ring (x of the left side, y, z in front, z behind)" % ("slider alone", "most", "mean"))
    left, front, rear = (ring & k for k in (h.rest[:, 0] > 6, h.rest[:, 2] < -8, h.rest[:, 2] > 7))
    for i in np.argsort(-np.linalg.norm(d[:, ring], axis=-1).mean(1)):
        if h.kind[i] == 0:
            n = np.linalg.norm(d[i][ring], axis=-1)
            if n.max() > 0.05:
                print("%-28s %7.2f %7.2f | %6.2f %6.2f %6.2f %6.2f | y in front %5.2f behind %5.2f" % (h.names[i], n.max(), n.mean(), d[i][left][:, 0].mean(), d[i][ring][:, 1].mean(), d[i][front][:, 2].mean(), d[i][rear][:, 2].mean(), d[i][front][:, 1].mean(), d[i][rear][:, 1].mean()))


if __name__ == "__main__":
    main()
