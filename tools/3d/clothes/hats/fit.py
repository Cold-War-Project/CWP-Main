"""How well the finished hats sit, measured from their files, and the same for three of vanilla's.

    python3 fit.py [hat ...]                                two tables, in millimetres (a hat of build.py, or any accessory)
    python3 fit.py --worst FOLDER [hat ...]                 and pictures of the heads where each sits worst

Heads: those of heads.py which seat.py has not seen: every slider alone at both ends, ageing, fat and gaunt, and 260 people drawn from
vanilla's ethnicities, each in a frame of an idle or an emotion clip.
  skin     how far skin comes out through the hat, and on how many heads more than 1 mm
  hair     the same for the haircuts that the tag of the hat (cap1, pope_cap1) leaves of vanilla's european_hairstyles, each as often as that gene draws it
           (men: share of them with more than 1 mm). On a hat without a brim hair that hangs out over its lower edge counts too
  gap      from the forehead to the nearest part of the hat; a hat that touches has 0
  eyes     how much higher over the eyes it sits than on the plain head (minus: lower)
  tilt     by how much it leans forward or back against the head; bend: how far a point is from where a stiff hat would have it
Seen counts what one can see from the front and the sides at the height of the eyes, and from all round and 35 degrees above them.
The second table has every haircut by itself, for people: on how many heads more than 1 mm comes through, and the most.
"""
import sys
from pathlib import Path

import numba as nb
import numpy as np
from scipy.spatial import cKDTree

from build import COLOURS
from hatview import SUIT, Head, accessories, beside, chosen, dds, every, find, first, picture, read_mesh
from heads import Heads
from seat import borne

VANILLA = ("male_headgear_european_common_01", "male_headgear_european_common_02", "male_headgear_balkan_fur_01")      # bowler, executive hat, fur hat
CUTS = {"cap1": {"male_hair_european_05": 5, "male_hair_european_03": 3, "male_hair_european_04": 1, "male_hair_european_10": 1, "male_hair_european_12": 1},
        "pope_cap1": {"male_hair_european_05": 7, "male_hair_european_08": 3, "male_hair_european_13": 1}}
# what all Africans get, half of the East Asians, all Indians; the last two have no flattened version, so every hat of the game has them in full
OTHERS = ("male_hair_african_01", "male_hair_chinese_01", "male_hair_indian_02")
MIDDLE = np.array([0.0, 48.5, 0.3])                                  # all of hat, skull and hair can be seen from here
LOW, FINE = -25, 1.0                                                 # the map of a hat: lowest elevation, degrees to a step
VIEWS = np.array([[np.sin(a), up, -np.cos(a)] for up, turns in ((0.10, (-90, -60, -35, 0, 35, 60, 90)), (0.70, range(0, 360, 45))) for a in np.radians(turns)])
CELL, WIDE = 0.3, 120                                                # and seen from above: cm to a cell, cells to a side


@nb.njit(parallel=True, cache=True)
def hits(D, tri, near):
    """Along each direction D from the middle: the farthest outer face of the hat that is nearer than `near`, or 0."""
    out = np.zeros(len(D))
    for i in nb.prange(len(D)):
        d = D[i]
        for t in range(len(tri)):
            a, b, c = tri[t, 0], tri[t, 1], tri[t, 2]
            e1, e2 = b - a, c - a
            n = np.cross(e1, e2)
            k = (n * d).sum()
            if k <= 1e-9:
                continue
            r = (n * a).sum() / k
            if r <= out[i] or r > near[i]:
                continue
            q = r * d - a
            u, v = (np.cross(q, e2) * n).sum() / (n * n).sum(), (np.cross(e1, q) * n).sum() / (n * n).sum()
            if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                out[i] = r
    return out


