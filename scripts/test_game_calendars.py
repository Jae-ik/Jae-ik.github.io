"""Calendar feed regression tests (standard library only)."""
import re
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from build import KST, build_game_calendars


class GameCalendarTests(unittest.TestCase):
    def test_feed_identity_time_escaping_and_filtering(self):
        now = datetime(2026, 12, 9, 22, tzinfo=KST)
        sample = {
            "id": "epic:abc:20261209", "slug": "abc",
            "title": "한글" * 30 + ", 세미; 역슬래시\\\n줄",
            "start_kst": (now - timedelta(days=2)).isoformat(),
            "end_kst": (now + timedelta(days=2)).isoformat(),
            "verified_at": now.isoformat(),
        }
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            result = build_game_calendars(out, "https://example.org", [
                sample, dict(sample, id="short", slug="short", end_kst=(now + timedelta(hours=2)).isoformat()),
                dict(sample, id="expired", slug="expired", end_kst=now.isoformat()),
                dict(sample, id="missing", slug="missing", end_kst=None),
            ], now)
            self.assertEqual(set(result), {sample["id"], "short"})
            feed = (out / "games/deadlines.ics").read_bytes()
            self.assertTrue(feed.endswith(b"END:VCALENDAR\r\n"))
            self.assertTrue(all(len(line) <= 75 for line in feed.split(b"\r\n")))
            for line in feed.split(b"\r\n"):
                line.decode("utf-8")  # Never split a Korean character across folded lines.
            text = feed.decode("utf-8").replace("\r\n ", "")
            self.assertEqual(text.count("BEGIN:VEVENT"), 2)
            self.assertIn("DTSTART:20261211T130000Z", text)
            self.assertIn("TRIGGER:-P1D", text)
            self.assertIn("TRIGGER:-PT1H", text)
            self.assertIn(r"\, 세미\; 역슬래시\\\n줄", text)
            self.assertIn("utm_source=game_calendar", text)
            uid = re.search(b"UID:[^\r]+", feed).group()
            self.assertIn(uid, (out / "games/abc-deadline.ics").read_bytes())
            build_game_calendars(out, "https://example.org", [sample], now + timedelta(hours=1))
            self.assertIn(uid, (out / "games/deadlines.ics").read_bytes())

    def test_empty_feed(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            self.assertEqual(build_game_calendars(out, "https://example.org", [], datetime.now(KST)), {})
            self.assertNotIn(b"BEGIN:VEVENT", (out / "games/deadlines.ics").read_bytes())


if __name__ == "__main__":
    unittest.main()
