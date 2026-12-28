"""econ_bench: observer-game economy benchmarking for the Cold War Project.

Run from the mod root (stdlib only):

  python3 -m tools.econ_bench run    [--worktree DIR] [--runs N] [--end-year 1990] [--out DIR] [--when-idle]
  python3 -m tools.econ_bench ingest <dir of .v3 saves> [--out DIR]   # e.g. a cwp-observe run's saves/
  python3 -m tools.econ_bench extract <save.v3>                       # one save as JSON on stdout
  python3 -m tools.econ_bench report <out dir>                        # aggregate, compare, chart
  python3 -m tools.econ_bench summary <out dir> <findings.md>         # one-page HTML + PNG for sharing
  python3 -m tools.econ_bench arcgate <out dir | save.v3> [--limit 0.20] [--by 1947.1.1]   # steel-route gate
  python3 -m tools.econ_bench funding <out dir | save.v3> [--markets 20]        # deposits: urban centers and banks
  python3 -m tools.econ_bench construction <out dir | save.v3> [--tags RUS,PRC] [--focus-only]   # planner construction, command economies
  python3 -m tools.econ_bench popmon <run dir | facts.json> [--out DIR] [--curve fixed] [--section] [--jobs N] [--build-sha SHA --repo DIR]   # population vs history
  python3 -m tools.econ_bench longterm --run <dir> [--run <dir>...] --control <dir> [--out DIR] [--mod-root DIR]   # long-term economy metrics

Output goes to ~/forge/econ-runs/<date>-<sha>/ by default: run-NNN/<date>.json per sample, then
REPORT.md, report.html and aggregate.json; `summary` adds SUMMARY.html and SUMMARY.png.
See docs/agents/areas/economy-benchmarks.md.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from . import report
from .save import extract

PM_TAGS = ["USA", "RUS", "GBR", "FRA", "GER", "JAP", "PRC", "ROC", "HND", "ITA"]


def _save_order(p: Path):
    """Game-date order from the file name (Y.M.D.v3[.zst]); mtime is wrong for compressed folders."""
    try:
        return (0,) + tuple(int(x) for x in p.name.split(".v3")[0].split("."))
    except ValueError:
        return (1, p.stat().st_mtime)


def default_out(worktree: Path) -> Path:
    sha = subprocess.run(["git", "-C", str(worktree), "rev-parse", "--short", "HEAD"],
                         capture_output=True, text=True).stdout.strip() or "nogit"
    return Path.home() / "forge/econ-runs" / f"{time.strftime('%Y%m%d')}-{sha}"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="econ_bench", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="launch N observer games (cwp-vic lock, normal priority)")
    r.add_argument("--worktree", default=".")
    r.add_argument("--runs", type=int, default=1)
    r.add_argument("--end-year", type=int, default=1990)
    r.add_argument("--every", type=int, default=1, help="sample every N in-game years")
    r.add_argument("--max-minutes", type=float, default=110, help="per session; the lock auto-releases at 120")
    r.add_argument("--when-idle", action="store_true", help="wait until no one holds or queues for the game")
    r.add_argument("--no-yield", action="store_true", help="keep running when another thread queues")
    r.add_argument("--out")
    r.add_argument("--no-report", action="store_true")
    i = sub.add_parser("ingest", help="extract every .v3 in a folder into one run")
    i.add_argument("saves")
    i.add_argument("--out")
    i.add_argument("--name", help="run folder name (default run-<folder>)")
    e = sub.add_parser("extract")
    e.add_argument("save")
    p = sub.add_parser("report")
    p.add_argument("out")
    sm = sub.add_parser("summary", help="one-page HTML/PNG: your findings Markdown plus headline charts")
    sm.add_argument("out")
    sm.add_argument("findings")
    g = sub.add_parser("arcgate", help="arc share of steelworks levels per country and world; exit 1 when flagged")
    g.add_argument("src")
    g.add_argument("--limit", type=float, default=0.20)
    g.add_argument("--by", default="1947.1.1")
    fd = sub.add_parser("funding", help="deposits supply and demand, implied price, staffing and bank profit; exit 1 when a gate fails")
    fd.add_argument("src")
    fd.add_argument("--markets", type=int, default=20)
    cs = sub.add_parser("construction", help="government-queue (planner) construction: projects, levels, points a week, command economies")
    cs.add_argument("src")
    cs.add_argument("--tags")
    cs.add_argument("--focus-only", action="store_true", help="only the tags, not every command economy")
    lt = sub.add_parser("longterm", help="long-term economy metrics (population, depeasantization, automation, command economy, migration)")
    lt.add_argument("--run", action="append", required=True, help="run dir (a cwp-observe run or a folder of saves); repeat for N runs")
    lt.add_argument("--control", action="append", help="control run dir; repeat for several")
    lt.add_argument("--out")
    lt.add_argument("--mod-root", help="mod checkout (or `git archive <sha> common`) that built the runs; default: this mod")
    lt.add_argument("--years", help="a-b: years with a light sample (default 1946-1991)")
    lt.add_argument("--full-years", help="comma list of years with the building-level extract (default 1950,1953,1955,1960,..,1990)")
    lt.add_argument("--jobs", type=int, default=2, help="saves read in parallel (about 1.5 GB each)")
    lt.add_argument("--no-markers", action="store_true", help="skip the every-save mass-migration marker scan")
    pm = sub.add_parser("popmon", help="population vs history per decade for 20 countries plus successor and memo rows (saves or AAR facts.json)")
    pm.add_argument("run", help="observer run dir, folder of saves, facts.json, or an AAR run name")
    pm.add_argument("--out")
    pm.add_argument("--curve", default="h", choices=["h", "g", "fixed", "vanilla", "collapse"])
    pm.add_argument("--jobs", type=int, default=None, help="saves read in parallel (default min(4, cpus))")
    pm.add_argument("--build-sha", help="read heritage and homelands (common/cultures, common/history/states) from this commit of --repo instead of the checkout")
    pm.add_argument("--repo", help="git checkout for --build-sha (default: the checkout holding tools/econ_bench)")
    pm.add_argument("--culture-dir", help="folder of culture files (its ../history/states holds the homelands), instead of the checkout")
    pm.add_argument("--mig-cache", help="migration scan cache folder (default ~/forge/econ-runs/migration-cache/<run>)")
    pm.add_argument("--section", action="store_true", help="print the markdown section instead of the output path")
    a = ap.parse_args(argv)

    if a.cmd == "funding":
        from . import funding
        sys.exit(funding.main(a.src, a.markets))
    if a.cmd == "popmon":
        from . import popmon
        sys.exit(popmon.main(a))

    if a.cmd == "construction":
        from . import construction
        sys.exit(construction.main(a.src, a.tags.split(",") if a.tags else None, not a.focus_only))


    if a.cmd == "longterm":
        from . import longterm
        sys.exit(longterm.main(a))

    if a.cmd == "arcgate":
        from . import steel_route
        sys.exit(steel_route.main(a.src, a.limit, tuple(int(x) for x in a.by.split("."))))
    if a.cmd == "extract":
        json.dump(extract(a.save, pm_tags=PM_TAGS), sys.stdout, indent=1)
    elif a.cmd == "summary":
        from . import summary
        print(summary.build(Path(a.out).expanduser(), Path(a.findings).expanduser()))
    elif a.cmd == "report":
        print(report.build(Path(a.out).expanduser()))
    elif a.cmd == "ingest":
        src = Path(a.saves).expanduser()
        out = Path(a.out).expanduser() if a.out else Path.home() / "forge/econ-runs" / f"ingest-{src.parent.name}"
        rd = out / (a.name or f"run-{src.parent.name}")
        rd.mkdir(parents=True, exist_ok=True)
        years = set()
        for f in sorted(src.glob("*.v3*"), key=_save_order):
            d = extract(str(f), pm_tags=PM_TAGS)
            if d["year"] in years:
                continue
            years.add(d["year"])
            y, m, dd = (int(x) for x in d["date"].split(".")[:3])
            (rd / f"{y:04d}-{m:02d}-{dd:02d}.json").write_text(json.dumps(d, separators=(",", ":")))
            print(f"{f.name}: {d['date']}")
        print(report.build(out))
    elif a.cmd == "run":
        from .run import run_batch
        wt = Path(a.worktree).resolve()
        out = Path(a.out).expanduser() if a.out else default_out(wt)
        os.environ.setdefault("CWP_AGENT", "econ")
        run_batch(wt, out, a.runs, a.end_year, a.every, a.max_minutes, a.when_idle, not a.no_yield, PM_TAGS)
        if not a.no_report:
            print(report.build(out))


if __name__ == "__main__":
    main()
