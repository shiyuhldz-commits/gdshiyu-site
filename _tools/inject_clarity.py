#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 Microsoft Clarity 追踪脚本注入所有正式页面的 </head> 前。
幂等：已含 zru5zr4pvf 的页面直接跳过。
排除：各类站点验证文件（百度 / 头条），避免污染校验内容。
同时给询价表单的输入元素加 data-clarity-mask="true"，防止会话回放录到客户姓名与手机号。
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIGNATURE = "zru5zr4pvf"

SNIPPET = """  <!-- Microsoft Clarity：页面行为分析，表单输入已遮蔽 -->
  <script type="text/javascript">
    (function(c,l,a,r,i,t,y){
      c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
      t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
      y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "zru5zr4pvf");
  </script>
"""

SKIP_FILES = {
    "ByteDanceVerify.html",
    "baidu-verify-bd.html",
    "baidu_verify_codeva-KUNbz6r6XS.html",
}

# 需要遮蔽的输入元素 id（姓名、电话、尺寸、数量、需求、类别）
MASK_IDS = ["name", "phone", "size", "qty", "message", "category"]


def all_html():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "_backup_20261208b", ".wrangler")]
        for fn in filenames:
            if fn.endswith(".html"):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def inject_head(path):
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    if SIGNATURE in html:
        return "skip"

    idx = html.rfind("</head>")
    if idx == -1:
        return "no-head"

    html = html[:idx] + SNIPPET + html[idx:]

    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(html)
    return "done"


def mask_inputs(path):
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    changed = 0
    for eid in MASK_IDS:
        pattern = re.compile(r"<(input|textarea|select)(\s[^>]*?\bid=\"" + eid + r"\"[^>]*?)>")

        def repl(m):
            tag, attrs = m.group(1), m.group(2)
            if "data-clarity-mask" in attrs:
                return m.group(0)
            return "<{}{} data-clarity-mask=\"true\">".format(tag, attrs)

        html, n = pattern.subn(repl, html, count=1)
        changed += n

    if changed:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(html)
    return changed


def main():
    files = all_html()
    done, skipped, failed = [], [], []

    for path in files:
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        if os.path.basename(path) in SKIP_FILES:
            skipped.append(rel + "  (验证文件，跳过)")
            continue
        result = inject_head(path)
        if result == "done":
            done.append(rel)
        elif result == "skip":
            skipped.append(rel + "  (已存在)")
        else:
            failed.append(rel + "  (缺少 </head>)")

    print("== 注入 Clarity ==")
    print("已注入 {} 个页面".format(len(done)))
    for r in done:
        print("  + " + r)
    if skipped:
        print("跳过 {} 个".format(len(skipped)))
        for r in skipped:
            print("  - " + r)
    if failed:
        print("失败 {} 个".format(len(failed)))
        for r in failed:
            print("  ! " + r)

    print("\n== 表单输入遮蔽 ==")
    contact = os.path.join(ROOT, "contact.html")
    if os.path.exists(contact):
        n = mask_inputs(contact)
        print("contact.html 本次新增遮蔽属性 {} 处".format(n))
        with open(contact, "r", encoding="utf-8") as f:
            html = f.read()
        print("当前含 data-clarity-mask 的元素数：{}".format(html.count('data-clarity-mask="true"')))
    else:
        print("未找到 contact.html")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
