"""Summarize recent local Codex readings without printing transcript content."""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path


def readings(root, now):
    latest = {}
    for days in range(7):
        folder = root / (now.date() - timedelta(days=days)).strftime("%Y/%m/%d")
        for path in folder.glob("*.jsonl"):
            try:
                with path.open("rb") as stream:
                    for line in stream:
                        if b'"token_count"' not in line or b'"rate_limits"' not in line:
                            continue
                        try:
                            event = json.loads(line)
                            data = event["payload"]
                            limits = data.get("rate_limits") or {}
                            if event["type"] != "event_msg" or data["type"] != "token_count" or limits.get("limit_id") != "codex":
                                continue
                            stamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
                            if stamp.tzinfo is None or stamp > now:
                                continue
                            for key in ("primary", "secondary"):
                                window = limits.get(key)
                                if not isinstance(window, dict):
                                    continue
                                try:
                                    minutes = int(window["window_minutes"])
                                    reset = datetime.fromtimestamp(window["resets_at"], timezone.utc)
                                    left = 100 - float(window["used_percent"])
                                except (ValueError, KeyError, TypeError, OverflowError, OSError):
                                    continue
                                if minutes <= 0 or not 0 <= left <= 100:
                                    continue
                                if minutes not in latest or stamp > latest[minutes][0]:
                                    latest[minutes] = stamp, reset, left
                        except (ValueError, KeyError, TypeError, AttributeError, OverflowError, OSError):
                            continue
            except OSError:
                continue
    for minutes, (stamp, reset, left) in sorted(latest.items()):
        status = f"{left:g}% left" if reset > now else "unknown (expired)"
        label = "Weekly" if minutes == 10080 else f"{minutes/60:g}h"
        yield f"{label} | {status} | observed {stamp.astimezone():%F %T %Z} | reset {reset.astimezone():%F %T %Z}"


if __name__ == "__main__":
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    print("\n".join(readings(home / "sessions", datetime.now(timezone.utc))) or "No recent local Codex readings.")
