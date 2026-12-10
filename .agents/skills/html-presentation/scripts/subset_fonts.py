#!/usr/bin/env python3
"""Extract rendered characters from a static HTML/SVG site and subset local fonts to WOFF2.

Produces:
  - fz-juzhen.woff2        (FZJuZhenXinFang-R-JF / 方正聚珍新仿简繁, site non-ASCII chars)
  - comic-sans.woff2       (Comic Sans MS Regular, printable ASCII + common punctuation)
  - comic-sans-bold.woff2  (Comic Sans MS Bold, printable ASCII + common punctuation)
"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ASCII_BASELINE = "".join(chr(c) for c in range(32, 127))
LATIN_EXTRA_PUNCT = "·×—–‘’“”←→↗└"

FONT_CANDIDATES: dict[str, list[str]] = {
    "fz-juzhen.woff2": [
        "fangzhengjuzhenxinfang.ttf",
        "FZJuZXFJF.TTF",
        "FZJuZhenXinFang-R-JF.ttf",
        "FZJuZhenXinFang-R-JF.otf",
    ],
    "comic-sans.woff2": [
        "Comic Sans MS.ttf",
        "comic.ttf",
        "ComicSansMS.ttf",
    ],
    "comic-sans-bold.woff2": [
        "Comic Sans MS Bold.ttf",
        "comicbd.ttf",
        "ComicSansMSBold.ttf",
    ],
}

SKILL_FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

DEFAULT_SEARCH_DIRS = [
    SKILL_FONTS_DIR,
    Path.home() / ".local/share/fonts",
    Path.home() / "Library/Fonts",
    Path("/Library/Fonts"),
    Path("/System/Library/Fonts/Supplemental"),
    Path("/usr/local/share/fonts"),
    Path("/usr/share/fonts"),
]


def strip_markup(raw: str) -> str:
    # Preserve characters rendered via CSS generated content (e.g. `content: "└ "` or `"—"`).
    css_contents: list[str] = []
    for style_match in re.finditer(r"<style\b[^>]*>(.*?)</style>", raw, flags=re.S | re.I):
        for cm in re.finditer(r"""content\s*:\s*(['"])((?:\\.|(?!\1).)*)\1""", style_match.group(1)):
            css_contents.append(cm.group(2))

    txt = re.sub(r"<!--.*?-->", " ", raw, flags=re.S)
    txt = re.sub(r"<style\b.*?</style>", " ", txt, flags=re.S | re.I)
    txt = re.sub(r"<script\b.*?</script>", " ", txt, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return html.unescape(txt) + "".join(css_contents)


def extract_site_chars(site_dir: Path, extra_chars: str = "") -> tuple[str, str]:
    files = sorted(
        p for p in site_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".html", ".htm", ".svg"}
    )
    if not files:
        raise FileNotFoundError(f"No HTML/SVG files found under {site_dir}")

    chars: set[str] = set(extra_chars)
    for path in files:
        chars.update(strip_markup(path.read_text(encoding="utf-8", errors="ignore")))

    non_ascii = "".join(sorted(ch for ch in chars if ord(ch) > 127))
    ascii_used = "".join(sorted(ch for ch in chars if 32 <= ord(ch) <= 126))
    return non_ascii, ascii_used


def find_font_file(names: list[str], search_dirs: list[Path]) -> Path | None:
    lower_names = {n.lower() for n in names}
    for root in search_dirs:
        if not root.exists():
            continue
        for name in names:
            direct = root / name
            if direct.is_file():
                return direct
        for candidate in root.rglob("*"):
            if candidate.is_file() and candidate.name.lower() in lower_names:
                return candidate
    return None


def resolve_pyftsubset_cmd() -> list[str]:
    if shutil.which("pyftsubset"):
        return ["pyftsubset"]
    if shutil.which("uvx"):
        return ["uvx", "--from", "fonttools[woff]", "pyftsubset"]
    raise RuntimeError("Neither `pyftsubset` nor `uvx` is available on PATH.")


def verify_woff2_dir(fonts_dir: Path) -> int:
    ok = True
    for fname in FONT_CANDIDATES:
        path = fonts_dir / fname
        if not path.is_file():
            print(f"MISSING  {path}", file=sys.stderr)
            ok = False
            continue
        data = path.read_bytes()
        magic = data[:4]
        sha = hashlib.sha256(data).hexdigest()
        if magic != b"wOF2":
            print(f"BADMAGIC {path} magic={magic!r}", file=sys.stderr)
            ok = False
            continue
        print(f"OK       {fname:<24} {len(data):>8} B  sha256={sha}")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract site characters and subset local fonts to WOFF2.")
    ap.add_argument("site_dir", type=Path, help="Built static site directory containing HTML/SVG files.")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output directory for WOFF2 files (default: <site_dir>/fonts).")
    ap.add_argument("--font-dir", type=Path, action="append", default=[], help="Extra directory to search for source TTFs (repeatable).")
    ap.add_argument("--extra-chars", default="", help="Additional characters to include in the CJK subset.")
    ap.add_argument("--extract-only", action="store_true", help="Only extract and print unique site characters without subsetting.")
    ap.add_argument("--out-chars", type=Path, default=None, help="Write extracted non-ASCII characters to this UTF-8 file.")
    ap.add_argument("--verify", action="store_true", help="Verify existing WOFF2 files under --out-dir (or <site_dir>/fonts).")
    args = ap.parse_args()

    out_dir = args.out_dir or (args.site_dir / "fonts")
    if args.verify:
        return verify_woff2_dir(out_dir)

    non_ascii, ascii_used = extract_site_chars(args.site_dir, args.extra_chars)
    print(f"Unique non-ASCII chars: {len(non_ascii)}")
    print(f"Unique ASCII chars:     {len(ascii_used)}")
    if args.out_chars:
        args.out_chars.parent.mkdir(parents=True, exist_ok=True)
        args.out_chars.write_text(non_ascii, encoding="utf-8")
        print(f"Wrote non-ASCII charset to {args.out_chars}")

    if args.extract_only:
        print(f"NON_ASCII={non_ascii}")
        return 0

    search_dirs = [*args.font_dir, *DEFAULT_SEARCH_DIRS]
    found: dict[str, Path] = {}
    missing: list[tuple[str, list[str]]] = []
    for out_name, candidates in FONT_CANDIDATES.items():
        path = find_font_file(candidates, search_dirs)
        if path is None:
            missing.append((out_name, candidates))
        else:
            found[out_name] = path

    if missing:
        print("Missing local source font files:", file=sys.stderr)
        for out_name, candidates in missing:
            print(f"  - {out_name}: expected one of {', '.join(candidates)}", file=sys.stderr)
        print("Searched directories:", file=sys.stderr)
        for d in search_dirs:
            print(f"  - {d}", file=sys.stderr)
        print(
            "Hint: run with --extract-only and follow references/font-embedding.md to subset on a linked macOS host.",
            file=sys.stderr,
        )
        return 2

    subset_cmd = resolve_pyftsubset_cmd()
    out_dir.mkdir(parents=True, exist_ok=True)
    latin_charset = "".join(sorted(set(ASCII_BASELINE + LATIN_EXTRA_PUNCT + ascii_used)))

    with tempfile.TemporaryDirectory(prefix="html-font-subset-") as tmp:
        tmp_path = Path(tmp)
        cjk_txt = tmp_path / "cjk.txt"
        latin_txt = tmp_path / "latin.txt"
        cjk_txt.write_text(non_ascii + " ", encoding="utf-8")
        latin_txt.write_text(latin_charset, encoding="utf-8")

        jobs = [
            ("fz-juzhen.woff2", found["fz-juzhen.woff2"], cjk_txt),
            ("comic-sans.woff2", found["comic-sans.woff2"], latin_txt),
            ("comic-sans-bold.woff2", found["comic-sans-bold.woff2"], latin_txt),
        ]
        for out_name, src_font, text_file in jobs:
            dest = out_dir / out_name
            cmd = [
                *subset_cmd,
                str(src_font),
                f"--text-file={text_file}",
                "--flavor=woff2",
                "--layout-features=*",
                f"--output-file={dest}",
            ]
            subprocess.run(cmd, check=True)

    return verify_woff2_dir(out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
