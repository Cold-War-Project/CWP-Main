"""Text helpers for editing history/buildings files in place without reformatting them.
Files are read and written as bytes-decoded text with their own BOM and line endings kept."""
import re

def read(path):
    raw = open(path, 'rb').read()
    bom = raw[:3] == b'\xef\xbb\xbf'
    return (raw[3:] if bom else raw).decode('utf-8'), bom

def write(path, text, bom):
    open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8'))

def newline(text):
    return '\r\n' if '\r\n' in text else '\n'

def match_brace(t, i):
    """t[i] == '{'; index of the matching '}' (skips # comments and strings)"""
    depth = 0; n = len(t)
    while i < n:
        c = t[i]
        if c == '#':
            j = t.find('\n', i); i = n if j < 0 else j; continue
        if c == '"':
            i = t.index('"', i + 1) + 1; continue
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: return i
        i += 1
    raise ValueError('unbalanced braces')

def block(t, header_regex, start=0, end=None):
    """first block 'header = {' in t[start:end]: (header_start, open_index, close_index) or None"""
    m = re.compile(header_regex + r'\s*=\s*\{').search(t, start, len(t) if end is None else end)
    if not m: return None
    o = m.end() - 1
    return m.start(), o, match_brace(t, o)

def blocks(t, header_regex, start, end):
    out = []; pos = start
    while True:
        b = block(t, header_regex, pos, end)
        if not b: return out
        out.append(b); pos = b[2] + 1

def state_block(t, state):
    return block(t, r'\bs:' + re.escape(state))

def region_block(t, state, tag):
    s = state_block(t, state)
    if not s: return None
    return block(t, r'\bregion_state:' + re.escape(tag), s[1], s[2])

def building_of(t, cb):
    m = re.search(r'\bbuilding\s*=\s*"?(building_\w+)"?', t[cb[1]:cb[2]])
    return m.group(1) if m else None

def line_start(t, i):
    return t.rfind('\n', 0, i) + 1
