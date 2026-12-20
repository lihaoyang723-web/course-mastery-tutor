"""
Reusable ManimCE base scene and cinematic primitives matching the
3Blue1Brown x Bilibili scientific aesthetic with Mainland Simplified Chinese fonts.
"""
import math
import os
import numpy as np
from manim import (
    BLUE,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    VGroup,
    Circle,
    Dot,
    Line,
    RoundedRectangle,
    Scene,
    TexTemplate,
    Text,
    MathTex,
    Tex,
)

# Semantic Dark-Ocean Palette
C_BG_TOP = "#02060B"
C_BG_BOT = "#071420"
C_CYAN = "#67D5FF"
C_ICE = "#9ED8FF"
C_AMBER = "#F5B841"
C_ROSE = "#FF6B9E"
C_MINT = "#6EE7B7"
C_WHITE = "#F1F5F9"
C_MUTED = "#7D93A8"

# Mainland Simplified Chinese fonts (NEVER use HiraginoSans on macOS).
# Override via env vars on Linux/Windows (e.g. Noto Sans CJK SC / Noto Serif CJK SC).
FONT_CN_SANS = os.environ.get("CINEMATIC_FONT_SANS", "PingFang SC")
FONT_CN_SONG = os.environ.get("CINEMATIC_FONT_SONG", "Songti SC")
FONT_MONO = os.environ.get("CINEMATIC_FONT_MONO", "Menlo")


def make_cjk_tex_template() -> TexTemplate:
    """XeLaTeX + xeCJK template locked to Mainland Simplified Chinese fonts."""
    tpl = TexTemplate(
        tex_compiler="xelatex",
        output_format=".xdv",
        documentclass=r"\documentclass[preview]{standalone}",
    )
    tpl.add_to_preamble(
        rf"""
\usepackage{{amsmath,amssymb,amsfonts}}
\usepackage{{xeCJK}}
\setCJKmainfont{{{FONT_CN_SANS}}}
\setCJKsansfont{{{FONT_CN_SANS}}}
\setCJKmonofont{{{FONT_CN_SANS}}}
"""
    )
    return tpl


def circle_tangent_points(ext_pt: np.ndarray, center: np.ndarray, radius: float):
    """Return the two exact geometric tangent points from ext_pt to circle(center, radius)."""
    dx = center[0] - ext_pt[0]
    dy = center[1] - ext_pt[1]
    d = max(radius + 0.05, math.hypot(dx, dy))
    base = math.atan2(dy, dx)
    offset = math.acos(radius / d)
    a1 = base + math.pi - offset
    a2 = base + math.pi + offset
    p1 = center + np.array([math.cos(a1) * radius, math.sin(a1) * radius, 0.0])
    p2 = center + np.array([math.cos(a2) * radius, math.sin(a2) * radius, 0.0])
    return p1, p2


class CinematicLectureScene(Scene):
    """Base Scene with dark-ocean backdrop, bilingual HUD, zoom loupe, and semantic subtitles."""

    def setup_canvas(self):
        self.camera.background_color = C_BG_TOP
        self.cjk_tex_template = make_cjk_tex_template()

    def build_hud(self, en_meta: str, cn_title: str) -> VGroup:
        meta = Text(en_meta, font=FONT_MONO, font_size=18, color=C_CYAN).set_opacity(0.88)
        title = Text(cn_title, font=FONT_CN_SANS, font_size=30, weight="SEMIBOLD", color=C_WHITE)
        title.next_to(meta, DOWN, aligned_edge=LEFT, buff=0.08)
        hud = VGroup(meta, title)
        hud.to_corner(UP + LEFT, buff=0.42)
        return hud

    def build_state_badge(self, label: str, color: str = C_CYAN) -> VGroup:
        txt = Text(label, font=FONT_MONO, font_size=17, weight="BOLD", color=color)
        dot = Dot(radius=0.06, color=color)
        inner = VGroup(dot, txt).arrange(RIGHT, buff=0.14)
        pill = RoundedRectangle(
            corner_radius=0.22,
            width=inner.width + 0.44,
            height=0.44,
            stroke_color=color,
            stroke_width=1.6,
            fill_color=color,
            fill_opacity=0.12,
        )
        inner.move_to(pill.get_center())
        badge = VGroup(pill, inner)
        badge.to_corner(UP + RIGHT, buff=0.42)
        return badge

    def build_pipeline_node(self, step_label: str, tex_str: str, color: str = C_CYAN, radius: float = 0.72) -> VGroup:
        step_txt = Text(step_label, font=FONT_MONO, font_size=16, color=C_MUTED)
        ring = Circle(
            radius=radius,
            stroke_color=color,
            stroke_width=2.8,
            fill_color="#050C16",
            fill_opacity=0.75,
        )
        math_mob = MathTex(tex_str, color=color, font_size=46).move_to(ring.get_center())
        step_txt.next_to(ring, UP, buff=0.14)
        return VGroup(step_txt, ring, math_mob)

    def build_zoom_loupe(
        self,
        center: np.ndarray,
        radius: float,
        header: str,
        content_mob,
        footer: str,
        color: str = C_CYAN,
        anchor_point: np.ndarray = None,
    ) -> VGroup:
        outer = Circle(radius=radius + 0.08, stroke_color=color, stroke_width=1.2, stroke_opacity=0.28)
        outer.move_to(center)
        lens = Circle(
            radius=radius,
            stroke_color=color,
            stroke_width=2.6,
            fill_color="#050E18",
            fill_opacity=0.92,
        )
        lens.move_to(center)
        head_mob = Text(header, font=FONT_MONO, font_size=17, color=color).move_to(center + UP * (radius * 0.56))
        content_mob.move_to(center)
        foot_mob = Text(footer, font=FONT_CN_SANS, font_size=22, color=color).move_to(center + DOWN * (radius * 0.52))

        group = VGroup(outer, lens, head_mob, content_mob, foot_mob)
        if anchor_point is not None:
            t1, t2 = circle_tangent_points(anchor_point, center, radius)
            l1 = Line(anchor_point, t1, stroke_color=color, stroke_width=1.4, stroke_opacity=0.45)
            l2 = Line(anchor_point, t2, stroke_color=color, stroke_width=1.4, stroke_opacity=0.45)
            group = VGroup(l1, l2, outer, lens, head_mob, content_mob, foot_mob)
        return group

    def build_semantic_subtitle(self, runs: list, font_size: int = 28) -> VGroup:
        """
        Build a single-line bottom Songti subtitle from [(text, color), ...] tuples.
        Renders floating text with subtle transparency and zero opaque black box.
        """
        mobs = []
        for text, col in runs:
            m = Text(text, font=FONT_CN_SONG, font_size=font_size, weight="BOLD", color=col)
            mobs.append(m)
        grp = VGroup(*mobs).arrange(RIGHT, buff=0.04, aligned_edge=DOWN)
        grp.to_edge(DOWN, buff=0.42)
        return grp
