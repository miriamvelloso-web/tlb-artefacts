"""Format weekly epic activity as Slack Block Kit message — for Toon Update."""


def format_weekly_slack_blocks(
    epics_with_activity: list[dict],
    period: str = "",
    pm_name: str = "",
) -> dict:
    """
    Build a Slack Block Kit message for the weekly Toon Update.

    Args:
        epics_with_activity: list of dicts with keys:
            epic (epic summary dict), activity (shipped/next/blockers)
        period: e.g. "Week of Apr 7, 2026"
        pm_name: PM name to include in header (optional)
    """
    if pm_name:
        header = f"{pm_name}'s Weekly Update — {period}".strip()
    else:
        header = f"Growth Weekly Update — {period}".strip()

    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": header,
            },
        },
        {"type": "divider"},
    ]

    for item in epics_with_activity:
        epic = item["epic"]
        activity = item["activity"]

        # Epic header
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*<{epic['url']}|{epic['key']}> — {epic['summary']}*\nStatus: `{epic['status']}`",
            },
        })

        # Shipped this week
        shipped_text = _bullet_list(activity["shipped"], "Shipped this week")

        # What's next
        next_text = _bullet_list(activity["next"], "What's next")

        # Blockers
        blocker_text = _bullet_list(activity["blockers"], "Blockers")

        body = "\n".join(filter(None, [shipped_text, next_text, blocker_text]))
        if body:
            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": body},
            })

        blocks.append({"type": "divider"})

    return {"blocks": blocks}


def _bullet_list(items: list[dict], header: str) -> str:
    """Format a list of child issues as a markdown bullet list."""
    if not items:
        return ""
    lines = [f"*{header}:*"]
    for item in items:
        lines.append(f"  • <{item['url']}|{item['key']}> {item['summary']}")
    return "\n".join(lines)


def format_narrative_slack_blocks(
    pm_name: str,
    period: str,
    shipped: str = "",
    on_the_works: str = "",
    coming_up: str = "",
    support_needed: str = "",
) -> dict:
    """
    Build a Slack Block Kit message in narrative style.

    Args:
        pm_name: PM's display name
        period: e.g. "Week of Apr 7, 2026"
        shipped: narrative text for "What we shipped"
        on_the_works: narrative text for "On the works"
        coming_up: narrative text for "Coming up next"
        support_needed: narrative text for "Support needed"
    """
    header = f"{pm_name}'s Weekly Update — {period}".strip()

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": header},
        },
        {"type": "divider"},
    ]

    # What we shipped
    if shipped.strip():
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*What we shipped*\n{_to_slack_mrkdwn(shipped)}",
            },
        })
        blocks.append({"type": "divider"})

    # On the works
    if on_the_works.strip():
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*On the works*\n{_to_slack_mrkdwn(on_the_works)}",
            },
        })
        blocks.append({"type": "divider"})

    # Coming up next
    if coming_up.strip():
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Coming up next*\n{_to_slack_mrkdwn(coming_up)}",
            },
        })
        blocks.append({"type": "divider"})

    # Support needed
    if support_needed.strip():
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Support needed*\n{_to_slack_mrkdwn(support_needed)}",
            },
        })

    return {"blocks": blocks}


def _to_slack_mrkdwn(text: str) -> str:
    """Convert markdown-style text to Slack mrkdwn format."""
    lines = []
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("- "):
            lines.append(f"  • {stripped[2:]}")
        else:
            lines.append(stripped)
    return "\n".join(lines)


def format_slack_blocks(features: list[dict], period: str = "") -> dict:
    """
    Legacy format: Build a Slack Block Kit message from parsed feature reports.
    Used by the slide-generator-style flow.
    """
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"Talabat Growth — Bet Review Update {period}".strip(),
            },
        },
        {"type": "divider"},
    ]

    for feat in features:
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    f"*{feat.get('title', 'Untitled')}*\n"
                    f"Status: `{feat.get('status', 'N/A')}`\n\n"
                    f"*What:* {feat.get('solution', 'N/A')}\n"
                    f"*Why:* {feat.get('problem', 'N/A')}\n"
                    f"*Impact:* {feat.get('impact', 'Pending')}"
                ),
            },
            "accessory": {
                "type": "button",
                "text": {"type": "plain_text", "text": "View in Jira"},
                "url": feat.get("jira_url", "#"),
            },
        })
        blocks.append({"type": "divider"})

    return {"blocks": blocks}