@nb.njit(parallel=True, cache=True)
def seen(P, tri, D):
    """Whether a point can be seen from any of the directions D past the hat's triangles."""
    out = np.zeros(len(P), np.bool_)
    for i in nb.prange(len(P)):
        for d in D:
            free = True
            for t in range(len(tri)):
                a = tri[t, 0]
                e1, e2, s = tri[t, 1] - a, tri[t, 2] - a, P[i] - a
                h = np.cross(d, e2)
                k = (e1 * h).sum()
                if abs(k) < 1e-9:
                    continue
                u, q = (s * h).sum() / k, np.cross(s, e1)
                v = (d * q).sum() / k
                if u >= 0 and v >= 0 and u + v <= 1 and (e2 * q).sum() / k > 1e-3:
                    free = False
                    break
            if free:
                out[i] = True
                break
    return out


def ways(p):
    """Azimuth and elevation (degrees) and distance from the middle."""
    q = np.asarray(p) - MIDDLE
    return np.degrees(np.arctan2(q[..., 0], -q[..., 2])) % 360, np.degrees(np.arctan2(q[..., 1], np.hypot(q[..., 0], q[..., 2]))), np.linalg.norm(q, axis=-1)


def tag(hat):
    return next((t for t in accessories()[hat][0] if t in CUTS), "cap1")


