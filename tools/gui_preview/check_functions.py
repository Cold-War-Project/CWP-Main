#!/usr/bin/env python3
"""Checks every [function chain] in .gui files and texts against the game's own list of interface functions.

    python3 -B tools/gui_preview/check_functions.py --types <folder with data_types_*.txt> [files or folders]

The list is what the console command dump_data_types writes to logs/data_types (not in the repository). Without files it
reads gui/ and localization/english/ of the current folder. It reports
  - functions the game does not have, on the type the chain has reached,
  - a wrong number of arguments,
  - arguments of the wrong type, where the function's name or the game's list gives the type away,
  - three faults that a launch has shown: colors and positions written out as '(CVector4f){...}',
    GetStateRegion('X').GetLargestStateInRegion, and a datacontext that begins with the kind of thing it yields
    ("[Country.GetOverlord]"): the widget ends up without one.
Where the list says [unregistered] or a text has $PARAMETER$ in the middle, the chain is not followed any further.
"""
import argparse
import os
import re
import sys
from collections import Counter

NUMBERS = ("CFixedPoint", "int32", "uint32", "int64", "uint64", "float", "double", "int16", "uint8", "int8", "uint16")
SUFFIX = re.compile(r"_(CFixedPoint|int32|uint32|int64|uint64|float|double|string|uint8|int8|CVector2f|CVector2i|CVector4f)$")
COMPARE = ("EqualTo", "NotEqualTo", "GreaterThan", "LessThan", "GreaterThanOrEqualTo", "LessThanOrEqualTo", "Min", "Max",
           "Add", "Subtract", "Multiply", "Divide", "Modulo", "Abs", "Negate", "Select", "Clamp")
STRINGS = {"CString", "CUTF8String", "string", "CString const&"}
WHOLE, BROKEN = r"-?\d+", r"-?\d*\.?\d+"
WRITTEN = {"int32": WHOLE, "uint32": r"\d+", "int64": WHOLE, "uint64": r"\d+", "float": BROKEN, "double": BROKEN,
           "CFixedPoint": BROKEN, "bool": "yes|no|true|false"}
# Seen in the log: "requires non const promote". A thing fetched by its key is read-only, and these want one they may
# change: hand it over with datacontext and start the chain with its type.
READ_ONLY = {("GetStateRegion", "GetLargestStateInRegion"): "datacontext = \"[GetStateRegion('X')]\", then StateRegion.GetLargestStateInRegion"}
UNKNOWN = "?"
# Seen in two launches: with datacontext = "[Country.GetOverlord]" flags stay gray, most likely because the game works the
# line out again with the country it has just found. These give the same thing when they are asked a second time.
SAME_AGAIN = {"Self", "AccessSelf", "WithMarketContext"}


