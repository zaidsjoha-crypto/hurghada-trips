#!/usr/bin/env python3
"""Generate focused SEO guides and complete metadata for every public page."""
from pathlib import Path
from html import escape
from urllib.parse import quote, urljoin
import json, re, hashlib, ast
from bs4 import BeautifulSoup

root = Path(__file__).resolve().parent.parent
load = lambda p: json.loads((root / p).read_text(encoding="utf-8"))
cfg, data, images = load("config.json"), load("src/content.json"), load("assets/img/sources.json")
pages = load("src/seo_content.json")
BASE = cfg["url"]
plain = lambda s: s.replace("{{brand}}", cfg["brand"])
tr = {l: {k: plain(v[i]) for k, v in data["strings"].items()} for i, l in enumerate(["fr", "nl", "en"])}
E = lambda s: escape(str(s), quote=True)
costs = {k: c for k, c, _, _ in data["trips"]}
packs = {}
for p in data["packs"]:
    total = sum(costs[t] for t in p["trips"])
    packs[p["key"]] = {**p, "price": int(total * .9 + .5)}

icons = {}
for node in ast.parse((root / "build.py").read_text(encoding="utf-8")).body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("LOGO", "WA"):
        icons[node.targets[0].id] = ast.literal_eval(node.value)

def price(n, lang):
    return f"€ {n}" if lang == "nl" else f"{n} €"

def wa(msg):
    return "https://wa.me/" + cfg["whatsapp"] + "?text=" + quote(msg, safe="")

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"

ORG_ID = BASE + "#organization"
org = {
    "@type": "Organization", "@id": ORG_ID, "name": cfg["brand"], "url": BASE,
    "logo": BASE + "assets/favicon.svg", "image": BASE + "assets/img/og.jpg",
    "description": tr["fr"]["operator"], "telephone": "+" + cfg["whatsapp"],
    "areaServed": {"@type": "Place", "name": "Hurghada, Egypt"},
    "contactPoint": {"@type": "ContactPoint", "contactType": "customer service",
                     "telephone": "+" + cfg["whatsapp"], "availableLanguage": ["fr", "nl", "en"]}
}

def trip(k, lang):
    t = tr[lang]
    if k in packs:
        p = packs[k]
        cost = p["price"]
    else:
        p = None
        cost = costs[k]
    obj = {
        "@type": "TouristTrip", "name": t[k + "_t"], "description": t[k + "_d"],
        "url": BASE + ("#pack-" if p else "#trip-") + k,
        "offers": {"@type": "Offer", "priceSpecification": {
            "@type": "PriceSpecification", "minPrice": cost, "priceCurrency": "EUR",
            "description": t["from"] + " " + price(cost, lang) + " " + t["adult"]
        }, "description": t["price_note"]}
    }
    if p:
        obj["itinerary"] = {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t[x + "_t"]} for i, x in enumerate(p["trips"])
        ]}
    return obj

def directory(lang, current=None):
    ordered = sorted(pages, key=lambda p: p["lang"] != lang)
    title = "Gidsen voor je excursies" if lang == "nl" else ("Excursion guides" if lang == "en" else "Guides pour préparer vos excursions")
    links = "".join(
        f'<a href="{current or "/"}{p["slug"]}/" lang="{p["lang"]}" hreflang="{p["lang"]}"><span>{E(p["label"])}</span><small>{p["lang"].upper()}</small></a>'
        for p in ordered
    )
    return f'<nav class="seo-directory wrap section" aria-label="{E(title)}"><h2>{E(title)}</h2><div class="seo-links">{links}</div></nav>'

