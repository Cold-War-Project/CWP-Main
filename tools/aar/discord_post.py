#!/usr/bin/env python3
"""Post a finished AAR to the developers' Discord channel through a webhook (stdlib only).

    python3 tools/aar/discord_post.py post <run> [--html FILE] [--summary FILE] [--title T] [--link URL] [--dry-run]
    python3 tools/aar/discord_post.py status [<run>]

`post` sends one message: an embed (title, summary up to 4000 chars, run id, build, branches) with the
AAR page attached as an .html file, so developers can open it without anything being made public.
--html and --summary are copied to ~/forge/runs/aar/<run>/aar.html and summary.md; without them the
poster reads those two files. The title comes from --title, else the page's <title>, else the summary's
first heading. If discord.conf has DISCORD_FORUM=1 (the default), the post opens a forum thread named
after the AAR. Each posted run is recorded in ~/forge/runs/aar/discord-posted.json and is never posted
twice. --dry-run prints what would be sent, needs no secret and contacts nothing.

The webhook URL is read from ~/forge/secrets/discord.env (see ~/forge/admin/discord-secrets.sh) and is
never printed, logged or written anywhere else.
"""
import argparse
import datetime as dt
import fcntl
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
WEBHOOK_RX = re.compile(r"^https://((ptb|canary)\.)?discord(app)?\.com/api/(v\d+/)?webhooks/\d+/[\w-]+$")

urlopen = urllib.request.urlopen  # tests replace this


class PostError(Exception):
    pass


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
    return {"forum": c.get("DISCORD_FORUM", "1").strip().lower() not in ("0", "no", "false", "off", "")}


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


def stage_inputs(run: str, html_src, summary_src) -> tuple:
    """Copy given files into the run's AAR dir; return (html_path, summary_path)."""
    d = run_dir(run)
    html_p, sum_p = d / "aar.html", d / "summary.md"
    for src, dst in ((html_src, html_p), (summary_src, sum_p)):
        if src:
            src = Path(src)
            if not src.is_file():
                raise PostError(f"{src} does not exist")
            d.mkdir(parents=True, exist_ok=True)
            if src.resolve() != dst.resolve():
                shutil.copyfile(src, dst)
    for p, what in ((html_p, "--html"), (sum_p, "--summary")):
        if not p.is_file():
            raise PostError(f"{p} is missing; pass {what} FILE")
    return html_p, sum_p


def page_title(html_text: str) -> str:
    m = re.search(r"<title[^>]*>(.*?)</title>", html_text, re.S | re.I)
    return htmlmod.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""


def summary_title(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return ""


def clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def build_message(run: str, html_p: Path, sum_p: Path, title: str | None, link: str | None, forum: bool) -> dict:
    html_text = html_p.read_text(errors="replace")
    summary = sum_p.read_text().strip()
    title = (title or page_title(html_text) or summary_title(summary) or f"After-action report {run}").strip()
    if summary.startswith("#"):  # the embed title replaces the summary's own heading
        summary = summary.split("\n", 1)[1].strip() if "\n" in summary else ""
    row = catalog_row(run)
    sha = str(row.get("sha") or "")[:9] or "?"
    branches = ", ".join(m.get("branch", "") for m in row.get("members", []) if m.get("branch")) or "single commit"
    fields = [{"name": "Run", "value": f"`{run}`", "inline": False},
              {"name": "Build", "value": f"`{sha}`", "inline": True},
              {"name": "Reached", "value": str(row.get("years_reached") or "?"), "inline": True},
              {"name": "Branches", "value": clip(branches, 1024), "inline": False}]
    embed = {"title": clip(title, TITLE_MAX), "description": clip(summary, SUMMARY_MAX), "fields": fields,
             "footer": {"text": "Full report attached as an HTML file. Download it and open it in a browser."}}
    if link:
        embed["url"] = link
    fname = re.sub(r"[^\w.-]", "_", f"AAR-{run}.html")
    payload = {"embeds": [embed], "allowed_mentions": {"parse": []},
               "attachments": [{"id": 0, "filename": fname, "description": clip(title, 1024)}]}
    if forum:
        payload["thread_name"] = clip(title, THREAD_NAME_MAX)
    size = html_p.stat().st_size
    if size > FILE_MAX:
        raise PostError(f"{html_p} is {size} bytes, over Discord's {FILE_MAX}-byte attachment limit")
    return {"run": run, "title": title, "payload": payload, "file": html_p, "filename": fname, "size": size}


# ---------- HTTP ----------

def multipart(payload: dict, fname: str, data: bytes) -> tuple:
    b = "----aar" + uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'.encode()
             + json.dumps(payload).encode() + b"\r\n",
             f'--{b}\r\nContent-Disposition: form-data; name="files[0]"; filename="{fname}"\r\nContent-Type: text/html\r\n\r\n'.encode()
             + data + b"\r\n", f"--{b}--\r\n".encode()]
    return b"".join(parts), f"multipart/form-data; boundary={b}"


