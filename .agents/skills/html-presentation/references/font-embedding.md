# 内嵌 WOFF2 字体提取与子集化流程

本站点使用的 `FZJuZhenXinFang-R-JF`（方正聚珍新仿简繁）与 `Comic Sans MS` 不在公开 Web 字体 CDN 上提供，必须从本机或关联 macOS 主机的源 `.ttf` 按页面实际字符集子集化为 `.woff2`，随站点部署到 `fonts/` 目录。

## 1. 源字体清单

| 站点输出文件 | 字体角色 | 字重范围 | 本机默认源路径（Linux） | macOS 源路径 |
|---|---|---|---|---|
| `fonts/fz-juzhen.woff2` | 中文与全角标点 | `100 900` | `~/.local/share/fonts/fangzhengjuzhenxinfang.ttf` | `~/Library/Fonts/fangzhengjuzhenxinfang.ttf` |
| `fonts/comic-sans.woff2` | 英文与数字常规 | `400` | `~/.local/share/fonts/Comic Sans MS.ttf` | `/System/Library/Fonts/Supplemental/Comic Sans MS.ttf` |
| `fonts/comic-sans-bold.woff2` | 英文与数字粗体 | `500 900` | `~/.local/share/fonts/Comic Sans MS Bold.ttf` | `/System/Library/Fonts/Supplemental/Comic Sans MS Bold.ttf` |

> 授权规范：上述字体为商业或操作系统授权字体，保存在本机未入库目录 `~/.local/share/fonts/`（脚本也会优先检查 skill 私有目录 `assets/fonts/`，二者均已 gitignore），禁止提交到公开 Git 仓库。每次构建静态站点时按实际字符集本地子集化为 `.woff2` 写入 `<site-dir>/fonts/`。

## 2. HTML 中的 `@font-face` 与 Preload 模板

根目录页面（`index.html`）设 `PREFIX = "fonts"`；子目录单图页（`diagrams/*.html`）设 `PREFIX = "../fonts"`：

```html
<link rel="preload" href="{PREFIX}/fz-juzhen.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{PREFIX}/comic-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{PREFIX}/comic-sans-bold.woff2" as="font" type="font/woff2" crossorigin>
```

```css
@font-face {
  font-family: 'ComicSansEmbed';
  src:
    url('{PREFIX}/comic-sans.woff2') format('woff2'),
    local('Comic Sans MS'),
    local('Comic Sans');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: 'ComicSansEmbed';
  src:
    url('{PREFIX}/comic-sans-bold.woff2') format('woff2'),
    local('Comic Sans MS Bold'),
    local('Comic Sans MS');
  font-weight: 500 900;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: 'FZJuZhenEmbed';
  src:
    url('{PREFIX}/fz-juzhen.woff2') format('woff2'),
    local('FZJuZhenXinFang-R-JF'),
    local('方正聚珍新仿简繁'),
    local('FZJuZhenXinFang-R-JF Regular'),
    local('FZJZJF--GBK1-0');
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}
```

## 3. 本地子集化（首选）

当三个源 `.ttf` 在当前机器可用时，直接执行：

```bash
python3 scripts/subset_fonts.py <site-dir>
```

可选参数：
- `--font-dir <dir>`：指定源 `.ttf` 所在目录。
- `--out-dir <dir>`：默认写入 `<site-dir>/fonts`。
- `--extra-chars "<text>"`：补充动态 JS 文本中可能出现但未写入静态 HTML 的中文字符。
- `--extract-only --out-chars /tmp/site-chars.txt`：仅提取站点实际渲染字符，不运行 `pyftsubset`。
- `--verify`：仅校验 `--out-dir`（默认 `<site-dir>/fonts`）下三个 `.woff2` 的 `wOF2` 魔数并输出大小和 SHA-256（例：`python3 scripts/subset_fonts.py <site-dir> --verify`）。

底层 `pyftsubset` 规则：
- 中文（`fz-juzhen.woff2`）：仅包含站点全部非 ASCII 字符（汉字、全角标点、箭头符号等），保留 `--layout-features='*'`，`--flavor=woff2`。
- 英文常规与粗体（`comic-sans.woff2`、`comic-sans-bold.woff2`）：覆盖全部可打印 ASCII（`U+0020-007E`）加常用非 CJK 标点符号（`·×—–‘’“”←→↗`），确保搜索输入、主题切换文案和表格数字不会缺字。

## 4. 无头 Linux 主机通过关联 macOS 提取（备用流程）

如果当前运行在未缓存源 TTF 的 Linux 开发机，且已通过 T3 Code 关联用户的 macOS 环境（用 `t3_environment_links` 查看 `status: "reachable"` 的环境，例如 `work`）：

1. 在 Linux 上先提取字符清单：
   ```bash
   python3 scripts/subset_fonts.py <site-dir> --extract-only
   ```
2. 向 macOS 环境派发子任务（`delegate_task` 指定 `target.environmentId`）：
   - 在 macOS 上写入字符文件，运行 `uvx --from 'fonttools[woff]' pyftsubset` 生成三个 `.woff2`。
   - 将三个 `.woff2` 打包为 `/tmp/site-fonts.zip`，打印每个文件与 zip 的字节数和 SHA-256。
   - **关键限制**：工具输出超过约 8 KB 会被截断。将 zip 的 base64 按 **每片 `<= 6500` 字节**（例如 `split -b 6500 -d`）切片，每条命令仅输出 1 片并包裹显式边界标记：
     ```text
     ==C00==
     <base64 payload>
     ==E00==
     ```
3. 在 Linux 上读取分片、拼接解码、还原 `<site-dir>/fonts/*.woff2`，严格校验：
   - 分片序号连续无缺漏、输出无 `[Earlier output truncated]`；
   - `zip` 字节数与 SHA-256 与 macOS 端一致；
   - 三个 `.woff2` 均以 `b'wOF2'` 开头且字节数与 SHA-256 一致。
4. 一次性提速建议：将 macOS 的三个源 `.ttf` 复制到 Linux 的 `~/.local/share/fonts/` 后，后续每次站点生成都可直接在本地秒级完成，无需跨机传输。
