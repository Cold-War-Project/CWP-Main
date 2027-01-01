"""A helper for this folder's files: run.like() runs all of a common file, its last lines included. Where a file here brings functions of its
own, those last lines have to wait for them."""
import ast
from pathlib import Path

import run


def like(names, **own):
    """run.like(), but what the common file does as a program is left to last()."""
    name, names["__name__"] = names["__name__"], Path(names["__file__"]).stem
    run.like(names, **own)
    names["__name__"] = name


def last(names):
    """What the common file does as a program, now with the caller's functions."""
    if names["__name__"] == "__main__":
        common = Path(run.__file__).resolve().parent / Path(names["__file__"]).name
        body = ast.parse(common.read_text(encoding="utf-8"), str(common)).body[-1].body
        exec(compile(ast.Module(body, []), str(common), "exec"), names)
