"""Finds the officers' shared tools (officer_shared/): a faster layout search and light calculation, and `common`."""
import sys
from pathlib import Path

sys.path.insert(1, str(Path(__file__).resolve().parent.parent / "officer_shared"))
from garment import common                                           # noqa: E402,F401
