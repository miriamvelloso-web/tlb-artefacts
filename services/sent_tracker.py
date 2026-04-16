"""Track which MD emails have been sent — persists to a local JSON file."""
from __future__ import annotations

import json
import os
from datetime import datetime

TRACKER_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sent_log.json")


def _load() -> dict:
    if os.path.exists(TRACKER_FILE):
        with open(TRACKER_FILE) as f:
            return json.load(f)
    return {}


def _save(data: dict) -> None:
    with open(TRACKER_FILE, "w") as f:
        json.dump(data, f, indent=2)


def make_key(market: str, epic_key: str, period: str) -> str:
    """Create a unique key for a sent email."""
    return f"{market}|{epic_key}|{period}"


def is_sent(market: str, epic_key: str, period: str) -> bool:
    """Check if an email was already sent for this market/epic/period."""
    data = _load()
    return make_key(market, epic_key, period) in data


def mark_sent(market: str, epic_key: str, period: str, recipient: str) -> None:
    """Mark an email as sent."""
    data = _load()
    data[make_key(market, epic_key, period)] = {
        "market": market,
        "epic_key": epic_key,
        "period": period,
        "recipient": recipient,
        "sent_at": datetime.now().isoformat(),
    }
    _save(data)


def get_sent_log() -> list[dict]:
    """Return all sent records sorted by date (newest first)."""
    data = _load()
    records = list(data.values())
    records.sort(key=lambda r: r.get("sent_at", ""), reverse=True)
    return records


def get_market_sent_status(market: str, epic_keys: list[str], period: str) -> dict[str, bool]:
    """For a market + period, return which epics have been sent."""
    return {key: is_sent(market, key, period) for key in epic_keys}
