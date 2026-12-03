# 接口契约 · ai-dsh-showcase

所有实现者（含 agent）必须遵守本契约。仓库根：`/Users/yang/workspace/teaching/ai_intro/ai-dsh-showcase`。
设计依据：`.taste-skill/notes.md`（文案 deck 全文）、`.taste-skill/direction.json`（方向单）。
技能规则：`/Users/yang/.dsh/skills/magpie-skills/.skills/design-taste-frontend/SKILL.md`（house rules）。

## 目录与写_scope（互不重叠）

| 路径 | 负责人 |
| --- | --- |
| `site/index.html`、`site/assets/styles.css`、`site/assets/main.js` | strong-worker |
| `scripts/build.py`、`site/viewer.html`、`.github/workflows/pages.yml`、`works/**` | standard-worker |
| `README.md`、`AGENTS.md`、`.gitignore`、teaching 根 AGENTS.md 登记 | light-worker |
| `site.config.json`、`assets/**`、`.taste-skill/**`、`docs/**`、集成与部署 | lead |

集成阶段 lead 可修改任何文件；worker 完成后不要越界改他人文件。

## site.config.json（lead 已写，只读）

字段：siteTitle、tagline、term、teacher、teacherUrl、repoUrl、levels{undergrad,grad:{label,course}}、types{html,file,link:{label}}。见仓库根文件。course 统一为「AI Introduction（人工智能概论）」（2026-12-03 用户确认）；undergrad/grad 为层次而非两门课。学生提交详细指南见 `docs/SUBMISSION.md`（lead 维护）。

## works/<id>/meta.json

- 必填：`title`、`authors`（字符串数组，仅姓名）、`level`（undergrad|grad）、`type`（html|file|link）、`date`（YYYY-MM-DD）、`summary`（≤60 字）、`consent`（bool）
- 可选：`tags`（数组）、`entry`、`thumbnail`（目录内相对路径）、`links`（≤3 项 {label, url(http(s))}，卡片显示为关联链接，如项目仓库）、`draft`（默认 false）、`demo`（默认 false）
- `id` = 目录名，限 `[a-z0-9-]`
- `consent != true` 或 `draft == true` → 不发布，build 跳过并打印提示
- html：`entry` 默认 `index.html`，须存在；整目录原样复制到 `_site/works/<id>/`
- file：`entry` 必填且为目录内文件；复制目录并由 `site/viewer.html` 生成 `_site/works/<id>/view.html`
- link：`entry` 必填 http(s) URL；不复制目录；卡片直接外链
- thumbnail 存在则随目录复制；缺失时 build 生成 `_site/works/<id>/cover.svg`：flat 色块 + 标题 + 作者·层次身份行（**不含 summary**；summary 只出现在卡片介绍行），色板轮换，800×800

## scripts/build.py

- 仅 Python 标准库，3.9+ 兼容；命令 `python3 scripts/build.py`（可选 `--out DIR`，默认 `_site`；可选 `--template PATH` 覆盖默认 `site/index.html`，供模板未就绪时用 `.tmp/` 最小模板自测）
- 流程：读 config → 扫描校验 works（缺必填/非法枚举/entry 缺失/id 重复 → 非零退出并报错）→ 清空重建 out → 复制 `site/assets/**`→`out/assets/`、`assets/*.jpg`→`out/assets/img/` → 按类型处理作品 → 写 `out/works.json` → 渲染 `site/index.html`→`out/index.html` → 打印统计（发布 N：本科 X / 硕士 Y；跳过 M）
- 排序：`demo` 升序、`date` 降序、`id` 升序
- `works.json`：`[{id,title,authors,level,type,tags,summary,date,demo,url}]`；url：html=`works/<id>/`，file=`works/<id>/view.html`，link=`entry`
- 模板槽为字面 `{{NAME}}` 替换（str.replace，不用模板引擎）

## index.html 槽（strong-worker 留槽，build 填）

`{{SITE_TITLE}}` `{{TERM}}` `{{TEACHER}}` `{{TEACHER_URL}}` `{{REPO_URL}}` `{{CONFIG_JSON}}` `{{WORKS_JSON}}` `{{TILES_HTML}}` `{{COUNT_ALL}}` `{{COUNT_UG}}` `{{COUNT_GR}}` `{{YEAR}}`

- `{{CONFIG_JSON}}`/`{{WORKS_JSON}}` 放入 `<script type="application/json" id="site-config">` / `id="works-data"`（main.js 读取；JSON 内 `</script` 须转义为 `<\/`）
- 计数不含征集卡

## 卡片 HTML（build 生成；styles.css 按此实现）

```html
<article class="tile" data-level="undergrad" data-type="html" data-demo="true"
         data-search="标题 作者 标签 摘要 的小写拼接">
  <a class="tile__media" href="works/<id>/" target="_blank" rel="noopener">
    <img class="tile__img" src="works/<id>/thumb.png" alt="《标题》作品预览" width="800" height="800" loading="lazy">
  </a>
  <div class="tile__strip" data-pair="0">
    <p class="tile__row tile__row--meta"><span>本科</span><span>网页</span><span>示例</span><span>2026-12</span></p>
    <p class="tile__row tile__row--author">示例作品</p>
    <p class="tile__row tile__row--summary">一句话简介（line-clamp 2）</p>
    <p class="tile__row tile__row--links"><a …>关联链接</a>…</p>  <!-- 仅 meta.links 存在时 -->
  </div>
</article>
```

