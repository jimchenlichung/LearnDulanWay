# -*- coding: utf-8 -*-
"""
雲端版 5：四季八里自然莊園 每日 19:00 臉書自動發布（2026-12-24 ~ 2026-12-30）
讀取 cloud_automation/data/december_fb/DayXX_臉書貼文.txt，
透過 ZAPIER_WEBHOOK_URL 發送至 Long Stay-四季八里自然莊園 Facebook 粉專。
"""
import argparse
import os
import requests
from datetime import datetime, timezone, timedelta
from report_logger import log_execution

TZ_TAIPEI = timezone(timedelta(hours=8))
FB_DIR = os.path.join(os.path.dirname(__file__), "data", "december_fb")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, default=None)
    args = parser.parse_args()

    now = datetime.now(TZ_TAIPEI)
    if args.day is not None:
        day_num = args.day
    else:
        if not (now.year == 2026 and now.month == 12 and 24 <= now.day <= 30):
            print(f"[SKIP] 今日 ({now.strftime('%Y-%m-%d')}) 不在 12/24 ~ 12/30 補齊排程範圍內。")
            return
        day_num = now.day

    txt_path = os.path.join(FB_DIR, f"Day{day_num:02d}_臉書貼文.txt")
    if not os.path.exists(txt_path):
        raise FileNotFoundError(f"找不到 {txt_path}")

    with open(txt_path, "r", encoding="utf-8") as f:
        message = f.read().strip()

    webhook = os.environ.get("ZAPIER_WEBHOOK_URL", "").strip()
    if not webhook:
        raise RuntimeError("Missing ZAPIER_WEBHOOK_URL environment variable")

    payload = {
        "target": "fb_only",
        "title": f"12月英語共學 Day {day_num:02d}",
        "message": message,
        "image_url": "",
        "page_id": "101888618153713",
    }
    r = requests.post(webhook, json=payload, timeout=30)
    r.raise_for_status()
    log_execution("四季八里臉書發文", "成功", f"12月英語共學 Day {day_num:02d}")
    print(f"[OK] 已透過 Zapier 發布 Day {day_num:02d} 臉書貼文 (status={r.status_code})")


if __name__ == "__main__":
    main()
