"""The open tunic's cloth and parts as finished pieces: as the western tunic's, without breast pockets, with stiff shoulder boards, collar
tabs with four edges and an order; and with the gold belt that only the parade cloths wear. Step 3."""
from base import common
import belt
from boards import underside
from form import DART
from pulls import front_folds

common(globals(), of="officer_west", CALM=("lapel", "collar", "flap", "ribbons", "button", "strap", "order"), lines=[
    ("common(globals(), HEMS=ROWS, lines=[\n",
     "common(globals(), HEMS=ROWS, lines=[(\"big, small = folds.trunk(at, s, waist=0.6) * quiet, folds.creases(at, use, quiet, s)\", \"big, small = front_folds(P, at, use, quiet, s, DART)\"),\n"),
    ('            ("pocket_" + t, ([0.14, 0.52, 0.89, 1.0], [0, 0.10, 0.35, 0.372, 0.628, 0.65, 0.90, 1], 0.46, 1.0)),\n', ""),
    ('            ("pflap_" + t, ([0, 0.45, 0.78, 1], [0, 0.07, 0.20, 0.34, 0.5, 0.66, 0.80, 0.93, 1], 0.40, 1.15)),\n', ""),
    ('("strap_" + t, ([0, 0.08, 0.30, 0.55, 0.78, 0.88, 0.95, 1], [0, 0.5, 1], 0.42, 1.1))', '("strap_" + t, ([0, 0.2, 0.4, 0.6, 0.805, 0.9, 1], [0, 0.5, 1], 0.36, 1.35))'),
    ('("tab_" + t, ([0, 0.5, 1], [0, 0.5, 1], 0.14, 1.3))', '("tab_" + t, ([0, 0.5, 1], [0, 0.5, 1], 0.24, 1.3))'),
    ('("c0", "c1", "r1") if name.startswith(("pocket", "strap")) else ("c0", "c1", "r0") if name.startswith("tab") else ("c0", "c1", "r0", "r1")', '("c0", "c1", "r0", "r1")'),
    (r'under(by["front_" + s], [by["pocket_" + s]], 0.9) | under(by["front_" + s], [by["flap_" + s]], 0.9)\n        by["pocket_" + s].hide |= under(by["pocket_" + s], [by["pflap_" + s]], 1.3)\n', r'under(by["front_" + s], [by["flap_" + s]], 0.9)\n'),
    ('for k in ("lapel_", "pocket_", "flap_")]', 'for k in ("lapel_", "flap_")]'),
    ('("flap_", True, "front_%s"), ("pflap_", False, "front_%s"), ("tab_", True, "collar")', '("flap_", True, "front_%s"), ("tab_", True, "collar")'),
    ('                if name == "tab_" and not axis: ', "                if False: "),      # these tabs do not narrow
    ('if k.startswith(("badge", "star"))]:', 'if k.startswith(("star", "order"))]:'),
    ('        if name.startswith("star"):\n            out.append(Piece(name, "button", P', '        if True:\n            out.append(Piece(name, "enamel" if name.startswith("order") else "button", P'),
    ("flip=flip, dense=1.5))", 'flip=flip, dense=2.6 if name.startswith("order") else 1.5))')])
western_trimmings, western_build = sewn_on, build                    # noqa: F821


def sewn_on(parts):
    out = western_trimmings(parts)
    return out + [underside(p) for p in out if p.name.startswith("strap")]


def build(d, parts):
    out = western_build(d, parts)
    return out + belt.make({p.name: p for p in out})


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
