import unittest
from unittest import mock

import generate
import sync


def row(id, provider="gpt", status="confirmed", revision="OLD"):
    return {"provider": provider, "id": id, "status": status, "type": "regular",
            "time": "2026-01-01T00:00:00Z", "source": "https://example.com/a", "revision": revision}


def fresh(*args, **kwargs):
    return {k: v for k, v in row(*args, **kwargs).items() if k != "revision"}


class CalendarTest(unittest.TestCase):
    def test_merge_keeps_revisions_and_other_providers(self):
        old = [row("1"), row("2", status="scheduled"), row("9", provider="claude")]
        result = {r["id"]: r for r in sync.merge(old, {"gpt": [fresh("1"), fresh("2")]}, "NEW")}
        self.assertEqual({k: r["revision"] for k, r in result.items()}, {"1": "OLD", "2": "NEW", "9": "OLD"})

    def test_merge_refuses_mass_removal(self):
        for rows in ([], [fresh("0")]):
            with self.assertRaises(SystemExit):
                sync.merge([row(str(i)) for i in range(9)], {"gpt": rows}, "NEW")

    def test_scheduled_reset_needs_exact_time(self):
        item = {"id": "5", "reset_type": "regular", "source": {"type": "observed"}}
        page = {"data": [{**item, "id": "1", "announced_at": "2026-01-01T00:00:00.000Z"}],
                "pagination": {"has_more": False, "next_cursor": None}}
        for time, expected in ((None, 1), ("2026-01-02T00:00:00.000Z", 2)):
            status = {"data": {"scheduled_reset": {**item, "scheduled_for": time}}}
            with mock.patch.object(sync, "get", lambda path, **_: page if path == "resets" else status):
                self.assertEqual(len(sync.fetch_gpt()), expected)

    def test_render(self):
        for lang in generate.TEXT:
            data = generate.render([row("1"), row("2", status="scheduled")], lang)
            self.assertTrue(all(len(line) <= 75 for line in data.split(b"\r\n")))
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""))
            self.assertIn(b"STATUS:TENTATIVE", data)


if __name__ == "__main__":
    unittest.main()
