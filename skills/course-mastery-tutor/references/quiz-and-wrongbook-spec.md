# Offline Interactive Quiz & Cross-Module Wrong-Book Spec

## 1. File Layout inside `<workspace>/复习笔记/`
- `00_错题集汇总.html` — Cross-module wrong-question hub (created once per course from `../templates/00_wrong_book_hub.html`).
- `错题本.md` — Curated Markdown wrong-question archive + exam trap table (created once per course, updated per module).
- `XX_<模块名>.md` — High-density module note.
- `XX_<模块名>_验收练习.html` — Self-contained 100-pt offline quiz for Module `XX`.
- `videos/` — Optional directory for high-ROI animated explainer MP4 outputs (when a companion video skill is installed).

## 2. Offline HTML & UI Requirements (`XX_<模块名>_验收练习.html`)
- **Zero External CDNs**: All CSS and JS must be inline so double-clicking `file:///...` in Chrome/Edge/Firefox works 100% offline. (Standard W3C SVG/XML namespace URIs such as `http://www.w3.org/2000/svg` are allowed.)
- **Theme Support**: CSS variables supporting `@media (prefers-color-scheme: dark)` plus a manual light/dark toggle persisted in `localStorage` (`<course>_quiz_theme`).
- **Question Mix (Sum = 100 pts)**:
  - **30%–40% Concept & Discrimination Questions**: Test formal definitions, counterexamples, theorem direction reversals, boundary inputs, and common traps.
  - **60%–70% Interactive Hand-Solving Widgets**: Truth tables, step-by-step algorithm simulators (DPLL, EUF, Warshall, TM trace, cache/pipeline), derivation builders (Resolution, Hoare `wp`, CFG, Taylor/Bayes trees), symbol keypads, and live code/formula/probability/physics calculators.
- **Persistence (3 Layers)**:
  1. `localStorage` key `<course>_moduleXX_quiz_v1` (auto-saved on every radio/select/text/step/tab interaction).
  2. `history.replaceState(null, '', '#s=' + encodeURIComponent(encodeState(json)))` URL hash sync.
  3. **进度码同步**: UTF-8 safe `TextEncoder`/`TextDecoder` + Base64 export/import panel for cross-browser or side-pane transfer.
- **Reset & Hide-Answers UX**:
  - **Global `一键重置`**: Immediately resets all module state + storage, saves `lastResetBackup`, and displays an inline **`撤销重置`** banner (never use `window.confirm()`).
  - **Per-question `重置本题`**: Clears only that question's inputs, state, score, and feedback boxes.
  - **Global `隐藏解析 / 显示解析` + Per-question `隐藏本题解析 / 显示本题解析`**: Toggle `.answers-hidden` on `document.body` and `.q-answers-hidden` on `#panel-qX`, hiding `.answer-region` elements without clearing user answers. Automatically unhide via `ensureVisibleFor(q)` whenever the user clicks `批改` or `看标准讲解`.

## 3. Shared Wrong-Book Architecture (`00_错题集汇总.html`)
Initialize `<workspace>/复习笔记/00_错题集汇总.html` directly from [templates/00_wrong_book_hub.html](../templates/00_wrong_book_hub.html) by replacing `{{COURSE_KEY}}` (e.g., `prob`, `dm`, `ics`, `phys`) and `{{COURSE_NAME}}` (e.g., `概率论与数理统计`), rather than rewriting the hub boilerplate from scratch.

- **Shared `localStorage` key**: `<course>_wrong_book_v1` (e.g., `course_wrong_book_v1`, `prob_wrong_book_v1`, `dm_wrong_book_v1`).
- **Entry Schema**:
  ```json
  {
    "id": "m01-q1-2",
    "module": "01｜核心概念与基础定理",
    "qLabel": "Q1-2",
    "title": "边界条件与易混淆概念辨析",
    "prompt": "...",
    "userAns": "...",
    "correctAns": "...",
    "explanation": "...",
    "noteRef": "第一节 1.2–1.4",
    "wrongCount": 1,
    "manual": false,
    "mastered": false,
    "updatedAt": "2026/12/15 21:30:00"
  }
  ```
  - Note: For a brand-new manually bookmarked item that was answered correctly or not yet graded, `"wrongCount": 0` and `"manual": true` are valid (never falsely display `错 1 次`).
