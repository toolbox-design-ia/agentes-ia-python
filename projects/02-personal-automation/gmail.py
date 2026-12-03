"""Incremental mailbox reading with historyId (chapter 20)."""
from googleapiclient.errors import HttpError


def new_ids(service, history_id: str | None, initial_query: str, maximum: int) -> tuple[list[str], str, str]:
    """Returns (ids of new messages, current historyId, mode used)."""
    current = service.users().getProfile(userId="me").execute()["historyId"]
    if history_id:
        try:
            ids, page = [], None
            while True:
                r = service.users().history().list(userId="me", startHistoryId=history_id,
                                                   historyTypes=["messageAdded"], pageToken=page).execute()
                for h in r.get("history", []):
                    ids += [m["message"]["id"] for m in h.get("messagesAdded", [])]
                page = r.get("nextPageToken")
                if not page or len(ids) >= maximum:
                    break
            return list(dict.fromkeys(ids))[:maximum], current, "incremental"
        except HttpError as e:
            if e.resp.status != 404:  # 404: the history is no longer available; do a full read
                raise
    r = service.users().messages().list(userId="me", q=initial_query, maxResults=maximum).execute()
    return [m["id"] for m in r.get("messages", [])], current, "full"


def metadata(service, message_id: str) -> dict:
    m = service.users().messages().get(userId="me", id=message_id, format="metadata",
                                       metadataHeaders=["From", "Subject", "Date"]).execute()
    headers = {h["name"]: h["value"] for h in m["payload"].get("headers", [])}
    return {"id": message_id, "from": headers.get("From", ""), "subject": headers.get("Subject", ""),
            "date": headers.get("Date", ""), "snippet": m.get("snippet", ""),
            "labels": m.get("labelIds", [])}
