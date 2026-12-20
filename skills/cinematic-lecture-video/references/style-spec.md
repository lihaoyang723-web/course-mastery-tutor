# Cinematic Lecture Visual & Audio Specification

Design system synthesized from 3Blue1Brown mathematical clarity and Bilibili scientific motion graphics (ref: UP主「比特新语」).

---

## 1. Color Palette (Semantic Dark-Ocean Theme)

| Token | Hex | Usage |
|---|---|---|
| `C_BG_TOP` | `#02060B` | Top canvas background / deep void |
| `C_BG_BOT` | `#071420` | Bottom canvas background (subtle deep-teal gradient) |
| `C_CYAN` | `#67D5FF` | Primary active focus, propagation beams, forced literals, zoom loupe rim |
| `C_ICE` | `#9ED8FF` | Low-opacity (`5%–10%`) background network lattice & subtle highlights |
| `C_AMBER` | `#F5B841` | Decisions (`1ᵈ`), backtrack flips, caution callouts |
| `C_ROSE` | `#FF6B9E` | Falsified literals, conflicts, red cross-out slashes, shockwaves |
| `C_MINT` | `#6EE7B7` | Verified/satisfied clauses, final `SAT` / Q.E.D. verdict |
| `C_WHITE` | `#F1F5F9` | Standard formula text & primary subtitle text |
| `C_MUTED` | `#7D93A8` | Secondary labels, step indices, bottom-right timer |

**Atmospheric Lighting**:
- Add a soft diagonal volumetric light beam from top-right `(1780, -40)` tinted at ~11% opacity with the current phase's semantic accent (`C_CYAN` → `C_ROSE` → `C_AMBER` → `C_MINT`).
- Keep background node-and-edge lattices at `<= 8%` opacity so foreground math always dominates.

---

## 2. Typography & Font Whitelist (CRITICAL)

MacOS `HiraginoSans-W3/W6` uses Japanese JIS glyph variants (corrupting characters like `解`, `这`, `步`, `策`). **Strictly enforce**:

| Role | Font Name (CoreText / Pango) | Size (1080p) | Notes |
|---|---|---:|---|
| Top-Left English Meta | `Menlo-Regular` | 17px | Uppercase tracked-out metadata with `·` separators |
| Top-Left Chinese Title | `PingFangSC-Semibold` (Pango: `PingFang SC`) | 28px | Concise 1-line topic title |
| Micro State Badges | `Menlo-Bold` | 16px | `INIT`, `PROPAGATE`, `CONFLICT`, `SATISFIED` |
| Formula & Node Math | `STIXGeneral-Bold` / `STIXGeneral-Regular` | 42–68px | Authentic LaTeX serif math look |
| Diagram Annotations | `PingFangSC-Medium` | 22px | Concise callout lines |
| Bottom Subtitles (CN) | `STSongti-SC-Bold` (Pango: `Songti SC`) | 36px | Floating with subtle dark drop-shadow; **no black box** |
| Bottom Subtitles (Math) | `STIXGeneral-Bold` | 36px | Inline math runs; render `ᵈ` as elevated `21px` superscript |

**Never use**: `HiraginoSans-W3`, `HiraginoSans-W6`, `SongtiSC-Regular` (resolves to Helvetica).

**Cross-Platform Note**: On macOS, keep the default `PingFang SC` / `Songti SC` / `Menlo`. On Linux or Windows, override `CINEMATIC_FONT_SANS`, `CINEMATIC_FONT_SONG`, and `CINEMATIC_FONT_MONO` to Mainland Simplified Chinese fonts (e.g., `Noto Sans CJK SC`, `Noto Serif CJK SC`, `DejaVu Sans Mono`).

---

## 3. 1080p Safe-Zone Layout Grid

- **Top-Left (`x: 64, y: 40..100`)**: Bilingual editorial HUD (`COURSE · LECTURE · TOPIC` + Chinese title).
- **Top-Right (`x: 1620..1856, y: 46..84`)**: Pulsing status dot + current phase micro-pill.
- **Upper Macro Strip (`y: 160..270`)**: Global equation/formula/problem overview with smooth-gliding focus frame.
- **Center Focal Stage (`y: 340..780`)**:
  - **Left/Center-Left**: Indexed pipeline rings (`STEP 01`, `STEP 02`, `STEP 03`) or step-by-step derivation chain.
  - **Right (`center ~ (1465, 555), r = 178`)**: Macro-to-Micro Circular Zoom Loupe connected to the active macro item via two `1.2px` exact geometric tangent leader lines. Transforms into a Hero Verdict Lens at the end.
- **Bottom Subtitle Zone (`y: 930..1030`)**: Centered 1-line floating `STSongti-SC-Bold` subtitle with 2–4 semantically color-matched keywords.
- **Bottom Margin (`y: 1038..1080`)**: Muted `mm:ss / mm:ss` timer on right + `4px` glowing hairline progress bar along bottom edge.

---

## 4. Dual-Track Script Rules (`script.json`)

Each entry in `script.json` has:
```json
[
  {
    "id": "c01",
    "caption": "我们求解这 5 条子句，第 1 步先猜 1 = T，记作决策文字 1ᵈ。",
    "spoken": "我们求解这五条子句。第一步，规定先猜一为真，记作决策文字，一的上标 d。",
    "pause_after": 0.45,
    "highlights": [
      { "match": "1 = T", "color": "amber", "math": true },
      { "match": "1ᵈ", "color": "amber", "math": true }
    ]
  }
]
```
- Keep each `caption` under **36–40 visual characters** so it stays a clean single line at `36px`.
- In `spoken`, spell out digits (`一、二、三、五`), replace `¬` with `非`, `∨` with `或`, `∧` with `并且`, `→` with `推`, `∥` with `双竖线`, and insert commas where natural pauses belong.
