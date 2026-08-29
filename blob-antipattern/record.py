"""Record video.html (30s self-driving animation) to mp4 at 1280x720."""
import pathlib, subprocess, time
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent
OUTD = ROOT / "out"
OUTD.mkdir(exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-device-scale-factor=1", "--allow-file-access-from-files"])
    ctx = b.new_context(viewport={"width": 1280, "height": 720},
                        record_video_dir=str(OUTD), record_video_size={"width": 1280, "height": 720})
    pg = ctx.new_page()
    pg.goto((ROOT / "video.html").as_uri())
    pg.wait_for_function("document.title === 'DONE'", timeout=45000)
    time.sleep(0.3)
    ctx.close()
    webm = pg.video.path()
    b.close()

# trim the pre-animation lead-in (0.8s setTimeout + load) and encode a clean 30.0s mp4
mp4 = OUTD / "blob_antipattern_30s.mp4"
subprocess.run(f"ffmpeg -y -loglevel error -ss 0.8 -i '{webm}' -t 30 "
               f"-vf fps=30 -c:v libx264 -crf 18 -pix_fmt yuv420p -an {mp4}",
               shell=True, check=True)
print("DONE", mp4)
