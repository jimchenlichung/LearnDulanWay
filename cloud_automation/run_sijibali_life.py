# -*- coding: utf-8 -*-
"""
雲端版 4：四季八里自然莊園 《生活小事》每日一次自動發布 (09:00)
從 Google Drive 讀取 0knowledge/生活小事_上午發文素材，每日最多成功發布一則主題（當天檔案優先，其次前一天、前兩天及更早）：
1) 若今日（YYYY-MM-DD）已成功發布過則停止執行，避免重複發文
2) 用 Gemini API 改寫為符合《生活小事》風格的臉書／部落格文章（防吃空行 U+2800、零外部連結版供 FB/IG、結尾自然多變不重複）
3) 若有 .mp4 則上傳 YouTube「都蘭共學堂」
4) 更新官網部落格 dulanway.org/blog/
5) 壓縮圖片上傳 catbox.moe 並呼叫 ZAPIER_WEBHOOK_URL 發送 FB 粉專與 IG
6) 將該則素材歸檔至 Google Drive 已發布/YYYY-MM-DD/
"""
import os
import re
import tempfile
import requests
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageOps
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
from gemini_helper import generate_text
from blog_helper import upsert_post
from youtube_helper import upload_video
from report_logger import log_execution

TZ_TAIPEI = timezone(timedelta(hours=8))
IGNORE_NAMES = {"使用說明.txt", "已發布紀錄.md"}


def extract_topic_key(filename):
    base = os.path.splitext(filename)[0]
    base = re.sub(r"^\d{4}-\d{2}-\d{2}_?生活小事_?", "", base)
    base = re.sub(r"(_\d+|_\(\d+\)|\(\d+\)|_配圖)$", "", base).strip()
    return base


def upload_catbox(img_path):
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "P", "LA"):
            im = im.convert("RGB")
        w, h = im.size
        if w > 1600:
            im = im.resize((1600, int(h * 1600 / w)), Image.Resampling.LANCZOS)
        jpg_path = img_path + "_catbox.jpg"
        im.save(jpg_path, format="JPEG", quality=85, optimize=True)
    with open(jpg_path, "rb") as f:
        r = requests.post(
            "https://catbox.moe/user/api.php",
            data={"reqtype": "fileupload"},
            files={"fileToUpload": f},
            timeout=60,
        )
    if r.ok and r.text.strip().startswith("http"):
        return r.text.strip()
    return None


def extract_file_date(file_item):
    """從檔名開頭 YYYY-MM-DD 擷取日期，若無則改用 Google Drive modifiedTime（台北時間）。"""
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", file_item.get("name", ""))
    if m:
        return m.group(1)
    mod = file_item.get("modifiedTime", "")
    if mod:
        try:
            dt = datetime.fromisoformat(mod.replace("Z", "+00:00")).astimezone(TZ_TAIPEI)
            return dt.strftime("%Y-%m-%d")
        except Exception:
            pass
    return "0000-00-00"


def already_published_today(drive, folder_id, today_str):
    """檢查今日是否已成功發布過《生活小事》，避免同日重複執行。"""
    log_item = find_file_in_folder(drive, folder_id, "已發布紀錄.md")
    if not log_item:
        return False
    log_text = read_text_file(drive, log_item)
    return bool(re.search(rf"^\|\s*{re.escape(today_str)}\b", log_text, flags=re.MULTILINE))