class Worn:
    """A hat as the game loads it."""

    def __init__(self, name, heads):
        self.name, self.h = name, heads
        folder, tree, ent = find(chosen(name, {"cap1"}))
        px = next(p for p in tree if p[0] == "pdxmesh" and first(p[1], "name") == first(ent, "pdxmesh"))[1]
        load = lambda f: read_mesh(str(folder / f))
        m = [q for q in load(first(px, "file")) if "alpha" not in str(q.name)]
        self.p, n = np.concatenate([q.p for q in m]), np.concatenate([q.n for q in m])
        o = np.r_[0, np.cumsum([len(q.p) for q in m])]
        self.tri, self.ix, self.w, self.bones = np.concatenate([q.tri + k for q, k in zip(m, o)]), np.concatenate([q.ix for q in m]), np.concatenate([q.w for q in m]), m[0].bones
        self.w = np.where(self.ix < 0, 0, self.w)
        self.w = self.w / self.w.sum(1, keepdims=True)
        T = self.p[self.tri]
        k = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * n[self.tri].sum(1)).sum(1)
        self.tri[k < 0] = self.tri[k < 0][:, ::-1]                   # some tools wind the other way: outside is where the normals point
        file = {first(b, "id"): first(b, "type") for b in every(px, "blend_shape")}
        self.shapes = []
        for a in every(ent, "attribute"):
            if first(a, "name") in heads.attr:
                self.shapes.append((heads.attr.index(first(a, "name")), np.concatenate([q.p for q in load(file[first(a, "blend_shape")])]) - self.p))
        self.map()

    def map(self):
        az, el = np.meshgrid(np.arange(0, 360, FINE), np.arange(LOW, 90, FINE), indexing="ij")
        a, e = np.radians(az).ravel(), np.radians(el).ravel()
        D = np.stack([np.cos(e) * np.sin(a), np.sin(e), -np.cos(e) * np.cos(a)], -1)
        A, E, R = ways(self.h.rest)
        skull = np.zeros(az.shape)                                   # how far the skin is, so that no rolled brim is taken for the crown
        np.maximum.at(skull, ((A / FINE).astype(int) % az.shape[0], np.clip(((E - LOW) / FINE).astype(int), 0, az.shape[1] - 1)), R)
        far = cKDTree(np.stack([np.cos(np.radians(E)) * np.sin(np.radians(A)), np.sin(np.radians(E)), -np.cos(np.radians(E)) * np.cos(np.radians(A))], -1))
        near = R[far.query(D)[1]] + np.where(np.degrees(e) < 35, 3.6, 9.0)
        self.R = hits(D, self.p[self.tri] - MIDDLE, near).reshape(az.shape)
        dots = self.spread(200000)
        dots = dots[self.room(dots) < -0.25]                         # the brim alone: what stands off the crown
        high = np.full((WIDE + 2, WIDE + 2), -99.0)
        np.maximum.at(high, self.cell(dots), dots[:, 1])
        for _ in range(4):                                           # and on to the crown, where a steep brim is hard to tell from it
            high = np.where(high > -99, high, np.maximum.reduce([np.roll(high, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)]))
        self.high = high

    @staticmethod
    def cell(p):
        return tuple(np.clip((p[..., k] / CELL + WIDE / 2).astype(int), 0, WIDE + 1) for k in (0, 2))

    def spread(self, n):
        """About n points all over the hat."""
        T = self.p[self.tri]
        area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        t = np.repeat(np.arange(len(T)), np.ceil(area / area.sum() * n).astype(int))
        a, b = np.random.default_rng(1).random((2, len(t)))
        a, b = np.where(a + b > 1, 1 - a, a)[:, None], np.where(a + b > 1, 1 - b, b)[:, None]
        return T[t, 0] * (1 - a - b) + T[t, 1] * a + T[t, 2] * b

    def out(self, q):
        """How far points stand out of the hat, 0 for those inside, under its brim, below its edge, or hidden behind it from all VIEWS. Through
        the brim counts what is above it."""
        r = self.room(q)
        d = np.where(r > 90, 0, np.clip(np.minimum(-r, q[..., 1] - self.high[self.cell(q)]), 0, None))
        k = d > 0.1
        if k.any():
            d[~k] = 0
            d[k] *= seen(np.ascontiguousarray(q[k]), self.p[self.tri], VIEWS)
        return d

    def room(self, q):
        """How far points (in the hat's own place on the plain head) are under its outside; large where no hat is above them."""
        a, e, r = ways(q)
        i, j = a / FINE, (e - LOW) / FINE
        i0, j0 = np.floor(i).astype(int), np.clip(np.floor(j).astype(int), 0, self.R.shape[1] - 2)
        n, u, v = self.R.shape[0], i - i0, np.clip(j - j0, 0, 1)
        c = [self.R[(i0 + x) % n, j0 + y] for x, y in ((0, 0), (1, 0), (0, 1), (1, 1))]
        R = c[0] * (1 - u) * (1 - v) + c[1] * u * (1 - v) + c[2] * (1 - u) * v + c[3] * u * v
        return np.where((np.minimum.reduce(c) > 0) & (e > LOW), R - r, 99.0)

    def back(self, x, rest):
        """Points x of every head (moved with skin or hair) as the hat sees them on the plain head."""
        near = cKDTree(self.p).query(rest)[1]
        at = [self.h.bones.index(b.split(":")[-1]) if b.split(":")[-1] in self.h.bones else -1 for b in self.bones]
        B = np.concatenate([self.h.bone, np.broadcast_to(np.eye(4), (len(x), 1, 4, 4))], 1)[:, :, :3]
        ix, out = np.array(at)[np.maximum(self.ix, 0)], np.empty_like(x)
        used, inv = np.unique(near, return_inverse=True)
        M = np.einsum("vk,hvkij->hvij", self.w[used], B[:, ix[used]])
        inverse, y = np.linalg.inv(M[..., :3]), x - M[..., 3][:, inv]
        out = np.einsum("hnij,hnj->hni", inverse[:, inv], y)
        for a, d in self.shapes:
            out -= self.h.value[:, a][:, None, None] * d[near]
        return out

    def moved(self):
        P = self.p + sum(self.h.value[:, a][:, None, None] * d for a, d in self.shapes) if self.shapes else np.broadcast_to(self.p, (len(self.h.names),) + self.p.shape)
        at = [self.h.bones.index(b.split(":")[-1]) if b.split(":")[-1] in self.h.bones else -1 for b in self.bones]
        B = np.concatenate([self.h.bone, np.broadcast_to(np.eye(4), (len(P), 1, 4, 4))], 1)[:, :, :3]
        M = np.einsum("vk,hvkij->hvij", self.w, B[:, np.array(at)[np.maximum(self.ix, 0)]])
        return np.einsum("hvij,hvj->hvi", M[..., :3], P) + M[..., 3]


INNER = np.array([[1, 1, 1], [1.8, 0.6, 0.6], [0.6, 1.8, 0.6], [0.6, 0.6, 1.8]]) / 3      # places within a triangle


