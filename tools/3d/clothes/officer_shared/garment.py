"""Takes over a common file of the clothes tools for a garment that needs more than other numbers (run.py's `like` does those).

    common(globals(), lines=[(old, new), ...], NUMBER=value)

runs the common file of the same name in the caller's place, with these numbers and with these pieces of its text exchanged; its
last block (what it does when it is run as a step) is left out. Functions defined after the call replace the common ones
everywhere in the file. A piece of text has to be there exactly once, so a change of the common file cannot pass unnoticed;
a pair of texts stands for everything from the first one up to the second.
`of`: another garment's folder, when the file to build on is that garment's.
"""
import ast
from pathlib import Path

import run


def common(names, lines=(), of="", **own):
    path = Path(run.__file__).resolve().parent / of / Path(names["__file__"]).name
    text = path.read_text(encoding="utf-8")
    for old, new in lines:
        ends = (old,) if isinstance(old, str) else old
        for end in ends:
            if text.count(end) != 1:
                raise SystemExit("%s has %d times, not once: %s" % (path.name, text.count(end), end))
        if len(ends) == 2:
            old = text[text.index(ends[0]):text.index(ends[1])]
        text = text.replace(old, new)
    tree = ast.parse(text, str(path))
    tree.body = [n for n in tree.body if not (isinstance(n, ast.If) and "__main__" in ast.dump(n.test))]
    left = set(own)
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in own:
            left.discard(n.targets[0].id)
            ours = ast.parse("_ours[%r]" % n.targets[0].id, mode="eval").body
            if callable(own[n.targets[0].id]):                       # a function is given the common value and returns ours
                ours = ast.Call(ours, [n.value], [])
            n.value = ast.copy_location(ours, n.value)
    if left:
        raise SystemExit("%s has no %s" % (path.name, ", ".join(sorted(left))))
    before, names["_ours"] = names.get("_ours"), own                 # (`like`, which the file may call, has `_own`)
    exec(compile(ast.fix_missing_locations(tree), str(path), "exec"), names)
    names["_ours"] = before                                           # a file taken over may itself take one over
