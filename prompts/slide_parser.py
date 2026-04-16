"""Parse LLM output into slide placeholder fields — replicates N8N 'Parse LLM Output' node."""
from __future__ import annotations

import re

# Max characters per field to fit in slide text boxes
_MAX_CHARS = {
    "title": 80,
    "problem": 250,
    "solution": 300,
    "status": 60,
    "impact": 350,
}


def parse_to_slide_fields(llm_output: str, prd_link: str | None, eppo_link: str | None) -> dict:
    """
    Extract structured fields from the AI-generated feature report.
    Returns a dict matching the Google Slides placeholder keys.
    Text is trimmed to fit slide text boxes.
    """
    title = _extract_title(llm_output)
    what = _extract_section(llm_output, "What")
    why = _extract_section(llm_output, "Why")
    status = _extract_field(llm_output, "Status")
    results = _extract_section(llm_output, "Results")
    impact = results if results else "Impact assessment pending."

    # Clean markdown formatting — slides don't render **bold** or bullet dashes
    impact = _clean_for_slide(impact)
    why = _clean_for_slide(why) if why else None
    what = _clean_for_slide(what) if what else None

    return {
        "title": _trim(title or "Untitled Feature", _MAX_CHARS["title"]),
        "problem": _trim(why or "Problem statement not available.", _MAX_CHARS["problem"]),
        "solution": _trim(what or "Solution description not available.", _MAX_CHARS["solution"]),
        "status": _trim(status or "Status not available.", _MAX_CHARS["status"]),
        "impact": _trim(impact, _MAX_CHARS["impact"]),
        "eppo_link": eppo_link or "No Eppo link available",
        "prd_link": prd_link or "No PRD link available",
    }


def _trim(text: str, max_chars: int) -> str:
    """Trim text to max_chars, cutting at last sentence or word boundary."""
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    # Try to cut at last sentence
    last_period = truncated.rfind(".")
    if last_period > max_chars * 0.5:
        return truncated[:last_period + 1]
    # Cut at last space
    last_space = truncated.rfind(" ")
    if last_space > 0:
        return truncated[:last_space] + "..."
    return truncated + "..."


def _clean_for_slide(text: str) -> str:
    """Remove markdown formatting that doesn't render in Google Slides."""
    # Remove **bold** markers
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    # Remove *italic* markers
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    # Convert "- " bullet lines to clean lines with bullet character
    text = re.sub(r'^- ', '• ', text, flags=re.MULTILINE)
    return text


def _extract_title(text: str) -> str | None:
    """Extract the feature name from ## [Feature Name] header."""
    match = re.search(r"^##\s+(.+)$", text, re.MULTILINE)
    if match:
        return match.group(1).strip().strip("[]")
    return None


def _extract_section(text: str, section_name: str) -> str | None:
    """Extract content under a ### Section header."""
    pattern = rf"###\s+{re.escape(section_name)}\s*\n(.*?)(?=\n###|\n##|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return None


def _extract_field(text: str, field_name: str) -> str | None:
    """Extract a **Field:** value from the text."""
    pattern = rf"\*\*{re.escape(field_name)}:\*\*\s*(.+)"
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
    return None