def main():
    now = datetime.now(TZ_TAIPEI)
    today_str = now.strftime("%Y-%m-%d")
    drive = get_drive_service()

    folder_id = find_folder_id(drive, ["0knowledge", "生活小事_上午發文素材"])
    if not folder_id:
        raise RuntimeError("Google Drive 中找不到 0knowledge/生活小事_上午發文素材")

    if already_published_today(drive, folder_id, today_str):
        print(f"[SKIP] 今日 ({today_str}) 已成功發布過《生活小事》，依設定不再重複執行。")
        return

    files = [f for f in list_files_in_folder(drive, folder_id) if f["name"] not in IGNORE_NAMES]
    text_items = [
        f for f in files
        if f["mimeType"] == "application/vnd.google-apps.document"
        or f["name"].lower().endswith((".txt", ".md"))
    ]
    if not text_items:
        print("[SKIP] 《生活小事_上午發文素材》目前沒有待發布文字素材，本時段安靜結束。")
        return

    # 發布順序：當天（<= today_str）最優先，其次前一天、前兩天及更早（日期由新到舊），未來日期排最後
    text_items.sort(
        key=lambda f: (
            1 if extract_file_date(f) <= today_str else 0,
            extract_file_date(f),
            f.get("modifiedTime", ""),
        ),
        reverse=True,
    )
    main_item = text_items[0]
    topic_key = extract_topic_key(main_item["name"])
    raw_note = read_text_file(drive, main_item).strip()

    # 找出同主題的圖片與影片
    related_imgs = [
        f for f in files
        if f["name"].lower().endswith((".jpg", ".jpeg", ".png"))
        and (topic_key in f["name"] or extract_topic_key(f["name"]) == topic_key)
    ]
    related_mp4s = [
        f for f in files
        if f["name"].lower().endswith(".mp4")
        and (topic_key in f["name"] or extract_topic_key(f["name"]) == topic_key)
    ]

    prompt = f"""請以「阿鐘（陳豊鍾）」在台東都蘭「四季八里自然莊園」的生活哲思口吻，參考林語堂《生活的藝術》閒適、幽默、隨性且溫暖的隨筆風格，將以下素材改寫成一篇自然、有畫面感的《生活小事》短文。
規則：
1. 第一行請輸出文章標題（純文字，不要加 # 或引號，例如：大葉山欖的滿地小星星）。
2. 空一行後輸出正文，字數約 250~400 字，段落之間請用單獨一行的盲文空白字元 `⠀`（U+2800）分隔。
3. 嚴格禁止出現任何外部網址（http/https），自稱一律使用「阿鐘」，不可出現 Markdown 符號（如 ** 或 #），也不要使用生硬的心理學術語或說教口吻。
4. 結尾請務必依當篇主題與情緒自然變化，不要千篇一律或使用固定制式句型（可偶爾用一句生活餘韻、溫柔提問、幽默自嘲，或自然帶出「都蘭共學堂」／阿鐘的日常分享），最後附上 3 個貼近主題的 Hashtag。

【原始素材（檔名：{main_item['name']}）】
{raw_note[:6000]}
"""
    generated = generate_text(prompt, temperature=0.7)
    lines = [l.rstrip() for l in generated.replace("\r\n", "\n").split("\n")]
    title = lines[0].strip() if lines else topic_key
    fb_text = "\n".join(lines[1:]).strip()
    blog_text = fb_text.replace("\u2800", "")

    with tempfile.TemporaryDirectory() as tmp:
        img_paths = []
        for idx, item in enumerate(related_imgs[:4], start=1):
            dst = os.path.join(tmp, f"life_{idx}_{item['name']}")
            download_binary_file(drive, item["id"], dst)
            img_paths.append(dst)

        yt_url = None
        if related_mp4s and os.environ.get("YOUTUBE_TOKEN_B64"):
            mp4_dst = os.path.join(tmp, related_mp4s[0]["name"])
            download_binary_file(drive, related_mp4s[0]["id"], mp4_dst)
            try:
                yt_url = upload_video(
                    mp4_dst,
                    f"生活小事｜{title}｜四季八里自然莊園【都蘭共學堂】",
                    blog_text + "\n\n🌐 都蘭共學堂官網：https://dulanway.org/",
                )
            except Exception as e:
                print(f"[WARN] YouTube 上傳略過: {e}")

        post_id = f"post-{today_str}-{now.strftime('%H%M')}"
        upsert_post(
            date_str=today_str,
            title=title,
            raw_text=blog_text,
            image_paths=img_paths,
            youtube_url=yt_url,
            post_id=post_id,
        )

        # 若有設定 Zapier Webhook，送出 FB + IG 發布請求
        webhook = os.environ.get("ZAPIER_WEBHOOK_URL", "").strip()
        if webhook:
            public_img = upload_catbox(img_paths[0]) if img_paths else None
            payload = {
                "target": "fb_ig" if public_img else "fb_only",
                "title": title,
                "message": fb_text,
                "image_url": public_img or "",
                "page_id": "101888618153713",
                "ig_id": "17841467649952893",
            }
            r = requests.post(webhook, json=payload, timeout=30)
            print(f"[ZAPIER] Webhook status={r.status_code}")

    # 歸檔至 Google Drive 已發布/YYYY-MM-DD/
    archive_folder = ensure_folder_id(drive, ["已發布", today_str], parent_id=folder_id)
    upsert_text_file(drive, archive_folder, f"{today_str}_生活小事_{title}.txt", fb_text, mime_type="text/plain")
    moved = [main_item["name"]]
    move_file_to_folder(drive, main_item["id"], archive_folder)
    for item in (related_imgs[:4] + related_mp4s[:1]):
        move_file_to_folder(drive, item["id"], archive_folder)
        moved.append(item["name"])

    log_item = find_file_in_folder(drive, folder_id, "已發布紀錄.md")
    old_log = read_text_file(drive, log_item) if log_item else "| 時間 | 主題 | 歸檔檔案 | 備註 |\n|---|---|---|---|\n"
    new_row = f"| {now.strftime('%Y-%m-%d %H:%M')} | {title} | `{', '.join(moved)}` | 官網 `https://dulanway.org/blog/#{post_id}` |\n"
    upsert_text_file(drive, folder_id, "已發布紀錄.md", old_log.rstrip() + "\n" + new_row)
    log_execution("生活小事", "成功", f"{title}｜https://dulanway.org/blog/#{post_id}" + (f"｜{yt_url}" if yt_url else ""))
    print(f"[OK] 生活小事《{title}》發布與歸檔完成。")


if __name__ == "__main__":
    main()
