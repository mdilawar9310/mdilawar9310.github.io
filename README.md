# Dilawar Zaman — Portfolio

Live site: https://mdilawar9310.github.io/

Plain HTML, CSS and JavaScript, no trackers. A small Python script builds `index.html`
so the app cards, structured data (for Google) and CSS are all inside the page, which
keeps it fast and fully readable by search engines.

## Files

- `src/index.html` — the page template (edit text here, never in `index.html`)
- `src/styles.css` — all styles (inlined into the page by the build)
- `data/apps.json` — the list of apps shown in "Selected work"
- `data/reviews.json` — client reviews shown in "Reviews" (see below)
- `data/services.json` — text, title, description and FAQ of each page in `services/`
- `assets/js/main.js` — theme toggle, menu, filters, screenshot viewer, quote form
- `assets/js/motion.js` — scroll and touch effects (code portrait, app rail, 3D process phone, skills ribbon, blur-in
  reveals). Optional: remove its script tag in `src/index.html` and the page falls back to plain cards
- `tools/build.py` — builds `index.html` and `sitemap.xml`
- `index.html`, `services/*/index.html`, `sitemap.xml` — generated, don't edit by hand

## Build

Needs Python 3 with Pillow (`pip install pillow`):

    python tools/build.py

Then commit and push. GitHub Pages updates in about a minute.

## Add a review

Reviews sent from the site arrive on WhatsApp or by email. Nothing appears until you add it here.
Only publish real reviews, in the client's own words and with their permission.

Add an entry to `data/reviews.json`, then run `python tools/build.py`:

    [
      { "name": "...", "text": "...", "rating": 5, "project": "...", "country": "...", "source": "WhatsApp" }
    ]

Only `name` and `text` are required. Leave out `rating` if the client didn't give one.

## Add or remove an app

1. Create `assets/apps/<slug>/` (lowercase, dashes, e.g. `my-new-game`) with, as WebP:
   - `icon.webp` (square, about 256×256)
   - `shot-1.webp`, `shot-2.webp`, `shot-3.webp` (phone screenshots, about 1080px tall)
2. Add an entry to `data/apps.json` (copy an existing one):
   - `slug`, `name` (as on Google Play), `package` (the `id=` part of the Play link)
   - `type`: `"game"` or `"tool"`; `tag`: short label; `description`: one line; `shots`: how many
   - Optional: `featured: true` (big card), `stat` (e.g. `"10K+ Downloads"`), `meta`, `tags`.
     Only add a `stat` you can see on the real Play listing.
3. Run `python tools/build.py`. It makes the small screenshot thumbnails, picks each card's
   colour from its icon, and updates the app count everywhere on the page.

To remove an app, delete its entry from `data/apps.json` and its folder, then build.

To convert a PNG/JPG to WebP you can use https://squoosh.app (free, runs in the browser).

## Software shop

- Prices, names and texts: `data/products.json` (`usd` and `pkr`). Run `python tools/build.py` after a change, then push.
- Page layouts: `tools/shop.py`. Cart, currency and custom project form: `assets/js/store.js`.
- `demo/` holds the limited demo versions only. Never add the full versions to this public repository.

## Games for sale

- Names, prices and texts: `data/games.json`. Set `sale` to `true` to show Add to cart, or `false` to show an "Ask about this game" button. Then run `python tools/build.py` and push.
- `games/apk/` holds test versions with their own `.debug` package names. Never add release bundles, keystores or source code here.
