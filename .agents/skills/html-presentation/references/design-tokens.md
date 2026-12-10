# claude.dev 风格设计系统规范

本文件给出 `claude.dev` 专栏视觉系统、双主题 CSS token、SVG 语义变量和组件约束的权威定义。

## 1. CSS 颜色 Token

深色为 `:root` 默认主题；浅色通过 `@media (prefers-color-scheme: light)`（当未显式锁定 `data-scheme="dark"`）与 `:root[data-scheme="light"]` 同时生效。

| Token | 用途 | Dark（默认） | Light |
|---|---|---|---|
| `--bg` | 页面主背景 | `#141413` | `#faf9f5` |
| `--bg-raised` | 图框顶底栏、要点栏背景 | `#1a1a18` | `#f1efe8` |
| `--bg-panel` | 内联代码底色、次级面板 | `#1e1d1b` | `#ece9e0` |
| `--ink` | 主正文、主描边 | `#faf9f5` | `#141413` |
| `--ink-2` | 次正文、导语、导航副标题 | `#b0aea5` | `#4c4b45` |
| `--ink-3` | 眉标、元信息、图注、目录标题 | `#87867f` | `#6b6a64` |
| `--ink-4` | 树形前缀 `└ `、列表破折号、占位符 | `#5e5d59` | `#a8a69d` |
| `--accent` | 焦点强调色（陶土橙，每图 <= 2 处） | `#d97757` | `#a94e2f` |
| `--accent-deep` | 深强调色 | `#c15f3c` | `#8f3f24` |
| `--link` | 外部调用连线、链接强调 | `#82aaff` | `#3065d7` |
| `--line` | 主细线边框 | `rgba(250, 249, 245, 0.16)` | `rgba(20, 20, 19, 0.20)` |
| `--line-soft` | 常规分割线、图框边框 | `rgba(250, 249, 245, 0.09)` | `rgba(20, 20, 19, 0.11)` |
| `--hover-row` | 索引行悬停底色 | `rgba(250, 249, 245, 0.043)` | `rgba(20, 20, 19, 0.045)` |

> 浅色 `--accent` 使用 `#a94e2f` 而非原色 `#d97757`，确保在 `#faf9f5` 背景上达到 WCAG AA 5.6:1 文本对比度。

## 2. 内联 SVG 语义变量（`--d-*`）

SVG 元素一律使用 `var(--d-*)`，禁止硬编码单一主题的十六进制颜色。

| SVG 变量 | Dark | Light | 用途 |
|---|---|---|---|
| `--d-paper` | `#141413` | `#faf9f5` | 画布底色、节点遮罩、箭头标签遮罩 |
| `--d-paper-2` | `#1c1b19` | `#ffffff` | 常规服务端节点底色（`backend`） |
| `--d-panel` | `#22211e` | `#f1efe8` | 嵌套面板底色 |
| `--d-ink` | `#faf9f5` | `#141413` | 节点主名称、常规节点描边 |
| `--d-muted` | `#b0aea5` | `#4c4b45` | 副标签、默认箭头、存储节点描边 |
| `--d-soft` | `#8f8e86` | `#6b6a64` | 区域标签、箭头注释、输入节点描边 |
| `--d-rule` | `rgba(250, 249, 245, 0.12)` | `rgba(20, 20, 19, 0.12)` | 内部细分割线 |
| `--d-rule-solid` | `rgba(250, 249, 245, 0.28)` | `rgba(20, 20, 19, 0.30)` | 徽章边框、基线 |
| `--d-accent` | `#d97757` | `#a94e2f` | 焦点节点描边、主路径箭头 |
| `--d-accent-tint` | `rgba(217, 119, 87, 0.12)` | `rgba(193, 95, 60, 0.10)` | 焦点节点底色（`focal`） |
| `--d-link` | `#82aaff` | `#3065d7` | HTTP / 外部调用箭头 |
| `--d-store-fill` | `rgba(250, 249, 245, 0.05)` | `rgba(20, 20, 19, 0.045)` | 存储 / 数据库节点底色（`store`） |
| `--d-ext-fill` | `rgba(250, 249, 245, 0.03)` | `rgba(20, 20, 19, 0.025)` | 外部系统节点底色（`external`） |
| `--d-ext-stroke` | `rgba(250, 249, 245, 0.30)` | `rgba(20, 20, 19, 0.30)` | 外部系统节点描边 |
| `--d-input-fill` | `rgba(176, 174, 165, 0.10)` | `rgba(76, 75, 69, 0.09)` | 入口 / 触发器节点底色（`input`） |
| `--d-opt-fill` | `rgba(250, 249, 245, 0.02)` | `rgba(20, 20, 19, 0.02)` | 可选 / 异步节点底色（`optional`） |
| `--d-opt-stroke` | `rgba(250, 249, 245, 0.22)` | `rgba(20, 20, 19, 0.22)` | 可选 / 异步节点虚线描边（`4,3`） |
| `--d-sec-fill` | `rgba(217, 119, 87, 0.07)` | `rgba(193, 95, 60, 0.06)` | 安全边界 / 门禁底色（`security`） |
| `--d-sec-stroke` | `rgba(217, 119, 87, 0.55)` | `rgba(169, 78, 47, 0.50)` | 安全边界虚线描边（`4,4`） |
| `--d-zone-fill` | `rgba(250, 249, 245, 0.025)` | `rgba(20, 20, 19, 0.02)` | 分组区域底色 |
| `--d-zone-stroke` | `rgba(250, 249, 245, 0.12)` | `rgba(20, 20, 19, 0.12)` | 分组区域边框 |
| `--d-frame-stroke` | `rgba(250, 249, 245, 0.24)` | `rgba(20, 20, 19, 0.22)` | 时序图 alt/loop 框架描边 |
| `--d-lifeline-stroke` | `rgba(250, 249, 245, 0.20)` | `rgba(20, 20, 19, 0.20)` | 时序图生命线 |
| `--d-act-fill` | `rgba(250, 249, 245, 0.07)` | `rgba(20, 20, 19, 0.06)` | 时序图激活条底色 |
| `--d-hairline` | `rgba(250, 249, 245, 0.10)` | `rgba(20, 20, 19, 0.10)` | 图例顶部分割线 |

