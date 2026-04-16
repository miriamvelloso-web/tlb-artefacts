"""Jira service — reads from local JSON cache (fetched via MCP)."""
from __future__ import annotations

import json
import os
import re
from config import JIRA_SITE

CACHE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "jira_cache.json")
PM_DIR_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "pm_directory.json")
ACTIVITY_CACHE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "activity_cache.json")


def _load_cache() -> dict[str, dict]:
    """Load the Jira issue cache."""
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE) as f:
        data = json.load(f)
    return data.get("issues", {})


def get_cache_age() -> str | None:
    """Return the timestamp when the cache was last fetched."""
    if not os.path.exists(CACHE_FILE):
        return None
    with open(CACHE_FILE) as f:
        data = json.load(f)
    return data.get("fetched_at")


def get_issue(key: str) -> dict:
    """Get a single issue from cache, formatted like Jira API response."""
    cache = _load_cache()
    item = cache.get(key)
    if not item:
        raise KeyError(f"Issue {key} not found in cache. Ask Claude Code to refresh.")
    return _to_api_format(item)


def get_children(parent_key: str) -> list[dict]:
    """Get all children of a parent issue from cache."""
    cache = _load_cache()
    children = [
        _to_api_format(item)
        for item in cache.values()
        if item.get("parent") == parent_key
    ]
    children.sort(key=lambda i: i["key"])
    return children


def get_krs_for_objective(objective_key: str) -> list[dict]:
    """Get all Key Results under an Objective."""
    return [c for c in get_children(objective_key) if c.get("fields", {}).get("issuetype", {}).get("name") == "Key Results"]


def get_initiatives(kr_key: str) -> list[dict]:
    """Get all initiatives under a Key Result."""
    return get_children(kr_key)


def get_epics_for_initiative(initiative_key: str) -> list[dict]:
    """Get all epics under an initiative."""
    return get_children(initiative_key)


def get_all_epics(parent_key: str, status_filter: set[str] | None = None) -> list[dict]:
    """
    Walk the hierarchy starting from an Objective or KR.
    If status_filter is provided, only return epics matching those statuses.
    """
    cache = _load_cache()
    item = cache.get(parent_key)
    if not item:
        return []

    if item["type"] == "Objectives":
        krs = get_krs_for_objective(parent_key)
        results = []
        for kr in krs:
            results.extend(_get_epics_from_kr(kr["key"], status_filter))
        return results
    else:
        return _get_epics_from_kr(parent_key, status_filter)


def _get_epics_from_kr(kr_key: str, status_filter: set[str] | None = None) -> list[dict]:
    """Walk KR → Initiatives → Epics.  Also includes initiatives whose own
    status matches the filter (e.g. an Initiative in 'Experiment' status)."""
    results = []
    initiatives = get_initiatives(kr_key)
    for init in initiatives:
        init_status = init["fields"]["status"]["name"]
        # Include the initiative itself if its status matches
        if status_filter and init_status in status_filter:
            results.append(init)
        epics = get_epics_for_initiative(init["key"])
        for epic in epics:
            status = epic["fields"]["status"]["name"]
            if status_filter is None or status in status_filter:
                results.append(epic)
    return results


def _to_api_format(item: dict) -> dict:
    """Convert cache item to Jira-API-like format for compatibility."""
    return {
        "key": item["key"],
        "fields": {
            "summary": item["summary"],
            "status": {"name": item["status"]},
            "issuetype": {"name": item["type"]},
            "parent": {"key": item["parent"]} if item.get("parent") else {},
            "prd_link_raw": item.get("prd_link"),
            "eppo_link_raw": item.get("eppo_link"),
            "description": item.get("description", ""),
        },
    }


# ── Link extraction ────────────────────────────────────────────────

def extract_prd_link(issue: dict) -> str | None:
    """Extract PRD link from issue."""
    fields = issue.get("fields", {})
    raw = fields.get("prd_link_raw")
    if raw:
        return raw
    return None


def extract_eppo_link(issue: dict) -> str | None:
    """Extract Eppo link from issue."""
    fields = issue.get("fields", {})
    raw = fields.get("eppo_link_raw")
    if raw:
        return raw
    return None


def extract_google_doc_id(url: str) -> str | None:
    """Extract the Google Doc ID from a docs.google.com URL."""
    match = re.search(r"/document/d/([a-zA-Z0-9_-]+)", url)
    return match.group(1) if match else None


# ── Formatting ─────────────────────────────────────────────────────

