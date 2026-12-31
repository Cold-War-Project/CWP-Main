"""How a pair of glasses follows the head: which bones carry it, where it sits, and what its blend shapes have to do.

    python3 wear.py male [pair ...]         solves anew and writes seats.json (seconds for each pair, and some ten minutes once for the heads)

A front must stay one stiff piece, so all its points share one set of weights, and a blend shape may only shift and tilt it as a
whole. A temple hangs on the front at its hinge and on the ear at its other end and may bow outwards between. A nose pad
may slide on its arm. The amounts are found by trying some five hundred heads at once (every slider at both ends and half-way, the
narrowest and widest with small and large noses, and 300 random people in an idle or an emotion clip): cuts into the skin cost most,
floating costs less, and so does leaving the place before the eyes. The people of fit.py's table are others than these.
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

import frames
from fit import between, corners, crowd, dense, singles
from headview import attributes
from skin import DROP, Skin, landmarks, look_up

WORK = Path(os.environ.get("CWP_CLOTHES_WORK", tempfile.gettempdir())) / "glasses"
SEATS = Path(__file__).with_name("seats.json")
STEP = 0.2
BONES = ("head_mid", "nose_main", "nose_low", "skull_l_side", "eye_l_main")
CARRY = ("head_mid", "nose_main", "nose_low")                         # of the bones near the nose only these never move when a face does
# shapes of the head that move the nose bridge, the brow, the cheeks or the ears enough to matter
FRONT = tuple("head_bs_" + a for a in ("nose_length_max", "nose_forward_max", "nose_ridge_angle_max", "nose_size_max", "nose_curve_max",
                                       "forehead_brow_forward_max", "eye_corner_depth_min", "cheek_forward_max", "fat_head", "old_1"))
EARS = tuple("head_bs_" + a for a in ("ear_angle_max", "ear_out_max"))
UP, BACK, TILT = 0.1, 0.1, 0.02                                      # a millimetre, or one degree: the unit of the solver


def boxes(sex):
    """Lowest and highest corner of the space before the face, and of that along its left side."""
    front, side = np.array(((-0.4, 42.0, -13.2), (8.6, 50.4, -7.0))), np.array(((4.6, 43.4, -9.0), (9.8, 50.0, 3.8)))
    return (front, side) if sex == "male" else (front + [0, DROP[sex], 0.6], side + [-0.4, DROP[sex], 0])


class Heads:
    """The heads to try: distances to their skin on two grids, their bones, their skin points and their shape values."""

    def __init__(self, sex="male"):
        path = WORK / ("heads_%s.npz" % sex)
        if not path.exists():
            self.make(sex, path)
        d = np.load(path)
        self.sex, self.names, self.kind = sex, list(d["names"]), d["kind"]
        self.front, self.side = d["front"].astype(np.float32), d["side"].astype(np.float32)
        self.bones, self.skin, self.attr, self.value = d["bones"], d["skin"].astype(float), list(d["attr"]), d["value"]
        self.lo = [b[0] for b in boxes(sex)]
        self.weight = np.where(self.kind == 2, 1.0, 0.5)

    @staticmethod
    def make(sex, path):
        rows = [(n, s, None, 0, 0) for n, s in singles(sex)]
        rows += [(n + " half", {k: v / 2 for k, v in s.items()}, None, 0, 1) for n, s in singles(sex) if s]
        rows += [(n, s, c, f, 2) for n, s, c, f in crowd(300, sex, first=1000)] + [(n, s, None, 0, 3) for n, s in corners()]
        front, side, bones, skin, attr = [], [], [], [], []
        for i, (_, sliders, clip, frame, _) in enumerate(rows):
            s = Skin(sliders, *((clip, frame) if clip else ()), sex=sex)
            for out, box in zip((front, side), boxes(sex)):
                out.append(s.grid(box, STEP).astype(np.float16))
            bones.append(np.array([s.bone[b] for b in BONES]))
            skin.append(s.p[: len(s.head.head_mesh()[0])].astype(np.float32))
            attr.append(attributes(sliders, sex))
            if i % 100 == 0:
                print("  heads of training: %d of %d" % (i, len(rows)), flush=True)
        names = sorted({a for x in attr for a in x if a.startswith("head_bs_")})
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, front=np.array(front), side=np.array(side), bones=np.array(bones), skin=np.array(skin), attr=np.array(names),
                 value=np.array([[x.get(a, 0) for a in names] for x in attr]), names=np.array([r[0] for r in rows]), kind=np.array([r[4] for r in rows]))

    def values(self, attrs):
        """Shape values with a column of ones before them, for what every head needs."""
        return np.c_[np.ones(len(self.value)), self.value[:, [self.attr.index(a) for a in attrs]]]


def hats(b):
    """Share of each of a temple's three middle rings (a quarter, half and three quarters of the way) in a point at b."""
    return np.stack([np.clip(1 - np.abs(b - k) / 0.25, 0, 1) for k in (0.25, 0.5, 0.75)], -1)


