"""Run tools/round_pm.py --write on a mod root after a generator wrote production-method numbers, so the output keeps
the PM number rounding rule (docs/agents/areas/pm-number-rounding.md). Idempotent."""
import os
import subprocess
import sys

def round_after_write(root="."):
    root = os.path.abspath(root)
    tool = os.path.join(root, "tools", "round_pm.py")
    if not os.path.exists(tool):
        print("round_pm_hook: %s missing, PM numbers left as generated" % tool)
        return 1
    r = subprocess.run([sys.executable, tool, "--write"], cwd=root)
    return r.returncode
