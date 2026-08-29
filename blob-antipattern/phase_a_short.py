"""Short v3 Phase A — vertical 1080x1920. GPU particle marshalling PLUS the metadata beat:
the photo's real EXIF facts (timestamp, GPS, altitude, depth) get swallowed into the opaque
blob along with the pixels. Rendered on the 4090 (torch), coexists with vLLM.
Output: out/short_A.mp4 (~11s @ 30fps)
"""
import math, pathlib, shutil, subprocess
import torch
from PIL import Image, ImageDraw, ImageFont

DEV = "cuda"
W, H, FPS = 1080, 1920, 30
DUR = 11.0
N_F = int(DUR * FPS)
OCEAN = (14, 42, 56); GOLD = (200, 175, 133); CREAM = (246, 242, 238)
SAGE = (166, 177, 153); AQUA = (58, 217, 183); RED = (222, 120, 110)
ROOT = pathlib.Path(__file__).parent
SRC = "/mnt/projects/dev/ring-quest/out/frames/IMG_5811.png"
HEIC = pathlib.Path("/home/deathstar/Photos/spatial/IMG_5811.HEIC")
MONT = "/home/deathstar/.local/share/fonts/montserrat/Montserrat.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

TOTAL = HEIC.stat().st_size
HEX = HEIC.read_bytes()[:40000].hex()

PX, PY, PW, PH = 60, 330, 960, 540
FUNNEL = (540.0, 1700.0)

img = Image.open(SRC).convert("RGB").resize((PW, PH))
t_img = torch.tensor(list(img.getdata()), dtype=torch.float32, device=DEV).view(PH, PW, 3)
# the photo's REAL sensor depth map weights particle glow: near = brighter
dmap = Image.open("/mnt/projects/dev/ring-quest/out/depth/IMG_5811.png").convert("L").resize((PW, PH))
t_dep = torch.tensor(list(dmap.getdata()), dtype=torch.float32, device=DEV).view(PH, PW) / 255.0
STEP = 2
ph, pw = PH // STEP, PW // STEP
ys, xs = torch.meshgrid(torch.arange(ph, device=DEV), torch.arange(pw, device=DEV), indexing="ij")
home_x = (xs.float() * STEP + PX).flatten()
home_y = (ys.float() * STEP + PY).flatten()
colors = t_img[::STEP, ::STEP].reshape(-1, 3)
depthw = (0.55 + 0.9 * t_dep[::STEP, ::STEP].flatten())        # near pixels glow harder
N = home_x.numel()
raster = (ys * pw + xs).flatten().float() / (N - 1)

FLY = 0.85
SW_A, SW_B = 1.2, 6.8

# real EXIF facts that ride along — and go dark
CHIPS = [
    ("TAKEN", "28 Jun 2026 · 20:39", 6.0),
    ("GPS", "48.2614°N 7.7402°E", 6.5),
    ("ALTITUDE", "169 m · facing SSE", 7.0),
    ("SENSOR DEPTH", "0.37 – 2.2 m", 7.5),
]
CHIP_Y = [960, 1090, 1220, 1350]
CHIP_FLY = 1.0

f_hook = ImageFont.truetype(MONT, 62)
f_sub = ImageFont.truetype(MONT, 30)
f_lbl = ImageFont.truetype(MONT, 22)
f_chip = ImageFont.truetype(MONT, 36)
f_mono = ImageFont.truetype(MONO, 26)
f_cnt = ImageFont.truetype(MONO, 44)

tdir = ROOT / "out" / "_shortA"
shutil.rmtree(tdir, ignore_errors=True); tdir.mkdir(parents=True)

