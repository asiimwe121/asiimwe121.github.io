# Makes the picture shown when the website link is shared (1200 x 630).
# Run from the repository folder:  python mockups/render_share.py share-card.jpg
# Give it a new file name each time so WhatsApp and others don't show an old copy,
# then put that name in the og:image and twitter:image lines of index.html.

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "mockups" / "share-card.html"
output = sys.argv[1] if len(sys.argv) > 1 else "share-card.jpg"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    page.goto(TEMPLATE.as_uri())
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    page.screenshot(path=str(ROOT / "images" / output), type="jpeg", quality=90)
    print("made", output)
    browser.close()
