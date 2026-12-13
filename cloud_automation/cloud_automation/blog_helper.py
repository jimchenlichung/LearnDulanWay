# -*- coding: utf-8 -*-
"""Cloud-compatible blog/posts.json and blog/index.html updater."""
import html
import json
import os
import re
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageOps

TZ_TAIPEI = timezone(timedelta(hours=8))
REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG_DIR = os.path.join(REPO_DIR, "blog")
IMAGES_DIR = os.path.join(BLOG_DIR, "images")
POSTS_JSON = os.path.join(BLOG_DIR, "posts.json")
INDEX_HTML = os.path.join(BLOG_DIR, "index.html")


def extract_youtube_id(url):
    if not url:
        return None
    m = re.search(
        r"(?:youtu\.be/|youtube\.com/(?:embed/|v/|watch\?v=|live/|shorts/))([A-Za-z0-9_-]{11})",
        url,
    )
    return m.group(1) if m else None


def compress_and_copy_images(image_paths, slug):
    os.makedirs(IMAGES_DIR, exist_ok=True)
    rel_paths = []
    for idx, src in enumerate(image_paths or [], start=1):
        if not src or not os.path.exists(src):
            continue
        dst_name = f"{slug}_{idx}.jpg"
        dst_path = os.path.join(IMAGES_DIR, dst_name)
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im)
            if im.mode in ("RGBA", "P", "LA"):
                im = im.convert("RGB")
            w, h = im.size
            if w > 1200:
                im = im.resize((1200, int(h * 1200 / w)), Image.Resampling.LANCZOS)
            im.save(dst_path, format="JPEG", quality=82, optimize=True)
        rel_paths.append(f"images/{dst_name}")
    return rel_paths


