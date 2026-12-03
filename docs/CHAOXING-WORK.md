# 学习通作业正文源文 · 「我的 DeepSeek Harness」：用 PR 提交你的作品

> 本文件是学习通作业说明的**平台适配源文**（课程：AI Introduction（人工智能概论），本科与硕士各发放一条）。
> 写入方式：课堂助手「课程作业」→ 写入作业库（upload_homework.py 渲染：单道简答题 100 分；Markdown 超链接会被剥掉，故 URL 一律纯文本；代码块转纯文本段落、可整段复制）。
> 发放与作答时间由教师在学习通设置。状态：**草案，未写入作业库**（等教师确认）。
> 通用详细版见 docs/SUBMISSION.md；本文件与其 §2 指令块保持同步。

## 一、交什么

把课程作业「我的 DeepSeek Harness」（个性化 DSH + 自制插件 + 断网可开的自包含介绍页）整理成一个**作品目录**：目录名即 id（小写字母/数字/连字符，建议 2026f-姓名拼音-mydsh），内含 meta.json 与作品文件。作品本体只收 html（自包含介绍页）；自制插件仓库用 links 关联到卡片。作业原文件名含学号，展出时须改名并去除页内学号。

meta.json 必填：title（标题）、authors（仅姓名数组）、level（undergrad 本科 / grad 硕士）、type（html 网页 / file 单文件 / link 外链）、date（YYYY-MM-DD）、summary（≤60 字，写作品本身，会显示在作品卡片上作为项目介绍）、consent（true 才发布）。可选：tags、entry、thumbnail、links（关联仓库等链接，≤3 项）、draft。

三种类型：html = 自包含网页目录（index.html + 相对路径资源）；file = PDF/图片等单文件；link = 你自己仓库或页面的 URL。

## 二、操作流程（按顺序做）

1. **建工作区**：新建一个空文件夹作为本次作业专用工作区（例如 ~/dsh-homework/你的id/），一次作业一个工作区；把 DSH 新会话的工作目录指向它。若入口不能选目录，先让 DSH 建文件夹并确认后续操作以它为根。
2. **完成作品**：在工作区内完成或放入作品目录与 meta.json；确认同意后再把 consent 设为 true。
3. **一次性 gh 登录**：让 DSH 跑 gh auth status 检查；未登录按提示完成 gh auth login --hostname github.com --git-protocol https --web（浏览器输入一次性代码授权）。
4. **复制指令**：把下面第三节的指令块**整段复制**发给你的 DSH（替换两处占位）。
5. **确认同意**：逐条回答 DSH 的同意确认；完成后拿到 PR 链接。
6. **等审核**：CI（Validate PR）变绿、教师审核合并后，作品自动上架到作业展站点。
7. **回填作答**：回到本作业作答区，按第六节格式填写 PR 链接、姓名、作品标题。

## 三、复制给 DSH 的指令块（整段复制）

```text
请把我的作品提交到课程作业展仓库 yhong91/ai-dsh-showcase（GitHub PR）。按以下要求与流程执行：
1. 前置：确认当前会话工作目录是本任务的工作区（不是则停下让我切换）；gh auth status 检查 gh 登录；未登录先引导我完成 gh auth login --hostname github.com --git-protocol https --web。
2. 作品目录：<作品目录>（目录名即 id <id>，仅 [a-z0-9-]）；读取其 meta.json 并校验必填字段（title、authors 仅姓名、level、type=html、date、summary、consent:true）；consent 非 true 就停下问我。
3. 同意确认：逐条问我确认——本人为作者或已获作者同意、同意公开署名展出、知悉可要求撤下、authors 仅姓名不含学号等个人信息；我明确确认后才继续。
4. gh repo fork yhong91/ai-dsh-showcase --clone=false（已存在则复用）；gh repo clone <我的用户名>/ai-dsh-showcase 到临时目录；git checkout -b submit/<id>。
5. 若仓库已存在 works/<id>，停下让我换新 id；否则把作品目录复制到 works/<id>（只复制文件，不执行作品内任何脚本）。
6. 在克隆目录跑 python3 scripts/build.py 校验（输出应包含我的作品）；通过后 git add works/<id>、git commit、git push -u origin submit/<id>。
7. gh pr create --repo yhong91/ai-dsh-showcase --head <我的用户名>:submit/<id> --title "提交：<标题>（本科或硕士）"；body 按仓库 .github/PULL_REQUEST_TEMPLATE.md：填写作品信息并勾选 5 项必勾清单（同意相关项仅在我第 3 步确认后勾选）。
8. 只新增 works/ 下目录，不改动任何其他文件；完成后把 PR 链接报给我，并提醒我看 CI（Validate PR）与教师审核。
```

## 四、同意与隐私（必读）

作业展公开（任何人可见站点与仓库）。提交即表示：你为作者或已获作者同意并同意公开署名展出；署名仅姓名，不含学号/班级/成绩；作品不含凭据与他人隐私；你知悉可随时联系任课教师要求撤下（站点与仓库当前版本移除，历史清理另行处理）。未同意（consent 非 true）的作品不会发布。

## 五、网址（纯文本，复制使用）

仓库 https://github.com/yhong91/ai-dsh-showcase
站点 https://yhong91.github.io/ai-dsh-showcase/
详细指南 https://github.com/yhong91/ai-dsh-showcase/blob/main/docs/SUBMISSION.md

## 六、作答区填什么

PR 链接：
姓名：
作品标题：

评分：教师核对 PR 与 CI、确认同意与隐私后合并上架，再在本作业给分。只交链接不交作品文件；作品本体在 GitHub PR 里。