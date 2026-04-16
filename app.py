"""TLB Artefacts — Streamlit web app with 3 artifact generators."""
from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="TLB Artefacts",
    page_icon="https://www.talabat.com/favicon.ico",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS — Talabat brand ────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* ── Global ─────────────────────────────── */
    .block-container { padding-top: 2rem; }
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Sidebar brand strip */
    [data-testid="stSidebar"] {
        border-right: 3px solid #FF5A00;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdown"] h3 {
        color: #FF5A00;
        font-weight: 700;
        letter-spacing: -0.01em;
    }

    /* Primary buttons → Talabat orange */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background-color: #FF5A00 !important;
        border-color: #FF5A00 !important;
        color: white !important;
        border-radius: 8px;
        font-weight: 600;
        letter-spacing: 0.01em;
        text-transform: uppercase;
        font-size: 0.8rem;
        padding: 8px 24px;
        transition: background 0.15s;
    }
    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button:hover {
        background-color: #E04F00 !important;
        border-color: #E04F00 !important;
    }

    /* Secondary buttons */
    .stButton > button:not([kind="primary"]) {
        border-radius: 8px;
        font-weight: 500;
        border-color: #E0E0E0;
    }
    .stButton > button:not([kind="primary"]):hover {
        border-color: #FF5A00;
        color: #FF5A00;
    }

    /* Radio (sidebar nav) */
    [data-testid="stSidebar"] .stRadio label {
        font-weight: 500;
        font-size: 0.9rem;
    }
    [data-testid="stSidebar"] .stRadio [data-checked="true"] {
        color: #FF5A00 !important;
    }

    /* Selectbox & text inputs */
    .stSelectbox [data-baseweb="select"] > div,
    .stTextInput input {
        border-radius: 8px;
        font-size: 0.9rem;
    }
    .stSelectbox [data-baseweb="select"] > div:focus-within,
    .stTextInput input:focus {
        border-color: #FF5A00 !important;
        box-shadow: 0 0 0 1px #FF5A00 !important;
    }

    /* ── Status badges ──────────────────────── */
    .status-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        text-transform: uppercase;
    }
    .badge-experiment { background: #FFF3E0; color: #E65100; }
    .badge-done { background: #E8F5E9; color: #2E7D32; }
    .badge-inprogress { background: #E3F2FD; color: #1565C0; }
    .badge-discovery { background: #F3E5F5; color: #7B1FA2; }
    .badge-todo { background: #F5F5F5; color: #616161; }
    .badge-backlog { background: #F5F5F5; color: #9E9E9E; }

    /* ── Initiative card ────────────────────── */
    .init-card {
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 8px;
        transition: border-color 0.15s, box-shadow 0.15s;
    }
    .init-card:hover {
        border-color: #FF5A00;
        box-shadow: 0 1px 4px rgba(255, 90, 0, 0.08);
    }
    .init-card-selected {
        border-color: #FF5A00;
        background: #FFF8F4;
        border-left: 3px solid #FF5A00;
    }

    /* ── Data pills ─────────────────────────── */
    .data-pill {
        display: inline-block;
        padding: 1px 8px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 500;
        margin-right: 4px;
    }
    .pill-available { background: #E8F5E9; color: #2E7D32; }
    .pill-missing { background: #FAFAFA; color: #BDBDBD; }

    /* ── KR header ──────────────────────────── */
    .kr-header {
        font-size: 0.8rem;
        font-weight: 600;
        color: #616161;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin: 24px 0 8px 0;
        padding-bottom: 4px;
        border-bottom: 2px solid #FF5A00;
    }

    /* ── Objective banner ──────────────────── */
    .obj-banner {
        background: linear-gradient(135deg, #FFF8F4 0%, #FFFFFF 100%);
        border: 1px solid #FFE0CC;
        border-radius: 10px;
        padding: 14px 20px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .obj-banner-key {
        background: #FF5A00;
        color: white;
        font-size: 0.7rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 4px;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }
    .obj-banner-title {
        font-size: 0.95rem;
        font-weight: 600;
        color: #333;
        flex: 1;
    }
    .obj-banner-meta {
        font-size: 0.7rem;
        color: #9E9E9E;
        white-space: nowrap;
    }

    /* ── Initiative row ────────────────────── */
    .init-row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 12px;
        border-radius: 6px;
        margin-bottom: 2px;
        transition: background 0.1s;
    }
    .init-row:hover {
        background: #FAFAFA;
    }
    .init-key {
        font-size: 0.75rem;
        color: #9E9E9E;
        font-weight: 500;
        min-width: 85px;
    }
    .init-title {
        font-size: 0.88rem;
        color: #333;
        flex: 1;
    }

    /* ── Section divider ───────────────────── */
    .section-gap { margin-top: 12px; }

    /* ── Stat inline ───────────────────────── */
    .stat-inline {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        font-size: 0.78rem;
        color: #757575;
        margin-right: 16px;
    }
    .stat-inline strong {
        color: #333;
        font-weight: 700;
    }

    /* ── Slide preview — mirrors Talabat MPR template ── */
    .slide-preview {
        background: #FFFFFF;
        border: 1px solid #D0D0D0;
        border-radius: 6px;
        overflow: hidden;
        margin: 8px 0 16px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        aspect-ratio: 16 / 9;
        display: flex;
        flex-direction: column;
        font-family: 'Inter', sans-serif;
    }
    /* Title bar — dark strip */
    .sp-title-bar {
        background: #1A1A1A;
        padding: 14px 20px 10px 20px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .sp-title-text {
        color: #FFFFFF;
        font-size: 1rem;
        font-weight: 700;
        flex: 1;
    }
    .sp-title-logo {
        width: 22px;
        height: 22px;
        border-radius: 4px;
    }
    /* Main body — 2-column grid */
    .sp-body {
        flex: 1;
        display: grid;
        grid-template-columns: 55% 45%;
        grid-template-rows: auto auto auto;
        gap: 0;
        padding: 0;
        min-height: 0;
    }
    .sp-cell {
        padding: 10px 16px;
        border-bottom: 1px solid #F0F0F0;
        overflow: hidden;
    }
    .sp-cell-right {
        border-left: 1px solid #F0F0F0;
    }
    .sp-label {
        font-size: 0.68rem;
        font-weight: 700;
        color: #FF5A00;
        margin-bottom: 4px;
        letter-spacing: 0.02em;
    }
    .sp-text {
        font-size: 0.75rem;
        color: #333;
        line-height: 1.4;
    }
    /* Bottom 3-column bar */
    .sp-bottom {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        border-top: 2px solid #FF5A00;
    }
    .sp-bottom-cell {
        padding: 8px 14px;
        border-right: 1px solid #F0F0F0;
        text-align: center;
    }
    .sp-bottom-cell:last-child { border-right: none; }
    .sp-bottom-icon { font-size: 1rem; margin-bottom: 2px; }
    .sp-bottom-label {
        font-size: 0.65rem;
        font-weight: 600;
        color: #333;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    /* Links bar */
    .sp-links {
        background: #F7F7F7;
        padding: 6px 16px;
        display: flex;
        gap: 14px;
        font-size: 0.68rem;
        color: #9E9E9E;
        border-top: 1px solid #EBEBEB;
    }
    .sp-links a {
        color: #FF5A00;
        text-decoration: none;
        font-weight: 500;
    }
    /* Metrics mini-table */
    .sp-metrics {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.7rem;
        margin-top: 4px;
    }
    .sp-metrics th {
        text-align: left;
        font-weight: 600;
        color: #757575;
        padding: 2px 6px;
        border-bottom: 1px solid #E0E0E0;
        font-size: 0.62rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .sp-metrics td {
        padding: 2px 6px;
        border-bottom: 1px solid #F5F5F5;
        color: #333;
    }
    .sp-metrics tr:last-child td { border-bottom: none; }

    /* ── Slide result card ──────────────────── */
    .result-card {
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
        background: #FAFAFA;
    }

    /* ── Metric box ─────────────────────────── */
    .metric-box {
        background: #FFF8F4;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
        border: 1px solid #FFE0CC;
    }
    .metric-value { font-size: 1.8rem; font-weight: 700; color: #FF5A00; }
    .metric-label { font-size: 0.7rem; color: #757575; text-transform: uppercase; letter-spacing: 0.04em; font-weight: 500; }

    /* ── Scope card ─────────────────────────── */
    .scope-card {
        background: #FAFAFA;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 16px;
        border-left: 3px solid #FF5A00;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }
    .scope-card-label {
        font-size: 0.7rem;
        color: #9E9E9E;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-weight: 600;
    }

    /* ── Expanders ──────────────────────────── */
    .streamlit-expanderHeader {
        font-weight: 500;
        font-size: 0.9rem;
    }

    /* ── Hide checkbox label ────────────────── */
    .stCheckbox label { font-size: 0; }

    /* ── Page titles ────────────────────────── */
    h1 { color: #1A1A1A; font-weight: 700; letter-spacing: -0.02em; }
    h2, h3 { color: #333; font-weight: 600; }

    /* ── Links ──────────────────────────────── */
    a { color: #FF5A00; }
    a:hover { color: #E04F00; }

    /* ── Dividers ──────────────────────────── */
    hr { border-color: #F0F0F0; }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────
st.sidebar.markdown("### TLB Artefacts")

page = st.sidebar.radio(
    "Generate",
    ["Bet Review Slides", "Toon Update", "MD Experiment Update"],
    index=0,
    label_visibility="collapsed",
)

st.sidebar.markdown("---")

from config import OKR_OBJECTIVES, OKR_DEFAULT_KEY, SLIDES_TEMPLATE_ID

# Default — pages with objective selector will override
SELECTED_OKR_KEY = OKR_DEFAULT_KEY

# Cache info
from services.jira_service import get_cache_age
cache_ts = get_cache_age()
if cache_ts:
    st.sidebar.caption(f"Jira cache: {cache_ts[:10]}")
else:
    st.sidebar.warning("No Jira cache")

st.sidebar.caption(f"{datetime.now().strftime('%d %b %Y')}")

# ── Admin section ──
st.sidebar.markdown("---")
show_roster = st.sidebar.checkbox("Team Roster", value=False, key="show_roster")
if show_roster:
    page = "Team Roster"


# ── Helpers ────────────────────────────────────────────────────────

STATUS_CSS = {
    "Experiment": "badge-experiment",
    "Done": "badge-done",
    "In Progress": "badge-inprogress",
    "Discovery": "badge-discovery",
    "To Do": "badge-todo",
    "Backlog": "badge-backlog",
}


def status_badge(status: str) -> str:
    """Return an HTML status badge."""
    css = STATUS_CSS.get(status, "badge-todo")
    return f'<span class="status-badge {css}">{status}</span>'


def data_pills(prd_link, eppo_link) -> str:
    """Return HTML pills showing data availability."""
    prd_css = "pill-available" if prd_link else "pill-missing"
    eppo_css = "pill-available" if eppo_link else "pill-missing"
    return (
        f'<span class="data-pill {prd_css}">PRD</span>'
        f'<span class="data-pill {eppo_css}">Eppo</span>'
    )


def _status_color(status: str) -> str:
    """Map Jira status to a Streamlit color name."""
    colors = {
        "Done": "green",
        "Experiment": "orange",
        "In Progress": "blue",
        "Discovery": "violet",
        "To Do": "gray",
        "Backlog": "gray",
    }
    return colors.get(status, "violet")


def _render_slide_preview(fields: dict):
    """Render slide fields as a visual card matching the Talabat MPR template."""
    import re

    title = fields.get("title", "Untitled")
    problem = fields.get("problem", "")
    solution = fields.get("solution", "")
    status = fields.get("status", "")
    impact = fields.get("impact", "")
    eppo = fields.get("eppo_link", "")
    prd = fields.get("prd_link", "")
    jira = fields.get("jira_url", "")

    # Parse impact into narrative + metrics table
    impact_narrative = ""
    metrics_rows = []
    if impact:
        lines = impact.split("\n")
        for line in lines:
            stripped = line.strip().rstrip("|").strip()
            if not stripped or stripped.startswith("---") or stripped.lower().startswith("metric"):
                continue
            if "|" in stripped:
                parts = [p.strip() for p in stripped.split("|") if p.strip()]
                if len(parts) >= 2:
                    metrics_rows.append((parts[0], parts[1]))
                    continue
            colon_match = re.match(r'^(.+?):\s+(.+)$', stripped)
            if colon_match and len(colon_match.group(1)) < 40:
                metrics_rows.append((colon_match.group(1), colon_match.group(2)))
                continue
            impact_narrative += stripped + " "

    # Metrics table
    metrics_html = ""
    if metrics_rows:
        rows_html = "".join(
            f'<tr><td>{m}</td><td>{r}</td></tr>' for m, r in metrics_rows
        )
        metrics_html = (
            f'<table class="sp-metrics">'
            f'<thead><tr><th>Metric</th><th>Result</th></tr></thead>'
            f'<tbody>{rows_html}</tbody></table>'
        )

    # Links
    links = []
    if prd and not prd.lower().startswith("no "):
        links.append(f'<a href="{prd}" target="_blank">PRD</a>')
    else:
        links.append('<span>No PRD</span>')
    if eppo and not eppo.lower().startswith("no "):
        links.append(f'<a href="{eppo}" target="_blank">Eppo</a>')
    else:
        links.append('<span>No Eppo</span>')
    if jira:
        links.append(f'<a href="{jira}" target="_blank">Jira</a>')

    # Determine which bottom column is active based on status text
    status_lower = status.lower() if status else ""
    win_active = any(w in status_lower for w in ("shipped", "launched", "live", "done", "completed"))
    wip_active = any(w in status_lower for w in ("progress", "experiment", "testing", "building", "development"))
    soon_active = any(w in status_lower for w in ("planned", "upcoming", "next", "coming", "discovery", "q3"))
    # Default to "in the works" if nothing matched
    if not (win_active or wip_active or soon_active):
        wip_active = True

    def _col_style(active: bool) -> str:
        return 'opacity:1;' if active else 'opacity:0.35;'

    st.markdown(
        f'<div class="slide-preview">'
        # ── Dark title bar ──
        f'  <div class="sp-title-bar">'
        f'    <div class="sp-title-text">{title}</div>'
        f'  </div>'
        # ── Body: 2-column grid ──
        f'  <div class="sp-body">'
        # Row 1: What? (left) + Screenshot placeholder (right, spans 2 rows)
        f'    <div class="sp-cell">'
        f'      <div class="sp-label">What?</div>'
        f'      <div class="sp-text">{problem}</div>'
        f'    </div>'
        f'    <div class="sp-cell sp-cell-right" style="grid-row: 1 / 3; display:flex; align-items:center; justify-content:center; background:#F9F9F9;">'
        f'      <div style="color:#BDBDBD; font-size:0.75rem; text-align:center;">📊 Screenshot<br>placeholder</div>'
        f'    </div>'
        # Row 2: How? (left)
        f'    <div class="sp-cell">'
        f'      <div class="sp-label">How?</div>'
        f'      <div class="sp-text">{solution}</div>'
        f'    </div>'
        # Row 3: Status/Timeline (left) + Impact (right)
        f'    <div class="sp-cell">'
        f'      <div class="sp-label">Status / Timeline</div>'
        f'      <div class="sp-text">{status}</div>'
        f'    </div>'
        f'    <div class="sp-cell sp-cell-right">'
        f'      <div class="sp-label">Impact</div>'
        f'      <div class="sp-text">{impact_narrative.strip()}</div>'
        f'      {metrics_html}'
        f'    </div>'
        f'  </div>'
        # ── Bottom 3-column bar ──
        f'  <div class="sp-bottom">'
        f'    <div class="sp-bottom-cell" style="{_col_style(win_active)}">'
        f'      <div class="sp-bottom-icon">🏆</div>'
        f'      <div class="sp-bottom-label">A big win!</div>'
        f'    </div>'
        f'    <div class="sp-bottom-cell" style="{_col_style(wip_active)}">'
        f'      <div class="sp-bottom-icon">🔧</div>'
        f'      <div class="sp-bottom-label">In the works</div>'
        f'    </div>'
        f'    <div class="sp-bottom-cell" style="{_col_style(soon_active)}">'
        f'      <div class="sp-bottom-icon">🔜</div>'
        f'      <div class="sp-bottom-label">Coming up</div>'
        f'    </div>'
        f'  </div>'
        # ── Links footer ──
        f'  <div class="sp-links">{" &middot; ".join(links)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _load_okr_tree():
    """Load OKR tree, cached per objective."""
    tree_key = f"okr_tree_{SELECTED_OKR_KEY}"
    if tree_key not in st.session_state:
        with st.spinner("Loading..."):
            from services.jira_service import get_okr_tree
            st.session_state[tree_key] = get_okr_tree(SELECTED_OKR_KEY)
    return st.session_state[tree_key]


def fetch_epics(status_filter: set[str] | None = None):
    """Fetch epics from Jira hierarchy, cached per session + objective."""
    cache_key = f"epics_{SELECTED_OKR_KEY}_{str(sorted(status_filter)) if status_filter else 'all'}"
    if cache_key not in st.session_state:
        with st.spinner("Fetching epics..."):
            try:
                from services.jira_service import get_all_epics, format_epic_summary
                raw = get_all_epics(SELECTED_OKR_KEY, status_filter=status_filter)
                st.session_state[cache_key] = [format_epic_summary(e) for e in raw]
            except Exception as e:
                st.error(f"Failed to fetch from Jira: {e}")
                st.session_state[cache_key] = []
    return st.session_state[cache_key]


def run_analysis_pipeline(epic: dict) -> dict:
    """Run the full analysis pipeline for one initiative/epic."""
    from services.jira_service import extract_google_doc_id
    from services.google_docs import get_doc_content
    from services.eppo_service import get_experiment_results, mock_experiment_data
    from services.ai_service import analyze_prd, generate_feature_report
    from prompts.slide_parser import parse_to_slide_fields

    results = {"epic": epic, "steps": []}

    # Step 1: Read PRD
    prd_content = ""
    if epic.get("prd_link"):
        doc_id = extract_google_doc_id(epic["prd_link"])
        if doc_id:
            try:
                prd_content = get_doc_content(doc_id)
                results["steps"].append(("PRD fetched", True))
            except Exception as e:
                results["steps"].append((f"PRD fetch failed: {e}", False))
    if not prd_content and epic.get("description"):
        prd_content = f"Initiative: {epic['summary']}\n\n{epic['description']}"
        results["steps"].append(("Using Jira description as PRD", True))
    if not prd_content:
        prd_content = f"No PRD available for {epic['summary']}."
        results["steps"].append(("No PRD — using summary only", False))

    # Step 2: Eppo / experiment data
    if epic.get("eppo_link"):
        eppo_data = get_experiment_results(epic["eppo_link"])
        results["steps"].append(("Eppo data fetched", True))
    else:
        # Try activity cache for experiment data from Jira comments
        from services.jira_service import load_activity_cache
        activity = load_activity_cache()
        act = activity.get(epic["key"], {})
        exp = act.get("experiment")
        exp_comments = [c for c in act.get("comments", []) if any(
            kw in c.get("body", "").lower()
            for kw in ["experiment", "launched", "ctr", "cvr", "atc", "a/b", "50:50", "50/50"]
        )]
        if exp:
            # Structured experiment data in activity cache
            lines = [f"Experiment Status: {exp.get('status', 'Unknown')}"]
            lines.append(f"Launched: {exp.get('launched', 'N/A')}, Split: {exp.get('split', 'N/A')}, Market: {exp.get('market', 'N/A')}")
            for k, v in exp.get("metrics", {}).items():
                lines.append(f"{k}: {v}")
            for insight in exp.get("insights", []):
                lines.append(f"- {insight}")
            eppo_data = "\n".join(lines)
            results["steps"].append(("Experiment data from Jira", True))
        elif exp_comments:
            # Extract experiment context from comments
            eppo_data = "\n\n".join(
                f"{c['author']} ({c['created']}): {c['body']}" for c in exp_comments
            )
            results["steps"].append(("Experiment data from comments", True))
        else:
            eppo_data = mock_experiment_data(epic["summary"])
            results["steps"].append(("No Eppo — using mock data", False))

    # Step 3: AI PRD analysis
    prd_analysis = analyze_prd(prd_content)
    results["steps"].append(("AI analysis complete", True))

    # Step 4: AI final merge
    feature_report = generate_feature_report(
        prd_analysis=prd_analysis,
        eppo_data=eppo_data,
        jira_status=epic.get("status", ""),
        jira_key=epic["key"],
    )
    results["steps"].append(("Feature report generated", True))
    results["report"] = feature_report

    # Step 5: Parse into slide fields
    slide_fields = parse_to_slide_fields(
        feature_report,
        prd_link=epic.get("prd_link"),
        eppo_link=epic.get("eppo_link"),
    )
    slide_fields["jira_url"] = epic.get("url", "")
    results["slide_fields"] = slide_fields

    return results


# ── Page: Slide Generator ──────────────────────────────────────────

def _objective_selector() -> str:
    """Render objective selector banner at top of page. Returns selected key."""
    obj_short_labels = {}
    for k, v in OKR_OBJECTIVES.items():
        short = v.replace("[Q2Y26] ", "")
        obj_short_labels[short] = k

    default_short = next(
        (l for l, k in obj_short_labels.items() if k == OKR_DEFAULT_KEY),
        list(obj_short_labels.keys())[0],
    )
    selected_label = st.selectbox(
        "Objective",
        list(obj_short_labels.keys()),
        index=list(obj_short_labels.keys()).index(default_short),
        key="okr_objective",
        label_visibility="collapsed",
    )
    selected_key = obj_short_labels[selected_label]

    # Render banner
    obj_number = selected_label.split(".")[0].strip() if "." in selected_label else selected_key
    st.markdown(
        f'<div class="obj-banner">'
        f'<span class="obj-banner-key">{obj_number}</span>'
        f'<span class="obj-banner-title">{selected_label}</span>'
        f'<span class="obj-banner-meta">Q2 2026</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    return selected_key


def page_slide_generator():
    st.title("Bet Review Slides")

    global SELECTED_OKR_KEY
    SELECTED_OKR_KEY = _objective_selector()

    tree = _load_okr_tree()

    # Collect initiatives grouped by KR
    kr_groups = []
    for kr in tree.get("key_results", []):
        inits = kr.get("initiatives", [])
        if inits:
            kr_groups.append({"kr": kr, "initiatives": inits})

    if not kr_groups:
        st.info("No initiatives found under this Objective. Try selecting a different one from the sidebar.")
        return

    # Count totals
    all_initiatives = []
    for g in kr_groups:
        all_initiatives.extend(g["initiatives"])

    status_counts = {}
    for init in all_initiatives:
        s = init["status"]
        status_counts[s] = status_counts.get(s, 0) + 1

    # Compact stats line
    stats_parts = [f'<span class="stat-inline"><strong>{len(all_initiatives)}</strong> initiatives</span>']
    for status, count in sorted(status_counts.items(), key=lambda x: -x[1]):
        stats_parts.append(
            f'<span class="stat-inline">{status_badge(status)} <strong>{count}</strong></span>'
        )
    st.markdown("".join(stats_parts), unsafe_allow_html=True)
    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)

    # Filter bar
    filter_col, action_col = st.columns([3, 1])
    with filter_col:
        active_statuses = sorted(status_counts.keys())
        default_active = [s for s in active_statuses if s in {"Experiment", "Done", "In Progress"}]
        selected_statuses = st.pills(
            "Filter",
            active_statuses,
            default=default_active if default_active else active_statuses,
            selection_mode="multi",
            key="slide_filter",
        )
    with action_col:
        select_all = st.toggle("Select all", key="slide_select_all")

    st.markdown("")

    # Initiative list grouped by KR
    selected = []
    for group in kr_groups:
        kr = group["kr"]
        inits = [i for i in group["initiatives"] if i["status"] in (selected_statuses or active_statuses)]
        if not inits:
            continue

        # KR section header
        st.markdown(
            f'<div class="kr-header">{kr["key"]} &mdash; {kr["summary"]}</div>',
            unsafe_allow_html=True,
        )

        for init in inits:
            col_check, col_info = st.columns([0.3, 5])

            with col_check:
                checked = st.checkbox(
                    init["key"],
                    key=f"slide_{init['key']}",
                    value=select_all,
                    label_visibility="collapsed",
                )

            with col_info:
                st.markdown(
                    f'<div class="init-row">'
                    f'<span class="init-key">{init["key"]}</span>'
                    f'<span class="init-title">{init["summary"]}</span>'
                    f'{status_badge(init["status"])} '
                    f'{data_pills(init.get("prd_link"), init.get("eppo_link"))}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            if checked:
                selected.append(init)

    # Bottom action bar
    st.markdown("---")

    if not selected:
        st.caption("Select initiatives above to generate slides.")
        return

    # Selected summary
    col_summary, col_button = st.columns([3, 1])
    with col_summary:
        keys = ", ".join(s["key"] for s in selected)
        st.markdown(f"**{len(selected)} selected:** {keys}")
    with col_button:
        generate = st.button(
            f"Generate {len(selected)} slide{'s' if len(selected) != 1 else ''}",
            type="primary",
            key="gen_slides",
            use_container_width=True,
        )

    if not generate and "slide_results" not in st.session_state:
        # Show preview of selected (only if no results yet)
        for init in selected:
            with st.expander(f"{init['key']} — {init['summary']}"):
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f"**Status:** {init['status']}")
                with c2:
                    if init.get("prd_link"):
                        st.markdown(f"[Open PRD]({init['prd_link']})")
                    else:
                        st.caption("No PRD link")
                with c3:
                    if init.get("eppo_link"):
                        st.markdown(f"[Open Eppo]({init['eppo_link']})")
                    else:
                        st.caption("No Eppo link")
        return

    # Generate AI analysis (only when button is clicked)
    if generate:
        results_list = []
        progress = st.progress(0, text="Starting...")

        for i, epic in enumerate(selected):
            progress.progress(i / len(selected), text=f"Analyzing {epic['key']}...")

            with st.status(f"Analyzing {epic['key']}...", expanded=True) as status:
                st.write("Running AI analysis...")
                result = run_analysis_pipeline(epic)

                for step_msg, ok in result["steps"]:
                    icon = ":white_check_mark:" if ok else ":warning:"
                    st.write(f"{icon} {step_msg}")

                results_list.append(result)
                status.update(label=f"{epic['key']} — analysis done", state="complete")

        progress.progress(1.0, text="All done!")

        # Save results for slide creation
        if results_list:
            import json
            output_path = os.path.join(os.path.dirname(__file__), "data", "slide_results.json")
            save_data = []
            for r in results_list:
                save_data.append({
                    "epic": r["epic"],
                    "slide_fields": r.get("slide_fields", {}),
                    "report": r.get("report", ""),
                })
            with open(output_path, "w") as f:
                json.dump(save_data, f, indent=2)

            st.session_state["slide_results"] = results_list

    # Show results
    if "slide_results" in st.session_state:
        results = st.session_state["slide_results"]
        st.markdown("### Results")

        # ── Create / Update slides ──
        any_has_url = any(r.get("slide_url") for r in results)
        if not any_has_url:
            st.markdown("---")
            create_slides = st.button(
                f"Create {len(results)} slide{'s' if len(results) != 1 else ''} in Google Slides",
                type="primary",
                key="create_slides",
            )

            if create_slides:
                try:
                    from services.google_slides import (
                        duplicate_template, fill_placeholders, update_existing_slide,
                    )
                    from services.google_drive import (
                        get_or_create_okr_folder, find_existing_slide,
                    )

                    obj_label_val = st.session_state.get("okr_objective", "Bet Review")
                    folder_id = get_or_create_okr_folder(obj_label_val, objective_key=SELECTED_OKR_KEY)

                    for r in results:
                        fields = r.get("slide_fields", {})
                        slide_title = fields.get("title", r["epic"]["summary"])

                        existing_id = find_existing_slide(slide_title, folder_id)
                        if existing_id:
                            slide_url, changes = update_existing_slide(existing_id, fields)
                            r["slide_url"] = slide_url
                            r["updated"] = True
                            r["changes"] = changes
                        else:
                            pres_id = duplicate_template(slide_title, folder_id)
                            slide_url = fill_placeholders(pres_id, fields)
                            r["slide_url"] = slide_url
                            r["updated"] = False
                            r["changes"] = []

                    st.session_state["slide_results"] = results
                    st.rerun()

                except Exception as e:
                    st.error(f"Failed to create slides: {e}")
                    import traceback
                    st.code(traceback.format_exc())

        # ── Show results — always show link ──
        for r in results:
            epic = r["epic"]
            slide_url = r.get("slide_url")

            if slide_url:
                pres_id = slide_url.split("/d/")[1].split("/")[0] if "/d/" in slide_url else ""
                embed_url = f"https://docs.google.com/presentation/d/{pres_id}/embed?start=false&loop=false" if pres_id else ""
                was_updated = r.get("updated", False)
                changes = r.get("changes", [])

                if was_updated:
                    if changes:
                        changes_str = ", ".join(changes)
                        badge = f'<span style="background:#FFF3E0;color:#E65100;padding:2px 8px;border-radius:4px;font-size:0.78rem;">Updated: {changes_str}</span>'
                    else:
                        badge = '<span style="background:#FFF3E0;color:#E65100;padding:2px 8px;border-radius:4px;font-size:0.78rem;">Updated (no changes needed)</span>'
                else:
                    badge = '<span style="background:#E8F5E9;color:#2E7D32;padding:2px 8px;border-radius:4px;font-size:0.78rem;">Created</span>'

                st.markdown(
                    f'<div class="result-card">'
                    f'<strong>{epic["key"]}</strong> &mdash; {epic["summary"]}<br>'
                    f'{badge} '
                    f'<a href="{slide_url}" target="_blank" style="color:#FF5A00;font-weight:600;font-size:0.9rem;">Open in Google Slides &rarr;</a>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                if embed_url:
                    st.markdown(
                        f'<iframe src="{embed_url}" '
                        f'frameborder="0" width="100%" height="420" '
                        f'allowfullscreen="true" style="border-radius:8px;border:1px solid #E0E0E0;margin:8px 0 16px 0;">'
                        f'</iframe>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    f'<div class="result-card">'
                    f'<strong>{epic["key"]}</strong> &mdash; {epic["summary"]}<br>'
                    f'<span style="color:#9E9E9E;font-size:0.8rem;">AI analysis ready — click Create above</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            with st.expander("View AI report"):
                st.markdown(r.get("report", "No report."))


# ── Page: Toon Update (Slack) ──────────────────────────────────────


def page_toon_update():
    st.title("Toon Update")
    st.caption("Automated weekly PM update from Jira — generate and send to Slack.")

    from datetime import timedelta
    from services.jira_service import (
        get_pm_list, get_pm_epics, has_weekly_activity,
        get_activity_cache_age, get_pm_scope_detail,
    )

    # ── PM selector — only PMs with scope ──
    pm_list = get_pm_list()
    pms_with_work = [p for p in pm_list if p["has_work"]]

    pm_options = []
    pm_id_map = {}
    for p in pms_with_work:
        pm_options.append(p["name"])
        pm_id_map[p["name"]] = p["id"]

    col_pm, col_period = st.columns([2, 1])
    with col_pm:
        selected_pm_label = st.selectbox(
            "Select PM",
            pm_options,
            index=0,
            key="toon_pm_select",
        )
    selected_pm_id = pm_id_map.get(selected_pm_label, "")
    selected_pm_name = selected_pm_label

    with col_period:
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())
        default_period = f"Week of {week_start.strftime('%b %d, %Y')}"
        period = st.text_input("Period", value=default_period)

    # Cache age in sidebar
    cache_age = get_activity_cache_age()
    if cache_age:
        st.sidebar.caption(f"Activity cache: {cache_age[:16]}")

    if not selected_pm_id:
        st.warning("Select a PM to continue.")
        return

    # ── PM Scope card ──
    scope_items = get_pm_scope_detail(selected_pm_id)
    if scope_items:
        # Group by objective for cleaner display
        obj_groups: dict[str, list] = {}
        for s in scope_items:
            obj_key = s.get("objective", "") or "Direct assignments"
            obj_groups.setdefault(obj_key, []).append(s)

        scope_html_parts = []
        for obj_name, items in obj_groups.items():
            obj_short = obj_name.replace("[Q2Y26] ", "")
            if obj_short and obj_short != "Direct assignments":
                scope_html_parts.append(
                    f'<div style="margin-top:8px;margin-bottom:4px;color:#757575;font-size:0.8rem;font-weight:600;">'
                    f'{obj_short}</div>'
                )
            for s in items:
                kr_label = s["summary"].replace("[Q2Y26] ", "")
                badge = f'<span class="status-badge badge-inprogress">{s["type"]}</span>'
                scope_html_parts.append(
                    f'<div style="margin-bottom:6px;padding-left:8px;font-size:0.85rem;">'
                    f'{badge} <strong>{s["key"]}</strong> — {kr_label}'
                    f'</div>'
                )
        st.markdown(
            '<div class="scope-card">'
            f'<div class="scope-card-label">Scope for {selected_pm_name}</div>'
            + "".join(scope_html_parts)
            + '</div>',
            unsafe_allow_html=True,
        )
    else:
        st.info(
            f"No scope assigned to {selected_pm_name}. "
            "Go to **Team Roster** to add their KRs or initiatives."
        )
        return

    st.markdown("---")

    # ── Load epics with activity data ──
    epics = get_pm_epics(selected_pm_id)

    # ── Activity overview by initiative ──
    init_groups: dict[str, list[dict]] = {}
    for epic in epics:
        init_key = epic.get("initiative_key", "unknown")
        init_groups.setdefault(init_key, []).append(epic)

    active_epics = [e for e in epics if has_weekly_activity(e.get("activity", {}))]
    total_shipped = sum(len(e.get("activity", {}).get("shipped", [])) for e in epics)
    total_next = sum(len(e.get("activity", {}).get("next", [])) for e in epics)
    total_blockers = sum(len(e.get("activity", {}).get("blockers", [])) for e in epics)

    # Stats row — compact inline
    blocker_color = "color:#E53935;font-weight:700;" if total_blockers else ""
    st.markdown(
        f'<div style="margin-bottom:16px;">'
        f'<span class="stat-inline"><strong>{len(epics)}</strong> epics</span>'
        f'<span class="stat-inline"><strong>{len(active_epics)}</strong> with activity</span>'
        f'<span class="stat-inline"><strong>{total_shipped}</strong> shipped</span>'
        f'<span class="stat-inline"><strong>{total_next}</strong> in progress</span>'
        f'<span class="stat-inline" style="{blocker_color}"><strong>{total_blockers}</strong> blockers</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if not epics:
        st.info("No epics found. Activity data may need refreshing — ask Claude Code to fetch activity from Jira.")
        return

    # ── Epic detail by initiative ──
    for init_key, init_epics in init_groups.items():
        init_name = init_epics[0].get("initiative", init_key) if init_epics else init_key
        init_active = sum(1 for e in init_epics if has_weekly_activity(e.get("activity", {})))
        label = f"{init_name} — {len(init_epics)} epics"
        if init_active:
            label += f", {init_active} active"

        with st.expander(label, expanded=init_active > 0):
            for epic in init_epics:
                act = epic.get("activity", {})
                shipped = act.get("shipped", [])
                nexts = act.get("next", [])
                blockers = act.get("blockers", [])

                st.markdown(
                    f'**{epic["key"]}** — {epic["summary"]} '
                    f'{status_badge(epic["status"])}',
                    unsafe_allow_html=True,
                )

                if shipped:
                    for s in shipped:
                        st.markdown(f'&nbsp;&nbsp;&nbsp;&nbsp;:white_check_mark: {s["key"]} — {s["summary"]}')
                if nexts:
                    for n in nexts:
                        st.markdown(f'&nbsp;&nbsp;&nbsp;&nbsp;:arrows_counterclockwise: {n["key"]} — {n["summary"]}')
                if blockers:
                    for b in blockers:
                        st.markdown(f'&nbsp;&nbsp;&nbsp;&nbsp;:no_entry: {b["key"]} — {b["summary"]}')

                # Show comments from activity cache
                comments = act.get("comments", [])
                if comments:
                    for c in comments[:3]:
                        st.markdown(
                            f'<div style="margin-left:20px;padding:4px 10px;border-left:2px solid #E0E0E0;font-size:0.85rem;color:#616161;">'
                            f'<strong>{c.get("author", "")}</strong> <span style="color:#9E9E9E;">({c.get("created", "")})</span><br>'
                            f'{c.get("body", "")[:150]}'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                if not shipped and not nexts and not blockers and not comments:
                    st.caption("    No activity this week")

    st.markdown("---")

    # ── AI-generated narrative update ──
    narrative_key = f"narrative_{selected_pm_id}"

    if st.button("Generate Update", type="primary", key="gen_narrative"):
        from services.ai_service import generate_weekly_narrative
        with st.spinner("Writing narrative..."):
            try:
                narrative = generate_weekly_narrative(selected_pm_name, period, epics)
                st.session_state[narrative_key] = narrative
                # Clear any stale Slack payload when regenerating
                st.session_state.pop("slack_payload", None)
            except Exception as e:
                st.error(f"AI generation failed: {e}")

    if narrative_key not in st.session_state:
        st.info("Click **Generate Update** to create a narrative from Jira activity.")
        return

    narrative = st.session_state[narrative_key]

    # Clear stale format from previous sessions
    if "shipped" not in narrative:
        del st.session_state[narrative_key]
        st.info("Click **Generate Update** to create a narrative from Jira activity.")
        return

    st.markdown("### Weekly Update Preview")
    st.caption("Edit the text below before generating the Slack message.")

    shipped_text = st.text_area(
        "What we shipped",
        value=narrative["shipped"],
        height=150,
        key=f"edit_shipped_{selected_pm_id}",
    )
    on_the_works_text = st.text_area(
        "On the works",
        value=narrative["on_the_works"],
        height=150,
        key=f"edit_works_{selected_pm_id}",
    )
    coming_up_text = st.text_area(
        "Coming up next",
        value=narrative["coming_up"],
        height=120,
        key=f"edit_coming_{selected_pm_id}",
    )
    support_text = st.text_area(
        "Support needed",
        value=narrative["support_needed"],
        height=80,
        key=f"edit_support_{selected_pm_id}",
    )

    st.markdown("---")

    # ── Generate Slack payload ──
    col_gen, col_send = st.columns(2)

    with col_gen:
        if st.button("Generate Slack Message", type="primary", key="gen_slack"):
            from prompts.slack_formatter import format_narrative_slack_blocks
            payload = format_narrative_slack_blocks(
                pm_name=selected_pm_name,
                period=period,
                shipped=shipped_text,
                on_the_works=on_the_works_text,
                coming_up=coming_up_text,
                support_needed=support_text,
            )
            st.session_state["slack_payload"] = payload
            st.session_state["slack_pm"] = selected_pm_id
            st.success("Slack message generated!")

    if "slack_payload" in st.session_state and st.session_state.get("slack_pm") == selected_pm_id:
        with st.expander("Block Kit JSON", expanded=False):
            from services.slack_service import preview_blocks_json
            st.code(preview_blocks_json(st.session_state["slack_payload"]), language="json")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Send to Slack", type="primary", key="send_slack"):
                try:
                    from services.slack_service import post_webhook
                    if post_webhook(st.session_state["slack_payload"]):
                        st.success("Sent!")
                    else:
                        st.error("Failed — check webhook URL.")
                except Exception as e:
                    st.error(f"Error: {e}")
        with c2:
            if st.button("Copy JSON", key="copy_slack"):
                from services.slack_service import preview_blocks_json
                st.code(preview_blocks_json(st.session_state["slack_payload"]), language="json")


# ── Page: Team Roster ────────────────────────────────────────────────

def page_team_roster():
    st.title("Team Roster")
    st.caption("PM ownership map — who drives each OKR and KR.")

    from services.jira_service import (
        get_roster_by_okr, get_pm_list, load_pm_directory,
        save_pm_directory,
    )

    roster = get_roster_by_okr()
    pm_list = get_pm_list()
    pms_all = load_pm_directory()

    # ── Stats row ──
    assigned = sum(1 for p in pm_list if p["has_work"])
    krs_with_owner = sum(
        1
        for obj in roster
        for kr in obj["krs"]
        if kr["pms"] or kr["initiatives_with_pms"]
    )
    total_krs = sum(len(obj["krs"]) for obj in roster)
    st.markdown(
        f'<span class="stat-inline"><strong>{assigned}</strong> PMs assigned</span>'
        f'<span class="stat-inline"><strong>{krs_with_owner}/{total_krs}</strong> KRs covered</span>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ── OKR-grouped view ──
    for obj in roster:
        obj_label = obj["objective_name"]
        pm_count = sum(
            len(kr["pms"]) + sum(len(i["pms"]) for i in kr["initiatives_with_pms"])
            for kr in obj["krs"]
        )
        header_suffix = f"  ({pm_count} PM{'s' if pm_count != 1 else ''})" if pm_count else "  (no PMs)"

        with st.expander(f"{obj_label}{header_suffix}", expanded=obj["has_pms"]):
            for kr in obj["krs"]:
                # KR header
                pm_names = ", ".join(p["name"] for p in kr["pms"])
                if pm_names:
                    st.markdown(
                        f'<div class="kr-header">{kr["key"]} — {kr["name"]}</div>'
                        f'<div style="margin:-4px 0 8px 0;font-size:0.9rem;">'
                        f'<span style="color:#FF5A00;font-weight:600;">Driver:</span> {pm_names}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="kr-header">{kr["key"]} — {kr["name"]}</div>',
                        unsafe_allow_html=True,
                    )

                # Initiatives with PM assignments
                if kr["initiatives_with_pms"]:
                    for init in kr["initiatives_with_pms"]:
                        init_pm_names = ", ".join(p["name"] for p in init["pms"])
                        st.markdown(
                            f'&nbsp;&nbsp;&nbsp;&nbsp;↳ **{init["key"]}** — {init["name"]} '
                            f'<span style="color:#757575;font-size:0.85rem;">({init_pm_names})</span>',
                            unsafe_allow_html=True,
                        )

                # No PMs at all for this KR
                if not kr["pms"] and not kr["initiatives_with_pms"]:
                    st.caption(f"    {kr['key']} — No PM assigned")

    # ── PMs with scope outside the OKR tree (not yet cached) ──
    roster_pm_ids = set()
    for obj in roster:
        for kr in obj["krs"]:
            for p in kr["pms"]:
                roster_pm_ids.add(p["id"])
            for init in kr["initiatives_with_pms"]:
                for p in init["pms"]:
                    roster_pm_ids.add(p["id"])

    other_pms = [
        p for p in pm_list
        if p["has_work"] and p["id"] not in roster_pm_ids
    ]
    if other_pms:
        with st.expander(f"Other assignments ({len(other_pms)} PMs — initiatives not yet in Jira cache)"):
            for p in other_pms:
                pm_data = pms_all.get(p["id"], {})
                init_keys = pm_data.get("initiatives", [])
                st.markdown(
                    f'**{p["name"]}** — {", ".join(init_keys)}',
                )

    # ── Add PM section ──
    st.markdown("---")
    st.markdown("### Add PM Scope")

    pm_names_sorted = sorted(pms_all.keys(), key=lambda k: pms_all[k]["name"])
    pm_name_options = [f'{pms_all[k]["name"]} ({k})' for k in pm_names_sorted]
    pm_id_lookup = {f'{pms_all[k]["name"]} ({k})': k for k in pm_names_sorted}

    with st.form(key="add_pm_scope"):
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            selected_pm_label = st.selectbox("PM", pm_name_options, key="roster_pm")
        with col2:
            new_key = st.text_input("Jira key", placeholder="e.g. TLBPT-270")
        with col3:
            scope_type = st.selectbox("Type", ["Key Result", "Initiative"])

        submitted = st.form_submit_button("Add to Roster")
        if submitted and new_key:
            pm_id = pm_id_lookup.get(selected_pm_label)
            if pm_id:
                new_key = new_key.strip().upper()
                pms = load_pm_directory()
                pm_data = pms.get(pm_id, {})
                if scope_type == "Key Result":
                    krs = pm_data.get("key_results", [])
                    if new_key not in krs:
                        krs.append(new_key)
                        pm_data["key_results"] = krs
                else:
                    inits = pm_data.get("initiatives", [])
                    if new_key not in inits:
                        inits.append(new_key)
                        pm_data["initiatives"] = inits
                pms[pm_id] = pm_data
                save_pm_directory(pms)
                st.success(f"Added {new_key} as {scope_type} for {pms[pm_id]['name']}")
                st.rerun()


# ── Page: MD Experiment Update (Email) ─────────────────────────────

def page_md_update():
    st.title("MD Experiment Update")
    st.caption("Email experiment status to Market Directors — start, end, and results.")

    global SELECTED_OKR_KEY
    SELECTED_OKR_KEY = _objective_selector()

    from config import MARKETS_MD_EMAILS
    from services.jira_service import group_epics_by_market, detect_markets, load_activity_cache
    from services.sent_tracker import mark_sent, get_market_sent_status, get_sent_log
    from prompts.email_formatter import format_experiment_email_html, _first_sentences

    epics = fetch_epics(status_filter={"Experiment"})
    if not epics:
        st.info("No epics with Experiment status.")
        return

    activity_cache = load_activity_cache()

    market_groups = group_epics_by_market(epics)
    available_markets = sorted(market_groups.keys())

    period = st.text_input("Period", value=datetime.now().strftime("%B %Y"), key="email_period")

    # Market selector
    selected_market = st.selectbox("Market", available_markets, key="md_market")
    market_epics = market_groups.get(selected_market, [])
    md_email = MARKETS_MD_EMAILS.get(selected_market, "")

    epic_keys = [e["key"] for e in market_epics]
    sent_status = get_market_sent_status(selected_market, epic_keys, period)

    # ── Experiments table ──
    st.markdown(f"**{len(market_epics)} experiment(s) in {selected_market}**")

    # Build experiment data for each epic
    experiment_list = []
    for epic in market_epics:
        exp_data = activity_cache.get(epic["key"], {}).get("experiment", {})
        start_date = exp_data.get("launched", "—")
        end_date = exp_data.get("end_date", "Ongoing")
        exp_status = exp_data.get("status", "Live")
        market = exp_data.get("market", "")
        if not market:
            detected = detect_markets(epic)
            market = ", ".join(detected) if detected else "—"
        metrics = exp_data.get("metrics")
        brief = _first_sentences(epic.get("description", ""), 2) if epic.get("description") else "—"

        experiment_list.append({
            "key": epic["key"],
            "summary": epic["summary"],
            "url": epic.get("url", ""),
            "experiment_status": exp_status,
            "start_date": start_date,
            "end_date": end_date,
            "market": market,
            "brief": brief,
            "metrics": metrics,
        })

        # Display row
        c1, c2, c3, c4 = st.columns([3, 1.2, 1.2, 0.8])
        with c1:
            st.markdown(f"**{epic['key']}** — {epic['summary']}")
        with c2:
            st.markdown(f"**Start:** {start_date}  \n**End:** {end_date}")
        with c3:
            st.markdown(f"**Market:** {market}")
        with c4:
            if sent_status.get(epic["key"]):
                st.markdown('<span class="status-badge badge-done">Sent</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-badge badge-experiment">Pending</span>', unsafe_allow_html=True)

    unsent_epics = [e for e in market_epics if not sent_status.get(e["key"])]
    unsent_experiments = [ex for ex, ep in zip(experiment_list, market_epics) if not sent_status.get(ep["key"])]
    sent_count = len(market_epics) - len(unsent_epics)

    if sent_count > 0:
        st.caption(f"{sent_count} sent, {len(unsent_epics)} pending for this period.")

    st.markdown("---")

    # Recipient
    recipient = st.text_input(
        f"MD email for {selected_market}",
        value=md_email,
        key=f"md_email_{selected_market}",
        help="Set default in .env as MD_EMAIL_UAE, MD_EMAIL_KSA, etc.",
    )

    if not unsent_epics:
        st.success(f"All experiments for {selected_market} sent for {period}!")
    else:
        # Generate Email — instant, no AI
        if st.button("Generate Email", type="primary", key="gen_email"):
            subject = f"Experiment Update — {selected_market} — {period}"
            html_body = format_experiment_email_html(unsent_experiments, selected_market, period)

            st.session_state["md_email_data"] = {
                "subject": subject,
                "body_html": html_body,
                "recipient": recipient,
                "market": selected_market,
                "epic_keys": [e["key"] for e in unsent_epics],
            }

        # Show preview and send button
        if "md_email_data" in st.session_state:
            email = st.session_state["md_email_data"]
            if email.get("market") == selected_market:
                st.markdown(f"**To:** {email['recipient']}")
                st.markdown(f"**Subject:** {email['subject']}")
                import streamlit.components.v1 as components
                # Render full HTML email preview
                preview_html = email["body_html"].replace(
                    "<body", "<body style=\"background:white;padding:12px\""
                ) if "<body" in email["body_html"] else email["body_html"]
                components.html(preview_html, height=600, scrolling=True)

                if st.button(f"Send to {email['market']} MD", type="primary", key="send_email"):
                    if not email["recipient"]:
                        st.error("No recipient email set.")
                    else:
                        try:
                            from services.gmail_service import send_email
                            send_email(subject=email["subject"], body_html=email["body_html"], recipients=email["recipient"])
                            for ek in email.get("epic_keys", []):
                                mark_sent(email["market"], ek, period, email["recipient"])
                            st.success(f"Sent to {email['recipient']}!")
                            del st.session_state["md_email_data"]
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed: {e}")

    # Sent log
    with st.expander("Sent Log"):
        log = get_sent_log()
        if log:
            for entry in log[:20]:
                st.caption(
                    f"{entry['market']} / {entry['epic_key']} → {entry['recipient']} "
                    f"({entry.get('sent_at', '')[:10]})"
                )
        else:
            st.caption("No emails sent yet.")


# ── Router ─────────────────────────────────────────────────────────

if page == "Bet Review Slides":
    page_slide_generator()
elif page == "Toon Update":
    page_toon_update()
elif page == "MD Experiment Update":
    page_md_update()
elif page == "Team Roster":
    page_team_roster()