- **Sync Rules in Module Quizzes**:
  - Never record or overwrite wrong-book entries during `silent === true` boot restoration!
  - Define a `WRONG_CATALOG` map covering every wrong-book ID used in the module (each entry holds `qLabel`, `title`, `prompt`, `correctAns`, `explanation`, `noteRef`, and a live `getUserAns()` reader).
  - Add per-sub-question (for multi-part concept/discrimination blocks) and per-panel (for hand-solving widgets) toggle buttons: `<button type="button" class="btn-sm btn-wrong-toggle" data-wrong-btn="<id>" onclick="toggleManualWrong('<id>')">☆ 加入错题本</button>`.
  - `toggleManualWrong(id)`: if already in book and `!mastered`, remove it; otherwise insert/update from `WRONG_CATALOG[id]` with live `userAns`, `manual: true`, `mastered: false`, and `wrongCount` preserved (`0` if newly added). This must work regardless of whether the question is right, wrong, or ungraded.
  - `refreshManualWrongButtons()`: updates `.in-wrong-book` styling, button text (`el.dataset.labelIn || '★ 已在错题本'` vs `el.dataset.labelAdd || '☆ 加入错题本'`), and tooltip on load, inside `writeWrongBook()`, and inside the cross-tab `window.addEventListener('storage', ...)` listener for `WRONG_BOOK_KEY`.
  - On user-triggered grading: wrong/incomplete item → `recordWrongItem(...)` (increments `wrongCount` from `0`, preserves `manual: !!book[idx].manual`, sets `mastered: false`); right item → `markItemMastered(id)` (ONLY sets `mastered: true` when `!book[idx].manual`, so manually pinned items stay `待攻克` until unpinned or manually marked mastered).
  - Header displays live unmastered count pill (`错题 N`) linking to `00_错题集汇总.html`.
- **Hub Features (`00_错题集汇总.html`)**:
  - Cross-tab live sync via `window.addEventListener('storage', ...)`.
  - Filter by Module (`全部模块` / `01` / `02` ...) and Status (`全部状态` / `仅待攻克` / `仅手动收藏` / `已掌握`).
  - Show a `手动收藏` pill when `it.manual` is true; only show `错 N 次` pill when `(it.wrongCount || 0) > 0`; show neutral `收藏时作答：` instead of red `我的错答：` when `(it.wrongCount || 0) === 0 && it.manual`.
  - Blind-review toggle (`隐藏答案与解析（盲刷模式）` + per-card `隐藏本题解析`).
  - Per-card `标为已掌握 / 重标待攻克` and `删除`, global `一键清空` + `撤销清空`, UTF-8 Base64 backup code export/merge-import (merging `wrongCount` via `Math.max` with `?? 0` and `manual` via logical OR), `复制全部 Markdown` (formatting tags cleanly as `待攻克｜手动收藏｜错 N 次` and switching `收藏时作答` / `我的错答`), and Blob download `错题本_导出.md`.

## 4. Mandatory Verification Script
Run on every generated quiz/hub HTML before finishing:
```bash
python3 <skill_dir>/scripts/verify_quiz.py <workspace>/复习笔记/00_错题集汇总.html
python3 <skill_dir>/scripts/verify_quiz.py <workspace>/复习笔记/XX_<模块名>_验收练习.html --hub <workspace>/复习笔记/00_错题集汇总.html
```
The script verifies:
- Zero external `http://`/`https://` URLs (allowlisting standard W3C SVG/XML namespace URIs).
- All inline `<script>` blocks pass `node --check` (zero syntax errors; no external `<script src=...>`).
- No `window.confirm(` calls.
- **Module quiz**: `maxScores` sums to `100`, `toggleManualWrong` + `WRONG_CATALOG` + `toggleAllAnswers` + `resetQ*` + wrong-book sync hooks exist, and every wrong-book ID referenced in `syncWrong('...')` / `recordWrongItem(...)` / `WRONG_CATALOG` has a matching `data-wrong-btn="<id>"`.
- **Hub**: `WRONG_BOOK_KEY`, cross-tab `storage` listener, blind-review toggle, Base64 backup export/import, and Markdown export exist.
- **Cross-file (`--hub`)**: `WRONG_BOOK_KEY` string literals in the quiz and hub are identical and end with `_wrong_book_v1`.