def share(b):
    """How far a point at b takes part in the skull's share at the middle and at the ear."""
    return np.stack([np.interp(b, [0, 0.5, 1], [0, 1, 0]), np.interp(b, [0.5, 1], [0, 1])], -1)


def turned(P, T, pivot):
    """Points (n, 3) moved as one piece for every head: T (heads; up, back, tilt)."""
    c, s = np.cos(T[:, 2])[:, None], np.sin(T[:, 2])[:, None]
    d = P - pivot
    return np.stack([np.broadcast_to(P[:, 0], (len(T), len(P))), pivot[1] + d[:, 1] * c - d[:, 2] * s + T[:, :1], pivot[2] + d[:, 1] * s + d[:, 2] * c + T[:, 1:2]], -1)


def solve(res, w, K, V, scale, weight, whole=True, lam=0.3, cap=80.0, rounds=20):
    """Gauss-Newton for weights w (never negative; whole: they sum to 1) and amounts K (columns of V, parameters). res(w, U) gives the
    faults of every head (heads, faults) for its own parameters U = V K. A fault counts up to `cap`: a head that cannot be helped
    does not spoil the rest."""
    n, (a, m) = len(w), K.shape
    scale = np.asarray(scale, float)
    keep = np.r_[np.zeros(n + m), np.full((a - 1) * m, lam)]
    full = lambda w, K: np.r_[w, (K / scale).ravel()]
    cost = lambda r, x: (weight * np.minimum(r ** 2, cap).sum(1)).sum() + (keep * x ** 2).sum()
    r = res(w, V @ K)
    c, mu = cost(r, full(w, K)), 1e-2
    for _ in range(rounds):
        U, h = V @ K, np.sqrt(weight[:, None] * (r ** 2 < cap))
        Jw = [(res(w + e, U) - r) / 0.02 for e in np.eye(n) * 0.02]
        Ju = np.stack([(res(w, U + e * scale) - r) / 0.3 for e in np.eye(m) * 0.3], -1)
        J = np.concatenate([np.stack(Jw, -1), (Ju[:, :, None, :] * V[:, None, :, None]).reshape(*r.shape, -1)], -1) * h[..., None]
        J, y = J.reshape(-1, n + a * m), (r * h).ravel()
        H, g, better = J.T @ J + np.diag(keep), J.T @ y + keep * full(w, K), False
        for _ in range(8):
            B, one = H + mu * np.diag(np.diag(H) + 1e-6), np.r_[np.full(n, float(whole)), np.zeros(a * m)][:, None]
            x = np.linalg.solve(np.block([[B, one], [one.T, np.full((1, 1), float(not whole))]]), np.r_[-g, 0.0])[:-1]
            w1 = np.maximum(w + x[:n], 0)
            w1, K1 = w1 / w1.sum() if whole else w1, K + x[n:].reshape(a, m) * scale
            r1 = res(w1, V @ K1)
            c1 = cost(r1, full(w1, K1))
            if c1 < c:
                better, mu = True, max(mu / 5, 1e-6)
                break
            mu *= 6
        if not better:
            break
        gain = c - c1
        w, K, r, c = w1, K1, r1, c1
        if gain < 2e-4 * c:
            break
    return w, K, c


