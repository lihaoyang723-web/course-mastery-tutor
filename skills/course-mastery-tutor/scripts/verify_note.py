#!/usr/bin/env python3
"""Verify a high-density module note (.md) and its embedded local SVG diagrams.

Checks:
  1. Line count within [min_lines, max_lines] (default: 280-420).
  2. Outside fenced code blocks and inline code spans:
     - Balanced `$` per line (ignoring escaped `\\$` and `$$` display math).
     - No raw ASCII `'$` before closing math delimiter (must use `^\\prime`).
     - No bare superscript `$^` without a base (e.g., `$^d$`).
  3. Markdown image links outside fenced code blocks:
     - Bracket-free alt text (CommonMark/VS Code safe).
     - Local relative path exists and is non-empty (handles optional image titles).
     - Flags remote http(s) image URLs so notes stay self-contained.
     - For `.svg` files: valid XML, zero duplicate `id`s, intact `url(#...)` /
       `href="#..."` / `xlink:href="#..."` internal references.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

INLINE_CODE_RE = re.compile(r"`+[^`]*`+")
IMAGE_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<dest>[^)]*)\)")
BROKEN_ALT_IMAGE_RE = re.compile(r"!\[(?P<alt>[^\n]*\[[^\n]*)\]\(")
ESCAPED_DOLLAR_RE = re.compile(r"\\\$")
DISPLAY_DOLLAR_RE = re.compile(r"\$\$")
RAW_PRIME_BEFORE_DOLLAR_RE = re.compile(r"'\$")
BARE_SUPERSCRIPT_RE = re.compile(r"(?<!\$)\$\^[^$\s]")
SVG_ID_RE = re.compile(r'\bid\s*=\s*"([^"]+)"')
SVG_URL_REF_RE = re.compile(r"url\(\s*#([^)\s]+)\s*\)")
SVG_HREF_REF_RE = re.compile(r'(?:xlink:)?href\s*=\s*"#([^"]+)"')


def strip_inline_code(line: str) -> str:
    return INLINE_CODE_RE.sub("", line)


def parse_image_target(dest: str) -> str:
    s = dest.strip()
    if s.startswith("<") and ">" in s:
        return s[1 : s.index(">")].strip()
    # Strip optional CommonMark title ("title", 'title', or (title)).
    m = re.match(r'^(\S+)\s+(?:"[^"]*"|\'[^\']*\'|\([^)]*\))$', s)
    if m:
        return m.group(1)
    return s


def verify_svg(svg_path: Path) -> list[str]:
    errors: list[str] = []
    try:
        content = svg_path.read_text(encoding="utf-8")
    except Exception as exc:
        return [f"SVG unreadable ({svg_path.name}): {exc}"]

    try:
        ET.fromstring(content)
    except ET.ParseError as exc:
        return [f"Invalid SVG XML ({svg_path.name}): {exc}"]

    ids = SVG_ID_RE.findall(content)
    seen: set[str] = set()
    dups: set[str] = set()
    for item in ids:
        if item in seen:
            dups.add(item)
        seen.add(item)
    if dups:
        errors.append(f"Duplicate SVG id(s) in {svg_path.name}: {sorted(dups)}")

    id_set = set(ids)
    url_refs = set(SVG_URL_REF_RE.findall(content))
    href_refs = set(SVG_HREF_REF_RE.findall(content))
    missing = sorted((url_refs | href_refs) - id_set)
    if missing:
        errors.append(f"Broken internal SVG ref(s) in {svg_path.name}: {missing}")

    return errors


def verify_note(md_path: Path, min_lines: int, max_lines: int) -> tuple[list[str], int, int]:
    errors: list[str] = []
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    line_count = len(lines)

    if not (min_lines <= line_count <= max_lines):
        errors.append(
            f"Line count {line_count} out of range [{min_lines}, {max_lines}] "
            "(adjust with --min-lines/--max-lines only if the module scope genuinely warrants it)."
        )

    in_fence = False
    fence_marker = ""
    in_display_math = False
    checked_images = 0

    for lineno, line in enumerate(lines, 1):
        stripped = line.lstrip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker[0] * len(marker)
            elif marker.startswith(fence_marker[0]) and len(marker) >= len(fence_marker):
                in_fence = False
                fence_marker = ""
            continue

        if in_fence:
            continue

        cleaned = strip_inline_code(line)

        # Toggle multiline $$...$$ blocks while preserving single-line $$...$$ checks.
        no_escaped = ESCAPED_DOLLAR_RE.sub("", cleaned)
        dd_count = len(DISPLAY_DOLLAR_RE.findall(no_escaped))
        if dd_count % 2 == 1:
            in_display_math = not in_display_math

        if not in_display_math and dd_count == 0:
            if no_escaped.count("$") % 2 != 0:
                errors.append(f"Odd unescaped '$' on line {lineno}: {line}")

        if RAW_PRIME_BEFORE_DOLLAR_RE.search(no_escaped):
            errors.append(f"Raw ASCII prime before '$' on line {lineno} (use ^\\prime): {line}")

        if BARE_SUPERSCRIPT_RE.search(no_escaped):
            errors.append(
                f"Bare superscript '$^...' without base on line {lineno} "
                "(write base e.g. $l^d$ or inline code `^d`): {line}"
            )

        # Check for nested '[' inside Markdown image alt text (breaks CommonMark/VS Code).
        if BROKEN_ALT_IMAGE_RE.search(cleaned):
            errors.append(f"Image alt text contains nested '[' or ']' on line {lineno}: {line}")

        for m in IMAGE_RE.finditer(cleaned):
            alt = m.group("alt")
            raw_dest = m.group("dest")
            if "[" in alt or "]" in alt:
                errors.append(f"Image alt text contains '[' or ']' on line {lineno}: {alt!r}")
            target = parse_image_target(raw_dest)
            if not target:
                errors.append(f"Empty image target on line {lineno}: {line}")
                continue
            if target.startswith(("http://", "https://")):
                errors.append(f"Remote image URL on line {lineno} (embed local assets instead): {target}")
                continue
            checked_images += 1
            img_path = (md_path.parent / target).resolve()
            if not img_path.exists() or img_path.stat().st_size == 0:
                errors.append(f"Missing or empty image on line {lineno}: {target} -> {img_path}")
                continue
            if img_path.suffix.lower() == ".svg":
                for svg_err in verify_svg(img_path):
                    errors.append(f"Line {lineno}: {svg_err}")

    return errors, line_count, checked_images


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify module Markdown note formatting, KaTeX delimiters, image links, and SVG integrity."
    )
    parser.add_argument("note_md", type=Path, help="Path to XX_<module>.md")
    parser.add_argument("--min-lines", type=int, default=280, help="Minimum expected line count (default: 280)")
    parser.add_argument("--max-lines", type=int, default=420, help="Maximum expected line count (default: 420)")
    args = parser.parse_args()

    md_path = args.note_md.resolve()
    if not md_path.exists() or not md_path.is_file():
        print(f"ERROR: File not found: {md_path}", file=sys.stderr)
        return 1

    errors, line_count, checked_images = verify_note(md_path, args.min_lines, args.max_lines)
    if errors:
        print(f"NOTE VERIFICATION FAILED ({len(errors)} issue(s)) for {md_path.name}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"NOTE VERIFICATION PASS: {md_path.name} ({line_count} lines, {checked_images} image(s) verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
