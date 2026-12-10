---
name: html-presentation
description: >-
  Personal HTML presentation style and build workflow for technical reports,
  code-review atlases, architecture walkthroughs, and diagram sites. Applies
  the claude.dev editorial visual system (dark default with live light/dark
  switching, sharp 0px figure frames, sticky hairline nav with blinking caret,
  8-column hairline index with category tabs and `/` search, inline content
  stream with sticky monospaced `└ ` tree TOC, and hairline notes ledger)
  paired with self-hosted WOFF2 subsetted Comic Sans MS (Latin),
  FZJuZhenXinFang-R-JF / 方正聚珍新仿简繁 (CJK), and Geist Mono (code/meta)
  typography, plus automated SVG geometry and font audits. Use whenever the
  user asks to present, style, build, or publish HTML pages, diagram atlases,
  or web-based review artifacts.
---

# HTML 呈现规范（claude.dev 风格 + 内嵌字体）

本 skill 定义生成技术专栏、代码评审图谱、架构说明页等静态 HTML 站点时的视觉系统、字体内嵌管线和发布前校验流程。

## 1. 核心视觉规范

完整 CSS token、SVG 语义变量和组件样式见 [references/design-tokens.md](references/design-tokens.md)，可直接复用的页面骨架见 [assets/page-shell.html](assets/page-shell.html)。

### 配色与双主题
- 默认深色主题（`:root`）：背景 `#141413`、抬升面 `#1a1a18`、面板 `#1e1d1b`、正文 `#faf9f5`、次文 `#b0aea5` / `#87867f`、强调色 `#d97757`、链接色 `#82aaff`、细线 `rgba(250, 249, 245, 0.09)`。
- 浅色主题（`@media (prefers-color-scheme: light)` 及 `:root[data-scheme="light"]`）：背景 `#faf9f5`、抬升面 `#f1efe8`、正文 `#141413`、次文 `#4c4b45` / `#6b6a64`、强调色 `#a94e2f`（满足 WCAG AA 5.6:1 对比度）、链接色 `#3065d7`。
- 全部内联 SVG 必须通过 CSS 变量（`var(--d-paper)`、`var(--d-ink)`、`var(--d-accent)` 等）引用颜色，确保深浅主题切换时页面与图表同步换肤。

### 版式与组件
- 采用长文专栏 + 内联图表流，不使用左侧边栏加 `iframe` 切换的布局。
- 顶部吸顶细线导航（`.nav`）：等宽路径标题 + 闪烁陶土色方块光标（`.caret`）+ 范围标签 + `LIGHT / DARK` 主题切换按钮（结果写入 `localStorage`）。
- 顶部概要区（`.hero`）：等宽大写眉标、主标题、导语和细线分隔的等宽数字统计栏（`tabular-nums`）。
- 8 列细线索引表（`.post-list`）：上方配分类标签筛选与 `/` 快捷键实时搜索（`Escape` 清空），同时过滤索引行和正文对应章节。
- 双栏正文布局（`.editorial-grid`）：左侧按阅读顺序内联展开章节，右侧吸顶等宽树状目录（`.toc`，每项前缀 `└ `，配合 `IntersectionObserver` 滚动高亮和 `#01` 锚点直达）。
- 锐利 0px 图框（`figure.fig`）：`border: 1px solid var(--line-soft)`、`border-radius: 0`，含抬升顶栏 `.fig-head`（标题、元信息、`STANDALONE ↗` 单图链接）、局部 `overflow-x: auto` 图表容器与底栏 `figcaption`。
- 细线评审要点栏（`.notes-grid`）：不等宽分栏（3 栏 `1.15fr 1fr 0.95fr`，2 栏 `1.1fr 0.9fr`）、`0px` 圆角、6px 方形色点、`—` 列表前缀，禁止圆角卡片和 `box-shadow`。

### 字体排印
- 英文与数字（标题、正文、图表节点名）：`Comic Sans MS`（`ComicSansEmbed`，常规 `400` 与粗体 `500–900`）。
- 中文与全角标点（标题、正文、图表中文标签）：方正聚珍新仿简繁（`FZJuZhenXinFang-R-JF` / `FZJuZhenEmbed`，源文件 `fangzhengjuzhenxinfang.ttf`）。
- 技术元信息与代码（路径、端点、端口、眉标、箭头标注、导航、TOC）：`Geist Mono`，中文回退 `FZJuZhenEmbed`。
- 禁止引入 `Noto Serif TC`、`Noto Sans TC`（会导致简体中文繁简字形混排）及 `JetBrains Mono`。
- 中文字体与 `Comic Sans MS` 必须子集化为 `.woff2` 随站点打包到 `fonts/`，通过 `@font-face` 与 `<link rel="preload" as="font" type="font/woff2" crossorigin>` 加载，确保未安装本机字体的设备一致渲染。

## 2. 端到端构建流程