def format_epic_summary(issue: dict) -> dict:
    """Return a clean dict summarizing an epic for the UI."""
    fields = issue["fields"]
    return {
        "key": issue["key"],
        "summary": fields["summary"],
        "status": fields["status"]["name"],
        "type": fields["issuetype"]["name"],
        "prd_link": extract_prd_link(issue),
        "eppo_link": extract_eppo_link(issue),
        "parent": fields.get("parent", {}).get("key", ""),
        "url": f"https://{JIRA_SITE}/browse/{issue['key']}",
        "description": fields.get("description", ""),
    }


def format_issue_brief(issue: dict) -> dict:
    """Return a minimal dict for any issue."""
    fields = issue.get("fields", {})
    return {
        "key": issue["key"],
        "summary": fields.get("summary", ""),
        "status": fields.get("status", {}).get("name", ""),
        "type": fields.get("issuetype", {}).get("name", ""),
        "prd_link": extract_prd_link(issue),
        "eppo_link": extract_eppo_link(issue),
        "parent": fields.get("parent", {}).get("key", ""),
        "url": f"https://{JIRA_SITE}/browse/{issue['key']}",
        "description": fields.get("description", ""),
    }


# ── OKR tree builder ──────────────────────────────────────────────

def get_okr_tree(parent_key: str) -> dict:
    """Build the full OKR hierarchy tree from cache."""
    cache = _load_cache()
    item = cache.get(parent_key)
    if not item:
        return {"objective": None, "key_results": []}

    if item["type"] == "Objectives":
        objective = format_issue_brief(_to_api_format(item))
        krs_raw = get_krs_for_objective(parent_key)
        key_results = []
        for kr_issue in krs_raw:
            kr_brief = format_issue_brief(kr_issue)
            kr_brief["initiatives"] = _build_initiatives_tree(kr_issue["key"])
            key_results.append(kr_brief)
        return {"objective": objective, "key_results": key_results}
    else:
        kr_brief = format_issue_brief(_to_api_format(item))
        obj_key = item.get("parent")
        objective = None
        if obj_key and obj_key in cache:
            objective = format_issue_brief(_to_api_format(cache[obj_key]))
        kr_brief["initiatives"] = _build_initiatives_tree(parent_key)
        return {"objective": objective, "key_results": [kr_brief]}


def _build_initiatives_tree(kr_key: str) -> list[dict]:
    """Build initiative → epics subtree for a single KR."""
    initiatives_raw = get_initiatives(kr_key)
    initiatives = []
    for init_issue in initiatives_raw:
        init_brief = format_issue_brief(init_issue)
        epics_raw = get_epics_for_initiative(init_issue["key"])
        epics = []
        activity = load_activity_cache()
        for epic_issue in epics_raw:
            epic_data = format_epic_summary(epic_issue)
            epic_data["activity"] = activity.get(epic_data["key"], {
                "shipped": [], "next": [], "blockers": [], "description": "", "comments": [],
            })
            epics.append(epic_data)
        init_brief["epics"] = epics
        initiatives.append(init_brief)
    return initiatives


def has_weekly_activity(activity: dict) -> bool:
    """Check if an epic had any activity this week (issues, comments, or description)."""
    return bool(
        activity.get("shipped")
        or activity.get("next")
        or activity.get("blockers")
        or activity.get("comments")
        or activity.get("description")
    )


# ── Market detection (for MD Update) ─────────────────────────────────

def detect_markets(epic_summary: dict) -> list[str]:
    """Detect which markets an epic applies to based on title, description, comments, and activity data."""
    from config import MARKET_KEYWORDS

    # Gather all text sources to scan
    texts = [
        epic_summary.get("summary", ""),
        epic_summary.get("description", ""),
    ]

    # Activity cache comments / experiment market
    activity = epic_summary.get("activity", {})
    if activity:
        for comment in activity.get("comments", []):
            if isinstance(comment, dict):
                texts.append(comment.get("body", ""))
            elif isinstance(comment, str):
                texts.append(comment)
        exp = activity.get("experiment", {})
        if isinstance(exp, dict) and exp.get("market"):
            texts.append(exp["market"])

    combined = " ".join(texts).lower()

    found = []
    for market, keywords in MARKET_KEYWORDS.items():
        if any(kw in combined for kw in keywords):
            found.append(market)
    return found if found else ["All Markets"]


def group_epics_by_market(epics: list[dict]) -> dict[str, list[dict]]:
    """Group a list of epics by market."""
    market_groups: dict[str, list[dict]] = {}
    for epic in epics:
        markets = detect_markets(epic)
        for m in markets:
            market_groups.setdefault(m, []).append(epic)
    return market_groups


# ── PM Directory ─────────────────────────────────────────────────

