"""Google OAuth2 authentication helper."""
from __future__ import annotations

import os
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from config import GOOGLE_CREDENTIALS_FILE, GOOGLE_EMAIL

SCOPES = [
    "https://www.googleapis.com/auth/documents.readonly",
    "https://www.googleapis.com/auth/presentations",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/gmail.send",
]
TOKEN_FILE = "token.json"

# MCP credential path — reuse existing Google Workspace MCP tokens
MCP_CRED_FILE = os.path.expanduser(
    f"~/.google_workspace_mcp/credentials/{GOOGLE_EMAIL}.json"
)


def get_credentials() -> Credentials:
    """
    Get valid Google OAuth2 credentials.
    Priority: token.json → MCP credentials → OAuth flow.
    """
    creds = None

    # 1. Try cached token
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    # 2. Try MCP credentials (already authenticated via Google Workspace MCP)
    if (not creds or not creds.valid) and os.path.exists(MCP_CRED_FILE):
        creds = _load_mcp_credentials()

    # 3. Refresh if expired
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    # 4. Fallback: run OAuth flow
    if not creds or not creds.valid:
        if not os.path.exists(GOOGLE_CREDENTIALS_FILE):
            raise FileNotFoundError(
                f"No Google credentials found.\n"
                f"Checked: {TOKEN_FILE}, {MCP_CRED_FILE}, {GOOGLE_CREDENTIALS_FILE}"
            )
        from google_auth_oauthlib.flow import InstalledAppFlow
        flow = InstalledAppFlow.from_client_secrets_file(
            GOOGLE_CREDENTIALS_FILE, SCOPES
        )
        creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return creds


def _load_mcp_credentials() -> Credentials | None:
    """Load credentials from the Google Workspace MCP token file."""
    try:
        with open(MCP_CRED_FILE) as f:
            data = json.load(f)
        return Credentials(
            token=data.get("token"),
            refresh_token=data.get("refresh_token"),
            token_uri=data.get("token_uri", "https://oauth2.googleapis.com/token"),
            client_id=data.get("client_id"),
            client_secret=data.get("client_secret"),
            scopes=data.get("scopes"),
        )
    except Exception:
        return None