### 步骤 1：规划页面与图表
1. 如果页面包含架构图、时序图、状态机、Schema 等技术图表，同时加载 `diagram-design` skill 遵守图表选型、正交连线、复杂度预算与 `self_check.py` 规则，但配色和字体按本 skill 的 `claude.dev` 变量和内嵌字族执行。
2. 规划站点目录结构：
   ```text
   <site-dir>/
   ├── index.html          # claude.dev 专栏主页面（内联全部 SVG，引用 fonts/*.woff2）
   ├── diagrams/           # 可选：每张图的独立单页（无脚本，引用 ../fonts/*.woff2）
   │   ├── 01-*.html
   │   └── ...
   └── fonts/              # 按当前站点字符集子集化的 WOFF2 文件
       ├── fz-juzhen.woff2
       ├── comic-sans.woff2
       └── comic-sans-bold.woff2
   ```
3. 估算 SVG 文本宽度时按 `Comic Sans MS` 更宽的拉丁字宽预留空间：拉丁字符按 `0.70em`（等宽 `0.62em`），中文与全角标点按 `1.0em`，节点尺寸按 4px 网格向上取整，每个独立节点底层的遮罩矩形添加 `data-node-mask="1"` 便于自动审计。
4. 主页面内联多张 SVG 时，为每张图的 `<marker>`、`<title>`、`<desc>` 等 `id` 添加唯一前缀，避免 DOM ID 冲突。

### 步骤 2：生成 HTML 并子集化内嵌字体
1. 先生成完整的 `index.html` 与全部 `diagrams/*.html`（包含 `<link rel="preload">` 和 `@font-face` 声明，根目录使用 `fonts/*.woff2`，`diagrams/` 下使用 `../fonts/*.woff2`）。
2. 运行 [scripts/subset_fonts.py](scripts/subset_fonts.py) 提取站点实际字符并本地子集化：
   ```bash
   python3 scripts/subset_fonts.py <site-dir>
   ```
   - 脚本会自动扫描 `<site-dir>` 下全部 HTML/SVG 的渲染字符（含 CSS `content:` 并反转义 HTML 实体），按顺序查找 `assets/fonts/`（如有本地覆盖）、`~/.local/share/fonts/`（Linux 默认源目录）及 macOS 系统/用户字体目录，通过 `pyftsubset` 或 `uvx --from 'fonttools[woff]' pyftsubset` 在本地直接生成三个 `.woff2` 文件，并校验 `wOF2` 魔数与 SHA-256。
3. 仅当更换到尚未同步源 TTF 的新机器时，按 [references/font-embedding.md](references/font-embedding.md) 一次性从 macOS 同步源字体到 `~/.local/share/fonts/`。
4. 禁止将商业/授权字体文件（`.ttf`/`.otf`/`.woff2`）提交到公开 Git 仓库。

### 步骤 3：质量门禁审计
发布或交付前必须运行 [scripts/audit_site.py](scripts/audit_site.py)（以及有独立图页时的 `diagram-design/scripts/self_check.py`）：

```bash
python3 scripts/audit_site.py <site-dir>
```

通过条件：
- SVG 节点文本溢出数为 0，文本重叠数为 0；
- 所有 HTML 页面内 DOM `id` 重复数为 0；
- 未出现 `Noto Serif TC` / `Noto Sans TC` 引用；
- 未出现 `.editorial-grid { grid-template-columns: 1fr; }`（窄屏必须用 `minmax(0, 1fr)` 并为 `#sections-root`/`.diagram-section`/`.notes-grid`/`.note-col` 设置 `min-width: 0`，保证 390px 视口无整页横滚）；
- 页面引用的全部 `.woff2` 字体均存在且通过 `wOF2` 魔数校验；
- 每张 `<svg>` 具备 `role="img"`、`aria-labelledby`、`<title>`、`<desc>`。

### 步骤 4：T3 内联展示 vs 静态站点发布（按需）
- **在 T3 Code 内联渲染（`html_preview` / `html_render`）**：T3 沙箱会拦截相对路径 `fonts/*.woff2`（`ERR_ACCESS_DENIED`）。运行 [scripts/inline_for_t3.py](scripts/inline_for_t3.py) 一键生成内联 data-URI 单文件再交给 `html_preview`：
  ```bash
  python3 scripts/inline_for_t3.py <site-dir>/index.html /tmp/preview-inline.html
  ```
- **发布到静态托管**：
  1. 构建脚本与拆片（`_build/`、`parts/`）放在 `<site-dir>` 之外；**任何正文或 SVG 文案修改后必须重跑 `subset_fonts.py`**；在 `<site-dir>` 内只将 `index.html`、`diagrams/`（如有）和 `fonts/` 打包为 zip。
  2. 发布前先检查目标托管平台的 slug 是否已被占用，若已占用则追加 `-<topic|date>` 后缀，避免误覆盖已有站点。
  3. 发布完成后执行 HTTP 验证：
     - 对 `/` 及各单图页确认状态码为 `200` 且包含核心标题/章节标记（注：部分托管平台会向 HTML 注入运行时脚本，因此 HTML 响应字节数不必与本地严格相等）；
     - 对 `/fonts/fz-juzhen.woff2`、`/fonts/comic-sans.woff2`、`/fonts/comic-sans-bold.woff2` 确认状态码为 `200`、字节数与本地完全一致、以 `wOF2` 魔数开头且 `Content-Type` 为 `font/woff2`。