CSS = """<style>
.seo-directory{padding-block:48px}
.seo-directory h2,.seo-article h2,.seo-faq h2,.seo-cta h2{font-size:clamp(34px,5vw,52px);line-height:1.05;margin-bottom:24px}
.seo-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.seo-links a{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:16px 18px;border:1px solid var(--line);border-radius:16px;background:var(--paper);font-size:14px;font-weight:700}
.seo-links a:hover{border-color:var(--deep);text-decoration:underline}
.seo-links small{color:var(--coral-dark);font-size:11px}
.seo-crumb{font-size:12px;margin-bottom:22px;color:#e0e7df}
.seo-crumb a{text-decoration:underline}
.seo-hero h1{font-size:clamp(40px,5.5vw,68px);line-height:1.02}
.seo-article{max-width:860px;padding-block:56px}
.seo-article section+section{margin-top:44px}
.seo-article p,.seo-faq dd{font-size:16px;line-height:1.85;color:var(--muted);margin-bottom:16px}
.seo-table{width:100%;border-collapse:collapse;background:var(--paper);font-size:14px;margin:20px 0}
.seo-table th,.seo-table td{padding:12px 14px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
.seo-table thead{background:#f1e8d6}
.seo-table a{text-decoration:underline}
.seo-faq{padding-block:48px;background:var(--paper)}
.seo-faq .wrap{max-width:860px}
.seo-faq dt{font-weight:800;margin-top:24px}
.seo-faq dd{margin:8px 0 0}
.seo-cta{padding-block:48px}
.seo-cta>div{background:var(--deep);color:var(--paper);border-radius:24px;padding:36px 24px}
.seo-cta p{margin-bottom:24px;max-width:650px}
.seo-header{justify-content:space-between}
.seo-home{font-size:13px;font-weight:750;text-decoration:underline;text-align:right}
</style>"""

version = hashlib.sha256((root / "assets/style.css").read_bytes()).hexdigest()[:10]

