"""Format MD experiment update emails — clean HTML, no AI needed."""

EMAIL_SUBJECT_TEMPLATE = "Experiment Update — {period}"

SYSTEM_PROMPT = """You are writing a concise experiment status update email for senior leadership (MD level).
The email should be professional, scannable, and data-driven.

Format:
- Start with a one-line executive summary
- For each experiment: Name, Status, Key Metric Impact (if available), Next Steps
- End with a brief outlook paragraph

Keep it under 500 words. Use bullet points. No fluff."""

USER_PROMPT_TEMPLATE = """Write an MD experiment status update email based on these feature reports:

{feature_reports}

Period: {period}
"""


def format_email_html(features: list[dict], period: str = "") -> str:
    """Build a simple HTML email from parsed features (fallback if AI not used)."""
    rows = ""
    for f in features:
        rows += f"""
        <tr>
            <td style="padding:8px;border-bottom:1px solid #eee"><strong>{f.get('title','')}</strong></td>
            <td style="padding:8px;border-bottom:1px solid #eee">{f.get('status','')}</td>
            <td style="padding:8px;border-bottom:1px solid #eee">{f.get('impact','Pending')}</td>
        </tr>"""

    return f"""
    <html><body style="font-family:Arial,sans-serif;color:#333">
    <h2>Experiment Update — {period}</h2>
    <table style="width:100%;border-collapse:collapse">
        <tr style="background:#f5f5f5">
            <th style="padding:8px;text-align:left">Feature</th>
            <th style="padding:8px;text-align:left">Status</th>
            <th style="padding:8px;text-align:left">Impact</th>
        </tr>
        {rows}
    </table>
    </body></html>"""


def _first_sentences(text: str, n: int = 2) -> str:
    """Return the first n sentences of text."""
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return " ".join(sentences[:n]).strip() or text[:200]


def _format_metric_value(key: str, value) -> str:
    """Format a metric value with directional arrow."""
    val = str(value).strip().lower()
    if any(w in val for w in ("up", "increase", "positive", "+")):
        arrow = "&#9650;"  # ▲
        color = "#2E7D32"
    elif any(w in val for w in ("down", "decrease", "negative", "-")):
        arrow = "&#9660;"  # ▼
        color = "#C62828"
    else:
        arrow = ""
        color = "#333"
    return (
        f'<span style="color:{color};font-weight:600">{arrow}</span> '
        f'<strong>{key}:</strong> {value}'
    )


def format_experiment_email_html(experiments: list[dict], market: str, period: str) -> str:
    """Build a clean HTML email for MD experiment updates — no AI needed."""
    cards = ""
    for exp in experiments:
        name = exp.get("summary", "Unnamed Experiment")
        key = exp.get("key", "")
        url = exp.get("url", "")
        status = exp.get("experiment_status", "Live")
        start = exp.get("start_date", "—")
        end = exp.get("end_date", "Ongoing")
        brief = exp.get("brief", "")
        metrics = exp.get("metrics")

        # Status badge
        if status.lower() in ("live", "running"):
            badge_color = "#E65100"
            badge_bg = "#FFF3E0"
            status_label = "Live"
        elif status.lower() in ("ended", "completed", "done"):
            badge_color = "#2E7D32"
            badge_bg = "#E8F5E9"
            status_label = "Ended"
        else:
            badge_color = "#555"
            badge_bg = "#f5f5f5"
            status_label = status

        link = f'<a href="{url}" style="color:#FF5A00;text-decoration:none">{key}</a>' if url else key

        # Metrics table rows (max 6 most important)
        metrics_html = ""
        if metrics:
            items = list(metrics.items())[:6]
            metric_rows = ""
            for i in range(0, len(items), 2):
                cells = ""
                for j in range(2):
                    if i + j < len(items):
                        k, v = items[i + j]
                        cells += (
                            f'<td style="padding:4px 12px;color:#666;font-size:12px;width:100px">{k}</td>'
                            f'<td style="padding:4px 12px;font-size:13px;font-weight:600">{v}</td>'
                        )
                    else:
                        cells += '<td></td><td></td>'
                metric_rows += f"<tr>{cells}</tr>"

            metrics_html = f"""
            <tr>
                <td colspan="4" style="padding:8px 12px 4px;color:#666;font-size:12px;
                    font-weight:600;text-transform:uppercase;letter-spacing:0.5px;
                    border-top:1px solid #f0f0f0">Key Metrics</td>
            </tr>
            <tr>
                <td colspan="4" style="padding:0 8px 8px">
                    <table style="width:100%;border-collapse:collapse">{metric_rows}</table>
                </td>
            </tr>"""

        cards += f"""
        <table style="width:100%;border-collapse:collapse;margin-bottom:20px;
            border:1px solid #e0e0e0;border-radius:8px;overflow:hidden">
            <tr style="background:#fafafa;border-bottom:1px solid #e0e0e0">
                <td style="padding:12px 16px;font-size:15px" colspan="4">
                    <strong>{link} — {name}</strong>
                    <span style="display:inline-block;margin-left:10px;padding:3px 12px;
                        background:{badge_bg};color:{badge_color};border-radius:12px;
                        font-size:11px;font-weight:700;letter-spacing:0.3px">{status_label}</span>
                </td>
            </tr>
            <tr>
                <td style="padding:8px 16px;color:#888;font-size:12px;width:70px">Started</td>
                <td style="padding:8px 4px;font-size:13px">{start}</td>
                <td style="padding:8px 16px;color:#888;font-size:12px;width:70px">Ended</td>
                <td style="padding:8px 4px;font-size:13px">{end}</td>
            </tr>
            <tr>
                <td style="padding:8px 16px;color:#888;font-size:12px;vertical-align:top">Summary</td>
                <td style="padding:8px 4px;font-size:13px;line-height:1.5" colspan="3">{brief}</td>
            </tr>
            {metrics_html}
        </table>"""

    count = len(experiments)
    exp_word = "experiment" if count == 1 else "experiments"

    return f"""<html>
<head><meta charset="utf-8"></head>
<body style="font-family:'Segoe UI',Arial,sans-serif;color:#333;max-width:640px;margin:0 auto;padding:0">
    <table style="width:100%;background:#FF5A00;border-radius:8px 8px 0 0;border-collapse:collapse">
        <tr>
            <td style="padding:20px 24px">
                <h2 style="color:white;margin:0;font-size:20px;font-weight:700">
                    Experiment Update: {market}
                </h2>
                <p style="color:#FFE0CC;margin:6px 0 0;font-size:13px">{period} &middot; {count} {exp_word}</p>
            </td>
        </tr>
    </table>
    <div style="padding:20px 0">
        {cards}
    </div>
    <p style="font-size:11px;color:#aaa;border-top:1px solid #eee;padding-top:12px;margin-top:8px">
        Sent via TLB Artefacts &middot; Product &amp; Technology
    </p>
</body>
</html>"""
