"""Professional contour: longer hair waved up high in front and combed back from a parting; full sides swept back."""
from cuts import common as c
from cuts import duck
from kinds import crown, edge, recipe, top
from locks import scatter

NAME = "cwp_male_hair_professional_contour_01"
LINE = [(0, 34.5), (10, 35), (20, 37.5), (28, 40.5), (35, 40.5), (40, 35), (43, 26), (45, 18), (49, 9)] + c.EAR
RIGHT = [(0, 34.5), (10, 34.5), (20, 35.5), (29, 38), (35, 38), (40, 33), (43, 25), (45, 17), (49, 9)] + c.EAR
UNEVEN = 0.07
PART = [(34, 40), (42, 47), (54, 53), (76, 57)]
PART_WIDE, PART_DEEP = 0.10, (0.15, 2.0, 1.6)
HIGH = [(18, 43, 2.5), (0, 40, 3.7), (-18, 41, 3.9), (-34, 42, 2.6), (-46, 38, 1.6), (0, 54, 3.3), (-30, 56, 3.0), (0, 70, 2.8), (0, 88, 2.4), (-90, 66, 2.2), (180, 68, 2.2), (90, 66, 2.0)] + duck.FULL
LEAN = [(-5, 36, 32, 1.0)]
WAVES = [(14, 4.8, 0.26, 2.0)]
CURL = [(8, 4.8, 22, 0.6)]
RISE = c.RISE + [(0, 38, 1.4)]
OVER = [(28, 40, -.35, .72, .60), (10, 38, -.25, .78, .58), (-12, 37, -.12, .76, .64), (-30, 38, .05, .50, .86), (0, 52, -.20, .45, .87), (-30, 54, -.05, .15, .98), (0, 80, -.10, 0, .99), (-60, 52, .02, -.20, .98), (180, 75, 0, -.25, .95)] + duck.SWEEP
DOWN = [(40, 38, .10, .05, .99), (60, 48, .10, -.12, .98)] + duck.SWEEP
LONG = [(0, 40, 9.5), (0, 80, 8.0), (-40, 50, 8.0), (180, 65, 6.0)] + duck.LONG
GLOSS = dict(spec=0.27, rough=0.42)
DEPTH, GROUND = 0.15, 0.46         # the ground between the locks is nearly as light as they are
SEED = 35
TONES, HAT = duck.TONES, duck.HAT
LOCKS, STRANDS = recipe(strands=duck.STRANDS, under=dict(roots=[lambda f, r: scatter(f, 2.6, top, r)]), over=dict(seg=7, calm=1, roots=[lambda f, r: scatter(f, 2.4, top, r)]), front=dict(seg=8, calm=2, roots=[edge(0.48, -42, 32, 22, (0.0, 0.3))]), loose=dict(level=(1.0, 1.08), free=0.2, stray=0.6, roots=[crown(2.6, -40, 25)]), sides=duck.sleek(1.65))
