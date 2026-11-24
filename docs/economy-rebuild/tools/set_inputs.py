"""Set (add or overwrite) goods inputs on named production methods and recompute their balance comments.
Idempotent: running it twice gives the same file. The table is the record of every input the rebuild adds.

Usage: python set_inputs.py --mod <mod root> [--dry]
"""
import argparse, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conv_inputs import costs, top_blocks, rebalance

# (pm, good, amount per level, workforce-scaled). Phase 1: buyers of precious_metals (FP 22.1) [default amounts]
TABLE = [
    ('pm_printed_circuit_boards', 'precious_metals', 1), ('pm_solid_state_components', 'precious_metals', 2),
    ('pm_integrated_electronic_modules', 'precious_metals', 2), ('pm_high_density_electronic_assemblies', 'precious_metals', 3),
    ('pm_discrete_semiconductors', 'precious_metals', 1), ('pm_planar_integrated_circuits', 'precious_metals', 2),
    ('pm_mos_microprocessors', 'precious_metals', 3), ('pm_vlsi_fabrication', 'precious_metals', 4),
    ('pm_transistor_computers', 'precious_metals', 1), ('pm_integrated_minicomputers', 'precious_metals', 2),
    ('pm_personal_computers', 'precious_metals', 2), ('pm_high_performance_workstations', 'precious_metals', 3),
    ('pm_advanced_catalytic_synthesis', 'precious_metals', 2), ('pm_integrated_specialty_production', 'precious_metals', 3),
    ('pm_compact_cars', 'precious_metals', 1), ('pm_modern_sedans', 'precious_metals', 2),   # catalytic converters
    ('pm_smartphones', 'precious_metals', 1),
]

def set_input(block, good, amount):
    line = f'goods_input_{good}_add = {amount}'
    if re.search(rf'goods_input_{good}_add\s*=\s*[-\d.]+', block):
        return re.sub(rf'goods_input_{good}_add\s*=\s*[-\d.]+', line, block, count=1)
    bm = re.search(r'building_modifiers\s*=\s*\{', block)
    m = re.compile(r'workforce_scaled\s*=\s*\{[^\n]*\n').search(block, bm.end()) if bm else None
    if not m: raise ValueError('no building_modifiers.workforce_scaled block')
    nl = '\r\n' if '\r\n' in block else '\n'
    ind = re.match(r'[ \t]*', block[block.rfind('\n', 0, m.start()) + 1:]).group(0) + '\t'
    return block[:m.end()] + ind + line + nl + block[m.end():]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args(); cost = costs(a.mod); want = {}
    for pm, g, n in TABLE: want.setdefault(pm, []).append((g, n))
    found = set()
    for p in sorted(glob.glob(os.path.join(a.mod, 'common/production_methods/*.txt'))):
        raw = open(p, 'rb').read(); bom = raw.startswith(b'\xef\xbb\xbf'); t = raw.decode('utf-8-sig'); new = t
        for key, s, e in reversed(top_blocks(t)):
            if key not in want: continue
            blk = new[s:e]
            for g, n in want[key]: blk = set_input(blk, g, n)
            new = new[:s] + rebalance(blk, cost) + new[e:]; found.add(key)
        if new != t:
            print(f'{"(dry) " if a.dry else ""}{os.path.basename(p)}')
            if not a.dry: open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + new.encode('utf-8'))
    missing = set(want) - found
    print(f'{len(found)} PMs set; missing: {sorted(missing) if missing else "none"}')

if __name__ == '__main__':
    main()
