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
        self.assertFalse(dp.POSTED.exists())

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
        self.assertIn("--html", err)

    def test_oversize_attachment(self):
        self.html.write_bytes(b"<title>t</title>" + b"x" * (dp.FILE_MAX + 1))
        rc, out, err = self.post("--dry-run")
        self.assertEqual(rc, 2)
        self.assertIn("attachment limit", err)


if __name__ == "__main__":
    unittest.main()