def cut(name, worn):
    """A haircut under a low hat: its corners, their bones, and places within its triangles where strands are painted, not the empty rim of a card."""
    folder, tree, ent = find(chosen(name, {worn}))
    px = next(p for p in tree if p[0] == "pdxmesh" and first(p[1], "name") == first(ent, "pdxmesh"))[1]
    looks, out = every(px, "meshsettings"), []
    for i, q in enumerate(read_mesh(str(folder / first(px, "file")))):
        w = np.where(q.ix < 0, 0, q.w)
        a = dds(str(beside(folder, first(looks[min(i, len(looks) - 1)], "texture_diffuse"))))[0][1][..., 3]
        uv = np.einsum("kc,tcd->tkd", INNER, q.uv[0][q.tri]) % 1
        full = a[(uv[..., 1] * a.shape[0]).astype(int), (uv[..., 0] * a.shape[1]).astype(int)] > 0.5
        t, k = np.nonzero(full)
        out.append((q.p, q.ix, w / w.sum(1, keepdims=True), q.bones, q.tri[t], INNER[k]))
    return out


def measure(name, h):
    """{measure: a number for every head} in millimetres and degrees."""
    worn = tag(name)
    mine = CUTS[worn]
    cuts = [*mine, *OTHERS]
    q = Worn(name, h)
    covered = np.nonzero(q.room(h.rest) < 6)[0]
    skin = q.back(h.p[:, covered], h.rest[covered])
    stand = q.out(skin)
    out = {"skin": stand.max(1) * 10}
    out["where"] = h.rest[covered][stand.argmax(1)]
    through = np.zeros((len(cuts), len(h.names)))
    for i, k in enumerate(cuts):
        for p, ix, w, bones, tri, share in cut(k, worn):
            spots = np.einsum("nc,ncd->nd", share, p[tri])
            near = q.room(spots) < 3
            if near.any():
                used, t = np.unique(tri[near], return_inverse=True)
                x = borne(h, p[used], ix[used], w[used], bones)
                x = np.einsum("nc,hncd->hnd", share[near], x[:, t.reshape(-1, 3)])
                through[i] = np.maximum(through[i], q.out(q.back(x, spots[near])).max(1) * 10)
    out["cuts"], own = through, through[: len(mine)]
    out["hair"], out["cut"] = own.max(0), np.array(cuts)[own.argmax(0)]
    out["men"] = np.array([*mine.values()]) @ (own > 1) / sum(mine.values()) * 100
    # ---- the hat itself
    P, rest = q.moved(), q.p
    s = h.rest
    front = np.nonzero((np.abs(s[:, 0]) < 5) & (s[:, 2] < -6.5) & (q.room(s) < 6))[0]
    face = q.spread(60000)
    some = (face[:, 2] < -5) & (np.abs(face[:, 0]) < 7)
    near = cKDTree(face[some])
    out["gap"] = np.array([near.query(k)[0].min() for k in skin[:, np.isin(covered, front)]]) * 10
    low = np.nonzero((np.abs(rest[:, 0]) < 2.5) & (rest[:, 2] < -8) & (rest[:, 2] > -12.5))[0]
    low = low[rest[low, 1] < rest[low, 1].min() + 1.0]
    out["eyes"] = ((P[:, low, 1] - rest[low, 1]).mean(1) - (h.eye[:, 1] - h.eye[0, 1])) * 10
    A, B = P - P.mean(1, keepdims=True), rest - rest.mean(0)
    u, _, vt = np.linalg.svd(np.einsum("hni,nj->hij", A, B))
    d = np.ones((len(P), 3))
    d[:, 2] = np.linalg.det(u @ vt)
    R = (u * d[:, None]) @ vt
    left = np.einsum("hnj,hji->hni", A, R) - B                       # what no turn explains; a wider size is no bend
    left[..., 0] -= (left[..., 0] * B[:, 0]).sum(1, keepdims=True) / (B[:, 0] ** 2).sum() * B[:, 0]
    out["tilt"], out["bend"] = np.degrees(np.arctan2(R[:, 1, 2], R[:, 2, 2])), np.linalg.norm(left, axis=-1).max(1) * 10
    return out


