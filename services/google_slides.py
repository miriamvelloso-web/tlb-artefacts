"""Google Slides service — duplicate template, fill, and update slides."""
from __future__ import annotations

from googleapiclient.discovery import build
from services.google_auth import get_credentials
from config import SLIDES_TEMPLATE_ID, SLIDES_DEST_FOLDER, SLIDE_PLACEHOLDERS


def duplicate_template(title: str, folder_id: str | None = None) -> str:
    """
    Copy the Google Slides template directly into the target folder.
    Returns the new presentation ID.
    """
    creds = get_credentials()
    drive = build("drive", "v3", credentials=creds)

    parent = folder_id or SLIDES_DEST_FOLDER
    copied = drive.files().copy(
        fileId=SLIDES_TEMPLATE_ID,
        body={"name": title, "parents": [parent]},
        supportsAllDrives=True,
    ).execute()

    return copied["id"]


def fill_placeholders(presentation_id: str, fields: dict) -> str:
    """
    Replace placeholder text in a freshly duplicated presentation.
    Returns URL to the filled presentation.
    """
    creds = get_credentials()
    slides_service = build("slides", "v1", credentials=creds)

    requests = []
    for field_key, placeholder_text in SLIDE_PLACEHOLDERS.items():
        replacement = fields.get(field_key, "")
        if replacement:
            requests.append({
                "replaceAllText": {
                    "containsText": {
                        "text": placeholder_text,
                        "matchCase": False,
                    },
                    "replaceText": replacement,
                }
            })

    if requests:
        slides_service.presentations().batchUpdate(
            presentationId=presentation_id,
            body={"requests": requests},
        ).execute()

    return f"https://docs.google.com/presentation/d/{presentation_id}/edit"


def read_slide_content(presentation_id: str) -> dict[str, str]:
    """
    Read all text from the first slide grouped by shape.
    Returns a flat dict mapping shape objectId → text content.
    """
    creds = get_credentials()
    slides_service = build("slides", "v1", credentials=creds)

    pres = slides_service.presentations().get(
        presentationId=presentation_id,
    ).execute()

    slides = pres.get("slides", [])
    if not slides:
        return {}

    content = {}
    for element in slides[0].get("pageElements", []):
        shape = element.get("shape", {})
        text_elements = shape.get("text", {}).get("textElements", [])
        text = ""
        for te in text_elements:
            run = te.get("textRun", {})
            text += run.get("content", "")
        text = text.strip()
        if text:
            content[element["objectId"]] = text

    return content


def _match_field_to_shape(shape_texts: dict[str, str], field_key: str, field_value: str) -> str | None:
    """
    Find which shape contains the content for a given field.
    Uses the placeholder labels as hints (e.g. shape containing "What?" is the problem field).
    """
    label_hints = {
        "title": None,  # title is usually the first/largest text
        "problem": "what?",
        "solution": "how?",
        "status": "status",
        "impact": "impact",
        "eppo_link": "eppo",
        "prd_link": "prd",
    }

    hint = label_hints.get(field_key)

    # For title: find the shape in the dark bar (usually the longest standalone text
    # that doesn't contain section labels)
    if field_key == "title":
        # Title is typically the shape whose text matches the presentation name
        for obj_id, text in shape_texts.items():
            # Skip shapes with labels like "What?", "How?", etc.
            lower = text.lower()
            if any(lbl in lower for lbl in ["what?", "how?", "status", "impact", "eppo", "prd", "big win", "in the works", "coming up"]):
                continue
            # Title is short-ish and doesn't contain newlines with labels
            if len(text) < 200 and "\n" not in text.strip():
                return obj_id
        return None

    if not hint:
        return None

    # Find shape where the label appears, then return the shape with content after the label
    for obj_id, text in shape_texts.items():
        if hint in text.lower():
            # This shape contains both the label and the content
            return obj_id

    return None


def update_existing_slide(presentation_id: str, new_fields: dict) -> tuple[str, list[str]]:
    """
    Update an existing slide by reading current content, diffing, and replacing.
    Returns (url, list_of_changes) where changes are human-readable descriptions.
    """
    creds = get_credentials()
    slides_service = build("slides", "v1", credentials=creds)

    # Read current presentation
    pres = slides_service.presentations().get(
        presentationId=presentation_id,
    ).execute()

    slides = pres.get("slides", [])
    if not slides:
        return f"https://docs.google.com/presentation/d/{presentation_id}/edit", []

    page = slides[0]
    page_id = page["objectId"]

    # Build shape map: objectId → full text
    shape_texts: dict[str, str] = {}
    shape_elements: dict[str, list] = {}
    for element in page.get("pageElements", []):
        shape = element.get("shape", {})
        text_elements = shape.get("text", {}).get("textElements", [])
        text = ""
        for te in text_elements:
            run = te.get("textRun", {})
            text += run.get("content", "")
        text = text.strip()
        if text:
            shape_texts[element["objectId"]] = text
            shape_elements[element["objectId"]] = text_elements

    # Map fields to shapes and detect changes
    changes = []
    requests = []

    field_labels = {
        "title": "Title",
        "problem": "What (problem)",
        "solution": "How (solution)",
        "status": "Status / Timeline",
        "impact": "Impact / Metrics",
        "eppo_link": "Eppo link",
        "prd_link": "PRD link",
    }

    for field_key, new_value in new_fields.items():
        if not new_value or field_key not in field_labels:
            continue

        shape_id = _match_field_to_shape(shape_texts, field_key, new_value)
        if not shape_id:
            continue

        current_text = shape_texts[shape_id]

        # For fields with labels (What?, How?, etc.), extract just the content part
        # The shape text looks like "What?\nActual content here"
        label_prefixes = {
            "problem": "what?",
            "solution": "how?",
            "status": "status / timeline",
            "impact": "impact",
        }

        prefix = label_prefixes.get(field_key)
        if prefix:
            lower = current_text.lower()
            idx = lower.find(prefix)
            if idx != -1:
                content_start = idx + len(prefix)
                current_content = current_text[content_start:].strip()
            else:
                current_content = current_text
        else:
            current_content = current_text

        # Compare — skip if no meaningful change
        if current_content.strip() == new_value.strip():
            continue

        # This field changed — build replacement request
        # Delete all text in shape, then insert label + new content
        changes.append(field_labels[field_key])

        if prefix:
            # Preserve the label, replace only the content
            label_text = current_text[:current_text.lower().find(prefix) + len(prefix)]
            full_new = label_text + "\n" + new_value
        else:
            full_new = new_value

        # Delete existing text and insert new
        # Get text length for deletion
        text_len = sum(
            len(te.get("textRun", {}).get("content", ""))
            for te in shape_elements[shape_id]
            if te.get("textRun")
        )

        if text_len > 1:
            requests.append({
                "deleteText": {
                    "objectId": shape_id,
                    "textRange": {
                        "type": "ALL",
                    },
                }
            })
            requests.append({
                "insertText": {
                    "objectId": shape_id,
                    "insertionIndex": 0,
                    "text": full_new,
                }
            })

    if requests:
        slides_service.presentations().batchUpdate(
            presentationId=presentation_id,
            body={"requests": requests},
        ).execute()

    url = f"https://docs.google.com/presentation/d/{presentation_id}/edit"
    return url, changes
