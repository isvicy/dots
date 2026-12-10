#!/usr/bin/env python3
"""Inline local WOFF2 fonts as data URIs into a single self-contained HTML for T3 html_preview/html_render."""

from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path


def inline_html(src_html: Path, out_html: Path) -> int:
    content = src_html.read_text(encoding="utf-8")
    base_dir = src_html.parent

    # Strip local .woff2 preload links (t3-page.localhost blocks relative font fetches).
    content = re.sub(
        r"""<link\b[^>]*rel=['"]preload['"][^>]*\.woff2[^>]*>\s*""",
        "",
        content,
        flags=re.I,
    )

    missing: list[str] = []
    cache: dict[Path, str] = {}

    def replace_url(match: re.Match[str]) -> str:
        ref = match.group(1)
        if ref.startswith(("http://", "https://", "data:")):
            return match.group(0)
        target = (base_dir / ref).resolve()
        if not target.is_file():
            missing.append(f"{ref} -> {target}")
            return match.group(0)
        if target not in cache:
            data = target.read_bytes()
            if data[:4] != b"wOF2":
                missing.append(f"{ref} (invalid WOFF2 magic)")
                return match.group(0)
            b64 = base64.b64encode(data).decode("ascii")
            cache[target] = f"data:font/woff2;base64,{b64}"
        return f"url('{cache[target]}')"

    inlined = re.sub(
        r"""url\(\s*['"]?([^'")]+\.woff2)['"]?\s*\)""",
        replace_url,
        content,
    )

    if missing:
        print("Failed to inline WOFF2 assets:", file=sys.stderr)
        for item in missing:
            print(f"  - {item}", file=sys.stderr)
        return 1

    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(inlined, encoding="utf-8")
    print(f"Wrote {out_html} ({len(inlined.encode('utf-8'))} B, inlined {len(cache)} WOFF2 fonts)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("src_html", type=Path, help="Built HTML file referencing local .woff2 fonts.")
    ap.add_argument("out_html", type=Path, help="Output path for single-file data-URI HTML.")
    args = ap.parse_args()
    return inline_html(args.src_html, args.out_html)


if __name__ == "__main__":
    raise SystemExit(main())
