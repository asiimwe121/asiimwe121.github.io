# Asiimwe Allan – Personal Website

Personal website and portfolio for Asiimwe Allan, Software Engineer based in Kampala, Uganda: selected work, services, process, FAQ, and contact channels.

## Structure
- `index.html` — Main portfolio and services landing page
- `flyer/`, `flyer-2/`, `flyer-3/` — Shareable flyer landing pages
- `images/` — WebP & JPEG site images (plus marketing assets kept out of the live build)
- `mockups/` — Source templates and generator scripts for flyers, social posts, and videos
- `.github/workflows/deploy.yml` — Clean GitHub Pages deployment workflow publishing only public site files (excluding `mockups/`, raw screenshots, and ~30 MB of ad videos/posts)

## Deployment
In **GitHub → Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions** so only the public site files staged by `.github/workflows/deploy.yml` are published.
