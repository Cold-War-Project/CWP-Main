"""Check the skeletons of pieces worn on the head against vanilla's, letter by letter.

    CWP_PORTRAITS=<game>/gfx/models/portraits python3 check_head_bones.py [folder or .mesh ...]

Without arguments: gfx/models/portraits/cwp_glasses and cwp_hats. gameview.py finds bones by the name behind the colon and so cannot
show a wrong name. Every bone must have the name, number, parent and rest place of the head of the same sex, with the prefix that
vanilla's glasses and hats have (male_head_rig_01: or female_head_rig_01:). A file named *_female is a woman's. Blend shapes must have
no skeleton and the points of their mesh. Exit code 1 if anything is wrong.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))
import pdxdata  # noqa: E402

MODELS = HERE.parents[3] / "gfx/models/portraits"
VANILLA = Path(os.environ["CWP_PORTRAITS"])
SAMPLE = {"male": "attachments/props/glasses/male_glasses_round.mesh", "female": "attachments/props/glasses/female_glasses.mesh"}


def shapes(path):
    return pdxdata.parse(Path(path).read_bytes()).child("object").children


def skeleton(shape):
    s = shape.child("skeleton")
    return s and [(b.name, b.get("ix"), b.get("pa"), b.get("tx")) for b in s.children]


def expected(sex):
    """Names as in vanilla's own piece, rest places as in its head: a piece leaves those of unused bones at zero."""
    names = [b[0] for b in skeleton(shapes(VANILLA / SAMPLE[sex])[0])]
    head = skeleton(shapes(VANILLA / ("%s_head/%s_head.mesh" % (sex, sex)))[0])
    assert [n.split(":")[-1] for n in names] == [b[0].split(":")[-1] for b in head]
    return [(n, *b[1:]) for n, b in zip(names, head)]


def faults(path, want):
    base = path.name.split("_bs_")[0].removesuffix(".mesh")
    for shape in shapes(path):
        have, mesh = skeleton(shape), shape.child("mesh")
        if "_bs_" in path.name:
            if have:
                yield "a blend shape with a skeleton"
            if len(mesh.get("p")) != len(shapes(path.with_name(base + ".mesh"))[0].child("mesh").get("p")):
                yield "not the points of " + base
            continue
        if not have:
            yield "no skeleton"
            continue
        w = want["female" if base.endswith("_female") else "male"]
        if len(have) != len(w):
            yield "%d bones, not %d" % (len(have), len(w))
        wrong = [(a[0], b[0]) for a, b in zip(have, w) if a[0] != b[0]]
        if wrong:
            yield "%d bone names, first %s, not %s" % (len(wrong), *wrong[0])
        if any(a[1:3] != b[1:3] for a, b in zip(have, w)):
            yield "number or parent of a bone"
        if any(abs(x - y) > 0.001 for a, b in zip(have, w) for x, y in zip(a[3], b[3])):
            yield "rest place of a bone"
        if not 0 <= max(mesh.child("skin").get("ix")) < len(have):
            yield "a point hangs on a bone that is not there"


def main(args):
    places = [Path(a) for a in args] or [MODELS / "cwp_glasses", MODELS / "cwp_hats"]
    files = sorted(f for p in places for f in ([p] if p.is_file() else p.rglob("*.mesh")))
    want, bad = {s: expected(s) for s in SAMPLE}, 0
    for f in files:
        for text in faults(f, want):
            bad += 1
            print("%s: %s" % (f.name, text))
    print("%d files, %d faults" % (len(files), bad))
    return 1 if bad or not files else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
