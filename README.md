# course-mastery-tutor

> A dual-skill suite for university STEM/CS exam mastery: high-density notes, theme-safe SVG diagrams, 100% offline interactive quizzes + cross-module wrong-question books, and optional 1080p cinematic micro-lecture videos.

包含两个配合使用的开源 Agent Skill：

1. **`course-mastery-tutor`**：把零散、全英文、动辄上百页动画膨胀的理工科/CS 课程资料（离散数学、概率论与数理统计、大学物理、微积分、计组/ICS 等），系统化转化为 **高密度中文笔记 + 矢量示意图 + 100% 离线交互测验 + 跨模块错题本** 的五阶段复习闭环。
2. **`cinematic-lecture-video`**（可选配套）：将动态算法、反直觉证明、空间变换与易混淆对比，渲染为 `1920x1080` `30fps` 的 **3Blue1Brown × Bilibili 科学动效微课视频**，配双轨中文神经语音（`edge-tts`）与语义配色浮动字幕。

---

## `course-mastery-tutor` 五阶段复习闭环

```mermaid
flowchart LR
    S1["Stage 1: 课件去重与预算"] --> S2["Stage 2: 高密度笔记 + SVG"]
    S2 --> S3["Stage 3: 离线测验 + 错题本"]
    S3 --> S4["Stage 4: 可选高 ROI 动态视频"]
    S4 --> S5["Stage 5: 难度加权进度验收"]
```

| 阶段 | 产出 | 核心设计 |
|---|---|---|
| **Stage 1: 课件审计与拆分** | 复习计划与 4–6 个模块 | SHA-256 去重重复教材 PDF、识别动画膨胀页数、标出“AI 辅助实验但考场手推”陷阱与未做作业，按 Quiz 覆盖与区分度难点排优先级 |
| **Stage 2: 高密度模块化笔记** | `复习笔记/XX_<模块名>.md` + `assets/XX/*.svg` | 严格控制在 **280–420 行**（零废话、零漏点），四段式结构（精确定义 + 一句话直觉 → 公式/步骤 → 具体小例 → `⚠️` 陷阱），三梯队制图 + 暗色模式白底卡片封装 |
| **Stage 3: 离线交互测验与错题本** | `XX_<模块名>_验收练习.html` + `00_错题集汇总.html` + `错题本.md` | **零外部 CDN** 双击即用；30–40% 概念辨析 + 60–70% 交互手推（总分 100）；三层持久化（`localStorage` + `#s=` + UTF-8 Base64 进度码）；无弹窗 `撤销重置`、盲刷隐藏解析、自动错题同步 + `☆ 手动收藏`（`wrongCount: 0` 语义不失真） |
| **Stage 4: 可选动态演示视频** | `复习笔记/videos/*.mp4`（或降级为分步 SVG） | 检测到 `cinematic-lecture-video` 时自动为 1–3 个高 ROI 动态机制/反直觉证明生成 60–90s 视频；未安装时自动优雅降级为多步纵向 SVG + 逐步状态跟踪文本 |
| **Stage 5: 验收与瓶颈推进** | 剩余工作量报告 + `错题本.md` 更新 | 模块测验 `≥ 90` 且清零 `待攻克` 后，同时按**模块数**和**考试难度权重（%）**汇报剩余任务 |

---

## `cinematic-lecture-video` 配套视频 Skill

- **严格 ROI 门禁（Scope Gate）**：仅针对动态状态演化（DPLL 回溯、图闭包合并、栈帧/缓存轨迹）、反直觉证明、空间/结构变换与高混淆对比做视频；拒绝给静态定义表或机械刷题浪费视频时长。
- **双引擎选型**：
  - **ManimCE**（`manim` + `xelatex`，跨平台）：适合连续数学、概率分布曲线、物理场、3D 坐标与复杂 LaTeX 推导，提供 [manim_cinematic_base.py](./skills/cinematic-lecture-video/scripts/manim_cinematic_base.py)。
  - **Native Swift**（`CoreGraphics` + `AVFoundation`，仅 macOS）：适合 CS 状态机、CFG、内存布局与带放大镜/光晕的高速 30fps 渲染。
- **双轨字幕与音画锁帧**：`script.json` 严格分离屏幕规范数学字幕（`caption`）与口语化中文 TTS 文本（`spoken`），通过 [synth_dual_track.py](./skills/cinematic-lecture-video/scripts/synth_dual_track.py) 生成逐句音频与 `timeline.json`。
- **简体中文字体与语义配色规范**：详见 [style-spec.md](./skills/cinematic-lecture-video/references/style-spec.md)（macOS 默认锁定 `PingFang SC` / `Songti SC` / `Menlo`，严禁 `HiraginoSans`；Linux/Windows 可通过 `CINEMATIC_FONT_SANS`、`CINEMATIC_FONT_SONG`、`CINEMATIC_FONT_MONO` 覆盖为大陆简体中文字体）。
- **强制视觉与流 QA 门禁**：渲染后必须用 `ffmpeg` 抽帧目检字形/排版/遮挡，并用 `ffprobe` 校验分辨率、帧率与音频流时长。

---

## 目录结构

