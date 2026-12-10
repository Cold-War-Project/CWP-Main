# tools/aar: after-action reports for long observer runs

Jack wants a qualitative after-action report (AAR) for each long observer run, describing what the simulated world looks like by the end. `aar.py` (stdlib Python) extracts the facts for one finished run. A separate step writes the narrative from them.

## Subcommands

Run these from a checkout root:

| Command | What it does |
|---|---|
| `python3 tools/aar/aar.py pending` | Lists catalogued runs that still need an AAR. A run qualifies when it is an observer run, its status is ok, it reached 1985 or later, its saves are still present, and it is neither delivered nor skipped. |
| `python3 tools/aar/aar.py extract <run or outdir>` | Writes `facts.json` (the full fact set) and `digest.md` (a compact summary, about 50 KB, hard cap 55 KB) for the run. |
| `python3 tools/aar/aar.py mark <run> <url>` | Records the published AAR for the run as delivered. |
| `python3 tools/aar/aar.py skip <run> <reason>` | Records a run as skipped, so `pending` leaves it out. For example, the backlog from before AARs existed was skipped with the reason "backlog, pre-AAR". |

## Where things live

- **Outputs:** `~/forge/runs/aar/<run>/facts.json` and `digest.md`.
- **State:** `~/forge/runs/aar/state.json` has two maps, `delivered` (run → url, at) and `skipped` (run → reason, at).
- **Inputs, all read-only:**
  - `~/forge/runs/catalog.jsonl`, the cwp-runs catalog (the newest row per outdir wins).
  - The econ_bench ingest at `~/forge/econ-runs/obs-<run>/run-001/*.json`, sampled about once a year. It supplies economy, rulers, governments, blocs and journal entries.
  - The observer per-save dumps at `<outdir>/<Y-M-D>.json`. They supply wars, state owners, subjects, existing countries and cwp_ variables.
  - A fallback for runs with no econ dir: `econ_bench` extract streamed from `saves/*.v3.zst`, cached in `/mnt/storage/aar-scratch/<run>/econ`. Never use /tmp.
- **Known data gaps** are listed at the end of every digest. For example: war sides are not recorded, journal-entry completion is not recorded, and coup flags carry no owner.

## Recurring workflow

A cloud thread wakes every 2 hours and does the following:

1. Runs `pending`.
2. For each new run, runs `extract`.
3. Writes the AAR narrative from `digest.md`, using `facts.json` where it needs detail.
4. Has a fresh reviewer agent check the narrative against the run data. The reviewer gets the text and the data paths only. Fix what it finds.
5. Publishes the AAR.
6. Calls `mark <run> <url>`.

Runs that should not get an AAR are recorded with `skip`.
