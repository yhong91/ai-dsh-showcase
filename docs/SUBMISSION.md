# 提交指南 · DSH 作业展

课程：**AI Introduction（人工智能概论）**，本科与硕士两个层次。
仓库：https://github.com/yhong91/ai-dsh-showcase
站点：https://yhong91.github.io/ai-dsh-showcase/

本指南说明如何把你在 DSH（DeepSeek Harness）里完成的课程作业提交到作业展。三条路线任选其一：**A. 让 DSH 代劳（推荐）**、**B. GitHub 网页上传（零安装）**、**C. gh CLI 手动**。提交统一走 **Pull Request（PR）**，教师审核合并后自动上架。

---

## 0. 开始前：同意与隐私（必读）

作业展是**公开**的：任何人可以看到站点与仓库。提交前请确认：

1. 你是作者本人，或已征得作者同意，同意**公开署名展出**；
2. 署名**只写姓名**（多人用「、」分隔），不写学号、班级、成绩等个人信息；
3. 作品与说明中不含凭据（Cookie、token、密码）、内部路径与他人隐私；
4. 你知悉可以随时联系任课教师要求撤下（撤下范围见 §8）。

PR 模板中有对应的必勾清单；`submit.py` 用 `--agree-consent` 旗标表示你确认以上声明。**未同意（`consent: false`）的作品不会被发布。**

## 1. 作品目录规范

一个作品 = 一个目录，目录名即作品 id：只允许小写字母、数字、连字符（`[a-z0-9-]`），建议格式 `2026f-<姓名拼音>-<主题>`，例如 `2026f-zhangsan-turing-test`。

目录内必须有 `meta.json`：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `title` | 是 | 作品标题 |
| `authors` | 是 | 字符串数组，**仅姓名**，如 `["张三"]` |
| `level` | 是 | `undergrad`（本科）或 `grad`（硕士） |
| `type` | 是 | `html` / `file` / `link`（见下） |
| `date` | 是 | 完成日期 `YYYY-MM-DD` |
| `summary` | 是 | 一句话简介，不超过 60 字 |
| `consent` | 是 | `true` 表示同意公开署名展出；**必须为 true 才发布** |
| `tags` | 否 | 标签数组，如 `["交互", "传统AI"]` |
| `entry` | 视类型 | html 默认 `index.html`；file 必填（目录内文件）；link 必填（http(s) URL） |
| `thumbnail` | 否 | 封面图（目录内相对路径，建议 800×800）；缺失时自动生成色块封面 |
| `draft` | 否 | `true` = 草稿，不发布 |
| `demo` | 否 | 示例标记（教师用），学生不要设 |

三种类型：

- **html（网页作品）**：目录内 `index.html` 及其资源，**自包含**（资源用相对路径；尽量不依赖外部 CDN，保证离线可开）。整目录原样托管，作品页地址为 `…/works/<id>/`。
- **file（单份文件）**：PDF、图片等，目录内放该文件并在 `entry` 指明；站点用内置查看器打开。
- **link（外链）**：作品在你自己的仓库或页面（如 GitHub Pages、视频链接），`entry` 填 URL；画廊卡片直接跳转，不复制文件。

`meta.json` 示例（html 型）：

```json
{
  "title": "图灵测试：你能分辨吗？",
  "authors": ["张三"],
  "level": "undergrad",
  "type": "html",
  "date": "2026-12-10",
  "summary": "四段对话判断人机，附图灵测试背景解释。",
  "tags": ["交互", "传统AI"],
  "consent": true,
  "entry": "index.html",
  "thumbnail": "thumb.png"
}
```

隐私自查清单（提交前逐项过）：无学号/班级名单/成绩；无 Cookie/token/密码；无他人姓名与隐私；无课程内部材料（讲义、课件、点名册等不属于作业展）。

## 2. 路线 A：让 DSH 代劳（推荐，最少步骤）

前提：本机装有 GitHub CLI 且已登录（终端跑 `gh auth status` 能看到你的账号）。

```sh
python3 scripts/submit.py /path/to/你的作品目录 --agree-consent
```

在仓库根目录运行（或把 `scripts/submit.py` 换成它的绝对路径）。脚本会：本地校验 meta（consent 必须 true）→ fork 仓库（已存在则复用）→ 克隆到临时目录 → 建分支 `submit/<id>` → 复制作品目录 → 提交推送 → 创建 PR → 打印 PR 链接。全程只复制文件，**不执行你作品里的任何脚本**。

`--agree-consent` 的含义 = 你确认 §0 的同意声明。不加该旗标脚本会打印声明并退出，不会提交。

常见拒绝与处理：

| 提示 | 处理 |
| --- | --- |
| 不能提交：consent 不为 true | 与作者确认同意后把 meta 的 consent 改 true |
| id 冲突 | 目录改名（新 id）后重试 |
| 未找到 gh / 登录失败 | 安装 gh 并 `gh auth login`，或改走路线 B |
| meta 校验失败 | 按打印的字段错误逐项修正 |

## 3. 路线 B：GitHub 网页上传（零安装，不需要 git）

1. 浏览器登录 github.com，打开仓库：
   https://github.com/yhong91/ai-dsh-showcase
