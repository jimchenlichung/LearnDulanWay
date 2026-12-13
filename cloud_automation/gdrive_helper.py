# -*- coding: utf-8 -*-
"""Google Drive API v3 helper for cloud automations."""
import base64
import io
import os
import pickle
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaIoBaseUpload

SCOPES = ["https://www.googleapis.com/auth/drive"]


def get_drive_service():
    """Build an authenticated Google Drive v3 service from GDRIVE_TOKEN_B64 or local pickle."""
    b64 = os.environ.get("GDRIVE_TOKEN_B64", "").strip()
    if b64:
        creds = pickle.loads(base64.b64decode(b64))
    else:
        local_pickle = os.path.join(os.path.dirname(__file__), "drive_token.pickle")
        if not os.path.exists(local_pickle):
            raise RuntimeError("Missing GDRIVE_TOKEN_B64 env var and local drive_token.pickle")
        with open(local_pickle, "rb") as f:
            creds = pickle.load(f)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    return build("drive", "v3", credentials=creds)


def find_folder_id(service, path_parts, parent_id="root"):
    """Resolve a nested folder path like ['0knowledge', '每日小秘書', '我的隨手記']."""
    cur_id = parent_id
    for name in path_parts:
        q = (
            f"name = '{name}' and '{cur_id}' in parents "
            "and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        )
        res = service.files().list(q=q, fields="files(id, name)", pageSize=10).execute()
        files = res.get("files", [])
        if not files:
            return None
        cur_id = files[0]["id"]
    return cur_id


def ensure_folder_id(service, path_parts, parent_id="root"):
    """Resolve or create nested folders in Google Drive."""
    cur_id = parent_id
    for name in path_parts:
        found = find_folder_id(service, [name], parent_id=cur_id)
        if found:
            cur_id = found
        else:
            meta = {
                "name": name,
                "mimeType": "application/vnd.google-apps.folder",
                "parents": [cur_id],
            }
            created = service.files().create(body=meta, fields="id").execute()
            cur_id = created["id"]
    return cur_id


def list_files_in_folder(service, folder_id):
    """List non-folder, non-trashed files inside folder_id."""
    q = (
        f"'{folder_id}' in parents "
        "and mimeType != 'application/vnd.google-apps.folder' and trashed = false"
    )
    items = []
    page_token = None
    while True:
        res = service.files().list(
            q=q,
            fields="nextPageToken, files(id, name, mimeType, modifiedTime)",
            pageSize=100,
            pageToken=page_token,
        ).execute()
        items.extend(res.get("files", []))
        page_token = res.get("nextPageToken")
        if not page_token:
            break
    return sorted(items, key=lambda x: x["name"])


def read_text_file(service, file_item):
    """Read text from a Google Doc (exported as text/plain) or plain text/markdown file."""
    fid = file_item["id"]
    mime = file_item.get("mimeType", "")
    if mime == "application/vnd.google-apps.document":
        data = service.files().export(fileId=fid, mimeType="text/plain").execute()
    else:
        req = service.files().get_media(fileId=fid)
        buf = io.BytesIO()
        downloader = MediaIoBaseDownload(buf, req)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        data = buf.getvalue()
    return data.decode("utf-8", errors="replace").lstrip("\ufeff")


def download_binary_file(service, file_id, dst_path):
    """Download a binary file (image, audio, video) from Google Drive to dst_path."""
    req = service.files().get_media(fileId=file_id)
    with open(dst_path, "wb") as f:
        downloader = MediaIoBaseDownload(f, req)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return dst_path


def find_file_in_folder(service, folder_id, filename):
    """Find a specific file by exact name inside folder_id."""
    q = f"name = '{filename}' and '{folder_id}' in parents and trashed = false"
    res = service.files().list(q=q, fields="files(id, name, mimeType)", pageSize=5).execute()
    files = res.get("files", [])
    return files[0] if files else None


def upsert_text_file(service, folder_id, filename, content, mime_type="text/markdown"):
    """Create or overwrite a text/markdown file in Google Drive."""
    media = MediaIoBaseUpload(
        io.BytesIO(content.encode("utf-8")),
        mimetype=mime_type,
        resumable=False,
    )
    existing = find_file_in_folder(service, folder_id, filename)
    if existing:
        service.files().update(fileId=existing["id"], media_body=media).execute()
        return existing["id"]
    meta = {"name": filename, "parents": [folder_id]}
    created = service.files().create(body=meta, media_body=media, fields="id").execute()
    return created["id"]


def move_file_to_folder(service, file_id, target_folder_id):
    """Move a Drive file from its current parents into target_folder_id."""
    meta = service.files().get(fileId=file_id, fields="parents").execute()
    prev_parents = ",".join(meta.get("parents", []))
    service.files().update(
        fileId=file_id,
        addParents=target_folder_id,
        removeParents=prev_parents,
        fields="id, parents",
    ).execute()
