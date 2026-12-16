# -*- coding: utf-8 -*-
"""
每日上新：把新文章合并进站点并重建索引、更新基线。

用法:
    python daily_add.py <new_articles.json>

new_articles.json 为数组，每篇字段:
  media_id, kb_title, article_title, source, date, section, keywords,
  short(66-80字), short_list(列表/llms短摘要), cover(assets/images/cases/xxx.webp),
  cover_alt, share_image(assets/images/share/xxx.jpg), body(HTML)

脚本做以下事:
  1. 读 articles_all.json，把所有已有条目标记 regenerate=false
  2. 按 slug 合并新文章（新文章 regenerate=true）；slug 由 date+标题语义自拟，需全局唯一，用连字符小写英文
  3. 写回 articles_all.json
  4. 调用 publish_articles.py 的重建逻辑：生成新文章页 + 重建 articles.html/sitemap.xml/llms.txt
  5. 更新 published_baseline.json：追加新条目，last_check 设为当天
  6. 输出 upload_manifest.json（本次需上传到服务器的相对路径列表）

去重: 以 media_id 为准。调用方（自动化 agent）应先对比基线，只传真正的新文章。
"""
import os, sys, json, datetime
sys.path.insert(0, os.path.dirname(__file__))
import publish_articles as P

TOOLS = os.path.dirname(os.path.abspath(__file__))
SITE = P.SITE

ALL_JSON = os.path.join(TOOLS, "articles_all.json")
BASE_JSON = os.path.join(TOOLS, "published_baseline.json")
MANIFEST = os.path.join(TOOLS, "upload_manifest.json")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python daily_add.py <new_articles.json>")
    new = json.loads(P.read(sys.argv[1]))
    if isinstance(new, dict):
        new = new["articles"]
    if not new:
        print("no new articles; nothing to do")
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump([], f)
        return

    all_articles = json.loads(P.read(ALL_JSON))
    for a in all_articles:
        a["regenerate"] = False

    baseline = json.loads(P.read(BASE_JSON))
    existing_media = {x["media_id"] for x in baseline["published"]}

    added = []
    for n in new:
        if n["media_id"] in existing_media:
            print("skip already-published media_id:", n["media_id"])
            continue
        slug = n["slug"]
        assert slug and "/" not in slug, "invalid slug: " + slug
        entry = dict(n)
        entry["regenerate"] = True
        entry.setdefault("short_list", entry["short"][:40])
        # 覆盖同 slug 旧条目（理论上不会发生），否则插入
        all_articles = [x for x in all_articles if x["slug"] != slug]
        all_articles.append(entry)
        baseline["published"].append({
            "media_id": n["media_id"], "kb_title": n.get("kb_title", ""),
            "article_title": n["article_title"], "slug": slug, "date": n["date"],
        })
        added.append(entry)

    if not added:
        print("no genuinely new articles after media_id dedup")
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump([], f)
        return

    with open(ALL_JSON, "w", encoding="utf-8", newline="") as f:
        json.dump(all_articles, f, ensure_ascii=False, indent=1)

    baseline["last_check"] = datetime.date.today().isoformat()
    with open(BASE_JSON, "w", encoding="utf-8", newline="") as f:
        json.dump(baseline, f, ensure_ascii=False, indent=1)

    # 重建页面与索引（复用发布器函数）
    data = sorted(all_articles, key=lambda x: x["date"], reverse=True)
    for a in added:
        P.write(os.path.join(SITE, "articles", a["slug"] + ".html"),
                P.article_html(a, data))
    P.rebuild_list_page(data)
    P.rebuild_sitemap(data)
    P.rebuild_llms(data)

    manifest = ["articles.html", "sitemap.xml", "llms.txt"]
    manifest += ["articles/" + a["slug"] + ".html" for a in added]
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    print("added", len(added), "articles")
    for a in added:
        print("  -", a["date"], a["slug"])
    print("manifest:", MANIFEST)


if __name__ == "__main__":
    main()
