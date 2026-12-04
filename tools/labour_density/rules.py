"""The labour-density rule's constants and the class table (classes.tsv)."""
from __future__ import annotations

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = os.path.join(HERE, "classes.tsv")

HEADCOUNT = {"L": 10000, "M": 5000, "K": 2500}          # jobs a level
TARGET = {"L": 150.0, "M": 300.0, "K": 600.0}            # VA a 1,000 workers a week at base prices
BAND = (0.7, 1.4)                                         # band around the target
SKILL = {                                                 # profession shares of the first base PM
    "S1": {"laborers": 0.65, "machinists": 0.30, "engineers": 0.05},
    "S2": {"laborers": 0.35, "machinists": 0.50, "engineers": 0.15},
    "S2a": {"laborers": 0.35, "machinists": 0.50, "academics": 0.15},
}
S0_LABORERS = 0.90                                        # S0: laborers 90%, the rest the PM's own other types
RESOURCE_ROUND = 500                                      # resource-bound headcounts move into band in steps of 500


def load_classes(path=CLASSES):
    out, head = {}, None
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.rstrip("\n").split("\t")
        if head is None:
            head = cols
            continue
        r = dict(zip(head, cols))
        out[r["building"]] = r
    return out


def band(cls):
    t = TARGET[cls]
    return t * BAND[0], t * BAND[1]


def into_band(v, cls):
    """VA a worker moved to the nearest band edge (unchanged inside the band)."""
    lo, hi = band(cls)
    return min(max(v, lo), hi)


def resource_headcount(jobs, v, cls):
    """Resource-bound: level output is fixed, so headcount moves until VA a worker is in band (steps of 500,
    rounded toward the inside of the band)."""
    lo, hi = band(cls)
    va_level = v * jobs / 1000.0
    if v > hi:
        return int(math.ceil(va_level / hi * 1000 / RESOURCE_ROUND) * RESOURCE_ROUND)
    if v < lo:
        return int(math.floor(va_level / lo * 1000 / RESOURCE_ROUND) * RESOURCE_ROUND)
    return int(jobs)
