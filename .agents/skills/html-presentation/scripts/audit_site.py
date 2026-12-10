#!/usr/bin/env python3
"""Audit an HTML presentation site for typography, SVG geometry, DOM IDs, and embedded WOFF2 fonts."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

FORBIDDEN_FONTS = (
    "Noto+Serif+TC",
    "Noto Serif TC",
    "Noto+Sans+TC",
    "Noto Sans TC",
)


def _parse_num(raw: str | None, default: float = 0.0) -> float:
    if not raw:
        return default
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))", raw)
    return float(m.group(1)) if m else default


def _parse_style(style: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for decl in style.split(";"):
        if ":" not in decl:
            continue
        k, v = decl.split(":", 1)
        out[k.strip().lower()] = v.strip()
    return out


def est_text_width(text: str, font_size: float, family: str) -> float:
    mono = "Mono" in family or "monospace" in family
    adv = 0.62 if mono else 0.70  # strict wide-Latin budget for Comic Sans MS
    width = 0.0
    for ch in text:
        cp = ord(ch)
        if (
            0x2E80 <= cp <= 0x9FFF
            or 0xF900 <= cp <= 0xFAFF
            or 0xFF00 <= cp <= 0xFFEF
            or 0x3000 <= cp <= 0x303F
            or 0x2018 <= cp <= 0x201F
            or ch in "（）「」，。：·—"
        ):
            width += 1.0
        elif ch in "WMmw@%":
            width += adv * 1.25
        elif ch in "ilI1.,;:!| ":
            width += adv * 0.55
        else:
            width += adv
    return width * font_size


class _SvgBlockParser(HTMLParser):
    """Tolerant HTML5 parser for an inline <svg>...</svg> block."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.svg_attrs: dict[str, str] | None = None
        self.titles: list[str] = []
        self.descs: list[str] = []
        self.rects: list[dict[str, str]] = []
        self.texts: list[tuple[dict[str, str], str]] = []
        self._in_title = False
        self._in_desc = False
        self._title_buf: list[str] = []
        self._desc_buf: list[str] = []
        self._text_stack: list[tuple[dict[str, str], list[str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        amap = {k.lower(): (v or "") for k, v in attrs}
        if t == "svg" and self.svg_attrs is None:
            self.svg_attrs = amap
        elif t == "title":
            self._in_title = True
            self._title_buf = []
        elif t == "desc":
            self._in_desc = True
            self._desc_buf = []
        elif t == "rect":
            self.rects.append(amap)
        elif t == "text":
            self._text_stack.append((amap, []))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        amap = {k.lower(): (v or "") for k, v in attrs}
        if t == "rect":
            self.rects.append(amap)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title" and self._in_title:
            self._in_title = False
            self.titles.append("".join(self._title_buf).strip())
        elif t == "desc" and self._in_desc:
            self._in_desc = False
            self.descs.append("".join(self._desc_buf).strip())
        elif t == "text" and self._text_stack:
            amap, buf = self._text_stack.pop()
            self.texts.append((amap, "".join(buf).strip()))

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_buf.append(data)
        if self._in_desc:
            self._desc_buf.append(data)
        if self._text_stack:
            self._text_stack[-1][1].append(data)


def audit_svg_block(
    rel_name: str,
    svg_idx: int,
    svg_str: str,
    issues: list[str],
) -> None:
    parser = _SvgBlockParser()
    parser.feed(svg_str)
    parser.close()

    svg_attrs = parser.svg_attrs
    if svg_attrs is None:
        issues.append(f"{rel_name} svg#{svg_idx}: failed to locate <svg> root")
        return

    # Skip decorative inline icons explicitly hidden from assistive tech.
    if svg_attrs.get("aria-hidden", "").lower() == "true":
        return

    if svg_attrs.get("role") != "img" or not svg_attrs.get("aria-labelledby"):
        issues.append(f'{rel_name} svg#{svg_idx}: missing role="img" or aria-labelledby')

    if not any(parser.titles):
        issues.append(f"{rel_name} svg#{svg_idx}: missing non-empty <title>")
    if not any(parser.descs):
        issues.append(f"{rel_name} svg#{svg_idx}: missing non-empty <desc>")

    vb_raw = svg_attrs.get("viewbox", "").strip()
    parts = [p for p in re.split(r"[\s,]+", vb_raw) if p]
    if len(parts) != 4:
        issues.append(f"{rel_name} svg#{svg_idx}: invalid viewBox={vb_raw!r}")
        return
    vb_w, vb_h = float(parts[2]), float(parts[3])

    boxes: list[tuple[float, float, float, float]] = []
    for rect in parser.rects:
        if rect.get("data-node-mask") == "1":
            boxes.append(
                (
                    _parse_num(rect.get("x")),
                    _parse_num(rect.get("y")),
                    _parse_num(rect.get("width")),
                    _parse_num(rect.get("height")),
                )
            )

    text_boxes: list[tuple[float, float, float, float, str]] = []
    for attrib, txt in parser.texts:
        if not txt:
            continue
        style = _parse_style(attrib.get("style", ""))
        x = _parse_num(attrib.get("x"))
        y = _parse_num(attrib.get("y"))
        fs = _parse_num(attrib.get("font-size") or style.get("font-size"), 11.0)
        fam = attrib.get("font-family") or style.get("font-family", "")
        anchor = attrib.get("text-anchor") or style.get("text-anchor", "start")
        tw = est_text_width(txt, fs, fam)
        if anchor == "middle":
            x1, x2 = x - tw / 2, x + tw / 2
        elif anchor == "end":
            x1, x2 = x - tw, x
        else:
            x1, x2 = x, x + tw

        if x1 < 4 or x2 > vb_w - 4 or y < 4 or y > vb_h - 2:
            issues.append(
                f"{rel_name} svg#{svg_idx}: VIEWBOX overflow {txt!r} x=[{x1:.1f},{x2:.1f}] vb_w={vb_w}"
            )

        enclosing = [b for b in boxes if b[0] <= x <= b[0] + b[2] and b[1] <= y <= b[1] + b[3]]
        if enclosing:
            bx, by, bw, bh = min(enclosing, key=lambda b: b[2] * b[3])
            if x1 < bx + 3 or x2 > bx + bw - 3:
                issues.append(
                    f"{rel_name} svg#{svg_idx}: BOX overflow {txt!r} est_w={tw:.1f} box=({bx},{by},{bw}x{bh})"
                )

        text_boxes.append((x1, y - fs * 0.82, x2, y + fs * 0.18, txt))

    for i, a in enumerate(text_boxes):
        for b in text_boxes[i + 1 :]:
            if a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1:
                issues.append(f"{rel_name} svg#{svg_idx}: TEXT OVERLAP {a[4]!r} vs {b[4]!r}")


def audit_site(site_dir: Path, skip_fonts: bool = False) -> list[str]:
    html_files = sorted(site_dir.rglob("*.html"))
    if not html_files:
        return [f"No .html files found under {site_dir}"]

    issues: list[str] = []
    checked_fonts: set[Path] = set()

    for path in html_files:
        rel = str(path.relative_to(site_dir))
        content = path.read_text(encoding="utf-8")

        for bad in FORBIDDEN_FONTS:
            if bad in content:
                issues.append(f"{rel}: forbidden font reference {bad!r} (causes Traditional/Simplified CJK mismatch)")

        # Guard against narrow-viewport horizontal overflow caused by 1fr (= minmax(auto, 1fr)) on .editorial-grid
        if re.search(r"\.editorial-grid\s*\{\s*grid-template-columns\s*:\s*1fr\s*;", content):
            issues.append(
                f"{rel}: .editorial-grid uses `grid-template-columns: 1fr` (causes 390px page overflow); use `minmax(0, 1fr)`"
            )

        # Duplicate DOM IDs
        ids = re.findall(r'\bid="([^"]+)"', content)
        seen: set[str] = set()
        dups: set[str] = set()
        for dom_id in ids:
            if dom_id in seen:
                dups.add(dom_id)
            seen.add(dom_id)
        for dup in sorted(dups):
            issues.append(f"{rel}: duplicate DOM id={dup!r}")

        # Local WOFF2 font references
        if not skip_fonts:
            refs = set(re.findall(r"""url\(\s*['"]?([^'")]+\.woff2)['"]?\s*\)""", content))
            refs.update(re.findall(r"""href=['"]([^'"]+\.woff2)['"]""", content))
            for ref in sorted(refs):
                if ref.startswith(("http://", "https://", "data:")):
                    continue
                target = (path.parent / ref).resolve()
                if target in checked_fonts:
                    continue
                checked_fonts.add(target)
                if not target.is_file():
                    issues.append(f"{rel}: missing font asset {ref!r} -> {target}")
                elif target.read_bytes()[:4] != b"wOF2":
                    issues.append(f"{rel}: invalid WOFF2 magic in {target}")

        # Inline SVG geometry checks
        for idx, match in enumerate(re.finditer(r"<svg\b[\s\S]*?</svg>", content), start=1):
            audit_svg_block(rel, idx, match.group(0), issues)

    return issues


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit HTML presentation site.")
    ap.add_argument("site_dir", type=Path, help="Static site directory to audit.")
    ap.add_argument("--skip-fonts", action="store_true", help="Skip checking referenced local .woff2 files.")
    args = ap.parse_args()

    issues = audit_site(args.site_dir, skip_fonts=args.skip_fonts)
    html_count = len(list(args.site_dir.rglob("*.html")))
    if issues:
        print(f"FAIL ({len(issues)} issues across {html_count} HTML files):", file=sys.stderr)
        for item in issues:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print(f"OK ({html_count} HTML files audited, 0 issues)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
