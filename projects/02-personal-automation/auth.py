"""OAuth 2.0 authorization with Google for a desktop application (chapter 20).

Needs credentials.json (an OAuth client of type "Desktop app") in this folder.
The token is stored in token.json and refreshed automatically.
"""
from pathlib import Path

READONLY = ["https://www.googleapis.com/auth/gmail.readonly"]
COMPOSE = ["https://www.googleapis.com/auth/gmail.compose"]
BASE = Path(__file__).resolve().parent


def credentials(scopes: list[str] = READONLY):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    token = BASE / "token.json"
    creds = Credentials.from_authorized_user_file(str(token), scopes) if token.exists() else None
    if creds and creds.valid and set(scopes) <= set(creds.scopes or []):
        return creds
    if creds and creds.expired and creds.refresh_token and set(scopes) <= set(creds.scopes or []):
        creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(str(BASE / "credentials.json"), scopes)
        creds = flow.run_local_server(port=0)  # opens the browser so you can grant access
    token.write_text(creds.to_json(), encoding="utf-8")
    token.chmod(0o600)
    return creds


def gmail_service(scopes: list[str] = READONLY):
    from googleapiclient.discovery import build
    return build("gmail", "v1", credentials=credentials(scopes))
