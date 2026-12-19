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

- **Major unions:** when the build has the major-unions branch, facts.json has `union_counts` (global `cwp_union_count_<kind>_<U>` values) and the digest a "Major unions" list for the Eclectic outcomes section.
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
7. Posts it to the developers' Discord: `python3 tools/aar/discord_post.py post <run> --md <report.md> --summary <summary.md> [--html <page>]`. Jack wants the attached report as **markdown** (2026-12-11): write the full AAR as a markdown file alongside the published page (same text and sections; tables as markdown tables; the chart as a short table of the numbers). `--html` is optional: the page is saved locally and attached only when no markdown report exists. Exit 0 posted; 3 already posted, which is fine; 2 an error, nothing posted; 4 outcome unknown (see below), report it and do not rerun.

## Ending counts (outcome ledger)

Every mainline journal entry records the ending it reached with `cwp_record_ending` (mod, `common/scripted_effects/cwp_outcome_ledger.txt`), which keeps a global counter `cwp_end_<JE>__<END>` and marks the country. `extract` reads the counters into `facts.json` `ending_counts`, appends the run to `~/forge/runs/aar/ending-counts.csv` (one row per ending reached, plus a marker row per ledger run), and writes digest section 11: this run's endings against the target shares, and the running share of each ending across all ledger runs, flagged `low`/`high` when it is more than 1.64 standard errors outside its range. Targets are read from `docs/agents/areas/outcome-targets.tsv` at the run's build commit (`git show <sha>:...`), else from this checkout. Builds before the ledger show a one-line notice; a ledger build is recognised by `common/scripted_effects/cwp_outcome_ledger.txt` at its commit, so a run that reached no ending still counts. Running shares cover every ledger run in the CSV, so after a tuning fix the old runs still weigh in: read the per-build rows in the CSV when judging a fix. The snapshot section's budget dropped from 13,000 to 11,500 bytes to make room. The AAR narrative reports the flagged endings and the world-state checks listed at the end of the section (rows of kind `sys`, measured from the other sections). Jack's rule: endings vary across runs, weighted by how certain they were in real life; 7 historical endings in 7 runs is a flag, as is 0.

## Discord

`discord_post.py` (stdlib only) sends each AAR to the developers' Discord channel through a webhook: an embed with the title, a summary of up to 4000 characters, the run id, build and branches, and the full AAR attached as a markdown file (Jack's preference; an `.html` page also works). Nothing is made public. It runs as its own step after `mark`, not inside it, so a Discord outage or a missing secret never blocks or undoes the delivered record, and the step can be rerun on its own.

| Command | What it does |
|---|---|
| `discord_post.py post <run> --md F --summary F [--html F] [--title T] [--link URL]` | Copies the files to `~/forge/runs/aar/<run>/aar.md`, `aar.html` and `summary.md`, then posts with `aar.md` attached as `AAR-<run>.md` (`aar.html` only if there is no markdown). Without the flags it reads those files. The title is `--title`, else the report's first `#` heading (or the page's `<title>`), else the summary's first heading. |
| `discord_post.py post <run> --dry-run` | Prints the exact payload and attachment; needs no secret, writes and sends nothing. |
| `discord_post.py post <run> --force` | Posts even though the ledger has the run. Use it only after checking the channel. |
| `discord_post.py status [<run>]` | Lists what has been posted. |

- **Summary:** markdown, about 1,000 to 3,000 characters (Discord shows up to 4000; longer is cut). A leading `#` heading is dropped because the embed has its own title.
- **Forum or text channel:** `~/forge/admin/discord.conf` sets `DISCORD_FORUM=1` (each AAR opens its own forum post named after the AAR) or `0` (an ordinary message). If Discord answers that the setting does not match the channel (error 220001 or 220003), the poster retries once the other way and says so. A forum that requires tags needs `DISCORD_FORUM_TAGS=<tag id>,<tag id>`.
- **Ledger:** `~/forge/runs/aar/discord-posted.json` records run, message id, channel id, forum thread id, title, the attachment's name and sha256. A run already in it is refused (exit 3). Before sending, the poster writes an in-flight marker for the run; a clear refusal from Discord removes it, success replaces it with the record.
- **Secret:** the webhook URL is in `~/forge/secrets/discord.env` (mode 600), written by `~/forge/admin/discord-secrets.sh`, which prompts without echo and checks the URL with a GET. The poster never prints it, and refuses to run if the file is readable by others.
- **Double posts:** the poster retries only where Discord certainly took nothing: 429 (up to 60 s waits), 503, and failures while sending. A timeout, dropped connection, other 5xx or unreadable answer after sending exits 4 and leaves the marker, so later runs refuse until someone checks the channel (`status` shows UNKNOWN) and reruns with `--force` if the AAR is missing.
- **Limits:** the attachment must be under 10 MB. The poster must run on Forge, where the secret is.
- **Tests:** `python3 -m unittest discover -s tools/aar/tests -v` (offline: a fake HTTP layer stands in for Discord).

Runs that should not get an AAR are recorded with `skip`.
