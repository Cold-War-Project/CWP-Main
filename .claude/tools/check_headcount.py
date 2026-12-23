"""Every-combination negative-headcount check for buildings. Read-only; exits 1 on any finding.

    python3 .claude/tools/check_headcount.py            # report negative pop-type totals
    python3 .claude/tools/check_headcount.py -v         # also print each building's per-type floor

A building runs exactly one PM from each of its production method groups. For every building and every
pop type, this takes the lowest total `building_employment_<type>_add` over every combination of those
PMs (the sum of each group's lowest value, which is the minimum over the full product) and reports any
total below zero, with the combination that reaches it. A negative total means some PM combination asks
the engine for negative jobs of that type; the engine does not move the shortfall to other types, so the
PM's job cut silently does less than its balance comment says.

Repeated keys inside one modifier block are summed, as the engine does. Law, technology and
`unlocking_production_methods` gates are ignored, so the check is conservative: a combination that the
gates make impossible still counts.
"""
import glob
import os
import re
import sys
from collections import defaultdict

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TOK = re.compile(r'"[^"]*"|[{}]|[<>!?]?=|[^\s{}=<>!?"#]+|#[^\n]*')
EMP = re.compile(r'^building_employment_(\w+)_add$')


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
                i += 2
                if i < len(toks) and toks[i] == '{':
                    i += 1
                    out.append((t, block()))
                elif i < len(toks):
                    out.append((t, toks[i]))
                    i += 1
            elif t == '{':
                i += 1
                out.append((None, block()))
            else:
                out.append((None, t))
                i += 1
        return out
    return block()


def load(folder):
    res = {}
    for f in sorted(glob.glob(os.path.join(MOD, 'common', folder, '*.txt'))):
        with open(f, encoding='utf-8-sig') as fh:
            for k, v in parse(fh.read()):
                if k and isinstance(v, list):
                    res[k] = v
    return res


def get(b, key):
    for k, v in b:
        if k == key:
            return v
    return None


def values(b):
    return [v.strip('"') for k, v in (b or []) if k is None and isinstance(v, str)]


def employment(pm):
    emp = defaultdict(float)
    for _, section in (get(pm, 'building_modifiers') or []):
        if not isinstance(section, list):
            continue
        for k, v in section:
            m = EMP.match(k or '')
            if m:
                try:
                    emp[m.group(1)] += float(v)
                except ValueError:
                    pass
    return emp


def main():
    verbose = '-v' in sys.argv[1:]
    pms = {k: employment(v) for k, v in load('production_methods').items()}
    pmgs = {k: values(get(v, 'production_methods')) for k, v in load('production_method_groups').items()}
    findings = []
    for bk, b in sorted(load('buildings').items()):
        groups = [(g, [p for p in pmgs.get(g, []) if p in pms]) for g in values(get(b, 'production_method_groups'))]
        groups = [(g, ps) for g, ps in groups if ps]
        if not groups:
            continue
        types = sorted({t for _, ps in groups for p in ps for t in pms[p]})
        floors = {}
        for t in types:
            total, combo = 0.0, []
            for g, ps in groups:
                p = min(ps, key=lambda x: pms[x].get(t, 0.0))
                total += pms[p].get(t, 0.0)
                combo.append(p)
            floors[t] = total
            if total < -0.5:
                findings.append(f"{bk}: {t} total {total:g} with {' + '.join(combo)}")
        if verbose:
            print(f"{bk}: " + ', '.join(f"{t} {v:g}" for t, v in floors.items()))
    for f in findings:
        print(f)
    print(f"check_headcount: {len(findings)} negative pop-type totals" if findings
          else "check_headcount: no PM combination gives a negative headcount.")
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
