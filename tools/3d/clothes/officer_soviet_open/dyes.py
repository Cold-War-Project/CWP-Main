"""Colours of the Soviet officers' tunics, closed and open: one file for both. Step 7."""
import sys
from pathlib import Path

from base import common

common(globals(), of="officer_soviet")

if __name__ == "__main__":
    write(Path(sys.argv[1]))                                         # noqa: F821
