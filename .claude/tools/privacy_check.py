#!/usr/bin/env python3
"""Block personal or secret data before it reaches the public GitHub repo.

The repo is public and watched, so every push is published for good. This checks
the commits a push would publish: their added lines, commit messages and author
emails. See docs/agents/privacy.md for the rule and what to write instead.

Usage:
  privacy_check.py                       commits on HEAD not yet on any origin branch
  privacy_check.py --range A..B          commits in a git range
  privacy_check.py --tree [REF] [PATH..] every tracked file at REF (default HEAD), for audits
  privacy_check.py --pre-push REMOTE URL git pre-push hook mode (ref lines on stdin)
  privacy_check.py --staged              what `git commit` is about to record (pre-commit hook)
  privacy_check.py --identity            fail if this clone's commit identity is not a noreply address

Hooks are wired by .claude/tools/privacy_setup.sh (core.hooksPath=.githooks).
Your own published identity: `Name <email>` lines in $CWP_PRIVACY_IDENTITY or ~/.config/cwp-privacy/identity.txt.
Extra private patterns (your own name, hostnames, webhook hosts) live OUTSIDE the repo, one
regex per line, in $CWP_PRIVACY_EXTRA or ~/.config/cwp-privacy/extra.txt. Findings that are
false positives go in .claude/tools/privacy_allow.txt (see its header).

A line that must keep a match (rare, e.g. a doc that quotes a pattern) can carry the
marker  privacy-ok  on the same line. Exit status: 0 clean, 1 findings, 2 usage error.
"""
import fnmatch
import os
import re
import subprocess
import sys
import tempfile

