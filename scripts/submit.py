#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""学生侧提交脚本：把作品目录经 fork + PR 提交到 DSH 作业展。

仅 Python 标准库；需要已安装并登录 GitHub CLI（gh）。

用法：
    python3 scripts/submit.py <work_dir> --agree-consent [--repo OWNER/NAME]

流程：本地校验（复用 build.py 的 validate_meta/should_skip）→ gh 登录检查
→ fork → 克隆到临时目录 → 分支 submit/<id> → 复制作品目录 → 提交推送
→ 创建 PR → 打印 PR URL。

安全：全程只复制文件、调用 git/gh，不执行作品内容里的任何脚本。
"""

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
DEFAULT_REPO = "yhong91/ai-dsh-showcase"
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
LEVEL_FALLBACK = {"undergrad": "本科", "grad": "硕士"}

CONSENT_TEXT = (
    "提交前必须确认同意声明（加 --agree-consent 旗标表示确认）：\n"
    "  ① 本人为作者或已获作者同意，同意在 DSH 作业展公开署名展出（站点与仓库公开）；\n"
    "  ② 知悉可随时联系任课教师要求撤下；\n"
    "  ③ authors 仅姓名，不含学号、班级名单、成绩、凭据等个人信息与敏感数据。"
)


class SubmitError(Exception):
    """带中文提示的可预期失败。"""


def load_build():
    """导入同目录 build.py 复用校验逻辑（不触发其 main）。"""
    spec = importlib.util.spec_from_file_location("showcase_build", SCRIPTS / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def validate_work(work_dir, build):
    """本地校验作品目录。返回 (id, meta)；失败抛 SubmitError。"""
    work_dir = Path(work_dir).expanduser().resolve()
    if not work_dir.is_dir():
        raise SubmitError("作品目录不存在：{}".format(work_dir))
    wid = work_dir.name
    if not build.ID_RE.match(wid):
        raise SubmitError("目录名（id）只允许小写字母、数字和连字符 [a-z0-9-]：{}".format(wid))
    mp = work_dir / "meta.json"
    if not mp.is_file():
        raise SubmitError("缺少 meta.json：{}".format(mp))
    try:
        meta = json.loads(mp.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise SubmitError("meta.json 解析失败：{}".format(e))
    if not isinstance(meta, dict):
        raise SubmitError("meta.json 须为 JSON 对象")
    reason = build.should_skip(meta)
    if reason:
        raise SubmitError("不能提交：{}。请修正 meta.json 后重试。".format(reason))
    errs, _entry, _thumb = build.validate_meta(meta, wid, work_dir)
    if errs:
        raise SubmitError("meta.json 校验失败：\n  " + "\n  ".join(errs))
    return wid, meta


def check_collision(repo_dir, wid):
    """目标仓库已有同 id 目录则拒绝。"""
    if (Path(repo_dir) / "works" / wid).exists():
        raise SubmitError(
            "id 冲突：目标仓库已存在 works/{}。请把作品目录改名（新的 id）后重试；"
            "如认为是误判，请联系任课教师。".format(wid)
        )


def level_label(meta):
    cfg = SCRIPTS.parent / "site.config.json"
    try:
        levels = json.loads(cfg.read_text(encoding="utf-8"))["levels"]
        return levels[meta["level"]]["label"]
    except (OSError, ValueError, KeyError, TypeError):
        return LEVEL_FALLBACK.get(meta["level"], meta["level"])


def pr_title(meta):
    return "提交：{}（{}）".format(meta["title"], level_label(meta))


def pr_body(meta, wid):
    """填写区自动取自 meta.json；同意声明项因 --agree-consent 标 [x]。"""
    authors = "、".join(meta["authors"])
    return (
        "## 作品信息\n\n"
        "- 作品标题：{title}\n"
        "- 作者姓名（仅姓名，多人用「、」分隔）：{authors}\n"
        "- 层次（undergrad / grad）：{level}\n"
        "- 一句话简介（不超过 60 字）：{summary}\n\n"
        "## 必勾清单\n\n"
        "- [x] ① 本人为作者或已获作者同意，同意在 DSH 作业展公开署名展出（站点与仓库公开）。"
        "（提交时已用 --agree-consent 确认）\n"
        "- [x] ② 知悉可随时联系任课教师要求撤下。（同上）\n"
        "- [x] ③ authors 仅姓名，不含学号、班级名单、成绩、凭据等个人信息与敏感数据。（同上）\n"
        "- [ ] ④ meta.json 中 consent 为 true（脚本已核验），且本地 `python3 scripts/build.py` 通过"
        "（请自行确认后勾选；CI 会运行 --strict 构建）。\n"
        "- [x] ⑤ 本 PR 仅新增 works/ 下的作品目录，不改动其他文件。（由 submit.py 流程保证）\n\n"
        "---\n"
        "本描述由 scripts/submit.py 生成；作品目录：works/{id}/。\n"
    ).format(title=meta["title"], authors=authors, level=meta["level"],
             summary=meta["summary"], id=wid)


def run(cmd):
    """执行外部命令（仅 git/gh）；失败时带中文上下文抛出。"""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise SubmitError("命令失败：{}\n{}".format(" ".join(cmd), detail))
    return proc


def submit(work_dir, repo, build):
    wid, meta = validate_work(work_dir, build)
    print("本地校验通过：{}（{}）".format(wid, meta["title"]))

    if shutil.which("gh") is None:
        raise SubmitError("未找到 GitHub CLI（gh）。请先安装：https://cli.github.com/")
    run(["gh", "auth", "status"])
    me = run(["gh", "api", "user", "--jq", ".login"]).stdout.strip()
    if not me:
        raise SubmitError("无法取得 gh 登录用户名，请检查 gh auth status。")
    print("gh 已登录：{}".format(me))

    name = repo.split("/", 1)[1]
    fork = "{}/{}".format(me, name)
    proc = subprocess.run(["gh", "repo", "fork", repo, "--clone=false"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        view = subprocess.run(["gh", "repo", "view", fork], capture_output=True, text=True)
        if view.returncode != 0:
            raise SubmitError("fork 失败：{}\n{}".format(repo, (proc.stderr or proc.stdout).strip()))
        print("fork 已存在，继续：{}".format(fork))
    else:
        print("已 fork：{}".format(fork))

    tmp = Path(tempfile.mkdtemp(prefix="dsh-submit-"))
    try:
        repo_dir = tmp / name
        run(["gh", "repo", "clone", fork, str(repo_dir)])
        check_collision(repo_dir, wid)
        branch = "submit/{}".format(wid)
        run(["git", "-C", str(repo_dir), "checkout", "-b", branch])
        # 只复制文件，不执行作品内容里的任何脚本
        shutil.copytree(
            Path(work_dir).expanduser().resolve(), repo_dir / "works" / wid,
            ignore=shutil.ignore_patterns(".DS_Store", "__pycache__", "*.pyc"),
        )
        run(["git", "-C", str(repo_dir), "add", "works/{}".format(wid)])
        run(["git", "-C", str(repo_dir), "commit", "-m",
             "提交作品：{}（{}）".format(meta["title"], wid)])
        run(["git", "-C", str(repo_dir), "push", "-u", "origin", branch])
        body_file = tmp / "pr-body.md"
        body_file.write_text(pr_body(meta, wid), encoding="utf-8")
        proc = run(["gh", "pr", "create", "--repo", repo,
                    "--head", "{}:{}".format(me, branch),
                    "--title", pr_title(meta), "--body-file", str(body_file)])
        url = proc.stdout.strip()
        print("PR 已创建：{}".format(url))
        return url
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="把作品目录经 fork + PR 提交到 DSH 作业展（需要 gh CLI；不执行作品内容里的脚本）")
    ap.add_argument("work_dir", help="作品目录（目录名即 id，限 [a-z0-9-]，内含 meta.json）")
    ap.add_argument("--repo", default=DEFAULT_REPO,
                    help="目标仓库 OWNER/NAME，默认 {}".format(DEFAULT_REPO))
    ap.add_argument("--agree-consent", action="store_true",
                    help="确认同意声明（必选）：本人同意或已获作者同意公开署名展出，知悉可撤下，authors 仅姓名")
    args = ap.parse_args(argv)

    if not args.agree_consent:
        print(CONSENT_TEXT, file=sys.stderr)
        return 1
    if not REPO_RE.match(args.repo):
        print("错误：--repo 须为 OWNER/NAME 形式：{}".format(args.repo), file=sys.stderr)
        return 1
    try:
        build = load_build()
        submit(args.work_dir, args.repo, build)
    except SubmitError as e:
        print("错误：{}".format(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())