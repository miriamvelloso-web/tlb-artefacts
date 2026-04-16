"""Google Drive service — create folders, move files, find existing slides."""
from __future__ import annotations

from datetime import datetime
from googleapiclient.discovery import build
from services.google_auth import get_credentials
from config import MONTHLY_FOLDER_PARENT, OKR_FOLDERS


def _get_drive():
    creds = get_credentials()
    return build("drive", "v3", credentials=creds)


def _find_or_create_folder(name: str, parent_id: str) -> str:
    """Find an existing folder by name under parent, or create it."""
    drive = _get_drive()
    query = (
        f"name = '{name}' "
        f"and '{parent_id}' in parents "
        f"and mimeType = 'application/vnd.google-apps.folder' "
        f"and trashed = false"
    )
    results = drive.files().list(
        q=query, spaces="drive", fields="files(id, name)",
        supportsAllDrives=True, includeItemsFromAllDrives=True,
    ).execute()
    files = results.get("files", [])
    if files:
        return files[0]["id"]

    folder = drive.files().create(
        body={
            "name": name,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [parent_id],
        },
        fields="id", supportsAllDrives=True,
    ).execute()
    return folder["id"]


def get_or_create_monthly_folder(date: datetime | None = None) -> str:
    """
    Get or create a monthly subfolder under the parent folder.
    Folder name format: 'YYYY-MM (Month Name)'
    Returns the folder ID.
    """
    if date is None:
        date = datetime.now()
    folder_name = date.strftime("%Y-%m (%B)")
    return _find_or_create_folder(folder_name, MONTHLY_FOLDER_PARENT)


def get_or_create_okr_folder(objective_label: str, objective_key: str = "") -> str:
    """
    Get the folder for an OKR objective.
    Uses pre-existing folder mapping from config; falls back to
    creating a subfolder under the Q2Y26 parent.
    """
    if objective_key and objective_key in OKR_FOLDERS:
        return OKR_FOLDERS[objective_key]
    # Fallback: create under Q2Y26 parent
    now = datetime.now()
    quarter = f"Q{(now.month - 1) // 3 + 1}"
    folder_name = f"{quarter} {now.year} — {objective_label}"
    return _find_or_create_folder(folder_name, MONTHLY_FOLDER_PARENT)


def find_existing_slide(title: str, folder_id: str) -> str | None:
    """Find an existing presentation by exact title in a folder. Returns file ID or None."""
    drive = _get_drive()
    safe_title = title.replace("'", "\\'")
    query = (
        f"name = '{safe_title}' "
        f"and '{folder_id}' in parents "
        f"and mimeType = 'application/vnd.google-apps.presentation' "
        f"and trashed = false"
    )
    results = drive.files().list(
        q=query, spaces="drive", fields="files(id, name)",
        supportsAllDrives=True, includeItemsFromAllDrives=True,
    ).execute()
    files = results.get("files", [])
    return files[0]["id"] if files else None


def move_file_to_folder(file_id: str, folder_id: str) -> None:
    """Move a file to a different folder."""
    creds = get_credentials()
    drive = build("drive", "v3", credentials=creds)

    # Get current parents
    file = drive.files().get(
        fileId=file_id,
        fields="parents",
        supportsAllDrives=True,
    ).execute()
    current_parents = ",".join(file.get("parents", []))

    # Move
    drive.files().update(
        fileId=file_id,
        addParents=folder_id,
        removeParents=current_parents,
        fields="id, parents",
        supportsAllDrives=True,
    ).execute()
