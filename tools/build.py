"""Build index.html from src/index.html, src/styles.css and data/apps.json.

Run from anywhere:  python tools/build.py
Needs Pillow (pip install pillow) to pick each app card's colour from its icon.
"""
import datetime
import hashlib
import html
import json
import re
from pathlib import Path

from PIL import Image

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


def faq_items(page):
    items = re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>', page, re.S)
    strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    return [(strip(q), strip(a)) for q, a in items]


def json_ld(apps, faqs, modified):
    person = SITE + "#person"
    graph = [
        {
            "@type": "Person", "@id": person, "name": "Dilawar Zaman",
            "givenName": "Dilawar", "familyName": "Zaman", "alternateName": "Muhammad Dilawar Zaman",
            "jobTitle": ["Android App Developer", "Mobile App Developer", "Android Game Developer"],
            "description": "Freelance Android app developer, mobile app developer and game developer in Pakistan who builds native apps and games in Kotlin and Java, and Flutter apps, and publishes them on Google Play for clients worldwide.",
            "url": SITE, "image": SITE + "assets/img/dilawar-zaman.webp",
            "email": "mailto:mdilawar9310@gmail.com",
            "address": {"@type": "PostalAddress", "addressCountry": "PK"},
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
            "name": "Dilawar Zaman | Android & Mobile App Developer in Pakistan",
            "dateModified": modified, "isPartOf": {"@id": SITE + "#website"}, "mainEntity": {"@id": person},
        },
        {
            "@type": "ProfessionalService", "@id": SITE + "#service",
            "name": "Dilawar Zaman, Freelance Android App Developer", "url": SITE,
            "image": SITE + "assets/img/og-image.png", "founder": {"@id": person},
            "address": {"@type": "PostalAddress", "addressCountry": "PK"},
            "areaServed": "Worldwide",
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
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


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
        .replace("{{YEAR}}", today[:4])
    )
    out = out.replace("{{JSONLD}}", json_ld(apps, faq_items(out), modified))
    # Version each script by its content, so browsers never mix a new page with an old cached script.
    out = re.sub(r'src="(assets/js/[\w.-]+\.js)"',
                 lambda m: f'src="{m[1]}?v={hashlib.sha256((ROOT / m[1]).read_bytes()).hexdigest()[:8]}"', out)
    leftover = re.findall(r"\{\{\w+\}\}", out)
    if leftover:
        raise SystemExit(f"Unfilled placeholders: {leftover}")
    (ROOT / "index.html").write_text(out, encoding="utf-8", newline="\n")

    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        f"  <url>\n    <loc>{SITE}</loc>\n    <lastmod>{today}</lastmod>\n"
        f"    <image:image>\n      <image:loc>{SITE}assets/img/dilawar-zaman.webp</image:loc>\n    </image:image>\n"
        "  </url>\n</urlset>\n",
        encoding="utf-8", newline="\n",
    )
    print(f"Built index.html: {len(apps)} apps, {len(faq_items(out))} FAQs, {len(out) // 1024} KB")


if __name__ == "__main__":
    main()
