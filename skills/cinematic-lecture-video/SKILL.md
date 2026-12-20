---
name: cinematic-lecture-video
description: >-
  Creates 1080p 30fps animated explainer lecture videos for computer science,
  mathematics, probability, and physics with synchronized Chinese neural
  voiceover, semantic color-matched subtitles, and a 3Blue1Brown x Bilibili
  cinematic visual style. Use when the user asks to generate an animated
  lecture video, visualize a dynamic algorithm/proof/derivation, or use
  ManimCE or native macOS rendering for educational videos.
---

# Cinematic Lecture Video

Produces high-retention 60–120s micro-lecture videos (`1920x1080`, `30fps`, H.264 + AAC) combining 3Blue1Brown mathematical clarity with dark-teal scientific motion graphics, dual-track Chinese subtitles, and per-sentence neural TTS synchronization.

## 1. Scope Gate (ROI Check)

Only build animated videos for **high-ROI topics**:
- Dynamic state evolutions (backtracking, pointers, TM tape heads, graph/closure merges, cache/stack frames).
- Hard/counter-intuitive proofs (Cantor diagonalization, self-reference undecidability, induction transformations).
- Spatial/structural transformations (CFG loop breaking, separation logic heap splitting, continuous probability/physics curves).
- High-confusion side-by-side misconception contrasts (e.g., $\forall x \exists y$ vs. $\exists y \forall x$).

Do **not** waste video on static definition lists, truth tables, or mechanical drill exercises (use concise Markdown notes + interactive HTML quizzes for those).

## 2. Engine Selection

| Topic Characteristics | Recommended Engine | Entrypoint / Runtime |
|---|---|---|
| Continuous math, probability curves, calculus/physics fields, 3D axes, complex LaTeX `TransformMatchingTex` | **ManimCE** (`manim` + `xelatex`) | `manim` (or your dedicated venv's `$MANIM_VENV/bin/manim`) + [manim_cinematic_base.py](./scripts/manim_cinematic_base.py) |
| CS state machines, DPLL/SAT stacks, CFG graphs, memory blocks, bit/cache diagrams with volumetric glow & zoom loupes | **Native Swift (`CoreGraphics` + `AVFoundation`)** | Fast 30fps native renderer (`swiftc -O -module-cache-path /tmp/swift_modcache`) — *macOS only; use ManimCE on Linux/Windows* |

## 3. Production Workflow

### Step 1: Author Dual-Track Script (`script.json`)
Strictly separate what appears on screen from what the TTS engine reads aloud:
- **`caption`** (on-screen subtitle): Normative math notation (`M ∥ F`, `(¬1 ∨ 2)`, `1ᵈ`, `^d`, `∀x∃y`), concise phrasing, and semantic highlight tags (`cyan` / `amber` / `rose` / `mint`).
- **`spoken`** (TTS voice track): Pure spoken Chinese with Chinese numerals (`一` instead of `1`), natural commas/periods for breathing, and natural phrasings (`一的上标 d` instead of `1ᵈ`). Never put raw ASCII math operators or spaces around single letters inside `spoken`.

### Step 2: Synthesize Per-Sentence Audio & Timeline
Run the helper script (use your dedicated venv's `python` if `edge-tts` / `manim` are installed inside one):
```bash
python3 <skill_dir>/scripts/synth_dual_track.py \
  --input script.json --out-dir ./audio --timeline timeline.json
```
Default voice is `zh-CN-YunyangNeural` (`rate="+0%"`). Lock every animation trigger in the scene directly to `timeline.json` clip timestamps (`start`, `end`, `display_end`) so audio and visuals never drift.

### Step 3: Build Scene Following Visual Spec
Read [style-spec.md](./references/style-spec.md) before authoring scene visuals. Non-negotiable rules:
1. **Mainland Simplified Chinese Fonts Only**: On macOS, use `STSongti-SC-Bold` (subtitles), `PingFangSC-Semibold` / `PingFangSC-Medium` / `PingFangSC-Regular` (HUD/labels), `STIXGeneral-Bold` (math), and `Menlo-Regular` (metadata/code). **NEVER** use `HiraginoSans` (Japanese JIS font renders `解/这/步/策` incorrectly). On Linux/Windows, override `CINEMATIC_FONT_SANS` / `CINEMATIC_FONT_SONG` / `CINEMATIC_FONT_MONO` with Mainland Simplified Chinese fonts (e.g., `Noto Sans CJK SC` / `Noto Serif CJK SC`).
2. **Semantic Color Coding**: Ice Cyan `#67D5FF` (active flow/propagation), Warm Amber `#F5B841` (decisions/backtrack/warnings), Rose Pink `#FF6B9E` (falsified literals/conflicts/errors), Mint Green `#6EE7B7` (satisfied/verdict).
3. **Key Visual Primitives**: Top-left bilingual HUD + top-right pulsing state pill, smooth-gliding focus rectangle, Macro-to-Micro Circular Zoom Loupe with 1px tangent leader lines, indexed `STEP 01..N` pipeline rings, and floating Songti semantic subtitles (no opaque black subtitle box).

### Step 4: Render & Mandatory Visual QA Gate
1. Render at 1080p (`manim -qh` for ManimCE or `swiftc -O` + `AVAssetWriter` for native Swift on macOS).
2. Extract 3–4 key frames (intro, derivation/loupe, conflict/turning point, conclusion) via `ffmpeg` and inspect every extracted frame visually:
   - Verify Simplified Chinese glyphs (`解/这/条/步/策`) are standard Mainland forms;
   - Verify zero text overlap, clipping, or tangent line crossing;
   - Verify subtitle color highlights match on-screen elements.
3. Verify final MP4 streams (`1920x1080`, `30fps` or `60fps`, AAC audio present, matching duration) using `ffprobe`.
