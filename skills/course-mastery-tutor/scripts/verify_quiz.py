#!/usr/bin/env python3
"""Verify offline interactive quiz HTML and cross-module wrong-book hub HTML.

Checks:
  1. Zero external http:// or https:// URLs (allowlisting W3C XML/SVG namespace URIs).
  2. No external <script src=...>; every inline <script> block passes `node --check`.
  3. No `window.confirm(` calls.
  4. Auto-detected role checks:
     - Module quiz (`maxScores` present): sums to 100, has `toggleManualWrong`,
       `WRONG_CATALOG`, `toggleAllAnswers`, `resetQ*`, wrong-book sync hooks,
       and matching `data-wrong-btn="<id>"` coverage for every wrong-book ID.
     - Wrong-book hub (no `maxScores`): has `WRONG_BOOK_KEY`, cross-tab `storage`
       listener, blind-review/hide-answer toggle, Base64 backup export/import,
       and Markdown export.
  5. When `--hub <00_wrong_book_hub.html>` is given alongside a module quiz:
     verifies both files declare the exact same `WRONG_BOOK_KEY` ending in `_wrong_book_v1`.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

URL_RE = re.compile(r'https?://[^\s"\'<>\\)]+')
W3C_ALLOWLIST = {
    "http://www.w3.org/2000/svg",
    "https://www.w3.org/2000/svg",
    "http://www.w3.org/1999/xlink",
    "https://www.w3.org/1999/xlink",
    "http://www.w3.org/XML/1998/namespace",
    "http://www.w3.org/1999/xhtml",
    "https://www.w3.org/1999/xhtml",
}
SCRIPT_TAG_RE = re.compile(r"<script\b(?P<attrs>[^>]*)>(?P<body>[\s\S]*?)</script>", re.IGNORECASE)
EXTERNAL_SRC_RE = re.compile(r'\bsrc\s*=\s*["\']?[^\s"\'>]+', re.IGNORECASE)
MAX_SCORES_RE = re.compile(r"(?:const|let|var)\s+maxScores\s*=\s*\{(?P<body>[^}]+)\}")
WRONG_BOOK_KEY_RE = re.compile(r"""(?:const|let|var)\s+WRONG_BOOK_KEY\s*=\s*(['"])([^'"]+)\1""")
DATA_WRONG_BTN_RE = re.compile(r"""data-wrong-btn\s*=\s*(['"])([^'"]+)\1""")
SYNC_WRONG_RE = re.compile(r"""\bsyncWrong\(\s*(['"])([^'"]+)\1""")
RECORD_WRONG_OBJ_RE = re.compile(r"""\brecordWrongItem\(\s*\{[\s\S]{0,200}?\bid\s*:\s*(['"])([^'"]+)\1""")
MODULE_ID_RE = re.compile(r"""\bid\s*:\s*(['"])(m\d+-[^'"]+)\1""")
WRONG_CATALOG_BLOCK_RE = re.compile(r"(?:const|let|var)\s+WRONG_CATALOG\s*=\s*\{")
CATALOG_KEY_RE = re.compile(r"""^\s*(?:(['"])([^'"]+)\1|([A-Za-z_][A-Za-z0-9_-]*))\s*:\s*\{""", re.MULTILINE)


def extract_wrong_book_key(html: str) -> str | None:
    m = WRONG_BOOK_KEY_RE.search(html)
    return m.group(2) if m else None


def extract_catalog_keys(html: str) -> set[str]:
    m = WRONG_CATALOG_BLOCK_RE.search(html)
    if not m:
        return set()
    start = m.end() - 1
    depth = 0
    in_str: str | None = None
    escaped = False
    end = len(html)
    for i in range(start, len(html)):
        ch = html[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == in_str:
                in_str = None
            continue
        if ch in ('"', "'", "`"):
            in_str = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    block = html[start + 1 : end - 1]
    keys: set[str] = set()
    # Parse only top-level entries inside WRONG_CATALOG.
    depth = 0
    in_str = None
    escaped = False
    line_buf: list[str] = []
    for ch in block:
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == in_str:
                in_str = None
            if depth == 0:
                line_buf.append(ch)
            continue
        if ch in ('"', "'", "`"):
            in_str = ch
            if depth == 0:
                line_buf.append(ch)
        elif ch == "{":
            if depth == 0:
                line_buf.append(ch)
                segment = "".join(line_buf)
                km = CATALOG_KEY_RE.search(segment)
                if km:
                    key = km.group(2) or km.group(3)
                    if key:
                        keys.add(key)
                line_buf.clear()
            depth += 1
        elif ch == "}":
            depth -= 1
        elif depth == 0:
            if ch in (",", "\n"):
                line_buf.clear()
            else:
                line_buf.append(ch)
    return keys


def check_scripts(html: str, skip_node: bool) -> tuple[list[str], int]:
    errors: list[str] = []
    blocks = list(SCRIPT_TAG_RE.finditer(html))
    if not blocks:
        return ["No <script> block found."], 0

    node_bin = shutil.which("node")
    if not skip_node and node_bin is None:
        return ["`node` binary not found in PATH (install Node.js or pass --skip-node)."], 0

    checked = 0
    for idx, match in enumerate(blocks, 1):
        attrs = match.group("attrs") or ""
        body = match.group("body") or ""
        if EXTERNAL_SRC_RE.search(attrs):
            errors.append(f"Script block #{idx} uses external src attribute (must be 100% offline).")
            continue
        if re.search(r"""\btype\s*=\s*["']?application/json""", attrs, re.IGNORECASE):
            continue
        if not body.strip():
            continue
        checked += 1
        if skip_node:
            continue
        with tempfile.NamedTemporaryFile(suffix=".js", mode="w", encoding="utf-8") as tf:
            tf.write(body)
            tf.flush()
            res = subprocess.run([node_bin, "--check", tf.name], capture_output=True, text=True)
            if res.returncode != 0:
                errors.append(f"Syntax error in <script> #{idx}:\n{res.stderr.strip()}")
    return errors, checked


def verify_html(html_path: Path, hub_path: Path | None, skip_node: bool) -> tuple[list[str], str]:
    errors: list[str] = []
    html = html_path.read_text(encoding="utf-8")

    # 1. External URL check (W3C namespaces allowlisted).
    urls = URL_RE.findall(html)
    disallowed = sorted({u for u in urls if u.rstrip(".,;:") not in W3C_ALLOWLIST})
    if disallowed:
        errors.append(f"External URL(s) found (must be 100% offline): {disallowed}")

    # 2. All inline <script> syntax checks.
    script_errors, checked_scripts = check_scripts(html, skip_node=skip_node)
    errors.extend(script_errors)
    if checked_scripts == 0 and not script_errors:
        errors.append("No inline JavaScript <script> blocks found to validate.")

    # 3. Ban window.confirm().
    if re.search(r"\bwindow\.confirm\s*\(", html):
        errors.append("Forbidden `window.confirm(` call found (use inline undo banner instead).")

    # 4. Role detection: Module Quiz vs Wrong-Book Hub.
    ms_match = MAX_SCORES_RE.search(html)
    if ms_match:
        role = "quiz"
        nums = [int(x) for x in re.findall(r":\s*(\d+)", ms_match.group("body"))]
        if sum(nums) != 100:
            errors.append(f"`maxScores` sums to {sum(nums)}, expected 100.")

        for hook in ("toggleManualWrong", "WRONG_CATALOG", "toggleAllAnswers"):
            if hook not in html:
                errors.append(f"Missing required quiz hook: `{hook}`.")
        if not re.search(r"\bfunction\s+resetQ\w*\s*\(", html):
            errors.append("Missing per-question `resetQ*()` function(s).")
        if not ("syncWrong" in html or "recordWrongItem" in html):
            errors.append("Missing wrong-book sync hook (`syncWrong` or `recordWrongItem`).")
        if "WRONG_BOOK_KEY" not in html:
            errors.append("Missing `WRONG_BOOK_KEY` declaration.")

        btns = {m.group(2) for m in DATA_WRONG_BTN_RE.finditer(html)}
        referenced = (
            {m.group(2) for m in SYNC_WRONG_RE.finditer(html)}
            | {m.group(2) for m in RECORD_WRONG_OBJ_RE.finditer(html)}
            | {m.group(2) for m in MODULE_ID_RE.finditer(html)}
            | extract_catalog_keys(html)
        )
        if not btns:
            errors.append("No `data-wrong-btn=\"<id>\"` manual bookmark buttons found.")
        missing_btns = sorted(referenced - btns)
        if missing_btns:
            errors.append(f"Missing `data-wrong-btn` button(s) for wrong-book ID(s): {missing_btns}")

        if hub_path is not None:
            quiz_key = extract_wrong_book_key(html)
            hub_html = hub_path.read_text(encoding="utf-8")
            hub_key = extract_wrong_book_key(hub_html)
            if not quiz_key:
                errors.append("Could not parse string literal `WRONG_BOOK_KEY` from quiz HTML.")
            if not hub_key:
                errors.append(f"Could not parse string literal `WRONG_BOOK_KEY` from hub HTML ({hub_path.name}).")
            if quiz_key and hub_key:
                if quiz_key != hub_key:
                    errors.append(
                        f"`WRONG_BOOK_KEY` mismatch: quiz has {quiz_key!r}, hub ({hub_path.name}) has {hub_key!r}."
                    )
                elif not quiz_key.endswith("_wrong_book_v1"):
                    errors.append(
                        f"`WRONG_BOOK_KEY` ({quiz_key!r}) should end with `_wrong_book_v1`."
                    )
    else:
        role = "hub"
        if "WRONG_BOOK_KEY" not in html:
            errors.append("Hub missing `WRONG_BOOK_KEY` declaration.")
        if not re.search(r"""addEventListener\(\s*(['"])storage\1""", html):
            errors.append("Hub missing cross-tab `addEventListener('storage', ...)` listener.")
        if not re.search(r"blind|盲刷|隐藏答案", html):
            errors.append("Hub missing blind-review / hide-answer toggle.")
        if not re.search(r"TextEncoder|btoa", html):
            errors.append("Hub missing UTF-8 Base64 backup export/import.")
        if not re.search(r"\.md|Markdown", html):
            errors.append("Hub missing Markdown export support.")

    return errors, role


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify 100% offline HTML quizzes and wrong-book hubs."
    )
    parser.add_argument("html_file", type=Path, help="Path to module quiz or 00_错题集汇总.html")
    parser.add_argument(
        "--hub",
        type=Path,
        default=None,
        help="Optional path to 00_错题集汇总.html to verify matching WRONG_BOOK_KEY",
    )
    parser.add_argument(
        "--skip-node",
        action="store_true",
        help="Skip `node --check` syntax validation (not recommended)",
    )
    args = parser.parse_args()

    html_path = args.html_file.resolve()
    if not html_path.exists() or not html_path.is_file():
        print(f"ERROR: File not found: {html_path}", file=sys.stderr)
        return 1

    hub_path: Path | None = None
    if args.hub is not None:
        hub_path = args.hub.resolve()
        if not hub_path.exists() or not hub_path.is_file():
            print(f"ERROR: Hub file not found: {hub_path}", file=sys.stderr)
            return 1

    errors, role = verify_html(html_path, hub_path, skip_node=args.skip_node)
    if errors:
        print(f"HTML VERIFICATION FAILED ({len(errors)} issue(s)) for {html_path.name}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    hub_note = f", key matched {hub_path.name}" if hub_path and role == "quiz" else ""
    print(f"HTML VERIFICATION PASS ({role}): {html_path.name}{hub_note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
