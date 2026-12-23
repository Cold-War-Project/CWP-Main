"""Minimal Paradox script parser shared by the tech-tree tools."""
import re
OPS = ("<=", ">=", "==", "!=", "?=", "=", "<", ">")

def tokenize(text):
    """Return (tokens, comments). token=(kind,text,pos); kind in '{','}','op','str','word'."""
    if text.startswith("\ufeff"):
        text = text[1:]
    toks, comments = [], []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in " \t\r\n":
            i += 1
        elif c == "#":
            j = text.find("\n", i)
            j = n if j < 0 else j
            comments.append((i, text[i + 1:j].strip()))
            i = j
        elif c == "{" or c == "}":
            toks.append((c, c, i)); i += 1
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            toks.append(("str", text[i + 1:j], i)); i = j + 1
        elif c == "@" and text.startswith("@[", i):  # inline math
            j = text.find("]", i)
            j = n - 1 if j < 0 else j
            toks.append(("word", text[i:j + 1], i)); i = j + 1
        else:
            for op in OPS:
                if text.startswith(op, i):
                    toks.append(("op", op, i)); i += len(op); break
            else:
                j = i
                while j < n and text[j] not in " \t\r\n{}=<>!?\"#" :
                    j += 1
                if j == i:  # stray char
                    j = i + 1
                toks.append(("word", text[i:j], i)); i = j
    return toks, comments

def parse_block(toks, p, top=False):
    """Parse entries until '}' (or EOF if top). Returns (entries, newpos).
    entry = (key, op, value, start_pos, end_pos); bare values have key None. value: str or list(entries)."""
    out = []
    n = len(toks)
    while p < n:
        k, t, pos = toks[p]
        if k == "}":
            if top:  # unbalanced; skip
                p += 1; continue
            return out, p + 1
        if k == "{":  # anonymous block
            sub, p2 = parse_block(toks, p + 1)
            out.append((None, None, sub, pos, toks[p2 - 1][2])); p = p2; continue
        # word / str
        if p + 1 < n and toks[p + 1][0] == "op":
            op = toks[p + 1][1]
            p += 2
            if p >= n:
                out.append((t, op, "", pos, pos)); break
            k2, t2, pos2 = toks[p]
            if k2 == "{":
                sub, p = parse_block(toks, p + 1)
                out.append((t, op, sub, pos, toks[p - 1][2]))
            elif k2 == "word" and p + 1 < n and toks[p + 1][0] == "{":  # e.g. hsv { }
                sub, p = parse_block(toks, p + 2)
                out.append((t, op, sub, pos, toks[p - 1][2]))
            else:
                out.append((t, op, t2, pos, pos2)); p += 1
        else:
            out.append((None, None, t, pos, pos)); p += 1
    return out, p

def parse_text(text):
    toks, comments = tokenize(text)
    ents, _ = parse_block(toks, 0, top=True)
    return ents, comments

def parse_file(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return parse_text(f.read())

def get(block, key):
    return [v for k, o, v, *_ in block if k == key]

def bare(block):
    return [v for k, o, v, *_ in block if k is None and isinstance(v, str)]

def era_num(e):
    m = re.match(r"era_(\d+)$", e or "")
    return int(m.group(1)) if m else None