for p in pages:
    lang = p["lang"]
    nl = lang == "nl"
    t = tr[lang]
    url = BASE + p["slug"] + "/"
    title, desc = plain(p["title"]), plain(p["desc"])
    topic = p.get("trip")
    msg = t["msg_trip"].replace("{trip}", t[topic + "_t"]) if topic else t["msg_general"]
    chat = wa(msg)
    cta = (f'<a class="btn coral" href="{E(chat)}" target="_blank" rel="noopener noreferrer">'
           + icons["WA"] + ("<span>Beschikbaarheid vragen via WhatsApp</span>" if nl else "<span>Demander les disponibilités sur WhatsApp</span>") + "</a>")
    home = "../?lang=nl" if nl else "../"
    selected = list(costs) if p["table"] == "all" else p["table"]
    related = list(packs) if p["table"] == "all" else p.get("packs", [])

    def table(keys, heading):
        rows = ""
        for k in keys:
            is_pack = k in packs
            cost = packs[k]["price"] if is_pack else costs[k]
            detail = ""
            if is_pack:
                detail = "<br><small>" + E(", ".join(t[x + "_t"] for x in packs[k]["trips"])) + "</small>"
            link = home + ("#pack-" if is_pack else "#trip-") + k
            rows += f'<tr><th scope="row"><a href="{link}">{E(t[k + "_t"])}</a>{detail}</th><td>{E(t["from"])} <strong>{E(price(cost, lang))}</strong> {E(t["adult"])}</td></tr>'
        return (f'<section><h2>{heading}</h2><table class="seo-table"><thead><tr><th scope="col">' +
                ("Excursie of pakket" if nl else "Excursion ou pack") + "</th><th scope=\"col\">" +
                ("Indicatieve prijs" if nl else "Prix indicatif") +
                f'</th></tr></thead><tbody>{rows}</tbody></table></section>')

    price_html = table(selected, "Indicatieve prijzen" if nl else "Prix indicatifs")
    if related:
        price_html += table(related, "Onze pakketten" if nl else "Nos packs")
    price_html += '<p>' + E(t["packs_note"]) + "</p>"
    content = "".join(f'<section><h2>{E(h)}</h2>' + "".join(f"<p>{E(plain(x))}</p>" for x in ps) + "</section>"
                      for h, ps in p["sections"])
    faq = "".join(f"<dt>{E(plain(q))}</dt><dd>{E(plain(a))}</dd>" for q, a in p["faq"])
    im = images[p["image"]]
    main_trips = [trip(k, lang) for k in selected]
    if topic:
        main_trips[0]["url"] = url
        main_trips[0]["image"] = BASE + "assets/img/" + p["image"] + ".webp"
    graph = [org,
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
         "inLanguage": lang, "isPartOf": {"@id": BASE + "#website"}, "publisher": {"@id": ORG_ID}},
        *main_trips,
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in p["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": cfg["brand"], "item": BASE},
            {"@type": "ListItem", "position": 2, "name": p["label"], "item": url}]}
    ]
    alts = [("nl", url), ("nl-BE", url), ("x-default", url)] if nl else [("fr", url), ("fr-BE", url), ("x-default", url)]
    alt_html = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{E(u)}">' for h, u in alts)
    strip = "".join(f"<span><i>✦</i><span>{E(t[f'strip{i}'])}</span></span>" for i in range(1, 5))
    other_lang = "fr" if nl else "nl"
    other_page = next(x for x in pages if x["lang"] == other_lang)
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<script>if(location.hostname.endsWith("github.io")){{location.replace("{BASE}"+location.pathname.replace(/^[/]hurghada-trips[/]?/,"")+location.search+location.hash);}}</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#073744">
<link rel="canonical" href="{url}">
{alt_html}
<meta property="og:type" content="article">
<meta property="og:site_name" content="{E(cfg['brand'])}">
<meta property="og:locale" content="{'nl_BE' if nl else 'fr_FR'}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{BASE}assets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{E(t['hero_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{BASE}assets/img/og.jpg">
<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
<link rel="stylesheet" href="../assets/style.css?v={version}">
{CSS}
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body>
<a class="skip" href="#main">{"Ga naar de inhoud" if nl else "Aller au contenu"}</a>
<header class="header"><div class="wrap header-in seo-header">
<a class="brand" href="{home}"><span class="logo">{icons['LOGO']}</span><span class="brand-name">{E(cfg['brand'])}</span></a>
<a class="seo-home" href="{home}">{"Alle excursies" if nl else "Toutes les excursions"}</a>
<a class="seo-home" href="../{other_page['slug']}/" lang="{other_lang}">{"Nederlands" if not nl else "Français"}</a>
</div></header>
<main id="main">
<div id="top" class="hero-outer"><section class="hero wrap seo-hero">
<div class="hero-copy">
<p class="seo-crumb"><a href="{home}">{E(cfg['brand'])}</a> / {E(p['label'])}</p>
<p class="eyebrow light">Hurghada · {"Rode Zee" if nl else "Mer Rouge"}</p>
<h1>{E(p['h1'])}</h1>
<p class="hero-text">{E(p['lead'])}</p>
<div class="hero-actions">{cta}</div>
</div>
<div class="hero-media"><img src="../assets/img/{p['image']}.webp" srcset="../assets/img/{p['image']}-sm.webp {im['small']}w, ../assets/img/{p['image']}.webp {im['width']}w" sizes="(max-width: 800px) 100vw, 55vw" width="{im['width']}" height="{im['height']}" alt="{E(p['label'])}" fetchpriority="high"></div>
</section></div>
<div class="strip"><div class="wrap strip-in">{strip}</div></div>
<article class="seo-article wrap">{content}{price_html}</article>
"""
    html += f"""<section id="faq" class="seo-faq"><div class="wrap"><h2>{"Veelgestelde vragen" if nl else "Questions fréquentes"}</h2><dl>{faq}</dl></div></section>
