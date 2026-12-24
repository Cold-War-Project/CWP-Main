"""Reads Paradox .gui files far enough to answer one question: which picture layers does a
template or type put on the screen? Used by the previews of the war room skin.

Only the script side is here (parsing, `using`, `block` / `blockoverride`, `type` inheritance,
@constants). Drawing is in gui_sprite.py.
"""
import os
import re

TOKEN = re.compile(r'"[^"]*"|\{|\}|=|@\[[^\]]*\]|[^\s{}="#]+|#[^\n]*')
KEYWORDS = {"template", "local_template", "types", "block", "blockoverride", "layer"}


def _tokens(text):
    return [t for t in TOKEN.findall(text) if not t.startswith("#")]


class Node:
    """One entry of a body. kind: prop (key = scalar), node (key = { }), or a keyword."""
    __slots__ = ("kind", "key", "value", "base", "scope")

    def __init__(self, kind, key, value, base=None):
        self.kind, self.key, self.value, self.base = kind, key, value, base
        self.scope = None

    def __repr__(self):
        return f"<{self.kind} {self.key}>"


def parse(text):
    toks = _tokens(text)
    consts = {}
    pos = 0

    def scalar(tok):
        if tok.startswith("@["):
            expr = tok[2:-1]
            expr = re.sub(r"[A-Za-z_]\w*", lambda m: str(consts.get(m.group(0), 0)), expr)
            try:
                return str(eval(expr, {"__builtins__": {}}, {}))
            except Exception:
                return "0"
        if tok.startswith("@"):
            return consts.get(tok[1:], tok)
        return tok[1:-1] if tok.startswith('"') else tok

    def body():
        nonlocal pos
        out = []
        while pos < len(toks) and toks[pos] != "}":
            t = toks[pos]
            if t in KEYWORDS and pos + 2 < len(toks) and toks[pos + 1] not in "={}" and toks[pos + 2] == "{":
                name = scalar(toks[pos + 1])
                pos += 3
                out.append(Node(t, name, body()))
                pos += 1
                continue
            if t == "type" and pos + 4 < len(toks) and toks[pos + 2] == "=":
                name, base = toks[pos + 1], toks[pos + 3]
                pos += 5
                out.append(Node("type", name, body(), base))
                pos += 1
                continue
            if pos + 1 < len(toks) and toks[pos + 1] == "=":
                if toks[pos + 2] == "{":
                    pos += 3
                    out.append(Node("node", t, body()))
                    pos += 1
                else:
                    val = scalar(toks[pos + 2])
                    if t.startswith("@"):
                        consts[t[1:]] = val
                    else:
                        out.append(Node("prop", t, val))
                    pos += 3
                continue
            if t == "{":
                pos += 1
                out.append(Node("node", "", body()))
                pos += 1
                continue
            out.append(Node("item", None, scalar(t)))
            pos += 1
        return out

    return body()


class Library:
    """All templates and types of a gui folder. As in the game, the first definition loaded wins."""

    def __init__(self, folders):
        self.templates, self.types = {}, {}
        for folder in folders:
            files = []
            for d, _, names in os.walk(folder):
                files += [os.path.join(d, n) for n in names if n.endswith(".gui")]
            files.sort(key=lambda p: (os.path.relpath(p, folder).count(os.sep), os.path.relpath(p, folder)))
            for path in files:
                with open(path, encoding="utf-8-sig", errors="replace") as f:
                    self._add(parse(f.read()))

    def _add(self, nodes):
        for n in nodes:
            if n.kind in ("template", "local_template"):
                self.templates.setdefault(n.key, n.value)
            elif n.kind == "types":
                self._add(n.value)
            elif n.kind == "type":
                self.types.setdefault(n.key, (n.base, n.value))

    def expand(self, nodes, overrides=None):
        """Resolves using, block and blockoverride on this level. Children keep the overrides."""
        overrides = dict(overrides or {})
        for n in nodes:
            if n.kind == "blockoverride" and n.key not in overrides:
                overrides[n.key] = n.value
        out = []
        for n in nodes:
            if n.kind == "blockoverride":
                continue
            if n.kind == "block":
                if n.key in overrides:
                    rest = {k: v for k, v in overrides.items() if k != n.key}
                    out += self.expand(overrides[n.key], rest)
                else:
                    out += self.expand(n.value, overrides)
            elif n.kind == "prop" and n.key == "using":
                if n.value in self.templates:
                    out += self.expand(self.templates[n.value], overrides)
            else:
                m = Node(n.kind, n.key, n.value, n.base)
                m.scope = overrides
                out.append(m)
        return out

    def type_body(self, name, extra=(), overrides=None):
        """Body of a type with everything it inherits, plus the engine widget it ends in."""
        overrides = dict(overrides or {})
        for n in extra:
            if n.kind == "blockoverride" and n.key not in overrides:
                overrides[n.key] = n.value
        chain, base = [], name
        seen = set()
        while base in self.types and base not in seen:  # core.gui has types that extend their own name
            seen.add(base)
            parent, nodes = self.types[base]
            chain.append(nodes)
            base = parent
        for nodes in chain:
            for n in nodes:
                if n.kind == "blockoverride" and n.key not in overrides:
                    overrides[n.key] = n.value
        out = []
        for nodes in reversed(chain):
            out += self.expand(nodes, overrides)
        return base, out + self.expand(list(extra), overrides)


def numbers(node):
    out = []
    for n in node.value:
        try:
            out.append(float(str(n.value).rstrip("%")))
        except (TypeError, ValueError):
            pass
    return out


def props(nodes):
    """Last scalar wins; two-number entries become lists."""
    out = {}
    for n in nodes:
        if n.kind == "prop":
            out[n.key.lower()] = n.value
        elif n.kind == "node" and n.value and all(c.kind == "item" for c in n.value):
            out[n.key.lower()] = numbers(n)
    return out