def render_blog_html(posts):
    cards_html = []
    for post in posts:
        pid = html.escape(post.get("id", ""))
        date_str = html.escape(post.get("date", ""))
        title_str = html.escape(post.get("title", ""))
        yt_id = post.get("youtube_id")
        yt_url = post.get("youtube_url")
        images = post.get("images", [])
        paragraphs = post.get("paragraphs", [])
        tags = post.get("tags", [])

        media_blocks = []
        if yt_id:
            media_blocks.append(f"""
            <div class="mb-6">
              <div class="relative w-full overflow-hidden rounded-2xl shadow-md border border-emerald-900/10 bg-black" style="padding-top: 56.25%;">
                <iframe class="absolute top-0 left-0 w-full h-full" src="https://www.youtube.com/embed/{html.escape(yt_id)}" title="{title_str}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe>
              </div>
              <div class="mt-2 flex items-center justify-between text-xs text-gray-500 px-1">
                <span>🎬 《生活小事》YouTube 影音故事</span>
                <a href="{html.escape(yt_url or f'https://youtu.be/{yt_id}')}" target="_blank" class="text-[#0D7377] hover:underline font-semibold">在 YouTube 開啟 ↗</a>
              </div>
            </div>""")

        if len(images) == 1:
            media_blocks.append(f"""
            <div class="mb-6 overflow-hidden rounded-2xl shadow-sm border border-gray-100 bg-[#F9F6F0]">
              <img src="{html.escape(images[0])}" alt="{title_str}" class="w-full max-h-[520px] object-cover hover:scale-[1.01] transition duration-500" loading="lazy">
            </div>""")
        elif len(images) > 1:
            imgs_grid = "\n".join(
                f'<div class="overflow-hidden rounded-2xl shadow-sm border border-gray-100 bg-[#F9F6F0]"><img src="{html.escape(s)}" alt="{title_str}" class="w-full h-64 sm:h-72 object-cover hover:scale-[1.02] transition duration-500" loading="lazy"></div>'
                for s in images
            )
            media_blocks.append(f'<div class="mb-6 grid grid-cols-1 sm:grid-cols-2 gap-4">{imgs_grid}</div>')

        paras_html = "\n".join(
            f'<p class="text-gray-700 leading-relaxed text-base sm:text-[17px] mb-4">{html.escape(p)}</p>'
            for p in paragraphs
        )
        tags_html = "\n".join(
            f'<span class="inline-block bg-[#F9F6F0] text-[#1E3F33] text-xs font-medium px-3 py-1 rounded-full border border-[#1E3F33]/15">#{html.escape(t)}</span>'
            for t in tags
        )
        search_blob = html.escape((post.get("title", "") + " " + " ".join(paragraphs) + " " + " ".join(tags)).lower())

        cards_html.append(f"""
        <!-- Article: {pid} -->
        <article id="{pid}" class="blog-card bg-white rounded-3xl shadow-md hover:shadow-xl transition duration-300 border border-gray-100 overflow-hidden p-6 sm:p-10" data-search="{search_blob}">
          <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
            <div class="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-[#1E3F33]/10 text-[#1E3F33] text-xs font-bold">
              <span>🌿 生活小事・都蘭慢活隨筆</span><span>｜</span><time datetime="{date_str}">{date_str}</time>
            </div>
            <span class="text-xs text-gray-400 font-medium">✍️ 作者：阿鐘（陳豊鍾）</span>
          </div>
          <h2 class="font-serif text-2xl sm:text-3xl font-bold text-[#1E3F33] leading-snug mb-6">
            <a href="#{pid}" class="hover:text-[#C86D51] transition">{title_str}</a>
          </h2>
          {"".join(media_blocks)}
          <div class="prose max-w-none mt-2">{paras_html}</div>
          <div class="mt-6 pt-5 border-t border-gray-100 flex flex-wrap items-center justify-between gap-4">
            <div class="flex flex-wrap gap-2">{tags_html}</div>
            <button onclick="copyArticleLink('{pid}')" class="inline-flex items-center gap-1.5 text-xs font-bold text-[#C86D51] hover:text-[#1E3F33] bg-[#F9F6F0] px-3.5 py-2 rounded-full border border-[#C86D51]/20 transition cursor-pointer">
              <i class="fa-solid fa-link"></i> 複製文章連結
            </button>
          </div>
        </article>""")

    all_cards = "\n".join(cards_html)
    # Preserve existing header/footer around <main id="blogList"> if index.html exists
    if os.path.exists(INDEX_HTML):
        with open(INDEX_HTML, "r", encoding="utf-8") as f:
            old_html = f.read()
        m = re.search(r'(<main[^>]*id=["\']blogList["\'][^>]*>)(.*?)(</main>)', old_html, flags=re.S)
        if m:
            new_html = old_html[:m.start(2)] + "\n" + all_cards + "\n" + old_html[m.end(2):]
            new_html = re.sub(r"目前共\s*\d+\s*篇", f"目前共 {len(posts)} 篇", new_html)
            with open(INDEX_HTML, "w", encoding="utf-8") as f:
                f.write(new_html)
            return
    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(f"<html><body><main id='blogList'>{all_cards}</main></body></html>")


def upsert_post(date_str, title, raw_text, image_paths=None, youtube_url=None, post_id=None, tags=None):
    posts = []
    if os.path.exists(POSTS_JSON):
        with open(POSTS_JSON, "r", encoding="utf-8") as f:
            posts = json.load(f)

    pid = post_id or f"post-{date_str}"
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", pid).strip("-")
    rel_images = compress_and_copy_images(image_paths, slug) if image_paths else []

    paragraphs = [p.strip() for p in raw_text.replace("\r\n", "\n").split("\n") if p.strip()]
    yt_id = extract_youtube_id(youtube_url)
    now_str = datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")

    post_obj = {
        "id": pid,
        "date": date_str,
        "title": title,
        "paragraphs": paragraphs,
        "images": rel_images,
        "youtube_url": youtube_url,
        "youtube_id": yt_id,
        "tags": tags or ["生活小事", "都蘭慢活", "四季八里自然莊園", "都蘭共學堂", "生活的藝術"],
        "updated_at": now_str,
    }

    posts = [p for p in posts if p.get("id") != pid]
    posts.insert(0, post_obj)

    with open(POSTS_JSON, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)

    render_blog_html(posts)
    print(f"[BLOG] Updated {pid} (total {len(posts)} posts)")
    return post_obj
