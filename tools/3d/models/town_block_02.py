"""The model town_block_02, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *


def build(sheet, level):
    """Old town block, brick houses of about 1880 around a court. Fills one cell of the city grid."""
    p = City(sheet, level)
    p.crate(-0.45, -0.45, 0.45, 0.45, 0.0, 0.5, "stone", 1, 0, 0)
    return [p.finish("town_block%d" % level)]
