# -*- coding: utf-8 -*-
"""合并已有 7 篇 + 新增 5 篇，输出 articles_all.json 供 publish_articles.py 使用。"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)) + "/../_build_backup/_tools")
from _new_articles_body import BODIES
from articles_data import ARTICLES as OLD

# 旧 7 篇的分类（与原 build_articles.py 一致）
OLD_CAT = {
 "kt-board-snow-pvc-acrylic-material-guide": "材料选型",
 "kt-board-hotel-vs-lawn-photography": "场地与灯光",
 "wedding-kt-board-matte-or-gloss-quick": "场地与灯光",
 "kt-board-matte-gloss-hotel-vs-lawn": "场地与灯光",
 "1000-yuan-10-table-wedding-kt-board-plan": "预算规划",
 "taobao-vs-foshan-factory-wedding-kt-board": "供应渠道",
 "3m-wedding-backdrop-planner-vs-factory": "预算规划",
}
# 旧 7 篇的分享图映射
OLD_SHARE = {
 "kt-board-snow-pvc-acrylic-material-guide": "assets/images/share/art-material.jpg",
 "kt-board-hotel-vs-lawn-photography": "assets/images/share/art-venue.jpg",
 "wedding-kt-board-matte-or-gloss-quick": "assets/images/share/art-matte.jpg",
 "kt-board-matte-gloss-hotel-vs-lawn": "assets/images/share/art-glare.jpg",
 "1000-yuan-10-table-wedding-kt-board-plan": "assets/images/share/art-budget.jpg",
 "taobao-vs-foshan-factory-wedding-kt-board": "assets/images/share/art-taobao.jpg",
 "3m-wedding-backdrop-planner-vs-factory": "assets/images/share/art-3m.jpg",
}

all_articles = []
for a in OLD:
    slug = a["slug"]
    all_articles.append({
        "slug": slug, "title": a["title"], "short": a["short"],
        "short_list": a["short"], "source": a["source"], "date": a["date"],
        "cover": "assets/images/cases/" + a["cover"], "cover_alt": a.get("cover_alt", ""),
        "keywords": a["keywords"], "section": OLD_CAT[slug],
        "share_image": OLD_SHARE[slug], "body": a["body"], "regenerate": False,
    })

NEW = [
 {"slug": "kt-board-lawn-wedding-outdoor-3days",
  "title": "草坪婚礼摆三天，KT 板背景板扛不扛得住",
  "short": "草坪婚礼连摆三天，KT 板能不能扛住？从日晒、露水、配重到拼缝打样，讲清户外多天布置的材料取舍和加固做法。",
  "short_list": "户外三天，KT 板扛不扛得住？晒、潮、配重、拼缝，逐项说清。",
  "source": "企鹅号 · 2026-12-15", "date": "2026-12-15",
  "cover": "assets/images/cases/outdoor-white-green-wedding-backdrop.webp",
  "cover_alt": "户外白绿配色婚礼背景板实拍，草坪场地布置",
  "keywords": "草坪婚礼,KT 板,雪弗板,户外背景板,婚礼布置,佛山 KT 板工厂",
  "section": "场地与灯光", "share_image": "assets/images/share/art-venue.jpg"},
 {"slug": "meichen-factory-vs-event-company",
  "title": "美陈物料找工厂还是活动公司？三水这行十几年，说说里头的门道",
  "short": "美陈物料找工厂还是活动公司？从报价范围、设计搭建到现场兜底讲清两者分工，附拼缝、厚度、覆膜、颜色的下单要点。",
  "short_list": "美陈找工厂还是活动公司？报价范围与分工讲清楚。",
  "source": "B 站 · 2026-12-14", "date": "2026-12-14",
  "cover": "assets/images/cases/golden-birthday-backdrop.webp",
  "cover_alt": "金色企业年会美陈背景板实拍",
  "keywords": "美陈物料,活动公司,工厂直供,婚礼背景板,KT 板定制,佛山工厂",
  "section": "供应渠道", "share_image": "assets/images/share/art-taobao.jpg"},
 {"slug": "how-to-choose-kt-board-factory",
  "title": "做婚礼背景板的说几句，KT 板厂家到底怎么挑",
  "short": "KT 板厂家怎么挑？婚礼背景板工厂从厚度高度、拼缝位置、覆膜选择到报价包含项，讲清下单前该问的几件事。",
  "short_list": "KT 板厂家怎么挑？厚度、拼缝、覆膜、报价四件事。",
  "source": "百度贴吧 · 2026-12-12", "date": "2026-12-12",
  "cover": "assets/images/cases/blue-wedding-backdrop-1.webp",
  "cover_alt": "蓝色婚礼背景板实拍，KT 板定制打印效果",
  "keywords": "KT 板厂家,婚礼背景板,KT 板定制,雪弗板,佛山工厂,背景板报价",
  "section": "供应渠道", "share_image": "assets/images/share/art-material.jpg"},
 {"slug": "wedding-backdrop-pitfalls-ordering",
  "title": "婚礼背景板翻车，都在下单那几步",
  "short": "婚礼背景板翻车，问题多出在下单那几步：厚度与高度不配套、尺寸没按场地、膜和颜色没提前说，附迎宾牌预算分法。",
  "short_list": "背景板翻车都在下单那几步：厚度、尺寸、膜与颜色。",
  "source": "抖音 · 2026-12-11", "date": "2026-12-11",
  "cover": "assets/images/cases/white-wedding-backdrop-1.webp",
  "cover_alt": "白色婚礼背景板实拍，签到迎宾区布置",
  "keywords": "婚礼背景板,KT 板,雪弗板,迎宾牌,拼缝,佛山 KT 板工厂",
  "section": "材料选型", "share_image": "assets/images/share/art-budget.jpg"},
 {"slug": "children-party-proposal-annual-budget",
  "title": "儿童派对、求婚、年会：三种背景板的钱该往哪花",
  "short": "儿童派对、求婚、年会三种背景板，钱该往哪花？按用途拆解各自该压预算的地方和能省的项目，附选材与报价避坑经验。",
  "short_list": "儿童派对、求婚、年会，三种场子的钱往哪压。",
  "source": "知乎 · 2026-12-10", "date": "2026-12-10",
  "cover": "assets/images/cases/green-floral-wedding-backdrop.webp",
  "cover_alt": "绿白花艺背景板实拍，可用于派对与求婚布置",
  "keywords": "儿童派对背景板,求婚背景板,年会背景板,背景板预算,KT 板报价,佛山工厂",
  "section": "预算规划", "share_image": "assets/images/share/art-budget.jpg"},
]

for n in NEW:
    n["body"] = BODIES[n["slug"]]
    n["regenerate"] = True
    all_articles.append(n)

out = os.path.join(os.path.dirname(__file__), "articles_all.json")
with open(out, "w", encoding="utf-8", newline="") as f:
    json.dump(all_articles, f, ensure_ascii=False, indent=1)
print("wrote", out, len(all_articles), "articles")
