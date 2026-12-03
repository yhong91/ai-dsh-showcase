#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ai-dsh-showcase 静态画廊构建脚本。

仅 Python 标准库，兼容 3.9+。接口契约见 docs/CONTRACT.md。

用法：
    python3 scripts/build.py [--out DIR] [--template PATH] [--strict]

流程：读 config → 扫描校验 works/ → 清空重建输出目录 → 复制站点资源与
档案照片 → 按类型处理作品（html 复制 / file 复制并生成 view.html /
link 不复制）→ 写 works.json → 渲染 index 模板 → 打印统计。
consent != true 或 draft == true 的作品跳过并提示；校验失败非零退出。
--strict（PR CI 用）：上述跳过改为校验错误，非零退出；默认行为不变。
"""

import argparse
import html
import json
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parent.parent

LEVELS = ("undergrad", "grad")
TYPES = ("html", "file", "link")
REQUIRED = ("title", "authors", "level", "type", "date", "summary", "consent")
ID_RE = re.compile(r"^[a-z0-9-]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLOT_RE = re.compile(r"\{\{[A-Z_]+\}\}")

# 四组（背景, 文字）配色，按发布序号轮换；与卡片 data-pair 配色一致。
PAIRS = (
    ("#333231", "#eeecea"),
    ("#cdc3b6", "#333231"),
    ("#5c6b54", "#ffffff"),
    ("#e4e1dd", "#333231"),
)
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif", ".bmp"}
FONT_STACK = "'Zilla Slab','Noto Serif SC','Songti SC','SimSun',serif"

CALL_CARD = """<article class="tile tile--call" data-level="all" data-type="call">
  <div class="tile__call">
    <div class="tile__call-text">
      <p class="tile__call-title">下一件作品是你的</p>
      <p>用 DSH 完成作业后，按提交指南打包发给老师。审核与同意之后，它会署名挂在这里。</p>
      <a class="tile__call-link" href="#how">看提交指南</a>
    </div>
    <img class="tile__call-img" src="assets/img/electronic-module-powers-samas-punched-card-computer.jpg" alt="Powers-Samas 穿孔卡片计算机的电子模块，1960 年代" width="1936" height="1283" loading="lazy">
  </div>
