"""Add-on rung check for rule P1-2 (docs/agents/areas/economy.md). Read-only; exits 1 on any finding.

    python3 .claude/tools/check_addon_rungs.py        # check every PM sized by rule P1-2
    python3 .claude/tools/check_addon_rungs.py -v     # also print each rung's numbers

A PM is checked when its balance comment says "rule P1-2" (the add-ons sized by that rule). At base goods
prices, each such rung must:

1. raise the building's value added per worker on every base PM it meets while it is the newest rung of
   its group, with every automation PM unlocked by then: its own value added per worker is above the best
   base x automation combination unlocked by one era after the next rung's era (the last rung meets every
   base PM);
2. be a forward rung: its value added per worker is at least that of the previous P1-2 rung in its group
   (rungs ordered by unlock era);
3. employ at most half the jobs of every base PM it can run beside.

Eras come from the unlocking technologies (`era = era_N`). Automation PMs are PMs in the building's other
groups that cut jobs and make nothing. Law and PM gates are ignored.
"""
import glob
import os
import re
import sys

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TOK = re.compile(r'"[^"]*"|[{}]|[<>!?]?=|[^\s{}=<>!?"#]+|#[^\n]*')
MARK = 'rule P1-2'


def parse(text):
    toks = [t for t in TOK.findall(text) if not t.startswith('#')]
    i = 0

    def block():
        nonlocal i
        out = []
        while i < len(toks):
            t = toks[i]
            if t == '}':
                i += 1
                return out
            if i + 1 < len(toks) and toks[i + 1] in ('=', '?=', '<', '>', '<=', '>=', '!='):
                k = t
                i += 2
                if toks[i] == '{':
                    i += 1
                    v = block()
                else:
                    v = toks[i].strip('"')
                    i += 1
                out.append((k, v))
            elif t == '{':
                i += 1
                out.append((None, block()))
            else:
                out.append((None, t.strip('"')))
                i += 1
        return out
    return block()


def load(folder, raw=None):
    d = {}
    for f in sorted(glob.glob(os.path.join(MOD, 'common', folder, '*.txt'))):
        text = open(f, encoding='utf-8-sig').read()
        for k, v in parse(text):
            if isinstance(v, list):
                d[k] = v
        if raw is not None:
            raw[f] = text
    return d


def get(b, key):
    for k, v in b:
        if k == key:
            return v
    return None


def main():
    verbose = '-v' in sys.argv
    buildings = load('buildings')
    groups = load('production_method_groups')
    texts = {}
    pms = load('production_methods', texts)
    goods = load('goods')
    cost = {k: float(get(v, 'cost')) for k, v in goods.items() if get(v, 'cost')}
    techs = {}
    for f in glob.glob(os.path.join(MOD, 'common', 'technology', 'technologies', '*.txt')):
        for k, v in parse(open(f, encoding='utf-8-sig').read()):
            if isinstance(v, list) and get(v, 'era'):
                techs[k] = int(get(v, 'era').split('_')[1])
    marked = set()
    for f, text in texts.items():
        if not f.endswith('.txt'):
            continue
        for m in re.finditer(r'(?ms)^(\w+) = \{(.*?)^\}', text):
            if MARK in m.group(2):
                marked.add(m.group(1))

    def era(pm):
        es = [techs[t] for _, t in (get(pms[pm], 'unlocking_technologies') or []) if t in techs]
        return max(es) if es else 0

    def io(pm):
        bm = get(pms[pm], 'building_modifiers') or []
        emp = 0.0
        va = 0.0
        out = False
        for sec in ('workforce_scaled', 'level_scaled', 'unscaled'):
            for k, v in (get(bm, sec) or []):
                if k.startswith('building_employment_'):
                    emp += float(v)
                m = re.match(r'goods_(input|output)_(\w+)_add$', k)
                if m:
                    sign = 1 if m.group(1) == 'output' else -1
                    va += sign * float(v) * cost.get(m.group(2), 0)
                    if sign > 0 and float(v) > 0:
                        out = True
        return emp, va, out

    findings = 0
    for bk, b in buildings.items():
        gl = [x for _, x in (get(b, 'production_method_groups') or [])]
        if len(gl) < 2:
            continue
        base = [x for _, x in get(groups[gl[0]], 'production_methods')]
        for g in gl[1:]:
            rungs = [x for _, x in get(groups[g], 'production_methods') if x in marked]
            if not rungs:
                continue
            rungs.sort(key=era)
            autos = [(0.0, 0.0, None)]
            for og in gl[1:]:
                if og == g:
                    continue
                for pm in (x for _, x in get(groups[og], 'production_methods')):
                    e, v, o = io(pm)
                    if e < 0 and not o:
                        autos.append((e, v, pm))
            prev = None
            for i, pm in enumerate(rungs):
                emp, va, _ = io(pm)
                own = va / emp if emp > 0 else float('-inf')
                last = era(rungs[i + 1]) + 1 if i + 1 < len(rungs) else 99
                best = (float('-inf'), None, None)
                for bpm in base:
                    if era(bpm) > last:
                        continue
                    bemp, bva, _ = io(bpm)
                    if emp > 0.5 * bemp:
                        print(f'{bk} {pm}: {emp:.0f} jobs, over half of base {bpm} ({bemp:.0f})')
                        findings += 1
                    for aemp, ava, apm in autos:
                        if apm and era(apm) > last:
                            continue
                        w = bemp + aemp
                        if w > 0 and (bva + ava) / w > best[0]:
                            best = ((bva + ava) / w, bpm, apm)
                if own <= best[0]:
                    print(f'{bk} {pm}: add-on value added per worker {own:.3f} does not beat {best[1]} + {best[2]} '
                          f'({best[0]:.3f}), which it meets as newest rung (eras up to {last})')
                    findings += 1
                if prev and own < prev[1]:
                    print(f'{bk} {pm}: backward rung ({own:.3f} per worker after {prev[0]} at {prev[1]:.3f})')
                    findings += 1
                if verbose:
                    print(f'  {bk} {g} {pm}: era {era(pm)}, {emp:.0f} jobs, {own:.3f} per worker vs best base '
                          f'{best[0]:.3f} ({best[1]} + {best[2]})')
                prev = (pm, own)
    print(f'check_addon_rungs: {len(marked)} P1-2 rungs checked, {findings} finding(s).')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
