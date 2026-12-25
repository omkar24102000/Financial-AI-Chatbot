import base64
from pathlib import Path

import sys
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Gmail-Server")

# BASE_DIR = Path(__file__).resolve().parent
from src.core.config import SECRET_DIR

TOKEN_FILE = SECRET_DIR / "token.json"


print("Token path:", TOKEN_FILE, file=sys.stderr)
print("Token exists:", TOKEN_FILE.exists(), file=sys.stderr)


def gmail():
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    return build("gmail", "v1", credentials=creds)

@mcp.tool()
def search_emails(query: str, limit: int = 5) -> list[dict]:
    """Search emails with Gmail syntax, e.g. 'from:broker newer_than:7d'."""
    api = gmail().users().messages()
    found = api.list(userId="me", q=query, maxResults=min(limit, 10)).execute()
    emails = []
    for m in found.get("messages", []):
        msg = api.get(userId="me", id=m["id"], format="metadata",
                      metadataHeaders=["From", "Subject", "Date"]).execute()
        headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
        emails.append({**headers, "snippet": msg["snippet"]})
    return emails

@mcp.tool()
def create_draft(to: str, subject: str, body: str) -> str:
    """Save a draft email for the user to review. Does not send."""
    mail = EmailMessage()
    mail["To"], mail["Subject"] = to, subject
    mail.set_content(body)
    raw = base64.urlsafe_b64encode(mail.as_bytes()).decode()
    gmail().users().drafts().create(
        userId="me", body={"message": {"raw": raw}}).execute()
    return "Draft saved."

if __name__ == "__main__":
    mcp.run(transport="stdio")