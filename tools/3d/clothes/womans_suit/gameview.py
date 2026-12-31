"""Portraits of the woman as the game draws them: the common gameview.py with her body, head, eyes and poses."""
import os
from functools import lru_cache
from pathlib import Path

from hers import hers

# the garments' names for the two shapes of the bust, and the body's
BUST = {"bustsizemin": "bust_size_min", "bustsizemax": "bust_lift"}


@lru_cache(maxsize=None)
def _textures():
    return {p.name.lower(): p for place in (*GARMENTS, ROOT) for p in Path(place).rglob("*.dds")}


def texture_file(folder, name):
    """A texture of an .asset; the game finds it by its name alone (her eyes and her greatcoat use the man's)."""
    return folder / name if (folder / name).exists() else _textures()[name.lower()]


hers(globals(), swap=[
    ('"CWP_GARMENTS", "").split(":")', '"CWP_GARMENTS", "").split(os.pathsep)'),          # a drive letter has a colon
    ("% clip)", "% clip.lower())"),                                                       # her animation files have small letters
    ('"thick", "thin")', '"thick", "thin", "bustsizemin", "bustsizemax")'),
    ("[(bs % k, w) for k, w in c.shapes.items()]", "[(bs % BUST.get(k, k), w) for k, w in c.shapes.items()]"),
    ("p = lambda key: folder / first(s, key)", "p = lambda key: texture_file(folder, first(s, key))"),
    ("cut=kind == 2)", 'cut=kind == 2 or "alpha_to_coverage" in first(s, "shader"))')])