def thin(P, Z, n):
    """An evenly spread share of the points."""
    k = [int(np.argmin(P[:, 1]))]
    d = np.linalg.norm(P - P[k[0]], axis=1)
    while len(k) < min(n, len(P)):
        k.append(int(d.argmax()))
        d = np.minimum(d, np.linalg.norm(P - P[k[-1]], axis=1))
    return P[k], Z[k]


def moved(A, w, P):
    """Points (n, 3), or a set for every head, carried by bones A (heads, bones, 4, 4) with weights w."""
    M = np.einsum("b,hbij->hij", w, A)
    return np.einsum("hij,hnj->hni" if P.ndim == 3 else "hij,nj->hni", M[:, :3, :3], P) + M[:, None, :3, 3]


class Seat:
    """One pair on all the heads."""
    #        margin, softness of a cut, softness of a gap (0: may float), all in cm
    ZONE = {0: (-0.02, 0.04, 0.16), 1: (0.15, 0.03, 0), 2: (0.12, 0.03, 0), 3: (0.25, 0.03, 0), 4: (0.0, 0.10, 0.30)}

    def __init__(self, heads, make, head):
        self.h, self.make, self.head = heads, make, head
        self.f, self.parts = make(head)
        self.eye = np.array(head["eye"])
        self.pivot = frames.pivot(head)
        self.eyes = moved(heads.bones[:, [BONES.index("eye_l_main")]], np.ones(1), self.eye[None])[:, 0]
        self.out = {}

    def front(self, attrs=FRONT, rounds=30):
        h, e0 = self.h, self.eye[1]
        P, Z = [], []
        for q in self.parts:
            if q.zone == "temple" or q.chart == "arm":
                continue
            p = dense(q.p, between(q.p, q.tri, 0.3))
            z = np.full(len(p), {"lens": 3, "pad": 4}.get(q.zone, 3))
            if q.zone == "front":
                z[p[:, 1] > e0 + 0.9] = 1
                z[p[:, 1] < e0 - 1.5] = 2
                z[np.abs(p[:, 0]) < 1.75] = 0
            k = p[:, 0] > -0.01
            P.append(p[k]), Z.append(z[k])
        P, Z = thin(np.concatenate(P), np.concatenate(Z), 330)
        mid = self.f.place(self.f.lay(np.array([[self.f.xc, 0.0]])), self.head)
        A, V = h.bones[:, [BONES.index(b) for b in CARRY]], h.values(attrs)
        margin = np.array([self.ZONE[k][0] for k in range(5)])[Z]

        def look(w, T):
            Q = moved(A, w, turned(np.vstack([P, mid]), T, self.pivot))
            M = np.einsum("b,hbij->hij", w, A)
            return look_up(h.front, h.lo[0], STEP, Q[:, :-1]), Q[:, -1] - self.eyes - (mid[0] - self.eye), T[:, 2] + np.arctan2(M[:, 2, 1], M[:, 1, 1])

        def res(w, T):
            d, c, tilt = look(w, T)
            r = np.minimum(d - margin, 0)
            out = [c[:, 1] / 0.30, np.where(c[:, 2] < 0, c[:, 2] / 0.6, c[:, 2] / 0.3), tilt / np.radians(5)]
            for k, (m, s, far) in self.ZONE.items():
                z = Z == k
                if z.any():
                    out.append(np.sqrt((r[:, z] ** 2).sum(1)) / s)
                    if far:
                        out.append(np.maximum(d[:, z].min(1) - m - 0.02, 0) / far)
            return np.stack(out, 1)

        w, K, c = solve(res, np.array([0.4, 0.2, 0.4]), np.zeros((len(attrs) + 1, 3)), V, (UP, BACK, TILT), h.weight, rounds=rounds)
        self.w, self.K, self.attrs, self.cost = w, K, attrs, c
        d, c, t = look(w, V @ K)
        self.gaps = np.stack([d[:, Z == k].min(1) * 10 if (Z == k).any() else np.full(len(d), 99.0) for k in range(5)], 1)
        self.off, self.tilt = c, t
        return self

    def settle(self):
        """Makes the seat that all heads want part of the shape itself, and draws the temples to it anew."""
        self.head["seat"] = {**self.head.get("seat", {}), self.f.name: self.K[0].tolist()}
        self.K = np.vstack([np.zeros(3), self.K[1:]])
        self.f, self.parts = self.make(self.head)
        return self

    def borne(self, P):
        """Points of the front on every head."""
        A = self.h.bones[:, [BONES.index(b) for b in CARRY]]
        return moved(A, self.w, turned(P, self.h.values(self.attrs) @ self.K, self.pivot))

    def temple(self, attrs):
        """The left temple: its ear end stays with the skin at the ear, its middle clears the side of the head, which widens with
        the bone skull_l_side (its share is found for the middle and for the ear)."""
        h = self.h
        rows = [(dense(q.p, e), dense(q.along[:, None], e)[:, 0]) for q in self.parts if q.zone == "temple" for e in [between(q.p, q.tri, 0.3)]]
        P, b = np.concatenate([r[0] for r in rows]), np.concatenate([r[1] for r in rows])
        k = b > 0.05
        P, b = thin(P[k], b[k], 500)
        ear, t, S = b > 0.93, np.clip(b, 0, 1)[:, None], share(b)
        near = np.sqrt(((h.skin[0][:, None] - P[ear][None]) ** 2).sum(-1)).min(1)
        pull = np.exp(-(near / 0.4) ** 2) * (h.skin[0][:, 0] > 0)
        goal = np.einsum("v,hvi->hi", pull / pull.sum(), h.skin - h.skin[0])
        c = P[ear].mean(0)
        mid, skull = ([moved(h.bones[:, [BONES.index(n)]], np.ones(1), p) for p in (P, c[None])] for n in ("head_mid", "skull_l_side"))
        V, R, base = h.values(attrs), hats(b), self.borne(P) * (1 - t) + mid[0] * t
        wide = skull[0] - mid[0]

        def place(w, U):
            Q = base + wide * (S @ w)[None, :, None] + U[:, None, :3] * t
            Q[..., 0] += U[:, 3:] @ R.T
            return Q

        def res(w, U):
            d = look_up(h.side, h.lo[1], STEP, place(w, U))
            e, s = np.minimum(d[:, ear] + 0.03, 0), np.minimum(d[:, ~ear] - 0.03, 0)
            off = (mid[1] + (skull[1] - mid[1]) * w[1])[:, 0] + U[:, :3] - c - goal
            return np.c_[off / [0.15, 0.15, 0.5], np.sqrt((e ** 2).sum(1)) / 0.06, np.sqrt((s ** 2).sum(1)) / 0.04, np.maximum(d[:, ear].min(1) - 0.02, 0) / 0.12, U[:, 3:] / 0.4]

        # narrow heads with close ears hold a temple hardest, so they count more here. On ordinary heads mostly fewer ears are cut for
        # it, but the deepest cut among them grew by up to a millimetre.
        w, K, cost = solve(res, np.array([0.1, 0.2]), np.zeros((len(attrs) + 1, 6)), V, [0.1] * 6, np.where(h.kind == 3, 3.0, h.weight), whole=False)
        d = look_up(h.side, h.lo[1], STEP, place(w, V @ K)) * 10
        self.ear_w, self.ear_K, self.ear_attrs, self.ear_cost = w, K, attrs, cost
        self.sides = np.stack([d[:, ~ear].min(1), d[:, ear].min(1)], 1)
        return self

    def pads(self, attrs):
        """The left nose pad slides on its arm until it touches the skin."""
        h, q = self.h, [q for q in self.parts if q.chart == "pad"][0]
        P, n = dense(q.p, between(q.p, q.tri, 0.2)), q.info["slide"]
        A, V = h.bones[:, [BONES.index(b) for b in CARRY]], h.values(attrs)
        T, M = h.values(self.attrs) @ self.K, np.einsum("b,hbij->hij", self.w, A)
        base, way = moved(A, self.w, turned(P, T, self.pivot)), M[:, :3, :3] @ n

        def gap(U):
            return look_up(h.front, h.lo[0], STEP, base + U[:, None, :1] * way[:, None])

        def res(w, U):
            d = gap(U).min(1)
            return np.c_[np.minimum(d + 0.03, 0) / 0.03, np.maximum(d, 0) / 0.08, U / 0.5]

        _, K, cost = solve(res, np.ones(1), np.zeros((len(attrs) + 1, 1)), V, [0.1], h.weight, lam=0.1)
        self.pad_K, self.pad_attrs, self.pad_cost, self.pad_gap = K, attrs, cost, gap(V @ K).min(1) * 10
        return self

    def report(self):
        for name, m in (("sliders", self.h.kind == 0), ("several", self.h.kind == 3), ("people", self.h.kind == 2)):
            g = self.gaps[m]
            print("  %-8s" % name, " ".join("%s %.1f/%2.0f%%" % (z, max(0, -g[:, k].min()), 100 * (g[:, k] < -0.5).mean()) for k, z in enumerate(("nose", "brow", "cheek", "lid", "pad")) if g[:, k].min() < 90),
                  "| nose gap %.1f %.1f %.1f" % (np.median(g[:, 0]), np.percentile(g[:, 0], 95), g[:, 0].max()), "| pad gap %.1f %.1f %.1f" % (np.median(g[:, 4]), np.percentile(g[:, 4], 95), g[:, 4].max()) if g[:, 4].min() < 90 else "",
                  "| off the eye: y %.1f z %.1f..%.1f tilt %.1f | lid %.1f" % (np.percentile(np.abs(self.off[m, 1]), 95) * 10, self.off[m, 2].min() * 10, self.off[m, 2].max() * 10, np.degrees(np.percentile(np.abs(self.tilt[m]), 95)), g[:, 3].min()))
            line = lambda n, d: "%s %.1f/%2.0f%% gap %.1f %.1f %.1f" % (n, max(0, -d.min()), 100 * (d < -0.5).mean(), np.median(d), np.percentile(d, 95), d.max())
            print("           ", " | ".join([line(n, self.sides[m, i]) for i, n in enumerate(("side", "ear"))] + ([line("pad", self.pad_gap[m])] if hasattr(self, "pad_gap") else [])))


