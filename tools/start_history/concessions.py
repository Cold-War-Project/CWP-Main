"""Foreign concessions: hand the 1946 oil levels to the foreign companies that owned them.

  python3 -m tools.start_history concessions [--set concessions_1946.tsv] [--write]

Each row of concessions_1946.tsv names a host, a state, a building and its owners by weight. The levels of the block are
moved, never added: whatever number the sizing slices gave it is split over the owners (largest remainder, first owner
first on a tie). A foreign owner holds its levels through a financial district in HQ, the state where that country's own
history already has most of them. Company entries (companies.py) are left alone and their levels are not split.
Rerunnable; run it after every slice that resizes blocks, after `companies --write`: emit.scale_ownership keeps foreign
owners in proportion, but only this command restores the table's split.
"""
from __future__ import annotations

import copy
import os

from . import parse as P
from . import emit as E
from .companies import load_set

SET_FILE = os.path.join(os.path.dirname(__file__), "concessions_1946.tsv")
HQ = {"USA": "STATE_NEW_YORK", "GBR": "STATE_HOME_COUNTIES", "NET": "STATE_HOLLAND"}
NOTE = "concessions: "


def split(total: int, weights: list) -> list:
    s = sum(weights)
    raw = [total * w / s for w in weights]
    out = [int(r) for r in raw]
    for i in sorted(range(len(raw)), key=lambda i: -(raw[i] - out[i]))[:total - sum(out)]:
        out[i] += 1
    return out


def _entry(tag: str, levels: int, region: str) -> P.Node:
    kids = [P.Node("type", "=", '"building_financial_district"', 0, 0, "scalar"),
            P.Node("country", "=", f'"c:{tag}"', 0, 0, "scalar"),
            P.Node("levels", "=", str(levels), 0, 0, "scalar"),
            P.Node("region", "=", f'"{region}"', 0, 0, "scalar")]
    return P.Node("building", "=", kids, 0, 0, "block")


def own(row, owners: list) -> P.Node:
    """Copy of the row's tree with its non-company levels split over owners [(tag, weight)]."""
    nd = copy.deepcopy(row.node)
    o = E._get(nd, "add_ownership")
    kept = [c for c in E._children(o) if c.key == "company"]
    total = sum(int(E._get(c, "levels").value) for c in E._children(o) if c.key != "company")
    o.value = [_entry(t, n, row.state if t == row.owner else HQ[t])
               for (t, _), n in zip(owners, split(total, [w for _, w in owners])) if n] + kept
    # A host that owns nothing here earns no dividends, so it must not pay the losses either.
    if not kept and all(t != row.owner for t, _ in owners):
        nd.value = [c for c in nd.value if c.key != "subsidized"]
    return nd


def _spec(r, note):
    prior = (r.tagged or "").strip()
    if prior.startswith(P.TAG_COMMENT):
        prior = prior[len(P.TAG_COMMENT):].strip()
        if prior.startswith(r.owner + " "):
            prior = prior[len(r.owner) + 1:]
        segs = [x for x in prior.split("; ") if x and not x.startswith(NOTE)]
        return "; ".join(segs + [note])
    return note


def cmd_concessions(args):
    files = P.parse_all(args.root)
    districts = set()   # (tag, state) with a financial district of its own in the history
    for bf in files:
        for r in bf.rows:
            o = E._get(r.node, "add_ownership")
            for c in (E._children(o) if o is not None else []):
                if c.key == "building" and r.owner and E._get(c, "country").value.strip('"') == f"c:{r.owner}" \
                        and E._get(c, "type").value.strip('"') == "building_financial_district" and E._get(c, "region"):
                    districts.add((r.owner, E._get(c, "region").value.strip('"')))
    want = {(r["host"], r["state"], r["building"]): r for r in load_set(args.set or SET_FILE)}
    seen, bad, touched = set(), 0, 0
    for bf in files:
        ch = {}
        for r in bf.rows:
            k = (r.owner, r.state, r.building)
            if k not in want or k in seen:
                continue
            seen.add(k)
            owners = [(t, int(w)) for t, w in (x.split(":") for x in want[k]["owners"].split())]
            for t, _ in owners:
                if t != r.owner and (t, HQ.get(t)) not in districts:
                    print(f"  ERROR {t}: no financial district in {HQ.get(t)}")
                    bad += 1
            if bad:
                continue
            nd = own(r, owners)
            held = [(E._get(c, "country").value, int(E._get(c, "levels").value)) for c in E._children(E._get(nd, "add_ownership"))]
            print(f"  {r.owner} {r.state} {r.building}: " + ", ".join(f"{t.strip(chr(34))[2:]} {n}" for t, n in held))
            ch[r.id] = (nd, r.owner, _spec(r, f"{NOTE}foreign owners by {os.path.basename(SET_FILE)}"))
            touched += 1
        if ch and args.write and not bad:
            open(bf.path, "wb").write(E.emit_file(bf, ch, {}))
    for k in sorted(set(want) - seen):
        print(f"  ERROR no {k[2]} block of {k[0]} in {k[1]}")
        bad += 1
    print(f"{touched} blocks{'' if args.write else ' (dry run)'}")
    return 1 if bad else 0
