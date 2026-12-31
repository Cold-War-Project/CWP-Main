"""The files of the Soviet officer's open tunic of 1969. Its mesh is written twice: plain, and for the parade with the gold belt (belt.py). Both
use the same textures. Step 5:  python3 run.py officer_soviet_open export OUT_DIR"""
import pickle
import sys
from pathlib import Path

from base import common
import belt

common(globals(), of="officer_west", TABS="_belt", WITH_TABS=("parade", "parade_air_force"), lines=[
    ('NAME="cwp_male_officer_tunic_west_01", FOLDER="gfx/models/portraits/cwp_clothes/male_officer_tunic_west_01"',
     'NAME="cwp_male_officer_tunic_soviet_open_01", FOLDER="gfx/models/portraits/cwp_clothes/male_officer_tunic_soviet_open_01"'),
    ('("army_green", "olive_drab", "khaki", "tropical", "stone", "air_force", "navy", "white"), VARIATION="cwp_officer_west_%s"',
     '("service", "service_air_force", "parade", "parade_air_force"), VARIATION="cwp_officer_soviet_%s"'),
    ("one with tabs on the collar", "one with a gold belt")])

if __name__ == "__main__":
    G = pickle.load(open(WORK + "/game.pkl", "rb"))                  # noqa: F821
    write_all(Path(sys.argv[1]), ((NAME + TABS, without(belt.worn(G), *belt.DROPPED)), (NAME, without(G, *belt.PIECES))))      # noqa: F821
