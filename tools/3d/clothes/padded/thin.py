"""The sleeves are thinned out as on the Zhongshan suit: the common file left more than eleven hundred of the nineteen hundred triangles of each sleeve, a
few square millimetres apiece, on one spot in front of the armpit."""
import runpy
import sys
from pathlib import Path

ZHONGSHAN = Path(__file__).resolve().parent.parent / "zhongshan"
sys.path.append(str(ZHONGSHAN))                                      # for its garment.py; behind this folder and the common files
globals().update({k: v for k, v in runpy.run_path(str(ZHONGSHAN / "thin.py")).items() if not k.startswith("__")})
