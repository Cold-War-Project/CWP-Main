"""Offline tests for discord_post.py: a fake urlopen stands in for Discord; nothing touches the network.

    python3 -m unittest discover -s tools/aar/tests -v
"""
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import discord_post as dp  # noqa: E402

RUN = "20261211-0003-1211000335-1267efe20-ff32"
FAKE_HOOK = "https://discord.com/api/" + "webhooks/123456789012345678/" + "x" * 68


class FakeResp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeDiscord:
    """Records each request; answers from a queue of (status, body) or returns a message object."""

    def __init__(self, answers=None):
        self.calls, self.answers = [], list(answers or [])

    def __call__(self, req, timeout=None):
        self.calls.append(req)
        if self.answers:
            code, body = self.answers.pop(0)
            if code != 200:
                raise urllib.error.HTTPError(req.full_url, code, "err", {"Retry-After": "0"}, io.BytesIO(json.dumps(body).encode()))
            return FakeResp(json.dumps(body).encode())
        payload = self.payload(req)
        cid = "900000000000000001" if "thread_name" in payload else "800000000000000001"
        return FakeResp(json.dumps({"id": "900000000000000001", "channel_id": cid}).encode())

    @staticmethod
    def payload(req):
        body = req.data
        start = body.index(b"\r\n\r\n") + 4
        return json.loads(body[start: body.index(b"\r\n--", start)])


class PostTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.saved = {k: getattr(dp, k) for k in ("AAR_DIR", "ENV_FILE", "CONF_FILE", "CATALOG", "POSTED", "urlopen")}
        self.real_sleep = dp.time.sleep
        dp.AAR_DIR, dp.ENV_FILE, dp.CONF_FILE, dp.CATALOG = t / "aar", t / "secrets/discord.env", t / "discord.conf", t / "catalog.jsonl"
        dp.POSTED = dp.AAR_DIR / "discord-posted.json"
        dp.time.sleep = lambda s: None
        dp.ENV_FILE.parent.mkdir()
        dp.ENV_FILE.write_text(f"DISCORD_WEBHOOK_URL={FAKE_HOOK}\n")
        os.chmod(dp.ENV_FILE, 0o600)
        dp.CATALOG.write_text(json.dumps({"run": RUN, "sha": "1267efe20abc", "years_reached": 1991,
                                          "members": [{"branch": "econ/a"}, {"branch": "feat/b"}]}) + "\n")
        self.html = t / "page.html"
        self.html.write_text("<html><head><title>The World in 1991 &amp; After</title></head><body>x</body></html>")
        self.summary = t / "summary.md"
        self.summary.write_text("# The World in 1991 & After\n\nThe USSR survived. " + "word " * 1200)
        self.fake = FakeDiscord()
        dp.urlopen = self.fake

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(dp, k, v)
        dp.time.sleep = self.real_sleep
        self.tmp.cleanup()

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = dp.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def post(self, *extra):
        return self.run_main("post", RUN, "--html", str(self.html), "--summary", str(self.summary), *extra)

    def test_forum_post_builds_embed_attachment_and_ledger(self):
        rc, out, err = self.post("--link", "https://example.org/aar")
        self.assertEqual(rc, 0, err)
        req = self.fake.calls[0]
        self.assertTrue(req.full_url.endswith("?wait=true"))
        self.assertEqual(req.get_method(), "POST")
        p = FakeDiscord.payload(req)
        e = p["embeds"][0]
        self.assertEqual(e["title"], "The World in 1991 & After")
        self.assertEqual(p["thread_name"], "The World in 1991 & After")
        self.assertLessEqual(len(e["description"]), dp.SUMMARY_MAX)
        self.assertTrue(e["description"].startswith("The USSR survived."))  # heading not repeated
        self.assertEqual(e["url"], "https://example.org/aar")
        self.assertIn("`1267efe20`", json.dumps(e["fields"]))
        self.assertIn("econ/a, feat/b", json.dumps(e["fields"]))
        self.assertEqual(p["allowed_mentions"], {"parse": []})
        self.assertIn(b'name="files[0]"; filename="AAR-' + RUN.encode() + b'.html"', req.data)
        self.assertIn(b"<title>The World in 1991", req.data)
        self.assertIn(b"Content-Type: text/html", req.data)
        rec = json.loads(dp.POSTED.read_text())[RUN]
        self.assertEqual(rec["thread_id"], "900000000000000001")
        self.assertTrue(rec["forum"])
        self.assertTrue((dp.AAR_DIR / RUN / "aar.html").exists() and (dp.AAR_DIR / RUN / "summary.md").exists())

    def test_refuses_double_post(self):
        self.assertEqual(self.post()[0], 0)
        rc, out, err = self.run_main("post", RUN)  # staged files are reused
        self.assertEqual(rc, 3)
        self.assertIn("already posted", err)
        self.assertEqual(len(self.fake.calls), 1)

    def test_text_channel_mode(self):
        dp.CONF_FILE.write_text("DISCORD_FORUM=0\n")
        rc, out, err = self.post()
        self.assertEqual(rc, 0, err)
        self.assertNotIn("thread_name", FakeDiscord.payload(self.fake.calls[0]))
        self.assertIsNone(json.loads(dp.POSTED.read_text())[RUN]["thread_id"])

    def test_forum_setting_wrong_retries_once_other_way(self):
        dp.CONF_FILE.write_text("DISCORD_FORUM=0\n")
        self.fake.answers = [(400, {"code": 220001, "message": "Webhooks posted to forum channels must have a thread_name or thread_id"})]
        rc, out, err = self.post()
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(self.fake.calls), 2)
        self.assertIn("thread_name", FakeDiscord.payload(self.fake.calls[1]))
        self.assertTrue(json.loads(dp.POSTED.read_text())[RUN]["forum"])

    def test_rate_limit_retry(self):
        self.fake.answers = [(429, {"retry_after": 0.01, "message": "rate limited"})]
        rc, out, err = self.post()
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(self.fake.calls), 2)

    def test_error_never_leaks_webhook(self):
        self.fake.answers = [(401, {"code": 50027, "message": "Invalid Webhook Token"})]
        rc, out, err = self.post()
        self.assertEqual(rc, 2)
        self.assertNotIn("x" * 20, out + err)
        self.assertNotIn("123456789012345678", out + err)
        self.assertNotIn(RUN, json.loads(dp.POSTED.read_text()))  # refused: no marker left behind

    def test_dry_run_needs_no_secret_and_sends_nothing(self):
        dp.ENV_FILE.unlink()
        rc, out, err = self.post("--dry-run")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.fake.calls, [])
        d = json.loads(out)
        self.assertTrue(d["dry_run"])
        self.assertEqual(d["payload_json"]["thread_name"], "The World in 1991 & After")
        self.assertFalse(dp.POSTED.exists())

    def test_missing_or_open_secret(self):
        os.chmod(dp.ENV_FILE, 0o644)
        rc, out, err = self.post()
        self.assertEqual(rc, 2)
        self.assertIn("chmod 600", err)
        dp.ENV_FILE.unlink()
        rc, out, err = self.post()
        self.assertIn("discord-secrets.sh", err)
        self.assertEqual(self.fake.calls, [])

    def test_missing_html(self):
        rc, out, err = self.run_main("post", RUN, "--summary", str(self.summary), "--dry-run")
        self.assertEqual(rc, 2)
        self.assertIn("--md", err)

    def test_oversize_attachment(self):
        self.html.write_bytes(b"<title>t</title>" + b"x" * (dp.FILE_MAX + 1))
        rc, out, err = self.post("--dry-run")
        self.assertEqual(rc, 2)
        self.assertIn("attachment limit", err)

    def test_5xx_after_send_is_unknown_not_retried(self):
        self.fake.answers = [(502, {"message": "Bad Gateway"})]
        rc, out, err = self.post()
        self.assertEqual(rc, 4)
        self.assertEqual(len(self.fake.calls), 1)
        self.assertEqual(json.loads(dp.POSTED.read_text())[RUN]["state"], "sending")
        rc, out, err = self.run_main("post", RUN)
        self.assertEqual(rc, 3)
        self.assertIn("--force", err)
        self.assertIn("UNKNOWN", self.run_main("status", RUN)[1])
        rc, out, err = self.run_main("post", RUN, "--force")
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(dp.POSTED.read_text())[RUN]["state"], "posted")

    def test_503_is_retried(self):
        self.fake.answers = [(503, {"message": "unavailable"})]
        self.assertEqual(self.post()[0], 0)
        self.assertEqual(len(self.fake.calls), 2)

    def test_timeout_waiting_for_answer_is_unknown(self):
        def boom(req, timeout=None):
            self.fake.calls.append(req)
            raise TimeoutError("timed out")
        dp.urlopen = boom
        rc, out, err = self.post()
        self.assertEqual(rc, 4)
        self.assertEqual(len(self.fake.calls), 1)
        self.assertNotIn("x" * 20, out + err)

    def test_send_failure_is_retried(self):
        n = []
        def flaky(req, timeout=None):
            n.append(1)
            if len(n) == 1:
                raise urllib.error.URLError(ConnectionRefusedError())
            return self.fake(req)
        dp.urlopen = flaky
        self.assertEqual(self.post()[0], 0)
        self.assertEqual(len(n), 2)

    def test_non_json_200_is_unknown(self):
        dp.urlopen = lambda req, timeout=None: FakeResp(b"<html>cloudflare</html>")
        self.assertEqual(self.post()[0], 4)

    def test_required_tag_error_is_not_a_forum_mismatch(self):
        self.fake.answers = [(400, {"code": 40067, "message": "A tag is required to create a forum post in this channel"})]
        rc, out, err = self.post()
        self.assertEqual(rc, 2)
        self.assertEqual(len(self.fake.calls), 1)
        self.assertIn("40067", err)

    def test_forum_tags_from_conf(self):
        dp.CONF_FILE.write_text("DISCORD_FORUM=1\nDISCORD_FORUM_TAGS=111, 222\n")
        self.assertEqual(self.post()[0], 0)
        self.assertEqual(FakeDiscord.payload(self.fake.calls[0])["applied_tags"], ["111", "222"])

    def test_long_rate_limit_fails_fast(self):
        self.fake.answers = [(429, {"retry_after": 3600, "message": "banned"})]
        rc, out, err = self.post()
        self.assertEqual(rc, 2)
        self.assertEqual(len(self.fake.calls), 1)
        self.assertIn("3600", err)

    def test_dry_run_and_refusal_write_nothing(self):
        self.post("--dry-run")
        self.assertFalse(dp.AAR_DIR.exists())
        self.assertEqual(self.post()[0], 0)
        staged = (dp.AAR_DIR / RUN / "aar.html").read_text()
        other = Path(self.tmp.name) / "other.html"
        other.write_text("<title>changed</title>")
        rc, out, err = self.run_main("post", RUN, "--html", str(other))
        self.assertEqual(rc, 3)
        self.assertEqual((dp.AAR_DIR / RUN / "aar.html").read_text(), staged)

    def test_heading_only_summary_and_bad_link(self):
        self.summary.write_text("# Only a heading\n")
        self.assertIn("no text", self.post("--dry-run")[2])
        self.summary.write_text("body")
        self.assertIn("http(s)", self.post("--dry-run", "--link", "javascript:x")[2])

    def test_corrupt_ledger(self):
        dp.AAR_DIR.mkdir(parents=True)
        dp.POSTED.write_text("{not json")
        rc, out, err = self.post()
        self.assertEqual(rc, 2)
        self.assertIn("not valid JSON", err)
        self.assertEqual(self.fake.calls, [])

    def test_webhook_regex_rejects_trailing_newline_and_unicode(self):
        self.assertIsNone(dp.WEBHOOK_RX.match(FAKE_HOOK + "\n"))
        self.assertIsNone(dp.WEBHOOK_RX.match(FAKE_HOOK[:-1] + "é"))
        self.assertIsNotNone(dp.WEBHOOK_RX.match(FAKE_HOOK))

    def md_report(self):
        md = Path(self.tmp.name) / "report.md"
        md.write_text("# Stack 2 to 1991\n\n## Population\n\n| Tag | 1946 | 1991 |\n|---|---|---|\n| USA | 142 | 97 |\n")
        return md

    def test_markdown_report_is_the_attachment(self):
        md = self.md_report()
        rc, out, err = self.run_main("post", RUN, "--md", str(md), "--html", str(self.html), "--summary", str(self.summary))
        self.assertEqual(rc, 0, err)
        req = self.fake.calls[0]
        p = FakeDiscord.payload(req)
        self.assertIn(b'filename="AAR-' + RUN.encode() + b'.md"\r\nContent-Type: text/markdown; charset=utf-8', req.data)
        self.assertIn(b"| USA | 142 | 97 |", req.data)
        self.assertNotIn(b"<title>", req.data)  # the page is saved, not sent
        self.assertEqual(p["attachments"][0]["filename"], f"AAR-{RUN}.md")
        self.assertEqual(p["embeds"][0]["title"], "Stack 2 to 1991")
        self.assertIn("markdown", p["embeds"][0]["footer"]["text"])
        d = dp.AAR_DIR / RUN
        self.assertEqual((d / "aar.md").read_text(), md.read_text())
        self.assertTrue((d / "aar.html").exists() and (d / "summary.md").exists())
        import hashlib
        rec = json.loads(dp.POSTED.read_text())[RUN]
        self.assertEqual(rec["attachment"], f"AAR-{RUN}.md")
        self.assertEqual(rec["attachment_sha256"], hashlib.sha256(md.read_bytes()).hexdigest())

    def test_staged_markdown_is_preferred_without_flags(self):
        d = dp.AAR_DIR / RUN
        d.mkdir(parents=True)
        (d / "aar.md").write_text(self.md_report().read_text())
        (d / "aar.html").write_text(self.html.read_text())
        (d / "summary.md").write_text("body")
        rc, out, err = self.run_main("post", RUN, "--dry-run")
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["attachment"]["filename"], f"AAR-{RUN}.md")

    def test_flag_extensions_are_checked(self):
        rc, out, err = self.run_main("post", RUN, "--md", str(self.html), "--summary", str(self.summary), "--dry-run")
        self.assertEqual(rc, 2)
        self.assertIn("--md must be a .md file", err)

    def test_md_over_limit(self):
        md = self.md_report()
        md.write_bytes(b"# t\n" + b"x" * (dp.FILE_MAX + 1))
        rc, out, err = self.run_main("post", RUN, "--md", str(md), "--summary", str(self.summary), "--dry-run")
        self.assertEqual(rc, 2)
        self.assertIn("attachment limit", err)

    def test_new_html_beats_old_staged_markdown(self):
        d = dp.AAR_DIR / RUN
        d.mkdir(parents=True)
        (d / "aar.md").write_text("# old\n")
        rc, out, err = self.post("--dry-run")
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["attachment"]["filename"], f"AAR-{RUN}.html")

    def test_md_title_ignores_bom_and_hashtags(self):
        self.assertEqual(dp.summary_title("\ufeff#tag line\n## Real title\n"), "Real title")

    def test_empty_md_refused(self):
        md = Path(self.tmp.name) / "empty.md"
        md.write_text("")
        rc, out, err = self.run_main("post", RUN, "--md", str(md), "--summary", str(self.summary), "--dry-run")
        self.assertEqual(rc, 2)
        self.assertIn("is empty", err)


if __name__ == "__main__":
    unittest.main()
