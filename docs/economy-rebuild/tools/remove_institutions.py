"""Phase 2: take institution_health_system, institution_schools and institution_police out of play (R10-3).

The three keys stay as empty stubs (no modifier) because ~40 vanilla files that still load name them in triggers;
no law names them any more, so no country can have them and every such check reads 0 / false. Removed here: the
law links and institution_modifier blocks, institution cost and max-investment modifiers (laws, technologies),
AI institution scores, starting investment levels, and the AI budget-cutting branches. Prints what it removed.
Rerunnable (does nothing on a converted tree). Usage: python remove_institutions.py --mod <mod root>
"""
import argparse, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_mines import blocks

INST = ['institution_health_system', 'institution_schools', 'institution_police']
ALT = '|'.join(INST)

def rd(p):
    b = open(p, 'rb').read(); bom = b[:3] == b'\xef\xbb\xbf'; t = b[3 if bom else 0:].decode('utf-8')
    return t, bom, '\r\n' if '\r\n' in t else '\n'

def wr(p, t, bom): open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))

def cut_block_lines(t, s, c):
    """remove t[s:c+1] with its whole lines"""
    ls = t.rfind('\n', 0, s) + 1; le = t.index('\n', c) + 1 if '\n' in t[c:] else c + 1
    return t[:ls] + t[le:]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); a = ap.parse_args(); os.chdir(a.mod)
    # 1. stubs
    p = 'common/institutions/00_institutions.txt'; t, bom, nl = rd(p)
    for k in INST:
        for s, o, c, key in blocks(t, k):
            body = t[o + 1:c]
            if 'removed by the economy rebuild' in body: continue
            mod = re.search(r'modifier\s*=\s*\{([^}]*)\}', body)
            print(f'{k}: institution modifier removed: {" ".join(mod.group(1).split()) if mod else "-"}')
            icon = re.search(r'\ticon\s*=\s*"[^"]*"', body).group(0).strip(); bg = re.search(r'\tbackground_texture\s*=\s*"[^"]*"', body).group(0).strip()
            t = t[:o + 1] + f'{nl}\t# removed by the economy rebuild (phase 2, R10-3): no law grants it; kept as a stub because vanilla files that still load name it{nl}\t{icon}{nl}\t{bg}{nl}\tmodifier = {{}}{nl}' + t[c:]
    wr(p, t, bom)
    # 2. laws and technologies
    for p in glob.glob('common/laws/*.txt') + glob.glob('common/technology/technologies/*.txt'):
        t, bom, nl = rd(p); t0 = t
        for law_s, law_o, law_c, law in reversed(blocks(t, r'law_\w+|\w+')):
            body = t[law_o + 1:law_c]
            if not re.search(r'\binstitution\s*=\s*(' + ALT + r')\b', body): continue
            for s, o, c, k in reversed(blocks(body, 'institution_modifier')):
                print(f'{p} {law}: institution_modifier removed: {" ".join(body[o + 1:c].split())}')
                body = cut_block_lines(body, s, c)
            body = re.sub(r'\n[ \t]*institution\s*=\s*(' + ALT + r')[ \t]*\r?(?=\n)', '', body)
            t = t[:law_o + 1] + body + t[law_c:]
        for m in re.finditer(r'\n[ \t]*(country_\w*?(' + ALT + r')\w*\s*=\s*[-\d.]+)[^\n]*', t):
            print(f'{p}: modifier removed: {m.group(1)}')
        t = re.sub(r'\n[ \t]*country_\w*?(' + ALT + r')\w*\s*=\s*[-\d.]+[^\n]*(?=\n)', '', t)
        if t != t0: wr(p, t, bom)
    # 3. AI strategy scores
    for p in glob.glob('common/ai_strategies/*.txt'):
        t, bom, nl = rd(p); n = 0
        for s, o, c, k in reversed(blocks(t, ALT)):
            t = cut_block_lines(t, s, c); n += 1
        if n: wr(p, t, bom); print(f'{p}: {n} institution scores removed')
    # 4. starting investment levels
    p = 'common/scripted_effects/00_starting_law_packages.txt'; t, bom, nl = rd(p)
    t2, n = re.subn(r'\n[ \t]*set_institution_investment_level\s*=\s*\{\s*institution\s*=\s*(' + ALT + r')\s+level\s*=\s*\d+\s*\}[^\n]*(?=\n)', '', t)
    if n: wr(p, t2, bom); print(f'{p}: {n} starting investment levels removed')
    # 5. AI budget cutting branches
    p = 'common/scripted_effects/cwp_ai_effects.txt'; t, bom, nl = rd(p); n = 0
    for s, o, c, k in reversed(blocks(t, 'else_if')):
        if re.search(r'has_institution\s*=\s*(' + ALT + r')\b', t[o:c]):
            t = cut_block_lines(t, s, c); n += 1
    if n: wr(p, t, bom); print(f'{p}: {n} branches removed')

if __name__ == '__main__':
    main()