2. 右上角 **Fork** → **Create fork**（已有 fork 则直接用）。
3. 在你的 fork 里进入 `works/` 目录 → **Add file** → **Upload files**。
4. 把**整个作品文件夹**拖进上传区（会保留文件夹名与内部层级）。上传后确认路径形如 `works/<你的id>/meta.json`、`works/<你的id>/index.html`。单文件不超过 25MB。
5. 下方填写 commit 说明（如「提交作品：图灵测试」），选择 **Create a new branch for this commit and start a pull request**，分支名填 `submit/<你的id>`，点 **Propose changes**。
6. 进入 PR 创建页：确认 base 为 `yhong91/ai-dsh-showcase` 的 `main`，head 为你的 fork 的 `submit/<id>`。
7. 按 PR 模板填写作品信息（标题/姓名/层次/简介），**逐项勾选 5 项必勾清单**（见 §5），点 **Create pull request**。
8. 等 CI（Validate PR）变绿；教师审核合并后自动上架。

若拖拽后层级不对（文件散在 `works/` 根下）：删掉该分支重传，或改用路线 A/C。

## 4. 路线 C：gh CLI 手动（适合熟悉命令行）

```sh
# 1) fork（已存在会提示，忽略即可）
gh repo fork yhong91/ai-dsh-showcase --clone=false
# 2) 克隆你的 fork（把 <me> 换成你的 GitHub 用户名）
gh repo clone <me>/ai-dsh-showcase
cd ai-dsh-showcase
# 3) 建分支并放入作品
git checkout -b submit/<id>
cp -R /path/to/你的作品目录 works/<id>
# 4) 本地校验（应打印「发布 N：本科 X / 硕士 Y」且含你的作品）
python3 scripts/build.py
# 5) 提交推送
git add works/<id>
git commit -m "提交作品：<标题>（<id>）"
git push -u origin submit/<id>
# 6) 建 PR（--web 会打开浏览器让你按模板勾选清单）
gh pr create --repo yhong91/ai-dsh-showcase \
  --head <me>:submit/<id> \
  --title "提交：<标题>（本科或硕士）" --web
```

注意：学生 PR **只允许新增 `works/` 下的目录**；不要改站点、脚本或其他作品（CI 会拒绝，见 §6）。

## 5. PR 模板与必勾清单

PR 描述模板（`.github/PULL_REQUEST_TEMPLATE.md`）要求填写作品信息并勾选：

- [ ] ① 本人为作者或已获作者同意，同意在 DSH 作业展公开署名展出（站点与仓库公开）。
- [ ] ② 知悉可随时联系任课教师要求撤下。
- [ ] ③ authors 仅姓名，不含学号、班级名单、成绩、凭据等个人信息与敏感数据。
- [ ] ④ meta.json 中 consent 为 true，且本地 `python3 scripts/build.py` 通过。
- [ ] ⑤ 本 PR 仅新增 works/ 下的作品目录，不改动其他文件。

路线 A 会自动预填作品信息并把 ①②③⑤ 标为已确认（④ 请你自行跑一次本地构建后勾选）。

## 6. CI 会检查什么（Validate PR）

1. **范围守卫**：PR 的改动必须全部是 `works/` 下的**新增**文件；任何删除、修改（包括改自己的旧作品）或 works/ 之外的改动都会失败。
2. **严格构建**：`python3 scripts/build.py --strict` —— meta 必填字段、枚举、日期、entry 存在性校验；`consent != true` 或 `draft: true` 直接失败。

失败时打开 PR 页的 Checks → Validate PR → 看红色 step 的中文提示，对照修正后**追加 commit 到同一分支**（不要新开 PR）。

## 7. 审核与上架

教师核对：同意声明与 meta 一致、仅姓名、无隐私、作品能打开。合并后 GitHub Actions 自动构建发布，通常几分钟内可在站点看到你的卡片；作品页地址：

- html：https://yhong91.github.io/ai-dsh-showcase/works/<id>/
- file：https://yhong91.github.io/ai-dsh-showcase/works/<id>/view.html
- link：卡片跳转你自己的 entry URL

## 8. 修改与撤下

- **修改已上架作品**：学生 PR 不允许改已有文件（CI 守卫）。请在学习通/邮件联系任课教师，由教师更新；或撤下后以新 id 重新提交。
- **撤下**：联系任课教师（洪洋，GitHub @yhong91，或学习通课程消息）。教师删除作品目录并推送后，站点与仓库当前版本不再包含该作品；**历史版本的清理由教师另行处理**，不会承诺「历史立即消失」。

## 9. 常见问题

| 问题 | 处理 |
| --- | --- |
| GitHub 打不开/很慢 | 部分网络环境访问 GitHub 较慢：换网络或稍后重试；站点与仓库内容一致，也可请教师协助登记 |
| fork 已存在 | 路线 A 自动复用；路线 B/C 直接用现有 fork，注意先同步上游 main |
| id 冲突 | 换一个目录名（新 id） |
| CI 红：范围守卫 | 检查是否误改了 works/ 之外或已有文件；只保留新增作品目录 |
| CI 红：strict | 按提示修 meta（consent/必填/entry） |
| 不会 git | 选路线 A（有 DSH）或路线 B（纯网页） |
| 作品依赖外部 CDN | 尽量改为自包含资源，保证评审与离线可开 |

## 10. 联系

任课教师：洪洋 · GitHub @yhong91 · 学习通课程「AI Introduction（人工智能概论）」消息。
提交相关的平台问题（CI、PR）可在 PR 评论里 @yhong91。