# -*- coding: utf-8 -*-
"""LINE Messaging API helper (Broadcast + Group Push)."""
import os
import requests

LINE_CHECKIN_GROUP_ID = "C3c4b3ba801ca4dd128c5d19b018be433"


def send_line_messages(text, quick_reply=None):
    """Broadcast to Official Account followers and push to Check-in Group."""
    token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "").strip()
    if not token:
        print("[SKIP] LINE_CHANNEL_ACCESS_TOKEN not set; skipping LINE push.")
        return False

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    msg = {"type": "text", "text": text[:4900]}
    if quick_reply:
        msg["quickReply"] = quick_reply

    r_b = requests.post(
        "https://api.line.me/v2/bot/message/broadcast",
        headers=headers,
        json={"messages": [msg]},
        timeout=30,
    )
    print(f"[LINE] Broadcast status={r_b.status_code}")

    r_p = requests.post(
        "https://api.line.me/v2/bot/message/push",
        headers=headers,
        json={"to": LINE_CHECKIN_GROUP_ID, "messages": [msg]},
        timeout=30,
    )
    print(f"[LINE] Group push status={r_p.status_code}")
    return r_b.ok or r_p.ok
