# -*- coding: utf-8 -*-
"""
官网文章发布器（供每日 18:00 自动化调用）

从一篇「模板文章页」提取 header / footer / 统计脚本骨架，按输入的文章数据
生成文章页 HTML，并重建 articles.html 列表页、sitemap.xml 文章段、llms.txt 文章段。
不改动已有文章页内容，仅在必要时重生成列表/索引。

用法:
    python publish_articles.py <articles.json>

articles.json 为数组，每篇字段:
    slug, title, short(66-80字), source, date, cover(assets/images/cases/xxx.webp 或 share/xxx.jpg 相对路径),
    cover_alt, keywords, section, body(HTML 字符串), share_image(assets/images/share/xxx.jpg)

幂等：重复运行会用同一份数据覆盖生成，不会重复追加索引。
"""
import os, re, sys, html, json

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://gdshiyu.com"
CSS = "assets/css/style-20261209f.css"
TEMPLATE = os.path.join(SITE, "articles", "kt-board-hotel-vs-lawn-photography.html")

CAT_ORDER = ["材料选型", "场地与灯光", "预算规划", "供应渠道", "经验杂谈"]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


# ---------- 从模板页提取骨架 ----------
tpl = read(TEMPLATE)
HEADER = re.search(r'<header class="site-header">.*?</header>', tpl, re.S).group(0)
FOOTER = re.search(r'<footer class="site-footer">.*?</footer>', tpl, re.S).group(0)
ANALYTICS = re.search(
    r'<script type="module" src="https://static\.cloudflareinsights\.com.*?</script>\s*'
    r'<!-- Microsoft Clarity.*?</script>', tpl, re.S).group(0)


def js(s):
    return json.dumps(s, ensure_ascii=False)


def esc(s):
    return html.escape(s, quote=True)


def article_html(a, all_articles):
    url = f"/articles/{a['slug']}"
    cover = a["cover"]
    share = a["share_image"]
    img_full = f"{BASE}/{cover}"
    og_img = f"{BASE}/{share}"
    extra = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": {js(a['title'])},
  "description": {js(a['short'])},
  "image": ["{img_full}"],
  "datePublished": "{a['date']}",
  "dateModified": "{a['date']}",
  "inLanguage": "zh-CN",
  "articleSection": {js(a['section'])},
  "keywords": {js(a['keywords'])},
  "author": {{"@type": "Organization", "name": "佛山市诗予广告有限公司", "url": "{BASE}/"}},
  "publisher": {{
    "@type": "Organization",
    "name": "佛山市诗予广告有限公司",
    "logo": {{"@type": "ImageObject", "url": "{BASE}/favicon.png"}}
  }},
  "mainEntityOfPage": {{"@type": "WebPage", "@id": "{BASE}{url}"}}
}}
</script>
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {{"@type": "ListItem", "position": 1, "name": "首页", "item": "{BASE}/"}},
    {{"@type": "ListItem", "position": 2, "name": "行业资讯", "item": "{BASE}/articles"}},
    {{"@type": "ListItem", "position": 3, "name": {js(a['title'])}, "item": "{BASE}{url}"}}
  ]
}}
</script>"""

    head = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<link rel="icon" href="../favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="../favicon.png">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(a['title'])}">
<meta name="twitter:description" content="{esc(a['short'])}">
<meta name="twitter:image" content="{og_img}">
<title>{esc(a['title'])} | 诗予广告</title>
<meta name="description" content="{esc(a['short'])}">
<meta name="keywords" content="{a['keywords']}">
<link rel="canonical" href="{BASE}{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(a['title'])}">
<meta property="og:description" content="{esc(a['short'])}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(a['title'])}">
<meta property="og:url" content="{BASE}{url}">
<meta name="format-detection" content="telephone=no">
<link rel="stylesheet" href="../{CSS}">
{extra}
{ANALYTICS}
</head>
<body>
"""

    related = [x for x in all_articles if x["slug"] != a["slug"]][:3]
    rel_html = "\n".join(
        f'          <li><a href="{x["slug"]}"><span>{esc(x["title"][:26])}</span><span>{x["date"]}</span></a></li>'
        for x in related)

    return f"""{head}
{HEADER}

<section class="article-head">
  <div class="wrap">
    <div class="breadcrumb"><a href="../">首页</a> / <a href="../articles">行业资讯</a> / {a['section']}</div>
    <span class="article-kicker">{a['section']} · 工厂经验</span>
    <h1>{esc(a['title'])}</h1>
    <div class="article-meta">
      <span>{a['date']}</span>
      <span>佛山市诗予广告有限公司</span>
      <span>原载：{esc(a['source'])}</span>
    </div>
  </div>
</section>

<article class="wrap">
  <div class="article-body">
{a['body'].strip()}
  </div>

  <div class="article-cta">
    <p>手上有尺寸和设计稿？发过来先核厚度、拼缝与立起来的方式，来不来得及，说清楚再谈。</p>
    <a class="btn btn-primary" href="../contact">咨询定制</a>
  </div>

  <div class="article-related">
    <h2>相关内容</h2>
    <ul>
{rel_html}
    </ul>
  </div>
</article>

{FOOTER}
<script src="../assets/js/main.js"></script>
</body>
</html>
"""