def execute(url: str, msg: dict, retries: int = 4) -> dict:
    """POST the message to the webhook with ?wait=true and return Discord's message object."""
    body, ctype = multipart(msg["payload"], msg["filename"], msg["file"].read_bytes())
    for attempt in range(retries + 1):
        req = urllib.request.Request(url + "?wait=true", data=body, method="POST",
                                     headers={"User-Agent": UA, "Content-Type": ctype})
        try:
            with urlopen(req, timeout=60) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read() or b"{}")
            except ValueError:
                err = {}
            if e.code == 429 and attempt < retries:
                time.sleep(min(float(err.get("retry_after") or e.headers.get("Retry-After") or 1), 60))
                continue
            if e.code >= 500 and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise PostError(f"Discord answered HTTP {e.code}: code {err.get('code')} {err.get('message', '')}".strip()) from None
        except urllib.error.URLError as e:
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise PostError(f"network error: {type(e.reason).__name__}") from None
    raise PostError("gave up after retries")


def forum_mismatch(err: PostError) -> bool:
    t = str(err).lower()
    return "http 400" in t and ("thread_name" in t or "thread name" in t or "forum" in t or "220001" in t or "220003" in t)


# ---------- ledger ----------

def load_posted() -> dict:
    try:
        return json.loads(POSTED.read_text())
    except FileNotFoundError:
        return {}


def save_posted(d: dict):
    tmp = POSTED.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1))
    tmp.replace(POSTED)


# ---------- commands ----------

def cmd_post(a) -> int:
    conf = load_conf()
    forum = conf["forum"] if a.forum is None else a.forum
    html_p, sum_p = stage_inputs(a.run, a.html, a.summary)
    msg = build_message(a.run, html_p, sum_p, a.title, a.link, forum)
    if a.dry_run:
        prev = load_posted().get(a.run)
        print(json.dumps({"dry_run": True, "already_posted": bool(prev), "forum": forum,
                          "attachment": {"filename": msg["filename"], "bytes": msg["size"], "source": str(html_p)},
                          "payload_json": msg["payload"]}, indent=1, ensure_ascii=False))
        return 0
    url = webhook_url()
    AAR_DIR.mkdir(parents=True, exist_ok=True)
    with open(AAR_DIR / ".discord-post.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        posted = load_posted()
        if a.run in posted:
            p = posted[a.run]
            print(f"refusing: {a.run} was already posted at {p.get('at')} (message {p.get('message_id')})", file=sys.stderr)
            return 3
        try:
            res = execute(url, msg)
        except PostError as e:  # the conf's forum setting does not match the channel: retry once the other way
            if not forum_mismatch(e):
                raise
            forum = not forum
            msg["payload"].pop("thread_name", None)
            if forum:
                msg["payload"]["thread_name"] = clip(msg["title"], THREAD_NAME_MAX)
            print(f"note: channel did not match DISCORD_FORUM; retried with forum={int(forum)}. Fix {CONF_FILE}.", file=sys.stderr)
            res = execute(url, msg)
        rec = {"message_id": res.get("id"), "channel_id": res.get("channel_id"),
               "thread_id": res.get("channel_id") if forum else None, "forum": forum, "title": msg["title"],
               "link": a.link, "html_sha256": hashlib.sha256(html_p.read_bytes()).hexdigest(),
               "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
        posted[a.run] = rec
        save_posted(posted)
    print(f"posted {a.run}: message {rec['message_id']}" + (f" in forum thread {rec['thread_id']}" if forum else ""))
    return 0


def cmd_status(a) -> int:
    posted = load_posted()
    rows = {a.run: posted.get(a.run)} if a.run else posted
    for run, p in rows.items():
        print(f"{run}\t" + (f"posted {p['at']} message {p['message_id']}" if p else "not posted"))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("post", help="post one AAR")
    s.add_argument("run")
    s.add_argument("--html", help="the AAR page (copied to the run's AAR dir as aar.html)")
    s.add_argument("--summary", help="markdown summary for the embed (copied as summary.md)")
    s.add_argument("--title")
    s.add_argument("--link", help="optional URL the embed title links to")
    s.add_argument("--dry-run", action="store_true")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--forum", dest="forum", action="store_true", default=None, help="override DISCORD_FORUM=1")
    g.add_argument("--no-forum", dest="forum", action="store_false", help="override DISCORD_FORUM=0")
    t = sub.add_parser("status", help="show what has been posted")
    t.add_argument("run", nargs="?")
    a = p.parse_args(argv)
    try:
        return {"post": cmd_post, "status": cmd_status}[a.cmd](a)
    except PostError as e:
        print(f"discord_post: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
