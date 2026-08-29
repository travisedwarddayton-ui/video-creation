"""Phase B + C — Manim: the byte stream physically becomes 8-KB LOB pages chained off the
row (B), then the contrast: the whole image goes to object storage, the table stays skinny (C).
Render:  manim -qh -r 1280,720 --fps 30 phase_b_manim.py Pages Contrast
"""
from manim import *

OCEAN = "#0E2A38"; INK = "#081b26"; GOLD = "#C8AF85"; CREAM = "#F6F2EE"
SAGE = "#A6B199"; AQUA = "#3AD9B7"; BAD = "#8a4a4a"
HEXSTR = "000000306674797068656963000000006d6966314d6948424d6948454d6950723000"
config.background_color = OCEAN

def T(s, size=30, color=CREAM, weight=LIGHT, font="Montserrat"):
    return Text(s, font=font, font_size=size, color=color, weight=weight)

def M(s, size=22, color=SAGE):
    return Text(s, font="DejaVu Sans Mono", font_size=size, color=color)


class Pages(Scene):
    def construct(self):
        title = T("…and lands as 8-KB pages, chained off your row", 34).to_edge(UP, buff=0.5).to_edge(LEFT, buff=0.7)
        rule = Rectangle(width=1.9, height=0.03, fill_color=GOLD, fill_opacity=1, stroke_width=0)\
            .next_to(title, DOWN, buff=0.14).align_to(title, LEFT)
        self.play(FadeIn(title), FadeIn(rule), run_time=0.5)

        # byte stream chunks into a page
        stream = M(HEXSTR, 20, GOLD).move_to(UP * 1.7)
        self.play(Write(stream), run_time=0.9)
        page = RoundedRectangle(corner_radius=0.08, width=1.9, height=2.1,
                                stroke_color=GOLD, fill_color=INK, fill_opacity=1).move_to(LEFT * 5.1 + DOWN * 0.9)
        plabel = M("PAGE 1\n8,192 B", 16, CREAM).move_to(page)
        self.play(Transform(stream, VGroup(page, plabel)), run_time=1.0)

        # pages multiply into a chain
        pages = VGroup(*[
            RoundedRectangle(corner_radius=0.06, width=0.62, height=0.8,
                             stroke_color=GOLD, stroke_width=1.6, fill_color=INK, fill_opacity=1)
            for _ in range(14)])
        pages.arrange(RIGHT, buff=0.14).move_to(DOWN * 0.9 + RIGHT * 1.6)
        dots = M("…", 30, GOLD).next_to(pages, RIGHT, buff=0.18)
        n607 = T("607 LOB pages — for ONE row", 26, GOLD, weight=NORMAL)\
            .next_to(pages, DOWN, buff=0.5).align_to(pages, LEFT)
        self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.3) for p in pages],
                              lag_ratio=0.06), FadeIn(dots), run_time=1.4)
        self.play(FadeIn(n607, shift=UP * 0.2), run_time=0.5)

        # the row, pointing at the chain
        row = VGroup(
            Rectangle(width=1.5, height=0.62, stroke_color=SAGE, fill_color=INK, fill_opacity=1),
            Rectangle(width=1.9, height=0.62, stroke_color=SAGE, fill_color=INK, fill_opacity=1),
            Rectangle(width=2.2, height=0.62, stroke_color=AQUA, fill_color=INK, fill_opacity=1),
        ).arrange(RIGHT, buff=0).move_to(UP * 1.6 + RIGHT * 0.6)
        rl = VGroup(M("PhotoId 1", 15, CREAM).move_to(row[0]),
                    M("2026-06-28", 15, CREAM).move_to(row[1]),
                    M("ImgData ⟶", 15, AQUA).move_to(row[2]))
        arrow = Arrow(row[2].get_bottom(), pages[0].get_top() + RIGHT * 0.4,
                      color=AQUA, stroke_width=3, buff=0.12)
        cap = T("read the row  →  drag the chain", 24, SAGE).to_edge(DOWN, buff=0.85).to_edge(LEFT, buff=0.7)
        self.play(FadeIn(row), FadeIn(rl), GrowArrow(arrow), run_time=0.9)
        self.play(FadeIn(cap), run_time=0.4)
        self.wait(0.6)

        # buffer pool flood
        self.play(*[FadeOut(m) for m in [stream, pages, dots, n607, row, rl, arrow, cap]], run_time=0.5)
        sub = T("…and every read pulls those pages through your buffer pool", 26, CREAM)\
            .next_to(rule, DOWN, buff=0.35).align_to(title, LEFT)
        grid = VGroup(*[Square(0.42, stroke_width=1, stroke_color="#2a4a5c",
                               fill_color=INK, fill_opacity=1) for _ in range(96)])
        grid.arrange_in_grid(rows=6, cols=16, buff=0.09).move_to(DOWN * 0.75)
        self.play(FadeIn(sub), FadeIn(grid), run_time=0.7)
        gold_cells = [grid[i] for i in range(96) if i % 96 < 71]
        legend = VGroup(Square(0.22, fill_color=GOLD, fill_opacity=1, stroke_width=0),
                        T("image pages", 19, SAGE),
                        Square(0.22, fill_color=AQUA, fill_opacity=1, stroke_width=0),
                        T("your hot data", 19, SAGE)).arrange(RIGHT, buff=0.25)\
            .to_edge(DOWN, buff=0.45).to_edge(LEFT, buff=0.7)
        for i in (73, 78, 84, 91):
            grid[i].set_fill(AQUA, 1)
        self.play(LaggedStart(*[c.animate.set_fill(GOLD, 1) for c in gold_cells],
                              lag_ratio=0.012), FadeIn(legend), run_time=2.6)
        self.wait(0.8)