```text
course-mastery-tutor/
├── LICENSE
├── .gitignore
├── README.md
└── skills/
    ├── course-mastery-tutor/
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── note-style-spec.md          # 笔记密度、跨学科制图与 KaTeX 安全规范
    │   │   └── quiz-and-wrongbook-spec.md  # 离线测验、三层持久化与错题本规范
    │   ├── scripts/
    │   │   ├── audit_courseware.py         # Stage 1 课件去重、SVG 盘点与 PDF 动画膨胀检测
    │   │   ├── verify_note.py              # 笔记行数、KaTeX、图链与 SVG XML/ID 校验
    │   │   └── verify_quiz.py              # 离线零外链、JS 语法、满分/按钮覆盖与跨文件 key 校验
    │   └── templates/
    │       └── 00_wrong_book_hub.html      # 开箱即用的 100% 离线跨模块错题本模板
    └── cinematic-lecture-video/
        ├── SKILL.md
        ├── references/
        │   └── style-spec.md               # 3B1B × Bilibili 深海语义配色、字体与双轨字幕规范
        └── scripts/
            ├── manim_cinematic_base.py     # 可复用 ManimCE 深海主题与视觉原语基类
            └── synth_dual_track.py         # 双轨 script.json → 逐句 TTS 与 timeline.json
```

---

## 快速安装

### 同时安装两个 Skill（推荐）

- **Antigravity**:
  ```bash
  cp -r skills/* ~/.gemini/config/skills/
  ```
- **Claude Code**:
  ```bash
  cp -r skills/* ~/.claude/skills/
  ```
- **Cursor**:
  ```bash
  mkdir -p .cursor/skills && cp -r skills/* .cursor/skills/
  ```
- **Codex CLI**:
  ```bash
  cp -r skills/* ~/.codex/skills/
  ```

### 仅安装 `course-mastery-tutor`

把上面命令中的 `skills/*` 改为 `skills/course-mastery-tutor` 即可；未安装 `cinematic-lecture-video` 时 Stage 4 会自动降级为多步纵向 SVG 图示。

---

## 依赖说明

- **`course-mastery-tutor` 必需**：
  - `python3`（3.10+）— 运行 `audit_courseware.py`、`verify_note.py`、`verify_quiz.py`（均为标准库）。
  - `node` — `verify_quiz.py` 调用 `node --check` 校验内联 `<script>` 语法。
- **`course-mastery-tutor` 推荐（按需安装）**：
  - `pymupdf`（`pip install pymupdf`）— 让 `audit_courseware.py` 统计 PDF 页数、文本密度与动画膨胀比例。
  - `matplotlib`（`pip install matplotlib`）— Stage 2 生成函数/分布曲线与矢量场 SVG 时使用。
- **`cinematic-lecture-video` 依赖（仅使用视频功能时需要）**：
  - `edge-tts`（`pip install edge-tts`）— 合成双轨中文神经配音。
  - `ffmpeg` / `ffprobe` — 抽帧视觉 QA 与视频流校验。
  - `manim` + `xelatex`（ManimCE 渲染引擎，建议独立 venv 安装）。
  - macOS Xcode Command Line Tools（可选，仅 Native Swift `CoreGraphics` + `AVFoundation` 引擎需要）。

---

## 示例提示词

1. **Stage 1 课件体检与排期**：
   > 用 `course-mastery-tutor` 扫描我当前的课程文件夹，下周五期中测验，同时还在修概统和大物，帮我去重课件并给出按难度权重划分的模块计划。
2. **Stage 2 高密度笔记**：
   > 按 `course-mastery-tutor` 生成 `01_命题逻辑与自然演绎` 的复习笔记，要求配齐主题安全的 SVG 示意图并通过校验脚本。
3. **Stage 3 离线测验与错题本**：
   > 给模块 01 生成 100 分制的 100% 离线验收练习 HTML，并初始化 `00_错题集汇总.html` 和 `错题本.md`，确保通过 `verify_quiz.py --hub` 校验。
4. **配套动态微课视频**：
   > 用 `cinematic-lecture-video` 为“DPLL 决策传播与回溯”做一个 60–90 秒的 1080p 讲解视频，按双轨字幕规范先出 `script.json` 再渲染并完成抽帧 QA。
5. **Stage 5 进度验收**：
   > 模块 01 我已经刷到 92 分并清完待攻克错题，更新 `错题本.md` 并汇报剩余模块数和难度权重。

## 脚本直接调用

```bash
# course-mastery-tutor
python3 skills/course-mastery-tutor/scripts/audit_courseware.py <course_dir>
python3 skills/course-mastery-tutor/scripts/verify_note.py <workspace>/复习笔记/01_模块名.md
python3 skills/course-mastery-tutor/scripts/verify_quiz.py <workspace>/复习笔记/00_错题集汇总.html
python3 skills/course-mastery-tutor/scripts/verify_quiz.py <workspace>/复习笔记/01_模块名_验收练习.html --hub <workspace>/复习笔记/00_错题集汇总.html

# cinematic-lecture-video
python3 skills/cinematic-lecture-video/scripts/synth_dual_track.py --input script.json --out-dir ./audio --timeline timeline.json
```

## 版权提醒

本仓库只包含工作流规范、脚本与空白模板，不含任何课程材料。如果你打算将生成的个人复习笔记或示例站点公开发布，请勿直接上传受版权保护的教材 PDF、课程原版 PPT 截图或未授权真题原卷，建议改用公开知识点或自绘矢量 SVG 作为演示素材。

## License

[MIT](./LICENSE)