bg = torch.empty(H, W, 3, device=DEV, dtype=torch.float32)
for k in range(N_F):
    t = k / FPS
    s = min(max((t - SW_A) / (SW_B - SW_A), 0.0), 1.0)
    depart = SW_A + raster * (SW_B - SW_A)
    age = (t - depart) / FLY
    bg[:] = torch.tensor(OCEAN, device=DEV, dtype=torch.float32)

    at_home = age < 0
    flying = (age >= 0) & (age < 1)
    hx, hy = home_x[at_home].long(), home_y[at_home].long()
    hc = colors[at_home]
    for dy in (0, 1):
        for dx in (0, 1):
            bg[(hy + dy).clamp(0, H - 1), (hx + dx).clamp(0, W - 1)] = hc
    glow = torch.zeros(H, W, 3, device=DEV, dtype=torch.float32)
    if flying.any():
        a = age[flying].unsqueeze(1)
        e = a * a * (3 - 2 * a)
        p0 = torch.stack([home_x[flying], home_y[flying]], 1)
        p2 = torch.tensor(FUNNEL, device=DEV).expand_as(p0)
        c = torch.stack([home_x[flying] + 180, home_y[flying] + 340], 1)
        dw = depthw[flying].unsqueeze(1)
        # trail: draw at three ages (current + two ghosts), depth-weighted brightness
        for lag, amp in ((0.0, 1.0), (0.045, 0.45), (0.09, 0.22)):
            el = ((a - lag).clamp(0, 1)) ** 2 * (3 - 2 * (a - lag).clamp(0, 1))
            pos = (1 - el) ** 2 * p0 + 2 * (1 - el) * el * c + el ** 2 * p2
            fx = pos[:, 0].long().clamp(0, W - 1)
            fy = pos[:, 1].long().clamp(0, H - 1)
            glow[fy, fx] += colors[flying] * dw * amp * (1 - a * 0.5)
    # bloom: separable box blur on GPU, then additive over scene
    if glow.any():
        g = glow.permute(2, 0, 1).unsqueeze(0)
        for _ in range(3):
            g = torch.nn.functional.avg_pool2d(g, 5, stride=1, padding=2)
        bg = (bg + g.squeeze(0).permute(1, 2, 0) * 1.6 + glow * 0.8).clamp(0, 255)

    frame = Image.fromarray(bg.round().byte().cpu().numpy(), "RGB")
    d = ImageDraw.Draw(frame, "RGBA")

    d.text((60, 96), "SQL Server is about to", font=f_hook, fill=CREAM)
    d.text((60, 176), "eat this photo.", font=f_hook, fill=GOLD)
    d.rectangle([60, 268, 300, 271], fill=GOLD)

    # EXIF chips — until each departs, then it flies to the funnel and dies
    for i, ((lbl, val, dep), cy) in enumerate(zip(CHIPS, CHIP_Y)):
        ca = (t - dep) / CHIP_FLY
        if ca >= 1:
            continue
        if ca <= 0:
            x, y, sc, al = 60, cy, 1.0, 255
        else:
            e = ca * ca * (3 - 2 * ca)
            x = 60 + (FUNNEL[0] - 260 - 60) * e
            y = cy + (FUNNEL[1] - 60 - cy) * e
            sc = 1.0 - 0.55 * e
            al = int(255 * (1 - 0.8 * e))
        wch = int(560 * sc); hch = int(96 * sc)
        d.rounded_rectangle([x, y, x + wch, y + hch], radius=int(14 * sc),
                            fill=(16, 48, 63, al), outline=(GOLD[0], GOLD[1], GOLD[2], al), width=2)
        if sc > 0.6:
            d.text((x + 22, y + int(10 * sc)), lbl, font=f_lbl,
                   fill=(SAGE[0], SAGE[1], SAGE[2], al))
            d.text((x + 22, y + int(38 * sc)), val, font=f_chip,
                   fill=(CREAM[0], CREAM[1], CREAM[2], al))

    # counter + hex
    done = int(s * TOTAL)
    d.text((640, 968), f"{done:,}".rjust(9), font=f_cnt, fill=GOLD)
    d.text((640, 1026), f"of {TOTAL:,} real bytes", font=f_sub, fill=SAGE)
    nhex = int(s * len(HEX))
    win = HEX[max(0, nhex - 108):nhex]
    for li in range(4):
        seg = win[li * 27:(li + 1) * 27]
        d.text((640, 1110 + li * 34), seg, font=f_mono,
               fill=GOLD if li == 3 else (110, 122, 116))

    # funnel + label
    d.ellipse([FUNNEL[0] - 12, FUNNEL[1] - 12, FUNNEL[0] + 12, FUNNEL[1] + 12],
              outline=GOLD, width=3)
    d.text((FUNNEL[0] - 210, FUNNEL[1] + 28), "INSERT INTO dbo.Photos …", font=f_sub, fill=SAGE)

    # closing caption: the metadata goes dark
    if t > 8.6:
        al = int(255 * min((t - 8.6) / 0.5, 1))
        d.text((60, 1480), "The pixels go in —", font=f_hook, fill=(CREAM[0], CREAM[1], CREAM[2], al))
        d.text((60, 1560), "and every fact goes dark with them.", font=f_sub,
               fill=(RED[0], RED[1], RED[2], al))
    frame.save(tdir / f"f{k:04d}.png")

subprocess.run(f"ffmpeg -y -loglevel error -framerate {FPS} -i {tdir}/f%04d.png "
               f"-c:v libx264 -crf 18 -pix_fmt yuv420p {ROOT}/out/short_A.mp4",
               shell=True, check=True)
shutil.rmtree(tdir)
print("SHORT A DONE")
