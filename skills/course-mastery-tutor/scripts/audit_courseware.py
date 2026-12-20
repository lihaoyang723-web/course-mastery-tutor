#!/usr/bin/env python3
"""Stage 1 courseware folder auditor for course-mastery-tutor.

Scans a course folder to:
  - Inventory PDFs, PPTX decks, Markdown notes, and reusable SVG assets.
  - Detect exact duplicate files via SHA-256 hash.
  - When pymupdf (fitz) is installed, analyze PDF page counts, average/median
    extracted characters per page, and flag likely animation-inflated slide decks.
"""

from __future__ import annotations

import argparse
import hashlib
import statistics
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "复习笔记"}
TRACKED_EXTS = {".pdf", ".pptx", ".md", ".svg"}


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.1f} GB"


def _prefix_similarity(a: str, b: str) -> float:
    a_norm = " ".join(a.split())
    b_norm = " ".join(b.split())
    if not a_norm or not b_norm:
        return 0.0
    # Check whether the previous slide text is mostly contained at the start of the next slide.
    short, long_ = (a_norm, b_norm) if len(a_norm) <= len(b_norm) else (b_norm, a_norm)
    if len(short) < 25:
        return 0.0
    prefix_len = 0
    for ca, cb in zip(short, long_):
        if ca != cb:
            break
        prefix_len += 1
    return prefix_len / len(short)


def analyze_pdf(path: Path, fitz_mod) -> dict:
    doc = fitz_mod.open(path)
    try:
        page_count = len(doc)
        char_counts: list[int] = []
        repeated_steps = 0
        prev_text = ""
        for page in doc:
            text = page.get_text("text") or ""
            char_counts.append(len(text.strip()))
            if prev_text and _prefix_similarity(prev_text, text) >= 0.75:
                repeated_steps += 1
            prev_text = text

        avg_chars = statistics.mean(char_counts) if char_counts else 0.0
        med_chars = statistics.median(char_counts) if char_counts else 0.0
        overlap_ratio = (repeated_steps / (page_count - 1)) if page_count > 1 else 0.0
        flags: list[str] = []
        if page_count >= 20 and overlap_ratio >= 0.25:
            flags.append(f"ANIMATION_INFLATED ({overlap_ratio * 100:.0f}% step-overlap)")
        elif page_count >= 20 and med_chars < 120:
            flags.append("LOW_TEXT_OR_PICTURE_HEAVY")
        if page_count >= 150 and med_chars >= 400:
            flags.append("TEXTBOOK_OR_LONG_DOC")

        return {
            "pages": page_count,
            "avg_chars": avg_chars,
            "med_chars": med_chars,
            "overlap_ratio": overlap_ratio,
            "flags": flags,
        }
    finally:
        doc.close()


def collect_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.name == ".DS_Store":
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts[:-1]):
            continue
        if path.suffix.lower() in TRACKED_EXTS:
            found.append(path)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit a university courseware folder for duplicates, bloat, and reusable SVG assets."
    )
    parser.add_argument("course_dir", type=Path, help="Path to the courseware root directory")
    args = parser.parse_args()

    root = args.course_dir.resolve()
    if not root.exists() or not root.is_dir():
        print(f"ERROR: Directory not found: {root}", file=sys.stderr)
        return 1

    files = collect_files(root)
    if not files:
        print(f"No supported courseware files ({', '.join(sorted(TRACKED_EXTS))}) found in {root}")
        return 0

    try:
        import fitz  # type: ignore
    except ImportError:
        fitz = None

    by_hash: dict[str, list[Path]] = defaultdict(list)
    by_ext: dict[str, list[Path]] = defaultdict(list)
    for f in files:
        by_ext[f.suffix.lower()].append(f)
        if f.suffix.lower() in {".pdf", ".pptx", ".md"}:
            by_hash[sha256_file(f)].append(f)

    print(f"=== Courseware Audit: {root} ===")
    print(
        f"Summary: {len(by_ext['.pdf'])} PDF, {len(by_ext['.pptx'])} PPTX, "
        f"{len(by_ext['.md'])} MD, {len(by_ext['.svg'])} SVG"
    )

    duplicates = [paths for paths in by_hash.values() if len(paths) > 1]
    print(f"\n[1] Exact Duplicates (SHA-256): {len(duplicates)} group(s)")
    if duplicates:
        for idx, group in enumerate(duplicates, 1):
            size_str = human_size(group[0].stat().st_size)
            print(f"  Group {idx} ({size_str}):")
            for p in group:
                print(f"    - {p.relative_to(root)}")
    else:
        print("  None found.")

    pdfs = by_ext[".pdf"]
    print(f"\n[2] PDF Analysis ({len(pdfs)} file(s))")
    if not pdfs:
        print("  No PDF files.")
    elif fitz is None:
        for p in pdfs:
            print(f"  - {p.relative_to(root)} ({human_size(p.stat().st_size)})")
        print(
            "  TIP: Install pymupdf (`pip install pymupdf`) for PDF page counts, "
            "median text density, and animation-inflation detection."
        )
    else:
        for p in pdfs:
            rel = p.relative_to(root)
            size_str = human_size(p.stat().st_size)
            try:
                info = analyze_pdf(p, fitz)
            except Exception as exc:
                print(f"  - {rel} ({size_str}) | READ_ERROR: {exc}")
                continue
            flag_str = f" | FLAGS: {', '.join(info['flags'])}" if info["flags"] else ""
            print(
                f"  - {rel} ({size_str}) | {info['pages']}p | "
                f"avg={info['avg_chars']:.0f} ch/p, med={info['med_chars']:.0f} ch/p{flag_str}"
            )

    pptx_files = by_ext[".pptx"]
    if pptx_files:
        print(f"\n[3] PPTX Decks ({len(pptx_files)} file(s))")
        for p in pptx_files:
            print(f"  - {p.relative_to(root)} ({human_size(p.stat().st_size)})")

    md_files = by_ext[".md"]
    if md_files:
        print(f"\n[4] Markdown Notes / Syllabi ({len(md_files)} file(s))")
        for p in md_files:
            print(f"  - {p.relative_to(root)} ({human_size(p.stat().st_size)})")

    svgs = by_ext[".svg"]
    print(f"\n[5] Reusable SVG Assets (Tier 1 candidates): {len(svgs)} file(s)")
    for p in svgs[:50]:
        print(f"  - {p.relative_to(root)} ({human_size(p.stat().st_size)})")
    if len(svgs) > 50:
        print(f"  ... and {len(svgs) - 50} more SVG file(s)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
