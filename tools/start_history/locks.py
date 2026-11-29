"""Locks: which create_building rows the transformer may change.

Two sources:
1. locks.tsv: explicit rows (tag, state, building, commit, mode, reason).
2. The blame rule (judge plan 2.1): a block whose data lines `git blame` attributes to a commit other than the
   bulk generators needs an override in overrides.tsv (building + commit + reason), or it is locked. Lines that
   carry no data (braces, `add_ownership={`, `reserves=1`) are ignored, because line-level blame hands those to
   whichever neighbouring edit git aligned them with.
"""
from __future__ import annotations

import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
BULK_GENERATORS = ("f61a8147b", "15db926c9", "c7999a7f7")
_DATA = re.compile(r'^\s*(building|country|levels?|type|region|subsidized|activate_production_methods)\s*=\s*[^{\s]')


def _read_tsv(name, ncol):
    rows = []
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.rstrip("\n").split("\t")
        if len(parts) < ncol:
            raise ValueError(f"{name}: bad row {line!r}")
        rows.append(parts[:ncol])
    return rows


def load_locks():
    return [dict(zip(("tag", "state", "building", "commit", "mode", "reason"), r)) for r in _read_tsv("locks.tsv", 6)]


def load_overrides():
    return [dict(zip(("building", "commit", "slice", "reason"), r)) for r in _read_tsv("overrides.tsv", 4)]


class Blame:
    """Line -> commit (40 hex) for each buildings file, from one `git blame --porcelain` per file."""

    def __init__(self, root=".", rev=None):
        self.root = root
        self.rev = rev          # blame the files as of this commit (None: the working tree)
        self._cache = {}

    def lines(self, fname):
        if fname not in self._cache:
            path = os.path.join("common", "history", "buildings", fname)
            out = subprocess.run(["git", "-C", self.root, "blame", "--porcelain"] + ([self.rev] if self.rev else []) + ["--", path],
                                 capture_output=True, text=True, check=True).stdout
            m = {}
            for l in out.split("\n"):
                g = re.match(r"^([0-9a-f]{40}) \d+ (\d+)", l)
                if g:
                    m[int(g.group(2))] = g.group(1)
            self._cache[fname] = m
        return self._cache[fname]

    def row_commits(self, bf, row):
        """Commits of the row's data lines (the tag comment line is ignored)."""
        m = self.lines(bf.name)
        first = row.line
        last = bf.text.count("\n", 0, row.span[1] - 1) + 1
        lines = bf.text.split("\n") if not hasattr(bf, "_lines") else bf._lines
        bf._lines = lines
        return {m[i] for i in range(first, last + 1) if i in m and _DATA.match(lines[i - 1])}


def _match(pat, val):
    return pat == "*" or pat == (val or "")


def _has(commits, short):
    return any(c.startswith(short) for c in commits)


def check(bf, row, blame: Blame, locks, overrides, slice_name=None):
    """(allowed, mode, reason). mode is 'lock', 'floor', 'duplicate' or None."""
    commits = None
    for lk in locks:
        if not (_match(lk["tag"], row.owner) and _match(lk["state"], row.state) and _match(lk["building"], row.building)):
            continue
        if lk["commit"] != "*":
            if commits is None:
                commits = blame.row_commits(bf, row)
            if not _has(commits, lk["commit"]):
                continue
        if lk["mode"] == "floor":
            return True, "floor", lk["reason"]
        return False, lk["mode"], lk["reason"]
    if commits is None:
        commits = blame.row_commits(bf, row)
    others = {c for c in commits if not any(c.startswith(g) for g in BULK_GENERATORS)}
    for c in sorted(others):
        ok = [o for o in overrides if _match(o["building"], row.building) and c.startswith(o["commit"])
              and (slice_name is None or o["slice"] in (slice_name, "*"))]
        if not ok:
            return False, "lock", f"blame: last changed by {c[:9]} (not a bulk generator, no override)"
    return True, None, None


def check_container(state, owner, locks, rows=(), bf=None, blame=None):
    """Locks that apply to new rows in a state/owner pair: tag or state locks for every building, and commit
    locks for every building that blame finds on any of the pair's existing rows (e.g. the Java enclaves)."""
    for lk in locks:
        if lk["building"] != "*" or lk["mode"] == "floor":
            continue
        if not (_match(lk["tag"], owner) and _match(lk["state"], state)):
            continue
        if lk["commit"] == "*":
            return False, lk["mode"], lk["reason"]
        if blame is not None and any(_has(blame.row_commits(bf, r), lk["commit"]) for r in rows):
            return False, lk["mode"], lk["reason"]
    return True, None, None
