# Makes the Facebook / WhatsApp post pictures from the templates in mockups/posts/ (first set)
# and mockups/posts2/ (second set, with realistic devices).
# Run from the repository folder:  python mockups/render_posts.py
# Each post is 1080 x 1080, saved at 1.5x (1620 px) so text stays sharp after WhatsApp compresses it.

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
# templates folder, pictures folder, start of the picture name
SETS = [("posts", "posts", "post-"), ("posts2", "posts2", "post2-")]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=1.5)
    for folder, images, prefix in SETS:
        out = ROOT / "images" / images
        out.mkdir(parents=True, exist_ok=True)
        for template in sorted((ROOT / "mockups" / folder).glob("*.html")):
            page.goto(template.as_uri())
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(300)
            name = prefix + template.stem + ".jpg"
            page.screenshot(path=str(out / name), type="jpeg", quality=88)
            print("made", name)
    browser.close()
