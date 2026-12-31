"""Runs a common file of tools/3d/clothes for the woman's body: every path, entity and bone prefix of the man's is read as hers.

The two bodies have the same points, triangles and bone names, so whatever goes by those carries over. The numbers of a cut do not:
they stand in the files of this folder.
"""
import ast
import re
from pathlib import Path

COMMON = Path(__file__).resolve().parent.parent


def hers(names, swap=(), main=True, **own):
    """Fills `names` (the caller's globals()) with the common file of the same name, read for her. `swap`: pairs of text to
    exchange as well (each must occur). `own`: constants with values of ours; a function is given the common value. `main`:
    whether its part that runs as a script comes along (not if the caller has one of its own)."""
    here = names["__file__"]
    common = COMMON / Path(here).name
    text = re.sub(r"(?<!fe)male_", "female_", common.read_text(encoding="utf-8"))
    for old, new in swap:
        if old not in text:
            raise SystemExit("%s has no %r" % (common.name, old))
        text = text.replace(old, new)
    tree, left = ast.parse(text, str(common)), set(own)
    if not main:
        tree.body = [n for n in tree.body if not (isinstance(n, ast.If) and "__name__" in ast.dump(n.test))]
    for line in tree.body:
        if isinstance(line, ast.Assign) and isinstance(line.targets[0], ast.Name) and line.targets[0].id in own:
            name = line.targets[0].id
            left.discard(name)
            ours = ast.parse("_own[%r]" % name, mode="eval").body
            ours = ast.Call(ours, [line.value], []) if callable(own[name]) else ours
            line.value = ast.copy_location(ours, line.value)
    if left:
        raise SystemExit("%s has no %s" % (common.name, ", ".join(sorted(left))))
    names["_own"] = own
    names["__file__"] = str(common)                      # the file finds the mod from its own place
    try:
        exec(compile(ast.fix_missing_locations(tree), str(common), "exec"), names)
    finally:
        names["__file__"] = here
