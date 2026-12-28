"""Software shop pages: listing, product pages with live demos, cart and custom project form.

Prices, names and texts all live in data/products.json. After changing them, run tools/build.py.
"""
import html
import json
from urllib.parse import quote

esc = html.escape
CARD_SHOT = {"tawabill": "bill", "amladesk": "att", "waqtbook": "cal"}


def price(p):
    return f'<span class="price" data-usd="{p["usd"]}" data-pkr="{p["pkr"]}">${p["usd"]:,}</span>'


def add_button(p, cls="btn btn-primary btn-sm"):
    return f'<button type="button" class="{cls}" data-add="{p["slug"]}" data-name="{esc(p["name"])}">Add to cart</button>'


def picture(p, shot, alt, lazy=True):
    return f'<img src="/assets/software/{p["slug"]}-{shot}.webp" width="1200" height="703" alt="{esc(alt)}" decoding="async"{" loading=lazy" if lazy else ""}>'


def cards(products, limit=None):
    out = []
    for p in products[:limit]:
        url = f'/software/{p["slug"]}/'
        out.append(
            f'        <article class="soft-card"><a class="soft-shot" href="{url}">{picture(p, p["shots"][0][0], p["shots"][0][1])}</a>'
            f'<div class="soft-body"><p class="soft-for">{esc(p["for"])}</p><h3><a href="{url}">{esc(p["name"])}</a></h3><p>{esc(p["card"])}</p>'
            f'<p class="soft-price">{price(p)} <small>one-time</small></p>'
            f'<div class="soft-actions">{add_button(p)}<a class="btn btn-ghost btn-sm" href="{url}#demo">Try the demo</a></div></div></article>')
    return "\n".join(out)


def grid(rows):
    return '<div class="services-grid">' + "".join(f'<article class="service-card"><h3>{esc(a)}</h3><p>{esc(b)}</p></article>' for a, b in rows) + "</div>"


