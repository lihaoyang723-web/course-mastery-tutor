# High-Density Module Note Spec (`XX_<模块名>.md`)

## 1. Anti-Fluff & Completeness Balance
- **Target length**: **280–420 lines** per module (concise enough to read in 25–30 minutes, dense enough that zero exam concepts are skipped).
- **Forbidden filler**:
  - No "本节导览", "在开始之前我们先回忆一下...", or chatty encouragement paragraphs.
  - No decorative emojis (`🎯`, `💡`, `🚀`, `✅` in prose); reserve **`⚠️`** strictly for high-frequency exam traps.
- **Required audit before writing**: Run `python3 <skill_dir>/scripts/audit_courseware.py <course_dir>` (and a targeted `pymupdf` header/text dump across all PDFs in the module plus any official TA notes) to verify every definition, theorem, algorithm, and application example is accounted for.

## 2. Standard Section & Concept Pattern
Organize each module into 4–6 numbered sections matching the lecture flow, followed by a brief pointer to the companion HTML quiz (`XX_<模块名>_验收练习.html`):

For every concept/theorem:
1. **Bold Term + 1-line Formal Definition** (include domain/edge conditions).
2. **1-sentence Intuition / Why it exists** (skip if self-evident).
3. **Exact Formula / Numbered Algorithm Steps** (use Markdown tables for rule comparisons, truth tables, and theorem lists).
4. **1 Compact Worked Example** (`> **简例**：...` using concrete small numbers/variables).
5. **`⚠️` Exam Trap** (call out exact confusion pairs across disciplines, e.g., $A^*$ vs $\neg A$, `` `Backtrack` `` without `^d`, $R_1 \circ R_2$ vs $f \circ g$ order; 独立 vs 互斥 in probability; 正方向/右手定则符号约定 in physics).

## 3. Visual Diagrams & Schematic Rules (跨学科示意图硬性规范)
Whenever a concept in **any STEM / CS discipline** falls into one of the four visual archetypes below, **never leave it as pure text + formulas/tables alone** — embed crisp, self-contained diagrams right next to the explanation:

- **Structure & Composition (结构与组成)**：分层/分块架构、物理装置、拓扑或空间构型（如受力模型/光路/电路、几何体/积分区域、数据结构/树图/自动机、硬件/内存/系统层次）。
- **Principle & Multi-Step Mechanism (原理与多步机制)**：因果链路、状态转移、过程演化或查表/变换路径（如热力学循环/电磁感应/波的干涉衍射过程、概率转移链/贝叶斯树、推理/算法执行步骤、地址翻译/流水线/替换流程）。
- **Geometry, Functions & Distributions (几何、函数与统计形态)**：依赖曲线、区域或矢量场建立直觉的概念（如 PDF/CDF 曲线与拒绝域/置信区间、线性变换/投影/特征空间、电场/磁场矢量线、信号频谱与滤波响应、吞吐率/复杂度曲线）。
- **Side-by-Side Contrasts (易混淆概念/策略/情形对比)**：多分支情形、不同边界条件、不同分布族或不同策略/算法的并排对照。

### Diagram Production & Safety Rules
1. **Asset Priority (三梯队制图策略)**:
   - **Tier 1 — Reuse clean courseware visuals**: Scan the repo/slides first (`assets/*.svg`, vector figures) and copy selected diagrams into `<workspace>/复习笔记/assets/XX/` so notes remain portable and self-contained.
   - **Tier 2 — Programmatically generate vector SVGs**: When slides lack a clean SVG (common in math, probability, physics, and PDF-only courses), write a small Python script to generate crisp, Chinese-labeled `.svg` diagrams in `<workspace>/复习笔记/assets/XX/` (pure SVG for structural schematics / state diagrams / free-body & optical diagrams / memory layouts; `matplotlib` `.svg` export for exact math curves, shaded probability areas, vector fields, and data plots).
   - **Tier 3 — Compact text schematics as supplement**: For worked bit-level, algebraic, or step-by-step state traces (e.g., address bit slices, matrix/table transitions), pair the SVG with a compact fenced `text` diagram directly inside the worked example.
2. **Dark/Light Theme Safety**:
   - Transparent SVGs with dark ink become unreadable in dark-mode Markdown previews (VS Code / Obsidian). Always wrap copied or generated SVGs in a white rounded card (`fill="#ffffff"`, light border `#d8e2ec`, `16–20px` padding, shifting inner content by `translate(pad - vx, pad - vy)` to handle non-zero/negative `viewBox` origins).
3. **Composites & Readability**:
   - Combine 2–3 sequential steps or side-by-side contrasts into a **vertical stack at native width (`~900–1100px`)** rather than ultra-wide `2000px+` grids that shrink text in Markdown preview panes.
   - When merging multiple SVGs, **prefix every `<defs>` `id` per sub-panel** (`p0-`, `p1-`, ...) and rewrite matching `url(#...)` / `href="#..."` references so arrowheads, clip-paths, and gradients never collide.
4. **Markdown Alt-Text Safety**:
   - Reference via relative paths (`![简洁中文图注](./assets/XX/01_name.svg)`).
   - **Never put raw `[` or `]` inside image alt text** (e.g., avoid `![W[24][0]](...)` or `![f[x]](...)`), which breaks CommonMark/VS Code image parsing.

## 4. KaTeX & Markdown Rendering Safety Rules
1. **Never write raw ASCII `'` immediately before a closing `$`** when followed by punctuation or CJK characters (e.g., `$C_1'$，`). Always write **`^\prime`** (`$C_1^\prime$`) and leave a space around inline math adjacent to CJK punctuation if needed.
2. **Never write bare superscripts like `$^d$` without a base** inside tables or prose; write `$l^d$` or inline code `` `^d` ``.
3. **Keep `$` balanced per line**: Escape literal currency `$` as `\$` outside backticks.
4. **Verification script** (must run after creating/editing any note):
   ```bash
   python3 <skill_dir>/scripts/verify_note.py <path_to_md>
   ```
   Use `--min-lines` / `--max-lines` only when a syllabus module is genuinely shorter or broader (do not pad fluff just to hit 280 lines). The script checks line count, balanced `$` outside code spans/fences, raw `'$`, bare `$^`, bracket-free image alt text, image file existence (including titles and rejecting remote image URLs), valid SVG XML, zero duplicate `id`s, and intact `url(#...)` / `href="#..."` references.
