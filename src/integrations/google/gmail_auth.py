from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from src.core.config import SECRET_DIR

CREDENTIALS_FILE = SECRET_DIR / "credentials.json"
TOKEN_FILE = SECRET_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]

flow = InstalledAppFlow.from_client_secrets_file(
    str(CREDENTIALS_FILE),
    SCOPES
)

creds = flow.run_local_server(port=0)

TOKEN_FILE.write_text(creds.to_json())

print("Gmail authentication successful!")
print(f"Token saved at: {TOKEN_FILE}")