## 3. 字体栈与排版比例

```css
--font-sans:  'ComicSansEmbed', 'FZJuZhenEmbed', 'Comic Sans MS', 'FZJuZhenXinFang-R-JF', '方正聚珍新仿简繁', 'PingFang SC', sans-serif;
--font-serif: 'ComicSansEmbed', 'FZJuZhenEmbed', 'Comic Sans MS', 'FZJuZhenXinFang-R-JF', '方正聚珍新仿简繁', 'Songti SC', serif;
--font-mono:  'Geist Mono', 'FZJuZhenEmbed', 'FZJuZhenXinFang-R-JF', '方正聚珍新仿简繁', ui-monospace, 'SF Mono', Menlo, monospace;
```

Google Fonts 仅加载 `Geist Mono`：

```html
<link href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
```

- 基准字号：`html { font-size: 106.25%; }`（约 17px），正文 `line-height: 1.6`。
- Hero `h1`：`clamp(2rem, 3.2vw + 0.6rem, 3rem)`，`font-weight: 400`，`letter-spacing: -0.02em`，`text-wrap: balance`。
- 章节 `h2`：`clamp(1.5rem, 2.2vw + 0.5rem, 2rem)`，`font-weight: 400`，`letter-spacing: -0.015em`。
- SVG 节点名称：`12px`，`font-weight: 600`，`--font-sans`；SVG 副标签：`9px`，`--font-mono`；SVG 箭头标签与图例：`8px`，`--font-mono`，`letter-spacing: 0.06em`；SVG 类型标签：`7px`，`--font-mono`。

## 4. 关键布局尺寸与断点

- 外壳最大宽度：`.nav-in` 与 `.shell` 均为 `max-width: 1440px`，水平内边距 `2rem`（移动端 `1.25rem`）。
- 8 列索引行（`.post`）：`grid-template-columns: repeat(8, minmax(0, 1fr))`；编号与分类占 `1 / 3`，标题与路径占 `3 / 7`，元信息占 `7 / 9`。
- 正文与目录分栏（`.editorial-grid`）：`grid-template-columns: minmax(0, 1fr) 232px`，间距 `3.5rem`。
- 吸顶 TOC（`.toc`）：`position: sticky; top: 84px`，条目用 `a::before { content: "└ "; }` 呈现树形结构，当前章节高亮 `.on` 并将前缀切为 `var(--accent)`。
- 锐利图框（`figure.fig`）：`border: 1px solid var(--line-soft); border-radius: 0;`；内部 `.diagram-container` 设置 `overflow-x: auto`，`<svg>` 设置 `width: 100%; min-width: <viewBox_w>px; display: block;`。
- 断点规则：
  - `<= 1100px`：`.editorial-grid` 合并为单列，隐藏 `.toc`。
  - `<= 820px`：隐藏导航次级 `.mr-tag`，索引行和 `.notes-grid` 堆叠为单列。
  - `@media print`：隐藏 `.nav`、`.index-wrap`、`.toc`、`.fig-open`，取消 SVG 的横向滚动和 `min-width`。

## 5. 禁止模式

- 禁止左侧固定导航栏 + `iframe` 加载单页图表的结构。
- 禁止卡片圆角（如 `rounded-xl` / `rounded-2xl`）和 `box-shadow`。
- 禁止深色霓虹发光配色（青紫渐变、发光边框）。
- 禁止在单张图中超过 2 个焦点元素使用 `--accent`。
- 禁止在 `<link>` 或 CSS 中引入 `Noto Serif TC` / `Noto Sans TC` 或 `JetBrains Mono`。
