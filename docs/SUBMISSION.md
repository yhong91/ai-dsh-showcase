# 提交指南 · DSH 作业展

课程：**AI Introduction（人工智能概论）**，本科与硕士两个层次。
仓库：https://github.com/yhong91/ai-dsh-showcase
站点：https://yhong91.github.io/ai-dsh-showcase/

本指南说明如何把你在 DSH（DeepSeek Harness）里完成的课程作业提交到作业展。三条路线任选其一：**A. 让 DSH 代劳（推荐）**、**B. GitHub 网页上传（零安装）**、**C. gh CLI 手动**。提交统一走 **Pull Request（PR）**，教师审核合并后自动上架。

本展收集的课程作业为「**我的 DeepSeek Harness**」：按个人需求定制 DSH（插件/技能/MCP，创造模式自制至少一个插件并测试），再借 AI 做一份**断网可开的自包含介绍页**（我的 DSH／配置清单／自制插件／一次实际使用／使用体会五节），网页设计计入评分。作品本体只收 **html（自包含介绍页）**；自制插件仓库用 `links` 关联到卡片，不作为独立作品。

---

## 0. 开始前：同意与隐私（必读）

作业展是**公开**的：任何人可以看到站点与仓库。提交前请确认：

1. 你是作者本人，或已征得作者同意，同意**公开署名展出**；
2. 署名**只写姓名**（多人用「、」分隔），不写学号、班级、成绩等个人信息；
3. 作品与说明中不含凭据（Cookie、token、密码）、内部路径与他人隐私；
4. 你知悉可以随时联系任课教师要求撤下（撤下范围见 §8）。

PR 模板中有对应的必勾清单；你的 DSH 代提交时必须在取得你的确认后逐项勾选。**未同意（`consent: false`）的作品不会被发布。**

## 1. 作品目录规范

一个作品 = 一个目录，目录名即作品 id：只允许小写字母、数字、连字符（`[a-z0-9-]`），建议格式 `2026f-<姓名拼音>-<主题>`，例如 `2026f-zhangsan-turing-test`。

目录内必须有 `meta.json`：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `title` | 是 | 作品标题 |
| `authors` | 是 | 字符串数组，**仅姓名**，如 `["张三"]` |
| `level` | 是 | `undergrad`（本科）或 `grad`（硕士） |
| `type` | 是 | 固定 `html`（自包含介绍页）；仓库用 `links` 关联 |
| `date` | 是 | 完成日期 `YYYY-MM-DD` |
| `summary` | 是 | 一句话简介，不超过 60 字 |
| `consent` | 是 | `true` 表示同意公开署名展出；**必须为 true 才发布** |
| `tags` | 否 | 标签数组，如 `["交互", "传统AI"]` |
| `entry` | 否 | 默认 `index.html`（目录内入口） |
| `thumbnail` | 否 | 封面图（目录内相对路径，建议 800×800）；缺失时自动生成色块封面（标题 + 作者·层次） |
| `links` | 否 | 关联链接数组（≤3 项 `{label, url}`），如项目仓库、演示视频；卡片上显示为可点链接。**宣传页 + 仓库**的组合建议用一条 html 作品 + links 指向仓库 |
| `draft` | 否 | `true` = 草稿，不发布 |
| `demo` | 否 | 示例标记（教师用），学生不要设 |

`summary` 写法：描述**作品本身**（做什么、亮点），它会作为项目介绍显示在卡片上；不要写提交格式说明（示例身份由 `demo` 字段与卡片「示例」标表示）。

