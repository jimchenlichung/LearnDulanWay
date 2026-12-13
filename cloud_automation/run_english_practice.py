# -*- coding: utf-8 -*-
"""
雲端版 3：都蘭共學堂 每日 07:00 英文寫作／英文練習自動發布
從 Google Drive 讀取 0knowledge/英文寫作_發文素材，發布至官網 dulanway.org/blog/ 與 LINE，
並將已發布檔案移入 Google Drive 的 已發布/YYYY-MM-DD/。
"""
import os
import re
import tempfile
from datetime import datetime, timezone, timedelta
from gdrive_helper import (
    get_drive_service,
    find_folder_id,
    ensure_folder_id,
    list_files_in_folder,
    read_text_file,
    download_binary_file,
    find_file_in_folder,
    upsert_text_file,
    move_file_to_folder,
)
from blog_helper import upsert_post
from line_helper import send_line_messages
from youtube_helper import upload_video
from report_logger import log_execution

TZ_TAIPEI = timezone(timedelta(hours=8))
IGNORE_NAMES = {
    "使用說明.txt",
    "已發布紀錄.md",
    "publish_english_practice.py",
    "auto_filter_non_english.py",
}


def is_english_item(filename):
    low = filename.lower()
    if low.endswith((".py", ".bat", ".ps1")):
        return False
    if filename in IGNORE_NAMES:
        return False
    return True


def main():
    now = datetime.now(TZ_TAIPEI)
    today_str = now.strftime("%Y-%m-%d")
    drive = get_drive_service()

    folder_id = find_folder_id(drive, ["0knowledge", "英文寫作_發文素材"])
    if not folder_id:
        raise RuntimeError("Google Drive 中找不到 0knowledge/英文寫作_發文素材")

    files = [f for f in list_files_in_folder(drive, folder_id) if is_english_item(f["name"])]
    text_items = [
        f for f in files
        if f["mimeType"] == "application/vnd.google-apps.document"
        or f["name"].lower().endswith((".txt", ".md"))
    ]
    img_items = [f for f in files if f["name"].lower().endswith((".jpg", ".jpeg", ".png"))]
    mp4_items = [f for f in files if f["name"].lower().endswith(".mp4")]

    if not text_items and not img_items and not mp4_items:
        print("[SKIP] 《英文寫作_發文素材》目前沒有待發布新素材。")
        return

    title = f"{today_str} 每日英文寫作與練習"
    if text_items:
        main_item = text_items[0]
        raw_text = read_text_file(drive, main_item).strip()
        base = os.path.splitext(main_item["name"])[0]
        base = re.sub(r"^\d{4}-\d{2}-\d{2}_?(英文寫作_?|英文練習_?|英語練習_?)?", "", base).strip()
        if base:
            title = base
    else:
        raw_text = f"🇬🇧 【都蘭共學堂｜每日英文寫作：{title}】\n大家早安，我是阿鐘！今天一起來透過英文寫作與微練習啟動大腦新迴路！"

    if "dulanway.org/december" not in raw_text:
        raw_text += (
            "\n\n📘 12月英語共學課表與講義：https://dulanway.org/december/"
            "\n💬 70歲學英文・免費會話練習 App：https://dulanway.org/English/"
            "\n🌐 都蘭共學堂官方網站：https://dulanway.org/"
        )

    with tempfile.TemporaryDirectory() as tmp:
        img_paths = []
        for idx, item in enumerate(img_items[:4], start=1):
            dst = os.path.join(tmp, f"img_{idx}_{item['name']}")
            download_binary_file(drive, item["id"], dst)
            img_paths.append(dst)

        yt_url = None
        if mp4_items and os.environ.get("YOUTUBE_TOKEN_B64"):
            mp4_dst = os.path.join(tmp, mp4_items[0]["name"])
            download_binary_file(drive, mp4_items[0]["id"], mp4_dst)
            try:
                yt_url = upload_video(
                    mp4_dst,
                    f"英文練習｜{title}｜啟動大腦新迴路【都蘭共學堂】",
                    raw_text,
                    tags=["都蘭共學堂", "英文練習", "啟動大腦新迴路", "阿鐘"],
                )
            except Exception as e:
                print(f"[WARN] YouTube 上傳略過: {e}")

        post_id = f"post-{today_str}-en-{now.strftime('%H%M')}"
        upsert_post(
            date_str=today_str,
            title=f"英文練習｜{title}",
            raw_text=raw_text,
            image_paths=img_paths,
            youtube_url=yt_url,
            post_id=post_id,
            tags=["英文練習", "啟動大腦新迴路", "都蘭共學堂", "阿鐘"],
        )

    blog_url = f"https://dulanway.org/blog/#{post_id}"
    line_msg = f"🇬🇧【英文練習｜{title}】\n\n{raw_text}\n\n🌿 官網部落格：\n{blog_url}"
    if yt_url:
        line_msg += f"\n📺 YouTube：\n{yt_url}"
    send_line_messages(line_msg)

    archive_folder = ensure_folder_id(drive, ["已發布", today_str], parent_id=folder_id)
    moved = []
    for item in (text_items[:1] + img_items[:4] + mp4_items[:1]):
        move_file_to_folder(drive, item["id"], archive_folder)
        moved.append(item["name"])

    log_item = find_file_in_folder(drive, folder_id, "已發布紀錄.md")
    old_log = read_text_file(drive, log_item) if log_item else "| 時間 | 主題 | 歸檔檔案 | 發布狀態 |\n|---|---|---|---|\n"
    new_row = f"| {now.strftime('%Y-%m-%d %H:%M')} | 英文練習｜{title} | `{', '.join(moved)}` | 官網 `{blog_url}` |\n"
    upsert_text_file(drive, folder_id, "已發布紀錄.md", old_log.rstrip() + "\n" + new_row)
    log_execution("英文寫作／練習", "成功", f"{title}｜{blog_url}" + (f"｜{yt_url}" if yt_url else ""))
    print(f"[OK] 已發布英文練習《{title}》並歸檔 {len(moved)} 個檔案。")


if __name__ == "__main__":
    main()