def table(names, h):
    print("%-34s %-8s %13s %15s %11s %17s %11s %9s" % ("", "", "skin", "hair", "gap", "eyes", "tilt", "bend"))
    print("%-34s %-8s %6s %6s %7s %7s %5s %5s %5s %5s %5s %5s %5s %9s" % ("", "", "most", "heads", "most", "men", "50%", "95%", "5%", "50%", "95%", "95%", "most", "most"))
    got = {}
    for n in names:
        r = got[n] = measure(n, h)
        for kind, k in (("sliders", h.kind == 0), ("people", h.kind == 2)):
            q = lambda a, *p: tuple(np.percentile(a[k], p))
            print("%-34s %-8s %6.1f %5.0f%% %7.1f %6.0f%% %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f %9.1f" % (
                (n if kind == "sliders" else "", kind, r["skin"][k].max(), 100 * (r["skin"][k] > 1).mean(), r["hair"][k].max(), r["men"][k].mean()) + q(r["gap"], 50, 95)
                + q(r["eyes"], 5, 50, 95) + (np.percentile(np.abs(r["tilt"][k]), 95), np.abs(r["tilt"][k]).max(), r["bend"][k].max())), flush=True)
    print("\nhair by cut: heads, most")
    for n, r in got.items():
        print("%-34s %s" % (tag(n), " ".join("%12s" % k.replace("male_hair_", "") for k in (*CUTS[tag(n)], *OTHERS))))
        t = r["cuts"][:, h.kind == 2]
        print("%-34s %s" % (n, " ".join("%6.0f%% %4.1f" % x for x in zip(100 * (t > 1).mean(1), t.max(1)))))
    print()
    return got


def main(args):
    folder = None
    if "--worst" in args:
        i = args.index("--worst")
        folder = Path(args[i + 1])
        args = args[:i] + args[i + 2 :]
    h = Heads("test")
    one = {k: "cwp_hat_%s_%s" % (k, colours[0]) for k, colours in COLOURS.items()}      # the colours of a hat share its mesh
    got = table([one.get(k, k) for k in args] or [*VANILLA, *one.values()], h)
    for n, r in got.items():
        worst = np.argsort(-(r["skin"] * 3 + r["hair"]))[:3]
        print("%-34s worst: %s" % (n, "; ".join("%s: skin %.1f at (%.0f, %.0f, %.0f), hair %.1f %s, eyes %.0f, tilt %.1f" % (h.names[i], r["skin"][i], *r["where"][i], r["hair"][i], r["cut"][i][10:], r["eyes"][i], r["tilt"][i]) for i in worst)))
    if folder:
        pictures(got, h, folder)


def pictures(got, h, folder):
    from PIL import Image, ImageDraw
    from heads import SETS
    from hatview import CROWN
    rows, folder = SETS["test"](), Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for n, r in got.items():
        pick = {"skin": r["skin"].argmax(), "hair": r["hair"].argmax(), "low": r["eyes"].argmin(), "high": r["eyes"].argmax(), "tilt": np.abs(r["tilt"]).argmax()}
        w = Image.new("RGB", (5 * 366 - 6, 2 * 366 - 6), (24, 27, 30))
        for i, (what, k) in enumerate(pick.items()):
            _, s, clip, frame = rows[k]
            for j, turn in enumerate((20, 80)):
                c = Head(s, clip, frame)
                c.hair(chosen(r["cut"][k], {tag(n)}), (0.12, 0.93))
                c.wear(SUIT + "_entity", row=0.1)
                c.wear(chosen(n, {"cap1"}), tags=(), row=0.1)
                im = picture([c], CROWN, (360, 360), ss=2, turn=turn)
                ImageDraw.Draw(im).text((6, 4), "%s: %s" % (what, h.names[k]), fill=(255, 230, 120))
                w.paste(im, (i * 366, j * 366))
        w.save(folder / ("fit-%s.png" % n))


if __name__ == "__main__":
    main(sys.argv[1:])