<section class="seo-cta wrap"><div><h2>{"Bereid je excursie voor" if nl else "Préparez votre excursion"}</h2>
<p>{"Stuur ons je datum, je hotel en het aantal personen via WhatsApp. Geen vooruitbetaling: je betaalt ter plaatse." if nl else "Envoyez-nous votre date, votre hôtel et le nombre de personnes sur WhatsApp. Aucun paiement à l’avance : vous payez sur place."}</p>{cta}</div></section>
{directory(lang, "../")}
</main>
<footer class="footer"><div class="wrap"><div class="footer-top">
<div class="footer-brand"><a class="brand" href="{home}"><span class="logo">{icons['LOGO']}</span><span class="brand-name">{E(cfg['brand'])}</span></a><p>{E(t['footer_loc'])}</p></div>
<div><h3>France · Belgique · Nederland</h3><a href="../fr/">France</a><a href="../be/">Belgique · België</a><a href="../nl/">Nederland</a></div>
<div><h3>WhatsApp</h3><a href="{E(chat)}" target="_blank" rel="noopener noreferrer">{E(cfg['phoneDisplay'])}</a></div>
</div><div class="footer-bottom"><p>{E(t['operator'])}</p><p>{E(t['footer_privacy'])}</p><div class="footer-last"><span>© 2027 {E(cfg['brand'])}</span><a href="../assets/img/sources.json">{E(t['footer_photos'])}</a></div></div></div></footer>
<a class="floating" href="{E(chat)}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{icons['WA']}<span>WhatsApp</span></a>
</body>
</html>
"""
    out = root / p["slug"]
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")

# Enrich the existing main pages. The marker makes repeated post-processing safe.
for slug, lang in [("", "fr"), ("fr/", "fr"), ("be/", "fr"), ("nl/", "nl")]:
    path = root / slug / "index.html"
    html = path.read_text(encoding="utf-8")
    html = re.sub(r"<!-- seo:start -->.*?<!-- seo:end -->\n?", "", html, flags=re.S)
    url = BASE + slug
    count = 0
    prefix = "../" if slug else ""
    def insert(m):
        global count
        section_lang = ("nl" if count == 1 else "fr") if slug == "be/" else lang
        count += 1
        return "<!-- seo:start -->" + directory(section_lang, prefix) + "<!-- seo:end -->\n</main>"
    html = re.sub(r"</main>", insert, html)
    soup = BeautifulSoup(html, "html.parser")
    def meta(prop, value):
        return f'<meta property="{prop}" content="{E(value)}">'
    extra = [CSS]
    if not soup.find("link", rel="canonical"):
        extra.append(f'<link rel="canonical" href="{url}">')
    title = soup.title.get_text()
    description = soup.find("meta", attrs={"name": "description"})["content"]
    required = {
        "og:type": "website", "og:site_name": cfg["brand"],
        "og:locale": "nl_NL" if lang == "nl" else "fr_FR",
        "og:url": url, "og:title": title, "og:description": description,
        "og:image": BASE + "assets/img/og.jpg"
    }
    for prop, value in required.items():
        if not soup.find("meta", attrs={"property": prop}):
            extra.append(meta(prop, value))
    graph = [org]
    if slug:
        graph.append({"@type": "ItemList", "@id": url + "#trips", "name": "Excursies in Hurghada" if lang == "nl" else "Excursions à Hurghada",
                      "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": trip(k, lang)} for i, k in enumerate([*costs, *packs])]})
    extra.append(ld({"@context": "https://schema.org", "@graph": graph}))
    html = html.replace("</head>", "<!-- seo:start -->\n" + "\n".join(extra) + "\n<!-- seo:end -->\n</head>", 1)
    path.write_text(html, encoding="utf-8")

index_key = cfg.get("indexnow_key")
if index_key:
    assert re.fullmatch(r"[a-zA-Z0-9-]{8,128}", index_key)
    (root / (index_key + ".txt")).write_text(index_key + "\n", encoding="utf-8")

all_paths = ["", "fr/", "be/", "nl/"] + [p["slug"] + "/" for p in pages]
entries = []
for slug in all_paths:
    html = (root / slug / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    alternates = "".join(
        f'<xhtml:link rel="alternate" hreflang="{E(a["hreflang"])}" href="{E(a["href"])}"/>'
        for a in soup.find_all("link", rel="alternate", hreflang=True)
    )
    entries.append(f'<url><loc>{E(BASE + slug)}</loc><lastmod>2027-01-01</lastmod>{alternates}</url>')
(root / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + "\n".join(entries) + "\n</urlset>\n", encoding="utf-8")
(root / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
print("SEO guides, metadata and sitemap written:", len(all_paths), "URLs")