def load_pm_directory() -> dict[str, dict]:
    """Load the PM directory. Returns {pm_id: {...}} dict."""
    if not os.path.exists(PM_DIR_FILE):
        return {}
    with open(PM_DIR_FILE) as f:
        data = json.load(f)
    return data.get("pms", {})


def save_pm_directory(pms: dict[str, dict]) -> None:
    """Save PM directory back to disk."""
    with open(PM_DIR_FILE, "w") as f:
        json.dump({"pms": pms}, f, indent=2)


def get_pm_list() -> list[dict]:
    """Return sorted list of PMs with id, name, scope for UI selectors."""
    pms = load_pm_directory()
    cache = _load_cache()
    result = []
    for pm_id, info in pms.items():
        has_work = bool(info.get("key_results") or info.get("initiatives"))
        scope = _build_scope_label(info, cache)
        result.append({
            "id": pm_id,
            "name": info["name"],
            "has_work": has_work,
            "scope": scope,
        })
    result.sort(key=lambda x: x["name"])
    return result


def _build_scope_label(pm_info: dict, cache: dict) -> str:
    """Build a short OKR scope label for a PM, e.g. 'O5.KR2, O6.KR1-3'."""
    labels = []
    for kr_key in pm_info.get("key_results", []):
        item = cache.get(kr_key)
        if item:
            m = re.search(r"O\d+\.KR\d+", item.get("summary", ""))
            labels.append(m.group(0) if m else kr_key)
        else:
            labels.append(kr_key)
    if not labels:
        n = len(pm_info.get("initiatives", []))
        return f"{n} initiative(s)" if n else ""
    return ", ".join(labels)


def get_pm_scope_detail(pm_id: str) -> list[dict]:
    """Return detailed scope info for a PM: list of KRs/initiatives with names."""
    pms = load_pm_directory()
    pm = pms.get(pm_id)
    if not pm:
        return []
    cache = _load_cache()
    scope = []
    for kr_key in pm.get("key_results", []):
        item = cache.get(kr_key)
        if item:
            parent_key = item.get("parent", "")
            parent_item = cache.get(parent_key, {})
            scope.append({
                "key": kr_key,
                "summary": item.get("summary", ""),
                "type": "KR",
                "objective": parent_item.get("summary", ""),
                "objective_key": parent_key,
            })
        else:
            scope.append({"key": kr_key, "summary": kr_key, "type": "KR", "objective": "", "objective_key": ""})
    for init_key in pm.get("initiatives", []):
        item = cache.get(init_key)
        if item:
            scope.append({
                "key": init_key,
                "summary": item.get("summary", ""),
                "type": "Initiative",
                "objective": "",
                "objective_key": "",
            })
        else:
            scope.append({"key": init_key, "summary": init_key, "type": "Initiative", "objective": "", "objective_key": ""})
    return scope


def get_roster_by_okr() -> list[dict]:
    """
    Build OKR-grouped roster: each Objective with its KRs and assigned PMs.
    Returns: [{objective_key, objective_name, krs: [{key, name, pm_name, pm_id}]}]
    """
    from config import OKR_OBJECTIVES
    pms = load_pm_directory()
    cache = _load_cache()

    # Build KR→PM lookup from directory
    kr_to_pm: dict[str, list[dict]] = {}
    init_to_pm: dict[str, list[dict]] = {}
    for pm_id, info in pms.items():
        if not info.get("key_results") and not info.get("initiatives"):
            continue
        pm_entry = {"id": pm_id, "name": info["name"]}
        for kr_key in info.get("key_results", []):
            kr_to_pm.setdefault(kr_key, []).append(pm_entry)
        for init_key in info.get("initiatives", []):
            init_to_pm.setdefault(init_key, []).append(pm_entry)

    result = []
    for obj_key, obj_name in OKR_OBJECTIVES.items():
        obj_label = obj_name.replace("[Q2Y26] ", "")
        krs_raw = get_krs_for_objective(obj_key)
        krs_data = []
        for kr in krs_raw:
            kr_key = kr["key"]
            kr_name = kr["fields"]["summary"].replace("[Q2Y26] ", "")
            assigned = kr_to_pm.get(kr_key, [])

            # Also find PMs assigned at initiative level under this KR
            children = get_children(kr_key)
            init_pms = []
            for child in children:
                child_key = child["key"]
                child_pms = init_to_pm.get(child_key, [])
                if child_pms:
                    init_pms.append({
                        "key": child_key,
                        "name": child["fields"]["summary"].replace("[Q2Y26] ", ""),
                        "pms": child_pms,
                    })

            krs_data.append({
                "key": kr_key,
                "name": kr_name,
                "pms": assigned,
                "initiatives_with_pms": init_pms,
            })

        has_any_pm = any(
            kr["pms"] or kr["initiatives_with_pms"]
            for kr in krs_data
        )
        if has_any_pm or krs_data:
            result.append({
                "objective_key": obj_key,
                "objective_name": obj_label,
                "krs": krs_data,
                "has_pms": has_any_pm,
            })

    return result


