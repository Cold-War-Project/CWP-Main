"""The moustaches as numbers: top and low = outline (x, y), deep = thickness (x, cm), turn = degrees the hair is combed
outwards from straight down (x, degrees), tuft = width, length, spacing. part: half width of a gap under the nose."""

MOUSTACHES = {
    # narrow under the nose, straight slopes to the corners of the mouth, short (08)
    "pyramid_01": dict(top=[(0, 41.55), (.6, 41.55), (1.3, 41.25), (2.2, 40.7), (3.0, 40.1), (3.5, 39.65)], low=[(0, 40.75), (1.2, 40.68), (2.2, 40.2), (3.0, 39.6), (3.5, 39.3)],
                       deep=[(0, .26), (1.5, .34), (3, .28), (3.5, .12)], turn=[(0, 6), (1, 30), (2.2, 48), (3.5, 58)], tuft=(.55, .95, .34), part=0.07, seed=2),
    # a thin line on the edge of the lip, open in the middle (09)
    "pencil_01": dict(top=[(0, 41.02), (.8, 41.12), (1.8, 40.95), (2.8, 40.4), (3.5, 39.85), (3.8, 39.6)], low=[(0, 40.8), (.8, 40.82), (1.8, 40.6), (2.8, 40.02), (3.5, 39.5), (3.8, 39.4)],
                      deep=[(0, .07), (1.5, .12), (3, .10), (3.8, .04)], turn=[(0, 25), (1, 58), (2.2, 62), (3.8, 55)], tuft=(.34, .8, .30), rows=(0.35,), part=0.20, clear=0.09, soft=0.06, ragged=0.05, seed=3, seg=3),
    # dense, full width, squared at the corners of the mouth (10)
    "thick_01": dict(top=[(0, 41.6), (1.2, 41.55), (2.2, 41.4), (3.0, 41.0), (3.4, 40.65), (3.55, 40.45)], low=[(0, 40.1), (1.4, 40.02), (2.5, 39.65), (3.2, 39.2), (3.55, 39.1)],
                     deep=[(0, .50), (1.5, .60), (3, .55), (3.55, .42)], turn=[(0, 2), (1.5, 10), (2.8, 14), (3.55, 8)], tuft=(.62, 1.35, .34), blunt=.85, stray=6, ragged=.08, hairs=3400, seed=4,
                     strands=dict(point=.25, ends=.4)),
    # broad and bushy over the whole lip, heavy at the corners of the mouth, where it ends (11)
    "late_stalin_01": dict(top=[(0, 41.6), (1.4, 41.5), (2.4, 41.15), (3.0, 40.7), (3.45, 40.15), (3.65, 39.8)], low=[(0, 40.1), (1.4, 39.95), (2.4, 39.6), (3.0, 39.3), (3.45, 39.2), (3.65, 39.3)],
                           deep=[(0, .50), (1.5, .66), (2.8, .60), (3.65, .32)], turn=[(0, 5), (1.2, 26), (2.4, 40), (3.0, 40), (3.65, 34)], tuft=(.70, 1.6, .37), blunt=.7, stray=8, middle=.7, part=0.05, hairs=3400,
                           ragged=.16, seed=5),
}
