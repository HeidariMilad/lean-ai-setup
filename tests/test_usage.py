import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/lean-budget/scripts"))
from usage import readings


class UsageTest(unittest.TestCase):
    def test_latest_valid_windows(self):
        now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)

        def event(hour, used, scope="codex"):
            return json.dumps({
                "timestamp": now.replace(hour=hour).isoformat(),
                "type": "event_msg",
                "payload": {"type": "token_count", "rate_limits": {
                    "limit_id": scope,
                    "primary": {"window_minutes": 300, "used_percent": used,
                                "resets_at": now.timestamp() + 60},
                    "secondary": {"window_minutes": 10080, "used_percent": 20,
                                  "resets_at": now.timestamp() - 1},
                }},
            })

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(list(readings(root, now)), [])
            path = root / "2026/01/01/example.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text("\n".join([event(11, 70), event(10, 10),
                                       event(12, 90, "other"), "{"]))
            short, weekly = readings(root, now)
            self.assertIn("5h | 30% left", short)
            self.assertIn("Weekly | unknown (expired)", weekly)
