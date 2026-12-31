"""Build index.html from src/index.html, src/styles.css and data/apps.json.

Run from anywhere:  python tools/build.py
Needs Pillow (pip install pillow) to pick each app card's colour from its icon.
"""
import datetime
import hashlib
import html
import json
import re
import urllib.parse
from pathlib import Path

from PIL import Image

import shop

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://mdilawar9310.github.io/"
PLAY = "https://play.google.com/store/apps/details?id="
# Search terms for the meta keywords tag and the WebSite JSON-LD. Google ignores the meta tag;
# the title, description, headings and page text carry the real weight.
KEYWORDS = (
    "android developer, android app developer, app developer, mobile app developer, app development, "
    "android app development, mobile app development, android game developer, game developer, "
    "freelance android developer, hire android developer, hire app developer, android developer in Pakistan, "
    "app developer in Pakistan, Kotlin developer, Java android developer, Flutter developer, Jetpack Compose, "
    "Android Studio, Google Play publishing, Dilawar Zaman"
)
WHATSAPP = "https://wa.me/923321709310?text=" + "Hi%20Dilawar%2C%20I%27d%20like%20a%20quote%20for%20an%20Android%20app."

esc = html.escape


def icon_colour(path):
    """Average of the most vivid pixels of the icon, as 'rgb(r,g,b)', or None."""
    im = Image.open(path).convert("RGBA").resize((24, 24))
    r = g = b = total = 0
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    for pr, pg, pb, pa in pixels:
        mx, mn = max(pr, pg, pb), min(pr, pg, pb)
        if pa < 128 or mx < 50:
            continue
        w = (mx - mn) ** 2 + 1
        r += pr * w; g += pg * w; b += pb * w; total += w
    if total <= 24 * 4:
        return None
    return f"rgb({round(r / total)},{round(g / total)},{round(b / total)})"


THUMB_W = 320  # cards show screenshots at up to ~190px wide; 320px stays sharp on high-DPI phones


def make_thumb(src):
    """Create assets/apps/<slug>/thumb-N.webp next to shot-N.webp if missing or older. Returns (w, h)."""
    dst = src.with_name(src.name.replace("shot-", "thumb-"))
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src)
        h = round(im.height * THUMB_W / im.width)
        im.convert("RGB").resize((THUMB_W, h), Image.LANCZOS).save(dst, "WEBP", quality=78, method=6)
    with Image.open(dst) as t:
        return t.size


def render_card(app):
    base = f"assets/apps/{app['slug']}/"
    name = esc(app["name"])
    colour = icon_colour(ROOT / base / "icon.webp")
    style = f' style="--app-color:{colour}"' if colour else ""
    featured = app.get("featured")
    labels = ""
    if app.get("stat"):
        labels += f'<span class="stat-badge">{esc(app["stat"])}</span>'
    labels += f'<span class="tag">{esc(app["tag"])}</span>'
    # All card images are below the fold: loading them lazily keeps the first paint fast.
    loading = "lazy"
    shots = ""
    for i in range(app["shots"]):
        w, h = make_thumb(ROOT / base / f"shot-{i + 1}.webp")
        shots += (
            f'<button type="button" class="shot-btn" data-shot="{i}" aria-label="Enlarge {name} screenshot {i + 1}">'
            f'<img src="{base}thumb-{i + 1}.webp" loading="{loading}" decoding="async" width="{w}" height="{h}" alt="{name} screenshot {i + 1}"></button>'
        )
    parts = [
        f'<div class="app-top"><img class="app-icon" src="{base}icon.webp" width="64" height="64" loading="{loading}" decoding="async" alt="{name} app icon">'
        f'<div><h3>{name}</h3><div class="app-labels">{labels}</div></div></div>',
        f'<p class="app-desc">{esc(app["description"])}</p>',
    ]
    if app.get("meta"):
        parts.append(f'<p class="app-meta">{esc(app["meta"])}</p>')
    if app.get("tags"):
        parts.append('<ul class="app-tags" aria-label="Tags">' + "".join(f"<li>{esc(t)}</li>" for t in app["tags"]) + "</ul>")
    parts.append(f'<div class="app-shots">{shots}</div>')
    parts.append(
        f'<a class="play-link" href="{PLAY}{esc(app["package"])}" target="_blank" rel="noopener" aria-label="Get {name} on Google Play">'
        f'<img src="assets/img/google-play-badge.webp" width="300" height="116" alt="Get it on Google Play" loading="lazy" decoding="async"></a>'
    )
    cls = "app-card is-featured" if featured else "app-card"
    return (
        f'        <article class="{cls}" data-type="{app["type"]}" data-slug="{app["slug"]}" data-name="{name}" data-shots="{app["shots"]}"{style}>'
        + "".join(parts) + "</article>"
    )


