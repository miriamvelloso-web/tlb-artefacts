"""Eppo service — fetch experiment results from Eppo API."""
from __future__ import annotations

import requests
from config import EPPO_API_KEY, EPPO_BASE_URL


def get_experiment_results(eppo_url: str) -> str:
    """
    Fetch experiment results from Eppo.
    Returns a formatted string for the AI merge step.
    If API key is not configured or request fails, returns a 'no data' message.
    """
    if not EPPO_API_KEY:
        return "No Eppo API key configured. Experiment data not available."

    try:
        # Extract experiment ID from the URL
        exp_id = _extract_experiment_id(eppo_url)
        if not exp_id:
            return f"Could not extract experiment ID from URL: {eppo_url}"

        headers = {"Authorization": f"Bearer {EPPO_API_KEY}"}
        resp = requests.get(
            f"{EPPO_BASE_URL}/experiments/{exp_id}",
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return _format_experiment_data(data)

    except requests.RequestException as e:
        return f"Failed to fetch Eppo data: {e}. Using PRD data only."


def _extract_experiment_id(url: str) -> str | None:
    """Extract experiment ID from an Eppo URL."""
    import re
    # Common patterns: /experiments/123, /experiment/abc-def
    match = re.search(r"/experiments?/([a-zA-Z0-9_-]+)", url)
    return match.group(1) if match else None


def _format_experiment_data(data: dict) -> str:
    """Format raw Eppo API response into a readable summary."""
    name = data.get("name", "Unknown Experiment")
    status = data.get("status", "Unknown")
    metrics = data.get("metrics", [])

    lines = [
        f"Experiment: {name}",
        f"Status: {status}",
        "",
        "Metrics:",
    ]

    for m in metrics:
        metric_name = m.get("name", "Unknown")
        lift = m.get("lift", "N/A")
        ci = m.get("confidence_interval", "N/A")
        sig = m.get("is_significant", "N/A")
        lines.append(f"  - {metric_name}: lift={lift}, CI={ci}, significant={sig}")

    if not metrics:
        lines.append("  No metric results available yet.")

    return "\n".join(lines)


def mock_experiment_data(feature_name: str) -> str:
    """Return placeholder text when no Eppo link is available."""
    return (
        f"Experiment: {feature_name}\n"
        f"Status: No Eppo dashboard configured\n"
        f"Metrics:\n"
        f"  No experiment data available. Using PRD analysis only."
    )
