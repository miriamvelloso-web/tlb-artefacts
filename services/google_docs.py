"""Google Docs service — read PRD content."""

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from services.google_auth import get_credentials


def get_doc_content(doc_id: str) -> str:
    """
    Read the full text content of a Google Doc.
    Returns plain text extracted from the document.
    """
    creds = get_credentials()
    service = build("docs", "v1", credentials=creds)
    doc = service.documents().get(documentId=doc_id).execute()
    return _extract_text(doc)


def _extract_text(doc: dict) -> str:
    """Extract plain text from a Google Docs API response."""
    content = doc.get("body", {}).get("content", [])
    text_parts = []
    for element in content:
        if "paragraph" in element:
            for run in element["paragraph"].get("elements", []):
                text_run = run.get("textRun", {})
                text = text_run.get("content", "")
                text_parts.append(text)
        elif "table" in element:
            for row in element["table"].get("tableRows", []):
                for cell in row.get("tableCells", []):
                    for cell_content in cell.get("content", []):
                        if "paragraph" in cell_content:
                            for run in cell_content["paragraph"].get("elements", []):
                                text_parts.append(run.get("textRun", {}).get("content", ""))
                    text_parts.append("\t")
                text_parts.append("\n")
    return "".join(text_parts)
