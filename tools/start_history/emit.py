"""Write buildings history back out, rewriting only the blocks that changed.

The round trip (`python3 -m tools.start_history check`) re-renders every canonical block from its
parsed tree and reassembles each file; the result must equal the original bytes (BOM, line
endings, comments and hand-formatted blocks are kept because everything outside the rewritten
spans is copied through).

A rewritten or inserted block gets a `# start_history <TAG> <spec row>` comment on the line above
it; an existing tag comment on a re-touched block is replaced, not stacked.
"""
from __future__ import annotations

import copy

from .parse import Node, Row, BuildingsFile, render_block, TAG_COMMENT


def _children(node: Node) -> list:
    return node.value if node.kind == "block" else []


def _get(node: Node, key: str):
    for c in _children(node):
        if c.key == key:
            return c
    return None


def scale_ownership(row: Row, total: int) -> Node:
    """Copy of the row's tree with `total` levels spread over its ownership entries in proportion.
    Each owner keeps at least one level while the total allows; an entry that would drop to 0
    while others remain is removed (largest-remainder rounding)."""
    nd = copy.deepcopy(row.node)
    own = _get(nd, "add_ownership")
    if own is None:
        lv = _get(nd, "levels") or _get(nd, "level")
        if lv is None:
            raise ValueError(f"{row.file}:{row.line}: no levels to scale")
        lv.value = str(total)
        return nd
    entries = [c for c in _children(own) if c.kind == "block" and _get(c, "levels") is not None]
    cur = [int(_get(e, "levels").value) for e in entries]
    s = sum(cur)
    if s == 0 or not entries:
        raise ValueError(f"{row.file}:{row.line}: empty ownership")
    if total <= 0:
        raise ValueError("scale_ownership: use delete for 0 levels")
    k = len(entries)
    if total >= k:
        # floor of 1 each, the rest in proportion
        rest = total - k
        raw = [rest * c / s for c in cur]
        new = [1 + int(r) for r in raw]
        left = total - sum(new)
        for i in sorted(range(k), key=lambda i: -(raw[i] - int(raw[i])))[:left]:
            new[i] += 1
    else:
        # fewer levels than owners: the biggest owners keep one each
        order = sorted(range(k), key=lambda i: -cur[i])[:total]
        new = [1 if i in order else 0 for i in range(k)]
    for e, n in zip(entries, new):
        if n == 0:
            own.value.remove(e)
        else:
            _get(e, "levels").value = str(n)
    return nd


def set_pms(node: Node, pms: list) -> Node:
    pmn = _get(node, "activate_production_methods")
    vals = [f'"{p}"' for p in pms]
    if pmn is None:
        node.value.append(Node("activate_production_methods", "=", vals, 0, 0, "list"))
    else:
        pmn.value = vals
        pmn.kind = "list"
    return node


def new_block(building: str, owner_entries: list, pms: list, reserves: str = "1") -> Node:
    """owner_entries: [("country", {"country": '"c:TAG"', "levels": "3"}), ("building", {...})]."""
    own = []
    for kind, fields in owner_entries:
        own.append(Node(kind, "=", [Node(k, "=", v, 0, 0, "scalar") for k, v in fields.items()], 0, 0, "block"))
    kids = [Node("building", "=", f'"{building}"', 0, 0, "scalar"),
            Node("add_ownership", "=", own, 0, 0, "block"),
            Node("reserves", "=", reserves, 0, 0, "scalar")]
    if pms:
        kids.append(Node("activate_production_methods", "=", [f'"{p}"' for p in pms], 0, 0, "list"))
    return Node("create_building", "=", kids, 0, 0, "block")


def tag_line(indent: str, tag: str, spec: str, nl: str) -> str:
    return f"{indent}{TAG_COMMENT} {tag} {spec}{nl}"


def emit_file(bf: BuildingsFile, changes: dict, inserts: dict | None = None, raw: list | None = None) -> bytes:
    """changes: {row.id: (node or None to delete, tag, spec)}; inserts: {container index:
    [(node, tag, spec)]} appended at the end of that region_state block; raw: [(start, end, text)] span
    replacements (whole blocks removed, e.g. a merged duplicate). Returns file bytes."""
    inserts = inserts or {}
    nl = bf.newline
    edits = list(raw or [])   # (start, end, text)
    for r in bf.rows:
        if r.id not in changes:
            continue
        if not r.canonical:
            raise ValueError(f"{bf.name}:{r.line}: block is not canonical, refusing to rewrite it")
        node, tag, spec = changes[r.id]
        text = "" if node is None else tag_line(r.indent, tag, spec, nl) + render_block(node, r.indent, nl)
        edits.append((r.span[0], r.span[1], text))
    for ci, items in inserts.items():
        c = bf.containers[ci]
        ind = c.indent + "\t"
        text = "".join(tag_line(ind, t, s, nl) + render_block(n, ind, nl) for n, t, s in items)
        if bf.text[c.close_line_start:c.close].strip() != "":
            raise ValueError(f"{bf.name}: closing brace of {c.key} shares its line, cannot insert")
        edits.append((c.close_line_start, c.close_line_start, text))
    edits.sort()
    out, pos = [], 0
    for s, e, t in edits:
        if s < pos:
            raise ValueError(f"{bf.name}: overlapping edits at {s}")
        out.append(bf.text[pos:s])
        out.append(t)
        pos = e
    out.append(bf.text[pos:])
    body = "".join(out).encode("utf-8")
    return (b"\xef\xbb\xbf" if bf.bom else b"") + body


def roundtrip(bf: BuildingsFile) -> tuple:
    """Re-render every canonical block (tag comments included) and reassemble the file.
    Returns (identical, canonical blocks, verbatim blocks)."""
    nl = bf.newline
    edits = []
    for r in bf.rows:
        if r.canonical:
            pre = r.tagged or ""
            edits.append((r.span[0], r.span[1], pre + render_block(r.node, r.indent, nl)))
    out, pos = [], 0
    for s, e, t in sorted(edits):
        out.append(bf.text[pos:s])
        out.append(t)
        pos = e
    out.append(bf.text[pos:])
    data = (b"\xef\xbb\xbf" if bf.bom else b"") + "".join(out).encode("utf-8")
    nc = sum(1 for r in bf.rows if r.canonical)
    return data == bf.raw, nc, len(bf.rows) - nc
