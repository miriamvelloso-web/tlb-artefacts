"""Slack service — post Block Kit messages."""
from __future__ import annotations

import json
import requests
from config import SLACK_WEBHOOK_URL, SLACK_BOT_TOKEN, SLACK_CHANNEL


def post_webhook(payload: dict) -> bool:
    """Post a Block Kit message via Slack webhook. Returns True on success."""
    if not SLACK_WEBHOOK_URL:
        raise ValueError("SLACK_WEBHOOK_URL not configured in .env")

    resp = requests.post(
        SLACK_WEBHOOK_URL,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=15,
    )
    return resp.status_code == 200


def post_bot_message(blocks: list[dict], text: str = "TLB Artefacts Update") -> dict:
    """Post a Block Kit message via Slack Bot token. Returns API response."""
    if not SLACK_BOT_TOKEN or not SLACK_CHANNEL:
        raise ValueError("SLACK_BOT_TOKEN and SLACK_CHANNEL must be configured in .env")

    resp = requests.post(
        "https://slack.com/api/chat.postMessage",
        json={
            "channel": SLACK_CHANNEL,
            "text": text,
            "blocks": blocks,
        },
        headers={
            "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
            "Content-Type": "application/json",
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def preview_blocks_json(payload: dict) -> str:
    """Return pretty-printed JSON for preview in the UI."""
    return json.dumps(payload, indent=2)
