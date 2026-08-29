"""RealTimeData.ai — minimal-luxe brand logo + lockups, rendered as stills.
Style: deep ocean + cream, hairline Montserrat caps with wide tracking, a single gold accent.
Render (transparent):  manim -s -t -r 2400,800 brand/logo.py <Scene> --media_dir brand/out
Scenes: LogoDark (on ocean), LogoLight (on cream), LogoTransparentLight, LogoTransparentDark, Avatar
"""
from __future__ import annotations
from manim import *

# Brand palette (refined from the existing HeyGen coastal kit)
OCEAN = "#0E2A38"   # deep ocean — authority / dark bg
GOLD  = "#C8AF85"   # sand gold — the single accent
CREAM = "#F6F2EE"   # cream — text on dark
SAGE  = "#A6B199"   # sage — secondary
AQUA  = "#3AD9B7"   # electric aqua — reserved for motion/CTA only

DISP = "Montserrat"          # geometric luxe sans
TRACK = 0.34                 # wide letter-spacing (the luxe signature)


def tracked(s: str, **kw) -> Text:
    """Letter-spaced caps via inter-character spaces — the minimal-luxe wordmark treatment."""
    return Text("  ".join(list(s)), font=DISP, **kw)


def wordmark(ink=CREAM, accent=GOLD) -> VGroup:
    # REALTIMEDATA  ·AI  — thin caps, gold accent on the suffix + a hairline rule
    main = tracked("REALTIMEDATA", weight=THIN, color=ink).scale(0.92)
    dot  = Text("·", font=DISP, weight=LIGHT, color=accent).scale(1.2)
    ai   = tracked("AI", weight=LIGHT, color=accent).scale(0.92)
    row = VGroup(main, dot, ai).arrange(RIGHT, buff=0.42)
    rule = Line(row.get_left(), row.get_right(), color=accent, stroke_width=1.2)
    rule.set_opacity(0.7).next_to(row, DOWN, buff=0.28)
    tag = tracked("AI OPERATIONS, REAL TIME", weight=LIGHT, color=ink).scale(0.26)
    tag.set_opacity(0.65).next_to(rule, DOWN, buff=0.24)
    # tiny gold mark — a single rotated square "data node" left of the wordmark
    node = Square(side_length=0.30, color=accent, fill_color=accent, fill_opacity=1,
                  stroke_width=0).rotate(PI / 4)
    lock = VGroup(node, VGroup(row, rule, tag)).arrange(RIGHT, buff=0.55)
    return lock


class _Base(Scene):
    BG = OCEAN; INK = CREAM; TRANSPARENT = False
    def construct(self):
        if not self.TRANSPARENT:
            self.camera.background_color = self.BG
        self.add(wordmark(ink=self.INK).move_to(ORIGIN))


class LogoDark(_Base):           BG = OCEAN; INK = CREAM
class LogoLight(_Base):          BG = CREAM; INK = OCEAN
class LogoTransparentLight(_Base):  TRANSPARENT = True; INK = CREAM   # for dark video bgs
class LogoTransparentDark(_Base):   TRANSPARENT = True; INK = OCEAN   # for light bgs


class Avatar(Scene):
    """Square profile/channel mark — the gold node + RTD monogram on ocean. Fills the frame."""
    def construct(self):
        self.camera.background_color = OCEAN
        node = Square(side_length=2.4, color=GOLD, stroke_width=3.0,
                      fill_opacity=0).rotate(PI / 4)
        mono = Text("R", font=DISP, weight=THIN, color=CREAM).scale(2.6)
        ai = tracked("AI", weight=LIGHT, color=GOLD).scale(0.5).next_to(mono, DOWN, buff=0.30)
        mark = VGroup(node, VGroup(mono, ai).move_to(node.get_center()))
        mark.scale_to_fit_height(6.4).move_to(ORIGIN)
        self.add(mark)
