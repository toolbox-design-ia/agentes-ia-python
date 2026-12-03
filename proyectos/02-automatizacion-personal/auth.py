"""Autorización OAuth 2.0 con Google para una aplicación de escritorio (capítulo 20).

Necesita credentials.json (cliente OAuth de tipo «Aplicación de escritorio») en esta carpeta.
El token se guarda en token.json y se renueva solo.
"""
from pathlib import Path

LECTURA = ["https://www.googleapis.com/auth/gmail.readonly"]
BORRADORES = ["https://www.googleapis.com/auth/gmail.compose"]
BASE = Path(__file__).resolve().parent


def credenciales(permisos: list[str] = LECTURA):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    token = BASE / "token.json"
    creds = Credentials.from_authorized_user_file(str(token), permisos) if token.exists() else None
    if creds and creds.valid and set(permisos) <= set(creds.scopes or []):
        return creds
    if creds and creds.expired and creds.refresh_token and set(permisos) <= set(creds.scopes or []):
        creds.refresh(Request())
    else:
        flujo = InstalledAppFlow.from_client_secrets_file(str(BASE / "credentials.json"), permisos)
        creds = flujo.run_local_server(port=0)  # abre el navegador para que des permiso
    token.write_text(creds.to_json(), encoding="utf-8")
    token.chmod(0o600)
    return creds


def servicio_gmail(permisos: list[str] = LECTURA):
    from googleapiclient.discovery import build
    return build("gmail", "v1", credentials=credenciales(permisos))