def get_pm_initiatives(pm_id: str) -> list[str]:
    """
    Get all initiative keys for a PM.
    Resolves KR-level ownership by finding child initiatives from cache.
    """
    pms = load_pm_directory()
    pm = pms.get(pm_id)
    if not pm:
        return []

    initiative_keys = list(pm.get("initiatives", []))

    # Resolve KR-level ownership: find all initiatives under each KR
    for kr_key in pm.get("key_results", []):
        children = get_children(kr_key)
        for child in children:
            child_key = child["key"]
            if child_key not in initiative_keys:
                initiative_keys.append(child_key)

    return initiative_keys


def get_pm_epics(pm_id: str) -> list[dict]:
    """Get all work items under a PM's initiatives, with activity data.

    If an initiative has child epics, those are returned.
    If an initiative is a leaf node (no children), the initiative itself
    is returned as a work item so it still appears in the update.
    """
    initiative_keys = get_pm_initiatives(pm_id)
    cache = _load_cache()
    activity = load_activity_cache()
    epics = []

    for init_key in initiative_keys:
        init_item = cache.get(init_key)
        if not init_item:
            continue
        init_brief = format_issue_brief(_to_api_format(init_item))

        # Get child epics
        children = get_children(init_key)
        if children:
            for child in children:
                epic_data = format_epic_summary(child)
                epic_data["activity"] = activity.get(epic_data["key"], {
                    "shipped": [], "next": [], "blockers": [], "description": "", "comments": [],
                })
                epic_data["initiative"] = init_brief["summary"]
                epic_data["initiative_key"] = init_key
                epics.append(epic_data)
        else:
            # Leaf initiative — show the initiative itself as a work item
            epic_data = format_epic_summary(_to_api_format(init_item))
            epic_data["activity"] = activity.get(epic_data["key"], {
                "shipped": [], "next": [], "blockers": [], "description": "", "comments": [],
            })
            # Use parent KR name as the group label for leaf initiatives
            parent_key = init_item.get("parent", "")
            parent_item = cache.get(parent_key)
            if parent_item:
                epic_data["initiative"] = parent_item.get("summary", init_brief["summary"])
            else:
                epic_data["initiative"] = init_brief["summary"]
            epic_data["initiative_key"] = parent_key or init_key
            epics.append(epic_data)

    return epics


# ── Activity Cache ───────────────────────────────────────────────

def load_activity_cache() -> dict[str, dict]:
    """Load the weekly activity cache. Returns {epic_key: {shipped, next, blockers}}."""
    if not os.path.exists(ACTIVITY_CACHE_FILE):
        return {}
    with open(ACTIVITY_CACHE_FILE) as f:
        data = json.load(f)
    return data.get("epics", {})


def save_activity_cache(epics_activity: dict[str, dict], week_start: str = "") -> None:
    """Save activity cache to disk."""
    from datetime import datetime
    data = {
        "fetched_at": datetime.now().isoformat(),
        "week_start": week_start,
        "epics": epics_activity,
    }
    with open(ACTIVITY_CACHE_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_activity_cache_age() -> str | None:
    """Return the timestamp when the activity cache was last fetched."""
    if not os.path.exists(ACTIVITY_CACHE_FILE):
        return None
    with open(ACTIVITY_CACHE_FILE) as f:
        data = json.load(f)
    return data.get("fetched_at")


def classify_child_issues(children: list[dict]) -> dict:
    """
    Classify child issues into shipped/next/blockers.
    Input: list of dicts with key, summary, status, priority, url.
    """
    shipped = []
    next_up = []
    blockers = []

    for child in children:
        status = child.get("status", "").lower()
        priority = child.get("priority", "").lower()
        entry = {
            "key": child["key"],
            "summary": child["summary"],
            "status": child.get("status", ""),
            "url": child.get("url", f"https://{JIRA_SITE}/browse/{child['key']}"),
        }

        if status in ("done", "closed", "resolved"):
            shipped.append(entry)
        elif status in ("in progress", "in review", "code review", "in development"):
            next_up.append(entry)

        if priority in ("blocker", "highest") or "block" in status:
            blockers.append(entry)

    return {"shipped": shipped, "next": next_up, "blockers": blockers}
