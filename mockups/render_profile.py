# Makes the square flyers for the Google Business Profile (1080 x 1080, saved at double size).
# Run from the repository folder:  python mockups/render_profile.py

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent

# template in mockups  ->  picture in images
FLYERS = [
    ("profile-flyer.html", "google-profile-flyer.jpg"),
    ("flyer-a.html", "flyer-a.jpg"),
    ("flyer-b.html", "flyer-b.jpg"),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=2)
    for template, output in FLYERS:
        page.goto((ROOT / "mockups" / template).as_uri())
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(300)
        page.screenshot(path=str(ROOT / "images" / output), type="jpeg", quality=90)
        print("made", output)
    browser.close()