- html/link 的 media 新标签打开；file 的 media href=`works/<id>/view.html` 且不加 target
- meta 行四值 space-between：层次 / 类型 / 示例（仅 demo）/ YYYY-MM；非 demo 时第三值省略（三值）
- author 行：authors 以「、」连接
- `data-pair` 0–3 按发布序号轮换；四组配色（strip 背景/文字）：
  0: `#333231`/`#eeecea` 1: `#cdc3b6`/`#333231` 2: `#5c6b54`/`#ffffff` 3: `#e4e1dd`/`#333231`
- 征集卡（build 追加末尾）：

```html
<article class="tile tile--call" data-level="all" data-type="call">
  <div class="tile__call">
    <div class="tile__call-text">
      <p class="tile__call-title">下一件作品是你的</p>
      <p>用 DSH 完成作业后，按提交指南打包发给老师。审核与同意之后，它会署名挂在这里。</p>
      <a class="tile__call-link" href="#how">看提交指南</a>
    </div>
    <img class="tile__call-img" src="assets/img/electronic-module-….jpg" alt="…" width="1936" height="1283" loading="lazy">
  </div>
</article>
```

- `.tile--call` 跨 2 列（grid-column: span 2），实色面板（field-1），无图

## 筛选交互（main.js）

- `.filter__btn[data-filter="all|undergrad|grad"]`，aria-pressed 切换；搜索框 `#work-search`；计数 `#filter-count`（文案 `N 件在展`）
- 不匹配瓦片加 `hidden`；征集卡仅 filter=all 且搜索为空时显示
- 无 JS：全部瓦片可见（fallback）；按钮为真 `<button type="button">`
- 搜索对 `data-search` 做子串匹配（输入 trim 小写）

## site/viewer.html 槽（standard-worker）

`{{SITE_TITLE}}` `{{TITLE}}` `{{AUTHORS}}` `{{LEVEL_LABEL}}` `{{COURSE}}` `{{DATE}}` `{{SUMMARY}}` `{{FILE_URL}}` `{{FILE_NAME}}` `{{FILE_KIND}}`（image|pdf|other）`{{BACK_URL}}`（`../../index.html`）
- image → `<img>`；pdf → `<iframe>` + 下载链接；other → 下载链接
- 自包含内联 `<style>`，token 值与下相同；不依赖 styles.css

## 设计 token（两页共用值）

```css
--bg:#eeecea; --surface:#e4e1dd; --ink:#333231; --muted:#6b6763;
--accent:#5c6b54; --accent-ink:#ffffff; --field-1:#cdc3b6; --field-1-ink:#333231;
--step-small:clamp(0.8125rem,0.79rem + 0.1vw,0.875rem);
--step-body:clamp(1.125rem,1.05rem + 0.3vw,1.3125rem);
--step-lead:clamp(1.25rem,1.1rem + 0.7vw,1.625rem);
--step-head:clamp(2rem,1.3rem + 3.2vw,4rem);
--step-display:clamp(1.75rem,1.2rem + 1.4vw,2.375rem);
```

字体栈：`'Zilla Slab','Noto Serif SC','Songti SC','SimSun',serif`；Google Fonts：Zilla Slab 400;500;600 + Noto Serif SC 400;500;600;700。
圆角一律 0；按钮 flat accent 填充方形；无渐变、无静置阴影、无 1px 细线、无 monospace（代码块除外）、无 emoji、无 eyebrow、无 01/02/03 编号。
外边距一对：桌面 28px、手机 16px；section 间距桌面 120–240px。

## 图片引用（index）

- `assets/img/arthur-burks-viewing-a-display-on-the.jpg`（英雄，1920×1266，fetchpriority=high，不加 lazy）
- `assets/img/330-psa-80-60-usn-710739-20897323365.jpg`（intro，1920×1503）
- `assets/img/memory-drum-powers-samas-punch-card-computer.jpg`（邮票，1261×1504）
- alt 与 credit 文案见 notes.md §5/§6

## .github/workflows/pages.yml

on: push(main) + workflow_dispatch；permissions: contents read / pages write / id-token write；concurrency group pages cancel-in-progress；
jobs: build（ubuntu-latest，actions/checkout@v4，actions/setup-python@v5 python-version 3.11，run `python scripts/build.py`，actions/upload-pages-artifact@v3 path `_site`）→ deploy（needs build，environment github-pages，actions/deploy-pages@v4）。

## 提交链（GitHub PR，2026-12-03 用户选定）

- `build.py --strict`：consent/draft 的「跳过」变为校验错误（非零退出），供 PR CI 使用；默认行为不变。
- `.github/workflows/validate.yml`：on pull_request；范围守卫（diff 全为 works/ 下新增，无 D/M）+ `build.py --strict`。
- 学生提交由学生自己的 DSH 按 `docs/SUBMISSION.md` §2 指令流程执行（校验 → fork → 分支 → 复制 → push → PR）；仓库不提供提交脚本（2026-12-03 用户确认）。
- `.github/PULL_REQUEST_TEMPLATE.md`：填写区 + 同意/隐私/范围必勾清单。

## 验收

- `python3 scripts/build.py` 零依赖跑通，`_site/index.html` 可直接 file:// 打开（字体网络失败除外）无 console 错误
- 全部文字 ≥13px、正文 ≥16px；任何标题任意宽度 ≤2 行
- lint/inspect 由 lead 统一跑；worker 交付前自查 house rules