def steps(rows):
    return '<ol class="process-grid">' + "".join(f'<li class="process-step"><span class="step-num">0{i}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(rows, 1)) + "</ol>"


def head(title, sub=""):
    return f'<div class="section-head"><h2>{esc(title)}</h2>' + (f'<p class="section-sub">{esc(sub)}</p>' if sub else "") + "</div>"


def crumbs(site, dumps, *rows):
    nav = "".join(f'<li><a href="/{u}">{esc(n)}</a></li>' if i < len(rows) - 1 else f'<li aria-current="page">{esc(n)}</li>' for i, (n, u) in enumerate(rows))
    ld = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": site + u} for i, (n, u) in enumerate(rows)]}
    return f'<nav aria-label="Breadcrumb"><ol class="crumbs">{nav}</ol></nav>', ld


SWITCH = '<div class="currency" role="group" aria-label="Currency"><button type="button" data-cur="pkr">PKR</button><button type="button" data-cur="usd">USD</button></div>'
CUSTOM = '<div class="cta-band"><div><h3>Need something different?</h3><p>I can change this software or build a new one. Answer a few questions and I\'ll reply with a price.</p></div><a class="btn btn-primary" href="/custom-project/">Start a custom project</a></div>'


def product_page(p, site, dumps, modified):
    url = f'{site}software/{p["slug"]}/'
    nav, crumb = crumbs(site, dumps, ("Home", ""), ("Software", "software/"), (p["nav"], f'software/{p["slug"]}/'))
    shots = "".join(f"<figure>{picture(p, s, a)}<figcaption>{esc(a)}</figcaption></figure>" for s, a in p["shots"][1:])
    faq = "".join(f'<details class="faq-item"><summary>{esc(a)}</summary><p>{esc(b)}</p></details>' for a, b in p["faq"])
    body = f"""    <section class="sv-hero">
      {nav}
      <h1>{esc(p["h1"])}</h1>
      <p class="hero-lead">{esc(p["lead"])}</p>
      <div class="hero-actions"><a class="btn btn-primary" href="#demo">Try the live demo</a><a class="btn btn-ghost" href="#buy">Price: {price(p)}</a></div>
    </section>
    <section class="section container" id="demo">{head("Live demo", "Use it yourself with sample data. The guided tour shows how it works in a few short steps.")}
      <div class="demo-box" data-demo="/demo/{p["slug"]}.html"><div class="demo-cover">{picture(p, p["shots"][0][0], p["shots"][0][1], False)}<div class="demo-start"><a class="btn btn-primary" href="/demo/{p["slug"]}.html?tour" data-start="tour">Start the guided tour</a><a class="btn btn-ghost" href="/demo/{p["slug"]}.html" data-start="">Open the demo</a></div></div></div>
    </section>
    <section class="section container">{head("How it works")}{steps(p["steps"])}</section>
    <section class="section container">{head("What you get")}{grid(p["features"])}<div class="shot-pair">{shots}</div></section>
    <section class="section container" id="buy">
      <div class="buy-card"><div><h2>{esc(p["name"])}</h2><p class="buy-price">{price(p)} <small>one-time</small></p>{SWITCH}
        <div class="buy-actions">{add_button(p, "btn btn-primary")}<a class="btn btn-ghost" href="/cart/">View cart</a></div><p class="form-note">You don't pay on this site. The cart sends me your order on WhatsApp and we agree on payment there.</p></div>
        <div><h3>Included</h3><ul class="ticks"><li>The full software with every feature above</li><li>A licence for one business on one computer</li><li>A setup guide in simple steps</li><li>Backup, restore and Excel export</li></ul>
        <h3>Good to know</h3><ul class="dots">{"".join(f"<li>{esc(x)}</li>" for x in p["limits"])}<li>Needs a computer with Chrome or Edge. Your data stays on that computer, so take regular backups.</li></ul></div></div>
    </section>
    <section class="section container">{head("Common questions")}<div class="faq-list">{faq}</div>{CUSTOM}</section>
"""
    ld = dumps([
        {"@type": "SoftwareApplication", "@id": url + "#software", "name": p["name"], "description": p["description"], "url": url,
         "applicationCategory": "BusinessApplication", "operatingSystem": "Windows, macOS, Linux with Chrome or Edge",
         "image": f'{site}assets/software/{p["slug"]}-{p["shots"][0][0]}.webp', "featureList": [a for a, _ in p["features"]],
         "offers": [{"@type": "Offer", "price": p[c], "priceCurrency": c.upper(), "url": url + "#buy"} for c in ("usd", "pkr")],
         "creator": {"@type": "Person", "@id": site + "#person", "name": "Dilawar Zaman", "url": site}},
        {"@type": "WebPage", "@id": url, "url": url, "name": p["title"], "description": p["description"], "inLanguage": "en", "dateModified": modified, "isPartOf": {"@id": site + "#website"}},
        crumb,
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in p["faq"]]},
    ])
    return dict(title=p["title"], desc=p["description"], keywords=p["keywords"], ld=ld, body=body)


def listing(products, site, dumps, modified):
    nav, crumb = crumbs(site, dumps, ("Home", ""), ("Software", "software/"))
    body = f"""    <section class="sv-hero">{nav}<h1>Ready-made business software</h1><p class="hero-lead">{len(products)} programs that work without internet. Pay once and use them, with no monthly fee.</p></section>
    <section class="section container">{SWITCH}<div class="soft-grid">
{cards(products)}
      </div></section>
    <section class="section container">{head("How buying works")}{steps([["Try the demo", "Use it with sample data for as long as you like."], ["Add to cart", "Choose the software and how many computers."], ["Send the order", "The cart writes the WhatsApp message for you."], ["Get the software", "We agree on payment, then I send the files and the setup guide."]])}{CUSTOM}</section>
"""
    title, desc = "Offline Business Software, Pay Once | Dilawar Zaman", "Ready-made offline software for shops, restaurants, schools, gyms, clinics and HR. One-time price, no monthly fee, with a live demo for each."
    ld = dumps([{"@type": "ItemList", "name": "Ready-made business software", "itemListElement": [{"@type": "ListItem", "position": i, "url": f'{site}software/{p["slug"]}/', "name": p["name"]} for i, p in enumerate(products, 1)]}, crumb])
    return dict(title=title, desc=desc, keywords="billing software, POS software, school software, gym software, HR software, invoice software, offline business software, software developer in Pakistan", ld=ld, body=body)


