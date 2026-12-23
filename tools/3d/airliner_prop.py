"""Build the four-engined propeller airliner of the 1940s and 1950s flown on the map's air routes.

    blender --background --factory-startup --python tools/3d/airliner_prop.py -- [OUT_DIR]

Original model, made by this script; it shares the texture layout and liveries of
airliner_jet.py. The shape is a generic straight-wing transport of the period.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from mathutils import Vector

import airliner_jet as jet
import kit

NAME = "cwp_airliner_prop_01"
LENGTH = 2.35


if __name__ == "__main__":
    jet.produce(NAME, kit.model("airliner_prop"), "airliner_prop.py")
