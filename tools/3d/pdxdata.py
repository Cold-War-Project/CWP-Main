"""Read and write the Clausewitz binary data format used by .mesh and .anim files.

Standard library only. The file is the magic "@@b@" followed by a depth-first tree:
  object    N x '[' (N = depth, root children have depth 1), then a NUL-terminated name
  property  '!' <u8 name length> <name> <type char> <u32 count> <data>
            type 'i' = int32, 'f' = float32, 's' = strings (each u32 length incl. NUL, bytes)

    python pdxdata.py dump FILE         print the tree
    python pdxdata.py roundtrip DIR     parse and re-write every .mesh/.anim under DIR in
                                        memory and compare the bytes (writes nothing)
"""
import struct
import sys
from pathlib import Path

MAGIC = b"@@b@"


class Node:
    def __init__(self, name, props=None, children=None):
        self.name = name
        self.props = props if props is not None else []  # [(name, type, values)]
        self.children = children if children is not None else []

    def get(self, name, default=None):
        for key, _, values in self.props:
            if key == name:
                return values
        return default

    def set(self, name, kind, values):
        self.props.append((name, kind, list(values)))
        return self

    def add(self, name):
        child = Node(name)
        self.children.append(child)
        return child

    def child(self, name):
        return next((c for c in self.children if c.name == name), None)


def parse(data):
    if data[:4] != MAGIC:
        raise ValueError("not a Clausewitz binary file")
    root = Node("")
    stack = [root]
    pos = 4
    while pos < len(data):
        mark = data[pos]
        if mark == 0x5B:  # '['
            depth = 0
            while data[pos] == 0x5B:
                depth += 1
                pos += 1
            end = data.index(0, pos)
            node = Node(data[pos:end].decode("latin-1"))
            pos = end + 1
            del stack[depth:]
            stack[-1].children.append(node)
            stack.append(node)
        elif mark == 0x21:  # '!'
            size = data[pos + 1]
            pos += 2
            name = data[pos:pos + size].decode("latin-1")
            pos += size
            kind = chr(data[pos])
            count = struct.unpack_from("<I", data, pos + 1)[0]
            pos += 5
            if kind in "if":
                values = list(struct.unpack_from("<%d%s" % (count, kind), data, pos))
                pos += 4 * count
            elif kind == "s":
                values = []
                for _ in range(count):
                    length = struct.unpack_from("<I", data, pos)[0]
                    pos += 4
                    values.append(data[pos:pos + length].rstrip(b"\0").decode("latin-1"))
                    pos += length
            else:
                raise ValueError("unknown type %r at %d" % (kind, pos))
            stack[-1].props.append((name, kind, values))
        else:
            raise ValueError("unexpected byte 0x%02x at %d" % (mark, pos))
    return root


def serialise(root):
    out = [MAGIC]

    def write(node, depth):
        if depth:
            out.append(b"[" * depth + node.name.encode("latin-1") + b"\0")
        for name, kind, values in node.props:
            key = name.encode("latin-1")
            out.append(b"!" + bytes([len(key)]) + key + kind.encode() + struct.pack("<I", len(values)))
            if kind == "s":
                for value in values:
                    raw = value.encode("latin-1") + b"\0"
                    out.append(struct.pack("<I", len(raw)) + raw)
            else:
                out.append(struct.pack("<%d%s" % (len(values), kind), *values))
        for child in node.children:
            write(child, depth + 1)

    write(root, 0)
    return b"".join(out)


def dump(node, depth=0):
    print("  " * depth + "[" + node.name + "]")
    for name, kind, values in node.props:
        shown = values if len(values) <= 9 else values[:6] + ["..."]
        print("  " * depth + "  %s %s[%d] = %s" % (name, kind, len(values), shown))
    for child in node.children:
        dump(child, depth + 1)


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("dump", "roundtrip"):
        sys.exit(__doc__)
    target = Path(sys.argv[2])
    if sys.argv[1] == "dump":
        dump(parse(target.read_bytes()))
        return
    good = 0
    bad = []
    for path in sorted(p for p in target.rglob("*") if p.suffix in (".mesh", ".anim")):
        data = path.read_bytes()
        try:
            same = serialise(parse(data)) == data
        except (ValueError, IndexError, struct.error) as error:
            bad.append("%s: %s" % (path.name, error))
            continue
        if same:
            good += 1
        else:
            bad.append("%s: bytes differ" % path.name)
    print("identical after round trip: %d, not: %d" % (good, len(bad)))
    print("\n".join(bad[:20]))


if __name__ == "__main__":
    main()
