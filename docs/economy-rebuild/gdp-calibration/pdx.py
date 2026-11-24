"""Minimal Paradox script parser: returns lists of (key, op, value); value is str or list."""
import re, glob, os

TOK = re.compile(r'"[^"]*"|[{}]|[<>!=]=|[=<>]|[^\s{}=<>"#]+|#[^\n]*')

def tokenize(text):
    for m in TOK.finditer(text):
        t = m.group(0)
        if t.startswith('#'):
            continue
        yield t

def parse_tokens(toks, i=0):
    out = []
    n = len(toks)
    while i < n:
        t = toks[i]
        if t == '}':
            return out, i + 1
        if t == '{':  # anonymous block
            sub, i = parse_tokens(toks, i + 1)
            out.append((None, None, sub))
            continue
        if i + 1 < n and toks[i + 1] in ('=', '<', '>', '<=', '>=', '!=', '?='):
            op = toks[i + 1]
            v = toks[i + 2]
            if v == '{':
                sub, i = parse_tokens(toks, i + 3)
                out.append((t.strip('"'), op, sub))
            else:
                out.append((t.strip('"'), op, v.strip('"')))
                i += 3
        else:
            out.append((None, None, t.strip('"')))
            i += 1
    return out, i

def parse_file(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        text = f.read()
    toks = list(tokenize(text))
    res, _ = parse_tokens(toks)
    return res

def parse_dir(d):
    out = []
    for p in sorted(glob.glob(os.path.join(d, '*.txt'))):
        out.extend(parse_file(p))
    return out

def get(block, key, default=None):
    for k, op, v in block:
        if k == key:
            return v
    return default

def getall(block, key):
    return [v for k, op, v in block if k == key]

def values(block):
    return [v for k, op, v in block if k is None]
