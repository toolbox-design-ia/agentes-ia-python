"""Lectura incremental del buzón con historyId (capítulo 20)."""
from googleapiclient.errors import HttpError


def ids_nuevos(servicio, history_id: str | None, consulta_inicial: str, maximo: int) -> tuple[list[str], str, str]:
    """Devuelve (ids de mensajes nuevos, historyId actual, modo usado)."""
    actual = servicio.users().getProfile(userId="me").execute()["historyId"]
    if history_id:
        try:
            ids, pagina = [], None
            while True:
                r = servicio.users().history().list(userId="me", startHistoryId=history_id,
                                                    historyTypes=["messageAdded"], pageToken=pagina).execute()
                for h in r.get("history", []):
                    ids += [m["message"]["id"] for m in h.get("messagesAdded", [])]
                pagina = r.get("nextPageToken")
                if not pagina or len(ids) >= maximo:
                    break
            return list(dict.fromkeys(ids))[:maximo], actual, "incremental"
        except HttpError as e:
            if e.resp.status != 404:  # 404: el historial ya no está disponible; se hace lectura completa
                raise
    r = servicio.users().messages().list(userId="me", q=consulta_inicial, maxResults=maximo).execute()
    return [m["id"] for m in r.get("messages", [])], actual, "completa"


def metadatos(servicio, id_mensaje: str) -> dict:
    m = servicio.users().messages().get(userId="me", id=id_mensaje, format="metadata",
                                        metadataHeaders=["From", "Subject", "Date"]).execute()
    cabeceras = {h["name"]: h["value"] for h in m["payload"].get("headers", [])}
    return {"id": id_mensaje, "de": cabeceras.get("From", ""), "asunto": cabeceras.get("Subject", ""),
            "fecha": cabeceras.get("Date", ""), "extracto": m.get("snippet", ""),
            "etiquetas": m.get("labelIds", [])}
