"""What the Soviet tunics have painted on them alike: piping, the star on their buttons, an order, medal ribbons. (Boards: boards.py.)"""
import numpy as np

from cloths import SILVER
from surface import unit

WHITE, RED, GOLD, GREEN, SKY, PURPLE, ORANGE, BLACK, SAND = ((0.80, 0.78, 0.71), (0.47, 0.065, 0.075), (0.66, 0.47, 0.10), (0.085, 0.215, 0.115), (0.30, 0.46, 0.64),
                                                             (0.29, 0.13, 0.31), (0.66, 0.30, 0.07), (0.055, 0.055, 0.06), (0.52, 0.42, 0.27))
GREY, YELLOW, BLUE, DARK, ENAMEL = (0.50, 0.49, 0.44), (0.66, 0.50, 0.10), (0.10, 0.19, 0.40), (0.33, 0.050, 0.060), (0.42, 0.018, 0.028)
# ribbons of orders and medals, in the order they were worn; stripes from the middle outwards, each up to this share of the half width
MEDALS = dict(L=((0.72, RED), (0.80, GOLD), (0.88, RED), (1, GOLD)), B=((0.24, WHITE), (0.80, RED), (1, WHITE)), K=((0.36, GREY), (1, DARK)), S=((0.14, YELLOW), (1, BLUE)),
              G=((0.12, BLACK), (0.30, ORANGE), (0.44, BLACK), (0.62, ORANGE), (0.80, BLACK), (1, ORANGE)), O=((0.20, RED), (0.60, SAND), (1, RED)),
              W=((0.16, RED), (1, SKY)), T=((0.60, GREEN), (1, RED)), M=((0.34, YELLOW), (0.60, GREEN), (1, RED)), V=((0.50, SKY), (0.66, WHITE), (1, SKY)),
              F=((0.20, WHITE), (0.55, GREEN), (0.75, WHITE), (1, RED)), P=((0.45, PURPLE), (0.62, GOLD), (1, PURPLE)))


def cord(P, s, line, wide=0.15, high=0.10, dark=0.40):
    """Piping: a cloth-covered cord let into a seam. Says how far every texel is from it, and where it is."""
    from bake import bump, smooth
    d, a, _ = s.line(line)
    P.h[s.m] += high * np.sqrt(np.clip(1 - (d / wide) ** 2, 0, 1))
    P.dark[s.m] += dark * bump(d - wide - 0.05, 0.07)
    P.wide[s.m] += 0.12 * bump(np.maximum(d - wide, 0), 0.5)
    return d, smooth(wide + 0.03, wide - 0.02, d)


def sidepiping(P):
    """The piping down the outer seam of the trousers."""
    from bake import along, trousers
    for tag in "lr":
        for part in ("front", "back", "low", "top"):
            s = P.sheet["trousers_%s_%s" % (part, tag)]
            c = 2 * trousers.PANEL * trousers.FINE
            r = np.arange(len(s.p.use))[s.p.use[:, c]]
            if len(r) > 1:
                P.trim[s.m] = np.maximum(P.trim[s.m], cord(P, s, along([r[0], r[-1]], c, 200))[1])


def turned_cuff(P, v):
    """The turned-up cuff of a sleeve, its upper edge piped."""
    from bake import along, gamemesh, smooth
    r = np.mean(gamemesh.braid_rows(v.p))
    d, P.second[v.m] = cord(P, v, along(r, [0, v.p.P.shape[1] - 1], 160))
    P.h[v.m] += 0.05 * smooth(0.0, 0.15, d) * (v.r > r)


def five(x, y):
    """How far a place lies from the line of a star's tip: 0 on it, 1 between two tips."""
    return np.abs((np.arctan2(x, y) / (2 * np.pi) * 5 + 0.5) % 1 - 0.5) * 2


def outline(k, tip, dent):
    """Distance of a star's edge from its middle, between the line of a tip (k = 0) and that of a dent (1)."""
    return tip * dent * np.sin(np.pi / 5) / (dent * np.sin(np.pi / 5 * (1 - k)) + tip * np.sin(np.pi / 5 * k))


def starred(P, s, r):
    """A pressed button: inside its rim a five-pointed star."""
    from bake import bump, polar, smooth
    x, y, d = polar(P, s)
    edge, d = outline(five(x, y), 0.66, 0.26), d / r
    P.h[s.m] += 0.075 * r / 1.12 * np.minimum(np.clip(1 - d / edge, 0, 1) * 2.2, 1) ** 0.8 + 0.018 * bump(d - 0.80, 0.03)
    P.dark[s.m] += 0.30 * bump(d - 0.87, 0.045) + 0.25 * smooth(0.0, 0.10, d - edge) * smooth(0.80, 0.70, d)


def from_front(P, s):
    """Every texel of a star or plate from its middle as one sees it: x to the side, y up. (Unrolled, a ridged star is a little askew.)"""
    V, n = P.tx.mix(P.tx.G["stand"])[s.m] - s.p.P[0, 0], unit(s.p.disc)
    b = unit(np.array([0, 1.0, 0]) - n * n[1])
    x, y = V @ np.cross(b, n), V @ b
    return x, y, np.hypot(x, y)


def redstar(P, s, r):
    """An order: a star of dark red enamel with a thin silver edge and a silver middle, on it a standing figure."""
    from bake import bump, smooth
    x, y, d = from_front(P, s)
    k = five(x, y)
    q, middle = d / outline(k, r, 0.40 * r), smooth(0.34 * r, 0.31 * r, d)
    metal = np.maximum(smooth(0.86, 0.90, q), middle)
    ball = lambda cx, cy, rx, ry: smooth(1.2, 0.5, np.hypot((x / r - cx) / rx, (y / r - cy) / ry))
    man = np.maximum.reduce([ball(0, 0.17, 0.05, 0.06), ball(0, 0.0, 0.085, 0.13), ball(-0.03, -0.18, 0.045, 0.12), ball(0.05, -0.18, 0.045, 0.12)])
    P.paint[s.m] = np.array(ENAMEL) * (1 + 0.35 * smooth(0.10, 0.0, k * d / r))[:, None]
    P.cord[s.m], P.gilt[s.m] = metal, SILVER
    P.h[s.m] += 0.015 * metal + 0.012 * middle * man                 # (small, or the polished silver sparkles)
    P.dark[s.m] += 0.40 * bump(q - 0.86, 0.03) + 0.40 * bump(d - 0.35 * r, 0.03) + 0.45 * middle * (1 - man)
