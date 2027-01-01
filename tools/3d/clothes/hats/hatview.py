"""headview.py for hats. It adds what hats need and changes nothing there:

    from hatview import *
    c = dressed("male_headgear_european_common_01", hair="male_hair_european_03", sliders={"head_width": 1})
    picture([c], FACE, (600, 600), turn=40).save("x.png")

dressed() takes the names of accessories, not of entities, and does what the game does with their tags: a hat that sets
"cap1" swaps the haircut for its flattened version, "no_hair" takes it away. Accessories are read from the game, from this
mod, and from the folders in CWP_MORE (other checkouts of the mod, only read; the path separator of the system between them).
Textures are found by their name alone, as the game finds them, and BC7 can be read.
"""
import os
import sys
from functools import lru_cache
from pathlib import Path

sys.path += [p for p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "glasses")) if p not in sys.path]

import numpy as np

import headview
from headview import *                                               # noqa: F401,F403
from headview import GAME, MOD, ROOT, Head, every, first, gv, script

MORE = [Path(p) for p in os.environ.get("CWP_MORE", "").split(os.pathsep) if p]
gv.GARMENTS += [p / "gfx/models/portraits" for p in MORE if p / "gfx/models/portraits" not in gv.GARMENTS]
SUIT = "cwp_male_suit_two_button_01_charcoal"
CROWN = dict(pos=(120, 6, 0), node="bn_h_head_mid", look=(0, 6, 0), lnode="bn_h_head_mid", fov=19)     # the whole hat and the chin


# ---------------------------------------------------------------- textures
@lru_cache(maxsize=None)
def _index():
    return {p.name.lower(): p for root in (Path(ROOT), *gv.GARMENTS) for p in root.rglob("*.dds")}


def beside(folder, name):
    here = Path(folder) / name
    return here if here.exists() else _index().get(os.path.basename(name).lower(), here)


_plain_dds = headview.dds


@lru_cache(maxsize=None)
def dds(path):
    """BC7 has no reader of ours: Pillow opens its top level, and the smaller ones are averaged."""
    with open(path, "rb") as f:
        new = f.read(128)[84:88] == b"DX10"
    if not new:
        return _plain_dds(path)
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255
    out = [np.ascontiguousarray(a)]
    while max(out[-1].shape[:2]) > 1:
        a = out[-1]
        a = (a[0::2] + a[1::2]) / 2 if a.shape[0] > 1 else a
        a = (a[:, 0::2] + a[:, 1::2]) / 2 if a.shape[1] > 1 else a
        out.append(np.ascontiguousarray(a))
    return [out]


headview.beside, headview.dds, gv.dds = beside, dds, dds


# ---------------------------------------------------------------- accessories and their tags
@lru_cache(maxsize=None)
def accessories():
    """{name: (tags it sets, [(tags it needs, entity or None)])}"""
    out = {}
    for root in (GAME, MOD, *MORE):
        for path in sorted((root / "gfx/portraits/accessories").glob("*.txt")):
            for name, body in script(path):
                if isinstance(body, list):
                    split = lambda s: tuple(t.strip() for t in (s or "").split(",") if t.strip())
                    out[name] = split(first(body, "set_tags")), [(split(first(e, "required_tags")), first(e, "entity")) for e in every(body, "entity")]
    return out


def chosen(name, tags):
    """The entity an accessory shows while these tags are set: the first line whose tags are all there."""
    if name.endswith("_entity"):
        return name
    return next((e for need, e in accessories()[name][1] if set(need) <= set(tags)), None)


def dressed(hat=None, hair=None, beard=None, more=(), sliders=None, clip="idle1_1", frame=60, suit=SUIT, colour=(0.1, 0.55), row=0.0, palette=0, pattern=0, **kw):
    """A man with a hat, haircut, beard or moustache and other things (glasses), each by the name of its accessory."""
    c = Head(sliders or {}, clip=clip, frame=frame, **kw)
    worn = [n for n in (hat, suit, *more) if n]
    tags = {t for n in worn if not n.endswith("_entity") for t in accessories()[n][0]}
    c.hat_tags = tags
    for n in (hair, beard):
        e = n and chosen(n, tags)
        if e:
            c.hair(e, colour)
    for n in worn:
        t = [t for t in (() if n.endswith("_entity") else accessories()[n][0]) if t.startswith("shrink")]
        e = chosen(n, tags)
        if e:
            c.wear(e, tags=t, row=row, palette=palette, pattern=pattern)
    return c
