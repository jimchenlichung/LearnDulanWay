# -*- coding: utf-8 -*-
"""
雲端版 1：每日隨手記整理（台北時間 07:00）
從 Google Drive 讀取 0knowledge/每日小秘書/我的隨手記 尚未整理事項，
比對 美日整理報告/每日整理報告.md，用 Gemini API 分類並擬定回覆草稿後插寫至報告最上方。
"""
from datetime import datetime, timezone, timedelta
from gdrive_helper import (
    get_drive_service,
    find_folder_id,
    ensure_folder_id,
    list_files_in_folder,
    read_text_file,
    find_file_in_folder,
    upsert_text_file,
)
from gemini_helper import generate_text

TZ_TAIPEI = timezone(timedelta(hours=8))


def main():
    today_str = datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d")
    drive = get_drive_service()

    notes_folder = find_folder_id(drive, ["0knowledge", "每日小秘書", "我的隨手記"])
    if not notes_folder:
        raise RuntimeError("Google Drive 中找不到 0knowledge/每日小秘書/我的隨手記")

    report_folder = ensure_folder_id(drive, ["0knowledge", "每日小秘書", "美日整理報告"])
    note_files = list_files_in_folder(drive, notes_folder)
    if not note_files:
        print("[SKIP] 《我的隨手記》目前沒有檔案。")
        return

    notes_content = []
    for item in note_files:
        name = item["name"]
        if item["mimeType"] == "application/vnd.google-apps.document" or name.lower().endswith((".txt", ".md")):
            txt = read_text_file(drive, item).strip()
            if txt:
                notes_content.append(f"### 檔案：{name}\n{txt}")

    if not notes_content:
        print("[SKIP] 沒有可讀取的文字筆記內容。")
        return

    existing_report = ""
    report_item = find_file_in_folder(drive, report_folder, "每日整理報告.md")
    if report_item:
        existing_report = read_text_file(drive, report_item).strip()

    prompt = f"""你是阿鐘老師的「每日小秘書」。請嚴格依照以下規則整理筆記：
1. 比對《既有整理報告》（最近紀錄），找出《我的隨手記》中「尚未整理過」的新事項；若全部都已整理過，請只回覆「NO_NEW_ITEMS」。
2. 將尚未整理的事項分成三大類：
   - 今日必辦（使用 `- [ ] ` 核取方塊）
   - 採購清單（使用 `- [ ] ` 核取方塊）
   - 待回覆訊息（列出對象／事項，並為每則擬定簡短溫暖的「回覆草稿」）
3. 請使用繁體中文，並嚴格輸出以下 Markdown 格式（開頭為 `## {today_str} 每日整理`，結尾為 `---`）：

## {today_str} 每日整理

### 今日必辦
- [ ] ...

### 採購清單
- [ ] ...

### 待回覆訊息
- **對象／事項**：...
  - **回覆草稿**：「...」

---

【既有整理報告（節錄前 3000 字）】
{existing_report[:3000]}

【我的隨手記全部內容】
{chr(10).join(notes_content)[:12000]}
"""
    result = generate_text(prompt, temperature=0.3)
    if "NO_NEW_ITEMS" in result:
        print("[SKIP] 所有隨手記皆已整理過，今日無新增事項。")
        return

    new_report = result.strip()
    if existing_report:
        new_report = new_report + "\n\n" + existing_report

    upsert_text_file(drive, report_folder, "每日整理報告.md", new_report)
    print(f"[OK] 已更新 Google Drive《每日整理報告.md》（{today_str}）")


if __name__ == "__main__":
    main()
