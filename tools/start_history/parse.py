"""Parse common/history/buildings/*.txt into rows, keeping byte offsets so emit.py can rewrite
only the blocks it touches.

One row per `create_building` block: file, line, state, owner (region_state tag), building,
ownership entries (kind + ordered fields, levels), subsidized, reserves, PMs, and the block's
byte span. A block whose canonical rendering (render_block) equals its original text is
"canonical" and may be rewritten; any other block (hand formatting, comments inside, unknown
syntax) is kept verbatim and is never touched.

Commented-out text is skipped by the tokenizer, so a `# create_building = {` line is not a row.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field as dfield

BUILDINGS_DIR = os.path.join("common", "history", "buildings")
TAG_COMMENT = "# start_history"

_TOKEN = re.compile(r'"[^"\n]*"|[{}]|\?=|<=|>=|!=|==|=|<|>|#[^\n]*|[^\s{}=<>!?#"]+')


class ParseError(Exception):
    pass


@dataclass
class Node:
    key: str
    op: str
    value: object          # str for a scalar, list[Node] for a block, list[str] for a value list
    start: int             # offset of the key token
    end: int               # offset just past the value (or closing brace)
    kind: str = "scalar"   # scalar | block | list | empty


@dataclass
class Row:
    file: str
    line: int
    state: str | None
    owner: str | None
    building: str | None
    node: Node
    span: tuple            # (start, end) byte offsets of the block's full lines, incl. a tag comment line
    indent: str
    canonical: bool
    tagged: str | None = None   # text of an existing `# start_history` comment line, if any
    ownership: list = dfield(default_factory=list)   # [{kind, fields: {k: v}, levels}]
    reserves: str | None = None
    subsidized: str | None = None
    pms: list = dfield(default_factory=list)
    id: int = 0

    @property
    def levels(self) -> int:
        return sum(o["levels"] for o in self.ownership)


@dataclass
class Container:
    """A `region_state:TAG = { }` (or `s:STATE = { }`) block: where new rows are inserted."""
    file: str
    state: str | None
    owner: str | None
    key: str
    node: Node
    close: int             # offset of the closing brace
    close_line_start: int  # offset of the start of the closing brace's line
    indent: str


@dataclass
class BuildingsFile:
    path: str
    name: str
    raw: bytes
    text: str
    bom: bool
    newline: str
    rows: list
    containers: list
    states: list           # Containers for the s: blocks


def tokenize(text: str):
    for m in _TOKEN.finditer(text):
        tok = m.group(0)
        if tok.startswith("#"):
            continue
        yield tok, m.start(), m.end()


def _parse_block(toks, i, text):
    """Parse nodes until the matching `}`; toks[i] is the first token after `{`."""
    nodes = []
    n = len(toks)
    while i < n:
        tok, s, e = toks[i]
        if tok == "}":
            return nodes, i
        if i + 1 < n and toks[i + 1][0] in ("=", "?=", "<", ">", "<=", ">=", "!=", "=="):
            op = toks[i + 1][0]
            if i + 2 >= n:
                raise ParseError(f"dangling operator at {s}")
            vt, vs, ve = toks[i + 2]
            if vt == "{":
                # value list ({ "a" "b" }) or block
                j = i + 3
                if j < n and toks[j][0] == "}":
                    nodes.append(Node(tok, op, [], s, toks[j][2], "empty"))
                    i = j + 1
                    continue
                is_list = True
                k = j
                while k < n and toks[k][0] != "}":
                    if toks[k][0] in ("{", "=", "?=") or (k + 1 < n and toks[k + 1][0] in ("=", "?=")):
                        is_list = False
                        break
                    k += 1
                if is_list:
                    nodes.append(Node(tok, op, [t[0] for t in toks[j:k]], s, toks[k][2], "list"))
                    i = k + 1
                    continue
                children, k = _parse_block(toks, j, text)
                if k >= n:
                    raise ParseError(f"unclosed block {tok} at {s}")
                nodes.append(Node(tok, op, children, s, toks[k][2], "block"))
                i = k + 1
                continue
            nodes.append(Node(tok, op, vt, s, ve, "scalar"))
            i += 3
            continue
        if tok == "{":
            # anonymous block: parse and keep as a block with an empty key
            children, k = _parse_block(toks, i + 1, text)
            nodes.append(Node("", "", children, s, toks[k][2], "block"))
            i = k + 1
            continue
        nodes.append(Node(tok, "", tok, s, e, "bare"))
        i += 1
    return nodes, i


def parse_tree(text: str):
    toks = list(tokenize(text))
    nodes, i = _parse_block(toks, 0, text)
    if i < len(toks):
        raise ParseError(f"unbalanced `}}` at offset {toks[i][1]}")
    return nodes


def unq(v):
    return v[1:-1] if isinstance(v, str) and len(v) >= 2 and v[0] == '"' and v[-1] == '"' else v


def render_node(node: Node, ind: str, nl: str) -> str:
    if node.kind == "scalar":
        return f"{ind}{node.key}{node.op}{node.value}{nl}"
    if node.kind == "list":
        return f"{ind}{node.key}{node.op}{{ {' '.join(node.value)} }}{nl}"
    if node.kind == "empty":
        return f"{ind}{node.key}{node.op}{{{nl}{ind}}}{nl}"
    if node.kind == "block":
        body = "".join(render_node(c, ind + "\t", nl) for c in node.value)
        return f"{ind}{node.key}{node.op}{{{nl}{body}{ind}}}{nl}"
    raise ValueError(node.kind)


def render_block(node: Node, ind: str, nl: str) -> str:
    return render_node(node, ind, nl)


def _line_start(text, off):
    return text.rfind("\n", 0, off) + 1


def _line_end(text, off):
    j = text.find("\n", off)
    return len(text) if j < 0 else j + 1


def _ownership(node: Node):
    out = []
    for o in node.value if node.kind == "block" else []:
        if o.kind != "block":
            continue
        fields = {c.key: c.value for c in o.value if c.kind == "scalar"}
        lv = fields.get("levels")
        out.append({"kind": o.key, "fields": fields, "levels": int(lv) if lv and lv.isdigit() else 0, "node": o})
    return out


def parse_file(path: str) -> BuildingsFile:
    raw = open(path, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    tree = parse_tree(text)
    rows, containers, states = [], [], []
    name = os.path.basename(path)

    def walk(nodes, state, owner):
        for nd in nodes:
            if nd.kind not in ("block", "empty"):
                continue
            st, ow = state, owner
            if nd.key.startswith("s:"):
                st = nd.key[2:]
            elif nd.key.startswith("region_state:"):
                ow = nd.key[len("region_state:"):]
            if nd.key == "create_building":
                rows.append(_make_row(name, text, newline, nd, state, owner))
                continue
            if nd.key.startswith(("s:", "region_state:")):
                close = nd.end - 1
                c = Container(name, st, ow, nd.key, nd, close, _line_start(text, close),
                              text[_line_start(text, nd.start):nd.start])
                (states if nd.key.startswith("s:") else containers).append(c)
            if nd.kind == "block":
                walk(nd.value, st, ow)

    walk(tree, None, None)
    return BuildingsFile(path, name, raw, text, bom, newline, rows, containers, states)


def _make_row(name, text, nl, nd: Node, state, owner) -> Row:
    ls = _line_start(text, nd.start)
    le = _line_end(text, nd.end - 1)
    indent = text[ls:nd.start]
    original = text[ls:le]
    canonical = indent.strip() == "" and render_block(nd, indent, nl) == original
    # A `# start_history` comment on the line just above belongs to the block.
    tagged = None
    span_start = ls
    if ls > 0:
        pls = _line_start(text, ls - 1)
        prev = text[pls:ls]
        if prev.strip().startswith(TAG_COMMENT):
            tagged = prev
            span_start = pls
    vals = {c.key: c for c in nd.value} if nd.kind == "block" else {}
    b = vals.get("building")
    row = Row(name, text.count("\n", 0, nd.start) + 1, state, owner,
              unq(b.value) if b is not None and b.kind == "scalar" else None,
              nd, (span_start, le), indent, canonical, tagged)
    if "add_ownership" in vals:
        row.ownership = _ownership(vals["add_ownership"])
    elif "level" in vals or "levels" in vals:
        v = (vals.get("level") or vals.get("levels")).value
        row.ownership = [{"kind": "none", "fields": {}, "levels": int(v) if str(v).isdigit() else 0, "node": None}]
    if "reserves" in vals:
        row.reserves = vals["reserves"].value
    if "subsidized" in vals:
        row.subsidized = vals["subsidized"].value
    if "activate_production_methods" in vals and vals["activate_production_methods"].kind == "list":
        row.pms = [unq(p) for p in vals["activate_production_methods"].value]
    return row


def parse_all(root: str = "."):
    d = os.path.join(root, BUILDINGS_DIR)
    files = [parse_file(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".txt")]
    rid = 0
    for f in files:
        for r in f.rows:
            r.id = rid
            rid += 1
    return files


def duplicates(files):
    """State/owner pairs that have more than one `region_state` block (in any file)."""
    seen = {}
    for f in files:
        for c in f.containers:
            seen.setdefault((c.state, c.owner), []).append(f"{f.name}:{f.text.count(chr(10), 0, c.node.start) + 1}")
    return {k: v for k, v in seen.items() if len(v) > 1}


def duplicate_buildings(files):
    """(state, owner, building) with more than one create_building row."""
    seen = {}
    for f in files:
        for r in f.rows:
            seen.setdefault((r.state, r.owner, r.building), []).append(f"{f.name}:{r.line}")
    return {k: v for k, v in seen.items() if len(v) > 1}


def rows_tsv(files):
    yield "\t".join(["file", "line", "state", "owner", "building", "levels", "ownership", "reserves",
                     "subsidized", "pms", "canonical"])
    for f in files:
        for r in f.rows:
            own = ";".join(f"{o['kind']}:{unq(o['fields'].get('country', ''))}:{o['levels']}" +
                           (f":{unq(o['fields'].get('type', ''))}@{unq(o['fields'].get('region', ''))}"
                            if o["kind"] == "building" else "") for o in r.ownership)
            yield "\t".join(map(str, [f.name, r.line, r.state, r.owner, r.building, r.levels, own,
                                      r.reserves or "", r.subsidized or "", " ".join(r.pms),
                                      "yes" if r.canonical else "no"]))


def parse_all_at(root: str, ref: str):
    """parse_all for the buildings files as they are at git `ref` (read-only, nothing is checked out)."""
    import subprocess
    import tempfile
    names = subprocess.run(["git", "-C", root, "ls-tree", "--name-only", f"{ref}:{BUILDINGS_DIR}"],
                           capture_output=True, text=True, check=True).stdout.split()
    out = []
    with tempfile.TemporaryDirectory() as td:
        for n in sorted(names):
            if not n.endswith(".txt"):
                continue
            data = subprocess.run(["git", "-C", root, "show", f"{ref}:{BUILDINGS_DIR}/{n}"],
                                  capture_output=True, check=True).stdout
            p = os.path.join(td, n)
            open(p, "wb").write(data)
            bf = parse_file(p)
            bf.path = os.path.join(root, BUILDINGS_DIR, n)
            out.append(bf)
    rid = 0
    for bf in out:
        for r in bf.rows:
            r.id = rid
            rid += 1
    return out
