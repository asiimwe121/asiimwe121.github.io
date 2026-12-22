# Films the advert videos in mockups/videos/ into MP4 files in images/videos/.
# Add --set2 to film the second set (mockups/videos2/ into images/videos2/).
# Run from the repository folder:  python mockups/render_videos.py            (all videos)
#                                   python mockups/render_videos.py 3 7        (only videos 3 and 7)
#                                   python mockups/render_videos.py --stills 3 (pictures of key moments, for checking)
# Each page has render(t); we call it for every frame at 30 fps and pipe screenshots into ffmpeg.

import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
second = "--set2" in args
PAGES = ROOT / "mockups" / ("videos2" if second else "videos")
OUT = ROOT / "images" / ("videos2" if second else "videos")
PREFIX = "video2-" if second else "video-"
FPS = 30
LENGTH = 14  # seconds, same as LENGTH in common.js

stills = "--stills" in args
wanted = {int(a) for a in args if a.isdigit()}
pages = [p for p in sorted(PAGES.glob("[0-9]*.html")) if not wanted or int(p.name[:2]) in wanted]
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    for html in pages:
        page.goto(html.as_uri())
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(300)

        if stills:
            for t in (1.5, 3.0, 4.5, 5.75, 7.5, 9.0, 10.75, 13.0):
                page.evaluate(f"render({t})")
                page.screenshot(path=f"/tmp/still-{html.stem}-{t}.jpg", type="jpeg", quality=80)
            print("stills", html.stem)
            continue

        temp = OUT / f"_{html.stem}.part.mp4"
        final = OUT / f"{PREFIX}{html.stem}.mp4"
        ffmpeg = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(temp)],
            stdin=subprocess.PIPE,
        )
        for i in range(FPS * LENGTH):
            page.evaluate(f"render({i / FPS})")
            ffmpeg.stdin.write(page.screenshot(type="jpeg", quality=92))
        ffmpeg.stdin.close()
        if ffmpeg.wait() == 0:
            os.replace(temp, final)
            print("made", final.name)
        else:
            print("failed", html.name)
    browser.close()