WA = "https://wa.me/923321709310?text="


def game_card(g):
    base = f'/assets/games/{g["slug"]}/'
    shots = "".join(f'<img src="{base}{i}.webp" width="432" height="768" loading="lazy" decoding="async" alt="{esc(g["name"])} screenshot {i}">' for i in (1, 2, 3))
    ask = WA + quote(f"Hi Dilawar, is the game {g['name']} still available? I want to publish it on my Google Play account.")
    buy = add_button(g) if g["sale"] else f'<a class="btn btn-primary btn-sm" href="{esc(ask)}" target="_blank" rel="noopener">Ask about this game</a>'
    return (f'        <article class="game-card" id="{g["slug"]}" data-type="{g["type"]}"><div class="game-top"><img src="{base}icon.webp" width="72" height="72" loading="lazy" alt=""><div><h2>{esc(g["name"])}</h2><p>{g["type"]}. {esc(", ".join(g["facts"]))}</p></div></div>'
            f'<p class="game-desc">{esc(g["description"])}</p><div class="game-shots">{shots}</div>'
            f'<p class="soft-price">{price(g)} <small>one-time</small></p><div class="soft-actions">{buy}<a class="btn btn-ghost btn-sm" href="/games/apk/{g["slug"]}-demo.apk" download>Test on Android</a></div></article>')


def game_strip(games):
    return "".join(f'<a href="/games/#{g["slug"]}"><img src="/assets/games/{g["slug"]}/icon.webp" width="96" height="96" loading="lazy" decoding="async" alt="{esc(g["name"])}"><span>{esc(g["name"])}</span></a>' for g in games)


def games_page(games, site, dumps, modified):
    nav, crumb = crumbs(site, dumps, ("Home", ""), ("Games", "games/"))
    types = sorted({g["type"] for g in games}, key=lambda t: -sum(g["type"] == t for g in games))
    filters = '<div class="filters" role="group" aria-label="Filter games">' + "".join(f'<button type="button" class="filter{" is-active" if t == "All" else ""}" data-gf="{t}" aria-pressed="{str(t == "All").lower()}">{t}</button>' for t in ["All"] + types) + "</div>"
    faq = [("Is my game approved by Google for sure?", "Nobody can promise that. Google reviews every app and decides."),
           ("Do I need my own Play Console account?", "Yes. You publish the game yourself on your own account, so it belongs to you. New personal accounts must first run a closed test with at least 12 testers for 14 days."),
           ("Is the test version the same as the game I get?", "It is the same game with a different package name, so you can install it next to the final one. Android asks for permission because it doesn't come from the Play Store."),
           ("Can you add ads or change the design?", "Yes. The games have no ads now. Tell me what you want to change and I will reply with a price.")]
    body = f"""    <section class="sv-hero">{nav}<h1>Android games ready to publish</h1><p class="hero-lead">{len(games)} finished games for your own Google Play account. Test one on your phone, then order it.</p></section>
    <section class="section container"><div class="game-bar">{filters}{SWITCH}</div><div class="game-grid">
{chr(10).join(game_card(g) for g in games)}
      </div></section>
    <section class="section container">{head("What you get")}{grid([["The release file", "A signed app bundle (AAB) with its own package name, version 1.0, for target API 36."], ["Source code and key", "The full project and the upload key, so any developer can update it later."], ["Store listing", "Icon, feature graphic, phone and tablet screenshots, and the listing text."], ["No ads, works offline", "The games ask for no permissions and collect no data."]])}</section>
    <section class="section container">{head("How buying works")}{steps([["Test it", "Install the test version on an Android phone."], ["Order", "Add it to the cart or ask me on WhatsApp."], ["Agree and pay", "We agree on payment and any changes first."], ["Publish", "You upload it to your own Play Console account."]])}</section>
    <section class="section container">{head("Common questions")}<div class="faq-list">{"".join(f'<details class="faq-item"><summary>{esc(a)}</summary><p>{esc(b)}</p></details>' for a, b in faq)}</div>
      <div class="cta-band"><div><h3>Want your own game idea built?</h3><p>Tell me about it in a few short steps and I'll reply with a price.</p></div><a class="btn btn-primary" href="/custom-project/">Start a custom project</a></div></section>
"""
    ld = dumps([{"@type": "ItemList", "name": "Android games ready to publish", "itemListElement": [{"@type": "ListItem", "position": i, "url": f'{site}games/#{g["slug"]}', "name": g["name"]} for i, g in enumerate(games, 1)]}, crumb,
                {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faq]}])
    return dict(title="Ready-Made Android Games for Sale | Dilawar Zaman", desc=f"{len(games)} finished offline Android games for your own Google Play account, with source code and store listing. Test each one on your phone first.",
                keywords="android games for sale, ready made android games, buy android game source code, ready to publish android games, game source code", ld=ld, body=body)


