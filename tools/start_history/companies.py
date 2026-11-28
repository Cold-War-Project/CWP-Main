"""Start companies: hand existing 1946 building levels to the start companies (companies thread).

  python3 -m tools.start_history companies [--set companies.tsv] [--base REF] [--write]

Each row of companies.tsv names a company, the owning tag, a state, a building and a number of levels.
The levels are moved, never added: they come off the block's largest existing owners (country or
building ownership) and become a `company = { type = ... country = "c:TAG" levels = N }` entry in the
same create_building block. A block that already carries this company's entry is reset first, so the
command is rerunnable, and it runs after every other slice (any later slice that rescales a block keeps
the company entry in proportion; rerun this command afterwards to restore exact levels).
Blocks under an explicit lock (locks.tsv) are skipped and reported; the blame rule is not applied,
because an ownership split changes no levels.
"""
from __future__ import annotations

import copy
import os

from . import parse as P
from . import emit as E
from . import locks as L

SET_FILE = os.path.join(os.path.dirname(__file__), "companies.tsv")


def load_set(path=SET_FILE):
    rows = []
    with open(path, encoding="utf-8") as f:
        head = None
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            cols = line.rstrip("\n").split("\t")
            if head is None:
                head = cols
                continue
            rows.append(dict(zip(head, cols)))
    return rows


def _children(node):
    return node.value if node.kind == "block" else []


def _get(node, key):
    for c in _children(node):
        if c.key == key:
            return c
    return None


def _company_entry(company: str, tag: str, levels: int) -> P.Node:
    kids = [P.Node("type", "=", company, 0, 0, "scalar"),
            P.Node("country", "=", f'"c:{tag}"', 0, 0, "scalar"),
            P.Node("levels", "=", str(levels), 0, 0, "scalar")]
    return P.Node("company", "=", kids, 0, 0, "block")


def carve(row, company: str, tag: str, levels: int) -> P.Node:
    """Copy of the row's tree with `levels` moved from the largest other owners to `company`."""
    nd = copy.deepcopy(row.node)
    own = _get(nd, "add_ownership")
    if own is None:
        raise ValueError(f"{row.file}:{row.line}: no add_ownership block")
    entries = [c for c in _children(own) if c.kind == "block" and _get(c, "levels") is not None]
    mine = [e for e in entries if e.key == "company" and _get(e, "type") is not None
            and _get(e, "type").value == company]
    others = [e for e in entries if e not in mine and e.key != "company"]
    back = sum(int(_get(e, "levels").value) for e in mine)
    for e in mine:
        own.value.remove(e)
    if back and others:   # reset: the earlier carve goes back to the largest other owner
        big = max(others, key=lambda e: int(_get(e, "levels").value))
        _get(big, "levels").value = str(int(_get(big, "levels").value) + back)
    total = sum(int(_get(e, "levels").value) for e in others)
    if total < levels:
        raise ValueError(f"{row.file}:{row.line}: {total} levels, cannot move {levels}")
    need = levels
    for e in sorted(others, key=lambda e: -int(_get(e, "levels").value)):
        if need == 0:
            break
        have = int(_get(e, "levels").value)
        take = min(have, need)
        need -= take
        if have == take:
            own.value.remove(e)
        else:
            _get(e, "levels").value = str(have - take)
    own.value.append(_company_entry(company, tag, levels))
    return nd


def _locked(bf, r, blame, locks):
    commits = None
    for lk in locks:
        if not (L._match(lk["tag"], r.owner) and L._match(lk["state"], r.state) and L._match(lk["building"], r.building)):
            continue
        if lk["commit"] != "*":
            commits = commits if commits is not None else blame.row_commits(bf, r)
            if not L._has(commits, lk["commit"]):
                continue
        if lk["mode"] == "floor":
            return True, "floor", lk["reason"]
        return False, lk["mode"], lk["reason"]
    return True, None, None


def cmd_companies(args):
    files = P.parse_all_at(args.root, args.base) if args.base else P.parse_all(args.root)
    blame = L.Blame(args.root, args.base)
    locks = L.load_locks()
    want = {}
    for r in load_set(args.set or SET_FILE):
        want.setdefault((r["tag"], r["state"], r["building"]), []).append((r["company"], int(r["levels"])))
    changes, done, seen, bad = {}, [], set(), 0
    for bf in files:
        for r in bf.rows:
            k = (r.owner, r.state, r.building)
            if k not in want or k in seen:
                continue
            seen.add(k)
            # Explicit locks only (locks.tsv): an ownership split changes no levels, so the blame rule
            # that protects other slices' sizing does not apply.
            ok, mode, lk = _locked(bf, r, blame, locks)
            if not ok:
                print(f"  locked: {k} ({lk})")
                bad += 1
                continue
            node = r.node
            tmp = r
            for company, n in want[k]:
                tmp = copy.copy(tmp)
                tmp.node = node
                node = carve(tmp, company, r.owner, n)
                done.append((k, company, n, r.levels))
            names = "+".join(c for c, _ in want[k])
            spec = f"companies: start company {names}"
            prior = (r.tagged or "").strip()
            if prior.startswith(P.TAG_COMMENT):
                # keep the earlier slice's note (it names why the block is sized as it is); drop our own old note
                prior = prior[len(P.TAG_COMMENT):].strip()
                if prior.startswith(r.owner + " "):
                    prior = prior[len(r.owner) + 1:]
                prior = prior.split("; companies: ")[0]
                if prior and not prior.startswith("companies: "):
                    spec = f"{prior}; {spec}"
            changes.setdefault(bf.name, {})[r.id] = (node, r.owner, spec)
    for k in want:
        if k not in seen:
            print(f"  no existing block for {k}: nothing to move")
            bad += 1
    for bf in files:
        if bf.name in changes:
            data = E.emit_file(bf, changes[bf.name], {})
            if args.write:
                open(bf.path, "wb").write(data)
    for k, c, n, lv in done:
        print(f"  {k[0]} {k[1]} {k[2]}: {n} of {lv} levels to {c}")
    print(f"{len(done)} company entries{'' if args.write else ' (dry run)'}")
    return 1 if bad else 0
