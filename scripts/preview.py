#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单卡本地预览：只渲染指定作品的一张卡片，产出自包含 HTML。

不 build 整站、不碰 works/、不发布；无需 fork/克隆，提交前任何时候可跑。
卡片复用 build.py 的 card_html（与线上同渲染）；封面/缩略图内嵌 data URL，
样式内联，断网可开。

用法：
    python3 scripts/preview.py <作品目录> [--out PATH]

默认输出：<作品目录父级>/<id>.preview.html（在作品目录之外，避免被提交打包）。
"""

import argparse
import base64
import importlib.util
import json
import mimetypes
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent

EXTRA_CSS = """
body { background: var(--bg); }
.preview-wrap { margin: 0 auto; max-width: 1200px; padding: 40px 28px 80px; }
.preview-title { font-size: var(--step-head); font-weight: 600; line-height: 1.08; letter-spacing: -0.035em; }
.preview-note { margin-block: 12px 32px; color: var(--muted); font-size: var(--step-body); }
"""


def load_build():
    spec = importlib.util.spec_from_file_location("showcase_build", SCRIPTS / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def data_url(path):
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    return "data:{};base64,{}".format(mime, base64.b64encode(path.read_bytes()).decode())


def main(argv=None):
    ap = argparse.ArgumentParser(description="单卡本地预览（自包含 HTML，不 build 整站、不发布）")
    ap.add_argument("work_dir", help="作品目录（目录名即 id，内含 meta.json）")
    ap.add_argument("--out", default=None, help="输出 HTML 路径；默认 <作品目录父级>/<id>.preview.html")
    args = ap.parse_args(argv)

    b = load_build()
    cfg = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    work_dir = Path(args.work_dir).expanduser().resolve()
    if not work_dir.is_dir():
        print("错误：作品目录不存在：{}".format(work_dir), file=sys.stderr)
        return 1
    wid = work_dir.name
    mp = work_dir / "meta.json"
    if not mp.is_file():
        print("错误：缺少 meta.json：{}".format(mp), file=sys.stderr)
        return 1
    try:
        meta = json.loads(mp.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print("错误：meta.json 解析失败：{}".format(e), file=sys.stderr)
        return 1
    errs, entry, thumb = b.validate_meta(meta, wid, work_dir)
    if errs:
        print("错误：meta.json 校验失败：\n  " + "\n  ".join(errs), file=sys.stderr)
        return 1

    work = {"id": wid, "dir": work_dir, "meta": meta, "entry": entry, "thumbnail": thumb, "index": 0}
    if thumb:
        size = (work_dir / thumb).stat().st_size
        if size > 300_000:
            print("提示：封面 {} 为 {:.0f}KB，建议压缩到 ≤300KB（JPG/WebP 质量约 80、1:1、800×800），见指南封面优化清单".format(thumb, size / 1024))
        media = data_url(work_dir / thumb)
    else:
        svg = b.make_cover_svg(meta["title"], 0, b.cover_identity(meta, cfg))
        media = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()
    card = b.card_html(work, media, cfg)

    css = (ROOT / "site" / "assets" / "styles.css").read_text(encoding="utf-8")
    html = (
        '<!doctype html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>卡片预览 · {}</title>\n"
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;500;600;700&amp;family=Zilla+Slab:wght@400;500;600&amp;display=swap" rel="stylesheet">\n'
        "<style>{}{}</style>\n</head>\n"
        '<body>\n<main class="preview-wrap">\n'
        '<h1 class="preview-title">作品墙 · 本地预览</h1>\n'
        '<p class="preview-note">仅本地预览，未发布。卡片与线上同渲染；合并上架后位置与配色按全站排序确定。</p>\n'
        '<div class="gallery__tiles">{}</div>\n'
        "</main>\n</body>\n</html>\n"
    ).format(b.esc(meta["title"]), css, EXTRA_CSS, card)

    out = Path(args.out).expanduser().resolve() if args.out else work_dir.parent / "{}.preview.html".format(wid)
    out.write_text(html, encoding="utf-8")
    print("预览已生成：{}".format(out))
    print("用浏览器打开（断网可开）；确认卡片样子后再继续提交。")
    return 0


if __name__ == "__main__":
    sys.exit(main())