def cart(products, site, dumps):
    nav, crumb = crumbs(site, dumps, ("Home", ""), ("Cart", "cart/"))
    keep = ("slug", "kind", "name", "nav", "usd", "pkr", "color")
    catalog = json.dumps([{k: p[k] for k in keep if k in p} for p in products], ensure_ascii=False).replace("<", "\\u003c")
    body = f"""    <section class="sv-hero">{nav}<h1>Your cart</h1></section>
    <section class="section container cart-page"><script type="application/json" id="catalog">{catalog}</script>
      <noscript><p>The cart needs JavaScript. You can also message me on WhatsApp at +92 332 1709310.</p></noscript>
      <div id="cart-empty" hidden><p class="hero-lead">Your cart is empty.</p><p><a class="btn btn-primary" href="/software/">See the software</a> <a class="btn btn-ghost" href="/games/">See the games</a></p></div>
      <div id="cart-full" class="cart-grid" hidden><div>{SWITCH}<ul class="cart-list" id="cart-list"></ul><p class="cart-total">Total <strong id="cart-total"></strong></p></div>
        <form class="quote-form" id="order-form" novalidate><h2>Send your order</h2>
          <div class="field"><label for="o-name">Your name</label><input id="o-name" name="name" autocomplete="name" maxlength="80" required></div>
          <div class="field"><label for="o-biz">Business name and city (optional)</label><input id="o-biz" name="biz" maxlength="120"></div>
          <div class="field"><label for="o-note">Message (optional)</label><textarea id="o-note" name="note" rows="3" maxlength="800"></textarea></div>
          <p class="form-error" role="alert" hidden>Please add your name.</p>
          <div class="form-actions"><button class="btn btn-primary" type="submit" value="whatsapp">Send on WhatsApp</button><button class="btn btn-ghost" type="submit" value="email">Send by email</button></div>
          <p class="form-note">No payment is taken here. The order opens in WhatsApp or your email app, ready to send. I'll reply with the payment details.</p></form></div>
    </section>
"""
    return dict(title="Your Cart | Dilawar Zaman", desc="Review the software and games in your cart and send the order on WhatsApp.", keywords="cart", ld=dumps([crumb]), body=body, robots="noindex, follow")


def radio(name, label, options, hint=""):
    return f'<fieldset class="opts"><legend>{label}</legend>{f"<p>{hint}</p>" if hint else ""}<div>' + "".join(
        f'<label><input type="radio" name="{name}" value="{esc(o)}" required><span>{esc(o)}</span></label>' for o in options) + "</div></fieldset>"


def checks(name, label, options):
    return f'<fieldset class="opts"><legend>{label}</legend><p>Choose any that you need.</p><div>' + "".join(
        f'<label><input type="checkbox" name="{name}" value="{esc(o)}"><span>{esc(o)}</span></label>' for o in options) + "</div></fieldset>"


