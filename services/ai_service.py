"""AI service — Claude API calls for PRD analysis, final merge, email drafting, weekly narratives."""

import re
import os
import anthropic
from config import ANTHROPIC_API_KEY, MODEL_FAST, MODEL_DEFAULT

base_url = os.getenv("ANTHROPIC_BASE_URL")
client = anthropic.Anthropic(
    api_key=ANTHROPIC_API_KEY,
    **({"base_url": base_url} if base_url else {}),
)


def analyze_prd(prd_content: str) -> str:
    """
    Extract and consolidate key info from a PRD document.
    Uses the fast model (Haiku) — replicates N8N 'AI Agent' node.
    """
    from prompts.prd_extraction import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

    response = client.messages.create(
        model=MODEL_FAST,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(prd_content=prd_content[:50000]),
        }],
    )
    return response.content[0].text


def generate_feature_report(
    prd_analysis: str,
    eppo_data: str,
    jira_status: str,
    jira_key: str,
) -> str:
    """
    Merge PRD analysis with Eppo experiment data into a unified report.
    Uses the default model (Sonnet) — replicates N8N 'AI Agent9' node.
    """
    from prompts.final_analysis import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

    response = client.messages.create(
        model=MODEL_DEFAULT,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(
                prd_analysis=prd_analysis,
                eppo_data=eppo_data,
                jira_status=jira_status,
                jira_key=jira_key,
            ),
        }],
    )
    return response.content[0].text


def draft_md_email(feature_reports: str, period: str) -> str:
    """
    Draft the MD experiment update email body using AI.
    Uses the fast model (Haiku) — replicates N8N email drafting.
    """
    from prompts.email_formatter import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

    response = client.messages.create(
        model=MODEL_FAST,
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(
                feature_reports=feature_reports,
                period=period,
            ),
        }],
    )
    return response.content[0].text


# ── Weekly Narrative ──────────────────────────────────────────────────


def _format_activity_for_prompt(epics: list[dict]) -> str:
    """Convert epics list from get_pm_epics() into structured text for the prompt.

    Includes descriptions and recent comments when available in the activity
    cache, giving the AI richer context for narrative generation.
    """
    from services.jira_service import has_weekly_activity

    init_groups: dict[str, list[dict]] = {}
    for epic in epics:
        init_name = epic.get("initiative", epic.get("initiative_key", ""))
        init_groups.setdefault(init_name, []).append(epic)

    sections = []
    for init_name, init_epics in init_groups.items():
        lines = [f"Initiative: {init_name}"]

        all_shipped = []
        all_next = []
        all_blockers = []
        all_context = []
        for epic in init_epics:
            act = epic.get("activity", {})
            for s in act.get("shipped", []):
                all_shipped.append(f"  - {s['summary']} ({s.get('status', 'Done')})")
            for n in act.get("next", []):
                all_next.append(f"  - {n['summary']} ({n.get('status', 'In Progress')})")
            for b in act.get("blockers", []):
                all_blockers.append(f"  - {b['summary']}")

            # Include description if available
            desc = act.get("description", "")
            if desc:
                all_context.append(f"  [{epic.get('summary', epic.get('key', ''))}] Description: {desc[:500]}")

            # Include recent comments if available
            comments = act.get("comments", [])
            for comment in comments[:5]:
                author = comment.get("author", "")
                body = comment.get("body", "")[:300]
                all_context.append(f"  [{epic.get('summary', '')}] Comment by {author}: {body}")

        lines.append(f"  Shipped: {'none' if not all_shipped else ''}")
        lines.extend(all_shipped)
        lines.append(f"  In Progress: {'none' if not all_next else ''}")
        lines.extend(all_next)
        lines.append(f"  Blockers: {'none' if not all_blockers else ''}")
        lines.extend(all_blockers)

        if all_context:
            lines.append("  Context:")
            lines.extend(all_context)

        sections.append("\n".join(lines))

    return "\n\n".join(sections) if sections else "No activity data available."


def _parse_narrative_sections(text: str) -> dict:
    """Parse AI output into shipped/on_the_works/coming_up/support_needed dict."""
    result = {"shipped": "", "on_the_works": "", "coming_up": "", "support_needed": ""}

    # Split on section headers matching the prompt template
    shipped_match = re.search(
        r"\*\*What we shipped\*\*\s*\n(.*?)(?=\*\*On the works\*\*|\Z)",
        text, re.DOTALL,
    )
    works_match = re.search(
        r"\*\*On the works\*\*\s*\n(.*?)(?=\*\*Coming up next\*\*|\Z)",
        text, re.DOTALL,
    )
    coming_match = re.search(
        r"\*\*Coming up next\*\*\s*\n(.*?)(?=\*\*Support needed\*\*|\Z)",
        text, re.DOTALL,
    )
    support_match = re.search(
        r"\*\*Support needed\*\*\s*\n(.*)",
        text, re.DOTALL,
    )

    if shipped_match:
        result["shipped"] = shipped_match.group(1).strip()
    if works_match:
        result["on_the_works"] = works_match.group(1).strip()
    if coming_match:
        result["coming_up"] = coming_match.group(1).strip()
    if support_match:
        result["support_needed"] = support_match.group(1).strip()

    # Fallback: if parsing failed, put full text in shipped
    if not result["shipped"] and not result["on_the_works"]:
        result["shipped"] = text.strip()

    return result


def generate_weekly_narrative(
    pm_name: str,
    period: str,
    epics: list[dict],
) -> dict:
    """
    Transform structured Jira activity into narrative weekly update.

    Returns dict with keys: progress, next_week, blockers.
    Uses MODEL_FAST (Haiku) — fast and cheap for narrative synthesis.
    """
    from prompts.weekly_narrative import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

    structured_activity = _format_activity_for_prompt(epics)

    response = client.messages.create(
        model=MODEL_FAST,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(
                pm_name=pm_name,
                period=period,
                structured_activity=structured_activity,
            ),
        }],
    )

    return _parse_narrative_sections(response.content[0].text)