def main(args):
    sexes = [a for a in args if a in ("male", "female")] or ["male", "female"]
    only = [a for a in args if a not in ("male", "female")]
    store = json.loads(SEATS.read_text()) if SEATS.exists() else {}
    for sex in sexes:
        heads = Heads(sex)
        for make in frames.FRAMES:
            if only and make.__name__ not in only:
                continue
            t = time.time()
            s = Seat(heads, make, landmarks(sex)).front()
            seat = s.K[0]
            s.settle().temple(FRONT + EARS)
            has_pads = any(q.chart == "pad" for q in s.parts)
            if has_pads:
                s.pads(FRONT)
            print("%s, %s: %s; seat %.1f up, %.1f back, %.1f degrees (%.0f s)" % (s.f.name, sex, ", ".join("%s %.2f" % x for x in zip(CARRY, s.w)), seat[0] * 10, seat[1] * 10, np.degrees(seat[2]), time.time() - t))
            s.report()
            r = lambda a: np.round(np.asarray(a, float), 4).tolist()
            ear = dict(zip(("",) + s.ear_attrs, r(s.ear_K)))
            pad = dict(zip(("",) + s.pad_attrs, r(s.pad_K[:, 0]))) if has_pads else {}
            front = dict(zip(FRONT, r(s.K[1:])))
            shapes = {a: {"front": front.get(a, [0, 0, 0]), "ear": ear[a][:3], "bow": ear[a][3:], "pad": pad.get(a, 0)} for a in FRONT + EARS}
            store.setdefault(s.f.name, {})[sex] = {"seat": r(seat), "carry": dict(zip(CARRY, r(s.w))), "skull": r(s.ear_w), "ear": ear[""][:3], "bow": ear[""][3:], "pad": pad.get("", 0), "shapes": shapes}
            SEATS.write_text(json.dumps(store, indent=1) + "\n", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
