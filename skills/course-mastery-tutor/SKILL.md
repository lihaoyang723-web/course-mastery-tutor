---
name: course-mastery-tutor
description: >-
  End-to-end university STEM/CS course mastery workflow (离散数学、概率论与数理统计、大学物理、微积分、计组/ICS 等)
  aimed at 90–95 exam scores. Use when the user asks to plan exam sprint schedules from
  courseware folders, convert English or picture-heavy slides into zero-fluff full-coverage
  Chinese Markdown notes, build offline auto-saving interactive quizzes and cross-module
  wrong-question books, or optionally pair structured study materials with animated
  micro-videos when a companion video skill (e.g., cinematic-lecture-video) is installed.
---

# Course Mastery Tutor

Turns raw, sparse, or English/animation-heavy university courseware into an exam-ready mastery system targeting **90–95 / 100**, balancing parallel course load and strict time budgets.

## 0. Non-Negotiable Teaching & Output Rules

1. **Language**: Default to concise Chinese while preserving essential English technical terms, code identifiers, theorem names, and commands.
2. **Zero Fluff + Zero Skipped Concepts**: Never write bloated 1,000+ line prose lectures (no "本节导览", no chatty transitions), and never write 150-line flashcard stubs that omit foundational definitions. Target **~280–420 lines** per module note.
3. **Concrete Trace & Visual Intuition Over Abstract Hand-Waving**: Every theorem, principle, or algorithm must include a concrete numeric/symbolic worked example and `⚠️` exam traps. Whenever a concept involves **structure/composition, working principles/multi-step mechanisms, geometric/functional/statistical intuition, or side-by-side contrasts** across *any* discipline (math/probability/physics/EE/CS), always embed self-contained visual diagrams in `<workspace>/复习笔记/assets/XX/` rather than leaving them as text-only walls. When tutoring in chat, stop at the exact step where the student gets stuck and skip parts already mastered.
4. **Workspace Persistence First**: Save all module notes, offline interactive quizzes, wrong-question hubs, and `错题本.md` directly inside `<workspace>/复习笔记/`. Never rely on ephemeral IDE side-pane iframes as the primary quiz storage.

## 1. Five-Stage Mastery Loop

### Stage 1: Course Triage & Sprint Budgeting
Before teaching any content, audit the course folder with [audit_courseware.py](./scripts/audit_courseware.py) (uses `pymupdf` when available to inspect PDFs):
1. **Deduplicate & De-bloat**: Identify duplicate textbook PDFs, separate animation-inflated slide decks (real content is often 1/3 of page count) from official short Chinese/TA notes, and flag low-ROI overview/application decks (`≤ 10%` of study budget).
2. **Audit Constraints & Hidden Traps**: Ask/factor in Quiz & Final dates, grading weights, parallel courses (e.g., 概统 / 大物 / ICS), **Agent-collab lab illusion** (labs done with AI still require pure pen-and-paper hand-solving on exams), and **unsolved homework** (treat remaining homework as the highest-value mock exam bank).
3. **Module Partition**: Split the syllabus into **4–6 modules**, prioritized by Quiz coverage first and 90-vs-80 score bottlenecks (manual proofs, invariants, state machines, multi-step derivations) second.

### Stage 2: High-Density Module Note (`复习笔记/XX_<模块名>.md`)
Read [note-style-spec.md](./references/note-style-spec.md) before writing. Workflow:
1. Extract unique slide titles and key theorems/exercises from all relevant PDFs / slide sources first so zero concepts are dropped; simultaneously scan for reusable course diagrams (`assets/*.svg` or slide figures).
2. Write `<workspace>/复习笔记/XX_<模块名>.md` using the 4-part per-concept pattern (**精确定义 + 一句话直觉 → 公式/算法步骤 → 具体小例 → `⚠️` 陷阱**), embedding theme-safe visual diagrams (`./assets/XX/*.svg`) for all structural, principle/mechanism, geometric/distribution, and multi-case contrast concepts.
3. Run `python3 <skill_dir>/scripts/verify_note.py <workspace>/复习笔记/XX_<模块名>.md` before delivering.

