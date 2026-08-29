"""Compose the vertical Short (1080x1920@30):
B1 hook (Cog: the living photo) -> B2 GPU particle marshalling -> B3 archive (Cog+FLUX)
-> B4 vault fix (Cog+FLUX) -> B5 brand payoff. Sharp 720p panel over blurred fill,
grounded data overlays on top. Output: out/short_v3.mp4
"""
import pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "out"
W, H = 1080, 1920
OCEAN = (14, 42, 56); GOLD = (200, 175, 133); CREAM = (246, 242, 238)
SAGE = (166, 177, 153); AQUA = (58, 217, 183); RED = (222, 120, 110); INK = (8, 27, 38)
MONT = "/home/deathstar/.local/share/fonts/montserrat/Montserrat.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
LOGO = "/mnt/projects/dev/video-creation/brand/assets/rtd-logo-cream-transparent.png"

F = lambda s: ImageFont.truetype(MONT, s)
FM = lambda s: ImageFont.truetype(MONO, s)


def scrim(im, y0, y1, top_down=True, amax=215):
    d = ImageDraw.Draw(im)
    n = y1 - y0
    for i in range(n):
        a = int(amax * ((n - i) / n if top_down else i / n) ** 1.4)
        d.line([(0, y0 + i), (W, y0 + i)], fill=(6, 20, 28, a))


def overlay_b1():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scrim(im, 0, 560, True); scrim(im, 1360, 1920, False)
    d = ImageDraw.Draw(im)
    d.text((60, 150), "STOP storing photos", font=F(76), fill=CREAM)
    d.text((60, 250), "in your database.", font=F(76), fill=GOLD)
    d.rectangle([60, 360, 320, 364], fill=GOLD)
    d.rounded_rectangle([60, 1430, 1020, 1710], radius=16, fill=(*INK, 225))
    d.text((92, 1462), "This one is 4,971,658 bytes —", font=F(44), fill=CREAM)
    d.text((92, 1530), "and it carries GPS, time, altitude, depth.", font=F(36), fill=SAGE)
    d.text((92, 1620), "Watch what INSERT does to it.", font=F(36), fill=AQUA)
    return im


def overlay_b3():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scrim(im, 0, 560, True); scrim(im, 1360, 1920, False)
    d = ImageDraw.Draw(im)
    d.text((60, 130), "Inside the database it is now", font=F(40), fill=CREAM)
    d.text((60, 192), "607 chained 8-KB pages.", font=F(58), fill=GOLD)
    d.text((60, 286), "For ONE row.", font=F(40), fill=CREAM)
    d.rounded_rectangle([60, 1420, 1020, 1640], radius=16, fill=(*INK, 235), outline=RED, width=2)
    d.text((92, 1452), "SELECT … WHERE lat BETWEEN 48.2 AND 48.3", font=FM(30), fill=CREAM)
    d.text((92, 1510), "X   impossible to index — the GPS is sealed", font=F(32), fill=RED)
    d.text((92, 1566), "    inside the binary. Scan + decode 5 TB.", font=F(32), fill=RED)
    return im


def overlay_b4():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scrim(im, 0, 560, True); scrim(im, 1300, 1920, False)
    d = ImageDraw.Draw(im)
    d.text((60, 130), "The fix: object storage.", font=F(58), fill=AQUA)
    d.text((60, 222), "The facts come back out — indexed.", font=F(38), fill=CREAM)
    d.rounded_rectangle([60, 1380, 1020, 1500], radius=16, fill=(*INK, 235), outline=AQUA, width=2)
    d.text((92, 1408), "id · taken_at · lat · lon · alt · depth · url", font=FM(31), fill=CREAM)
    d.text((92, 1458), "one 8-KB row — every spatial fact queryable", font=F(28), fill=SAGE)
    d.rounded_rectangle([60, 1540, 1020, 1710], radius=16, fill=(*INK, 225))
    d.text((92, 1568), "1M photos:  ~$575/mo in the DB", font=F(38), fill=RED)
    d.text((92, 1632), "→ ~$90/mo in blob storage", font=F(38), fill=AQUA)
    return im


def card_b5():
    im = Image.new("RGB", (W, H), OCEAN)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 760), "Databases index facts.", font=F(58), fill=GOLD, anchor="mm")
    d.text((W // 2, 850), "Object stores hold bytes.", font=F(58), fill=CREAM, anchor="mm")
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((640, int(640 * logo.height / logo.width)))
    im.paste(logo, ((W - 640) // 2, 990), logo)
    d.text((W // 2, 1180), "R E A L T I M E D A T A . A I", font=F(30), fill=SAGE, anchor="mm")
    return im


def beat_cog(src, ovl_png, dst, dur):
    subprocess.run(
        f"ffmpeg -y -loglevel error -stream_loop -1 -i {src} -i {ovl_png} -filter_complex "
        f"\"[0:v]minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,split[a][b];"
        f"[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"boxblur=26:2,eq=brightness=-0.12[bg];"
        f"[b]scale=1080:720[fg];[bg][fg]overlay=0:600[c];[c][1:v]overlay=0:0\" "
        f"-t {dur} -c:v libx264 -crf 18 -pix_fmt yuv420p {dst}",
        shell=True, check=True)


def beat_card(png, dst, dur):
    subprocess.run(f"ffmpeg -y -loglevel error -loop 1 -t {dur} -i {png} "
                   f"-vf \"fade=t=in:st=0:d=0.4,fade=t=out:st={dur-0.5}:d=0.5,fps=30\" "
                   f"-c:v libx264 -crf 18 -pix_fmt yuv420p {dst}", shell=True, check=True)


overlay_b1().save(OUT / "ov_b1.png")
overlay_b3().save(OUT / "ov_b3.png")
overlay_b4().save(OUT / "ov_b4.png")
card_b5().save(OUT / "card_b5.png")

beat_cog(OUT / "cog_hook.mp4", OUT / "ov_b1.png", OUT / "b1.mp4", 4.5)
beat_cog(OUT / "cog_archive.mp4", OUT / "ov_b3.png", OUT / "b3.mp4", 6.0)
beat_cog(OUT / "cog_hook.mp4", OUT / "ov_b4.png", OUT / "b4.mp4", 6.0)
beat_card(OUT / "card_b5.png", OUT / "b5.mp4", 3.6)

parts = [OUT / "b1.mp4", OUT / "short_A.mp4", OUT / "b3.mp4", OUT / "b4.mp4", OUT / "b5.mp4"]
def dur(p):
    return float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {p}",
                                shell=True, capture_output=True, text=True).stdout.strip())
XF = 0.5
durs = [dur(p) for p in parts]
ins = " ".join(f"-i {p}" for p in parts)
fc, prev, t = [], "[0:v]", 0.0
for i in range(1, len(parts)):
    t += durs[i - 1] - XF
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={t:.3f}[v{i}]")
    prev = f"[v{i}]"
subprocess.run(f"ffmpeg -y -loglevel error {ins} -filter_complex \"{';'.join(fc)}\" "
               f"-map \"{prev}\" -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 {OUT}/short_v3.mp4",
               shell=True, check=True)
print("SHORT V3:", dur(OUT / "short_v3.mp4"), "s")