class Contrast(Scene):
    def construct(self):
        title = T("The image never had to touch the database", 34).to_edge(UP, buff=0.5).to_edge(LEFT, buff=0.7)
        rule = Rectangle(width=1.9, height=0.03, fill_color=GOLD, fill_opacity=1, stroke_width=0)\
            .next_to(title, DOWN, buff=0.14).align_to(title, LEFT)
        self.play(FadeIn(title), FadeIn(rule), run_time=0.5)

        photo = ImageMobject("/mnt/projects/dev/ring-quest/out/frames/IMG_5811.png")
        photo.scale_to_fit_width(3.6).move_to(UP * 1.3 + LEFT * 3.4)
        bucket = VGroup(
            RoundedRectangle(corner_radius=0.12, width=4.6, height=2.5,
                             stroke_color=GOLD, fill_opacity=0).set_stroke(width=2),
            T("OBJECT STORAGE + CDN", 22, GOLD, weight=NORMAL),
        )
        bucket[1].move_to(bucket[0].get_bottom() + UP * 0.35)
        bucket.move_to(DOWN * 1.55 + LEFT * 3.2)
        self.play(FadeIn(photo, shift=DOWN * 0.2), FadeIn(bucket), run_time=0.7)
        self.play(photo.animate.scale(0.62).move_to(bucket[0].get_center() + UP * 0.25),
                  run_time=1.1)

        row = VGroup(
            Rectangle(width=5.6, height=0.7, stroke_color=AQUA, fill_color=INK, fill_opacity=1),
            M("id · taken_at · lat · lon · alt · depth · url", 17, CREAM),
        )
        row[1].move_to(row[0])
        rowcap = T("one 8-KB row — every spatial fact indexed", 22, SAGE)
        right = VGroup(row, rowcap).arrange(DOWN, buff=0.35).move_to(RIGHT * 3.1 + UP * 0.9)
        self.play(FadeIn(right, shift=LEFT * 0.3), run_time=0.8)

        line = VGroup(T("Databases index facts.", 40, GOLD, weight=NORMAL),
                      T("Object stores hold bytes.", 40, CREAM))\
            .arrange(DOWN, buff=0.25).move_to(RIGHT * 3.1 + DOWN * 1.6)
        self.play(FadeIn(line, shift=UP * 0.2), run_time=0.9)
        self.wait(1.4)
