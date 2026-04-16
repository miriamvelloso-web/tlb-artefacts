"""Gmail service — send experiment update emails."""
from __future__ import annotations

import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from googleapiclient.discovery import build
from services.google_auth import get_credentials
from config import GOOGLE_EMAIL, GMAIL_RECIPIENTS_MD


def send_email(
    subject: str,
    body_html: str,
    recipients: str | None = None,
) -> str:
    """
    Send an email via Gmail API.
    Returns the message ID on success.
    """
    creds = get_credentials()
    service = build("gmail", "v1", credentials=creds)

    to = recipients or GMAIL_RECIPIENTS_MD
    if not to:
        raise ValueError("No recipients configured. Set GMAIL_RECIPIENTS_MD in .env")

    msg = MIMEMultipart("alternative")
    msg["To"] = to
    msg["From"] = GOOGLE_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body_html, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    result = service.users().messages().send(
        userId="me",
        body={"raw": raw},
    ).execute()

    return result.get("id", "sent")


def preview_email(subject: str, body_html: str, recipients: str) -> dict:
    """Return email preview data for the UI."""
    return {
        "to": recipients,
        "from": GOOGLE_EMAIL,
        "subject": subject,
        "body_html": body_html,
    }