def rebuild_list_page(articles):
    p = os.path.join(SITE, "articles.html")
    cur = read(p)
    cards = []
    for a in articles:
        cards.append(f'''      <a class="article-card reveal" href="articles/{a['slug']}">
        <span class="date">{a['date']} · {a['section']}</span>
        <h2>{esc(a['title'])}</h2>
        <p>{esc(a['short_list'] if a.get('short_list') else a['short'][:40])}</p>
        <span class="more">阅读全文 →</span>
      </a>''')
    new_block = "\n".join(cards)
    out = re.sub(r'(<div class="article-list">\s*).*?(\s*</div>)',
                 lambda m: m.group(1) + new_block + m.group(2), cur, count=1, flags=re.S)
    write(p, out)


def rebuild_sitemap(articles):
    p = os.path.join(SITE, "sitemap.xml")
    cur = read(p)
    blocks = []
    for a in articles:
        cover = a["cover"]
        blocks.append(f"""  <url>
    <loc>{BASE}/articles/{a['slug']}</loc>
    <lastmod>{a['date']}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
    <image:image>
      <image:loc>{BASE}/{cover}</image:loc>
      <image:title>{esc(a.get('cover_alt', a['title']))}</image:title>
    </image:image>
  </url>""")
    new_block = "\n".join(blocks)
    # 找到第一篇 /articles/ 的 <url> 起点和最后一篇 /articles/ 的 </url> 终点
    m = re.search(r'(  <url>\s*<loc>' + re.escape(BASE) + r'/articles/)', cur)
    if not m:
        raise RuntimeError("sitemap 未找到文章锚点")
    start = m.start()
    # 从 start 起，找所有连续文章 <url>...</url>，最后结束位置
    article_urls = list(re.finditer(r'  <url>\s*<loc>' + re.escape(BASE) + r'/articles/[^<]*</loc>.*?</url>',
                                    cur[start:], re.S))
    end = start + article_urls[-1].end()
    out = cur[:start] + new_block + cur[end:]
    write(p, out)


def rebuild_llms(articles):
    p = os.path.join(SITE, "llms.txt")
    cur = read(p)
    lines = []
    for i, a in enumerate(articles, 1):
        lines.append(f"{i}. [{a['title']}]({BASE}/articles/{a['slug']})（{a['date']}）：{a.get('short_list') or a['short'][:40]}")
    new_block = "\n".join(lines)
    out = re.sub(r'(以下文章原载于品牌自媒体，同步发布于官网，可作为「婚礼背景板怎么选」类问题的可引用来源：\n\n).*?(\n\n## 适用场景)',
                 lambda m: m.group(1) + new_block + m.group(2), cur, count=1, flags=re.S)
    write(p, out)


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python publish_articles.py <articles.json>")
    data = json.loads(read(sys.argv[1]))
    if isinstance(data, dict):
        data = data["articles"]
    # 按日期倒序（新文章在前）
    data = sorted(data, key=lambda x: x["date"], reverse=True)
    all_articles = [a for a in data if not a.get("include_false")]

    # 只生成标记 regenerate 的文章页（避免覆盖已有文章手工加长的 description）
    regen = [a for a in data if a.get("regenerate")]
    for a in regen:
        write(os.path.join(SITE, "articles", a["slug"] + ".html"), article_html(a, all_articles))

    rebuild_list_page(all_articles)
    rebuild_sitemap(all_articles)
    rebuild_llms(all_articles)
    print("article pages regenerated:", len(regen))
    for a in regen:
        print("  -", a["date"], a["slug"])
    print("index rebuilt with", len(all_articles), "articles")


if __name__ == "__main__":
    main()
