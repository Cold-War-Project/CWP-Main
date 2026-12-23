"""labour_density: the factor-intensity (labour-density) rule (docs/agents/areas/labour-density.md).

Run from the mod root (stdlib only):

  python3 -m tools.labour_density calibrate SAVE [SAVE ...] --rev REV [--report OUT.md]
                                         # step 0(a): wage bill / VA by class, W0 (saves may be .zst)
  python3 -m tools.labour_density plan [--base REF]       # per building: class, jobs ratio r, recipe factor f
  python3 -m tools.labour_density apply --base REF [--write] [--report OUT.md]
                                         # rewrite PMs (jobs x r, goods x f, skill mix) and history (levels / f)
  python3 -m tools.labour_density check [--base REF]      # the static checks (exit 1 on a failure)
  python3 -m tools.labour_density addon --w0 W0 [--write]  # part 2: the labor-intensive rung of the automation groups
  python3 -m tools.labour_density planner [--write]       # the AI planner's caps in output units (reads factors.tsv)
"""
import argparse
import os
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="labour_density", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calibrate")
    c.add_argument("saves", nargs="+")
    c.add_argument("--rev", required=True)
    c.add_argument("--report")
    p = sub.add_parser("plan")
    p.add_argument("--base")
    a = sub.add_parser("apply")
    a.add_argument("--base", required=True)
    a.add_argument("--write", action="store_true")
    a.add_argument("--report")
    k = sub.add_parser("check")
    k.add_argument("--base")
    k.add_argument("--report")
    g = sub.add_parser("margins")
    g.add_argument("save")
    d = sub.add_parser("addon")
    d.add_argument("--w0", type=float, required=True)
    d.add_argument("--write", action="store_true")
    n = sub.add_parser("planner")
    n.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    args.root = os.path.abspath(args.root)
    if args.cmd == "calibrate":
        from . import calibrate
        return calibrate.run(args)
    if args.cmd in ("plan", "apply"):
        from . import apply
        return apply.run(args)
    if args.cmd == "margins":
        from . import calibrate
        return calibrate.run_margins(args)
    if args.cmd == "addon":
        from . import addon
        return addon.run(args)
    if args.cmd == "planner":
        from . import planner
        return planner.run(args)
    if args.cmd == "check":
        from . import check
        return check.run(args)


if __name__ == "__main__":
    sys.exit(main())