def load(folder):
    types, glob, macros = {}, {}, {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8-sig", errors="replace") as f:
            blocks = f.read().split("-----------------------")
        for block in blocks:
            lines = [l for l in block.strip().split("\n") if l.strip()]
            if not lines:
                continue
            m = re.match(r"([A-Za-z_][\w:<>, ]*?(?:\.[A-Za-z_]\w*)?)\s*(?:\((.*)\))?\s*$", lines[0])
            if not m:
                continue
            kind = ret = macro = None
            for l in lines[1:]:
                if l.startswith("Definition type:"):
                    kind = l.split(":", 1)[1].strip()
                elif l.startswith("Return type:"):
                    ret = l.split(":", 1)[1].strip()
                elif l.startswith("Macro replacement:"):
                    macro = l.split(":", 1)[1].strip()
            args = [a for a in (m.group(2) or "").split(",") if a.strip()]
            key = m.group(1).strip()
            if kind == "Type":
                types.setdefault(key, {})
            elif "." in key:
                owner, member = key.rsplit(".", 1)
                types.setdefault(owner, {}).setdefault(member, []).append((len(args), kind, ret))
            else:
                glob.setdefault(key, []).append((len(args), kind, ret))
                if macro:
                    macros[key] = macro
    return types, glob, macros


class Bad(Exception):
    pass


def tokens(text):
    out, i = [], 0
    while i < len(text):
        c = text[i]
        if c.isspace():
            i += 1
        elif c == "'":
            j = text.find("'", i + 1)
            if j < 0:
                raise Bad("a quote is not closed")
            out.append(("str", text[i + 1:j]))
            i = j + 1
        elif c in "().,":
            out.append((c, c))
            i += 1
        else:
            m = re.compile(r"[\w$:@#+\-]+").match(text, i)
            if not m:
                raise Bad("unexpected sign %r" % c)
            out.append(("id", m.group()))
            i = m.end()
    out.append(("end", ""))
    return out


def parse_chain(tk, p):
    """[(name, args or None)], position. An argument is a chain or ('str', text)."""
    chain = []
    while True:
        if tk[p][0] != "id":
            raise Bad("a name is missing before %r" % tk[p][1])
        name, args = tk[p][1], None
        p += 1
        if tk[p][0] == "(":
            p += 1
            args = []
            if tk[p][0] == ")":
                p += 1
            else:
                while True:
                    if tk[p][0] == "str":
                        args.append(("str", tk[p][1]))
                        p += 1
                    else:
                        c, p = parse_chain(tk, p)
                        args.append(("chain", c))
                    if tk[p][0] == ",":
                        p += 1
                    elif tk[p][0] == ")":
                        p += 1
                        break
                    else:
                        raise Bad("a bracket is not closed")
        chain.append((name, args))
        if tk[p][0] == ".":
            p += 1
            continue
        return chain, p


class Checker:
    def __init__(self, types, glob, macros, is_text):
        self.types, self.glob, self.macros, self.is_text = types, glob, macros, is_text
        self.found = []

    def literal(self, text):
        m = re.match(r"\((\w+)\)", text)
        if not m:
            return "string"
        kind, value = m.group(1), text[m.end():].strip()
        if kind not in WRITTEN:
            if kind.startswith(("C", "int", "uint")):
                self.found.append("the game cannot read a written %s" % kind)
        elif "$" not in value and not re.fullmatch(WRITTEN[kind], value):
            self.found.append("%r is no %s" % (value, kind))
        return kind

    def arg_type(self, a):
        if a[0] == "chain":
            return self.walk(a[1])
        for e in expressions(a[1]):  # a text with functions of its own as an argument
            self.found += check_one(e, self.types, self.glob, self.macros, True)
        return self.literal(a[1])

    def fits(self, want, got):
        if UNKNOWN in (want, got) or want == got:
            return True
        if want == "string":
            return got in STRINGS
        return False

    def call(self, name, args, options, where):
        given = [self.arg_type(a) for a in args or []]
        counts = sorted({o[0] for o in options})
        if len(given) not in counts:
            self.found.append("%s takes %s argument(s), here %d" % (where, " or ".join(map(str, counts)), len(given)))
        s = SUFFIX.search(name)
        if s and name[:s.start()] in COMPARE:
            for g in given:
                if name.startswith("Select") and g == "bool":
                    continue
                if not self.fits(s.group(1), g):
                    self.found.append("%s compares %s, but gets %s" % (where, s.group(1), g))
        elif name in ("And", "Or", "Not") or (name in ("SelectLocalization", "AddLocalizationIf", "ToggleBool") and given):
            for g in given if name in ("And", "Or", "Not") else given[:1]:
                if not self.fits("bool", g):
                    self.found.append("%s needs yes or no, but gets %s" % (where, g))
        elif name == "FixedPointToInt" and given and not self.fits("CFixedPoint", given[0]):
            self.found.append("%s needs CFixedPoint, but gets %s" % (where, given[0]))
        elif name == "IntToFixedPoint" and given and not self.fits("int32", given[0]):
            self.found.append("%s needs int32, but gets %s" % (where, given[0]))
        rets = {o[2] for o in options} - {None, "[unregistered]"}
        return rets.pop() if len(rets) == 1 else UNKNOWN

    def walk(self, chain):
        name, args = chain[0]
        cur = UNKNOWN
        if "$" in name or "@" in name:
            cur = UNKNOWN
        elif re.fullmatch(r"-?\d+(\.\d+)?", name):
            cur = UNKNOWN
        elif name in self.glob:
            cur = self.call(name, args, self.glob[name], name)
        elif name in self.types and args is None:
            cur = name
        elif len(chain) == 1 and args is None and (self.is_text or name.islower()):
            return UNKNOWN  # a game concept, or a parameter of the interface's own
        else:
            self.found.append("there is no %s" % name)
        if len(chain) > 1 and (chain[0][0], chain[1][0]) in READ_ONLY:
            self.found.append("%s cannot follow %s('X') directly: %s" % (chain[1][0], chain[0][0], READ_ONLY[(chain[0][0], chain[1][0])]))
        for name, args in chain[1:]:
            if cur == UNKNOWN or "$" in name:
                for a in args or []:
                    if a[0] == "chain":
                        self.walk(a[1])
                cur = UNKNOWN
                continue
            members = self.types.get(cur)
            if members is None:
                cur = UNKNOWN
                continue
            if name in members:
                cur = self.call(name, args, members[name], "%s.%s" % (cur, name))
            else:
                self.found.append("%s has no %s" % (cur, name))
                cur = UNKNOWN
        return cur


def begins_with(chain, types, glob):
    """The kinds of thing that a chain, or a chain among its arguments, takes from around the widget."""
    kinds = {chain[0][0]} if chain[0][0] in types and chain[0][0] not in glob else set()
    for _, args in chain:
        for a in args or []:
            if a[0] == "chain":
                kinds |= begins_with(a[1], types, glob)
    return kinds


def own_kind(e, types, glob, macros):
    """The fault of a datacontext that begins with the kind of thing it yields, or None."""
    try:
        chain, _ = parse_chain(tokens(e), 0)
    except Bad:
        return None  # check_one has reported it
    kind = Checker(types, glob, macros, False).walk(chain)
    if kind not in begins_with(chain, types, glob) or all(name in SAME_AGAIN for name, _ in chain[1:]):
        return None
    return ("a datacontext that yields a %s must not begin with %s: the widget ends up without one. Begin with Scope, "
            "GetPlayer or another kind" % (kind, kind))


OPEN = "a bracket or a quote is not closed"


def expressions(line):
    """The [ ... ] of a line; quotes inside may hold brackets. OPEN stands for one without an end."""
    i = 0
    while True:
        i = line.find("[", i)
        if i < 0:
            return
        depth, j, quoted = 1, i + 1, False
        while j < len(line) and depth:
            c = line[j]
            if c == "'":
                quoted = not quoted
            elif not quoted and c == "[":
                depth += 1
            elif not quoted and c == "]":
                depth -= 1
            j += 1
        if depth:
            yield OPEN
            i += 1
            continue
        yield line[i + 1:j - 1]
        i = j


def gui_values(text):
    """(line, value) of every quoted text and every bare [ ... ], over several lines too. Not comments, not sums: @[a / 2]."""
    for m in re.finditer(r'#[^\n]*|"([^"]*)"|@\[[^\]\n]*\]|(\[[^\]\n"]*\]?)', text):
        value = m.group(1) if m.group(1) is not None else m.group(2)
        if value and "[" in value:
            yield text.count("\n", 0, m.start()) + 1, value


def text_values(text):
    for n, line in enumerate(text.split("\n"), 1):
        m = re.match(r'\s*([^\s:#]+):\d*\s*"(.*)"[^"]*$', line) if "[" in line else None
        if m:
            yield n, m.group(2)


def check_file(path, types, glob, macros, cache):
    is_text = path.endswith(".yml")
    out = []
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        content = f.read()
    for n, value in (text_values if is_text else gui_values)(content):
        for e in expressions(value):
            key = (is_text, e)
            if key not in cache:
                cache[key] = check_one(e, types, glob, macros, is_text)
            out += [(n, fault, e if e != OPEN else value) for fault in cache[key]]
    if not is_text:
        for m in re.finditer(r'#[^\n]*|\bdatacontext\s*=\s*"?\[([^"\n]*)\]"?|"[^"]*"', content):
            fault = own_kind(m.group(1), types, glob, macros) if m.group(1) else None
            if fault:
                out.append((content.count("\n", 0, m.start()) + 1, fault, m.group(1)))
    return sorted(out, key=lambda found: found[0])


def check_one(e, types, glob, macros, is_text):
    if e == OPEN:
        return [OPEN]
    core = e.strip()
    m = re.match(r"((?:[^'|]|'[^']*')*)\|(.*)$", core)  # the format after |
    if m:
        core = m.group(1).strip()
    if not core or (is_text and re.fullmatch(r"\$?[\w\-]+\$?", core) and core not in glob):
        return []
    c = Checker(types, glob, macros, is_text)
    try:
        tk = tokens(core)
        chain, p = parse_chain(tk, 0)
        if tk[p][0] != "end":
            raise Bad("something follows the end: %r" % tk[p][1])
        c.walk(chain)
    except Bad as b:
        c.found.append(str(b))
    return list(dict.fromkeys(c.found))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--types", default=os.environ.get("CWP_DATA_TYPES"), help="folder of data_types_*.txt")
    ap.add_argument("--summary", action="store_true", help="count each fault once per file")
    ap.add_argument("paths", nargs="*", default=["gui", "localization/english"])
    a = ap.parse_args()
    if not a.types:
        ap.error("--types or CWP_DATA_TYPES is needed")
    types, glob, macros = load(a.types)
    files = []
    for p in a.paths:
        if os.path.isdir(p):
            for d, _, names in os.walk(p):
                files += [os.path.join(d, n) for n in names if n.endswith((".gui", ".yml"))]
        else:
            files.append(p)
    cache, total, per = {}, 0, Counter()
    for path in sorted(files):
        for n, fault, e in check_file(path, types, glob, macros, cache):
            total += 1
            if a.summary:
                per[(path, fault)] += 1
            else:
                print("%s:%d: %s   [%s]" % (path, n, fault, e if len(e) < 170 else e[:167] + "..."))
    for (path, fault), k in per.most_common():
        print("%5d  %s: %s" % (k, path, fault))
    print("check_functions: %d files, %d finding(s)" % (len(files), total))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
