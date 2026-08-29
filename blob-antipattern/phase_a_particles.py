"""Phase A — GPU particle marshalling: the photo's REAL pixels dissolve in raster order
and stream into the file's REAL bytes. Rendered on the 4090 with torch (coexists with vLLM).
Output: out/phaseA.mp4  (1280x720 @ 30fps, ~9.5s)
"""
import math, pathlib, subprocess, shutil
import torch
from PIL import Image, ImageDraw, ImageFont

DEV = "cuda"
W, H, FPS = 1280, 720, 30
DUR = 9.5
N_F = int(DUR * FPS)
OCEAN = (14, 42, 56); GOLD = (200, 175, 133); CREAM = (246, 242, 238); SAGE = (166, 177, 153)
AQUA = (58, 217, 183)
ROOT = pathlib.Path(__file__).parent
SRC = "/mnt/projects/dev/ring-quest/out/frames/IMG_5811.png"
HEIC = pathlib.Path("/home/deathstar/Photos/spatial/IMG_5811.HEIC")
MONT = "/home/deathstar/.local/share/fonts/montserrat/Montserrat.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

TOTAL_BYTES = HEIC.stat().st_size                       # 4,971,658 real bytes
HEX = HEIC.read_bytes()[:40000].hex()                   # real leading bytes for the ticker

# photo placement (matches the v1 hero for continuity)
PX, PY, PW, PH = 80, 130, 640, 360
FUNNEL = (1070.0, 560.0)

img = Image.open(SRC).convert("RGB").resize((PW, PH))
t_img = torch.tensor(list(img.getdata()), dtype=torch.float32, device=DEV).view(PH, PW, 3)

STEP = 2                                                # particle every 2px -> 320x180
ph, pw = PH // STEP, PW // STEP
ys, xs = torch.meshgrid(torch.arange(ph, device=DEV), torch.arange(pw, device=DEV), indexing="ij")
home_x = (xs.float() * STEP + PX).flatten()
home_y = (ys.float() * STEP + PY).flatten()
colors = t_img[::STEP, ::STEP].reshape(-1, 3)
N = home_x.numel()
raster = (ys * pw + xs).flatten().float() / (N - 1)     # departure order: raster scan

FLY = 0.85                                              # seconds of flight per particle
SW_A, SW_B = 1.3, 7.6                                   # sweep window

f_title = ImageFont.truetype(MONT, 34)
f_sub = ImageFont.truetype(MONT, 19)
f_mono = ImageFont.truetype(MONO, 17)
f_cnt = ImageFont.truetype(MONO, 26)

tdir = ROOT / "out" / "_phaseA"
shutil.rmtree(tdir, ignore_errors=True); tdir.mkdir(parents=True)

bg = torch.empty(H, W, 3, device=DEV, dtype=torch.float32)
for k in range(N_F):
    t = k / FPS
    s = min(max((t - SW_A) / (SW_B - SW_A), 0.0), 1.0)
    depart_t = SW_A + raster * (SW_B - SW_A)            # each particle's departure time
    age = (t - depart_t) / FLY                          # <0 home, 0..1 flying, >1 landed
    bg[:] = torch.tensor(OCEAN, device=DEV, dtype=torch.float32)

    at_home = age < 0
    flying = (age >= 0) & (age < 1)
    # home splat
    hx, hy = home_x[at_home].long(), home_y[at_home].long()
    hc = colors[at_home]
    for dy in (0, 1):
        for dx in (0, 1):
            bg[(hy + dy).clamp(0, H - 1), (hx + dx).clamp(0, W - 1)] = hc
    # flight splat: quadratic bezier home -> control -> funnel, fading
    if flying.any():
        a = age[flying].unsqueeze(1)
        e = a * a * (3 - 2 * a)                          # smoothstep
        p0 = torch.stack([home_x[flying], home_y[flying]], 1)
        p2 = torch.tensor(FUNNEL, device=DEV).expand_as(p0)
        c = torch.stack([home_x[flying] + 260, home_y[flying] - 90], 1)
        pos = (1 - e) ** 2 * p0 + 2 * (1 - e) * e * c + e ** 2 * p2
        fade = (1 - a.squeeze(1) * 0.75).unsqueeze(1)
        fx, fy = pos[:, 0].long().clamp(0, W - 1), pos[:, 1].long().clamp(0, H - 1)
        base = bg[fy, fx]
        bg[fy, fx] = base * (1 - fade) + colors[flying] * fade

    frame = Image.fromarray(bg.round().byte().cpu().numpy(), "RGB")
    d = ImageDraw.Draw(frame)
    # title + rule
    d.text((80, 46), "What an INSERT physically does to a photo", font=f_title, fill=CREAM)
    d.rectangle([80, 100, 300, 102], fill=GOLD)
    d.text((80, 108), "IMG_5811.HEIC · every particle is a real pixel · every hex digit is a real byte",
           font=f_sub, fill=SAGE)

    # byte counter (real total)
    done = int(s * TOTAL_BYTES)
    d.text((760, 150), f"{done:,}".rjust(11), font=f_cnt, fill=GOLD)
    d.text((760, 184), f"of {TOTAL_BYTES:,} bytes serialized", font=f_sub, fill=SAGE)

    # hex ticker: the REAL bytes, scrolling with progress (6 lines x 48 chars)
    nhex = int(s * len(HEX))
    win = HEX[max(0, nhex - 288):nhex]
    for li in range(6):
        seg = win[li * 48:(li + 1) * 48]
        d.text((760, 250 + li * 26), seg, font=f_mono,
               fill=GOLD if li == 5 else (120, 130, 120))
    if s > 0:
        d.text((760, 420), "→ VARBINARY(MAX) value, built byte by byte", font=f_sub, fill=AQUA)
    # funnel glyph
    d.ellipse([FUNNEL[0] - 9, FUNNEL[1] - 9, FUNNEL[0] + 9, FUNNEL[1] + 9],
              outline=GOLD, width=2)
    d.text((FUNNEL[0] - 168, FUNNEL[1] + 22), "TDS wire → transaction log", font=f_sub, fill=SAGE)

    frame.save(tdir / f"f{k:04d}.png")

subprocess.run(f"ffmpeg -y -loglevel error -framerate {FPS} -i {tdir}/f%04d.png "
               f"-c:v libx264 -crf 18 -pix_fmt yuv420p {ROOT}/out/phaseA.mp4",
               shell=True, check=True)
shutil.rmtree(tdir)
print("PHASE A DONE", ROOT / "out/phaseA.mp4")
