#!/usr/bin/env python3
"""Post a finished AAR to the developers' Discord channel through a webhook (stdlib only).

    python3 tools/aar/discord_post.py post <run> --md FILE --summary FILE [--html FILE] [--title T] [--link URL] [--dry-run]
    python3 tools/aar/discord_post.py status [<run>]

`post` sends one message: an embed (title, summary up to 4000 chars, run id, build, branches) with the
full report attached as a file, so developers can read it without anything being made public. Jack
prefers the report as markdown (aar.md, which Discord previews in the client); an .html page also works.
--md, --html and --summary are copied to ~/forge/runs/aar/<run>/aar.md, aar.html and summary.md; without
them the poster reads those files. The markdown report is attached; the HTML page only when there is none. The title comes from --title, else the report's
first heading or <title>, else the summary's first heading. If discord.conf has DISCORD_FORUM=1 (the default), the post opens a forum thread named
after the AAR. Each posted run is recorded in ~/forge/runs/aar/discord-posted.json and is never posted
twice. --dry-run prints what would be sent, needs no secret, writes nothing and contacts nothing.

Exit codes: 0 posted; 2 error, nothing posted; 3 already posted (or an earlier attempt's outcome is unknown,
see `status`); 4 outcome unknown, check the channel before rerunning with --force.

The webhook URL is read from ~/forge/secrets/discord.env (see ~/forge/admin/discord-secrets.sh) and is
never printed, logged or written anywhere else.
"""
import argparse
import datetime as dt
import fcntl
import http.client
import hashlib
import html as htmlmod
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HOME = Path.home()
AAR_DIR = Path(os.environ.get("CWP_AAR_DIR", HOME / "forge/runs/aar"))
ENV_FILE = Path(os.environ.get("CWP_DISCORD_ENV", HOME / "forge/secrets/discord.env"))
CONF_FILE = Path(os.environ.get("CWP_DISCORD_CONF", HOME / "forge/admin/discord.conf"))
CATALOG = Path(os.environ.get("CWP_RUNS_CATALOG", HOME / "forge/runs/catalog.jsonl"))
POSTED = AAR_DIR / "discord-posted.json"

UA = "DiscordBot (https://example.invalid, 1.0)"
SUMMARY_MAX = 4000
TITLE_MAX = 256
THREAD_NAME_MAX = 100
FILE_MAX = 10 * 1024 * 1024  # Discord's attachment limit for servers without boosts
WEBHOOK_RX = re.compile(r"^https://((ptb|canary)\.)?discord(app)?\.com/api/(v\d+/)?webhooks/\d+/[\w-]+\Z", re.ASCII)
FORUM_MISMATCH_CODES = {220001, 220003}  # forum post without thread_name / thread_name outside a forum
RETRY_AFTER_MAX = 60

urlopen = urllib.request.urlopen  # tests replace this


class PostError(Exception):
    def __init__(self, msg, status=None, code=None):
        super().__init__(msg)
        self.status, self.code = status, code


class UnknownOutcome(PostError):
    """Discord may or may not have accepted the post (timeout, dropped connection, 5xx after sending)."""


# ---------- settings and secrets ----------

def read_kv(path: Path) -> dict:
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            k, sep, v = line.partition("=")
            if sep:
                out[k.strip()] = v.strip()
    return out


def load_conf() -> dict:
    c = read_kv(CONF_FILE)
    tags = [t.strip() for t in c.get("DISCORD_FORUM_TAGS", "").split(",") if t.strip()]
    if any(not t.isdigit() for t in tags):
        raise PostError(f"DISCORD_FORUM_TAGS in {CONF_FILE} must be comma-separated tag ids")
    return {"forum": c.get("DISCORD_FORUM", "1").strip().lower() not in ("0", "no", "false", "off", ""), "tags": tags}


def webhook_url() -> str:
    if not ENV_FILE.exists():
        raise PostError(f"no {ENV_FILE}; run ~/forge/admin/discord-secrets.sh first")
    if ENV_FILE.stat().st_mode & 0o077:
        raise PostError(f"{ENV_FILE} is readable by others; chmod 600 it")
    url = read_kv(ENV_FILE).get("DISCORD_WEBHOOK_URL", "")
    if not WEBHOOK_RX.match(url):
        raise PostError(f"DISCORD_WEBHOOK_URL in {ENV_FILE} is missing or malformed")
    return url


# ---------- run metadata and AAR inputs ----------

def catalog_row(run: str) -> dict:
    row = {}
    if CATALOG.exists():
        with open(CATALOG) as f:
            for line in f:
                if run in line:
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    if r.get("run") == run:
                        row = r  # newest row wins
    return row


