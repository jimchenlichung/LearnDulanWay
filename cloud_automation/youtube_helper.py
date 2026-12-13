# -*- coding: utf-8 -*-
"""YouTube Data API v3 helper for cloud automations."""
import base64
import os
import pickle
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


def get_youtube_service():
    b64 = os.environ.get("YOUTUBE_TOKEN_B64", "").strip()
    if not b64:
        raise RuntimeError("Missing YOUTUBE_TOKEN_B64 environment variable")
    creds = pickle.loads(base64.b64decode(b64))
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def upload_video(video_path, title, description, tags=None):
    youtube = get_youtube_service()
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags or ["都蘭共學堂", "生活小事", "四季八里自然莊園", "阿鐘"],
            "categoryId": "27",
        },
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
    }
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    resp = youtube.videos().insert(part="snippet,status", body=body, media_body=media).execute()
    vid_id = resp["id"]
    yt_url = f"https://youtu.be/{vid_id}"
    print(f"[YOUTUBE] Uploaded: {yt_url}")
    return yt_url