### Stage 3: Offline Auto-Saving Quiz + Cross-Module Wrong-Book
Read [quiz-and-wrongbook-spec.md](./references/quiz-and-wrongbook-spec.md) before writing. Workflow:
1. Once per course, initialize `<workspace>/复习笔记/00_错题集汇总.html` from [templates/00_wrong_book_hub.html](./templates/00_wrong_book_hub.html) (replacing `{{COURSE_KEY}}` and `{{COURSE_NAME}}`) and create `<workspace>/复习笔记/错题本.md`.
2. For each module, build `<workspace>/复习笔记/XX_<模块名>_验收练习.html` (**100% offline HTML/CSS/JS, zero external CDNs**):
   - **30%–40% Concept & Discrimination Drills** + **60%–70% Interactive Hand-Solving Widgets** (100 pts total).
   - **3-layer persistence** (`localStorage` + `#s=` URL hash + UTF-8 Base64 `进度码同步`).
   - **Global & per-question controls**: one-click reset with inline `撤销重置` banner, per-question `重置本题`, and global + per-question `隐藏解析 / 显示解析`.
   - **Automatic wrong-book sync + manual bookmarking**: push mistakes to shared `<course>_wrong_book_v1` on grading (never during silent reload) and mark `mastered: true` when re-solved correctly (unless `manual: true`). **Also** attach a per-question / per-sub-question `☆ 加入错题本 / ★ 已在错题本` button (`data-wrong-btn="<id>"`, `toggleManualWrong(id)` backed by `WRONG_CATALOG`) so the user can manually pin or remove *any* item regardless of whether it was answered right, wrong, or not yet graded (`manual: true`, `wrongCount: 0` when added cleanly).
3. Optional: if the user explicitly requests an inline/side-pane preview and the host IDE supports interactive HTML preview artifacts, mirror the quiz there (with `进度码同步` so state stays transferable).

### Stage 4: Optional High-ROI Dynamic Videos
Check whether a companion video-generation skill (such as the bundled [cinematic-lecture-video](../cinematic-lecture-video/SKILL.md)) is installed in the current environment:
- **If installed**: Proactively identify **1–3 high-ROI topics** passing its Scope Gate and render 60–90s 1080p animated explainer videos:
  - Dynamic state evolutions (DPLL backtracking, EUF congruence closure merges, Lazy SMT `DPLL(T)` loop, symbolic execution trees, Turing machine tape heads, pipeline/cache traces).
  - Counter-intuitive proofs (Cantor diagonalization, $L_u \notin R$, $L_d \notin RE$, loop invariant construction).
  - Spatial/structural transformations (CFG loop breaking + `havoc`, separation logic heap splitting `*` vs `∧`, probability/physics fields).
  - High-confusion side-by-side contrasts ($\forall x \exists y$ vs. $\exists y \forall x$, left vs. right inverse).
  - Save verified MP4s directly to `<workspace>/复习笔记/videos/`, run `ffprobe` + keyframe visual inspection QA before linking, and embed clickable links inside the corresponding sections of `<workspace>/复习笔记/XX_<模块名>.md` using plain bold labels (e.g., `> **动态演示视频**：[filename.mp4](./videos/filename.mp4)`, no decorative emojis).
- **If NOT installed (graceful fallback)**: Do not fail or search for missing video scripts. Deliver the same step-by-step visual intuition inside `<workspace>/复习笔记/assets/XX/` via multi-step vertical SVG sequence diagrams paired with compact fenced `text` state traces directly in the note.

**Negative gate (strictly enforce)**: Never waste video (or excessive multi-panel SVGs) on static definition lists, truth tables, or mechanical drill exercises (Markdown notes + offline HTML quizzes handle those faster).

### Stage 5: Mastery Checkpoint & Progress Reporting
When the user clears a module's quiz (`≥ 90`) and clears its `待攻克` wrong items:
1. Report remaining workload by **both** lecture/module count AND **exam-difficulty weight (%)**, flagging the next bottleneck.
2. Append high-frequency traps to `<workspace>/复习笔记/错题本.md` and proceed to the next module.

## 2. Mandatory Verification Gate

Before presenting any generated `.md` or `.html` study file, run the standalone scripts in [scripts/](./scripts/):
1. **Markdown & Diagrams**:
   ```bash
   python3 <skill_dir>/scripts/verify_note.py <workspace>/复习笔记/XX_<模块名>.md
   ```
   Confirms balanced `$` outside code spans/fences, no raw `'$` (must be `^\prime`), no bare superscript `$^d$`, line count in target range (`280–420`, configurable via `--min-lines` / `--max-lines` only when justified), every image exists with bracket-free alt text, and every `.svg` parses as valid XML with zero duplicate `id`s or broken `url(#...)` / `href="#..."` references.
2. **Workspace HTML & Cross-File Wrong-Book Key**:
   ```bash
   python3 <skill_dir>/scripts/verify_quiz.py <workspace>/复习笔记/00_错题集汇总.html
   python3 <skill_dir>/scripts/verify_quiz.py <workspace>/复习笔记/XX_<模块名>_验收练习.html --hub <workspace>/复习笔记/00_错题集汇总.html
   ```
   Confirms zero external URLs (W3C SVG/XML namespace URIs allowlisted), `node --check` exits `0` on every inline `<script>` block, `maxScores` sums to `100`, `toggleManualWrong` + `WRONG_CATALOG` + `data-wrong-btn` coverage (matching every wrong-book ID), `resetQ*` / `toggleAllAnswers`, no `window.confirm()`, and identical `<course>_wrong_book_v1` `localStorage` keys across hub and module quizzes.