def run_dir(run: str) -> Path:
    return AAR_DIR / run.replace("/", "_")


REPORT_TYPES = {".md": "text/markdown; charset=utf-8", ".html": "text/html; charset=utf-8"}


def resolve_inputs(run: str, md_src, html_src, summary_src) -> tuple:
    """Return (attachment source, summary, files to stage, staged attachment path).

    The attachment is the markdown report (--md, else the staged aar.md); only without one is the HTML page
    (--html, else the staged aar.html) attached. Given files are staged as aar.md / aar.html / summary.md.
    """
    d = run_dir(run)
    stage = []
    for src, ext, flag in ((md_src, ".md", "--md"), (html_src, ".html", "--html"), (summary_src, ".md", "--summary")):
        if src:
            p = Path(src)
            if p.suffix.lower() != ext:
                raise PostError(f"{flag} must be a {ext} file, not {p}")
            if not p.is_file():
                raise PostError(f"{p} does not exist")
    # a staged aar.md from an earlier call counts only when no new --html page is given
    md = Path(md_src) if md_src else (d / "aar.md" if (d / "aar.md").is_file() and not html_src else None)
    html = Path(html_src) if html_src else (d / "aar.html" if (d / "aar.html").is_file() else None)
    summary = Path(summary_src) if summary_src else d / "summary.md"
    if not (md or html):
        raise PostError(f"no report: pass --md FILE (or --html FILE); {d / 'aar.md'} is missing")
    if not summary.is_file():
        raise PostError(f"{summary} is missing; pass --summary FILE")
    for src, name in ((md_src, "aar.md"), (html_src, "aar.html"), (summary_src, "summary.md")):
        if src:
            stage.append((Path(src), d / name))
    att = md or html
    return att, summary, stage, d / ("aar" + att.suffix.lower())


def stage_inputs(run: str, stage: list):
    """Keep copies of the given report files and summary in the run's AAR dir."""
    run_dir(run).mkdir(parents=True, exist_ok=True)
    for src, dst in stage:
        if src.resolve() != dst.resolve():
            shutil.copyfile(src, dst)


def page_title(html_text: str) -> str:
    m = re.search(r"<title[^>]*>(.*?)</title>", html_text, re.S | re.I)
    return htmlmod.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""


def summary_title(text: str) -> str:
    for line in text.lstrip("\ufeff").splitlines():
        if re.match(r"#{1,6}\s+\S", line):
            return line.lstrip("#").strip()
    return ""


def clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def build_message(run: str, att_p: Path, sum_p: Path, title: str | None, link: str | None, forum: bool,
                  tags=()) -> dict:
    ext = att_p.suffix.lower()
    text = att_p.read_text(errors="replace")
    summary = sum_p.read_text().strip()
    doc_title = summary_title(text) if ext == ".md" else page_title(text)
    title = (title or doc_title or summary_title(summary) or f"After-action report {run}").strip()
    if summary.startswith("#"):  # the embed title replaces the summary's own heading
        summary = summary.split("\n", 1)[1].strip() if "\n" in summary else ""
    row = catalog_row(run)
    sha = str(row.get("sha") or "")[:9] or "?"
    branches = ", ".join(m.get("branch", "") for m in row.get("members", []) if m.get("branch")) or "single commit"
    fields = [{"name": "Run", "value": f"`{run}`", "inline": False},
              {"name": "Build", "value": f"`{sha}`", "inline": True},
              {"name": "Reached", "value": str(row.get("years_reached") or "?"), "inline": True},
              {"name": "Branches", "value": clip(branches, 1024), "inline": False}]
    if not summary:
        raise PostError(f"{sum_p} has no text besides its heading")
    embed = {"title": clip(title, TITLE_MAX), "description": clip(summary, SUMMARY_MAX), "fields": fields,
             "footer": {"text": "Full report attached as a markdown file." if ext == ".md" else
                        "Full report attached as an HTML file. Download it and open it in a browser."}}
    if link:
        if not re.match(r"^https?://\S+\Z", link):
            raise PostError("--link must be an http(s) URL")
        embed["url"] = link
    fname = re.sub(r"[^\w.-]", "_", f"AAR-{run}{ext}")
    payload = {"embeds": [embed], "allowed_mentions": {"parse": []},
               "attachments": [{"id": 0, "filename": fname, "description": clip(title, 1024)}]}
    msg = {"run": run, "title": title, "payload": payload, "filename": fname, "tags": list(tags),
           "ctype": REPORT_TYPES[ext]}
    set_forum(msg, forum)
    size = att_p.stat().st_size
    if size > FILE_MAX:
        raise PostError(f"{att_p} is {size} bytes, over Discord's {FILE_MAX}-byte attachment limit")
    if size == 0:
        raise PostError(f"{att_p} is empty")
    msg.update(file=att_p, size=size)
    return msg


