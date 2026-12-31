"""How many processor threads or worker processes the tools may use: CWP_CLOTHES_THREADS, default all. Import it before numpy and numba.
Both fix their number of threads when they are loaded."""
import os

THREADS = int(os.environ.get("CWP_CLOTHES_THREADS") or os.cpu_count() or 1)
if os.environ.get("CWP_CLOTHES_THREADS"):
    for k in ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = str(min(THREADS, os.cpu_count() or 1))