def custom(site, dumps):
    nav, crumb = crumbs(site, dumps, ("Home", ""), ("Custom project", "custom-project/"))
    body = f"""    <section class="sv-hero">{nav}<h1>Tell me what you want to build</h1><p class="hero-lead">Four short steps. I read your answers, ask if anything is unclear, and reply with a price and a timeline.</p></section>
    <section class="section container"><form class="quote-form wizard" id="project-form" novalidate>
      <div class="wz-top"><p id="wz-label" aria-live="polite">Step 1 of 4</p><div class="wz-bar"><i></i></div></div>
      <div class="wz-step" data-title="Your idea">
        {radio("What", "What do you need?", ["Android app", "Android game", "Business software", "Website or online store", "Something else"])}
        <div class="field"><label for="p-idea">Describe it in your own words</label><textarea id="p-idea" name="Idea" rows="5" maxlength="1500" required placeholder="What should it do, and who will use it?"></textarea></div>
        {radio("Size", "How big is it?", ["Simple, a few screens", "Medium", "Advanced, many features", "Not sure"])}
      </div>
      <div class="wz-step" data-title="How it works" hidden>
        <div data-game hidden>{radio("Graphics", "What kind of game?", ["2D", "3D", "Not sure"])}{radio("Players", "Who plays?", ["One player", "Against the computer", "Online with others"])}</div>
        {radio("Internet", "Should it work without internet?", ["Offline only", "Online only", "Both", "Not sure"])}
        {radio("Backend", "Does it need a server and database?", ["Yes", "No", "Not sure"], "You need one for user accounts, data shared between devices, or an admin panel.")}
        {checks("Features", "Features", ["Login and accounts", "Admin panel", "Online payments", "Ads", "Notifications", "Maps or location", "Camera or files", "Chat", "Reports and printing", "Urdu or other languages"])}
      </div>
      <div class="wz-step" data-title="Design and delivery" hidden>
        {radio("Design", "Do you have a design?", ["Yes, it is ready", "I have a rough idea", "No, please design it"])}
        <div class="field"><label for="p-ref">Links to similar apps or designs (optional)</label><textarea id="p-ref" name="Examples" rows="2" maxlength="500"></textarea></div>
        {radio("Google Play", "Should I publish it on Google Play?", ["Yes, on my account", "I need help opening an account", "No", "Not an Android project"])}
        <div class="field-row"><div class="field"><label for="p-time">When do you need it?</label><select id="p-time" name="Deadline"><option>No fixed date</option><option>Within 2 weeks</option><option>Within a month</option><option>In 1 to 3 months</option></select></div>
        <div class="field"><label for="p-budget">Your budget (optional)</label><input id="p-budget" name="Budget" maxlength="60" placeholder="Any amount and currency"></div></div>
      </div>
      <div class="wz-step" data-title="Check and send" hidden>
        <div class="field-row"><div class="field"><label for="p-name">Your name</label><input id="p-name" name="Name" autocomplete="name" maxlength="80" required></div>
        <div class="field"><label for="p-from">City and country</label><input id="p-from" name="From" maxlength="80"></div></div>
        <div class="field"><label for="p-more">Anything else? (optional)</label><textarea id="p-more" name="More" rows="2" maxlength="600"></textarea></div>
        <h3>Your answers</h3><dl class="wz-review"></dl>
      </div>
      <p class="form-error" role="alert" hidden></p>
      <div class="form-actions"><button type="button" class="btn btn-ghost" data-back hidden>Back</button><button type="button" class="btn btn-primary" data-next>Next</button><button class="btn btn-primary" type="submit" value="whatsapp" data-send hidden>Send on WhatsApp</button><button class="btn btn-ghost" type="submit" value="email" data-send hidden>Send by email</button></div>
      <p class="form-note">Your answers open in WhatsApp or your email app, ready to send. Until then they stay on your device.</p>
      <noscript><p>This form needs JavaScript. You can also message me on WhatsApp at +92 332 1709310.</p></noscript>
    </form></section>
"""
    return dict(title="Custom App, Game or Software Quote | Dilawar Zaman", desc="Describe the app, game or software you want: simple or advanced, offline or online, with or without a backend. I reply with a price and a timeline.",
                keywords="custom app development, custom software development, app development quote, hire app developer, game development quote", ld=dumps([crumb]), body=body)


def pages(products, games, site, dumps, modified):
    out = {"software": listing(products, site, dumps, modified), "games": games_page(games, site, dumps, modified), "cart": cart(products + [g for g in games if g["sale"]], site, dumps), "custom-project": custom(site, dumps)}
    for p in products:
        out[f'software/{p["slug"]}'] = product_page(p, site, dumps, modified)
    return out
