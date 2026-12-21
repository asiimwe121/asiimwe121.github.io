# Makes the square picture for the Google Business Profile (1080 x 1080, saved at double size).
# Run from the repository folder:  python mockups/render_profile.py

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "mockups" / "profile-photo.html"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=2)
    page.goto(TEMPLATE.as_uri())
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    page.screenshot(path=str(ROOT / "images" / "google-profile-photo.jpg"), type="jpeg", quality=90)
    print("made google-profile-photo.jpg")
    browser.close()
