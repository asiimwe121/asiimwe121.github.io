# Makes the pictures for the Google Business Profile: logo, cover photo and the service photos.
# Run from the repository folder:  python mockups/render_google.py
# Pictures are saved in images/google/ at double size so they stay sharp.

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "google"
OUT.mkdir(exist_ok=True)

# template in mockups, width, height
PICTURES = [
    ("google-logo.html", 720, 720),
    ("google-cover.html", 1920, 1080),
    ("google-photos/google-photo-mobile.html", 1080, 1080),
    ("google-photos/google-photo-webapps.html", 1080, 1080),
    ("google-photos/google-photo-websites.html", 1080, 1080),
    ("google-photos/google-photo-systems.html", 1080, 1080),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    for template, width, height in PICTURES:
        scale = 1 if width > 1080 else 2
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        page.goto((ROOT / "mockups" / template).as_uri())
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(300)
        name = Path(template).stem + ".jpg"
        page.screenshot(path=str(OUT / name), type="jpeg", quality=90)
        page.close()
        print("made", name)
    browser.close()
