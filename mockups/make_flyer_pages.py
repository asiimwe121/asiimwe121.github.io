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
WA_URL = "https://wa.me/256784098559?text=Hi%20Allan%2C%20I%20saw%20your%20flyer%20and%20would%20like%20to%20discuss%20a%20project."

LINKS = {
    "whatsapp": (WA_URL, "Chat on WhatsApp", True),
    "email": ("mailto:asiimweallan23@gmail.com", "Send an email", False),
    "website": (SITE + "/", "Visit my website", False),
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
  <meta name="description" content="Mobile apps, web apps, websites and business systems by Asiimwe Allan, software engineer in Kampala.">
  <link rel="canonical" href="{site}/{folder}/">
  <link rel="icon" href="../favicon.ico" sizes="any">
  <link rel="apple-touch-icon" href="../apple-touch-icon.png">
  <meta name="theme-color" content="#22d3ee">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&family=Instrument+Serif:ital@1&display=swap" rel="stylesheet">

  <!-- How this link looks when shared on WhatsApp and other apps -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Asiimwe Allan">
  <meta property="og:url" content="{site}/{folder}/">
  <meta property="og:title" content="{title} – Asiimwe Allan">
  <meta property="og:description" content="Mobile apps, web apps, websites and business systems. Tap to chat on WhatsApp.">
  <meta property="og:image" content="{site}/images/{share}">
  <meta property="og:image:width" content="1080">
  <meta property="og:image:height" content="1080">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title} – Asiimwe Allan">
  <meta name="twitter:description" content="Mobile apps, web apps, websites and business systems. Tap to chat on WhatsApp.">
  <meta name="twitter:image" content="{site}/images/{share}">

  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 24px 16px 40px;
      background: #f3f4f6;
      font-family: Inter, system-ui, -apple-system, sans-serif;
      color: #111827;
    }}
    main {{ max-width: 560px; margin: 0 auto; }}

    /* Logo and name at the top */
    .company {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      margin-bottom: 20px;
      color: #0f172a;
      text-decoration: none;
      border-radius: 12px;
      padding: 4px 8px;
      transition: opacity 0.18s ease;
    }}
    .company:hover {{ opacity: 0.85; }}
    .company:focus-visible {{ outline: 3px solid #0e7490; outline-offset: 2px; }}
    .company img {{ height: 44px; width: 44px; border-radius: 10px; }}
    .company span {{ font-family: 'Instrument Serif', Georgia, serif; font-style: italic; font-size: 30px; }}

    /* The flyer, with tappable hotspots over the contacts */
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
      font-size: 16.5px;
      transition: background-color 0.18s ease, border-color 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease;
    }}
    .buttons a:hover {{
      background: #f8fafc;
      border-color: #cbd5e1;
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
    }}
    .buttons a:first-child {{ background: #22d3ee; border-color: #22d3ee; font-weight: 700; }}
    .buttons a:first-child:hover {{ background: #06b6d4; border-color: #06b6d4; }}
    .buttons a:focus-visible {{ outline: 3px solid #0e7490; outline-offset: 2px; }}
  </style>
</head>
<body>
  <main>
    <a class="company" href="../">
      <img src="../images/logo-512.png" alt="" width="44" height="44">
      <span>Asiimwe Allan</span>
    </a>

    <div class="flyer">
      <picture>
        <source srcset="../images/{webp}" type="image/webp">
        <img src="../images/{image}" alt="{title}. Mobile apps, web apps, websites and business systems." width="1120" height="1120" decoding="async">
      </picture>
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

        spots = []
        for kind, x, y, w, h in boxes:
            pad = 10
            left, top = (x - pad) / 10.8, (y - pad) / 10.8
            width, height = (w + 2 * pad) / 10.8, (h + 2 * pad) / 10.8
            href, label, external = LINKS[kind]
            extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
            spots.append(
                f'      <a href="{href}"{extra} aria-label="{label}" '
                f'style="left:{left:.2f}%; top:{top:.2f}%; width:{width:.2f}%; height:{height:.2f}%"></a>'
            )

        buttons = []
        for href, label, external in LINKS.values():
            extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
            buttons.append(f'      <a href="{href}"{extra}>{label}</a>')

        # Smaller JPEG for WhatsApp preview + optimized WebP for page display
        share = image.replace(".jpg", "-share.jpg")
        webp = image.replace(".jpg", ".webp")
        src_img = Image.open(ROOT / "images" / image).convert("RGB")
        src_img.resize((1080, 1080), Image.LANCZOS).save(ROOT / "images" / share, quality=82)
        src_img.resize((1120, 1120), Image.LANCZOS).save(ROOT / "images" / webp, format="WEBP", quality=84)

        out = ROOT / folder / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(PAGE.format(
            title=html.escape(title), site=SITE, folder=folder, image=image, webp=webp, share=share,
            spots="\n".join(spots), buttons="\n".join(buttons),
        ))
        print("made", folder + "/index.html")

    browser.close()
