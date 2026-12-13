# -*- coding: utf-8 -*-
"""
雲端版 2：都蘭共學堂 12 月英語共學每日 07:00 自動發布（12/01～12/30）
讀取 cloud_automation/data/december_course/ 內的 DayXX_*.md 與 YouTube 網址總表，
更新官網 dulanway.org/blog/ 並透過 LINE Messaging API 推播。
"""
import argparse
import csv
import glob
import os
import re
from datetime import datetime, timezone, timedelta
from blog_helper import upsert_post
from line_helper import send_line_messages
from report_logger import log_execution

TZ_TAIPEI = timezone(timedelta(hours=8))
DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "december_course")
YOUTUBE_CSV = os.path.join(DATA_DIR, "十二月免費課程_YouTube影片網址總表.csv")


def get_youtube_url(day_num):
    day_key = f"Day {day_num:02d}"
    if os.path.exists(YOUTUBE_CSV):
        with open(YOUTUBE_CSV, "r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row.get("天數", "").strip() == day_key:
                    url = row.get("YouTube網址", "").strip()
                    if url:
                        return url
    return ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, default=None)
    args = parser.parse_args()

    now = datetime.now(TZ_TAIPEI)
    if args.day is not None:
        day_num = args.day
    else:
        if not (now.year == 2026 and now.month == 12 and 1 <= now.day <= 30):
            print(f"[SKIP] 今日 ({now.strftime('%Y-%m-%d')}) 不在 2026-12-01 ~ 2026-12-30 課程期間。")
            return
        day_num = now.day

    matches = glob.glob(os.path.join(DATA_DIR, f"Day{day_num:02d}_*.md"))
    if not matches:
        raise FileNotFoundError(f"找不到 Day {day_num:02d} 教材")

    md_path = matches[0]
    m = re.match(r"Day\d+_(.+)\.md", os.path.basename(md_path))
    short_topic = m.group(1) if m else f"Day {day_num:02d}"
    with open(md_path, "r", encoding="utf-8") as f:
        raw_md = f.read().strip()

    lines = []
    for line in raw_md.replace("\r\n", "\n").split("\n"):
        s = line.strip()
        if not s or s == "---":
            continue
        s = re.sub(r"^#+\s*", "", s).replace("**", "").replace("*", "")
        lines.append(s)

    yt_url = get_youtube_url(day_num)
    yt_display = yt_url or "https://www.youtube.com/@LearnDulanWay"
    date_str = f"2026-12-{day_num:02d}"
    post_id = f"december-day-{day_num:02d}"
    blog_url = f"https://dulanway.org/blog/#{post_id}"
    dec_page_url = f"https://dulanway.org/december/#day-{day_num:02d}"
    blog_title = f"12月英語共學 Day {day_num:02d}｜{short_topic}（啟動大腦新迴路）"

    blog_paragraphs = [
        f"📅 課程進度：12月免費特別企劃《啟動大腦新迴路：小習慣 × AI × 快樂學英文 × 線上靜心》第 {day_num} 天（{date_str}）",
        f"📺 今日 YouTube 教學影片：{yt_display}",
        f"📘 12月免費課程 30 天完整課表與影片總覽：{dec_page_url}",
    ] + lines + [
        "🔗 返回 12 月英語共學專頁看全部 30 天課表：https://dulanway.org/december/",
        "🧘 每晚雙段式線上共學：20:30–20:55 線上英語視訊共學（輪流扮演英文老師破冰演練）｜20:55–21:20 亞特蘭提斯神聖幾何揚升靜心（LINE「打卡共學堂小習慣」群組 / 官網視訊會議室 https://dulanway.org/meet/ ）",
        "#12月英語學習線上 #啟動大腦新迴路 #小習慣 #GoogleGemini #都蘭共學堂 #阿鐘",
    ]
    upsert_post(
        date_str=date_str,
        title=blog_title,
        raw_text="\n".join(blog_paragraphs),
        youtube_url=yt_url or None,
        post_id=post_id,
        tags=["12月英語學習線上", "啟動大腦新迴路", "小習慣", "GoogleGemini", "都蘭共學堂"],
    )

    body_text = "\n\n".join(lines[1:] if len(lines) > 1 else lines)
    line_text = (
        f"🌅【12月英語學習線上｜Day {day_num:02d}（12/{day_num:02d}）早上 07:00 首播】\n"
        f"🧠 主題：{short_topic}\n\n"
        f"📺 今日 YouTube 教學影片：\n{yt_display}\n\n"
        f"🌿 今日官網部落格圖文專欄：\n{blog_url}\n\n"
        f"📘 12月課程30天總覽專頁：\n{dec_page_url}\n\n"
        f"━━━━━━━━━━━━━━\n{body_text}\n━━━━━━━━━━━━━━\n"
        f"🗣️ 今晚 20:30 線上英語共學（輪流扮演英文老師）\n"
        f"🧘 今晚 20:55 線上靜心（官網視訊室：https://dulanway.org/meet/ ）\n"
        f"👇 做完今日 10 秒微練習，請點下方「🇬🇧 學英語打卡」領取今日奧修禪卡獎勵！"
    )
    quick_reply = {
        "items": [
            {"type": "action", "action": {"type": "message", "label": "🇬🇧 學英語打卡", "text": "學英語"}},
            {"type": "action", "action": {"type": "message", "label": "🎲 隨機抽禪卡", "text": "抽禪卡"}},
            {"type": "action", "action": {"type": "message", "label": "✅ 每日打卡", "text": "打卡"}},
            {"type": "action", "action": {"type": "message", "label": "🌿 共學選單(1~6)", "text": "共學選單"}},
        ]
    }
    send_line_messages(line_text, quick_reply=quick_reply)
    log_execution("12月英語共學", "成功", f"Day {day_num:02d}｜{short_topic}｜{blog_url}")
    print(f"[OK] Day {day_num:02d} 發布完成。")


if __name__ == "__main__":
    main()
