# -*- coding: utf-8 -*-
"""Append cloud automation execution reports to Google Drive 0knowledge/雲端自動化執行報告.md."""
import os
from datetime import datetime, timezone, timedelta
from gdrive_helper import (
    get_drive_service,
    find_folder_id,
    find_file_in_folder,
    read_text_file,
    upsert_text_file,
)

TZ_TAIPEI = timezone(timedelta(hours=8))
REPORT_FILENAME = "雲端自動化執行報告.md"


def log_execution(task_name, status, detail=""):
    """Prepend a single execution entry to 0knowledge/雲端自動化執行報告.md in Google Drive."""
    if not os.environ.get("GDRIVE_TOKEN_B64", "").strip():
        return
    try:
        drive = get_drive_service()
        root_id = find_folder_id(drive, ["0knowledge"])
        if not root_id:
            return
        now_str = datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")
        existing = ""
        item = find_file_in_folder(drive, root_id, REPORT_FILENAME)
        if item:
            existing = read_text_file(drive, item).strip()
        if not existing:
            existing = "# 雲端自動化執行報告\n\n| 時間 (台北) | 任務 | 狀態 | 摘要與連結 |\n|---|---|---|---|\n"

        lines = existing.splitlines()
        header = []
        rows = []
        for idx, line in enumerate(lines):
            if idx < 4 and (line.startswith("#") or line.startswith("|") or not line.strip()):
                header.append(line)
            else:
                rows.append(line)

        safe_detail = (detail or "-").replace("\n", " ").replace("|", "｜").strip()
        new_row = f"| {now_str} | {task_name} | {status} | {safe_detail} |"
        new_content = "\n".join(header + [new_row] + rows[:200]) + "\n"
        upsert_text_file(drive, root_id, REPORT_FILENAME, new_content)
        print(f"[REPORT] Logged to Google Drive {REPORT_FILENAME}: {task_name} ({status})")
    except Exception as e:
        print(f"[REPORT_WARN] Could not write to Google Drive report: {e}")
