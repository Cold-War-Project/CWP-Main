"""The nine pictures of the mission designer: structure, engine, payload; 1 less, 2 standard, 3 more.
`python3 tools/space/art/design_icons.py` writes gfx/interface/cwp_space/design_*.dds."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons import I, IVORY, STEEL, DARK, GOLD, CYAN, ORANGE, BLUE
from draw_all import write_dds, OUT


def body(n):
    i = I(); L = i.line
    if n == 1:      # open frame
        for x in (9, 19): L([(x, 3), (x, 25)], STEEL, 1.5)
        for a, b in ((3, 10.3), (10.3, 17.7), (17.7, 25)): L([(9, a), (19, b)], STEEL, 1); L([(19, a), (9, b)], STEEL, 1); L([(9, a), (19, a)], IVORY, 1.3)
        L([(9, 25), (19, 25)], IVORY, 1.3)
    else:           # closed hull, then a plated one
        w = 10 if n == 2 else 14
        i.box(14, 14, w, 22, IVORY, 0, 1.5)
        for y in (8.5, 19.5): i.box(14, y, w, 1.6, DARK, flat=True, edge=False)
        if n == 3:
            for x in (5.2, 22.8): i.box(x, 14, 3.4, 18, STEEL, 0, .8)
            for x in (5.2, 22.8):
                for y in (8, 14, 20): i.circ(x, y, .8, DARK, flat=True, edge=False)
    return i


def engine(n):
    i = I(); flame = {1: ORANGE, 2: GOLD, 3: CYAN}[n]
    bells = {1: (14,), 2: (8.5, 19.5), 3: (14,)}[n]
    if n == 3:
        i.glow(14, 21, 8, CYAN); i.poly([(11.5, 17), (16.5, 17), (14, 27)], flame, flat=True, edge=False)
        i.box(14, 5, 7, 5, STEEL, 0, 1); i.poly([(11.8, 8), (16.2, 8), (20, 18), (8, 18)], IVORY)
        for y in (10.5, 13, 15.5): i.line([(10.6-(y-10.5)*.38, y), (17.4+(y-10.5)*.38, y)], CYAN, .9, flat=True, edge=False)
        return i
    for x in bells:
        s = 1 if n == 1 else .8
        i.poly([(x-3.5*s, 18.5), (x+3.5*s, 18.5), (x, 27)], flame, flat=True, edge=False)
        i.box(x, 5.5, 5.5*s, 5, STEEL, 0, 1); i.poly([(x-2*s, 8.5), (x+2*s, 8.5), (x+5.6*s, 19), (x-5.6*s, 19)], IVORY)
    return i


def payload(n):
    i = I()
    for x, y in {1: ((14, 14),), 2: ((8.2, 14), (19.8, 14)), 3: ((8.2, 20), (19.8, 20), (14, 8.4))}[n]:
        i.box(x, y, 9.4, 9.4, GOLD, 0, 1); i.box(x, y, 2, 9.4, DARK, flat=True, edge=False)
    return i


if __name__ == "__main__":
    for name, draw in (("body", body), ("engine", engine), ("payload", payload)):
        for n in (1, 2, 3):
            write_dds(os.path.join(OUT, f"design_{name}_{n}.dds"), draw(n).out(size=(56, 56)))