def set_forum(msg: dict, forum: bool):
    msg["forum"] = forum
    for k in ("thread_name", "applied_tags"):
        msg["payload"].pop(k, None)
    if forum:
        msg["payload"]["thread_name"] = clip(msg["title"], THREAD_NAME_MAX)
        if msg["tags"]:
            msg["payload"]["applied_tags"] = msg["tags"]


# ---------- HTTP ----------

def multipart(payload: dict, fname: str, data: bytes, ftype: str = "text/html") -> tuple:
    b = "----aar" + uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'.encode()
             + json.dumps(payload).encode() + b"\r\n",
             f'--{b}\r\nContent-Disposition: form-data; name="files[0]"; filename="{fname}"\r\nContent-Type: {ftype}\r\n\r\n'.encode()
             + data + b"\r\n", f"--{b}--\r\n".encode()]
    return b"".join(parts), f"multipart/form-data; boundary={b}"


def execute(url: str, msg: dict, retries: int = 4) -> dict:
    """POST the message to the webhook with ?wait=true and return Discord's message object.

    Retries only where Discord certainly did not take the post: 429, 503, and failures while sending.
    Anything after the request went out (timeout, dropped connection, other 5xx, unreadable 200) raises
    UnknownOutcome, because retrying could create a second post.
    """
    body, ctype = multipart(msg["payload"], msg["filename"], msg["data"], msg["ctype"])
    for attempt in range(retries + 1):
        req = urllib.request.Request(url + "?wait=true", data=body, method="POST",
                                     headers={"User-Agent": UA, "Content-Type": ctype})
        try:
            with urlopen(req, timeout=60) as r:
                raw = r.read()
            try:
                res = json.loads(raw or b"{}")
            except ValueError:
                raise UnknownOutcome("Discord answered 200 with a body that is not JSON") from None
            if not res.get("id"):
                raise UnknownOutcome("Discord answered 200 without a message id")
            return res
        except urllib.error.HTTPError as e:  # a subclass of URLError: handle it first
            try:
                err = json.loads(e.read() or b"{}")
            except ValueError:
                err = {}
            if not isinstance(err, dict):
                err = {}
            detail = f"code {err.get('code')} {err.get('message', '')}".strip()
            if isinstance(err.get("errors"), dict):
                detail += f" (fields: {', '.join(sorted(err['errors']))})"
            if e.code == 429:
                wait = float(err.get("retry_after") or e.headers.get("X-RateLimit-Reset-After")
                             or e.headers.get("Retry-After") or 1)
                if wait > RETRY_AFTER_MAX or attempt == retries:
                    raise PostError(f"Discord rate limit: retry after {wait:.0f} s", 429, err.get("code")) from None
                time.sleep(wait)
                continue
            if e.code == 503 and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            if e.code >= 500:
                raise UnknownOutcome(f"Discord answered HTTP {e.code}; the post may or may not exist", e.code) from None
            raise PostError(f"Discord answered HTTP {e.code}: {detail}", e.code, err.get("code")) from None
        except urllib.error.URLError as e:  # raised by urllib only while sending: nothing was accepted
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise PostError(f"network error: {type(e.reason).__name__}") from None
        except (OSError, http.client.HTTPException) as e:  # timeout or drop while waiting for the answer
            raise UnknownOutcome(f"no answer from Discord ({type(e).__name__}); the post may or may not exist") from None
    raise PostError("gave up after retries")


def forum_mismatch(err: PostError) -> bool:
    return err.status == 400 and err.code in FORUM_MISMATCH_CODES


# ---------- ledger ----------

def load_posted() -> dict:
    try:
        d = json.loads(POSTED.read_text())
    except FileNotFoundError:
        return {}
    except ValueError:
        raise PostError(f"{POSTED} is not valid JSON; fix it by hand") from None
    if not isinstance(d, dict):
        raise PostError(f"{POSTED} is not a JSON object; fix it by hand")
    return d


def save_posted(d: dict):
    POSTED.parent.mkdir(parents=True, exist_ok=True)
    tmp = POSTED.with_suffix(".tmp")
    with open(tmp, "w") as f:
        f.write(json.dumps(d, indent=1))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(POSTED)


def now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


# ---------- commands ----------