</article>"""


def esc(value):
    """HTML 文本/属性转义。"""
    return html.escape(str(value), quote=True)


def safe_rel(path_str, workdir):
    """校验目录内相对路径；合法返回 posix 形式，否则 None。"""
    if not isinstance(path_str, str) or not path_str:
        return None
    p = Path(path_str)
    if p.is_absolute() or ".." in p.parts:
        return None
    try:
        resolved = (workdir / p).resolve()
        if not resolved.is_relative_to(workdir.resolve()):
            return None
    except (OSError, ValueError):
        return None
    return p.as_posix()


def should_skip(meta):
    """draft/consent 跳过判断；返回原因字符串或 None。"""
    if meta.get("draft") is True:
        return "draft=true（草稿，不发布）"
    if "consent" in meta and meta["consent"] is not True:
        return "consent 不为 true（未获同意，不发布）"
    return None


def validate_meta(meta, wid, workdir):
    """校验一份 meta.json。返回 (错误列表, 规范化 entry, 规范化 thumbnail)。"""
    errs = []

    def bad(msg):
        errs.append("works/{}: {}".format(wid, msg))

    for key in REQUIRED:
        if key not in meta:
            bad("缺少必填字段 {}".format(key))

    if "title" in meta and (not isinstance(meta["title"], str) or not meta["title"].strip()):
        bad("title 须为非空字符串")
    if "authors" in meta:
        a = meta["authors"]
        if not isinstance(a, list) or not a or not all(isinstance(x, str) and x.strip() for x in a):
            bad("authors 须为非空字符串数组（仅姓名）")
    if "level" in meta and meta["level"] not in LEVELS:
        bad("level 须为 undergrad 或 grad")
    if "type" in meta and meta["type"] not in TYPES:
        bad("type 须为 html、file 或 link")
    if "date" in meta:
        d = meta["date"]
        ok = isinstance(d, str) and DATE_RE.match(d)
        if ok:
            try:
                datetime.strptime(d, "%Y-%m-%d")
            except ValueError:
                ok = False
        if not ok:
            bad("date 须为合法的 YYYY-MM-DD")
    if "summary" in meta:
        s = meta["summary"]
        if not isinstance(s, str) or len(s) > 60:
            bad("summary 须为不超过 60 字的字符串")
    if "consent" in meta and not isinstance(meta["consent"], bool):
        bad("consent 须为布尔值")
    if "tags" in meta:
        t = meta["tags"]
        if not isinstance(t, list) or not all(isinstance(x, str) for x in t):
            bad("tags 须为字符串数组")
    if "links" in meta:
        lk = meta["links"]
        ok = isinstance(lk, list) and len(lk) <= 3
        if ok:
            for x in lk:
                if not isinstance(x, dict):
                    ok = False
                    break
                u = x.get("url")
                p = urlparse(u) if isinstance(u, str) else None
                if not (isinstance(x.get("label"), str) and x["label"].strip()
                        and p and p.scheme in ("http", "https") and p.netloc):
                    ok = False
                    break
        if not ok:
            bad("links 须为不超过 3 项的 {label, url(http(s))} 数组")
    for flag in ("draft", "demo"):
        if flag in meta and not isinstance(meta[flag], bool):
            bad("{} 须为布尔值".format(flag))

    wtype = meta.get("type")
    entry = meta.get("entry")
    thumb = meta.get("thumbnail")

    if wtype in ("html", "file"):
        if wtype == "html" and entry is None:
            entry = "index.html"
        if not isinstance(entry, str) or not entry:
            bad("{} 型必须提供目录内的 entry 文件".format(wtype))
            entry = None
        else:
            rel = safe_rel(entry, workdir)
            if rel is None:
                bad("entry 必须是目录内的相对路径：{}".format(entry))
                entry = None
            elif not (workdir / rel).is_file():
                bad("entry 文件不存在：{}".format(entry))
            else:
                entry = rel
    elif wtype == "link":
        if not isinstance(entry, str) or not entry:
            bad("link 型必须提供 entry（http(s) URL）")
            entry = None
        else:
            parsed = urlparse(entry)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                bad("link 型 entry 须为 http(s) URL：{}".format(entry))
                entry = None

    if thumb is not None:
        if not isinstance(thumb, str) or not thumb:
            bad("thumbnail 须为目录内相对路径")
            thumb = None
        else:
            rel = safe_rel(thumb, workdir)
            if rel is None:
                bad("thumbnail 必须是目录内的相对路径：{}".format(thumb))
                thumb = None
            elif not (workdir / rel).is_file():
                print("提示：works/{} 的 thumbnail 不存在（{}），改为生成 cover.svg".format(wid, thumb))
                thumb = None
            else:
                thumb = rel

    return errs, entry, thumb


def scan_works(root, strict=False):
    """扫描 works/。返回 (作品列表, 跳过列表, 错误列表)。

    strict=True 时，consent != true 或 draft == true 不再跳过，
    而是记为校验错误（供学生 PR 的 CI 门禁使用）。
    """
    works, skipped, errors = [], [], []
    wroot = root / "works"
    if not wroot.is_dir():
        errors.append("works/ 目录不存在")
        return works, skipped, errors
    seen = set()
    for d in sorted(wroot.iterdir()):
        if not d.is_dir() or d.name.startswith((".", "_")):
            continue
        wid = d.name
        if not ID_RE.match(wid):
            errors.append("works/{}: 目录名（id）只允许小写字母、数字和连字符 [a-z0-9-]".format(wid))
            continue
        if wid in seen:
            errors.append("works/{}: id 重复".format(wid))
            continue
        seen.add(wid)
        mp = d / "meta.json"
        if not mp.is_file():
            errors.append("works/{}: 缺少 meta.json".format(wid))
            continue
        try:
            meta = json.loads(mp.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            errors.append("works/{}/meta.json 解析失败：{}".format(wid, e))
            continue
        if not isinstance(meta, dict):
            errors.append("works/{}: meta.json 须为 JSON 对象".format(wid))
            continue
        reason = should_skip(meta)
        if reason:
            if strict:
                errors.append("works/{}: {}（--strict：提交的作品必须 consent=true 且非草稿）".format(wid, reason))
            else:
                skipped.append((wid, reason))
                print("跳过 works/{}：{}".format(wid, reason))
            continue
        errs, entry, thumb = validate_meta(meta, wid, d)
        if errs:
            errors.extend(errs)
            continue
        works.append({"id": wid, "dir": d, "meta": meta, "entry": entry, "thumbnail": thumb})
    return works, skipped, errors


def sort_works(works):
    """demo 升序、date 降序、id 升序；并标注发布序号 index。"""
    works.sort(key=lambda w: w["id"])
    works.sort(key=lambda w: w["meta"]["date"], reverse=True)
    works.sort(key=lambda w: bool(w["meta"].get("demo", False)))
    for i, w in enumerate(works):
        w["index"] = i
    return works


def _char_units(ch):
    return 1.0 if unicodedata.east_asian_width(ch) in ("W", "F") else 0.55


def _wrap_title(title, max_units, max_lines=3):
    tokens = re.findall(r"[A-Za-z0-9]+|.", title)  # 西文单词整块换行，避免拆断 DSH 等
    lines, cur, width = [], "", 0.0
    for tk in tokens:
        u = sum(_char_units(c) for c in tk)
        if width + u > max_units and cur:
            lines.append(cur)
            cur, width = tk, u
        else:
            cur += tk
            width += u
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][:-1] + "…"
    return lines


def make_cover_svg(title, index, identity=""):
    """无 thumbnail 时生成 800×800 flat 色块封面；色板按发布序号轮换；含作品身份（作者·层次）。"""
    bg, fg = PAIRS[index % len(PAIRS)]
    avail = 800 - 96
    units = sum(_char_units(c) for c in title)
    size = 88
    while size > 56 and units * size > avail:
        size -= 2
    if units * size <= avail:
        lines = [title]
    else:
        size = 56
        lines = _wrap_title(title, avail / size, 3)
    lh = size * 1.3
    id_lines = _wrap_title(identity, avail / 30, 2) if identity else []
    id_lh = 30 * 1.4
    total = lh * len(lines) + (24 + id_lh * len(id_lines) if id_lines else 0)
    top = (800 - total) / 2
    texts = []
    for i, ln in enumerate(lines):
        y = top + lh * i + size * 0.95
        texts.append(
            '  <text x="400" y="{:.1f}" text-anchor="middle" font-family="{}" '
            'font-size="{}" font-weight="600" fill="{}">{}</text>'.format(
                y, FONT_STACK, size, fg, esc(ln)
            )
        )
    for i, ln in enumerate(id_lines):
        y = top + lh * len(lines) + 24 + id_lh * i + 30 * 0.95
        texts.append(
            '  <text x="400" y="{:.1f}" text-anchor="middle" font-family="{}" '
            'font-size="30" fill="{}" opacity="0.8">{}</text>'.format(
                y, FONT_STACK, fg, esc(ln)
            )
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">\n'
        "  <title>{}</title>\n"
        '  <rect width="800" height="800" fill="{}"/>\n'
        "{}\n</svg>\n".format(esc(title), bg, "\n".join(texts))
    )


def cover_identity(meta, config):
    """封面身份行：作者。"""
    return "、".join(meta["authors"])


def viewer_kind(entry):
    ext = Path(entry).suffix.lower()
    if ext in IMAGE_EXTS:
        return "image"
    if ext == ".pdf":
        return "pdf"
    return "other"


def fill_slots(text, mapping):
    for name, value in mapping.items():
        text = text.replace("{{" + name + "}}", value)
    return text


def render_viewer(tpl, work, config):
    """按契约槽位渲染 file 型作品查看页。"""
    meta = work["meta"]
    level = config["levels"][meta["level"]]
    entry = work["entry"]
    mapping = {
        "SITE_TITLE": esc(config["siteTitle"]),
        "TITLE": esc(meta["title"]),
        "AUTHORS": esc("、".join(meta["authors"])),
        "LEVEL_LABEL": esc(level["label"]),
        "COURSE": esc(level["course"]),
        "DATE": esc(meta["date"]),
        "SUMMARY": esc(meta["summary"]),
        "FILE_URL": esc(quote(entry, safe="/")),
        "FILE_NAME": esc(Path(entry).name),
        "FILE_KIND": viewer_kind(entry),
        "BACK_URL": "../../index.html",
    }
    return fill_slots(tpl, mapping)


def card_html(work, media_src, config):
    """按契约结构生成一张作品卡片。"""
    meta = work["meta"]
    wid = work["id"]
    wtype = meta["type"]
    demo = bool(meta.get("demo", False))
    if wtype == "html":
        href, blank = "works/{}/".format(wid), True
    elif wtype == "file":
        href, blank = "works/{}/view.html".format(wid), False
    else:
        href, blank = work["entry"], True
    target = ' target="_blank" rel="noopener"' if blank else ""
    tags = meta.get("tags") or []
    search = " ".join([meta["title"]] + list(meta["authors"]) + list(tags) + [meta["summary"]]).lower()
    spans = [config["levels"][meta["level"]]["label"], config["types"][wtype]]
    if demo:
        spans.append("示例")
    spans.append(meta["date"][:7])
    meta_row = "".join("<span>{}</span>".format(esc(s)) for s in spans)
    links = meta.get("links") or []
    links_row = ""
    if links:
        links_row = '    <p class="tile__row tile__row--links">{}</p>\n'.format(
            "".join(
                '<a href="{}" target="_blank" rel="noopener">{}</a>'.format(esc(x["url"]), esc(x["label"]))
                for x in links
            )
        )
    return (
        '<article class="tile" data-level="{level}" data-type="{type}" data-demo="{demo}"\n'
        '         data-search="{search}">\n'
        '  <a class="tile__media" href="{href}"{target}>\n'
        '    <img class="tile__img" src="{src}" alt="《{title}》作品预览" width="800" height="800" loading="lazy">\n'
        "  </a>\n"
        '  <div class="tile__strip" data-pair="{pair}">\n'
        '    <p class="tile__row tile__row--meta">{meta_row}</p>\n'
        '    <p class="tile__row tile__row--author">{authors}</p>\n'
        '    <p class="tile__row tile__row--summary">{summary}</p>\n'
        "{links_row}"
        "  </div>\n"
        "</article>".format(
            level=esc(meta["level"]),
            type=esc(wtype),
            demo="true" if demo else "false",
            search=esc(search),
            href=esc(href),
            target=target,
            src=esc(media_src),
            title=esc(meta["title"]),
            pair=work["index"] % len(PAIRS),
            meta_row=meta_row,
            date=esc(meta["date"]),
            authors=esc("、".join(meta["authors"])),
            summary=esc(meta["summary"]),
            links_row=links_row,
        )
    )


def process_work(work, out, config, viewer_tpl):
    """按类型处理单件作品。返回 (works.json 记录, 卡片媒体 src)。"""
    meta = work["meta"]
    wid = work["id"]
    wtype = meta["type"]
    dest = out / "works" / wid
    thumb = work.get("thumbnail")

    if wtype in ("html", "file"):
        shutil.copytree(work["dir"], dest)
        if wtype == "file":
            (dest / "view.html").write_text(render_viewer(viewer_tpl, work, config), encoding="utf-8")
        if thumb:
            media = "works/{}/{}".format(wid, quote(thumb, safe="/"))
        else:
            (dest / "cover.svg").write_text(make_cover_svg(meta["title"], work["index"], cover_identity(meta, config)), encoding="utf-8")
            media = "works/{}/cover.svg".format(wid)
        url = "works/{}/".format(wid) if wtype == "html" else "works/{}/view.html".format(wid)
    else:  # link：不复制目录；仅缩略图或生成封面需要落盘
        if thumb:
            target_file = dest / thumb
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(work["dir"] / thumb, target_file)
            media = "works/{}/{}".format(wid, quote(thumb, safe="/"))
        else:
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "cover.svg").write_text(make_cover_svg(meta["title"], work["index"], cover_identity(meta, config)), encoding="utf-8")
            media = "works/{}/cover.svg".format(wid)
        url = work["entry"]

    record = {
        "id": wid,
        "title": meta["title"],
        "authors": meta["authors"],
        "level": meta["level"],
        "type": wtype,
        "tags": meta.get("tags") or [],
        "summary": meta["summary"],
        "date": meta["date"],
        "demo": bool(meta.get("demo", False)),
        "url": url,
    }
    return record, media


def json_for_script(obj):
    """注入 <script type="application/json"> 的 JSON：</ 一律转义为 <\\/。"""
    return json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")


def guard_out(out):
    """输出目录不得与仓库源目录重叠（清空重建会删源文件）。"""
    sources = [
        ROOT / "site", ROOT / "works", ROOT / "scripts", ROOT / "assets",
        ROOT / "docs", ROOT / ".github", ROOT / ".git", ROOT / ".taste-skill",
    ]
    if out == ROOT or any(out == p or out in p.parents for p in [ROOT] + sources):
        return "输出目录 {} 是仓库根或源目录的祖先，拒绝清空".format(out)
    for p in sources:
        if out.is_relative_to(p):
            return "输出目录 {} 位于源目录 {} 内，拒绝清空".format(out, p)
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="构建 ai-dsh-showcase 静态画廊（仅标准库）")
    ap.add_argument("--out", default=None, help="输出目录，默认仓库根 _site")
    ap.add_argument("--template", default=None, help="index 模板路径，默认 site/index.html")
    ap.add_argument("--strict", action="store_true",
                    help="consent!=true 或 draft=true 视为校验错误（PR CI 用）；默认跳过")
    args = ap.parse_args(argv)

    out = Path(args.out).resolve() if args.out else ROOT / "_site"
    tpl_path = Path(args.template).resolve() if args.template else ROOT / "site" / "index.html"

    cfg_path = ROOT / "site.config.json"
    if not cfg_path.is_file():
        print("错误：缺少 site.config.json（{}）".format(cfg_path), file=sys.stderr)
        return 1
    try:
        config = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print("错误：site.config.json 解析失败：{}".format(e), file=sys.stderr)
        return 1

    if not tpl_path.is_file():
        print(
            "错误：index 模板不存在：{}\n"
            "默认模板为 site/index.html；模板尚未就绪时可用 --template PATH 指定替代模板。".format(tpl_path),
            file=sys.stderr,
        )
        return 1

    works, skipped, errors = scan_works(ROOT, strict=args.strict)
    if errors:
        for e in errors:
            print("错误：" + e, file=sys.stderr)
        return 1
    sort_works(works)

    viewer_tpl = None
    if any(w["meta"]["type"] == "file" for w in works):
        vp = ROOT / "site" / "viewer.html"
        if not vp.is_file():
            print("错误：存在 file 型作品但缺少查看页模板 site/viewer.html", file=sys.stderr)
            return 1
        viewer_tpl = vp.read_text(encoding="utf-8")

    problem = guard_out(out)
    if problem:
        print("错误：" + problem, file=sys.stderr)
        return 1
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    site_assets = ROOT / "site" / "assets"
    if site_assets.is_dir():
        shutil.copytree(site_assets, out / "assets")
    else:
        print("提示：site/assets/ 不存在，跳过站点资源复制。")
    img_dir = out / "assets" / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    jpgs = sorted((ROOT / "assets").glob("*.jpg")) if (ROOT / "assets").is_dir() else []
    for j in jpgs:
        shutil.copy2(j, img_dir / j.name)
    if not jpgs:
        print("提示：assets/*.jpg 不存在，跳过档案照片复制。")

    records, cards = [], []
    for w in works:
        rec, media = process_work(w, out, config, viewer_tpl)
        records.append(rec)
        cards.append(card_html(w, media, config))
    tiles = "\n".join(cards + [CALL_CARD])

    (out / "works.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    tpl = tpl_path.read_text(encoding="utf-8")
    ug = sum(1 for r in records if r["level"] == "undergrad")
    gr = sum(1 for r in records if r["level"] == "grad")
    mapping = {
        "SITE_TITLE": esc(config["siteTitle"]),
        "TERM": esc(config["term"]),
        "TEACHER": esc(config["teacher"]),
        "TEACHER_URL": esc(config["teacherUrl"]),
        "REPO_URL": esc(config["repoUrl"]),
        "CONFIG_JSON": json_for_script(config),
        "WORKS_JSON": json_for_script(records),
        "TILES_HTML": tiles,
        "COUNT_ALL": str(len(records)),
        "COUNT_UG": str(ug),
        "COUNT_GR": str(gr),
        "YEAR": str(datetime.now().year),
    }
    rendered = fill_slots(tpl, mapping)
    leftover = sorted(set(SLOT_RE.findall(rendered)))
    if leftover:
        print("警告：模板仍有未替换槽位：{}".format(" ".join(leftover)), file=sys.stderr)
    (out / "index.html").write_text(rendered, encoding="utf-8")

    print("发布 {}：本科 {} / 硕士 {}；跳过 {}".format(len(records), ug, gr, len(skipped)))
    print("输出：{}".format(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())