# Content of added lines and commit messages.
LINE_PATTERNS = [
    ("home path", re.compile(r"/home/(?!(?:user|username|you|me|runner)(?![\w.-]))[A-Za-z_][\w-]*")),
    ("home path", re.compile(r"/Users/(?!(?:user|username|you|Shared)(?![\w.-]))[A-Za-z][\w.-]*", re.I)),
    ("home path", re.compile(r"\b[A-Za-z]:[\\/]+Users[\\/]+(?!(?:user|username|you|Public)(?![\w.-]))[A-Za-z][\w.-]*", re.I)),
    ("Claude session link", re.compile(r"claude\.ai/(?:code|chat|project)/\S+")),
    ("Claude session id", re.compile(r"\b(?:session|cmsg|chan|user)_01[A-Za-z0-9]{16,}")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("API key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{24,}")),
    ("AWS key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("password or secret", re.compile(r"(?i)\b(?:password|passwd|api_?key|secret_?key|auth_?token|access_?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s]{6,}")),
    ("Discord webhook", re.compile(r"discord(?:app)?\.com/api/(?:v\d+/)?webhooks/\S+")),
    ("Slack webhook", re.compile(r"hooks\.slack\.com/services/\S+")),
    ("Slack token", re.compile(r"\bxox[abprs]-[0-9A-Za-z-]{10,}")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("private IP", re.compile(r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}\b")),
    ("email address", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}\b")),
]
# Only in commit messages: trailers that agent harnesses may add.
MESSAGE_PATTERNS = [("session trailer", re.compile(r"^Claude-Session\S*:", re.M | re.I))]
OK_EMAIL = re.compile(r"(?:^git@github\.com|noreply@anthropic\.com|@users\.noreply\.github\.com|^noreply@github\.com|@example\.(?:com|org)|@paradoxplaza\.com|\.(?:png|jpe?g|gif|svg|dds|webp|tga))$", re.I)
SKIP_FILES = re.compile(r"\.(?:dds|png|tga|jpg|jpeg|gif|webp|ttf|otf|fnt|mesh|anim|wav|ogg|bank|bk2|pyc)$", re.I)
# Not generated as text at all (big binaries, no paths inside); SKIP_FILES drops any that slip by.
MEDIA_EXCLUDE = [f":(top,exclude,glob)**/*.{e}" for e in ("dds", "png", "tga", "jpg", "jpeg", "gif", "webp", "ttf", "otf",
                                                       "fnt", "mesh", "anim", "wav", "ogg", "bank", "bk2", "bin", "bmp", "pyc")]
ALLOW_MARK = "privacy-ok"
ZERO = "0" * 40
ALLOW_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "privacy_allow.txt")


def load_allow():
    """privacy_allow.txt: `path-glob  substring` per line (# comments). Matches a finding in that path whose hit contains the substring."""
    rules = []
    try:
        for ln in open(ALLOW_FILE, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                parts = ln.split(None, 1)
                if len(parts) == 2:
                    rules.append((parts[0], parts[1]))
                else:
                    print(f"privacy_check: ignoring allow rule without matched text: {ln}", file=sys.stderr)
    except OSError:
        pass
    return rules


def allowed(path, hit, rules):
    path = path.split(":")[0] if path.count(":") == 1 and not path.startswith("<") else path
    return any(fnmatch.fnmatch(path, g) and sub in hit for g, sub in rules)


def load_extra():
    """Private patterns kept outside the repo so the public tree never contains them."""
    f = os.environ.get("CWP_PRIVACY_EXTRA") or os.path.expanduser("~/.config/cwp-privacy/extra.txt")
    out = []
    if os.environ.get("CWP_PRIVACY_EXTRA") and not os.path.exists(f):
        print(f"privacy_check: WARNING extra pattern file not found: {f}", file=sys.stderr)
    try:
        for ln in open(f, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                try:
                    out.append(("private pattern", re.compile(ln, re.I)))
                except re.error:
                    print(f"privacy_check: bad regex in {f}: {ln}", file=sys.stderr)
    except OSError:
        pass
    return out


def load_identities():
    """Identities the owner chose to publish: `Name <email>` per line in $CWP_PRIVACY_IDENTITY or
    ~/.config/cwp-privacy/identity.txt (outside the repo). Exempt from the name/email checks."""
    f = os.environ.get("CWP_PRIVACY_IDENTITY") or os.path.expanduser("~/.config/cwp-privacy/identity.txt")
    out = []
    try:
        for ln in open(f, encoding="utf-8"):
            m = re.match(r"\s*(.*?)\s*<([^>]+)>\s*$", ln)
            if m and not ln.lstrip().startswith("#"):
                out.append((m.group(1).lower(), m.group(2).lower()))
    except OSError:
        pass
    return out


IDENTITIES = load_identities()
ID_NAMES = {n for n, _ in IDENTITIES}
ID_EMAILS = {e for _, e in IDENTITIES}
LINE_PATTERNS += load_extra()


# Fixed diff/path settings so a user's git config cannot hide paths from the parser.
GIT = ["git", "-c", "core.quotePath=false", "-c", "diff.noprefix=false", "-c", "diff.mnemonicPrefix=false", "-c", "log.showSignature=false"]


def git(*args, check=True):
    r = subprocess.run([*GIT, *args], capture_output=True, text=True, errors="replace")
    if check and r.returncode:
        sys.exit(f"privacy_check: git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def git_lines(*args):
    """Yield git's output one raw line at a time: one commit's diff can be over 1 GB, too big to hold in memory."""
    with tempfile.TemporaryFile() as err:
        with subprocess.Popen([*GIT, *args], stdout=subprocess.PIPE, stderr=err) as p:
            yield from p.stdout
        if p.returncode:
            err.seek(0)
            sys.exit(f"privacy_check: git {' '.join(args)} failed: {err.read().decode('utf-8', 'replace').strip()}")


def line_hits(text):
    if ALLOW_MARK in text:
        return []
    out = []
    for name, pat in LINE_PATTERNS:
        for m in pat.finditer(text):
            if name == "email address" and (OK_EMAIL.search(m.group(0)) or m.group(0).lower() in ID_EMAILS):
                continue
            if name == "private pattern" and m.group(0).lower() in ID_NAMES:
                continue
            out.append((name, m.group(0)))
    return out


def known_emails():
    """Author emails already public in origin's history are not new exposure."""
    known = os.environ.get("CWP_PRIVACY_KNOWN_REV")  # CI: history before the push, not the pushed branch itself
    return {e.lower() for e in git("log", known or "--remotes=origin", "--format=%ae%n%ce").split()}


def scan_diff(lines, short):
    """Findings in the added lines of a diff, given as an iterable of raw (bytes) lines."""
    findings = []
    path, header = None, False
    for raw in lines:
        if not header and not raw.startswith((b"+", b"diff --")):
            continue  # removed lines and hunk headers: nothing to scan, so don't decode them
        ln = raw.decode("utf-8", "replace").rstrip("\r\n")
        if ln.startswith("diff --git ") or ln.startswith("diff --cc ") or ln.startswith("diff --combined "):
            path, header = None, True
            continue
        if header:
            if ln.startswith("+++ "):
                p = ln[4:].split("\t")[0].strip()
                if p.startswith('"') and p.endswith('"'):
                    p = p[1:-1]
                path = p[2:] if p.startswith("b/") else None  # None: /dev/null (deleted file)
            elif ln.startswith("@@"):
                header = False
            continue
        if path is None or not ln.startswith("+") or SKIP_FILES.search(path):
            continue
        for part in ln[1:].splitlines():  # other line breaks (\r, \u2028): a privacy-ok covers only its own line
            for name, hit in line_hits(part):
                findings.append((short, path, name, hit))
    return findings


def scan_staged():
    diff = git_lines("diff", "--cached", "--format=", "--no-color", "--no-ext-diff", "--text", "--no-textconv", "-U0",
                     "--src-prefix=a/", "--dst-prefix=b/", "--", ":/", *MEDIA_EXCLUDE)
    return scan_diff(diff, "staged")


def check_identity():
    findings = []
    for key in ("user.name", "user.email"):
        v = git("config", key, check=False).strip()
        if not v:
            findings.append(("config", key, "no commit identity", "run .claude/tools/privacy_setup.sh"))
        elif (key == "user.email" and v.lower() in ID_EMAILS) or (key == "user.name" and v.lower() in ID_NAMES):
            continue  # the owner's own configured identity
        elif key == "user.email" and not OK_EMAIL.search(v):
            findings.append(("config", key, "commit email is not a noreply address", v))
        elif key == "user.name" and not re.fullmatch(r"Claude(?: [\w.-]+)*|JackEPepper|github-actions\[bot\]", v):
            findings.append(("config", key, "commit name must be Claude (or a GitHub login)", v))
        else:
            for name, hit in line_hits(v):
                findings.append(("config", key, name, hit))
    return findings


def scan_commits(rev_args):
    findings = []
    shas = git("rev-list", *rev_args).split()
    if not shas:
        return findings
    public = known_emails()
    if len(shas) > 200:
        print(f"privacy_check: scanning {len(shas)} commits, this can take a minute or two", file=sys.stderr)
    for sha in shas:
        short = sha[:9]
        meta = git("show", "-s", "--format=%ae%n%ce%n%an%n%cn%n%B", sha)
        ae, ce, an, cn, msg = meta.split("\n", 4)
        for who, nm in (("author", an), ("committer", cn)):
            if nm.lower() in ID_NAMES:
                continue
            for name, hit in line_hits(nm):
                findings.append((short, f"<{who} name>", name, hit))
        for who, email in (("author", ae), ("committer", ce)):
            if email and not OK_EMAIL.search(email) and email.lower() not in public and email.lower() not in ID_EMAILS:
                findings.append((short, f"<{who} email>", f"{who} email", email))
        for name, pat in MESSAGE_PATTERNS:
            for m in pat.finditer(msg):
                findings.append((short, "<commit message>", name, m.group(0)))
        for ln in msg.splitlines():
            for name, hit in line_hits(ln):
                if name == "email address" and hit.lower() in public:
                    continue  # Co-Authored-By of a known contributor
                findings.append((short, "<commit message>", name, hit))
        parents = len(git("rev-list", "--parents", "-n", "1", sha).split()) - 1
        # A merge shows only what its resolution added (--remerge-diff): commits it brings in
        # are scanned one by one above, or are already public.
        if parents > 2:
            findings.append((short, "<octopus merge>", "not checked", "split it into two-parent merges"))
            continue
        diff = git_lines("show", "--format=", "--no-color", "--no-ext-diff", "--text", "--no-textconv", "--no-relative", "-U0",
                         "--irreversible-delete", "--src-prefix=a/", "--dst-prefix=b/",
                         *(["--remerge-diff"] if parents > 1 else []), sha, "--", ":/", *MEDIA_EXCLUDE)
        findings += scan_diff(diff, short)
    return findings


def scan_tree(ref, paths):
    findings = []
    # -I: text files only (the audit view; pushes are checked with binaries as text).
    out = git("grep", "-I", "-n", "-E", "-e", ".", ref, "--", *(paths or ["."]), check=False)
    prefix = f"{ref}:"
    for ln in out.splitlines():
        if ln.startswith(prefix):
            ln = ln[len(prefix):]
        path, _, rest = ln.partition(":")
        lineno, _, text = rest.partition(":")
        if SKIP_FILES.search(path):
            continue
        for name, hit in line_hits(text):
            findings.append((ref, f"{path}:{lineno}", name, hit))
    return findings


def pre_push_revs():
    revs = []
    for ln in sys.stdin.read().splitlines():
        parts = ln.split()
        if len(parts) != 4:
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        if local_sha == ZERO:
            continue  # deleting a remote branch publishes nothing
        if remote_sha != ZERO and git("cat-file", "-t", remote_sha, check=False).strip():
            revs.append([local_sha, f"^{remote_sha}", "--not", "--remotes=origin"])
        else:
            revs.append([local_sha, "--not", "--remotes=origin"])
    return revs


def report(findings, what):
    rules = load_allow()
    findings = [f for f in findings if not allowed(f[1], f[3], rules)]
    if not findings:
        print(f"privacy_check: {what}: clean")
        return 0
    print(f"privacy_check: {what}: {len(findings)} finding(s). Nothing personal or secret may reach the public repo.", file=sys.stderr)
    for where, path, name, hit in findings:
        print(f"  {where}  {path}  {name}: {hit[:120]}", file=sys.stderr)
    print("Fix: use $HOME or relative paths, drop session links/trailers, never commit keys. "
          "Amend or rebase the local commits, then push again. False positive: add it to "
          ".claude/tools/privacy_allow.txt. See docs/agents/privacy.md.", file=sys.stderr)
    return 1


def main(argv):
    if not argv:
        return report(scan_commits(["HEAD", "--not", "--remotes=origin"]), "unpushed commits on HEAD")
    if argv[0] == "--range" and len(argv) == 2:
        return report(scan_commits([argv[1]]), argv[1])
    if argv[0] == "--tree":
        ref = argv[1] if len(argv) > 1 else "HEAD"
        return report(scan_tree(ref, argv[2:]), f"tree {ref}")
    if argv[0] == "--staged":
        return report(scan_staged(), "staged changes")
    if argv[0] == "--identity":
        return report(check_identity(), "commit identity")
    if argv[0] == "--pre-push":
        findings = []
        for revs in pre_push_revs():
            findings += scan_commits(revs)
        return report(findings, "push")
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