def cmd_post(a) -> int:
    conf = load_conf()
    forum = conf["forum"] if a.forum is None else a.forum
    att_p, sum_p, stage, staged_att = resolve_inputs(a.run, a.md, a.html, a.summary)
    msg = build_message(a.run, att_p, sum_p, a.title, a.link, forum, conf["tags"])
    if a.dry_run:  # reads only; writes and sends nothing
        prev = load_posted().get(a.run)
        print(json.dumps({"dry_run": True, "already_posted": bool(prev), "forum": forum,
                          "attachment": {"filename": msg["filename"], "bytes": msg["size"], "source": str(att_p)},
                          "payload_json": msg["payload"]}, indent=1, ensure_ascii=False))
        return 0
    url = webhook_url()
    AAR_DIR.mkdir(parents=True, exist_ok=True)
    with open(AAR_DIR / ".discord-post.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        posted = load_posted()
        prev = posted.get(a.run)
        if prev and not a.force:
            if prev.get("state") == "sending":
                print(f"refusing: an earlier post of {a.run} ({prev.get('at')}) ended without a clear answer. Check the "
                      f"channel; if the AAR is not there, rerun with --force.", file=sys.stderr)
            else:
                print(f"refusing: {a.run} was already posted at {prev.get('at')} (message {prev.get('message_id')})",
                      file=sys.stderr)
            return 3
        if prev:
            print(f"note: --force, replacing the ledger entry for {a.run}", file=sys.stderr)
        stage_inputs(a.run, stage)
        msg["file"] = staged_att
        msg["data"] = staged_att.read_bytes()  # read once: what is sent is what the ledger hashes
        posted[a.run] = {"state": "sending", "at": now()}  # in-flight marker: a crash from here on blocks a blind repost
        save_posted(posted)
        try:
            try:
                res = execute(url, msg)
            except PostError as e:  # the conf's forum setting does not match the channel: retry once the other way
                if isinstance(e, UnknownOutcome) or not forum_mismatch(e):
                    raise
                set_forum(msg, not forum)
                print(f"note: the channel did not match DISCORD_FORUM={int(forum)}; retried with "
                      f"{int(msg['forum'])}. Fix {CONF_FILE}.", file=sys.stderr)
                res = execute(url, msg)
        except UnknownOutcome:
            raise  # leave the in-flight marker
        except PostError:  # Discord refused: nothing was posted
            if prev:
                posted[a.run] = prev
            else:
                posted.pop(a.run, None)
            save_posted(posted)
            raise
        forum = msg["forum"]
        rec = {"state": "posted", "message_id": res.get("id"), "channel_id": res.get("channel_id"),
               "thread_id": res.get("channel_id") if forum else None, "forum": forum, "title": msg["title"],
               "link": a.link, "attachment": msg["filename"], "attachment_sha256": hashlib.sha256(msg["data"]).hexdigest(), "at": now()}
        posted[a.run] = rec
        save_posted(posted)
    print(f"posted {a.run}: message {rec['message_id']}" + (f" in forum thread {rec['thread_id']}" if forum else ""))
    return 0


def cmd_status(a) -> int:
    posted = load_posted()
    rows = {a.run: posted.get(a.run)} if a.run else posted
    for run, p in rows.items():
        if not p:
            state = "not posted"
        elif p.get("state") == "sending":
            state = f"UNKNOWN since {p.get('at')}: check the channel, then rerun post with --force if it is missing"
        else:
            state = f"posted {p.get('at')} message {p.get('message_id')}"
        print(f"{run}\t{state}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("post", help="post one AAR")
    s.add_argument("run")
    s.add_argument("--md", help="the full AAR as markdown: the attachment (copied to the run's AAR dir as aar.md)")
    s.add_argument("--html", help="optional AAR page, saved as aar.html; attached only when there is no markdown report")
    s.add_argument("--summary", help="markdown summary for the embed (copied as summary.md)")
    s.add_argument("--title")
    s.add_argument("--link", help="optional URL the embed title links to")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--force", action="store_true", help="post even if the ledger has this run (after checking the channel)")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--forum", dest="forum", action="store_true", default=None, help="override DISCORD_FORUM=1")
    g.add_argument("--no-forum", dest="forum", action="store_false", help="override DISCORD_FORUM=0")
    t = sub.add_parser("status", help="show what has been posted")
    t.add_argument("run", nargs="?")
    a = p.parse_args(argv)
    try:
        return {"post": cmd_post, "status": cmd_status}[a.cmd](a)
    except UnknownOutcome as e:
        print(f"discord_post: {e}. Check the channel before posting again.", file=sys.stderr)
        return 4
    except PostError as e:
        print(f"discord_post: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
