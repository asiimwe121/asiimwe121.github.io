# Makes a web page for each flyer so it can be shared on WhatsApp as a link.
# The page shows the flyer, and the phone number, email and website on it can be tapped.
# Run from the repository folder after changing a flyer:  python mockups/make_flyer_pages.py
#
# On each flyer template, the parts that should be tappable have data-link="whatsapp",
# data-link="email" or data-link="website". This script finds where they are and puts
# invisible links over those spots on the page.

import html
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://asiimwe121.github.io"

LINKS = {
    "whatsapp": ("https://wa.me/256784098559", "Chat on WhatsApp"),
    "email": ("mailto:asiimweallan23@gmail.com", "Send an email"),
    "website": (SITE + "/", "Visit our website"),
}

# template in mockups, picture in images, page folder, page title
FLYERS = [
    ("profile-flyer.html", "google-profile-flyer.jpg", "flyer", "Take your business online"),
    ("flyer-a.html", "flyer-a.jpg", "flyer-2", "Apps & websites that grow your business"),
    ("flyer-b.html", "flyer-b.jpg", "flyer-3", "Your business, everywhere"),
]

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} – Asiimwe Allan</title>
  <meta name="description" content="We build mobile apps, web apps, websites and business systems.">
  <link rel="icon" href="../favicon.ico" sizes="any">
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@1&display=swap" rel="stylesheet">

  <!-- How this link looks when shared on WhatsApp and other apps -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Asiimwe Allan">
  <meta property="og:url" content="{site}/{folder}/">
  <meta property="og:title" content="{title} – Asiimwe Allan">
  <meta property="og:description" content="We build mobile apps, web apps, websites and business systems. Tap to chat with us.">
  <meta property="og:image" content="{site}/images/{share}">
  <meta property="og:image:width" content="1080">
  <meta property="og:image:height" content="1080">
  <meta name="twitter:card" content="summary_large_image">

  <style>
    body {{
      margin: 0;
      padding: 24px 16px 40px;
      background: #f3f4f6;
      font-family: Inter, system-ui, sans-serif;
      color: #111827;
    }}
    main {{ max-width: 560px; margin: 0 auto; }}

    /* My logo and name at the top */
    .company {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      margin-bottom: 20px;
      color: #0f172a;
      text-decoration: none;
    }}
    .company img {{ height: 44px; width: 44px; border-radius: 10px; }}
    .company span {{ font-family: 'Instrument Serif', Georgia, serif; font-style: italic; font-size: 30px; }}

    /* The flyer, with invisible links over the contacts */
    .flyer {{ position: relative; }}
    .flyer img {{ display: block; width: 100%; height: auto; border-radius: 16px; }}
    .flyer a {{ position: absolute; border-radius: 12px; }}
    .flyer a:focus-visible {{ outline: 3px solid #0e7490; }}

    .buttons {{ display: flex; flex-direction: column; gap: 10px; margin-top: 18px; }}
    .buttons a {{
      display: block;
      padding: 15px;
      border-radius: 12px;
      background: #ffffff;
      border: 1px solid #e5e7eb;
      color: #0f172a;
      text-align: center;
      text-decoration: none;
      font-weight: 600;
      font-size: 17px;
    }}
    .buttons a:first-child {{ background: #22d3ee; border-color: #22d3ee; }}
  </style>
</head>
<body>
  <main>
    <a class="company" href="../">
      <img src="../images/logo-512.png" alt="">
      <span>Asiimwe Allan</span>
    </a>

    <div class="flyer">
      <img src="../images/{image}" alt="{title}. We build mobile apps, web apps, websites and business systems.">
{spots}
    </div>

    <div class="buttons">
{buttons}
    </div>
  </main>
</body>
</html>
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1080})

    for template, image, folder, title in FLYERS:
        page.goto((ROOT / "mockups" / template).as_uri())
        page.wait_for_load_state("networkidle")
        boxes = page.evaluate("""() => [...document.querySelectorAll('[data-link]')].map(e => {
            const r = e.getBoundingClientRect();
            return [e.dataset.link, r.x, r.y, r.width, r.height];
        })""")

        # Links over the flyer, placed in percent so they follow the picture's size.
        # A little extra space around each one makes them easier to tap.
        spots = []
        for kind, x, y, w, h in boxes:
            pad = 10
            left, top = (x - pad) / 10.8, (y - pad) / 10.8
            width, height = (w + 2 * pad) / 10.8, (h + 2 * pad) / 10.8
            href, label = LINKS[kind]
            spots.append(
                f'      <a href="{href}" aria-label="{label}" '
                f'style="left:{left:.2f}%; top:{top:.2f}%; width:{width:.2f}%; height:{height:.2f}%"></a>'
            )

        buttons = [f'      <a href="{href}">{label}</a>' for href, label in LINKS.values()]

        # Smaller copy of the flyer for the WhatsApp preview, which skips big pictures
        share = image.replace(".jpg", "-share.jpg")
        Image.open(ROOT / "images" / image).convert("RGB").resize((1080, 1080), Image.LANCZOS).save(
            ROOT / "images" / share, quality=82
        )

        out = ROOT / folder / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(PAGE.format(
            title=html.escape(title), site=SITE, folder=folder, image=image, share=share,
            spots="\n".join(spots), buttons="\n".join(buttons),
        ))
        print("made", folder + "/index.html")

    browser.close()