def render_reviews(reviews):
    """Heading plus one card per review. With no reviews yet, the heading introduces the form instead."""
    title = "What clients say" if reviews else "Worked with me? Share your experience"
    out = f"""      <div class="section-head">
        <p class="eyebrow">Reviews</p>
        <h2 id="reviews-title">{title}</h2>
      </div>"""
    cards = []
    for r in reviews:
        stars = ""
        if "rating" in r:
            n = r["rating"]
            if n not in (1, 2, 3, 4, 5):
                raise SystemExit(f"Review by {r['name']}: rating must be a whole number from 1 to 5")
            stars = (f'<div class="review-stars" role="img" aria-label="{n} out of 5 stars">{"★" * n}'
                     f'<span class="off">{"★" * (5 - n)}</span></div>')
        about = " · ".join(esc(r[k]) for k in ("project", "country") if r.get(k))
        source = f'via {esc(r["source"])}' if r.get("source") else ""
        about = " · ".join(x for x in (about, source) if x)
        cards.append(f'        <figure class="review">{stars}<blockquote>{esc(r["text"])}</blockquote>'
                     f'<figcaption><strong>{esc(r["name"])}</strong>{about}</figcaption></figure>')
    if cards:
        out += '\n      <div class="reviews-grid">\n' + "\n".join(cards) + "\n      </div>"
    return out


def faq_items(page):
    items = re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>', page, re.S)
    strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    return [(strip(q), strip(a)) for q, a in items]


