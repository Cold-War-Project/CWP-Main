"""Bushy eyebrows as a decal on the face.   python brows.py [MOD_ROOT]   or   python brows.py --look OUT.png [DECAL_DIFFUSE]
The game multiplies the skin with the diffuse, by its alpha; normal and properties go by the same alpha. The hair colour
does not touch it, so the brows stay dark under grey hair. Drawn in cm on the face seen from the front, laid out on the
texture by way of the head's own mesh."""
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import LinearNDInterpolator, PchipInterpolator

from skull import HEAD
from build import MOD
from paint import BIG, Sheet
import dds as ddsfile

NAME = "cwp_male_eyebrows_bushy_01"
FOLDER = "gfx/models/portraits/decals/cwp_eyebrows"
SIZE = 512
# his left half: (x, y) in cm; the eye's middle is at 3.4, 46.7, the fold of the lid at y 47.5, the ridge of the brow at 48.4
TOP = [(0.45, 48.35), (0.9, 48.75), (2.0, 49.1), (3.4, 49.35), (4.5, 49.05), (5.2, 48.45), (5.7, 47.85)]
LOW = [(0.45, 48.05), (0.9, 47.9), (2.0, 48.0), (3.4, 48.35), (4.5, 48.2), (5.2, 47.8), (5.7, 47.5)]
TURN = [(0.45, 5), (1.0, 25), (2.0, 55), (3.4, 78), (4.6, 100), (6.1, 128)]     # degrees from straight up, outwards
DARK = np.array([0.20, 0.135, 0.085])

UV = np.asarray(HEAD.uv[0] if isinstance(HEAD.uv, (list, tuple)) else HEAD.uv)
_k = (HEAD.p[:, 2] < -4) & (HEAD.p[:, 1] > 44) & (HEAD.p[:, 1] < 53) & (HEAD.n[:, 2] < 0.1)
_uv = LinearNDInterpolator(HEAD.p[_k][:, :2], UV[_k])


def paint(seed=1, count=430):
    rng = np.random.default_rng(seed)
    top, low, turn = (PchipInterpolator(*np.array(a, float).T) for a in (TOP, LOW, TURN))
    s = Sheet(SIZE)
    for side in (1, -1):
        x = rng.uniform(TOP[0][0], TOP[-1][0], count)
        v = rng.beta(1.15, 1.5, count)                       # roots rather low, the hair stands up from there
        y = low(x) + (top(x) - low(x)) * v
        L = rng.uniform(0.55, 1.05, count) * np.interp(x, [0.4, 1.2, 4.5, 6.1], [.75, 1, 1, .8])
        a0, bend = np.radians(turn(x) + rng.normal(0, 15, count)), np.radians(rng.uniform(5, 32, count))
        steps = 8
        path = [np.stack([x, y], 1)]
        for i in range(steps):
            a = a0 + bend * (i / steps) ** 1.3
            path.append(path[-1] + np.stack([np.sin(a), np.cos(a)], 1) * (L / steps)[:, None])
        Q = np.stack(path, 1)
        far = np.maximum(Q[..., 1] - top(np.clip(Q[..., 0], TOP[0][0], TOP[-1][0])), low(np.clip(Q[..., 0], LOW[0][0], LOW[-1][0])) - Q[..., 1])
        Q[..., 0] *= side
        pts, wide, lum, deep = [], [], [], []
        for i in range(count):
            out = np.nonzero(far[i] > rng.uniform(0.0, 0.42))[0]
            m = max(3, out[0] + 1) if len(out) else steps + 1
            p = _uv(Q[i, :m]) * SIZE
            if not np.isfinite(p).all():
                continue
            z, t = rng.random(), np.linspace(0, 1, m)
            pts.append(p)
            wide.append((0.80 - 0.30 * z) * np.clip((1.05 - t) / 0.55, 0.3, 1))
            lum.append(np.full(m, 0.55 + 0.75 * z ** 2) * rng.normal(1, .12))
            deep.append(z * 6)
        s.strands(pts, wide, lum, deep, (0, 0, SIZE, SIZE))
    dif, nor, pro = s.finish(light=1.0, bump=0.55)
    a = dif[..., 3] / 255
    tone = np.clip(dif[..., :3].mean(-1) / 255 / 0.91, 0.3, 1.5)
    rgb = np.where(a[..., None] > 0, DARK * tone[..., None], DARK)
    # hairs thinner than a pixel cover more than their share, as the roots do between them
    dif = np.concatenate([np.clip(rgb, 0, 1), np.clip(a[..., None] * 1.05, 0, 1)], -1) * 255
    nor[..., 2] = 255
    pro = np.stack([np.zeros_like(a)] * 3 + [np.full_like(a, 0.70)], -1) * 255
    return dif, nor, pro


def build(mod=MOD):
    out = Path(mod) / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    for key, im in zip(("diffuse", "normal", "properties"), paint()):
        ddsfile.save(out / ("%s_%s.dds" % (NAME, key)), im, "DXT5")


def skinned(diffuse, folder):
    """The head's diffuse and normal with the decal on them, for the preview. Written to folder, never into the mod."""
    from gameview import ROOT, dds, lin
    from PIL import Image
    a = lambda p: np.array(dds(str(p))[0][0], float) / (255 if np.array(dds(str(p))[0][0]).max() > 1.5 else 1)
    base = ROOT + "male_head/male_head_"
    D, N, d = a(base + "01_diffuse.dds"), a(base + "01_normal.dds"), a(diffuse)
    big = lambda im: np.stack([np.asarray(Image.fromarray(im[..., i].astype("float32")).resize(D.shape[1::-1], Image.BILINEAR)) for i in range(4)], -1)
    d = big(d)
    w = d[..., 3:]
    g = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    L = lin(D[..., :3])
    D[..., :3] = g(L * (1 - w) + L * lin(np.clip(d[..., :3], 0, 1)) * w)
    n = str(diffuse).replace("_diffuse", "_normal")
    if Path(n).exists() and N.shape == D.shape:
        m = big(a(n))
        N[..., [1, 3]] = np.clip(N[..., [1, 3]] + (m[..., [1, 3]] - 0.5) * w, 0, 1)
    out = Path(folder)
    ddsfile.save(out / "brow_diffuse.dds", np.clip(D, 0, 1) * 255, "DXT5")
    ddsfile.save(out / "brow_normal.dds", np.clip(N, 0, 1) * 255, "DXT5")
    return str(out / "brow_diffuse.dds"), str(out / "brow_normal.dds")


def look(out, diffuses, cases=("plain", "happy", "old"), hair="cwp_male_hair_swept_back_peak_01", colour="grey"):
    import faces
    import heads
    from body import WORK
    from gameview import picture, sheet
    from skull import WORK as W
    ims = []
    for i, d in enumerate(diffuses):
        f = Path(W) / ("brow%d" % i)
        f.mkdir(exist_ok=True)
        dif, nor = skinned(d, f)
        for case in cases:
            c = heads.character(case, hair + "_entity", colour)
            c.parts = [(k, {**a, "diffuse": dif, "normal": nor} if k == "head" else a) for k, a in c.parts]
            ims += [picture([c], "camera_head", (380, 330), turn=t, zoom=2.6, shift=(0, 0.02)) for t in (0, 40)]
    sheet(ims, 2 * len(cases)).save(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--look"]:
        look(sys.argv[2], sys.argv[3:] or [MOD / FOLDER / (NAME + "_diffuse.dds")])
    else:
        build(*sys.argv[1:2])