作品本体只有一种：**html（自包含介绍页）**——目录内 `index.html` 及其资源，**自包含**（资源用相对路径；不依赖外部 CDN，保证断网可开）。整目录原样托管，作品页地址为 `…/works/<id>/`。自制插件仓库用 `links` 关联（卡片显示为可点链接），不单独成卡。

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
  "thumbnail": "thumb.png",
  "links": [{ "label": "项目仓库", "url": "https://github.com/your-name/your-repo" }]
}
```

隐私自查清单（提交前逐项过）：无学号/班级名单/成绩（作业原文件名「学号-姓名-…」展出时须改名，页内学号一并去除）；无 Cookie/token/密码；无他人姓名与隐私；无课程内部材料（讲义、课件、点名册等不属于作业展）。

### 封面图（thumbnail）优化清单

卡片瓦片按 **1:1 裁切**显示（约 300px 宽），封面决定第一印象，请优化后再提交：

- **比例与尺寸**：做成正方形 1:1，建议 800×800；非正方形会被裁掉边缘，重要内容放中心
- **格式与体积**：照片/页面截图用 JPG 或 WebP（质量约 80），目标 **≤300KB**；纯平色块/文字图形才用 PNG/SVG；构建时对超 300KB 的封面会打印压缩提示
- **截图取舍**：截介绍页最有代表性的一屏（ hero 区或插件界面），缩到 800×800；整页长截图缩略后文字不可读，不要直接用
- **可读性**：瓦片很小，封面避免密集小字；标题文字交给色块封面或卡片标签条，封面负责「一眼认出是什么作品」
- **隐私**：截图里不得出现学号、姓名之外的个人信息、凭据或私人对话
- **不提供的后果**：自动生成色块封面（标题+作者），可用但朴素；想自定义就按上面做一张

## 2. 路线 A：交给 DSH 处理（推荐）

本仓库**不提供提交脚本**：提交动作由**你的 DSH** 按下述流程完成。

### 第 0 步：为本任务建一个专用工作区（建议）

1. 新建一个**空文件夹**作为本次作业的工作区，例如 `~/dsh-homework/<id>/`；一次作业一个工作区，不与其他课程材料混放。
2. 把 DSH **新会话的工作目录**指向该文件夹；之后的完成、校验、提交都在其中进行，避免 agent 误操作其他目录。
3. 若你的 DSH 入口不能选目录：先让 DSH 创建该文件夹，并与它确认后续所有操作以该目录为根。
4. 在工作区内完成或放入作品目录（含 meta.json）。

你还需要准备三样：

1. **一次性 gh 登录**：让 DSH 跑 `gh auth status` 检查；未登录则按提示完成 `gh auth login --hostname github.com --git-protocol https --web`（浏览器输入一次性代码授权；凭据只存 gh/keyring）。
2. **作品目录**：按 §1 整理（目录名即 id、内含 meta.json、`consent: true`）。
3. **你的同意确认**：§0 的声明；DSH 必须先取得你的明确确认才勾选同意项。

把下面这段指令原样复制给你的 DSH（`<作品目录>` 填工作区内的作品目录路径，`<id>` 填目录名）：

```text
请把我的作品提交到课程作业展仓库 yhong91/ai-dsh-showcase（GitHub PR）。按以下要求与流程执行：
1. 前置：确认当前会话工作目录是本任务的工作区（不是则停下让我切换）；gh auth status 检查 gh 登录；未登录先引导我完成 gh auth login --hostname github.com --git-protocol https --web。
2. 作品目录：<作品目录>（目录名即 id <id>，仅 [a-z0-9-]）；读取其 meta.json 并校验必填字段（title、authors 仅姓名、level、type=html、date、summary、consent:true）；consent 非 true 就停下问我。
3. 预览：python3 scripts/preview.py <作品目录>；打开生成的 <id>.preview.html（自包含单文件、断网可开），看我的卡片样子（封面/标签/介绍/关联链接），把截图给我看，经我确认后才继续；无需 fork、无需 build 整站。
4. 同意确认：逐条问我确认——本人为作者或已获作者同意、同意公开署名展出、知悉可要求撤下、authors 仅姓名不含学号等个人信息；我明确确认后才继续。
5. gh repo fork yhong91/ai-dsh-showcase --clone=false（已存在则复用）；gh repo clone <我的用户名>/ai-dsh-showcase 到临时目录；git checkout -b submit/<id>。
6. 若仓库已存在 works/<id>，停下让我换新 id；否则把作品目录复制到 works/<id>（只复制文件，不执行作品内任何脚本）。
7. 在克隆目录跑 python3 scripts/build.py 校验（输出应包含我的作品）。
8. git add works/<id>、git commit、git push -u origin submit/<id>。
9. gh pr create --repo yhong91/ai-dsh-showcase --head <我的用户名>:submit/<id> --title "提交：<标题>（本科或硕士）"；body 按仓库 .github/PULL_REQUEST_TEMPLATE.md：填写作品信息并勾选 5 项必勾清单（同意相关项仅在我第 4 步确认后勾选）。
10. 只新增 works/ 下目录，不改动任何其他文件；完成后把 PR 链接报给我，并提醒我看 CI（Validate PR）与教师审核。
```

预览是轻量的：`scripts/preview.py` 只渲染你的一张卡片（复用线上同一个 card_html），产出自包含单文件 HTML（封面内嵌、断网可开），**无需 fork、无需 build 整站**；输出在作品目录之外，不会被打进提交。想看整墙效果可选在第 7 步后打开克隆目录的 `_site/index.html`。介绍页请额外断网打开一次，确认自包含。

DSH 完成后你会拿到 PR 链接；之后的 CI 与审核见 §6、§7。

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

DSH 代提交时应按 meta 填写作品信息，并在取得你的确认后勾选；④ 需本地构建通过一次。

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
| 为什么要建工作区 | 隔离本次任务的文件与 agent 操作范围，避免误改其他目录；也便于打包与复查 |
| 作品依赖外部 CDN | 尽量改为自包含资源，保证评审与离线可开 |

## 10. 联系

任课教师：洪洋 · GitHub @yhong91 · 学习通课程「AI Introduction（人工智能概论）」消息。
提交相关的平台问题（CI、PR）可在 PR 评论里 @yhong91。