def json_ld(apps, faqs, modified, services):
    person = SITE + "#person"
    graph = [
        {
            "@type": "Person", "@id": person, "name": "Dilawar Zaman",
            "givenName": "Dilawar", "familyName": "Zaman", "alternateName": "Muhammad Dilawar Zaman",
            "jobTitle": ["Android App Developer", "Mobile App Developer", "Android Game Developer"],
            "description": "Freelance Android app developer, mobile app developer and game developer in Pakistan who builds native apps and games in Kotlin and Java, and Flutter apps, and publishes them on Google Play for clients worldwide.",
            "url": SITE, "image": SITE + "assets/img/dilawar-zaman.webp",
            "email": "mailto:mdilawar9310@gmail.com",
            "address": {"@type": "PostalAddress", "addressLocality": "Multan", "addressRegion": "Punjab", "addressCountry": "PK"},
            "nationality": {"@type": "Country", "name": "Pakistan"},
            "hasOccupation": {
                "@type": "Occupation", "name": "Android App Developer",
                "occupationLocation": {"@type": "Country", "name": "Pakistan"},
                "skills": "Android app development, mobile app development, Android game development, Kotlin, Java, Jetpack Compose, Flutter, Android Studio, Google Play Console",
            },
            "worksFor": {"@type": "Organization", "name": "Fixpertify"},
            "knowsAbout": [
                "Android development", "Android app development", "Mobile app development", "App development",
                "Android game development", "Kotlin", "Java", "Jetpack Compose", "Flutter", "Android Studio",
                "Google Play Console", "Google Play publishing", "HTML", "CSS", "JavaScript", "Shopify",
            ],
            "sameAs": ["https://www.linkedin.com/in/dilawar-zaman-55824b272", "https://www.fiverr.com/s/2ppvqVe", "https://github.com/mdilawar9310"],
        },
        {
            "@type": "WebSite", "@id": SITE + "#website", "name": "Dilawar Zaman, Android App Developer", "url": SITE,
            "inLanguage": "en", "author": {"@id": person}, "keywords": KEYWORDS,
        },
        {
            "@type": "ProfilePage", "@id": SITE + "#profile", "url": SITE,
            "name": "Android App Developer for Hire in Pakistan | Dilawar Zaman",
            "dateModified": modified, "isPartOf": {"@id": SITE + "#website"}, "mainEntity": {"@id": person},
        },
        {
            "@type": "ProfessionalService", "@id": SITE + "#service",
            "name": "Dilawar Zaman, Freelance Android App Developer", "url": SITE,
            "image": SITE + "assets/img/og-image.png", "founder": {"@id": person},
            "address": {"@type": "PostalAddress", "addressLocality": "Multan", "addressRegion": "Punjab", "addressCountry": "PK"},
            "areaServed": "Worldwide", "email": "mailto:mdilawar9310@gmail.com",
            "hasOfferCatalog": {
                "@type": "OfferCatalog", "name": "Development services",
                "itemListElement": [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": v["h1"], "url": f"{SITE}services/{v['slug']}/"}} for v in services
                ],
            },
            "serviceType": ["Android app development", "Mobile app development", "Android game development", "Flutter app development", "Android bug fixing", "Target API updates", "Google Play publishing"],
        },
        {
            "@type": "ItemList", "name": "Android apps and games by Dilawar Zaman",
            "itemListElement": [
                {
                    "@type": "ListItem", "position": i + 1,
                    "item": {
                        "@type": "SoftwareApplication", "name": a["name"], "operatingSystem": "Android",
                        "applicationCategory": "GameApplication" if a["type"] == "game" else "UtilitiesApplication",
                        "description": a["description"], "image": f"{SITE}assets/apps/{a['slug']}/icon.webp",
                        "url": PLAY + a["package"],
                        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                        "creator": {"@id": person},
                    },
                }
                for i, a in enumerate(apps)
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
        },
    ]
    # Escape "<" so the JSON can never close the <script> tag early.
    return dumps_ld(graph)


def dumps_ld(graph):
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def page_shell(title, desc, keywords, url, ld, body, home, css, robots="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"):
    """Head, header and footer shared by every page except the home page."""
    title, desc, image = esc(title), esc(desc), SITE + "assets/img/og-image.png"
    absolute = lambda h: re.sub(r'(href|src)="(#|assets/)', r'\1="/\2', h)
    header = absolute(home[home.index('<a class="skip-link"'):home.index('<main id="main">')]).replace('href="/#main"', 'href="#main"')
    footer = absolute(home[home.index('<footer class="site-footer">'):home.index("<!-- Lightbox -->")])
    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="keywords" content="{esc(keywords)}">
  <meta name="author" content="Dilawar Zaman">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#0d0f14">
  <meta name="format-detection" content="telephone=no">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_US">
  <meta property="og:site_name" content="Dilawar Zaman">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{image}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Dilawar Zaman, Android App and Game Developer">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{image}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/manrope-var.woff2" as="font" type="font/woff2" crossorigin>
  <script>try {{ var t = localStorage.getItem("theme"); if (t) document.documentElement.setAttribute("data-theme", t); }} catch (e) {{}}</script>
  <style>{css.replace("assets/fonts/", "/assets/fonts/")}</style>
  <script type="application/ld+json">{ld}</script>
  <script src="assets/js/main.js" defer></script>
  <script src="assets/js/store.js" defer></script>
</head>
<body>
  {header}<main id="main">
{body}  </main>
  {footer}
</body>
</html>
"""


def service_page(sv, services, apps, home, css, modified):
    """One page per service: shares the header and footer of the built home page, with its own text and tags."""
    url = f"{SITE}services/{sv['slug']}/"
    wa = "https://wa.me/923321709310?text=" + urllib.parse.quote(sv["whatsapp"])
    cards = lambda rows: "".join(f'<article class="service-card"><h3>{esc(a)}</h3><p>{esc(b)}</p></article>' for a, b in rows)
    steps = "".join(f'<li class="process-step"><span class="step-num">0{i}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(sv["steps"], 1))
    faq = "".join(f'<details class="faq-item"><summary>{esc(a)}</summary><p>{esc(b)}</p></details>' for a, b in sv["faq"])
    shown = [a for s in sv["apps"] for a in apps if a["slug"] == s]
    mini = "".join(
        f'<a class="mini-app" href="{PLAY}{a["package"]}" target="_blank" rel="noopener"><img src="/assets/apps/{a["slug"]}/icon.webp" width="68" height="68" loading="lazy" alt="{esc(a["name"])} app icon">'
        f'<span><strong>{esc(a["name"])}</strong><span>{esc(a["description"])}</span></span></a>' for a in shown)
    work = f'<section class="section container"><div class="section-head"><h2>Live on Google Play</h2><p class="section-sub">Install these and judge the quality yourself.</p></div><div class="mini-apps">{mini}</div></section>' if shown else ""
    related = "".join(f'<li><a href="/services/{o["slug"]}/">{esc(o["nav"])}</a></li>' for o in services if o is not sv)
    ld = dumps_ld([
        {"@type": "Service", "@id": url + "#service", "name": sv["h1"], "serviceType": sv["nav"], "description": sv["description"], "url": url,
         "areaServed": [{"@type": "City", "name": sv["area"]}, {"@type": "Country", "name": "Pakistan"}] if sv.get("area") else "Worldwide", "provider": {"@type": "Person", "@id": SITE + "#person", "name": "Dilawar Zaman", "url": SITE,
                                                  "jobTitle": "Android App Developer", "image": SITE + "assets/img/dilawar-zaman.webp"}},
        {"@type": "WebPage", "@id": url, "url": url, "name": sv["title"], "description": sv["description"], "inLanguage": "en",
         "dateModified": modified, "isPartOf": {"@id": SITE + "#website"}, "about": {"@id": url + "#service"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": sv["nav"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in sv["faq"]]},
    ])
    body = f"""    <section class="sv-hero">
      <nav aria-label="Breadcrumb"><ol class="crumbs"><li><a href="/">Home</a></li><li><a href="/#services">Services</a></li><li aria-current="page">{esc(sv['nav'])}</li></ol></nav>
      <h1>{esc(sv['h1'])}</h1>
      <p class="hero-lead">{esc(sv['lead'])}</p>
      <div class="hero-actions"><a class="btn btn-primary" href="{wa}" target="_blank" rel="noopener">Ask on WhatsApp</a><a class="btn btn-ghost" href="/#contact">Get a free quote</a></div>
      <p class="sv-by"><img src="/assets/img/dilawar-zaman-320.webp" width="48" height="48" alt="Dilawar Zaman"><span>Dilawar Zaman, Android developer in Multan, Pakistan. Working with clients worldwide.</span></p>
    </section>
    <section class="section container"><div class="section-head"><h2>{esc(sv['included_title'])}</h2></div><div class="services-grid">{cards(sv['included'])}</div></section>
    <section class="section container"><div class="section-head"><h2>{esc(sv['steps_title'])}</h2></div><ol class="process-grid">{steps}</ol></section>
    {work}
    <section class="section container"><div class="section-head"><h2>Common questions</h2></div><div class="faq-list">{faq}</div>
      <div class="cta-band"><div><h3>Ready to start?</h3><p>Tell me what you need and I'll reply with a clear plan, timeline and price.</p></div><a class="btn btn-primary" href="/#contact">Get a free quote</a></div></section>
    <section class="section container"><div class="section-head"><h2>Other services</h2></div><ul class="related">{related}</ul></section>
"""
    return page_shell(sv["title"], sv["description"], sv["keywords"], url, ld, body, home, css)


def version_scripts(page):
    """Version each script by its content, so browsers never mix a new page with an old cached script."""
    return re.sub(r'src="/?(assets/js/[\w.-]+\.js)"',
                  lambda m: f'src="/{m[1]}?v={hashlib.sha256((ROOT / m[1]).read_bytes()).hexdigest()[:8]}"', page)


def minify_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


def main():
    today = datetime.date.today().isoformat()
    # Google wants a full date-time with a time zone for dateModified (Pakistan time, UTC+5).
    modified = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).replace(microsecond=0).isoformat()
    apps = json.loads((ROOT / "data/apps.json").read_text(encoding="utf-8"))
    services = json.loads((ROOT / "data/services.json").read_text(encoding="utf-8"))
    products = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    games = json.loads((ROOT / "data/games.json").read_text(encoding="utf-8"))
    reviews = json.loads((ROOT / "data/reviews.json").read_text(encoding="utf-8"))
    page = (ROOT / "src/index.html").read_text(encoding="utf-8")
    css = minify_css((ROOT / "src/styles.css").read_text(encoding="utf-8"))
    css = css.replace("../fonts/", "assets/fonts/")  # path is now relative to index.html

    cards = "\n".join(render_card(a) for a in apps)
    out = (
        page.replace("{{CSS}}", css)
        .replace("{{APPS}}", cards)
        .replace("{{APP_COUNT}}", str(len(apps)))
        .replace("{{WHATSAPP}}", WHATSAPP)
        .replace("{{KEYWORDS}}", esc(KEYWORDS))
        .replace("{{PRODUCTS}}", shop.cards(products, 6))
        .replace("{{PRODUCT_COUNT}}", str(len(products)))
        .replace("{{GAME_COUNT}}", str(len(games)))
        .replace("{{GAMES}}", shop.game_strip(games))
        .replace("{{YEAR}}", today[:4])
        .replace("{{REVIEWS}}", render_reviews(reviews))
        .replace("{{SERVICE_LINKS}}", "\n".join(f'          <li><a href="/services/{v["slug"]}/">{esc(v["nav"])}</a></li>' for v in services))
    )
    out = out.replace("{{JSONLD}}", json_ld(apps, faq_items(out), modified, services))
    out = version_scripts(out)
    leftover = re.findall(r"\{\{\w+\}\}", out)
    if leftover:
        raise SystemExit(f"Unfilled placeholders: {leftover}")
    (ROOT / "index.html").write_text(out, encoding="utf-8", newline="\n")
    for v in services:
        d = ROOT / "services" / v["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(version_scripts(service_page(v, services, apps, out, css, modified)), encoding="utf-8", newline="\n")

    shop_pages = shop.pages(products, games, SITE, dumps_ld, modified)
    for path, meta in shop_pages.items():
        d = ROOT / path
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(version_scripts(page_shell(url=f"{SITE}{path}/", home=out, css=css, **meta)), encoding="utf-8", newline="\n")
    indexed = [f"services/{v['slug']}" for v in services] + [p for p, m in shop_pages.items() if "robots" not in m]

    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        f"  <url>\n    <loc>{SITE}</loc>\n    <lastmod>{today}</lastmod>\n"
        f"    <image:image>\n      <image:loc>{SITE}assets/img/dilawar-zaman.webp</image:loc>\n    </image:image>\n"
        "  </url>\n" + "".join(f"  <url>\n    <loc>{SITE}{p}/</loc>\n    <lastmod>{today}</lastmod>\n  </url>\n" for p in indexed) + "</urlset>\n",
        encoding="utf-8", newline="\n",
    )
    print(f"Built index.html and {len(services)} service pages, {len(shop_pages)} shop pages: {len(apps)} apps, {len(faq_items(out))} FAQs, {len(out) // 1024} KB")


if __name__ == "__main__":
    main()
