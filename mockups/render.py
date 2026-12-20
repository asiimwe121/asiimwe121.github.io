# Makes the laptop + phone pictures used on the work cards.
# Run from the repository folder:  python mockups/render.py
# Needs Playwright:  pip install playwright  then  playwright install chromium

from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "mockups" / "device-mockup.html"

# One line per project: output picture, desktop screenshot, phone screenshot,
# phone status bar colour, colour under a short phone screenshot
PROJECTS = [
    ("justicelink-mockup.jpg", "justicelink-desktop.png", "justicelink-mobile.png", "#1a237e", "#ffffff"),
    ("raw-technology-mockup.jpg", "raw-technology.jpg", "raw-technology-mobile.png", "#4a4540", "#1a1e21"),
    ("oeuvre-media-mockup.jpg", "oeuvre-media.jpg", "oeuvre-media-mobile.png", "#08090a", "#040e10"),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 585}, device_scale_factor=2)
    for output, desktop, mobile, bar, fill in PROJECTS:
        query = urlencode({"desktop": desktop, "mobile": mobile, "bar": bar, "fill": fill})
        page.goto(TEMPLATE.as_uri() + "?" + query)
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(300)
        page.screenshot(path=str(ROOT / "images" / output), type="jpeg", quality=88)
        print("made", output)
    browser.close()
