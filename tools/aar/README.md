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
7. Posts it to the developers' Discord: `python3 tools/aar/discord_post.py post <run> --html <the AAR page> --summary <summary.md>`. Exit code 3 means it was already posted, which is fine; 2 is an error to report.

## Discord

`discord_post.py` (stdlib only) sends each AAR to the developers' Discord channel through a webhook: an embed with the title, a summary of up to 4000 characters, the run id, build and branches, and the AAR page attached as an `.html` file that developers download and open. Nothing is made public. It runs as its own step after `mark`, not inside it, so a Discord outage or a missing secret never blocks or undoes the delivered record, and the step can be rerun on its own.

| Command | What it does |
|---|---|
| `discord_post.py post <run> --html F --summary F [--title T] [--link URL]` | Copies the page and summary to `~/forge/runs/aar/<run>/aar.html` and `summary.md`, then posts. Without `--html`/`--summary` it reads those two files. The title is `--title`, else the page's `<title>`, else the summary's first heading. |
| `discord_post.py post <run> --dry-run` | Prints the exact payload and attachment; needs no secret and sends nothing. |
| `discord_post.py status [<run>]` | Lists what has been posted. |

- **Summary:** markdown, about 1,000 to 3,000 characters (Discord shows up to 4000; longer is cut). A leading `#` heading is dropped because the embed has its own title.
- **Forum or text channel:** `~/forge/admin/discord.conf` sets `DISCORD_FORUM=1` (each AAR opens its own forum post named after the AAR) or `0` (an ordinary message). If the setting does not match the channel, the poster retries once the other way and says so.
- **Ledger:** `~/forge/runs/aar/discord-posted.json` records run, message id, channel id, forum thread id, title and the page's sha256. A run already in it is refused (exit 3).
- **Secret:** the webhook URL is in `~/forge/secrets/discord.env` (mode 600), written by `~/forge/admin/discord-secrets.sh`, which prompts without echo and checks the URL with a GET. The poster never prints it, and refuses to run if the file is readable by others.
- **Limits:** the attachment must be under 10 MB. A timeout after Discord accepted a post could, in theory, lead to a second post on retry.
- **Tests:** `python3 -m unittest discover -s tools/aar/tests -v` (offline: a fake HTTP layer stands in for Discord).

Runs that should not get an AAR are recorded with `skip`.
