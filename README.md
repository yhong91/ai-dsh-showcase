# 「我的 DeepSeek Harness」作品展 · ai-dsh-showcase

AI Introduction（人工智能概论）课作业展：学生定制自己的 DeepSeek Harness（插件/技能/MCP + 至少一个自制插件），并做一份断网可开的自包含介绍页；经本人同意后仅署名姓名，在静态画廊中公开展出。任课教师：洪洋。

## 作业与设计目标

作业名：**我的 DeepSeek Harness**（本科与硕士同核心；硕士另加课堂介绍）。

1. 会定制与扩展 AI 智能体：按需求选插件/技能/MCP，能用创造模式做出自己的插件
2. 会验证与迭代：测试自制插件、记录问题与调整；不要求独立手写代码
3. 会公开表达：断网可开的自包含介绍页（设计计入评分）；硕士加课堂介绍
4. 诚实与隐私：不含凭据/私人对话，未完成功能如实说明；公开展出仅姓名

**站点地址**：<https://yhong91.github.io/ai-dsh-showcase/>
**GitHub 仓库**：<https://github.com/yhong91/ai-dsh-showcase>

## 作品形式（三类）

| 类型 | `type` 值 | 说明 |
| --- | --- | --- |
| 网页 | `html` | 一个可直接在浏览器打开的作品目录（HTML 页面及其资源） |
| 文件 | `file` | 单份文件：PDF、图片等，站点内建查看器打开 |
| 外链 | `link` | 学生自己的仓库、页面或其他 http(s) 链接，画廊卡片直接跳转 |

## 如何提交（GitHub PR）

1. 在 DSH 里完成作业，整理成一个作品文件夹，在文件夹内写一份 `meta.json`，必填字段如下：

| 字段 | 说明 |
| --- | --- |
| `title` | 作品标题 |
| `authors` | 字符串数组，**仅姓名**（不写学号） |
| `level` | `undergrad`（本科）或 `grad`（硕士） |
| `type` | `html` / `file` / `link` |
| `date` | 完成日期，`YYYY-MM-DD` |
| `summary` | 一句话简介，不超过 60 字 |
| `consent` | `true` 表示本人同意公开署名展出；**必须为 `true` 才会发布** |

3. 可选字段：`tags`、`entry`（入口文件或链接）、`thumbnail`（封面图）、`links`（关联仓库/页面链接，≤3 项）、`draft`、`demo`。`summary` 会作为项目介绍显示在作品卡片上。
4. 提交 PR，以下方式任选（手动 gh CLI 命令见指南 §4）：
   - **网页上传（不需要 git）**：Fork 本仓库 → 在你的 fork 里进入 `works/` 目录 → Add file → Upload files，把整个作品文件夹拖进去（保留目录名）→ 提交到一个新分支 → 向本仓库发起 Pull Request，按模板逐条勾选同意声明。
   - **交给 DSH（推荐）**：把 [docs/SUBMISSION.md](docs/SUBMISSION.md) §2 的「DSH 提交指令」复制给你的 DSH，它按流程校验、fork、推送并建 PR（需一次性 gh 登录）。
5. CI 自动检查：PR 只新增 `works/` 下目录、`meta.json` 校验通过且 `consent: true`。
6. 教师核对同意与内容后合并，站点自动构建发布。

**详细分步指南**（DSH 一键 / 网页上传 / gh CLI 三条路线、meta.json 示例、CI 失败对照、修改与撤下）：[docs/SUBMISSION.md](docs/SUBMISSION.md)。

网络条件不便使用 GitHub 时，联系任课教师协助登记。

## 隐私与同意

- 展出信息只有姓名，不出现学号、班级名单等个人信息。
- 展出以学生本人同意为前提（`consent: true`）。
- 学生可以随时联系任课教师要求撤下：作品会从站点与仓库当前版本移除；历史版本的清理由教师另行处理。

## 版权

作品的著作权归学生作者本人。本站点仅作课程展示；转载作品请联系作者。

## 本地构建与部署

```sh
python3 scripts/build.py
```

构建产物输出到 `_site/`，可直接本地预览。推送（push）到 `main` 分支后，GitHub Actions 会自动构建并通过 GitHub Pages 发布，通常几分钟内上线。

## 关于示例条目

标注「示例」的条目是框架演示用的样例（`demo: true`），不是真实学生作业，用于展示卡片格式与筛选效果；收集到真实作业后会逐步替换。

## 图片 credit

照片：Arthur Burks viewing a display on the ENIAC computer（University of Michigan, CC BY 4.0）
照片：Mark I Perceptron（US Navy, public domain）
照片：Memory Drum, Powers-Samas（Museums Victoria, CC BY 4.0）
均 via Wikimedia Commons / Openverse。

## 目录结构

| 路径 | 内容 |
| --- | --- |
| `site/` | 站点模板与静态资源（`index.html`、`viewer.html`、`assets/`） |
| `scripts/build.py` | 静态构建脚本（仅 Python 标准库） |
| `works/<id>/` | 每件作品一个目录，含 `meta.json` 与作品文件 |
| `assets/` | 站点图片与来源登记（`credits.json`） |
| `site.config.json` | 站点配置（标题、课程、教师等） |
| `docs/CONTRACT.md` | 接口契约：目录、meta 格式与构建规则 |
| `docs/SUBMISSION.md` | 学生提交详细指南（三条路线、示例、CI 对照、撤下） |
| `.github/workflows/` | GitHub Pages 自动部署 |
| `.taste-skill/` | 设计方向与文案笔记（本地参考，不入库） |
