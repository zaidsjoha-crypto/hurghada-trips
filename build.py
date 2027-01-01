#!/usr/bin/env python3
"""Regenerate the static website after editing config.json or files in src/."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json, re

root = Path(__file__).resolve().parent
cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
data = json.loads((root / "src/content.json").read_text(encoding="utf-8"))
images = json.loads((root / "assets/img/sources.json").read_text(encoding="utf-8"))

LOGO = '<svg viewBox="0 0 48 48" fill="none" aria-hidden="true"><path d="M12 25a12 12 0 0124 0" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><path d="M24 5v4M10 13l3 3M38 13l-3 3M5 25h4M39 25h4M6 32c5-4 8 4 13 0s8 4 13 0 7-2 10 0M10 40c4-3 7 3 11 0s7 3 11 0 4-2 6 0" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>'
WA = '<svg class="wa-icon" viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><path d="M16.02 3C8.85 3 3 8.82 3 15.98c0 2.3.6 4.54 1.75 6.52L3 29l6.68-1.74a13.02 13.02 0 006.33 1.61h.01C23.18 28.87 29 23.03 29 15.98 29 12.5 27.65 9.23 25.19 6.78A12.91 12.91 0 0016.02 3zm0 23.68a10.8 10.8 0 01-5.5-1.5l-.4-.24-3.96 1.03 1.06-3.86-.26-.4a10.66 10.66 0 01-1.64-5.73c0-5.92 4.8-10.74 10.71-10.74 2.86 0 5.54 1.11 7.56 3.13a10.65 10.65 0 013.13 7.59c0 5.91-4.79 10.72-10.7 10.72zm5.89-8.04c-.32-.16-1.91-.94-2.2-1.05-.3-.11-.51-.16-.73.16-.21.32-.83 1.05-1.02 1.26-.19.22-.37.24-.69.08a8.78 8.78 0 01-4.37-3.8c-.1-.18-.19-.32-.19-.32s.2-.2.46-.5c.13-.16.2-.32.3-.54.1-.21.05-.4-.03-.56-.08-.16-.72-1.73-.99-2.37-.26-.62-.53-.54-.73-.55h-.62c-.21 0-.56.08-.86.4-.3.32-1.12 1.1-1.12 2.68s1.15 3.11 1.31 3.32c.16.22 2.26 3.45 5.48 4.84 2.02.87 2.8.94 3.81.79.62-.09 1.91-.78 2.18-1.53.27-.75.27-1.4.19-1.53-.08-.13-.29-.21-.6-.37z"/></svg>'
SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l8 3v6c0 5-8 9-8 9s-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>'

langs = ["fr", "nl", "en"]
plain = lambda s: s.replace("{{brand}}", cfg["brand"])
tr = {l: {k: plain(v[i]) for k, v in data["strings"].items()} for i, l in enumerate(langs)}
th = {l: {k: escape(plain(v[i]), quote=False).replace("&lt;br&gt;", "<br>").replace("&lt;em&gt;", "<em>").replace("&lt;/em&gt;", "</em>") for k, v in data["strings"].items()} for i, l in enumerate(langs)}

def link(key, lang="fr"):
    t = tr[lang]
    if key in pack_data:
        p = pack_data[key]
        msg = (t["msg_pack"].replace("{pack}", t[key + "_t"])
               .replace("{trips}", ", ".join(t[k + "_t"] for k in p["trips"]))
               .replace("{price}", price(p["price"], lang)))
        return "https://wa.me/" + cfg["whatsapp"] + "?text=" + quote(msg, safe="")
    msg = t["msg_general"] if key == "general" else t["msg_trip"].replace("{trip}", t[key + "_t"])
    return "https://wa.me/" + cfg["whatsapp"] + "?text=" + quote(msg, safe="")

def price(n, lang):
    return f"€{n}" if lang == "en" else (f"€ {n}" if lang == "nl" else f"{n} €")

def image(n, altattr):
    im = images[n]
    return (f'<img src="assets/img/{n}.webp" srcset="assets/img/{n}-sm.webp {im["small"]}w, assets/img/{n}.webp {im["width"]}w" '
            f'sizes="(max-width: 650px) 100vw, (max-width: 1000px) 50vw, 33vw" width="{im["width"]}" height="{im["height"]}" '
            f'loading="lazy" decoding="async" {altattr} alt="">')

cards = []
for idx, (key, cost, group, cat) in enumerate(data["trips"]):
    cards.append(f'''<article class="card" data-group="{group}" id="trip-{key}">
 <div class="card-img">{image(key, f'data-ialt="{key}_t"')}<span class="tag" data-i="{cat}"></span><span class="card-num">{idx+1:02d}</span></div>
 <div class="card-body">
  <h3 data-i="{key}_t"></h3>
  <p class="card-desc" data-i="{key}_d"></p>
  <p class="card-meta"><span aria-hidden="true">◇</span> <span data-i="note_{key}"></span></p>
  <div class="card-price"><span data-i="from"></span><strong data-price="{cost}">{price(cost,"fr")}</strong><small data-i="adult"></small></div>
  <a class="card-btn" href="#" data-wa="{key}" target="_blank" rel="noopener noreferrer">{WA}<span data-i="book"></span><span class="arrow">↗</span></a>
 </div>
</article>''')

costs = {k: cost for k, cost, _, _ in data["trips"]}
pack_data = {}
pack_cards = []
for idx, p in enumerate(data["packs"]):
    key = p["key"]
    total = sum(costs[t] for t in p["trips"])
    cost = int(total * 0.9 + 0.5)
    pack_data[key] = {"trips": p["trips"], "total": total, "price": cost}
    items = "".join(f'<li><span class="pack-check" aria-hidden="true">✓</span><span data-i="{t}_t"></span></li>' for t in p["trips"])
    note = f'<p class="pack-note" data-i="{p["note"]}"></p>' if p["note"] else ""
    featured = " pack-featured" if key == "pack_family" else ""
    pack_cards.append(f'''<article class="pack{featured}" id="pack-{key}">
 <div class="pack-img">{image(p["image"], f'data-ialt="{key}_t"')}<span class="tag" data-i="pack_count"></span><span class="card-num">{idx+1:02d}</span></div>
 <div class="pack-body">
  <h3 data-i="{key}_t"></h3>
  <p class="card-desc" data-i="{key}_d"></p>
  <ul class="pack-list">{items}</ul>
  <div class="pack-details">{note}</div>
  <div class="pack-pricing">
   <p class="pack-separate"><span data-i="pack_separate"></span> <s data-price="{total}">{price(total,"fr")}</s></p>
   <div class="pack-price"><span data-i="from"></span><strong data-price="{cost}">{price(cost,"fr")}</strong><small data-i="adult"></small></div>
   <p class="pack-indicative" data-i="pack_indicative"></p>
  </div>
  <a class="card-btn" href="#" data-wa="{key}" target="_blank" rel="noopener noreferrer">{WA}<span data-i="pack_book"></span><span class="arrow">↗</span></a>
  <a class="pack-plan" href="#reservation" data-select-pack="{key}"><span data-i="pack_plan"></span> ↓</a>
 </div>
</article>''')

def choice(value, label):
    return f'<label class="choice"><input type="checkbox" name="interest" value="{value}"><span data-i="{label}"></span></label>'
pack_choices = "\n".join(choice(p["key"], p["key"] + "_t") for p in data["packs"])
trip_choices = "\n".join(choice(k, k + "_t") for k, *_ in data["trips"])

fr = tr["fr"]
schema = {
 "@context": "https://schema.org",
 "@graph": [
  {"@type":"WebSite","@id":cfg["url"]+"#website","url":cfg["url"],"name":cfg["brand"],"description":fr["meta_desc"],"inLanguage":langs},
  {"@type":"ItemList","name":"Excursions à Hurghada","itemListElement":[
    {"@type":"ListItem","position":i+1,"item":{"@type":"TouristTrip","name":fr[k+"_t"],"description":fr[k+"_d"],"url":cfg["url"]+"#trip-"+k}}
    for i,(k,*_) in enumerate(data["trips"])
  ]},
  {"@type":"ItemList","name":"Packs d’excursions à Hurghada","itemListElement":[
    {"@type":"ListItem","position":i+1,"item":{"@type":"TouristTrip","name":fr[k+"_t"],"description":fr[k+"_d"],"url":cfg["url"]+"#pack-"+k,
      "itinerary":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":j+1,"name":fr[t+"_t"]} for j,t in enumerate(p["trips"])]},
      "offers":{"@type":"Offer","priceSpecification":{"@type":"PriceSpecification","minPrice":p["price"],"priceCurrency":"EUR"},"description":fr["pack_indicative"]}}}
    for i,(k,p) in enumerate(pack_data.items())
  ]},
  {"@type":"FAQPage","mainEntity":[
    {"@type":"Question","name":fr[f"q{i}"],"acceptedAnswer":{"@type":"Answer","text":fr[f"a{i}"]}}
    for i in range(1,6)
  ]}
 ]
}

html = (root/"src/template.html").read_text(encoding="utf-8")
replacements = {
 "%%PACKS%%": "\n".join(pack_cards),
 "%%PACK_CHOICES%%": pack_choices,
 "%%TRIP_CHOICES%%": trip_choices,
 "%%HELP_CHOICE%%": choice("help", "f_help_me"),
 "%%CARDS%%": "\n".join(cards),
 "%%LOGO%%": LOGO,
 "%%WA%%": WA,
 "%%SHIELD%%": SHIELD,
 "%%LOCALIMG%%": image("local", 'data-ialt="why_alt"'),
 "%%SCHEMA%%": json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
}
for k,v in replacements.items():
    html=html.replace(k,v)

def fill_text(m):
    tag, attrs, key = m.group(1), m.group(2), m.group(3)
    return f'<{tag}{attrs}>{th["fr"][key]}</{tag}>'
html=re.sub(r'<(\w+)([^<>]*\bdata-i="([^"]+)"[^<>]*)></\1>',fill_text,html)

def fill_attrs(m):
    s=m.group(0)
    for attr,target in [("data-ic","content"),("data-ia","aria-label"),("data-ialt","alt"),("data-ip","placeholder")]:
        found=re.search(attr+r'="([^"]+)"',s)
        if found:
            value=escape(fr[found.group(1)],quote=True)
            s=re.sub(r'(?<![\w-])'+target+r'="[^"]*"',lambda _:f'{target}="{value}"',s) if re.search(r'(?<![\w-])'+target+r'="[^"]*"',s) else s[:-1]+f' {target}="{value}">'
    found=re.search(r'data-wa="([^"]+)"',s)
    if found:
        s=s.replace('href="#"',f'href="{escape(link(found.group(1)),quote=True)}"')
        if found.group(1)!="general":
            s=s[:-1]+f' aria-label="{escape(fr["pack_book" if found.group(1) in pack_data else "book"]+" — "+fr[found.group(1)+"_t"],quote=True)}">'
    return s
html=re.sub(r'<(?:meta|nav|div|img|a|input)\b[^<>]*>',fill_attrs,html)
html=re.sub(r'\{\{(\w+)\}\}',lambda m:escape(str(cfg[m.group(1)]),quote=True),html)
leftover=re.findall(r'%%\w+%%',html)
assert not leftover,leftover
(root/"index.html").write_text(html,encoding="utf-8")

app=(root/"src/app.js").read_text(encoding="utf-8")
payload={"config":cfg,"text":tr,"html":th,"packs":pack_data}
(root/"assets/app.js").write_text("const SITE="+json.dumps(payload,ensure_ascii=False,separators=(",",":"))+";\n"+app,encoding="utf-8")

fav='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#073744"/><g transform="translate(8 8)" color="#f5eedf">'+LOGO.replace('aria-hidden="true"','width="48" height="48"')+'</g></svg>'
(root/"assets/favicon.svg").write_text(fav,encoding="utf-8")
(root/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{escape(cfg["url"])}{c}</loc><lastmod>2027-01-01</lastmod></url>' for c in ("", "fr/", "be/", "nl/")) + "</urlset>\n", encoding="utf-8")
import hashlib
for asset in ("assets/style.css", "assets/app.js"):
    version = hashlib.sha256((root/asset).read_bytes()).hexdigest()[:10]
    html = html.replace('"' + asset + '"', '"' + asset + "?v=" + version + '"')
(root/"index.html").write_text(html,encoding="utf-8")
print("Built",root/"index.html")

import runpy
runpy.run_path(str(root / "src/build_countries.py"), run_name="__main__")  # country landing pages + robots.txt

import runpy as _runpy
_runpy.run_path(str(root / "src/build_seo.py"), run_name="__main__")  # focused guides + complete SEO metadata
