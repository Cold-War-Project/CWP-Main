"""The common file of a name, as a module of its own: for steps whose file here does something else but needs its functions."""
import importlib.util
import sys
from pathlib import Path


def common(name):
    key = "common_" + name
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, Path(__file__).resolve().parent.parent / (name + ".py"))
        sys.modules[key] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[key])
    return sys.modules[key]
